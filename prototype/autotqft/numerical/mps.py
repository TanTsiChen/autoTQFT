"""Native finite MPS solving, data and regional entropy measurements.

TeNPy owns serialization, canonicalization, swaps and tensor contractions.
The physical basis supplies grading to native sites. Total-parity diagnostics
are separate from regional entropy; ordinary cuts do not scan the whole state
to infer a charge already known to the solver.

Native truncation controls (shared by DMRG, swaps and compression):
  chi_max limits retained bond dimension; None removes that limit.
  svd_min discards singular values below its threshold.
  trunc_cut targets a discarded squared weight <= trunc_cut**2.
Constraints act together; a bond cap can prevent reaching the requested cutoff.
TeNPy chooses retained ranks and reports actual truncation. Other native controls,
including chi_min and degeneracy_tol, retain their meaning. See
tenpy.linalg.truncation.truncate for the complete native options.
DMRG requires an explicit chi_max. Rearrangement swaps default to max(state.chi),
with an explicit trunc_params['chi_max'] overriding it; the other defaults stay
native. This is a starting setting, not an accuracy claim. Compare the target
measurements when deciding whether to refine, using the unchanged source MPS.
"""

import json
import math
from copy import copy, deepcopy
from pathlib import Path
import time

import numpy as np

from autotqft.numerical.basis import ProductBasis, charge_parity_weights, _factor_indices
from autotqft.numerical.precision import double_array, require_double_dtype


def _check(state, basis, *, full=False):
    if state.bc != 'finite' or tuple(site.dim for site in state.sites) != basis.dimensions:
        raise ValueError('Supply a finite native MPS in the declared ordered local basis.')
    _check_native(state, full=full)


def _check_native(state, *, full=True):
    """Check payloads at solve/storage boundaries; metadata at measurements."""
    if state.bc != 'finite':
        raise ValueError('Supply a finite native MPS.')
    if not np.isfinite(state.norm):
        raise ValueError('The native MPS norm must be finite.')
    if full:
        state.test_sanity()
    require_double_dtype(state.dtype, 'Native MPS')
    for i in range(state.L):
        tensor = state.get_B(i, form=None)
        require_double_dtype(tensor.dtype, 'MPS tensor')
        if full and any(not np.all(np.isfinite(block)) for block in tensor._data):
            raise ValueError('MPS tensors must contain finite values.')
    for bond in range(state.L+1):
        value = state.get_SL(bond) if bond < state.L else state.get_SR(state.L-1)
        require_double_dtype(value.dtype, 'MPS Schmidt data')
        blocks = value._data if hasattr(value, '_data') else [value]
        if full and any(not np.all(np.isfinite(block)) for block in blocks):
            raise ValueError('MPS Schmidt data must contain finite values.')


def solve_options(options):
    """Copy native run settings, checking explicit sweep/bond limits.

    A solve and its requirement query use these same settings. Other native
    algorithm options are left to TeNPy; this does not choose research precision.
    """
    options = deepcopy(options)
    for value in (options.get('max_sweeps'), options.get('trunc_params', {}).get('chi_max')):
        if type(value) is not int or value < 1:
            raise ValueError('Set explicit positive max_sweeps and trunc_params.chi_max.')
    if 'max_hours' in options and options['max_hours'] != math.inf:
        raise ValueError('Walltime is a review reminder, not a DMRG stop threshold.')
    options['max_hours'] = math.inf
    options.setdefault('N_sweeps_check', 1)
    options.setdefault('max_trunc_err', None)
    return options


