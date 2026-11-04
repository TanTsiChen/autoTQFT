"""Selected finite-MPS operation requirements, independent of execution.

TeNPy 1.1 allocation paths and qualified charge-block bounds supply these
estimates. Native estimate_RAM omits the full Lanczos cache and uses an
empirical charge saving factor. Here native metadata supply actual storage;
unknown future populations are bounded without contractions or a trial solve.
These functions neither admit work nor choose/modify scientific parameters.
Runtime and allocator margins are estimates, not OS bounds or stop thresholds.
Fixed process allowances are added once, separately from the size-dependent
allocator allowance. They include interpreter/native initialization, metadata
and fixed allocation slack; they are empirical, not LAPACK workspaces. The
solve default is 512 MiB, versus 320 MiB for retained-state measurements.
Callers may supply a reviewed runtime_bytes for their actual execution runtime.
"""

from pathlib import Path
from functools import lru_cache

import numpy as np

from autotqft.numerical import mps, mps_moments
from autotqft.numerical.basis import charge_parity_weights, _factor_indices
from autotqft.numerical.precision import require_double_dtype


def _histogram(leg):
    result = {}
    for q, a, b in zip(leg.charges, leg.slices, leg.slices[1:]):
        key = tuple(map(int, q))
        result[key] = result.get(key, 0)+int(b-a)
    return result


def _add(a, b, mod, sign=1):
    return tuple(x+sign*y if m == 1 else (x+sign*y) % m for x, y, m in zip(a, b, mod))


def _product(a, b, mod, cap=None):
    result = {}
    for x, n in a.items():
        for y, k in b.items():
            q = _add(x, y, mod)
            value = result.get(q, 0)+n*k
            result[q] = value if cap is None else min(cap, value)
    return result


def _layout(tensors, dtype, payload, copy_bytes):
    dimensions, bonds, blocks, physical, tables = [], [], [], [], []
    mod = tuple(map(int, tensors[0][0][0].chinfo.mod))
    zero = (0,)*len(mod)
    shift = _add(zero, tuple(tensors[0][0][0].charges[0]), mod, -1)
    for legs, total in tensors:
        if [leg.qconj for leg in legs] != [1, 1, -1]:
            raise ValueError('Estimate ordinary finite MPS with vL,p,vR charge orientations +,+,-.')
        left, site, right = map(_histogram, legs)
        blocks.append({_add(q, shift, mod): n for q, n in left.items()})
        physical.append(site)
        tables.append(tuple(tuple(map(int,row)) for row in legs[1].to_qflat()))
        dimensions.append(int(legs[1].ind_len))
        bonds.append(int(legs[0].ind_len))
        shift = _add(shift, tuple(map(int, total)), mod)
    blocks.append({_add(q, shift, mod): n for q, n in right.items()})
    bonds.append(int(legs[2].ind_len))
    if bonds[0] != 1 or bonds[-1] != 1:
        raise ValueError('Supply a finite MPS with trivial outer bonds.')
    require_double_dtype(dtype, 'MPS estimate')
    return {'dimensions': dimensions, 'bonds': bonds, 'blocks': blocks,
            'physical': physical, 'mod': mod, 'dtype': np.dtype(dtype).name,
            'payload_bytes': int(payload), 'copy_bytes': int(copy_bytes),
            'charge_tables': tables, 'load_workspace_bytes': 0}


def _state_layout(state):
    """Small planning data from a native MPS; no gauge change or value scan."""
    if state.bc != 'finite':
        raise ValueError('Estimate finite native MPS.')
    tensors = []
    for i in range(state.L):
        tensor = state.get_B(i, form=None)
        tensors.append(([tensor.get_leg(k) for k in ('vL', 'p', 'vR')], tensor.qtotal))
    arrays = [state.get_B(i, form=None) for i in range(state.L)]
    arrays += [state.get_SL(0)]+[state.get_SR(i) for i in range(state.L)]
    copied = sum(int(a.size)*np.dtype(a.dtype).itemsize for a in arrays)
    return _layout(tensors, state.dtype, mps.storage_bytes(state), copied)


def _stored_layout(path):
    """The same planning data from native HDF5, without decoding amplitudes.

    TeNPy's reader loads only charge legs, labels and dtypes. No study/job or
    historical diagnostics are consumed. Payload shapes include site operators;
    this query is not validation of unread numerical values.
    """
    import h5py
    from tenpy.tools.hdf5_io import Hdf5Loader
    with h5py.File(Path(path), 'r') as handle:
        loader = Hdf5Loader(handle)
        if loader.load('state/boundary_condition') != 'finite':
            raise ValueError('Estimate finite native MPS.')
        tensors, dtypes, sizes, copies = [], [], [], []
        for i in range(int(handle['state'].attrs['L'])):
            prefix = f'state/tensors/{i}/'
            labels = loader.load(prefix+'labels')
            legs = loader.load(prefix+'legs')
            tensors.append(([legs[labels.index(k)] for k in ('vL', 'p', 'vR')],
                            loader.load(prefix+'total_charge')))
            dtypes.append(loader.load(prefix+'dtype'))
        def count(name, obj):
            if isinstance(obj, h5py.Dataset) and obj.dtype.kind in 'fc':
                sizes.append(int(obj.size)*obj.dtype.itemsize)
                if name.startswith(('tensors/', 'singular_values/')):
                    copies.append(int(obj.size)*obj.dtype.itemsize)
        handle['state'].visititems(count)
        result = _layout(tensors, np.result_type(*dtypes), sum(sizes), sum(copies))
        result['load_workspace_bytes'] = _canonical_workspace(result)
        return result


def _source(state):
    return _stored_layout(state) if isinstance(state, (str, Path)) else _state_layout(state)


def _outer(left, right, nl, nr, kernel, mod):
    """Allowed entries under both per-charge and total bond caps."""
    if sum(left.values()) <= nl and sum(right.values()) <= nr:
        return sum(n*k*right.get(_add(q, s, mod), 0)
                   for q, n in left.items() for s, k in kernel.items())
    def weighted(pairs, total):
        value = 0
        for weight, cap in sorted(pairs, reverse=True):
            take = min(total, cap)
            value += weight*take
            total -= take
            if not total:
                break
        return value
    columns, row_scores, exact = {}, [], 0
    for q, n in left.items():
        row = []
        for s, weight in kernel.items():
            key = _add(q, s, mod)
            cap = right.get(key, 0)
            if cap:
                row.append((weight, cap))
                columns.setdefault(key, []).append((weight, n))
                exact += n*weight*cap
        row_scores.append((weighted(row,nr),n))
    column_scores = [(weighted(v,nl),right[q]) for q,v in columns.items()]
    return min(exact, weighted(row_scores,nl), weighted(column_scores,nr))


def _charge_counts(sites, mod, cap=None):
    zero = (0,)*len(mod)
    left, right = [{zero: 1}], [{zero: 1}]
    # Linear prefix/suffix counting, not a new count for every cut. Saturating
    # at the requested bond preserves all population upper bounds.
    for p in sites:
        if len(left[-1])*len(p) > 50000:
            return None
        left.append(_product(left[-1], p, mod, cap))
    for p in reversed(sites):
        if len(right[-1])*len(p) > 50000:
            return None
        right.append(_product(right[-1], p, mod, cap))
    right.reverse()
    return left, right


def _future_blocks(layout, bonds):
    mod = layout['mod']
    counted = _charge_counts(layout['physical'], mod, max(bonds))
    if counted is None:
        return None
    left, right = counted
    total = next(iter(layout['blocks'][-1]))
    return [{q: min(n, right[i][_add(total, q, mod, -1)], bonds[i])
             for q, n in row.items() if _add(total, q, mod, -1) in right[i]}
            for i, row in enumerate(left)]


def _entries(layout, i):
    b, p, n, mod = layout['blocks'], layout['physical'], layout['bonds'], layout['mod']
    if b is None:
        return n[i]*layout['dimensions'][i]*n[i+1]
    return _outer(b[i], b[i+1], n[i], n[i+1], p[i], mod)


