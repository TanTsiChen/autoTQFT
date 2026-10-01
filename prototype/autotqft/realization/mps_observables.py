"""Finite MPS region entropies, candidate-span MES and physical permutations.

TeNPy owns canonicalization, chain inversion, adjacent swaps, overlap environments and sums.
No full ket is constructed. Swaps and sums retain every nonzero singular
value by default; physical-action permutations may explicitly limit the
native SVD bond with recorded approximation diagnostics. Finite measurements do not prove
ground-space completeness, a modular interpretation or thermodynamic order.
"""

import itertools
from functools import lru_cache
import math
import time
from types import SimpleNamespace

import numpy as np
from scipy import linalg

from autotqft.realization import conserved_sectors, mps, observables as obs, topological_observables as topo
from autotqft.realization.matrix_free import ReferenceUnavailable
from autotqft.realization.numerical_precision import MODULAR_INPUT_TOLERANCE, double_array, coordinate_overlap_roundoff, require_double_dtype


def _emit(observer, phase, **values):
    if observer is not None:
        try:
            observer({'phase': phase, **values})
        except Exception:
            pass


def _validate(results, tolerance):
    if not results or not math.isfinite(tolerance) or not 0 < tolerance < 1:
        raise ValueError('Supply finite MPS candidates and a positive tolerance below one.')
    model = results[0].model
    for result in results:
        if (result.model.document != model.document or result.state.bc != 'finite' or
                result.diagnostics.get('sector') != results[0].diagnostics.get('sector')):
            raise ValueError('MPS candidates require the same physical model and native charge sector.')
        require_double_dtype(result.state.dtype, 'MPS measurement state')
    return model


def schmidt_partition(model, region, *, allow_complement=True):
    """Use the pure-state Schmidt side requiring fewer adjacent swaps.

    Stable order within each side preserves the physical chain convention.
    Entropy and purity share the nonzero Schmidt spectrum of either side;
    this does not change a requested region, MES cut or physical action.
    A graded state needs resolved total parity for this equivalence. Callers
    retain the original side for parity-unresolved Schmidt diagnostics.
    """
    region = obs.selected_regions(model, [region])[0]['factor_indices']
    complement = [i for i in range(len(model.assignment)) if i not in region]
    swaps = sum(site-i for i, site in enumerate(region))
    if allow_complement and len(region)*len(complement)-swaps < swaps:
        return complement+list(region), len(complement)
    return list(region)+complement, len(region)


def _swap_plan(state, order, max_bond=None):
    return _swap_layout([int(s.dim) for s in state.sites], list(map(int, state.chi)), order, max_bond=max_bond)


def _sector_cuts(dimensions, sector):
    """Optionally tighten rank estimates when charge counting is cheap.

    Native tensors have exact charge labels. Roundoff can populate every
    allowed Schmidt direction, but cannot create forbidden charge blocks.
    A cheap domain bound chooses whether to try the exact counts. The fixed
    counter threshold is an optimization crossover, never a measurement or
    accuracy limit: expensive domains retain the unrestricted rank bound.
    Neither route uses amplitude thresholds or changes the native tensors.
    """
    if (sector is None or
            conserved_sectors.charge_table_size_bound(dimensions, sector['charges']) >
            conserved_sectors.SCHMIDT_COUNT_CROSSOVER):
        return None

    @lru_cache(None)
    def counts(region):
        return conserved_sectors.schmidt_dimensions(dimensions, sector, list(region), memory_bytes=None)
    return counts


def _layout_workspace(dimensions, bonds, layout):
    """Local canonical QR/SVD, norm checks and the dense parity QR route.

    Native canonicalization sweeps in place. Its local input/reblocking,
    old/new factors and LAPACK workspace coexist, not eight complete chains.
    The decomposition allowance also covers the standard gesvd fallback.
    Parity explicitly expands one site, so its bound intentionally is dense.
    """
    canonical = parity = 0
    for i, d in enumerate(dimensions):
        a, b = bonds[i:i+2]
        entries, squares = a*d*b, max(min(a*d, b)**2, min(a, d*b)**2)
        if layout is not None:
            left, right = layout['bonds'][i:i+2]
            physical, mod = layout['physical'][i], layout['mod']
            rows = mps._charge_product(left, physical, mod)
            negative = {mps._charge_add((0,)*len(mod), q, mod, -1): count for q, count in physical.items()}
            columns = mps._charge_product(right, negative, mod)
            entries = mps._charge_outer_bound(left, right, a, b, physical, mod)
            squares = max(sum(min(rows.get(q, 0), v)**2 for q, v in right.items()),
                          sum(min(columns.get(q, 0), v)**2 for q, v in left.items()))
        canonical = max(canonical, 16*(12*entries+8*squares))
        parity = max(parity, 16*(10*a*d*b+8*(a*a+b*b)))
    return canonical, parity


def _overlap_workspace(dimensions, rows):
    """One native pair contraction at a time, including its cached LP/RP.

    MPS.overlap's finite full_contraction retains one environment chain;
    MES get_LP/get_RP(store=False) uses less. Candidate-pair environments do
    not coexist. MES's retained dense cut matrices are counted separately.
    """
    peak = 0
    for a, b in itertools.product(rows, repeat=2):
        ba, bb = a['bond_bounds'], b['bond_bounds']
        la, lb = a['charge_layout'], b['charge_layout']
        env = [x*y for x, y in zip(ba, bb)]
        intermediate = max(max(ba[i]*d*bb[i+1], bb[i]*d*ba[i+1]) for i, d in enumerate(dimensions))
        if la is not None and lb is not None and la['mod'] == lb['mod'] and la['physical'] == lb['physical']:
            env = [sum(v*y.get(q, 0) for q, v in x.items()) for x, y in zip(la['bonds'], lb['bonds'])]
            intermediate = max(max(
                mps._charge_outer_bound(la['bonds'][i], lb['bonds'][i+1], ba[i], bb[i+1], la['physical'][i], la['mod']),
                mps._charge_outer_bound(lb['bonds'][i], la['bonds'][i+1], bb[i], ba[i+1], la['physical'][i], la['mod']))
                for i in range(len(dimensions)))
        peak = max(peak, 16*(sum(env)+4*max(env)+6*intermediate))
    return peak