def solve(model, initial, *, options, orthogonal_to=None, observer=None, stop_requested=None):
    """One native two-site DMRG run; return (energy, MPS, diagnostics).

    Supply a constructed Hermitian finite MPO model and an actual native initial
    MPS. TeNPy owns the algorithm and options. Select chi_max and max_sweeps
    explicitly; numerical defaults otherwise remain native. See this module's
    help for shared native truncation controls. Supply the initial
    tensors in the MPO's ordered physical coordinates, as for an ED initial
    vector. TeNPy checks charge-leg compatibility during environment construction;
    site-label aliases neither establish nor change physical correspondence.
    An actual basis change must be applied to the tensors before this call.
    The MPO already owns the Hamiltonian's JW strings. Changed couplings are allowed.
    The private working copy uses the MPO's site/operator definitions, also on
    return; no initial tensor, site definition or retained file is changed.

    Optional orthogonal_to is a sequence of native MPS in the same physical
    coordinates and native charge sector, passed to TeNPy's projected solve.
    Other conserved sectors are already orthogonal and need no projection.
    Numerical reference blocks are not copied or changed. Matching their virtual
    boundary charges uses native gauge changes on private metadata when needed;
    otherwise TeNPy's overlap environment can detach its bra from the live working
    MPS. This changes no physical charge or tensor coordinate. Return actual
    absolute overlaps with the final state (including the native stored norms),
    not a claim of orthogonality.
    TeNPy warns when a projected solve reaches nonnegative energy: its projected
    operator has zero directions. An explicit physical constant shift may be
    needed; this operation never silently shifts the Hamiltonian.
    A reference is the supplied variational ray, not a certified eigenstate.
    Orthogonality to an inaccurate reference can leave a stable constrained
    minimum with a nonzero residual for the physical Hamiltonian. Refining a
    reference and reusing the candidate as initialization is an explicit caller
    choice; native targeting does not establish the next spectral index.

    This computes one variational ray, possibly with those explicit constraints.
    Native sweep stability alone does not establish the ground energy,
    multiplicity or observable accuracy. Initial-state search, selection of
    references and further solves remain caller choices. Walltime is a reminder.
    After the native engine returns, canonicalize once for subsequent measurements,
    preserving the represented ray with native renormalization and zero cutoff. This
    does not add optimization sweeps or turn a partial result into convergence.

    ``observer`` receives native local-update and sweep diagnostics without extra
    contractions. ``stop_requested`` is an optional zero-argument callback:
    a true value ends the run at a native sweep checkpoint, then returns the
    current prepared MPS normally for saving and later continuation. For example,
    a command can test an explicit caller-created stop file. This is not a
    walltime rule. Observation failures are counted; control-callback errors
    propagate. A stopped state is not automatically a converged state.
    """
    options = solve_options(options)
    from tenpy.algorithms.dmrg import TwoSiteDMRGEngine
    import tenpy
    _check_native(initial)
    references = [] if orthogonal_to is None else list(orthogonal_to)
    for reference in references:
        _check_native(reference)
    mpo = model.H_MPO
    mpo.test_sanity()
    if mpo.bc != 'finite' or mpo.L != initial.L:
        raise ValueError('The finite MPO and MPS must share their ordered physical sites.')
    require_double_dtype(mpo.dtype, 'DMRG Hamiltonian MPO')
    for i in range(mpo.L):
        tensor = mpo.get_W(i)
        require_double_dtype(tensor.dtype, 'Hamiltonian MPO tensor')
        if any(not np.all(np.isfinite(block)) for block in tensor._data):
            raise ValueError('Hamiltonian MPO tensors must be finite.')
    failures = 0
    started = time.monotonic()

    def observe(phase, **values):
        nonlocal failures
        if observer is not None:
            try:
                observer({'phase': phase, 'elapsed_seconds': time.monotonic()-started, **values})
            except Exception:
                failures += 1

    observe('dmrg_initialize')
    working = initial.copy()
    constraints = []
    for reference in references:
        if reference.outer_virtual_legs() != working.outer_virtual_legs():
            reference = copy(reference)
            reference._B = reference._B[:]
            reference.gauge_total_charge(None, *working.outer_virtual_legs())
        constraints.append(reference)
    requested_stop = False

    class ObservedDMRG(TwoSiteDMRGEngine):
        # These hooks leave all tensor work, iteration and cleanup native.
        def prepare_update_local(self):
            observe('dmrg_local_start', sweep=self.sweeps, site_index=self.i0,
                    move_right=bool(self.move_right))
            return super().prepare_update_local()

        def post_update_local(self, **data):
            result = super().post_update_local(**data)
            observe('dmrg_local_return', sweep=self.sweeps, site_index=self.i0,
                    move_right=bool(self.move_right),
                    energy=self.update_stats['E_total'][-1],
                    lanczos_iterations=data['N'], discarded_weight=float(data['err'].eps))
            return result

        def stopping_criterion(self, iteration_start_time):
            nonlocal requested_stop
            if super().stopping_criterion(iteration_start_time):
                return True
            if self.sweeps > 0 and stop_requested is not None and stop_requested():
                requested_stop = True
                observe('dmrg_stop_requested', sweep=self.sweeps)
                return True
            return False

    engine = ObservedDMRG(working, model, options, orthogonal_to=constraints)
    # Native initialization has checked the charge legs. This changes no tensor
    # coordinate; subsequent named measurements use the current MPO's operators.
    working.sites = list(mpo.sites)

    def progress(current):
        observe('dmrg_sweep', **{key: values[-1] for key, values in current.sweep_stats.items() if values})

    engine.checkpoint.connect(progress)
    native_energy, state = engine.run()
    progress(engine)
    _check_native(state)
    state.canonical_form()
    energy = mpo.expectation_value(state)
    if not np.isfinite(energy) or abs(np.imag(energy)) > 1e-10*max(1., abs(energy)):
        raise FloatingPointError('Invalid Hermitian energy expectation.')
    energy = float(np.real(energy))
    observe('dmrg_return', energy=energy)
    return energy, state, {
        'backend': 'TeNPy TwoSiteDMRGEngine', 'backend_version': tenpy.__version__,
        'native_energy': float(np.real(native_energy)), 'scalar_dtype': np.dtype(state.dtype).name,
        'mps_bonds': list(state.chi), 'physical_charge': state.get_total_charge(only_physical_legs=True).tolist(),
        'options': engine.options.as_dict(), 'sweep_stats': deepcopy(engine.sweep_stats),
        'native_sweep_stable': bool(engine.is_converged()),
        'stopped_by_request': requested_stop,
        'canonical_norm_defect': float(np.linalg.norm(state.norm_test())),
        'reference_overlap_magnitudes': [float(abs(state.overlap(reference))) for reference in references],
        'observation_failures': failures, 'elapsed_seconds': time.monotonic()-started,
        'scope': 'One finite variational MPS; native stability does not establish ground-state or observable accuracy, or fulfillment of supplied orthogonality constraints.'}