def _tensor_bytes(layout):
    return np.dtype(layout['dtype']).itemsize*sum(_entries(layout, i) for i in range(len(layout['dimensions'])))


@lru_cache(maxsize=256)
def _svd_workspace(m, n, dtype, driver='gesdd'):
    """Additional SciPy thin-SVD storage, excluding the caller's input.

    Query WORK without allocating a matrix. IWORK/RWORK and output buffers
    follow the native wrapper; gesvd is TeNPy's existing fallback, not a new
    solver. Scalar cache entries avoid repeating identical block queries.
    """
    from scipy.linalg import lapack, _decomp_svd
    item, k = np.dtype(dtype).itemsize, min(m,n)
    if not k:
        return 0
    batched = hasattr(_decomp_svd, '_batched_linalg')
    query = lapack.get_lapack_funcs(driver+'_lwork', dtype=dtype,
        ilp64=bool(batched and getattr(_decomp_svd, 'HAS_ILP64', False)))
    work, info = query(m,n,compute_uv=1,full_matrices=0)
    if info:
        raise ValueError(f'Native {driver} workspace query failed: {info}.')
    workspace = item*max(1,int(work.real))
    if driver == 'gesdd':
        workspace += 8*k*query.int_dtype.itemsize
        if np.dtype(dtype).kind == 'c':
            workspace += 8*max(5*k*k+(5 if batched else 7)*k,
                               2*max(m,n)*k+2*k*k+k)
    elif np.dtype(dtype).kind == 'c':
        workspace += 8*max(1,5*k)
    # TeNPy's default gesdd preserves A. Count a working copy also for its
    # fallback. SciPy's batched wrapper retains F-order U/V buffers in addition
    # to the returned C-order arrays; the older f2py wrapper returns them directly.
    output = item*(m+n)*k+8*k
    return item*m*n+output+(item*(m+n)*k if batched else 0)+workspace


@lru_cache(maxsize=256)
def _qr_workspace(m, n, dtype):
    """Additional NumPy reduced-QR storage; queries use NumPy's own LAPACK."""
    from numpy.linalg import lapack_lite
    item, k = np.dtype(dtype).itemsize, min(m,n)
    if not k:
        return 0
    prefix = 'z' if np.dtype(dtype).kind == 'c' else 'd'
    a, tau, work = (np.empty(1,dtype=dtype) for _ in range(3))
    info = getattr(lapack_lite,prefix+'geqrf')(m,n,a,max(1,m),tau,work,-1,0)
    if info['info']:
        raise ValueError('Native geqrf workspace query failed.')
    qr_work = max(1,n,int(work[0].real))
    info = getattr(lapack_lite,'zungqr' if prefix=='z' else 'dorgqr')(
        m,k,k,a,max(1,m),tau,work,-1,0)
    if info['info']:
        raise ValueError('Native orgqr/ungqr workspace query failed.')
    q_work = max(1,n,int(work[0].real))
    # NumPy owns a high-level A copy and tau, then native A/tau/work buffers.
    # Forming Q also retains native Q and returned Q; triu later makes R and
    # its boolean mask after those native buffers have been released.
    return max(item*(2*m*n+2*k+qr_work),
               item*(2*m*n+2*m*k+2*k+q_work),
               item*(m*n+m*k+k*n+k)+k*n)


@lru_cache(maxsize=256)
def _eigh_workspace(n, dtype, vectors=True):
    """Additional NumPy syevd/heevd arrays and queried LAPACK work.

    NumPy exposes no EVD query; SciPy exposes the same LAPACK driver. Numerical
    runtime qualification must cover its workspace against NumPy's linked
    backend too. No matrix is constructed for this query.
    """
    from scipy.linalg import lapack
    from numpy.linalg import lapack_lite
    if not n:
        return 0
    complex_ = np.dtype(dtype).kind == 'c'
    query = lapack.get_lapack_funcs('heevd_lwork' if complex_ else 'syevd_lwork',dtype=dtype)
    sizes = query(n,compute_v=int(vectors),lower=1)
    if sizes[-1]:
        raise ValueError('Native Hermitian EVD workspace query failed.')
    work, iwork = sizes[:2]
    int_bytes = 8 if lapack_lite._ilp64 else 4
    workspace = np.dtype(dtype).itemsize*int(work.real)+int_bytes*int(iwork)
    if complex_:
        workspace += 8*int(sizes[2])
    # Native A and W are separate from the returned eigenvectors/eigenvalues.
    return np.dtype(dtype).itemsize*n*n*(2 if vectors else 1)+16*n+workspace


def _decomposition_workspace(rows, columns, nrows, ncolumns, dtype, mod, *, method='svd'):
    # Complete blocking/leg combination can retain a matrix copy. Charge
    # blocks are processed serially, with previous output blocks still alive.
    zero = (0,)*len(mod)
    entries = _outer(rows, columns, nrows, ncolumns, {zero: 1}, mod)
    shapes = {(min(n,nrows),min(columns.get(q,0),ncolumns)) for q,n in rows.items()
              if columns.get(q,0)}
    item, dtype = np.dtype(dtype).itemsize, np.dtype(dtype).name
    rank = min(nrows,ncolumns,sum(min(n,columns.get(q,0)) for q,n in rows.items()))
    # For thin U/V (or Q/R), each output has at most as many entries as A.
    outputs = 2*item*entries+(8*rank if method=='svd' else 0)
    work = 0
    for m,n in shapes:
        k = min(m,n)
        output = item*(m+n)*k+(8*k if method=='svd' else 0)
        if method=='svd':
            # NaN fallback keeps the first U/S/V while gesvd runs. Exception
            # fallback releases it; the two drivers' work arrays never coexist.
            extra = max(_svd_workspace(m,n,dtype)-output,
                        _svd_workspace(m,n,dtype,'gesvd'))
        else:
            extra = _qr_workspace(m,n,dtype)-output
        work = max(work,extra)
    # Input plus its blocked/combined representation; all outputs plus current
    # driver work; then one output copy during cutoff/projection or leg splitting.
    return 2*item*entries+outputs+max(work,outputs)


def _canonical_workspace(layout):
    n, d, blocks, mod = layout['bonds'], layout['dimensions'], layout['blocks'], layout['mod']
    if blocks is None:
        blocks = [{():v} for v in n]
        physical = [{():dim} for dim in d]
        mod = ()
    else:
        physical = layout['physical']
    peak = 0
    for i, dim in enumerate(d):
        rows = _product(blocks[i], physical[i], mod)
        negative = {_add((0,)*len(mod), q, mod, -1): k for q,k in physical[i].items()}
        columns = _product(blocks[i+1], negative, mod)
        peak=max(peak,_decomposition_workspace(rows,blocks[i+1],n[i]*dim,n[i+1],layout['dtype'],mod,method='qr'),
                      _decomposition_workspace(blocks[i],columns,n[i],dim*n[i+1],layout['dtype'],mod))
    return peak