def _swap_layout(dimensions, chi, order, sector_cuts=None, *, max_bond=None, charge_layout=None):
    """Bound every intermediate rank of the explicit adjacent-swap sequence."""
    n = len(dimensions)
    if any(type(i) is not int for i in order) or sorted(order) != list(range(n)):
        raise ValueError('Supply a complete physical factor permutation.')
    current, dimensions = list(range(n)), list(dimensions)
    bonds = [1]+list(chi)+[1]
    blocks = [dict(row) for row in charge_layout['bonds']] if charge_layout is not None else None
    physical = [dict(row) for row in charge_layout['physical']] if charge_layout is not None else None
    mod = charge_layout['mod'] if charge_layout is not None else ()
    def tensor(i):
        if blocks is None:
            return bonds[i]*dimensions[i]*bonds[i+1]
        return mps._charge_outer_bound(blocks[i], blocks[i+1], bonds[i], bonds[i+1], physical[i], mod)
    def layout():
        return None if blocks is None else {'mod': mod, 'bonds': blocks, 'physical': physical}
    canonical, parity = _layout_workspace(dimensions, bonds, layout())
    tensor_sizes = [tensor(i) for i in range(n)]
    total_tensor = sum(tensor_sizes)
    largest_tensor, largest_svd, counter_peak, swaps = total_tensor, 0, 0, []
    positions = list(range(n))
    for destination, source in enumerate(order):
        position = positions[source]
        while position > destination:
            i = position-1
            # After swapping, row=(left bond,new left physical), column=(new
            # right physical,right bond). Only an explicit SVD cap limits rank.
            rows, columns = bonds[i]*dimensions[i+1], dimensions[i]*bonds[i+2]
            # With zero truncation a floating SVD can retain roundoff-sized
            # singular values even for a mathematical product state. Forecast
            # native storage, not a smaller exact-arithmetic Kronecker rank.
            rank = min(rows, columns, math.prod(dimensions[:i])*dimensions[i+1],
                       dimensions[i]*math.prod(dimensions[i+2:]))
            if sector_cuts is not None:
                cut = sector_cuts(tuple(sorted(current[:i]+[current[i+1]])))
                rank = min(rank, cut['schmidt_rank_upper_bound'])
                counter_peak = max(counter_peak, cut['estimated_counter_peak_bytes'])
            # Native SVD acts on charge blocks individually. Propagate their
            # allowed ranks, including roundoff-sized singular directions;
            # never assume that an input product state's low rank survives.
            matrix_entries, squared_ranks = rows*columns, min(rows, columns)**2
            next_blocks = None
            if blocks is not None:
                row_blocks = mps._charge_product(blocks[i], physical[i+1], mod)
                negative = {mps._charge_add((0,)*len(mod), q, mod, -1): count
                            for q, count in physical[i].items()}
                column_blocks = mps._charge_product(blocks[i+2], negative, mod)
                next_blocks = {q: min(value, column_blocks[q]) for q, value in row_blocks.items()
                               if column_blocks.get(q, 0)}
                matrix_entries = sum(row_blocks[q]*column_blocks[q] for q in next_blocks)
                squared_ranks = sum(value*value for value in next_blocks.values())
                rank = min(rank, sum(next_blocks.values()))
                if sector_cuts is not None:
                    allowed = {tuple(b['left_charge']): min(b['left_dimension'], b['right_dimension'])
                               for b in cut['blocks']}
                    # Counts use product parity signs; native charge legs use Z2.
                    allowed = {tuple(v if m == 1 else (1-v)//2 for v, m in zip(q, mod)): v
                               for q, v in allowed.items()}
                    next_blocks = {q: min(value, allowed.get(q, 0)) for q, value in next_blocks.items()}
                    next_blocks = {q: value for q, value in next_blocks.items() if value}
                    rank = min(rank, sum(next_blocks.values()))
            largest_svd = max(largest_svd, 16*(12*matrix_entries+8*squared_ranks))
            if max_bond is not None:
                rank = min(rank, max_bond)
            bonds[i+1] = rank
            if blocks is not None:
                blocks[i+1] = {q: min(value, rank) for q, value in next_blocks.items()}
                physical[i], physical[i+1] = physical[i+1], physical[i]
            current[i], current[i+1] = current[i+1], current[i]
            positions[current[i]], positions[current[i+1]] = i, i+1
            dimensions[i], dimensions[i+1] = dimensions[i+1], dimensions[i]
            # Only these two site tensors changed. Rescanning the whole chain
            # after every adjacent swap made planning needlessly quadratic.
            for site in (i, i+1):
                size = tensor(site)
                total_tensor += size-tensor_sizes[site]
                tensor_sizes[site] = size
            largest_tensor = max(largest_tensor, total_tensor)
            # Exactly-zero Schmidt values can trigger native canonicalization
            # after any swap, not only after the final permutation.
            local = None if blocks is None else {'mod': mod, 'bonds': blocks[i:i+3], 'physical': physical[i:i+2]}
            c, p = _layout_workspace(dimensions[i:i+2], bonds[i:i+3], local)
            canonical, parity = max(canonical, c), max(parity, p)
            swaps.append(i)
            position -= 1
    return {'swaps': swaps, 'bond_bounds': bonds, 'dimensions': dimensions,
            'tensor_bytes': 16*largest_tensor, 'svd_workspace_bytes': largest_svd,
            'canonical_workspace_bytes': canonical, 'parity_workspace_bytes': parity,
            'counter_workspace_bytes': counter_peak,
            'charge_layout': None if blocks is None else {'mod': mod, 'bonds': blocks, 'physical': physical}}


def estimate(results, *, orders, superpositions=False):
    """Upper planning margin for sequential exact rearrangement/contractions.

    Uses actual source bonds and worst ranks along this permutation, including
    a sum of candidate bonds for native linear combinations. No full product
    dimension or paper-size target enters this estimate.
    """
    model = _validate(results, 1e-8)
    return estimate_layouts([model.spaces[s].dimension for s in model.assignment],
        [list(map(int, r.state.chi)) for r in results], sum(mps.state_bytes(r.state) for r in results),
        orders=orders, superpositions=superpositions, sector=results[0].diagnostics.get('sector'),
        charge_layouts=[mps.state_charge_layout(r.state) for r in results])


def estimate_layouts(dimensions, bonds, resident, *, orders, superpositions=False, sector=None, charge_layouts=None):
    """The same native contraction estimate, from retained metadata before loading."""
    if not bonds or any(len(row) != len(dimensions)-1 for row in bonds):
        raise ValueError('Finite MPS layouts require one bond between adjacent sites.')
    if not orders:
        orders = [list(range(len(dimensions)))]
    if any(type(i) is not int for order in orders for i in order):
        raise ValueError('Supply a complete physical factor permutation.')
    cuts = _sector_cuts(dimensions, sector)
    charge_layouts = charge_layouts if charge_layouts is not None else [None]*len(bonds)
    if len(charge_layouts) != len(bonds):
        raise ValueError('One native charge layout is required per retained MPS.')
    identity = tuple(range(len(dimensions)))
    original = [_swap_layout(dimensions, row, list(range(len(dimensions))), charge_layout=layout)
                for row, layout in zip(bonds, charge_layouts)]
    # Different regions, notably every chain prefix, can require the same
    # permutation. Their memory maximum is identical; plan it only once.
    plans = [original if order == identity else
             [_swap_layout(dimensions, row, order, cuts, charge_layout=layout)
              for row, layout in zip(bonds, charge_layouts)]
             for order in dict.fromkeys(tuple(order) for order in orders)]
    source_copy = sum(p['tensor_bytes'] for p in original)
    workspace, prepared, peak, recycled = 0, 0, 0, 0
    q = len(bonds)
    for rows in plans:
        saved = sum(p['tensor_bytes'] for p in rows)
        prepared = max(prepared, saved)
        recycled = max(recycled, max((p['tensor_bytes'] for p in rows if p['swaps']), default=0))
        local = max(max(p['svd_workspace_bytes'], p['counter_workspace_bytes'],
                        p['canonical_workspace_bytes']) for p in rows)
        ordered_dimensions = rows[0]['dimensions']
        # Ordinary region entropy reads Schmidt values after canonicalization;
        # it does not form candidate-pair overlap environments.
        overlap = _overlap_workspace(ordered_dimensions, rows) if superpositions else 0
        # Region entropies retain the original canonical source and only the
        # current rearranged copy; MES retains one rearranged copy per candidate.
        preparation = saved+local+(0 if superpositions else source_copy)
        contraction = saved+overlap
        initial_parity = max(p['parity_workspace_bytes'] for p in original)
        stage = max(preparation, contraction, initial_parity)
        workspace = max(workspace, local, overlap, initial_parity)
        if superpositions:
            combined_bonds = [1]+[sum(p['bond_bounds'][i] for p in rows)
                                  for i in range(1, len(dimensions))]+[1]
            combined_layout = None
            if all(p['charge_layout'] is not None for p in rows):
                first = rows[0]['charge_layout']
                summed = [dict(first['bonds'][0])]
                for i in range(1, len(dimensions)):
                    block = {}
                    for row in rows:
                        for charge, value in row['charge_layout']['bonds'][i].items():
                            block[charge] = block.get(charge, 0)+value
                    summed.append(block)
                summed.append(dict(first['bonds'][-1]))
                combined_layout = {'mod': first['mod'], 'bonds': summed, 'physical': first['physical']}
            combined = _swap_layout(ordered_dimensions, combined_bonds[1:-1],
                list(range(len(dimensions))), charge_layout=combined_layout)
            recycled = max(recycled, combined['tensor_bytes'])
            # Native add retains its previous sum, assembled Bs and the new
            # MPS's deep copy during canonicalization. These are three chains,
            # not twelve. Parity inspection follows the completed addition.
            addition = max(3*combined['tensor_bytes']+combined['canonical_workspace_bytes'],
                           combined['tensor_bytes']+combined['parity_workspace_bytes'])
            # Purity construction really stores dense q-by-q cut matrices.
            # The cut need not have the largest bond; using that cut's maximum
            # over the chain covers any region selected by this layout API.
            total_bond = max(sum(p['bond_bounds'][i] for p in rows) for i in range(len(dimensions)+1))
            matrices = 16*(2*total_bond**2+4*max(max(p['bond_bounds']) for p in rows)**2+8*q**4)
            stage = max(stage, saved+max(addition+128*q**4, matrices+overlap))
            workspace = max(workspace, addition, matrices+overlap)
            if q > 1:
                # Ill-conditioned candidate coordinates need native sums
                # before the quartic purity contraction. These working MPS
                # coexist only during cache construction, not during search.
                working = q*combined['tensor_bytes']
                native_sums = (q-1)*combined['tensor_bytes']+addition
                working_overlap = _overlap_workspace(ordered_dimensions, [combined]*q)
                working_bond = max(combined['bond_bounds'])
                cache = 16*((2*q*q+4)*working_bond**2+8*q**4)
                stable_cache = max(native_sums, working+working_overlap+cache)
                stage = max(stage, saved+stable_cache)
                workspace = max(workspace, stable_cache)
        peak = max(peak, stage)
    # Native/allocator pages can remain resident across changing block shapes.
    # Large retained-state traces require room for one recycled working-chain
    # footprint, in addition to the shared 25% margin. Count it once across all
    # sequential regions/candidates, not as live states or once per swap.
    base = mps.RUNTIME_ALLOWANCE_BYTES+resident+peak+recycled
    return {'estimated_peak_bytes': (5*base+3)//4, 'retained_state_bytes': resident,
            'prepared_state_bytes_upper': prepared, 'workspace_bytes_upper': workspace,
            'recycled_workspace_allowance_bytes': recycled,
            'scalar_dtype_bound': 'complex128',
            'charge_blocks_counted': all(layout is not None for layout in charge_layouts),
            'scope': 'Peak of sequential native preparation, contractions and optional uncompressed sums; explicit live MPS copies, local QR/SVD, charge-block environments and dense parity/purity arrays. Complex-double upper bound and allocator margin, not an RSS guarantee.'}


def _allocation(results, orders, memory_bytes, *, superpositions=False):
    cost = estimate(results, orders=orders, superpositions=superpositions)
    return cost


def _prepare(result, order, *, observer=None, state=None, max_bond=None, canonical_input=False):
    """Copy and rearrange, optionally reusing this call's canonical source."""
    from tenpy.linalg import np_conserved as npc

    started = time.monotonic()
    normalize_input = state is None
    source = result.state if state is None else state
    parities = [result.model.spaces[s].parities for s in result.model.assignment]
    plan = _swap_plan(source, order, max_bond)
    _emit(observer, 'mps_region_start', total=len(plan['swaps']))
    discarded = 0.
    try:
        state = source.copy()
        # The original remains immutable, including its gauge and norm.
        if not canonical_input:
            state.canonical_form_finite(renormalize=False, cutoff=0.)
        if normalize_input:
            state.norm = 1.
        current = list(range(state.L))
        for completed, i in enumerate(plan['swaps'], 1):
            left, right = state.sites[i:i+2]
            signs = 1.-2.*np.outer(np.asarray(parities[current[i]]) == -1,
                                  np.asarray(parities[current[i+1]]) == -1)
            swap = None
            if np.any(signs < 0):
                swap = npc.Array.from_ndarray(np.diag(signs.ravel()).reshape(left.dim, right.dim, left.dim, right.dim),
                    [left.leg, right.leg, left.leg.conj(), right.leg.conj()],
                    labels=['p1', 'p0', 'p0*', 'p1*'], cutoff=0.)
            error = state.swap_sites(i, swap_op=swap,
                trunc_par={'chi_max': max_bond, 'svd_min': None, 'trunc_cut': None})
            # Native swap truncation retains exact null legs when disabled;
            # get_B(form='A') would subsequently divide by those zeros. Native
            # canonical SVD with cutoff=0 removes exactly zero singular values.
            if np.any(state.get_SR(i) == 0):
                state.canonical_form_finite(renormalize=False, cutoff=0.)
            discarded += float(error.eps)
            current[i], current[i+1] = current[i+1], current[i]
            _emit(observer, 'mps_region_progress', completed=completed, total=len(plan['swaps']),
                  maximum_bond=int(max(state.chi)), discarded_weight_sum=discarded)
        if discarded > 0:
            # Native truncated swaps can leave gauge errors. Restore the gauge
            # without further truncation or a repair of the physical norm.
            state.canonical_form_finite(renormalize=False, cutoff=0.)
    except Exception:
        _emit(observer, 'mps_region_failure', elapsed_seconds=time.monotonic()-started)
        raise
    if current != list(order) or not math.isfinite(discarded):
        raise FloatingPointError('Invalid MPS physical rearrangement.')
    defect = float(np.linalg.norm(state.norm_test()))
    _emit(observer, 'mps_region_return', completed=len(plan['swaps']), total=len(plan['swaps']),
          elapsed_seconds=time.monotonic()-started, canonical_norm_defect=defect)
    return state, {'factor_order': list(order), 'adjacent_swaps': len(plan['swaps']),
                   'maximum_bond': int(max(state.chi)), 'discarded_weight_sum': discarded,
                   'canonical_norm_defect': defect,
                   'truncation': ('all nonzero singular values retained' if max_bond is None else
                                  {'native_chi_max': max_bond, 'svd_min': None, 'trunc_cut': None})}


def parity(result, *, tolerance=1e-8, factor_order=None):
    """Direct sector amplitudes, without subtracting nearly equal expectations.

    A QR factor retains the norm of each prefix-parity component while its
    row count never exceeds the current bond. Only one native site tensor is
    expanded; no physical ket, density matrix or projected source is formed.
    Standard double-precision QR avoids squaring the condition number in a
    density-environment contraction. Workspace is covered by ``estimate``'s
    dense bond/tensor allowance. ``factor_order`` follows an already rearranged
    native state; local parity definitions stay bound to physical factors.
    """
    _validate([result], tolerance)
    order = list(range(len(result.model.assignment))) if factor_order is None else list(factor_order)
    if any(type(i) is not int for i in order) or sorted(order) != list(range(len(result.model.assignment))):
        raise ValueError('MPS parity requires a complete physical factor permutation.')
    parities = [result.model.spaces[result.model.assignment[i]].parities for i in order]
    amplitudes = [1., 0.]
    if any(-1 in p for p in parities):
        factors = [np.ones((1, 1), dtype=result.state.dtype),
                   np.empty((0, 1), dtype=result.state.dtype)]
        for i, signs in enumerate(parities):
            tensor = result.state.get_B(i, form='B').transpose(['vL', 'p', 'vR']).to_ndarray()
            require_double_dtype(tensor.dtype, 'MPS parity tensor')
            local = np.asarray(signs) == -1
            next_factors = []
            for target in (0, 1):
                blocks = [np.einsum('al,lsr->asr', factor, tensor[:, local == (target ^ previous), :],
                                   optimize=True).reshape(-1, tensor.shape[-1])
                          for previous, factor in enumerate(factors)
                          if factor.shape[0] and np.any(local == (target ^ previous))]
                next_factors.append(np.linalg.qr(np.concatenate(blocks, axis=0), mode='r')
                                    if blocks else np.empty((0, tensor.shape[-1]), dtype=tensor.dtype))
            factors = next_factors
        amplitudes = [float(linalg.norm(factor.ravel())) for factor in factors]
    norm = math.hypot(*amplitudes)
    if not math.isfinite(norm) or norm <= 0:
        raise FloatingPointError('MPS parity state normalization failed.')
    even, odd = (amplitude/norm for amplitude in amplitudes)
    minority = min(even, odd)
    resolved = minority <= tolerance
    return {'status': 'resolved' if resolved else 'mixed',
            'value': (1 if even >= odd else -1) if resolved else None,
            'expectation_real': even**2-odd**2, 'expectation_imaginary': 0.,
            'even_weight': even**2, 'odd_weight': odd**2,
            'minority_amplitude': minority, 'amplitude_tolerance': tolerance}


def entanglement(result, *, regions, memory_bytes, tolerance=1e-8, observer=None):
    model = _validate([result], tolerance)
    regions = [r['factor_indices'] for r in obs.selected_regions(model, regions)]
    partitions = [schmidt_partition(model, region) for region in regions]
    physical_parity = parity(result, tolerance=tolerance)
    applicable = physical_parity['status'] != 'mixed'
    if not applicable:
        partitions = [schmidt_partition(model, region, allow_complement=False) for region in regions]
    orders = [order for order, _ in partitions]
    cost = _allocation([result], orders, memory_bytes)
    identity = list(range(result.state.L))
    defect = float(np.linalg.norm(result.state.norm_test())) if identity in orders else None
    # Several regions of one state share its initial canonicalization. Keep
    # each graded rearrangement independent, with no density-matrix shortcut.
    repeated_preparation = sum(order != identity or defect > tolerance for order in orders) > 1
    canonical = canonical_movement = None
    if repeated_preparation:
        canonical, canonical_movement = _prepare(result, identity, observer=observer)
    rows = []
    for region, (order, cut) in zip(regions, partitions):
        # An already canonical chain prefix needs only its saved Schmidt
        # values. Share the physical/parity semantics with general regions.
        if order == identity and defect <= tolerance:
            state = result.state
            movement = {'factor_order': order, 'adjacent_swaps': 0,
                'maximum_bond': int(max(state.chi)), 'discarded_weight_sum': 0.,
                'canonical_norm_defect': defect, 'truncation': 'all nonzero singular values retained'}
        elif canonical is not None and order == identity:
            state, movement = canonical, dict(canonical_movement)
        elif canonical is not None:
            state, movement = _prepare(result, order, observer=observer, state=canonical, canonical_input=True)
        else:
            state, movement = _prepare(result, order, observer=observer)
        if movement['canonical_norm_defect'] > tolerance:
            raise FloatingPointError('Rearranged MPS is not canonical at the requested precision.')
        movement['schmidt_factor_indices'] = order[:cut]
        probabilities = double_array(state.get_SR(cut-1), 'MPS Schmidt values', real=True)**2
        data = obs.schmidt_probabilities(np.sort(probabilities)[::-1], tolerance)
        normalization = data.pop('normalization_correction')
        rows.append({'factor_indices': list(region),
                     'status': 'computed' if applicable else 'diagnostic_only_parity_mixed',
                     **(data if applicable else {key: None for key in data}),
                     **({} if applicable else {'schmidt_diagnostic': data}),
                     'normalization_correction': normalization, 'rearrangement': movement,
                     'spectrum_scope': 'native Schmidt values; omitted ambient eigenvalues are zero'})
        del state  # Release this region before preparing the next one.
    return {'status': 'computed', 'regions': rows, 'resource_estimate': cost,
            'parity': physical_parity,
            'parity_criterion': 'minority-sector amplitude <= state tolerance; no source projection',
            'scope': 'Physical-region Schmidt spectra in graded chain coordinates; no TEE or phase inference.'}


def tee(result, *, regions, construction, memory_bytes, tolerance=1e-8, observer=None):
    supports = topo.subtraction_regions(result.model, regions, construction)
    measured = entanglement(result, regions=[r for r, _ in supports], memory_bytes=memory_bytes,
                            tolerance=tolerance, observer=observer)
    entropies = {tuple(row['factor_indices']): row.get('schmidt_diagnostic', row)['entropy_nats']
                for row in measured['regions']}
    answer = topo.entropy_subtraction(result.model, [measured['parity']],
        lambda region: [entropies[tuple(region)]], regions=regions, construction=construction)
    answer.update(region_measurements=measured['regions'], resource_estimate=measured['resource_estimate'],
                  state_accuracy_scope='DMRG state accuracy is an input obligation; exact contractions do not certify the state or length-scale regime.')
    return answer


def _gram(states, observer=None):
    q = len(states)
    started = time.monotonic()
    _emit(observer, 'mps_gram_start', total=q*q)
    try:
        gram = np.empty((q, q), np.complex128)
        for i, bra in enumerate(states):
            for j, ket in enumerate(states):
                gram[i, j] = bra.overlap(ket)
                _emit(observer, 'mps_gram_progress', completed=i*q+j+1, total=q*q)
    except Exception:
        _emit(observer, 'mps_gram_failure', elapsed_seconds=time.monotonic()-started)
        raise
    _emit(observer, 'mps_gram_return', completed=q*q, total=q*q,
          elapsed_seconds=time.monotonic()-started)
    return gram


def _whitening(gram, tolerance):
    if np.linalg.norm(gram-gram.conj().T, 'fro') > tolerance:
        raise ValueError('MPS candidate Gram matrix is not Hermitian.')
    weights, vectors = linalg.eigh(gram)
    # No state is silently dropped. Gram conditioning, not candidate count,
    # determines whether these variational trials define a usable span.
    if weights[0] <= max(tolerance*tolerance, 128*np.finfo(np.float64).eps*weights[-1]):
        raise ReferenceUnavailable('MPS candidate span is linearly dependent or unresolved in double precision.')
    coefficients = vectors/np.sqrt(weights)[None, :]
    if np.linalg.norm(coefficients.conj().T @ gram @ coefficients-np.eye(len(weights)), 'fro') > tolerance:
        raise ReferenceUnavailable('MPS candidate orthonormalization is unresolved at the requested precision.')
    return coefficients, weights


def _combination(states, coefficients):
    selected = [(state, value) for state, value in zip(states, coefficients) if value != 0]
    if not selected:
        raise ValueError('An MPS combination must be nonzero.')
    state, value = selected[0]
    combined = state.copy()
    # Native norm is real and positive; put an arbitrary complex phase on a
    # tensor while retaining the scalar magnitude in the norm.
    combined.set_B(0, combined.get_B(0)*value, form=None)
    combined.canonical_form_finite(renormalize=False, cutoff=0.)
    for state, value in selected[1:]:
        combined = combined.add(state, 1., value, cutoff=0.)
    return combined


def product_diagnostics(results, *, products, memory_bytes, tolerance=1e-8, observer=None, coefficients=None):
    """Full candidate operator matrices and basis-independent span contrasts.

    Equal diagonal expectations do not imply local indistinguishability.
    Report the actual Gram metric and all transition elements. Dependent or
    unresolved candidates retain raw measurements without inventing a q-state
    ensemble. Only selected physical probes are assessed, never a phase.
    """
    model = _validate(results, tolerance)
    obs.selected_products(model, products)
    q = len(results)
    record_allowance = (len(products)+1)*(2048+2048*q*q)
    allocation = memory_bytes
    cost = _allocation(results, [], allocation)
    gram = _gram([r.state for r in results], observer=observer)
    norms = np.diag(gram).real
    if not np.all(np.isfinite(norms)) or np.any(norms <= 0):
        raise FloatingPointError('Invalid MPS candidate normalization.')
    gram = gram/np.sqrt(norms[:, None]*norms[None, :])
    selection = None
    if coefficients is not None:
        coefficients = double_array(coefficients, 'MPS product coefficients')
        selection = obs.coefficient_selection(gram, coefficients)
        gram = coefficients.conj().T @ gram @ coefficients
        q = coefficients.shape[1]
    frame, reason = None, None
    try:
        frame, weights = _whitening(gram, tolerance)
    except ReferenceUnavailable as exc:
        weights, reason = linalg.eigvalsh(gram), str(exc)
    rows = []
    peak = cost['estimated_peak_bytes']

    @lru_cache(maxsize=obs.product_cache_capacity(products, q))
    def matrix_for_word(word):
        nonlocal peak
        operands = [{'factor_index': i, 'operator': name} for i, name in word]
        value, estimate = mps.operator_matrix(results, operands, memory_bytes=allocation,
                                              observer=observer, norms=norms)
        peak = max(peak, estimate['estimated_peak_bytes'])
        return value if coefficients is None else coefficients.conj().T @ value @ coefficients

    for probe in products:
        words = [tuple((o['factor_index'], o['operator']) for o in probe['operators'])]
        split = probe.get('connected_split')
        if split is not None:
            words += [words[0][:split], words[0][split:]]
        values = [matrix_for_word(word) for word in words]
        value = values[0]
        row = {'operators': probe['operators'], 'connected_split': split,
               'candidate_matrix': obs.matrix_record(value),
               'candidate_expectations': obs.matrix_record(np.diag(value)),
               'orthonormal_span_matrix': None, 'mean_over_span': None,
               'scalar_deviation_frobenius': None}
        if split is not None:
            row['connected_per_candidate'] = obs.matrix_record(np.diag(value)-np.diag(values[1])*np.diag(values[2]))
            row['connected_over_span'] = None
        if frame is not None:
            projected = [frame.conj().T @ v @ frame for v in values]
            mean = np.trace(projected[0])/q
            row.update(orthonormal_span_matrix=obs.matrix_record(projected[0]),
                       mean_over_span=obs.matrix_record(np.asarray(mean)),
                       scalar_deviation_frobenius=float(np.linalg.norm(projected[0]-mean*np.eye(q), 'fro')))
            if split is not None:
                row['connected_over_span'] = obs.matrix_record(np.asarray(
                    mean-np.trace(projected[1])*np.trace(projected[2])/(q*q)))
        rows.append(row)
    return {'status': 'computed' if frame is not None else 'candidate_span_unresolved',
            **({'state_selection': selection} if selection is not None else {}),
            'source_count': q, 'candidate_gram_matrix': obs.matrix_record(gram),
            'candidate_gram_eigenvalues': weights.tolist(), 'candidate_span_reason': reason,
            'orthonormal_frame_coefficients': None if frame is None else obs.matrix_record(frame),
            'products': rows, 'resource_estimate': {'estimated_peak_bytes': peak+record_allowance,
                'record_allowance_bytes': record_allowance, 'retained_state_bytes': cost['retained_state_bytes']},
            'coefficient_convention': 'original normalized MPS candidates; scalar products use candidate_gram_matrix',
            'scope': 'Full ordered-word matrix elements on supplied variational candidates. Scalar deviations test only the selected probes in a resolved span; no ground-space completeness, general local-indistinguishability or phase certificate.'}


def selected_entanglement(results, coefficients, *, regions, memory_bytes, construction=None, observer=None):
    """Measure retained coherent columns by native sums, one column at a time.

    Preserve the original normalized rays and their metric. A native sum can
    increase the bond dimension; it is a contraction, never another DMRG solve.
    """
    from dataclasses import replace
    model = _validate(results, MODULAR_INPUT_TOLERANCE)
    regions = [r['factor_indices'] for r in obs.selected_regions(model, regions)]
    supports = ([r for r, _ in topo.subtraction_regions(model, regions, construction)]
                if construction is not None else regions)
    orders = [schmidt_partition(model, r, allow_complement=False)[0] for r in supports]
    cost = _allocation(results, orders, memory_bytes, superpositions=True)
    identity = list(range(results[0].state.L))
    sources = [_prepare(r, identity, observer=observer)[0] for r in results]
    resident = sum(mps.state_bytes(r.state) for r in results) + sum(mps.state_bytes(s) for s in sources)
    coefficients = double_array(coefficients, 'MPS entropy coefficients')
    selection = obs.coefficient_selection(_gram(sources, observer=observer), coefficients)
    observations = []
    for index in range(coefficients.shape[1]):
        state = _combination(sources, coefficients[:, index])
        if abs(state.norm-1.) > MODULAR_INPUT_TOLERANCE:
            raise FloatingPointError('Native sum changed the selected physical normalization.')
        column = replace(results[0], state=state, energy=None)
        measured = entanglement(column, regions=supports, memory_bytes=memory_bytes, observer=observer)
        cost['estimated_peak_bytes'] = max(cost['estimated_peak_bytes'],
            measured['resource_estimate']['estimated_peak_bytes'] + resident)
        observations.append(measured)
        del column, state
    region_rows = [{'factor_indices': r,
                    'states': [{'state_index': i+1, **v['regions'][j]} for i, v in enumerate(observations)]}
                   for j, r in enumerate(supports)]
    parities = [v['parity'] for v in observations]
    if construction is None:
        answer = {'status': 'computed', 'regions': region_rows, 'parities': parities,
                  'scope': 'Native Schmidt measurements of retained coherent columns; no phase inference.'}
    else:
        by_region = {tuple(r): j for j, r in enumerate(supports)}
        def entropies(region):
            rows = region_rows[by_region[tuple(region)]]['states']
            return [row.get('schmidt_diagnostic', row)['entropy_nats'] for row in rows]
        answer = topo.entropy_subtraction(model, parities, entropies, regions=regions, construction=construction)
        answer['region_measurements'] = region_rows
    answer.update(resource_estimate=cost, state_selection=selection)
    return answer


class PurityFunctional(topo.PurityFunctional):
    """q^4 purity from native left/right Schmidt cross-overlap environments.

    Tr(rho_ij rho_kl) = Tr(R_ij L_jk R_kl L_li), with Schmidt weights
    included in each R. This contracts bond matrices, never a physical RDM or
    ket. Direct checks instead form an exact native MPS sum and read its SVD.
    Candidate consistency uses state_tolerance independently of optimization.
    """

    def __init__(self, results, region, *, memory_bytes, state_tolerance=1e-8, observer=None):
        from tenpy.networks.mps import MPSEnvironment

        model = _validate(results, state_tolerance)
        order, cut = schmidt_partition(model, region)
        cost = _allocation(results, [order], memory_bytes, superpositions=True)
        parities = [parity(r, tolerance=state_tolerance) for r in results]
        if any(p['status'] == 'mixed' for p in parities) or len({p['value'] for p in parities}) != 1:
            raise ReferenceUnavailable('MPS MES requires a resolved common physical total parity.')
        prepared = [_prepare(r, order, observer=observer) for r in results]
        self.states = [p[0] for p in prepared]
        self.movements = [p[1] for p in prepared]
        for movement in self.movements:
            movement['schmidt_factor_indices'] = order[:cut]
        if max(p['canonical_norm_defect'] for p in self.movements) > state_tolerance:
            raise FloatingPointError('MPS candidate canonical precision is unresolved.')
        self.count, self.cut, self.estimated_peak_bytes = len(results), cut, cost['estimated_peak_bytes']
        self.state_tolerance = state_tolerance
        q, left, right = self.count, {}, {}
        _emit(observer, 'mes_contraction_start', columns=q, total=q*q)
        try:
            self.gram = _gram(self.states)
            self.coefficients, self.gram_eigenvalues = _whitening(self.gram, state_tolerance)
            # Nearly parallel candidates can amplify a small minority sector
            # when normalized. A triangle bound avoids unnecessary native sums;
            # when inconclusive, check the actual orthonormal column, not the
            # bound alone. The existing superposition estimate covers this work.
            minority_bounds = np.asarray([p['minority_amplitude'] for p in parities]) @ np.abs(self.coefficients)
            for column in np.flatnonzero(minority_bounds > state_tolerance):
                state = _combination(self.states, self.coefficients[:, column])
                result = SimpleNamespace(model=model, state=state, diagnostics=results[0].diagnostics)
                checked = parity(result, tolerance=state_tolerance, factor_order=order)
                if checked['status'] == 'mixed' or checked['value'] != parities[0]['value']:
                    raise ReferenceUnavailable('MPS MES requires resolved common physical total parity after candidate orthonormalization.')
                # The orthonormal-column check is finished before retaining
                # dense pair-cut matrices; do not keep its enlarged sum alive.
                del state, result
            # Build the quartic cache in an orthonormal physical frame. Even
            # moderate nonorthogonality amplifies cancellation in a quartic
            # whitening enough to invent curvature on a flat entropy manifold.
            # Resolve that cancellation with native MPS sums *before* caching;
            # only an already orthonormal frame can skip this construction.
            # This is a representation choice, never an optimizer/physics gate.
            self.cache_rebased = (np.linalg.norm(self.gram-np.eye(q)) >
                64*np.finfo(np.float64).eps*q*max(1., np.linalg.norm(self.gram)))
            cache_states, c = self.states, self.coefficients
            if self.cache_rebased:
                cache_states = [_combination(self.states, c[:, i]) for i in range(q)]
                norms = np.asarray([s.norm for s in cache_states], np.float64)
                if not np.all(np.isfinite(norms)) or np.any(norms <= 0):
                    raise FloatingPointError('Invalid native working-basis normalization.')
                self.coefficients = self.coefficients/norms[None, :]
                for state in cache_states:
                    state.norm = 1.
                # Native sums resolved the original cancellations at tensor
                # level. The remaining whitening is well conditioned.
                c, _ = _whitening(_gram(cache_states), state_tolerance)
                self.coefficients = self.coefficients @ c
            singular = [double_array(s.get_SR(self.cut-1), 'Schmidt values', real=True) for s in cache_states]
            for i, j in itertools.product(range(q), repeat=2):
                env = MPSEnvironment(cache_states[j], cache_states[i])
                left[j, i] = env.get_LP(self.cut, store=False).transpose(['vR*', 'vR']).to_ndarray()
                right[i, j] = (env.get_RP(self.cut-1, store=False).transpose(['vL', 'vL*']).to_ndarray()
                               * singular[i][:, None]*singular[j][None, :])
                _emit(observer, 'mes_contraction_progress', completed=i*q+j+1, total=q*q)
            tensor = np.empty((q,)*4, np.complex128)
            for i, j, k, ell in itertools.product(range(q), repeat=4):
                tensor[i, j, k, ell] = np.trace(right[i, j] @ left[j, k] @ right[k, ell] @ left[ell, i])
            self.tensor = np.einsum('ia,jb,kc,ld,ijkl->abcd', c, c.conj(), c, c.conj(), tensor, optimize=True)
        except Exception:
            _emit(observer, 'mes_contraction_failure')
            raise
        _emit(observer, 'mes_contraction_return', completed=q*q, total=q*q)

    def direct(self, coefficients):
        combined = _combination(self.states, self.coefficients @ coefficients)
        if not math.isfinite(combined.norm) or abs(combined.norm**2-1) > self.state_tolerance:
            raise ReferenceUnavailable('Direct MPS combination normalization is unresolved at the requested precision.')
        probabilities = double_array(combined.get_SR(self.cut-1), 'Combination Schmidt values', real=True)**2
        probabilities /= np.sum(probabilities)
        return float(probabilities @ probabilities)


def mes(results, *, region, starts, seed, memory_bytes, tolerance=1e-8, max_iterations=400, observer=None):
    # Optimizer accuracy cannot relax candidate-state or contraction checks.
    objective = PurityFunctional(results, region, memory_bytes=memory_bytes, observer=observer)
    measured = topo.mes_search(objective, region=region, starts=starts, seed=seed,
        memory_bytes=memory_bytes, tolerance=tolerance, max_iterations=max_iterations, observer=observer)
    # Report all minima in the original normalized MPS candidate coordinates.
    # Only the input span is orthonormalized; minima are never repaired.
    for row in measured['attempts']+measured['minima']+measured['bases']:
        stored = row['coefficients']
        c = np.asarray(stored['real'], np.float64)+1j*np.asarray(stored['imaginary'], np.float64)
        row['coefficients'] = obs.matrix_record(objective.coefficients @ c)
    measured.update(candidate_gram_matrix=obs.matrix_record(objective.gram),
        candidate_state_tolerance=objective.state_tolerance,
        candidate_gram_eigenvalues=objective.gram_eigenvalues.tolist(),
        orthonormal_frame_coefficients=obs.matrix_record(objective.coefficients),
        cache_basis_reconstructed=bool(objective.cache_rebased),
        candidate_rearrangements=objective.movements,
        coefficient_convention='original normalized MPS candidates; scalar product uses candidate_gram_matrix',
        ground_space_status='unassessed; converged independent variational trials do not establish multiplicity or coverage')
    return measured


def modular_s(results, bases, cycles, *, memory_bytes, overlap_tolerance=1e-7):
    """Reuse finite MES interferometry with the actual candidate Gram metric."""
    _validate(results, MODULAR_INPUT_TOLERANCE)
    _allocation(results, [], memory_bytes)
    # Normalize each source without altering its phase or gauge.
    norms = np.asarray([r.state.overlap(r.state).real for r in results], np.float64)
    gram = _gram([r.state for r in results])/np.sqrt(norms[:, None]*norms[None, :])
    return modular_s_from_gram(gram, bases, cycles, overlap_tolerance=overlap_tolerance)


def modular_s_from_gram(gram, bases, cycles, *, overlap_tolerance=1e-7):
    """Reuse a retained normalized-candidate metric without native MPS work."""
    gram = double_array(gram, 'MPS candidate Gram matrix')
    if (not math.isfinite(overlap_tolerance) or not 0 < overlap_tolerance < 1 or gram.ndim != 2 or
            gram.shape[0] != gram.shape[1] or np.linalg.norm(np.diag(gram)-1) > MODULAR_INPUT_TOLERANCE or
            len(bases) not in (2, 3) or any(b.shape[0] != gram.shape[0] for b in bases)):
        raise ValueError('MES overlap requires a normalized metric in common candidate coordinates.')
    _, weights = _whitening(gram, MODULAR_INPUT_TOLERANCE)
    root = linalg.cholesky(gram, lower=False)
    matrices = [root @ double_array(b, 'MPS MES coefficients') for b in bases]
    evaluator = topo.modular_s_two_bases if len(bases) == 2 else topo.modular_s_three_bases
    measured = evaluator(matrices, cycles, overlap_tolerance=overlap_tolerance)
    measured.update(candidate_gram_matrix=obs.matrix_record(gram), candidate_gram_eigenvalues=weights.tolist())
    return measured


def action_estimate(results, operations, *, permutation_max_bond=None):
    """Plan all intermediate native ranks before a physical circuit runs.

    The selected gate route uses explicitly supplied contiguous parity-even
    unitary gates. Nonlocal gates need an explicit qualified permutation first.
    """
    model = _validate(results, 1e-8)
    return action_estimate_layouts(model, [list(map(int, r.state.chi)) for r in results],
        sum(mps.state_bytes(r.state) for r in results), operations,
        sector=results[0].diagnostics.get('sector'), permutation_max_bond=permutation_max_bond,
        charge_layouts=[mps.state_charge_layout(r.state) for r in results])


def _native_inversion(model, order, bonds, max_bond):
    """Native tensor reversal is exact for an ungraded chain without a binding cap."""
    return (len(order) > 1 and list(order) == list(reversed(range(len(model.assignment)))) and
            all(all(p == 1 for p in model.spaces[s].parities) for s in model.assignment) and
            (max_bond is None or max(bonds, default=1) <= max_bond))


def action_estimate_layouts(model, bonds, resident, operations, *, sector=None, permutation_max_bond=None,
                            charge_layouts=None):
    """Plan the same circuit from physical dimensions and saved native bonds."""
    if not operations:
        raise ValueError('Supply a nonempty physical circuit.')
    if permutation_max_bond is not None and (type(permutation_max_bond) is not int or permutation_max_bond < 1):
        raise ValueError('The optional permutation_max_bond is a positive native SVD bond cap.')
    dimensions = [model.spaces[s].dimension for s in model.assignment]
    cuts = _sector_cuts(dimensions, sector)
    bounds = [[1]+list(row)+[1] for row in bonds]
    layouts = list(charge_layouts) if charge_layouts is not None else [None]*len(bonds)
    if len(layouts) != len(bonds):
        raise ValueError('One native charge layout is required per retained MPS.')
    original = [_swap_layout(dimensions, row, list(range(len(dimensions))), charge_layout=layout)
                for row, layout in zip(bonds, layouts)]
    source_copy = sum(p['tensor_bytes'] for p in original)
    tensor_peak = source_copy
    recycled = 0
    workspace = max(p['canonical_workspace_bytes'] for p in original)
    gate_storage = 0
    for step in operations:
        if set(step) == {'factor_permutation'}:
            order = step['factor_permutation']
            if (any(type(i) is not int for i in order) or sorted(order) != list(range(len(dimensions))) or
                    any(model.assignment[i] != model.assignment[j] for i, j in enumerate(order))):
                raise ValueError('A physical permutation must preserve local spaces.')
            if sector and any(c['local_values'][i] != c['local_values'][j]
                              for c in sector['charges'] for i, j in enumerate(order)):
                raise ReferenceUnavailable('This native MPS action requires invariant charge tables; cross-sector transport is not implemented.')
            for j, row in enumerate(bounds):
                if _native_inversion(model, order, row, permutation_max_bond):
                    bounds[j] = row[::-1]
                    layout = layouts[j]
                    if layout is not None:
                        total = next(iter(layout['bonds'][-1]))
                        layouts[j] = {'mod': layout['mod'], 'physical': layout['physical'][::-1],
                            'bonds': [{mps._charge_add(total, q, layout['mod'], -1): value
                                       for q, value in block.items()} for block in layout['bonds'][::-1]]}
                    continue
                planned = _swap_layout(dimensions, row[1:-1], order, cuts, max_bond=permutation_max_bond,
                                       charge_layout=layouts[j])
                layouts[j] = planned['charge_layout']
                bounds[j] = planned['bond_bounds']
                # _prepare copies the current image before replacing it. The
                # caller still owns the previous image until this call returns.
                workspace = max(workspace, planned['tensor_bytes']+max(planned['svd_workspace_bytes'],
                    planned['canonical_workspace_bytes'], planned['counter_workspace_bytes']))
                recycled = max(recycled, planned['tensor_bytes'])
                tensor_peak = max(tensor_peak, len(bonds)*planned['tensor_bytes'])
        elif set(step) == {'factor_indices', 'matrix'}:
            support = step['factor_indices']
            if (not support or any(type(i) is not int for i in support) or
                    support != list(range(support[0], support[-1]+1)) or
                    support[0] < 0 or support[-1] >= len(dimensions)):
                raise ReferenceUnavailable('Native MPS gates require contiguous ordered support; supply explicit physical rearrangements for other supports.')
            a, b = support[0], support[-1]+1
            d = math.prod(dimensions[a:b])
            matrix = double_array(step['matrix'], 'MPS physical gate')
            if matrix.shape != (d, d) or not np.all(np.isfinite(matrix)):
                raise ValueError('Gate dimensions must match physical support.')
            # A general supported gate changes block populations. Its next
            # contractions use the allowed-rank bound, not the input sparsity.
            layouts = [None]*len(bonds)
            gate_storage += matrix.nbytes
            workspace = max(workspace, 8*matrix.nbytes)
            for row in bounds:
                left, right = row[a], row[b]
                workspace = max(workspace, 16*24*left*d*right)
                for i in range(a+1, b):
                    row[i] = min(left*math.prod(dimensions[a:i]), right*math.prod(dimensions[i:b]))
                    if cuts is not None:
                        cut = cuts(tuple(range(i)))
                        row[i] = min(row[i], cut['schmidt_rank_upper_bound'])
                        workspace = max(workspace, cut['estimated_counter_peak_bytes'])
        else:
            raise ValueError('Use a physical permutation or one explicit local unitary gate.')
        final = [_swap_layout(dimensions, row[1:-1], list(range(len(dimensions))), charge_layout=layout)
                 for row, layout in zip(bounds, layouts)]
        tensor_peak = max(tensor_peak, sum(p['tensor_bytes'] for p in final))
        if 'factor_indices' in step:
            recycled = max(recycled, max(p['tensor_bytes'] for p in final))
        workspace = max(workspace, max(p['canonical_workspace_bytes'] for p in final))
    workspace = max(workspace, _overlap_workspace(dimensions, original+final))
    base = mps.RUNTIME_ALLOWANCE_BYTES+resident+source_copy+tensor_peak+workspace+gate_storage+recycled
    return {'estimated_peak_bytes': (5*base+3)//4, 'retained_state_bytes': resident,
            'prepared_state_bytes_upper': tensor_peak, 'workspace_bytes_upper': workspace,
            'recycled_workspace_allowance_bytes': recycled,
            'gate_bytes': gate_storage, 'scalar_dtype_bound': 'complex128',
            'permutation_max_bond': permutation_max_bond,
            'scope': 'Whole native finite MPS circuit: original states, canonical sources, retained images, one in-progress image copy and local workspace; full pre-truncation SVD and charge-block overlap environments. Ungraded whole-chain inversion preserves ranks. Complex-double upper bound and allocator margin.'}


def _physical_action(result, operations, observer, permutation_max_bond=None):
    from tenpy.linalg import np_conserved as npc

    state, initial = _prepare(result, list(range(result.state.L)), observer=observer)
    movements = [initial]
    for ordinal, step in enumerate(operations):
        if 'factor_permutation' in step:
            order = step['factor_permutation']
            if _native_inversion(result.model, order, state.chi, permutation_max_bond):
                _emit(observer, 'mps_region_start', total=1)
                state.spatial_inversion()
                defect = float(np.linalg.norm(state.norm_test()))
                movements.append({'factor_order': list(order), 'method': 'native_spatial_inversion',
                    'adjacent_swaps': 0, 'maximum_bond': int(max(state.chi)),
                    'discarded_weight_sum': 0., 'canonical_norm_defect': defect,
                    'truncation': 'none; exact native tensor reversal'})
                _emit(observer, 'mps_region_return', completed=1, total=1, canonical_norm_defect=defect)
                continue
            state, movement = _prepare(result, step['factor_permutation'], state=state, observer=observer,
                                       max_bond=permutation_max_bond)
            movements.append(movement)
            continue
        support, matrix = step['factor_indices'], double_array(step['matrix'], 'MPS physical gate')
        parity_values = np.array([1], np.int8)
        for i in support:
            parity_values = np.kron(parity_values, result.model.spaces[result.model.assignment[i]].parities)
        # Match the ED physical-gate check; an empirical projection tolerance
        # cannot authorize a nonunitary or parity-changing native operation.
        if (np.linalg.norm(matrix.conj().T @ matrix-np.eye(len(matrix)), 'fro') > 1e-9 or
                np.linalg.norm(matrix*(parity_values[:, None] != parity_values[None, :]), 'fro') > 1e-9):
            raise ReferenceUnavailable('MPS physical gates must be unitary and parity even; no matrix repair.')
        sites = [state.sites[i] for i in support]
        labels = ['p'] if len(support) == 1 else [f'p{i}' for i in range(len(support))]
        legs = [site.leg for site in sites]
        try:
            gate = npc.Array.from_ndarray(matrix.reshape([s.dim for s in sites]*2), legs+[leg.conj() for leg in legs],
                labels=labels+[p+'*' for p in labels], qtotal=np.zeros(state.chinfo.qnumber, np.int64), cutoff=0.)
        except ValueError as exc:
            raise ReferenceUnavailable('The gate changes the native charge sector; this MPS action route does not discard that component.') from exc
        _emit(observer, 'mps_gate_start', completed=ordinal, total=len(operations), support=support)
        try:
            state.apply_local_op(support[0], gate, unitary=True, renormalize=False, cutoff=0.)
        except Exception:
            _emit(observer, 'mps_gate_failure', completed=ordinal, total=len(operations))
            raise
        _emit(observer, 'mps_gate_return', completed=ordinal+1, total=len(operations), maximum_bond=int(max(state.chi)))
    return state, {'steps': movements, 'canonical_norm_defect': float(np.linalg.norm(state.norm_test()))}


def mapping_class(results, *, memory_bytes, order=None, operations=None, coefficients=None, tolerance=1e-6,
                  observer=None, permutation_max_bond=None):
    """Project an explicitly justified physical graded circuit.

    The physical operation is specified separately from its proposed modular
    meaning. Gram-based leakage carries a cancellation allowance; it cannot
    certify distances below the overlap precision floor.
    """
    model = _validate(results, tolerance)
    if (order is None) == (operations is None):
        raise ValueError('Supply either a physical permutation or an explicit circuit.')
    operations = operations if operations is not None else [{'factor_permutation': order}]
    cost = action_estimate(results, operations, permutation_max_bond=permutation_max_bond)
    sources = [_prepare(r, list(range(r.state.L)), observer=observer)[0] for r in results]
    prepared = [_physical_action(r, operations, observer, permutation_max_bond) for r in results]
    if any(not math.isfinite(p[1]['canonical_norm_defect']) or p[1]['canonical_norm_defect'] > 1e-6 for p in prepared):
        raise ReferenceUnavailable('Physical-action MPS canonical precision is unresolved.')
    changed = [p[0] for p in prepared]
    gram, image_gram = _gram(sources), _gram(changed)
    cross = np.asarray([[a.overlap(b) for b in changed] for a in sources], np.complex128)
    c = np.eye(len(results), dtype=np.float64) if coefficients is None else double_array(coefficients, 'MPS action coefficients')
    if c.ndim != 2 or c.shape[0] != len(results) or not 0 < c.shape[1] <= len(results) or not np.all(np.isfinite(c)):
        raise ValueError('Use finite candidate-coordinate columns for the physical action.')
    gram, image_gram, cross = c.conj().T @ gram @ c, c.conj().T @ image_gram @ c, c.conj().T @ cross @ c
    measured = topo.mapping_class_overlaps(gram, image_gram, cross, tolerance=tolerance,
        coordinate_roundoff=coordinate_overlap_roundoff(c, c))
    measured.update(physical_gate_tolerance=1e-9, canonical_tolerance=1e-6)
    if permutation_max_bond is not None:
        discarded = [sum(s['discarded_weight_sum'] for s in p[1]['steps']) for p in prepared]
        measured['action_approximation'] = {
            'permutation_max_bond': permutation_max_bond, 'discarded_weight_sums': discarded,
            'scope': 'Native SVD truncation of each candidate image before the supplied coefficient combination. '
                     'Discarded weights and normalized outputs are not observable error bounds. '
                     'Compare complete complex actions and leakage under bond refinement or against an untruncated reference; '
                     'source-state precision, spectral coverage and physical interpretation remain separate.'}
        if any(discarded):
            measured['compressed_image_checks_status'] = measured['status']
            measured['status'] = 'approximate_physical_projection'
            measured['scope'] = ('Finite overlaps of compressed images; leakage and Gram checks describe these images, '
                                 'not an accuracy-qualified action of the supplied physical unitary. '
                                 'Observable convergence remains to be assessed.')
    measured.update(resource_estimate=cost, action_rearrangements=[p[1] for p in prepared],
                    action=[{**step, 'matrix': obs.matrix_record(step['matrix'])} if 'matrix' in step else step for step in operations])
    return measured