def save(path, state, basis):
    """Write the native tensors/sites and physical basis to a new HDF5 file."""
    import h5py
    from tenpy.tools import hdf5_io
    _check(state, basis, full=True)
    with h5py.File(Path(path), 'x') as handle:
        hdf5_io.save_to_hdf5(handle, {'state': state,
                                    'basis': json.dumps(basis.record(), allow_nan=False)})


def storage_bytes(state):
    """Stored native tensor payload, including Schmidt data and site operators.

    Count native charge blocks and each shared tensor object once. This reads
    shapes/dtypes, without gauge conversion, contractions or scans of amplitudes.
    It is resident numeric payload, not a solve/measurement workspace or process
    RSS forecast. Python/charge metadata and allocator overhead remain separate.
    """
    tensors = [state.get_B(i, form=None) for i in range(state.L)]
    tensors += [state.get_SL(0)]+[state.get_SR(i) for i in range(state.L)]
    tensors += [site.get_op(name) for site in {id(s): s for s in state.sites}.values()
                for name in site.opnames]
    return sum(int(t.size)*np.dtype(t.dtype).itemsize
               for t in {id(t): t for t in tensors}.values())


def stored_tensor_bytes(path):
    """Native HDF5 floating tensor payload, without loading or hashing states.

    Read dataset shapes under the native `state` object, including saved site
    operators. Compression/file size is not in-memory tensor size. HDF5 visits
    shared objects once. This is a payload observation, not file validation or
    an upper bound on load/canonicalization/measurement peak memory.
    """
    import h5py
    sizes = []
    with h5py.File(Path(path), 'r') as handle:
        def visit(name, value):
            if isinstance(value, h5py.Dataset) and value.dtype.kind in 'fc':
                sizes.append(int(value.size)*value.dtype.itemsize)
        handle['state'].visititems(visit)
    return sum(sizes)


def overlap(left, left_basis, right, right_basis):
    """Cross-overlaps of explicit native states, including phases and norms.

    Native contractions handle the tensors in their existing charge convention;
    this operation neither reconstructs a full ket nor alters the states.
    """
    if left_basis != right_basis:
        raise ValueError('Contract states in the same ordered physical basis.')
    left, right = list(left), list(right)
    if not left or not right:
        raise ValueError('Select at least one native state on each side.')
    for state in {id(s): s for s in left+right}.values():
        _check(state, left_basis)
    values = [[a.overlap(b) for b in right] for a in left]
    result = double_array(values, 'Native cross-overlap')
    if not np.all(np.isfinite(result)):
        raise ValueError('Native cross-overlap must be finite.')
    return result