def _finish(resident, stages, *, runtime_bytes, load_workspace_bytes=0, allocator_retention_bytes=0,
            stage_resident_bytes=None, **detail):
    if type(runtime_bytes) is not int or runtime_bytes < 0:
        raise ValueError('Use a nonnegative runtime allowance in bytes.')
    if load_workspace_bytes:
        stages = {'load_preparation': load_workspace_bytes, **stages}
    stage_resident_bytes = stage_resident_bytes or {}
    base = resident+max((value+stage_resident_bytes.get(name,0)
        for name,value in stages.items()),default=0)+allocator_retention_bytes
    return {'estimated_peak_bytes': int(runtime_bytes+(5*base+3)//4),
            'resident_bytes': int(resident), 'stage_workspace_bytes': stages,
            **({'stage_resident_bytes': stage_resident_bytes} if stage_resident_bytes else {}),
            'runtime_allowance_bytes': runtime_bytes,
            'allocator_retention_bytes': int(allocator_retention_bytes),
            'allocator_headroom_bytes': int((base+3)//4),
            **detail}


def _matvec_copies(w0, w1):
    """Whether native contraction intermediates may need contiguous copies.

    With scalar physical/MPO charge blocks, TwoSiteH's permutations only move
    length-one axes around its two virtual state axes. C-order blocks stay
    contiguous. Equal-charge MPO channels need not be grouped into one block.
    The Python worker packs Fortran-order matrices, so retain its copy bound.
    """
    from tenpy.linalg import np_conserved as npc
    return not (npc._tensordot_worker.__module__ == 'tenpy.linalg._npc_helper'
                and all(np.all(np.diff(leg.slices) == 1) for w in (w0,w1) for leg in w.legs))


def _matvec_workspace(theta, intermediates, left_env, right_env, operators, *, combined=None,
                      copy_intermediates=True):
    """Additional live storage in native TwoSiteH.matvec, in bytes.

    The input theta, MPO and effective environments already have owners. Each
    contraction can retain its old intermediate, one contiguous operand copy
    per input, and the new output. Transpose/packing copies are the same copy,
    not two independent buffers. Completed intermediates do not accumulate.
    Omit operand copies only when their native block layout proves the
    permutations preserve contiguity. Otherwise this covers both the Cython
    C-order and Python BLAS F-order implementations.
    The final native axis permutation may copy the returned theta once.
    """
    if combined is not None:
        left, right = combined
        middle = intermediates[1]
        if not copy_intermediates:
            return max(middle+theta, 2*theta)
        return max(left+theta+middle, 2*middle+right+theta, 2*theta)
    first, middle, last = intermediates
    w0, w1 = operators
    if not copy_intermediates:
        return max(first, first+middle, middle+last, last+theta, 2*theta)
    return max(left_env+theta+first,
               2*first+w0+middle,
               2*middle+w1+last,
               2*last+right_env+theta,
               2*theta)


def _environment_workspace(left, right, state, first, second, operator):
    """Native three-contraction LP/RP update, beyond its cached inputs.

    get_B can convert form; the last contraction also uses a conjugated MPS
    tensor. The two directions exchange first/second and left/right. Neither
    direction retains a Lanczos cache while building environments.
    """
    return max(left+2*state+first, 2*first+operator+second, 2*second+2*state+right,
               right+2*state+second, 2*second+operator+first, 2*first+2*state+left)


def _lanczos_workspace(theta, contraction, *, steps, cache, reortho=False, projected=False):
    """Native retained vectors and local peak, excluding the effective operator."""
    # Full cache includes psi0; the caller's guess is separate. With a limited
    # cache, psi0 can be evicted, and reconstruction retains its accumulator
    # while rebuilding vectors after clearing the original cache.
    count = min(steps, cache)+(1 if cache >= steps else 3)
    if reortho and cache == 2 and steps > cache:
        # Native reorthogonalization's loop variable c can keep an evicted
        # vector alive through the following action, outside the FIFO cache.
        count += 1
    vectors = count*theta
    # The pure-Python addition may hold its output, a scaled operand and a new
    # block. Reconstruction/addition and contraction are separate peaks.
    work = max(contraction+(theta if projected else 0), (4 if projected else 3)*theta)
    return vectors, vectors+work+8*(steps*steps+(steps+1)**2)


def solve_requirements(model, initial, *, options, orthogonal_to=(), runtime_bytes=512*2**20):
    """One mps.solve from a native MPO and native MPS or saved native-MPS path.

    Covers retained inputs/references, private working state, native finite
    environments, local solves and final canonicalization/energy. Compilation
    and independent measurements are separate operations. There is no engine
    initialization here. Custom native algorithms need their own accounting;
    unsupported estimation does not restrict mps.solve.

    Supply the same options as the proposed solve, including explicit positive
    max_sweeps and trunc_params.chi_max. Check these before reading retained
    tensor metadata; the estimate does not choose a future run's parameters.
    """
    from autotqft.numerical.mps import solve_options
    options = solve_options(options)
    initial = _source(initial)
    orthogonal_to = [_source(state) for state in orthogonal_to]
    mpo = model.H_MPO
    dimensions = initial['dimensions']
    if dimensions != [s.dim for s in mpo.sites] or mpo.bc != 'finite':
        raise ValueError('Match finite MPO and MPS physical dimensions.')
    cap = options['trunc_params']['chi_max']
    cap = max(cap, *initial['bonds'], *(v or cap for v in (options.get('chi_list') or {}).values()))
    method, mixer = options.get('diag_method', 'default'), options.get('mixer', False)
    if method not in ('default', 'lanczos', 'ED_block', 'ED_all'):
        raise ValueError('This estimate covers native default/Lanczos/Hermitian dense local solves.')
    if mixer not in (False, None, True, 'DensityMatrixMixer'):
        raise ValueError('This estimate covers the native two-site density-matrix mixer.')
    krylov = options.get('lanczos_params', {})
    steps, cache = krylov.get('N_max', 20), krylov.get('N_cache', krylov.get('N_max', 20))
    threshold = options.get('max_N_for_ED', 400)
    if any(type(v) is not int or v < 2 for v in (steps, cache)):
        raise ValueError('Select native Lanczos N_max/N_cache >= 2.')
    bonds = [1]
    for dim in dimensions:
        bonds.append(min(cap, bonds[-1]*dim))
    bonds[-1] = 1
    for i in range(len(dimensions)-1, -1, -1):
        bonds[i] = min(bonds[i], dimensions[i]*bonds[i+1])
    if mixer:
        bonds = [1]+[cap]*(len(dimensions)-1)+[1]
    blocks = None if mixer or method == 'ED_all' else _future_blocks(initial, bonds)
    if blocks is not None:
        # A total-bond bound also respects all possible charge populations.
        bonds = [min(n,sum(row.values())) for n,row in zip(bonds,blocks)]
    dtype = np.result_type(mpo.dtype, initial['dtype'], *(r['dtype'] for r in orthogonal_to))
    item, mod = dtype.itemsize, initial['mod']
    working = {**initial, 'bonds': bonds, 'blocks': blocks, 'dtype': dtype.name}
    mpo_bonds = list(map(int, mpo.chi))
    kernels = []
    for i in range(mpo.L+1):
        leg = mpo.get_W(min(i, mpo.L-1)).get_leg('wL' if i < mpo.L else 'wR')
        kernel = _histogram(leg)
        for q, n in list(kernel.items()):
            opposite = _add((0,)*len(mod), q, mod, -1)
            kernel[opposite] = max(kernel.get(opposite, 0), n)
        kernels.append(kernel)
    def count(i, j, kernel, dense):
        return dense if blocks is None else min(dense, _outer(blocks[i], blocks[j],
            bonds[i], bonds[j], kernel, mod))
    env = [item*count(i, i, kernels[i], b*b*mpo_bonds[i]) for i, b in enumerate(bonds)]
    initial_env = [item*_outer(initial['blocks'][i], initial['blocks'][i], b, b, kernels[i], mod)
                   for i, b in enumerate(initial['bonds'])]
    # DictCache deletion removes the long-term entry, but short_term_cache can
    # retain its tensor until the next cache_optimize. During a local solve the
    # apparently missing central cut can therefore still be resident. Updating
    # that cut can retain both old and new tensors until the next step.
    # A partially updated sweep can mix initial and refined cut shapes. Use
    # per-cut maxima, then the native cache occupancy at the active position.
    cached_env = [max(a,b) for a,b in zip(env,initial_env)]
    environments = sum(cached_env)
    mps_bytes = _tensor_bytes(working)
    schmidt = 8*sum(bonds)+(item*sum(b*b for b in bonds) if mixer else 0)
    native_arrays = [mpo.get_W(i) for i in range(mpo.L)]
    native_arrays += [site.get_op(name) for site in {id(s): s for s in mpo.sites}.values() for name in site.opnames]
    mpo_bytes = sum(a.size*np.dtype(a.dtype).itemsize for a in {id(a): a for a in native_arrays}.values())
    references = sum(r['payload_bytes'] for r in orthogonal_to)
    zero = (0,)*len(mod)
    constraint_cuts = [sum(item*max(
        a*r['bonds'][i] if blocks is None else
            _outer(blocks[i],r['blocks'][i],a,r['bonds'][i],{zero:1},mod),
        _outer(initial['blocks'][i],r['blocks'][i],initial['bonds'][i],r['bonds'][i],{zero:1},mod))
        for r in orthogonal_to) for i,a in enumerate(bonds)]
    constraint_envs = sum(constraint_cuts)
    environment_updates, environment_intermediates, site_bytes = [], [], []
    for i, dim in enumerate(dimensions):
        intermediate = [item*count(i,i+1,_product(initial['physical'][i],kernels[j],mod),
                                   bonds[i]*dim*bonds[i+1]*mpo_bonds[j]) for j in (i,i+1)]
        site_bytes.append(item*_entries(working,i))
        environment_intermediates.append(intermediate)
        environment_updates.append(_environment_workspace(env[i],env[i+1],site_bytes[-1],
            *intermediate,int(mpo.get_W(i).size)*item))
    theta_bytes = [item*count(i,i+2,_product(initial['physical'][i],initial['physical'][i+1],mod),
        bonds[i]*dimensions[i]*dimensions[i+1]*bonds[i+2]) for i in range(mpo.L-1)]
    local, updates, energies, decompositions, contractions, vectors = [], [], [], [], [], []
    for i in range(mpo.L-1):
        left, right = bonds[i]*dimensions[i], dimensions[i+1]*bonds[i+2]
        n = left*right
        pair = _product(initial['physical'][i], initial['physical'][i+1], mod)
        theta = count(i, i+2, pair, n)
        # Sweep's previous theta survives the next prepare_update_local RHS;
        # its previous update_data (U/VH) survives the next update_local RHS.
        # split_legs creates the working B tensors, so these are distinct data.
        previous = [j for j in (i-1,i+1) if 0 <= j < mpo.L-1]
        previous_uv = max((sum(site_bytes[j:j+2]) for j in previous),default=0)
        previous_prepare = max((theta_bytes[j]+sum(site_bytes[j:j+2]) for j in previous),default=0)
        intermediates = [item*count(i, i+2, _product(pair, kernels[j], mod), n*mpo_bonds[j])
                         for j in range(i, i+3)]
        combine = options.get('combine', False)
        effective = [item*left*left*mpo_bonds[i+1], item*right*right*mpo_bonds[i+1]] if combine or mixer else [0,0]
        if (combine or mixer) and blocks is not None:
            lp = _product(blocks[i], initial['physical'][i], mod)
            neg = {_add((0,)*len(mod), q, mod, -1): v for q, v in initial['physical'][i+1].items()}
            rp = _product(blocks[i+2], neg, mod)
            effective = [min(effective[0], item*_outer(lp,lp,left,left,kernels[i+1],mod)),
                         min(effective[1], item*_outer(rp,rp,right,right,kernels[i+1],mod))]
        operators = [int(mpo.get_W(j).size)*item for j in (i,i+1)]
        contraction = _matvec_workspace(item*theta, intermediates, env[i], env[i+2], operators,
                                        combined=effective if combine else None,
                                        copy_intermediates=_matvec_copies(mpo.get_W(i),mpo.get_W(i+1)))
        heff = sum(effective) if combine or mixer else 0
        krylov_vectors, lanczos = _lanczos_workspace(item*theta, contraction,
            steps=steps, cache=cache, reortho=krylov.get('reortho', False),
            projected=bool(orthogonal_to))
        # Constructing a combined effective operator precedes Lanczos: its
        # raw contraction, contiguous copy and combined-leg output can coexist.
        # Only one side is being constructed; the other side may already live.
        construction = heff+2*max(effective) if combine or mixer else 0
        if mpo.explicit_plus_hc:
            # Native SumNpcLinearOperator retains the first result during the
            # adjoint action. TwoSiteH.adjoint copies LP/RP/W even when combined;
            # these copies live until the effective operator is released.
            adjoint_arrays = [env[i],env[i+2],*operators,*(effective if combine else [])]
            adjoint = sum(adjoint_arrays)
            construction = max(construction,heff+adjoint+max(adjoint_arrays))
            heff += adjoint
            lanczos += 2*item*theta
        dense_n = (min(n, max(0, threshold-1)) if method == 'default' and dimensions[i]*dimensions[i+1] < threshold
                   else n if method in ('ED_block', 'ED_all') else 0)
        full_matrix = dense_n*dense_n
        if dense_n and blocks is not None:
            # Native full_diag_effH builds all charge blocks, then diagonalizes
            # only theta's block. The remaining fullH is live during eigh.
            effective_counts = _product(_product(blocks[i],pair,mod),
                {_add((0,)*len(mod),q,mod,-1):v for q,v in blocks[i+2].items()},mod)
            full_matrix = min(dense_n*dense_n,
                              dense_n*max(effective_counts.values(),default=0))
        dense = (item*full_matrix+2*item*theta+
                 _eigh_workspace(min(theta,dense_n),dtype.name)) if dense_n else 0
        if dense_n and method == 'ED_all':
            # npc.eigh also makes complete blocking and a full identity output
            # before replacing its blocks with NumPy's returned eigenvectors.
            dense += 2*item*full_matrix+8*dense_n
        if dense_n and not options.get('combine', False):
            dl = min(left, dense_n//(dimensions[i]*dimensions[i+1])*dimensions[i])
            dense += 2*item*max(dl*dl*mpo_bonds[i+1], dl*dl*dimensions[i+1]**2*mpo_bonds[i+2])
        if blocks is None:
            rows, columns, decomposition_mod = {():left}, {():right}, ()
        else:
            rows = _product(blocks[i], initial['physical'][i], mod)
            negative = {_add(zero, q, mod, -1): v
                        for q, v in initial['physical'][i+1].items()}
            columns = _product(blocks[i+2], negative, mod)
            decomposition_mod = mod
        svd = _decomposition_workspace(rows,columns,left,right,dtype,decomposition_mod)
        if mixer:
            # Native density-matrix mixing retains both rho matrices. Their
            # npc.eigh calls are sequential: first U remains during the right
            # call; complete blocking and identity outputs are counted too.
            rhos = item*(left*left+right*right)
            diagonalize = rhos+max(
                2*item*left*left+8*left+_eigh_workspace(left,dtype.name),
                item*left*left+2*item*right*right+8*(left+right)+_eigh_workspace(right,dtype.name))
            # mix_rho first contracts an effective operator with theta, then
            # the result with its conjugate. These two contractions have
            # different live inputs and packing copies. The Python addition
            # fallback can retain original/other, copied self, scaled other and
            # output for one rho, alongside the other rho and one conjugate.
            mixed = intermediates[1]
            mixing = max(max(effective)+item*theta+2*mixed+item*left*left,
                         4*mixed+rhos,
                         mixed+rhos+4*item*max(left*left,right*right))
            # U/V, their conjugates and U^H theta V intermediates after EVD.
            projection_work = 3*rhos+3*item*theta
            svd = 2*item*theta+max(mixing,diagonalize,projection_work)
        decompositions.append(svd)
        ref_theta = max((4*item*dimensions[i]*dimensions[i+1]*(r['bonds'][i]*r['bonds'][i+2]
                         + bonds[i]*r['bonds'][i+2]+bonds[i]*bonds[i+2]) for r in orthogonal_to), default=0)
        if blocks is not None:
            ref_theta = max((4*item*(
                _outer(r['blocks'][i],r['blocks'][i+2],r['bonds'][i],r['bonds'][i+2],pair,mod)
                + _outer(blocks[i],r['blocks'][i+2],bonds[i],r['bonds'][i+2],pair,mod)+theta)
                for r in orthogonal_to),default=0)
        reference_vectors = item*theta*len(orthogonal_to)
        # Reference projection/Gram-Schmidt constructs eff_H before Lanczos;
        # its intermediate tensors do not remain throughout diagonalization.
        projection_build = 2*reference_vectors+ref_theta
        if orthogonal_to:
            dense += 4*item*min(theta,dense_n)**2
        # Preparation and diagonalization have different carried inputs, not
        # an unconditional sum of every local temporary across both stages.
        preparation = previous_prepare+max(construction,heff+projection_build,
            heff+reference_vectors+2*item*theta+sum(site_bytes[i:i+2]))
        local.append(max(preparation,previous_uv+heff+reference_vectors+max(
            lanczos if method in ('default', 'lanczos') else 0, dense, item*theta+svd)))
        # update_local has returned: Krylov/SVD workspaces are gone. The sweep
        # still holds its original theta and the update's U/VH, and effective
        # operators remain live until free_no_longer_needed_envs.
        update = max(environment_updates[i:i+2])
        if combine:
            # Native update_LP/RP use LHeff/RHeff and the returned U/VH in
            # two contractions, rather than rebuilding them via a site MPO.
            u, v = site_bytes[i:i+2]
            lmid, rmid = environment_intermediates[i][1], environment_intermediates[i+1][0]
            update = max(update, effective[0]+u+lmid, 2*lmid+2*u+env[i+1],
                         effective[1]+v+rmid, 2*rmid+2*v+env[i+1])
        # OrthogonalNpcLinearOperator keeps its projected reference vectors
        # until eff_H is released, including while environments are updated.
        held = heff+item*theta*(1+len(orthogonal_to))+sum(site_bytes[i:i+2])
        updates.append(held+update)
        # post_update_local measures truncation energy before releasing eff_H
        # and the sweep's theta/U/VH. A scaled LP lives while store=False builds
        # the missing opposite environment; npc.inner can pack both operands.
        # This is not the final energy call, whose owners are different.
        energy = max(3*env[i+1],env[i+1]+max(environment_updates[i:i+2]))
        if mixer:
            energy += item*bonds[i+1]**2  # conjugated matrix-valued Schmidt data
        energies.append(held+energy)
        contractions.append(contraction)
        vectors.append(krylov_vectors)
    stats = 4096*(mpo.L-1)*(options['max_sweeps']+options.get('N_sweeps_check', 1)+1)
    resident = initial['payload_bytes']+references+mpo_bytes+stats
    working_bytes = max(mps_bytes+schmidt, initial['copy_bytes'])
    local_resident = working_bytes+environments+constraint_envs
    update_resident = [local_resident+cached_env[i+1]+constraint_cuts[i+1] for i in range(mpo.L-1)]
    peak_site = max(range(mpo.L-1),key=lambda i: local[i])
    update_site = max(range(mpo.L-1),key=lambda i: update_resident[i]+updates[i])
    energy_site = max(range(mpo.L-1),key=lambda i: update_resident[i]+energies[i])
    # The native engine/environments still exist during our final preparation.
    # Native post_run_cleanup may retain _resume_psi before canonicalizing.
    # That copy starts here, after the local eigensolver has finished.
    resume_copy = max(mps_bytes+schmidt, initial['copy_bytes'])
    # MPO.expectation_value_finite makes a separate environment with store=False.
    # Its current accumulator is not part of the still-live engine cache.
    final = resume_copy+max(_canonical_workspace(working),
                           max((env[i]+value for i,value in enumerate(environment_updates)),default=0))
    # Finite sweeps finish at the left end. Remaining short-term entries are
    # confined to those end cuts, not a largest interior environment.
    final_resident = local_resident+sum(cached_env[1:3])+sum(constraint_cuts[1:3])
    return _finish(resident, {'local_solve': local[peak_site],
        'environment_update': updates[update_site],
        'truncation_energy': energies[energy_site], 'final_preparation': final},
        runtime_bytes=runtime_bytes,
        load_workspace_bytes=max(r['load_workspace_bytes'] for r in [initial,*orthogonal_to]),
        stage_resident_bytes={'local_solve': local_resident,
            'environment_update': update_resident[update_site],
            'truncation_energy': update_resident[energy_site],
            'final_preparation': final_resident},
        local_solve_peak_site=peak_site,
        environment_update_peak_site=update_site, truncation_energy_peak_site=energy_site,
        working_mps_bytes=mps_bytes,
        environment_bytes=environments+max(cached_env[1:-1],default=0),
        constraint_environment_bytes=constraint_envs+max(constraint_cuts[1:-1],default=0),
        final_resume_copy_bytes=resume_copy,
        local_decomposition_workspace_bytes=max(decompositions, default=0),
        local_contraction_workspace_bytes=max(contractions, default=0),
        local_krylov_vectors_bytes=max(vectors, default=0),
        environment_contraction_workspace_bytes=max(environment_updates,default=0),
        mpo_and_site_bytes=int(mpo_bytes), charge_blocks_counted=blocks is not None,
        planned_bonds=bonds, dtype=dtype.name,
        scope='One native finite solve and final preparation, retaining source/reference MPS; no later measurement or sweep request.')


def _swap(layout, order, trunc_params):
    """Propagate the actual adjacent-swap sequence's charge/rank bounds."""
    order = _factor_indices(order)
    d, b = list(layout['dimensions']), list(layout['bonds'])
    length, mod = len(d), layout['mod']
    if sorted(order) != list(range(length)):
        raise ValueError('Supply a full factor permutation.')
    cap = (trunc_params or {}).get('chi_max', max(b))
    if cap is not None and (type(cap) is not int or cap < 1):
        raise ValueError('Use a positive swap chi_max, or None.')
    blocks, physical = [dict(v) for v in layout['blocks']], list(layout['physical'])
    count_cap = max(max(b),cap) if cap is not None else None
    counted = _charge_counts(physical,mod,count_cap)
    target = next(iter(layout['blocks'][-1]))
    current, positions = list(range(length)), list(range(length))
    changed = {**layout, 'bonds': b, 'dimensions': d, 'blocks': blocks, 'physical': physical}
    sizes = [_entries(changed, i) for i in range(length)]
    total = largest = sum(sizes)
    workspace, swaps = 0, 0
    for dest, source in enumerate(order):
        pos = positions[source]
        while pos > dest:
            i = pos-1
            rows = _product(blocks[i], physical[i+1], mod)
            negative = {_add((0,)*len(mod), q, mod, -1): n for q, n in physical[i].items()}
            columns = _product(blocks[i+2], negative, mod)
            ranks = {q: min(n, columns[q]) for q, n in rows.items() if columns.get(q, 0)}
            workspace = max(workspace, _decomposition_workspace(rows,columns,b[i]*d[i+1],d[i]*b[i+2],layout['dtype'],mod))
            if counted is not None:
                prefix, suffix = counted
                prefix[i+1] = _product(prefix[i],physical[i+1],mod,count_cap)
                suffix[i+1] = _product(physical[i],suffix[i+2],mod,count_cap)
                ranks = {q: min(n, prefix[i+1].get(q, 0), suffix[i+1].get(_add(target, q, mod, -1), 0))
                         for q, n in ranks.items()}
                ranks = {q: n for q, n in ranks.items() if n}
            rank = min(b[i]*d[i+1],d[i]*b[i+2],sum(ranks.values()))
            if cap is not None:
                rank = min(rank, cap)
            b[i+1] = rank
            blocks[i+1] = {q: min(n, rank) for q, n in ranks.items()}
            physical[i], physical[i+1] = physical[i+1], physical[i]
            d[i], d[i+1] = d[i+1], d[i]
            current[i], current[i+1] = current[i+1], current[i]
            positions[current[i]], positions[current[i+1]] = i, i+1
            for j in (i, i+1):
                value = _entries(changed, j)
                total += value-sizes[j]
                sizes[j] = value
            largest = max(largest, total)
            swaps += 1
            pos -= 1
    item = np.dtype(layout['dtype']).itemsize
    changed['copy_bytes'] = item*total+8*sum(b)
    changed['charge_tables'] = [layout['charge_tables'][i] for i in order]
    return changed, {'working_copy_bytes': max(layout['copy_bytes'], item*largest+8*sum(b)),
                     'workspace_bytes': max(workspace, _canonical_workspace(changed) if swaps else 0),
                     'adjacent_swaps': swaps}


def reorder_requirements(state, order, *, trunc_params=None, runtime_bytes=320*2**20):
    """One selected rearrangement, retaining its unchanged source MPS.

    Pass a native MPS or saved path and the complete integer site order. This
    metadata estimate takes no physical basis argument; the actual operation
    is mps.reorder(state, basis, order, trunc_params=...). Use the same order
    and truncation settings. Output site j is input site order[j]. This also
    covers prepare_cut/permute with their actual rearrangement order.
    """
    return _reorder_requirements(_source(state),order,trunc_params,runtime_bytes)


def _reorder_requirements(layout, order, trunc_params, runtime_bytes):
    changed, work = _swap(layout,list(order),trunc_params)
    return _finish(layout['payload_bytes'],
        {'rearrangement': work['working_copy_bytes']+work['workspace_bytes']},
        runtime_bytes=runtime_bytes,
        load_workspace_bytes=layout['load_workspace_bytes'],
        # A changing sequence of swap shapes can leave one working-chain
        # footprint in native allocator pages after the arrays are freed.
        # Larger controls cover this separately from the live tensors.
        allocator_retention_bytes=work['working_copy_bytes'] if work['adjacent_swaps'] else 0,
        **work, planned_bonds=changed['bonds'], scope='One explicit native rearrangement; no state solve.')


def entropy_requirements(state, basis, *, region, method, trunc_params=None, runtime_bytes=320*2**20):
    """One explicitly selected native entropy path on a prepared MPS.

    The method keyword is required: bond, segment, segment2 or swap. Unlike
    mps.entropy, this estimator has no automatic method default. Pass the same
    method and applicable truncation settings to mps.entropy.
    This estimator does not choose physical cuts or replace that operation's
    validity checks. Native charge labels and declared grading select the same
    cheap complement as mps.entropy.
    Sequential regions use the largest estimate, not their sum. The bond path
    already covers all chain prefixes/suffixes (including a native all-bond
    entropy call); query it once for that command, not once per bond.
    """
    if method == 'bond' and not isinstance(state, (str, Path)):
        # Prepared native bond entropy reads only stored Schmidt values. There
        # are no charge contractions or future populations to plan here.
        if state.bc != 'finite':
            raise ValueError('Estimate finite native MPS.')
        require_double_dtype(state.dtype, 'MPS estimate')
        layout = {'dimensions': [s.dim for s in state.sites],
                  'bonds': [1, *state.chi, 1], 'payload_bytes': mps.storage_bytes(state),
                  'load_workspace_bytes': 0}
    else:
        layout = _source(state)
    d, b = layout['dimensions'], layout['bonds']
    if tuple(d) != basis.dimensions:
        raise ValueError('Match MPS and physical basis dimensions.')
    region, complement = [list(part) for part in basis.partition(region)]
    if method == 'swap':
        swaps = sum(site-i for i,site in enumerate(region))
        if (len(region)*len(complement)-swaps < swaps and
                charge_parity_weights(layout['charge_tables'], layout['mod'], basis.parities) is not None):
            region, complement = complement, region
        order = region+complement
        return _reorder_requirements(layout,order,trunc_params,runtime_bytes)
    if trunc_params is not None:
        raise ValueError('Truncation options belong only to swaps.')
    first, last = region[0], region[-1]
    if method == 'bond':
        if region != list(range(len(region))) and region != list(range(first, len(d))):
            raise ValueError('A bond estimate requires a chain prefix or suffix.')
        workspace = 8*8*max(b)
    elif method in ('segment', 'segment2'):
        mod, physical, blocks = layout['mod'], layout['physical'], layout['blocks']
        zero = (0,)*len(mod)
        if method == 'segment' and last-first+1 == len(region):
            # Native get_rho_segment builds one contiguous theta and traces its
            # two boundary legs together. It never retains the much larger
            # physical-bra/ket tensor with an open right bond used for holes.
            kept = {zero: 1}
            peak = 0
            for i in region:
                kept = _product(kept, physical[i], mod)
                peak = max(peak, _outer(blocks[first], blocks[i+1],
                    b[first], b[i+1], kept, mod))
            squares = sum(n*n for n in kept.values())
            # Theta construction, conjugation and contraction packing coexist;
            # RDM assembly and native eigvalsh need matrix copies/workspace.
            workspace = np.dtype(layout['dtype']).itemsize*(6*peak+12*squares)
        elif method == 'segment':
            kept = {zero: 1}
            peak, squares = 0, 0
            for i in range(first, last+1):
                if i in region:
                    kept = _product(kept, physical[i], mod)
                # Retained physical legs and the moving right bond. Charge
                # grouping bounds native RDM/contraction blocks, not a dense ket.
                joined = _product(kept, {_add(zero, q, mod, -1): n for q, n in blocks[i+1].items()}, mod)
                peak = max(peak, sum(n*n for n in joined.values())*max(d[i], 1))
                squares = sum(n*n for n in kept.values())
            theta = _outer(blocks[first], blocks[last+1], b[first], b[last+1], kept, mod)
            workspace = 16*(8*peak+12*squares+4*theta)
        else:
            kept = dict(blocks[first])
            peak = 0
            for i in range(first, last+1):
                if i not in region:
                    kept = _product(kept, physical[i], mod)
                joined = _product(kept, {_add(zero, q, mod, -1): n for q, n in blocks[i+1].items()}, mod)
                peak = max(peak, sum(n*n for n in joined.values())*max(d[i], 1))
            workspace = 16*12*peak
    else:
        raise ValueError('Select bond, segment, segment2 or swap.')
    return _finish(layout['payload_bytes'], {'entropy': workspace}, runtime_bytes=runtime_bytes,
                   load_workspace_bytes=layout['load_workspace_bytes'],
                   method=method, scope='One selected native entropy of a prepared state; no solve or other regions.')


def _overlap_workspace(a, b):
    mod, zero = a['mod'], (0,)*len(a['mod'])
    env = [_outer(x, y, n, k, {zero: 1}, mod)
           for x, y, n, k in zip(a['blocks'], b['blocks'], a['bonds'], b['bonds'])]
    intermediate = 0
    for i, p in enumerate(a['physical']):
        intermediate = max(intermediate,
            _outer(a['blocks'][i], b['blocks'][i+1], a['bonds'][i], b['bonds'][i+1], p, mod),
            _outer(b['blocks'][i], a['blocks'][i+1], b['bonds'][i], a['bonds'][i+1], p, mod))
    return 16*(sum(env)+4*max(env)+6*intermediate)


def local_variance_requirements(state, mpo, terms, *, runtime_bytes=320*2**20):
    """Estimate one ``mps_moments.variance`` on a prepared finite native MPS.

    Supply the same complete MPO/native TermList as the measurement and a
    native state or its saved path. Read charge/shape metadata only; do not
    contract, prepare a state, or form H|psi>. A path includes load preparation.
    This selected route retains single-MPO exterior caches and local-product
    workspaces, not a double-MPO cache or any preceding solve. Native variance
    is a different operation and is not covered by this estimate.

    Shared local-product prefixes retain their parent intermediates only while
    evaluating another branch; the largest continuation is iterative. Plan those
    actual simultaneous lifetimes, not every prefix as a persistent cache.
    Charge-homogeneous insertions can shift the partial contraction's charge.
    Count those actual shifts, including the intermediate physical leg. Local
    products can promote contractions to complex even for a real MPS and MPO;
    their workspace uses the insertion dtypes, while exterior caches keep the
    MPS/MPO dtype. Centering can add at most two neutral MPO channels; bound them
    without constructing another MPO. Complete stage peaks are maximized, not accumulated. The
    existing runtime/allocator allowances remain explicit estimates, not bounds
    on OS RSS, admission decisions, or evidence that the state is accurate.
    """
    return _local_moment_requirements(state, mpo, state, terms,
                                      runtime_bytes=runtime_bytes, energy=True)


def local_second_moment_requirements(bra, mpo, ket, terms, *, runtime_bytes=320*2**20):
    """Estimate one selected ``mps_moments.second_moment`` matrix element.

    Supply prepared native states or saved paths with the matching complete
    MPO/TermList. Plan the actual two charge layouts, single-MPO environments
    and insertion intermediates, without tensor contractions or a coherent MPS
    sum. This includes both resident states and sequential load preparation;
    it does not include a preceding solve or other matrix elements. A matrix
    evaluated serially reuses this pairwise workspace; concurrently evaluated
    pairs require their actual combined occupation.
    """
    return _local_moment_requirements(bra, mpo, ket, terms,
                                      runtime_bytes=runtime_bytes, energy=False)


def product_matrix_elements_requirements(bra, mpo, ket, insertions, *, runtime_bytes=320*2**20):
    """Estimate one mps_moments.product_matrix_elements call.

    Use the selected native insertions, actual bra/ket charge layouts, and the
    same complete MPO. This shares the moment contraction's metadata planning;
    insertions need not sum to H. Include other caller-retained states or work
    separately. No transformed test MPS or full-variance workspace is reserved.
    """
    return _local_moment_requirements(bra, mpo, ket, insertions,
                                      runtime_bytes=runtime_bytes, energy=False)


def _local_moment_requirements(bra, mpo, ket, terms, *, runtime_bytes, energy):
    layout = _source(bra)
    shared = bra is ket or (isinstance(bra, (str, Path)) and isinstance(ket, (str, Path))
                            and Path(bra).resolve() == Path(ket).resolve())
    other = layout if shared else _source(ket)
    length = len(layout['dimensions'])
    if mpo.bc != 'finite' or mpo.L != length or mpo.explicit_plus_hc:
        raise ValueError('Estimate a matching complete finite MPO.')
    if tuple(s.dim for s in mpo.sites) != tuple(layout['dimensions']):
        raise ValueError('Match the native MPS and MPO physical dimensions.')
    if (tuple(other['dimensions']) != tuple(layout['dimensions'])
            or tuple(other['mod']) != tuple(layout['mod'])):
        raise ValueError('Match bra/ket physical dimensions and charge conventions.')
    require_double_dtype(mpo.dtype, 'Hamiltonian MPO estimate')
    mod, blocks, bonds = layout['mod'], layout['blocks'], layout['bonds']
    zero = (0,)*len(mod)
    base_dtype = np.result_type(layout['dtype'], other['dtype'], mpo.dtype)
    dtype, item = base_dtype, base_dtype.itemsize
    kernels = []
    for cut in range(length+1):
        w = mpo.get_W(min(cut, length-1))
        leg = w.get_leg('wL' if cut < length else 'wR')
        if tuple(map(int,leg.chinfo.mod)) != mod:
            raise ValueError('Match the native MPS and MPO charge conventions.')
        kernel = _histogram(leg)
        # Native addition merges existing Id channels. This also covers a
        # zero/scalar MPO lacking one of those paths before the energy shift.
        kernel[zero] = kernel.get(zero,0)+2
        for q,n in list(kernel.items()):
            opposite = _add(zero,q,mod,-1)
            kernel[opposite] = max(kernel.get(opposite,0),n)
        kernels.append(kernel)

    total_difference = _add(next(iter(other['blocks'][-1])), next(iter(blocks[-1])), mod, -1)

    def count(i, j, kernel, shift, *, offset=zero, reverse=False):
        # Kernels cover conjugate channels; insertion conventions can reverse
        # the partial product's charge, independently of the physical leg.
        # The right environment instead matches suffix charges. In these
        # prefix coordinates its offset is Q_ket-Q_bra, not an insertion.
        a, b = (other, layout) if reverse else (layout, other)
        return item*max(_outer(a['blocks'][i],b['blocks'][j],a['bonds'][i],b['bonds'][j],
            {_add(_add(q,offset,mod),shift,mod,sign):n for q,n in kernel.items()},mod)
            for sign in (-1,1))

    @lru_cache(maxsize=None)
    def environment(cut, shift=zero):
        return count(cut,cut,kernels[cut],shift)

    @lru_cache(maxsize=None)
    def middle(site, cut, shift=zero):
        return count(site,site+1,_product(layout['physical'][site],kernels[cut],mod),shift)

    site_bytes = [item*max(_entries(layout,i),_entries(other,i)) for i in range(length)]
    arrays = [mpo.get_W(i) for i in range(length)]
    arrays += [s.get_op(name) for s in {id(s):s for s in mpo.sites}.values() for name in s.opnames]
    mpo_bytes = sum(a.size*np.dtype(a.dtype).itemsize for a in {id(a):a for a in arrays}.values())
    centered = []
    for i in range(length):
        w = mpo.get_W(i)
        extra = (2*w.get_leg('wL').ind_len+2*w.get_leg('wR').ind_len+4)*layout['dimensions'][i]**2
        centered.append(int((w.size+extra)*np.dtype(mpo.dtype).itemsize))
    left = [environment(i) for i in range(length+1)]
    right = [count(i,i,kernels[i],zero,offset=total_difference) for i in range(length+1)]
    # Both native updates contract the ket first. A right update retains the
    # bra's right bond and ket's left bond, reversing the intermediate layout
    # and the sign of the suffix-charge offset.
    reverse_offset = _add(zero,total_difference,mod,-1)
    def right_middle(site, cut):
        return count(site,site+1,_product(layout['physical'][site],kernels[cut],mod),
                     zero,offset=reverse_offset,reverse=True)
    left_updates = [_environment_workspace(left[i],left[i+1],site_bytes[i],
                    middle(i,i),middle(i,i+1),centered[i]) for i in range(length)]
    right_updates = [_environment_workspace(right[i],right[i+1],site_bytes[i],
                     right_middle(i,i),right_middle(i,i+1),centered[i]) for i in range(length)]
    suffix_update = [0]*(length+1)
    for i in range(length-1,-1,-1):
        suffix_update[i] = max(right_updates[i],suffix_update[i+1])
    update_peak = max((*left_updates,*right_updates),default=0)
    roots, _, sites, support = mps_moments.product_prefixes(terms, length)
    work, last_lp, first_rp = update_peak, max(roots, default=0), length

    # As in the contraction, recursion must not close over itself and retain
    # the supplied MPO and charge-layout caches after planning has returned.
    def visit(recurse, i, node, shift, working_dtype, held):
        nonlocal work, first_rp, dtype
        while True:
            scale = working_dtype.itemsize//item
            before = scale*environment(i,shift)
            if node.ends:
                first_rp = min(first_rp,i)
                work = max(work,held+before+suffix_update[i],held+2*before+right[i])
            if not node.children:
                return
            a,b = scale*middle(i,i,shift),scale*middle(i,i+1,shift)
            # A completed prefix remains live while one branch expands it;
            # no expanded physical-leg tensor survives into the next site.
            work = max(work,held+2*before+2*scale*site_bytes[i]+a,
                       held+before+2*a+scale*centered[i]+b)
            children = list(node.children.items())
            for position, (name, child) in enumerate(children):
                next_shift, next_dtype = shift, working_dtype
                if name is not None:
                    operator = mpo.sites[i].get_op(name)
                    require_double_dtype(operator.dtype, 'Native Hamiltonian local operator estimate')
                    next_shift = _add(shift,tuple(map(int,operator.qtotal)),mod)
                    next_dtype = np.result_type(working_dtype,operator.dtype)
                    dtype = np.result_type(dtype,next_dtype)
                    work = max(work,held+before+b+3*(next_dtype.itemsize//item)*site_bytes[i]
                               +operator.size*np.dtype(operator.dtype).itemsize)
                next_scale = next_dtype.itemsize//item
                out = next_scale*environment(i+1,next_shift)
                work = max(work,held+before+2*next_scale*middle(i,i+1,shift)
                           +2*next_scale*site_bytes[i]+out)
                if position < len(children)-1:
                    # Only the parent's completed input persists during this
                    # branch. The final child replaces it iteratively.
                    recurse(recurse,i+1,child,next_shift,next_dtype,held+before)
            i, node, shift, working_dtype = i+1,child,next_shift,next_dtype

    for first, node in roots.items():
        visit(visit,first,node,zero,base_dtype,0)
    cache = sum(left[:last_lp+1])+sum(right[first_rp:])
    # The final scalar insertion uses a native full contraction without storing
    # its intermediate environments; the completed energy stage is released.
    environment_peak = max((*left,*right),default=0)
    work = max(work,environment_peak+update_peak,3*environment_peak)
    stages = {'center_mpo':2*sum(centered), 'local_products':work}
    if energy:
        stages['energy'] = 2*environment_peak+update_peak
    resident = layout['payload_bytes']+(0 if shared else other['payload_bytes'])
    return _finish(resident+mpo_bytes,stages,runtime_bytes=runtime_bytes,
        load_workspace_bytes=max(layout['load_workspace_bytes'],other['load_workspace_bytes']),
        stage_resident_bytes={'local_products':sum(centered)+cache},
        method='native_environment_local_products',environment_bytes=cache,
        centered_mpo_bytes=sum(centered),contracted_sites=sites,term_support_sites=support,
        dtype=dtype.name)


def _sum_frame(rows):
    """Shape/charge bound for a canonical native sum, with pre-SVD workspace."""
    first = rows[0]
    length = len(first['dimensions'])
    blocks = [dict(first['blocks'][0])]
    for i in range(1, length):
        row = {}
        for r in rows:
            for charge, population in r['blocks'][i].items():
                row[charge] = row.get(charge, 0)+population
        blocks.append(row)
    blocks.append(dict(first['blocks'][-1]))
    bonds = [1]+[sum(r['bonds'][i] for r in rows) for i in range(1, length)]+[1]
    frame = {**first, 'blocks': blocks, 'bonds': bonds,
             'dtype': np.result_type(*(r['dtype'] for r in rows)).name}
    raw_workspace = _canonical_workspace(frame)
    raw_bytes = _tensor_bytes(frame)+8*sum(bonds)
    physical_bound = _future_blocks(frame, bonds)
    if physical_bound is not None:
        frame['blocks'] = [{q:min(count,physical_bound[i].get(q,0))
                            for q,count in row.items() if physical_bound[i].get(q,0)}
                           for i,row in enumerate(blocks)]
        frame['bonds'] = [min(count,sum(row.values()))
                          for count,row in zip(bonds,frame['blocks'])]
    frame['copy_bytes'] = _tensor_bytes(frame)+8*sum(frame['bonds'])
    return frame, raw_bytes, raw_workspace


def mes_requirements(states, *, region, trunc_params=None, n=2, runtime_bytes=320*2**20):
    """One selected finite-MPS MES objective, including native preparation.

    ``states`` is a sequence of native MPS or native-MPS file paths. ``region``
    contains integer positions in their common chain order. This metadata-only
    estimate takes no physical basis; ``mps_mes.minimize_entropy(states, basis,
    ...)`` owns that measurement input. Match region, n and trunc_params between
    planning and execution. A path estimate does not load tensor amplitudes.

    Bound uncompressed native sums; addition cutoffs can reduce the actual
    result. Input and output working frames are distinct. Prepared source copies
    coexist during frame construction and are released before purity caching.
    n=2 estimates the default quartic purity cache. n=1 estimates native
    Schmidt-Gram construction, coefficient blocks and their repeated SVDs.
    Iterations reuse that workspace: do not sum their peaks or
    reserve both alternative objectives. No solver or future search is included.
    """
    if isinstance(n, bool) or n not in (1, 2):
        raise ValueError('Select n=1 (von Neumann) or n=2 (Renyi-2) for MES search.')
    layouts = [_source(state) for state in states]
    if not layouts:
        raise ValueError('Supply native candidate states or native-MPS paths.')
    first = layouts[0]
    if any(r['dimensions'] != first['dimensions'] or r['physical'] != first['physical'] or
           r['mod'] != first['mod'] or r['blocks'][-1] != first['blocks'][-1] for r in layouts):
        raise ValueError('Estimate native candidates in matching physical coordinates and charge sector.')
    length, q = len(first['dimensions']), len(layouts)
    region = sorted(_factor_indices(region))
    order = region+[i for i in range(length) if i not in region]
    if not region or len(region) == length:
        raise ValueError('Select a nonempty proper cut.')
    prepared, preparation, saved = [], 0, 0
    for source in layouts:
        row, work = _swap(source, order, trunc_params)
        preparation = max(preparation, saved+work['working_copy_bytes']+work['workspace_bytes'])
        prepared.append(row)
        saved += row['copy_bytes']
    gram = max(_overlap_workspace(a, b) for a in prepared for b in prepared)
    preparation = max(preparation, saved+gram)
    frames, frame_bytes, addition = [], 0, 0
    for j in range(q):
        # Inverse of upper Cholesky is upper triangular: column j uses 0..j.
        rows = prepared[:j+1]
        # The completed canonical sum obeys ordinary pure-state Schmidt
        # bounds. Raw add tensors keep duplicate charge slices: zero off-
        # diagonal blocks have no payload (npc.zeros/grid_concat), so their
        # pre-canonical storage is the sum of the two operands, not the dense
        # allowed storage of their combined leg dimensions.
        frame, raw_frame_bytes, raw_workspace = _sum_frame(rows)
        previous = frames[j-1]['copy_bytes'] if j > 1 else 0
        operand = frames[j-1]['copy_bytes'] if j > 1 else rows[0]['copy_bytes']
        assembled = operand+rows[-1]['copy_bytes']
        work = (frame['copy_bytes'] if j == 0 else previous+assembled+
                raw_frame_bytes+raw_workspace)
        addition = max(addition, saved+frame_bytes+work)
        frames.append(frame)
        frame_bytes += frame['copy_bytes']
    pair_workspace = max(_overlap_workspace(a, b) for a in frames for b in frames)
    stages = {'cut_preparation': preparation, 'frame_addition': addition}
    bond, mod, zero = len(region), first['mod'], (0,)*len(first['mod'])
    detail = {}
    if n == 2:
        matrices = [16*_outer(a['blocks'][bond], b['blocks'][bond], a['bonds'][bond], b['bonds'][bond],
                              {zero: 1}, mod) for a in frames for b in frames]
        cache = 2*sum(matrices)+2*q*max(matrices)+16*8*q**4
        stages['purity_cache'] = frame_bytes+cache+pair_workspace
    elif q == 1:
        # No optimization or coefficient cache: native Schmidt probabilities.
        stages['schmidt_entropy_gradient'] = frame_bytes+pair_workspace+32*frames[0]['bonds'][bond]
        detail['schmidt_cache_bytes_upper'] = 0
    else:
        populations = {}
        for frame in frames:
            for charge, count in frame['blocks'][bond].items():
                populations[charge] = populations.get(charge, 0)+count
        total = sum(frame['bonds'][bond] for frame in frames)
        entries = _outer(populations, populations, total, total, {zero: 1}, mod)
        size = min(total, max(populations.values()))
        square = size*size
        dtype = np.result_type(*(frame['dtype'] for frame in frames))
        item = dtype.itemsize
        cache = q*item*entries
        # Native pair contraction first retains two Gram matrices per charge.
        # Processing a charge replaces those matrices by its q coefficient
        # planes. Completed planes and remaining Grams share a q*entries
        # bound (q >= 2); they are not two fully coexisting caches.
        factor = max(_eigh_workspace(size, dtype.name), 3*item*square+8*size)
        construction = max(2*item*entries+pair_workspace,
                           cache+max(factor, 4*item*square))
        # The evaluated complex matrices coexist, while each block's SVD and
        # derivative buffers are released before processing the next block.
        # A failed gesdd can retain its A/U/V in the exception traceback while
        # the ordinary gesvd fallback runs; include that one fallback lifetime.
        decomposition = max(_svd_workspace(size, size, 'complex128'),
            _svd_workspace(size, size, 'complex128', 'gesvd')+48*square+8*size)
        # NumPy promotes a real coefficient block for complex matmul; count
        # that temporary too, rather than assuming a real cache stays real
        # throughout a complex-ray evaluation.
        gradient = max(decomposition, (16*q+64)*square+8*size)
        stages['schmidt_construction'] = frame_bytes+construction
        stages['schmidt_entropy_gradient'] = frame_bytes+cache+16*entries+gradient
        detail['schmidt_cache_bytes_upper'] = cache
    return _finish(sum(r['payload_bytes'] for r in layouts),
        stages,
        runtime_bytes=runtime_bytes,
        load_workspace_bytes=max(r['load_workspace_bytes'] for r in layouts),
        frame_bytes_upper=frame_bytes, n=int(n), **detail,
        scope='One cut and native finite-MPS MES search; no ground-state solve or additional cut.')