def load(path, *, basis=None):
    """Return (native MPS, basis); no energy, solve diagnostics or job is read.

    A standalone native file with a `state` object can be used directly by
    supplying its physical basis. That declaration does not invent a solve or
    require copying the payload. Files written here already retain the basis.
    Prepare the loaded finite MPS once with native canonical_form and its
    defaults (renormalize=True, cutoff=0), preserving the represented ray.
    Native explicit state.norm is unchanged; tensor amplitude is normalized.
    Reuse that state for subsequent measurements; the retained file is never modified.
    """
    import h5py
    from tenpy.tools import hdf5_io
    with h5py.File(Path(path), 'r') as handle:
        if 'basis' in handle:
            retained = ProductBasis(**json.loads(hdf5_io.load_from_hdf5(handle, path='basis')))
            if basis is not None and retained != basis:
                raise ValueError('The supplied physical basis disagrees with the retained basis.')
            basis = retained
        if basis is None:
            raise ValueError('Supply the physical basis for a native file without retained coordinates.')
        state = hdf5_io.load_from_hdf5(handle, path='state', ignore_unknown=False)
    _check(state, basis, full=True)
    state.canonical_form()
    return state, basis


def _emit(observer, phase, **values):
    if observer is not None:
        try:
            observer({'phase': phase, **values})
        except Exception:
            pass


def _charge_parity(state, basis):
    """Definite parity from native charges, without inspecting tensor entries.

    Use a supplied native charge-to-parity map when it represents the declared
    local grading. Otherwise solve the small local equations from the native
    charge labels and physical basis; generic native sites may omit the map.
    None means no such linear map was established; it is not evidence of
    opposite-parity amplitude and does not block the explicitly requested cut.
    """
    if not any(-1 in signs for signs in basis.parities):
        return 1
    first = state.sites[0]
    weights = getattr(first, 'charge_to_JW_parity', None)
    if (weights is not None
            and np.all((state.chinfo.mod == 1) | ((state.chinfo.mod*weights) % 2 == 0))
            and all(np.array_equal(getattr(site, 'charge_to_JW_parity', None), weights)
                    and np.array_equal(site.charge_to_JW_signs(site.leg.to_qflat()), signs)
                    for site, signs in zip(state.sites, basis.parities))):
        return int(first.charge_to_JW_signs(state.get_total_charge(only_physical_legs=True)))
    weights = charge_parity_weights([site.leg.to_qflat() for site in state.sites],
                                   state.chinfo.mod, basis.parities)
    if weights is None:
        return None
    return int(1-2*(state.get_total_charge(only_physical_legs=True) @ weights % 2))


def parity(state, basis):
    """Normalized even/odd weights of one pure ray, independent of any cut.

    Native conserved parity needs only charge metadata. Otherwise use QR of
    the two parity amplitudes: subtraction from a native parity expectation
    would lose tiny minority weights. This explicit diagnostic is not run by
    entropy and applies no physical accept/reject threshold.
    """
    _check(state, basis)
    if state.norm == 0:
        raise ValueError('Parity weights require a nonzero ray.')
    support_parity = _charge_parity(state, basis)
    if support_parity is not None:
        return {'even_weight': float(support_parity == 1),
                'odd_weight': float(support_parity == -1), 'minority_amplitude': 0.}
    if any(form is None for form in state.form) or any(s.ndim != 1 for s in state._S):
        state = state.copy()
        state.canonical_form()
    # Native canonicalization precedes this contraction. Propagate the two
    # parity amplitudes by QR, without cancellation of near-equal expectations.
    factors = [np.ones((1, 1), dtype=state.dtype), np.empty((0, 1), dtype=state.dtype)]
    if any(-1 in signs for signs in basis.parities):
        for i, signs in enumerate(basis.parities):
            tensor = state.get_B(i, form='B').transpose(['vL', 'p', 'vR']).to_ndarray()
            require_double_dtype(tensor.dtype, 'MPS parity tensor')
            local = np.asarray(signs) == -1
            following = []
            for target in (0, 1):
                blocks = [np.einsum('al,lsr->asr', factor, tensor[:, local == (target ^ previous), :],
                                   optimize=True).reshape(-1, tensor.shape[-1])
                          for previous, factor in enumerate(factors)
                          if factor.shape[0] and np.any(local == (target ^ previous))]
                following.append(np.linalg.qr(np.concatenate(blocks, axis=0), mode='r')
                                 if blocks else np.empty((0, tensor.shape[-1]), dtype=state.dtype))
            factors = following
    amplitudes = [float(np.linalg.norm(factor.ravel())) for factor in factors]
    norm = math.hypot(*amplitudes)
    if not math.isfinite(norm) or norm <= 0:
        raise FloatingPointError('Invalid MPS parity norm.')
    even, odd = (amplitude/norm for amplitude in amplitudes)
    return {'even_weight': even**2, 'odd_weight': odd**2,
            'minority_amplitude': min(even, odd)}


def reorder(state, basis, order, *, trunc_params=None, observer=None):
    """Return (native MPS copy, ordered basis, diagnostics) in new coordinates.

    Output site j is input site order[j]. Supply a complete factor permutation;
    for a target physical basis use basis.indices(target.factors).
    This is a passive coordinate change, including fermionic exchange signs,
    not a microscopic symmetry or mapping-class operation. The returned basis
    moves with the tensors. Different MES cuts must be brought to the same
    physical order before native overlap; equal dimensions do not suffice.

    TeNPy owns each graded swap and its SVD. The short adjacent-swap schedule
    exposes progress absent from native permute_sites. No swap gate, tensor
    contraction or truncation algorithm is implemented here.

    Supply a canonically prepared finite MPS, as returned by solve/load or
    native canonical_form(). The source tensors, sites and options stay unchanged;
    the returned copy retains the original site operators in the new order.
    It can be measured/combined with native operations and saved with save().
    Native addition requires compatible physical coordinates, total charges and
    tensor charge gauges. Before adding candidate copies, native
    gauge_total_charge(copy.get_total_charge()) aligns their internal charge
    convention without changing the physical state. This addition preparation
    is separate from rearrangement; overlap/entropy do not require it.

    trunc_params uses the module's native controls. Missing chi_max defaults to
    max(state.chi); explicit None removes that cap, while other omitted controls
    retain native defaults. Return actual settings and discarded weights.
    Truncation changes the candidate ray; normalization or a small canonical
    defect does not certify agreement with the source. Refinement uses the
    unchanged source, not the already truncated copy. There is no entropy,
    optimization, charge conversion or physical symmetry assertion in this call.
    """
    from tenpy.networks.site import Site
    _check(state, basis)
    if state.norm == 0:
        raise ValueError('Rearrangement requires a nonzero ray.')
    if any(form is None for form in state.form) or any(s.ndim != 1 for s in state._S):
        raise ValueError('Prepare the native MPS with canonical_form before rearrangement.')
    order = _factor_indices(order)
    if sorted(order) != list(range(state.L)):
        raise ValueError('Supply a complete permutation of physical factor indices.')
    total = sum(site > other for i, site in enumerate(order) for other in order[i+1:])
    trunc_params = {} if trunc_params is None else deepcopy(trunc_params)
    trunc_params.setdefault('chi_max', int(max(state.chi, default=1)))
    original_sites = state.sites
    done, discarded = 0, 0.
    started = time.monotonic()
    _emit(observer, 'mps_reorder_start', total=total, chi_max=trunc_params['chi_max'])
    try:
        state = state.copy()
        if total:
            # Private native sites supply the declared physical grading. Restore
            # the original operators/labels after the last swap, in the new order.
            state.sites = [Site(site.leg, sort_charge=False,
                                JW=np.diag(np.asarray(signs, dtype=np.float64)))
                           for site, signs in zip(state.sites, basis.parities)]
            remaining = list(range(state.L))
            for target, site in enumerate(order):
                position = remaining.index(site)
                for i in range(position-1, target-1, -1):
                    error = state.swap_sites(i, swap_op='auto', trunc_par=trunc_params)
                    discarded += float(error.eps)
                    done += 1
                    _emit(observer, 'mps_reorder_progress', completed=done, total=total,
                          maximum_bond=int(max(state.chi)), discarded_weight_sum=discarded)
                remaining.insert(target, remaining.pop(position))
            state.sites = [original_sites[i] for i in order]
        if done:
            # Prepare the completed changed chain once with native cutoff=0.
            # Even zero-discard swaps can leave exact-zero Schmidt entries;
            # native overlap changes tensor gauges by dividing by these values.
            # Native canonical_form removes null directions without discarding
            # positive Schmidt values. Identity order needs no preparation.
            _emit(observer, 'mps_reorder_canonicalize')
            state.canonical_form()
        checked = ({'canonical_norm_defect': float(np.linalg.norm(state.norm_test()))}
                   if done else {})
    except Exception:
        _emit(observer, 'mps_reorder_failure', completed=done, total=total,
              elapsed_seconds=time.monotonic()-started)
        raise
    ordered_basis = ProductBasis([basis.factors[i] for i in order],
                                 [basis.states[i] for i in order],
                                 [basis.parities[i] for i in order])
    _emit(observer, 'mps_reorder_return', completed=done, total=total,
          maximum_bond=int(max(state.chi, default=1)), discarded_weight_sum=discarded,
          elapsed_seconds=time.monotonic()-started)
    return state, ordered_basis, {
        'factor_order': list(order), 'adjacent_swaps': done,
        'maximum_bond': int(max(state.chi, default=1)), 'discarded_weight_sum': discarded,
        **checked, 'trunc_params': dict(trunc_params)}


def permute(state, basis, order, *, trunc_params=None, observer=None):
    """Apply an explicit graded physical factor permutation in the SAME basis.

    Output factor j receives input factor order[j]. Unlike passive reorder,
    physical labels and output site operators stay fixed. Mapped factors must
    share local basis states, parity and native charge legs; a change of local
    basis or charge representation is a separate physical operation.

    Return (native MPS copy, unchanged basis, swap diagnostics). TeNPy supplies
    the swaps through reorder, with the same visible truncation controls and
    unchanged-source semantics. This does not establish that the permutation
    is a symmetry or modular generator. Supply its physical geometry/cycle
    interpretation separately. Native apply_local_op/apply_local_term can
    compose additional explicitly specified gates; no gate engine is added.
    """
    _check(state, basis)
    order = _factor_indices(order)
    if sorted(order) != list(range(state.L)):
        raise ValueError('Supply a complete permutation of physical factor indices.')
    for j, i in enumerate(order):
        if basis.states[i] != basis.states[j] or basis.parities[i] != basis.parities[j]:
            raise ValueError('A physical permutation requires matching local bases and grading.')
        state.sites[i].leg.test_equal(state.sites[j].leg)
    changed, _, diagnostics = reorder(state, basis, order,
                                      trunc_params=trunc_params, observer=observer)
    changed.sites = list(state.sites)
    return changed, basis, diagnostics


def prepare_cut(state, basis, *, region, trunc_params=None, observer=None):
    """Prepare a region-first cut through reorder's native swaps and controls.

    Each side preserves its original internal order. The requested region is
    never replaced by its complement, so independently prepared candidates
    have the same coordinates. Return the native copy, its physical basis and
    rearrangement diagnostics, with the selected Schmidt ``bond`` added.
    See reorder for precision, norm, progress and unchanged-source semantics.
    """
    region, complement = basis.partition(region)
    state, ordered_basis, diagnostics = reorder(
        state, basis, region+complement, trunc_params=trunc_params, observer=observer)
    return state, ordered_basis, {**diagnostics, 'bond': len(region)}


def schmidt_spectrum(state, *, bond):
    """Read a finite prefix's Schmidt probabilities and physical charge labels.

    ``bond`` lies strictly inside the chain; the subsystem consists of sites
    ``range(bond)`` in the actual state's order. Supply a canonically prepared
    native finite MPS, as returned by solve/load. For a different physical cut,
    explicitly use prepare_cut first and retain its basis/truncation diagnostics.
    This read performs no swap, contraction, SVD or further truncation.

    Probabilities are the squared native Schmidt values. Entanglement energies
    are -2*log(s) in nats (equivalently -log(p)); an exact zero s gives +infinity.
    Computing from s preserves finite energies when s**2 underflows. Entries retain native
    bond order, including degeneracies and zeros. The nonzero overall state.norm
    does not affect this normalized-ray quantity; probability_sum exposes the
    stored Schmidt normalization without silently repairing it. Form tags alone
    do not certify canonicality: prepare independently changed tensors once
    before measurement, rather than canonicalizing on every read.

    Physical charges sum the native *physical-site* charges on this prefix.
    They include the tensor-qtotal and outer-boundary offsets absent from raw
    virtual-leg labels. Charge names/units and moduli remain native (for example
    SpinHalfSite's conserved Sz is represented as 2*Sz). Without conserved
    charges the array has shape (chi, 0). These are neither transverse momenta
    nor topological-sector labels; spectral degeneracy alone is not phase evidence.
    """
    _check_native(state, full=False)
    bond, = _factor_indices([bond])
    if not 0 < bond < state.L:
        raise ValueError('Select a bond strictly inside the finite chain.')
    if state.norm == 0:
        raise ValueError('A Schmidt spectrum requires a nonzero ray.')
    if any(form is None for form in state.form) or any(s.ndim != 1 for s in state._S):
        raise ValueError('Prepare the native MPS with canonical_form before measuring Schmidt data.')
    values = state.get_SL(bond)
    if (np.iscomplexobj(values) or not np.all(np.isfinite(values))
            or np.any(values < 0) or not np.any(values)):
        raise ValueError('Native Schmidt values must be finite, nonnegative, and not all zero.')
    probabilities = values**2
    with np.errstate(divide='ignore'):
        energies = -2*np.log(values)
    offset = np.zeros(state.chinfo.qnumber, dtype=int)
    for i in range(bond):
        offset += state.get_B(i, form=None).qtotal
    offset -= state.get_B(0, form=None).get_leg('vL').get_charge(0)
    boundary = state.get_B(bond-1, form=None).get_leg('vR')
    charges = state.chinfo.make_valid(offset-boundary.qconj*boundary.to_qflat())
    return {'bond': bond, 'probabilities': probabilities,
            'entanglement_energies': energies, 'physical_charges': charges,
            'charge_names': list(state.chinfo.names),
            'charge_moduli': state.chinfo.mod.tolist(),
            'probability_sum': float(np.sum(probabilities))}


def entropy(state, basis, *, region, n=1, method=None,
            canonical_tolerance=1e-8, trunc_params=None, observer=None):
    """One native entropy of a prepared finite MPS and explicit graded cut.

    region contains integer positions in this state's basis, not the physical
    (cell, site_name) labels stored in basis.factors. Convert a selected set of
    labels with basis.indices(factors); after rearrangement use the returned
    basis for that lookup. The lookup does not qualify the region's topology.

    n=1 is von Neumann entropy; other nonnegative n select native Renyi entropy.
    Values are in nats and ignore the nonzero overall state.norm. solve() and
    load() prepare the native tensors once with canonical_form(); prepare any
    independently constructed/modified MPS likewise before its measurements.
    Form tags alone do not prove canonicality. No measurement session is used.

    method=None uses stored Schmidt values (``bond``) at an applicable chain
    boundary, otherwise native ``segment`` or ``segment2``. The simple default
    compares physical region dimension with endpoint bonds times intervening
    hole dimensions; segment also has TeNPy's native 20-site limit. This is a
    route heuristic, not an allocation estimate or optimality claim. Both native
    contractions preserve charge blocks and introduce no truncation. Explicit
    method selects one of these paths, or ``swap`` for a native rearrangement.

    Ordinary partial trace agrees with the graded cut for bosons, prefixes,
    and contiguous fermionic regions with definite parity proved by native
    charge metadata. Other fermionic cuts use swaps; there is no full-state
    parity scan. A parity-superposed pure ray retains its conditional graded
    entropy, without a physical fermion-entropy claim. parity() is independent.

    trunc_params belongs only to the swap path and uses native truncation options
    (see the module help). chi_max defaults to max(state.chi), the current input
    chain's largest bond, whether trunc_params is omitted, empty or partial.
    Override with trunc_params={'chi_max': measurement_chi}; chi_max=None removes
    the cap. Other omitted controls keep their native defaults. To disable all
    discard constraints explicitly, pass chi_max=None, svd_min=None and
    trunc_cut=None in that dict. chi_max acts on swapped bonds, not every original
    bond. A rearranged cut can require more bond than the input chain; the default
    does not certify accurate entropy. The start event shows chi_max and the
    result retains effective native settings and actual discarded weights.
    The swap path uses prepare_cut's private copy; completed exchanges are
    followed by native canonical preparation. canonical_tolerance checks its measured defect, not physical
    accuracy. Return actual discarded weights, not an entropy-error certificate.
    The source remains unchanged. No spectrum or additional entropy is computed.
    """
    if method not in (None, 'bond', 'segment', 'segment2', 'swap'):
        raise ValueError('Use bond, segment, segment2 or swap for native entropy.')
    if math.isnan(n) or n < 0:
        raise ValueError('Use a nonnegative native Renyi order.')
    if not math.isfinite(canonical_tolerance) or not 0 < canonical_tolerance < 1:
        raise ValueError('Use a positive finite canonical tolerance below one.')
    _check(state, basis)
    if state.norm == 0:
        raise ValueError('Entropy requires a nonzero ray.')
    if any(form is None for form in state.form) or any(s.ndim != 1 for s in state._S):
        raise ValueError('Prepare the native MPS with canonical_form before measuring Schmidt data.')
    region, complement = basis.partition(region)
    contiguous = region[-1]-region[0]+1 == len(region)
    prefix = contiguous and region[0] == 0
    ordinary_trace = (prefix or not any(-1 in signs for signs in basis.parities)
                      or (contiguous and _charge_parity(state, basis) is not None))
    bond = (len(region) if prefix else
            region[0] if contiguous and region[-1] == state.L-1 and ordinary_trace else None)
    if method is None:
        if bond is not None:
            method = 'bond'
        elif not ordinary_trace:
            method = 'swap'
        else:
            dimensions = basis.dimensions
            physical = math.prod(dimensions[i] for i in region)
            boundary = (state.get_SL(region[0]).size*state.get_SR(region[-1]).size
                        *math.prod(dimensions[i] for i in complement if region[0] < i < region[-1]))
            method = 'segment' if len(region) <= 20 and physical <= boundary else 'segment2'
    if method == 'bond' and bond is None:
        raise ValueError('This graded region does not coincide with a stored Schmidt cut.')
    if method in ('segment', 'segment2') and not ordinary_trace:
        raise ValueError('Native partial trace would change this fermionic cut; use method="swap".')
    if trunc_params is not None and method != 'swap':
        raise ValueError('trunc_params belongs to method="swap", not direct native entropy.')
    started = time.monotonic()
    _emit(observer, 'mps_entropy_start', sites=state.L, method=method)
    result = {'region': list(region), 'method': method, 'n': 'infinity' if n == math.inf else n}
    try:
        prepared = state
        if method == 'swap':
            side = region
            swaps = sum(site-i for i, site in enumerate(region))
            complement_swaps = len(region)*len(complement)-swaps
            if complement_swaps < swaps and _charge_parity(state, basis) is not None:
                swaps = complement_swaps
                side, complement = complement, region
            prepared, _, movement = prepare_cut(
                state, basis, region=side, trunc_params=trunc_params, observer=observer)
            result['rearrangement'] = movement
            if movement.get('canonical_norm_defect', 0.) > canonical_tolerance:
                raise FloatingPointError('Rearranged MPS fails the canonical precision check.')
            bond = len(side)
        if method in ('bond', 'swap'):
            values = prepared.get_SL(bond)
            if not np.all(np.isfinite(values)) or not np.any(values):
                raise ValueError('Native Schmidt values must be finite and nonzero.')
            value = prepared.entanglement_entropy(n=n, bonds=[bond])[0]
            result['bond'] = bond
        elif method == 'segment':
            value = state.entanglement_entropy_segment(region, first_site=[0], n=n)[0]
        else:
            value = state.entanglement_entropy_segment2(region, n=n)
        if not np.isfinite(value):
            raise FloatingPointError('Native entropy must be finite.')
    except Exception:
        _emit(observer, 'mps_entropy_failure', elapsed_seconds=time.monotonic()-started)
        raise
    _emit(observer, 'mps_entropy_return', elapsed_seconds=time.monotonic()-started)
    return {**result, 'entropy_nats': float(value)}
