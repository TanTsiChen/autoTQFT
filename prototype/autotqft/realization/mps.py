"""Finite MPS method adapter, using TeNPy's standard two-site DMRG.

The physical model and ordered, graded operator products have the same owners
as ED. TeNPy supplies MPO construction, contractions, SVD and local solvers.
This module does not infer phases, select research parameters, count ground
states or treat sweep stability as ground-state/observable convergence.
"""

from copy import deepcopy
from dataclasses import dataclass
import importlib.metadata
import itertools
import json
import logging
import math
from pathlib import Path
import threading
import time

import numpy as np

from autotqft.lattice.model import interpret
from autotqft.realization.matrix_free import compile_local_products, ReferenceUnavailable
from autotqft.realization import conserved_sectors, product_indices
from autotqft.realization.numerical_precision import double_array, require_double_dtype
from autotqft.realization.observables import product_document


# Optional MPS/HDF5 dependencies have a larger measured baseline than ED's
# local-product compiler. This is a portable planning allowance, not host RAM.
RUNTIME_ALLOWANCE_BYTES = 256*2**20


def _plain(value):
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, float) and not math.isfinite(value):
        return None  # Undefined first-sweep deltas and disabled native walltime limit.
    if isinstance(value, np.ndarray):
        return _plain(value.tolist())
    if isinstance(value, dict):
        return {k: _plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_plain(v) for v in value]
    if not isinstance(value, (str, int, float, bool, type(None))):
        from tenpy.linalg.truncation import TruncationError
        if isinstance(value, TruncationError):
            return {'eps': float(value.eps), 'ov': float(value.ov)}
    return value


def _emit(observer, phase, **values):
    if observer is not None:
        try:
            observer({'phase': phase, **_plain(values)})
        except Exception:
            pass


class _KrylovWarnings(logging.Handler):
    """Retain one qualified native diagnostic without exposing arbitrary logs."""

    def __init__(self, observer):
        super().__init__(logging.WARNING)
        self.observer, self.thread = observer, threading.get_ident()
        self.norms = []

    def emit(self, record):
        if (record.name != 'tenpy.linalg.krylov_based' or record.thread != self.thread or
                record.msg != 'poorly conditioned H matrix in KrylovBased! |psi_0| = %f' or
                not isinstance(record.args, tuple) or len(record.args) != 1 or
                not isinstance(record.args[0], (int, float, np.floating))):
            return
        norm = float(record.args[0])
        self.norms.append(norm)
        _emit(self.observer, 'dmrg_krylov_warning', warning_count=len(self.norms),
              krylov_vector_norm=norm)


def _sites(products, charges):
    from tenpy.linalg import np_conserved as npc
    from tenpy.networks.site import Site

    if charges is None:
        return [Site(npc.LegCharge.from_trivial(d), sort_charge=False)
                for d in products.dimensions], []
    if not isinstance(charges, list) or not charges:
        raise ValueError('Declare at least one explicit diagonal charge.')
    evidence = []
    for charge in charges:
        if not isinstance(charge, dict) or set(charge) != {'kind', 'local_values'}:
            raise ValueError('Each charge needs kind and local_values.')
        evidence.append(products.check_diagonal_charge(**charge))
        if charge['kind'] == 'product' and any(v not in (-1, 1)
                for local in charge['local_values'] for v in local):
            raise ValueError('Native product charges require parity values -1/+1.')
        if 2*sum(max(abs(v) for v in local) for local in charge['local_values']) > np.iinfo(np.int64).max:
            raise ReferenceUnavailable('Native charge arithmetic exceeds its exact integer range.')
    info = npc.ChargeInfo([1 if c['kind'] == 'sum' else 2 for c in charges])
    sites = []
    for axis, dimension in enumerate(products.dimensions):
        values = [[c['local_values'][axis][i] if c['kind'] == 'sum' else
                   (1-c['local_values'][axis][i])//2 for c in charges]
                  for i in range(dimension)]
        sites.append(Site(npc.LegCharge.from_qflat(info, values), sort_charge=False))
    return sites, evidence


def _neutral_products(products, sites):
    """Split local matrices into native definite-charge operators exactly.

    For H this follows an exact conservation check of the *whole* sum, so
    dropping net-charge-changing terms preserves H, including cancellations
    between products such as XX+YY. For an expectation in a definite-charge
    state, such terms have zero matrix element. No nonzero local entry is
    thresholded and no JW string is added by the native backend.
    """
    from tenpy.linalg import np_conserved as npc

    info = sites[0].leg.chinfo
    cache, estimated = {}, RUNTIME_ALLOWANCE_BYTES
    for coefficient, factors in products.terms:
        parts = []
        for axis, matrix in factors:
            key = axis, id(matrix)
            if key not in cache:
                leg = sites[axis].leg
                values = leg.to_qflat()
                components = {}
                for i, j in zip(*np.nonzero(matrix)):
                    delta = tuple(info.make_valid(values[i]-values[j]))
                    if delta not in components:
                        components[delta] = np.zeros_like(matrix)
                    components[delta][i, j] = matrix[i, j]
                cache[key] = [(delta, npc.Array.from_ndarray(part, [leg, leg.conj()],
                    qtotal=delta, cutoff=0., labels=['p', 'p*'])) for delta, part in components.items()]
                estimated += sum(part.nbytes for part in components.values())
            parts.append(cache[key])
        estimated += math.prod(len(p) for p in parts)*64*(len(parts)+1)
        products.charge_component_bytes = estimated - RUNTIME_ALLOWANCE_BYTES
        for combination in itertools.product(*parts):
            delta = info.make_valid([sum(part[0][j] for part in combination)
                                     for j in range(info.qnumber)])
            if not np.any(delta):
                yield coefficient, [(part[1], axis) for (axis, _), part in zip(factors, combination)]


def _check_sector(state, sector):
    charges = [] if sector is None else sector['charges']
    mods = [1 if c['kind'] == 'sum' else 2 for c in charges]
    for axis, site in enumerate(state.sites):
        expected = np.asarray([[c['local_values'][axis][i] if c['kind'] == 'sum' else
            (1-c['local_values'][axis][i])//2 for c in charges] for i in range(site.dim)], dtype=np.int64)
        if (not np.array_equal(site.leg.chinfo.mod, mods) or
                not np.array_equal(site.leg.to_qflat(), expected)):
            raise ValueError('The MPS charge basis differs from the physical sector definition.')
    actual = state.get_total_charge(only_physical_legs=True)
    target = ([] if sector is None else [value if c['kind'] == 'sum' else (1-value)//2
              for c, value in zip(sector['charges'], sector['label'])])
    if not np.array_equal(actual, target):
        raise ValueError('The MPS physical charge differs from the explicitly requested sector.')


def compile_mpo(document, *, memory_bytes, charges=None, observer=None, orthogonal_projection=False,
                remove_scalar_offset=False):
    """Return checked local products and their finite, untruncated native MPO.

    All geometry, winding, operator order and JW strings are already explicit
    in the shared products. Optional diagonal charges use the same integer
    sum/product convention as ED, after exact conservation checks. Native sites
    preserve the physical basis order and add no grading. A periodic physical
    Hamiltonian still has a finite open MPS; its
    boundary-crossing interactions remain in the MPO. For explicit orthogonal
    projection only, the MPO includes the recorded scalar energy shift below.
    Variance measurements may remove an explicit real scalar before building
    the native grids, so a large energy origin never mixes with small couplings.
    """
    from tenpy.models.lattice import TrivialLattice
    from tenpy.models.model import MPOModel
    from tenpy.networks.mpo import MPOGraph
    from tenpy.networks.terms import OnsiteTerms, MultiCouplingTerms

    start = time.monotonic()
    _emit(observer, 'mpo_compile_start')
    try:
        products = compile_local_products(document, memory_bytes=memory_bytes, hermitian=True,
                                          real_factors=True, observer=observer)
        sites, evidence = _sites(products, charges)
        products.charge_invariance = evidence
        products.scalar_offset = 0.0
        terms, strengths = [], []
        # The exact-factor compiler and charge splitter already share equal
        # local matrices. Keep that identity in the native names: MPOGraph
        # merges shared operator prefixes/suffixes by name, not matrix value.
        # Retain the arrays as well so their ids cannot be recycled.
        operators = [{} for _ in sites]
        stage = time.monotonic()
        _emit(observer, 'mpo_terms_start', total=len(products.terms))
        for coefficient, factors in _neutral_products(products, sites):
            if remove_scalar_offset and not factors:
                products.scalar_offset += float(np.real(coefficient))
                coefficient -= np.real(coefficient)
                if coefficient == 0:
                    continue
            term = []
            for matrix, i in factors:
                if id(matrix) not in operators[i]:
                    name = f'product{len(operators[i])}'
                    sites[i].add_op(name, matrix, need_JW=False)
                    operators[i][id(matrix)] = (matrix, name)
                name = operators[i][id(matrix)][1]
                term.append((name, i))
            terms.append(term or [('Id', 0)])
            strengths.append(coefficient)
        # Native orthogonal DMRG diagonalizes P H P. Excluded directions have
        # eigenvalue zero, so the allowed spectrum must be strictly negative,
        # for both native dense and Lanczos local solves. Shift the MPO before
        # projection, never the physical document or a returned physical energy.
        products.projection_energy_shift = 0.0
        products.projection_norm_upper_estimate = None
        if orthogonal_projection:
            # Frobenius bounds grow even for Pauli/JW parity strings. Induced
            # norms keep these signed-permutation factors at norm one and
            # avoid an unnecessarily huge energy shift.
            bound = _product_norm_bound(products.terms)
            products.projection_norm_upper_estimate = bound
            # Preserve the physical energy scale also when ||H|| << 1. An
            # absolute unit-sized floor would destroy small energy splittings.
            products.projection_energy_shift = -2*bound if bound else -1.0
            if not math.isfinite(products.projection_energy_shift):
                raise FloatingPointError('Nonfinite orthogonal-projection energy shift.')
            terms.append([('Id', 0)])
            strengths.append(products.projection_energy_shift)
        # Keep the exact zero Hamiltonian representable as well.
        if not terms:
            terms, strengths = [[('Id', 0)]], [0.0]
        operator_count = sum(len(names) for names in operators)
        _emit(observer, 'mpo_terms_return', tensor_terms=len(terms), local_operators=operator_count,
              elapsed_seconds=time.monotonic()-stage)
        stage = time.monotonic()
        _emit(observer, 'mpo_graph_start', tensor_terms=len(terms), local_operators=operator_count)
        onsite, couplings = OnsiteTerms(len(sites)), MultiCouplingTerms(len(sites))
        for term, strength in zip(terms, np.asarray(strengths, dtype=products.dtype)):
            if len(term) == 1:
                name, i = term[0]
                onsite.add_onsite_term(strength, i, name)
            else:
                # Products are already site-sorted and include the physical
                # JW strings. Split at the middle *operator*: the chain's
                # spatial midpoint can put almost all factors on one side of
                # a long boundary-crossing interaction and inflate its graph.
                couplings.add_multi_coupling_term(strength, [i for _, i in term],
                    [name for name, _ in term], switchLR='middle_op')
        graph = MPOGraph.from_terms((onsite, couplings), sites, 'finite', unit_cell_width=len(sites))
        # Graph dimensions are known before constructing the dense local grids.
        # There is no full physical Hilbert-space allocation here.
        bonds = [len(states) for states in graph.states]
        grids = sum(bonds[i]*bonds[i+1] for i in range(len(sites)))
        # Native MPOGraph uses unbunched virtual legs. grid_outer allocates
        # blocks only for occupied graph cells, while the Python grids still
        # contain every slot. Include local charge-block metadata and copies;
        # a dense virtual-by-physical tensor is not built at this stage.
        occupied = [sum(len(right) for right in layer.values()) for layer in graph.graph]
        tensor_workspace = sum(count*(3*products.dtype.itemsize*d*d + 1024*len(site.leg.charges)**2)
            for count, d, site in zip(occupied, products.dimensions, sites))
        products.compiler_storage_bytes = (getattr(products, 'charge_component_bytes', 0) +
            2048*(1+len(products.exact_terms)+sum(m.rows*m.cols for key in products.exact_terms for _, m in key)) +
            sum(_tensor_bytes(site.get_op(name)) for site in sites for name in site.opnames))
        products.mpo_compile_peak_bytes = max(products.compilation_peak[0]+RUNTIME_ALLOWANCE_BYTES-128*2**20,
            RUNTIME_ALLOWANCE_BYTES + products.compiler_storage_bytes + 64*grids + tensor_workspace)
        _emit(observer, 'mpo_graph_return', tensor_terms=len(terms), local_operators=operator_count,
              maximum_bond=max(bonds), grid_entries=grids, occupied_grid_entries=sum(occupied),
              estimated_peak_bytes=products.mpo_compile_peak_bytes,
              initial_estimate_bytes=memory_bytes, elapsed_seconds=time.monotonic()-stage)
        _emit(observer, 'mpo_build_start', maximum_bond=max(bonds), estimated_peak_bytes=products.mpo_compile_peak_bytes)
        stage = time.monotonic()
        mpo = graph.build_MPO()
        _emit(observer, 'mpo_build_return', maximum_bond=max(mpo.chi), elapsed_seconds=time.monotonic()-stage)
        require_double_dtype(mpo.dtype, 'MPO', real=products.dtype.kind == 'f')
        native = MPOModel(TrivialLattice(sites, bc_MPS='finite', bc='open'), mpo)
    except Exception as exc:
        _emit(observer, 'mpo_compile_failure', reason=str(exc))
        raise
    _emit(observer, 'mpo_compile_return', sites=len(sites), dimension=products.model.dimension,
          bonds=list(mpo.chi), scalar_dtype=products.dtype.name,
          elapsed_seconds=time.monotonic()-start)
    return products, native


def _product_norm_bound(terms):
    bound = 0.0
    for coefficient, factors in terms:
        term = abs(coefficient)
        for _, matrix in factors:
            term *= min(float(np.linalg.norm(matrix, 'fro')),
                math.sqrt(float(np.linalg.norm(matrix, 1)))*
                math.sqrt(float(np.linalg.norm(matrix, np.inf))))
        bound += term
    return bound


def _tensor_bytes(tensor):
    """Stored native blocks, with per-block metadata; no dense conversion."""
    return int(tensor.size)*np.dtype(tensor.dtype).itemsize + 256*int(tensor.stored_blocks)


def state_bytes(state):
    tensors = sum(_tensor_bytes(state.get_B(i, form=None)) + np.asarray(state.get_SR(i)).nbytes
                  for i in range(state.L))
    operators = sum(_tensor_bytes(site.get_op(name)) for site in state.sites for name in site.opnames)
    return tensors+operators


def _variance_estimate(products, mpo, bonds, resident, dtype, sector=None, charge_layout=None):
    require_double_dtype(np.dtype(dtype), 'MPS variance estimate')
    if len(bonds) != len(products.dimensions)-1 or any(type(b) is not int or b < 1 for b in bonds):
        raise ValueError('MPS variance requires the retained bond dimensions.')
    item = np.dtype(np.result_type(dtype, mpo.dtype)).itemsize
    # Follow MPO.variance's sequential double-MPO contractions, including
    # the centering identity. Only old/new tensors plus packing coexist.
    bonds, largest, entries, grids = [1]+bonds+[1], 1, 0, 0
    shapes = ((charge_layout['mod'], charge_layout['bonds'], charge_layout['physical'])
              if charge_layout is not None else _charge_shape_bounds(products.dimensions, sector, bonds))
    if shapes is not None:
        mod, blocks, physical = shapes
        mpo_charges = _mpo_charge_histograms(mpo, mod, identity=True)
    for i, d in enumerate(products.dimensions):
        a, b = bonds[i:i+2]
        u, v = [int(value)+2 for value in mpo.chi[i:i+2]]
        if shapes is None:
            largest = max(largest, a*a*u*u, b*b*v*v,
                          a*b*d*u*u, a*b*d*u*v, a*b*d*v*v)
        else:
            uu = _charge_product(mpo_charges[i], mpo_charges[i], mod)
            uv = _charge_product(mpo_charges[i], mpo_charges[i+1], mod)
            vv = _charge_product(mpo_charges[i+1], mpo_charges[i+1], mod)
            largest = max(largest,
                _charge_outer_bound(blocks[i], blocks[i], a, a, uu, mod),
                _charge_outer_bound(blocks[i+1], blocks[i+1], b, b, vv, mod),
                *(_charge_outer_bound(blocks[i], blocks[i+1], a, b,
                    _charge_product(physical[i], kernel, mod), mod) for kernel in (uu, uv, vv)))
        entries += u*v*d*d
        grids += u*v
    workspace = 5*item*largest
    mpo_bytes = sum(_tensor_bytes(mpo.get_W(i)) for i in range(len(products.dimensions)))
    base = RUNTIME_ALLOWANCE_BYTES+resident+products.compiler_storage_bytes+2*mpo_bytes
    peak = max(products.mpo_compile_peak_bytes+resident,
               base+max(workspace, 64*grids+3*item*entries))
    return {'estimated_peak_bytes': int((5*peak+3)//4),
        'runtime_allowance_bytes': RUNTIME_ALLOWANCE_BYTES, 'retained_state_bytes': resident,
        'compiler_workspace_bytes': products.compiler_storage_bytes,
        'double_mpo_workspace_bytes': workspace, 'mpo_bytes': mpo_bytes,
        'scalar_dtype': np.dtype(np.result_type(dtype, mpo.dtype)).name,
        'charge_blocks_counted': shapes is not None,
        'scope': 'Uncompressed native centered double-MPO contraction, with allowed charge blocks and old/new/packing workspace; no full physical ket.'}


def energy_variance_estimate(document, *, bonds, resident, dtype, sector=None,
                             memory_bytes=None, observer=None, charge_layout=None):
    """Plan the existing variance contraction without loading a retained state.

    Compile the physical MPO with its exact scalar offset removed, as in
    execution. This planning step exposes normal compiler progress; it does
    not contract a state or create a second persisted MPO representation.
    """
    products, native = compile_mpo(document, memory_bytes=memory_bytes,
        charges=sector['charges'] if sector else None, remove_scalar_offset=True, observer=observer)
    return _variance_estimate(products, native.H_MPO, bonds, resident, dtype, sector, charge_layout)


def energy_variance(result, *, memory_bytes, observer=None):
    """Optional finite-MPS diagnostic using native centered MPO contractions.

    No full ket, compression, new solver or claim of ground-state accuracy.
    Return raw signed variance and an explicitly heuristic roundoff scale;
    never convert a small negative result into zero or a convergence claim.
    """
    from tenpy.networks.mpo import MPOGraph
    from tenpy.networks.terms import OnsiteTerms

    started = time.monotonic()
    state = result.state
    _check_state(state, result.model)
    sector = result.diagnostics.get('sector')
    products, native = compile_mpo(result.model.document, memory_bytes=memory_bytes,
        charges=sector['charges'] if sector else None, remove_scalar_offset=True, observer=observer)
    mpo = native.H_MPO
    bonds = [1]+list(map(int, state.chi))+[1]
    estimate = _variance_estimate(products, mpo, bonds[1:-1], state_bytes(state), state.dtype, sector,
                                      state_charge_layout(state))
    start = time.monotonic()
    _emit(observer, 'mps_variance_start', estimated_peak_bytes=estimate['estimated_peak_bytes'])
    try:
        # MPO expectation/variance ignore psi.norm. Account for the norm of
        # the internal tensors as well, without mutating the retained MPS.
        norm = float(np.real(state.overlap(state))) / float(state.norm)**2
        if not math.isfinite(norm) or norm <= 0:
            raise FloatingPointError('Invalid MPS variance normalization.')
        mean = complex(mpo.expectation_value(state))/norm
        _emit(observer, 'mps_variance_center_start', elapsed_seconds=time.monotonic()-start)
        center_start = time.monotonic()
        # Native plus_identity rebuilds every virtual-grid entry, including
        # zeros. Native MPO addition preserves sparse blocks for the same shift.
        shift = OnsiteTerms(state.L)
        shift.add_onsite_term(-mean.real, 0, 'Id')
        identity = MPOGraph.from_terms((shift,), mpo.sites, 'finite',
            unit_cell_width=mpo.unit_cell_width).build_MPO()
        centered = mpo + identity
        center_seconds = time.monotonic()-center_start
        _emit(observer, 'mps_variance_center_return', elapsed_seconds=time.monotonic()-start)
        require_double_dtype(centered.dtype, 'Centered variance MPO', real=products.dtype.kind == 'f')
        first = complex(centered.expectation_value(state))/norm
        _emit(observer, 'mps_variance_second_moment_start', elapsed_seconds=time.monotonic()-start)
        second_start = time.monotonic()
        second = complex(centered.variance(state, exp_val=0.))/norm
        second_seconds = time.monotonic()-second_start
        _emit(observer, 'mps_variance_second_moment_return', elapsed_seconds=time.monotonic()-start)
        variance = second-first*first
        reduced_bound = _product_norm_bound([(coefficient-np.real(coefficient) if not factors else coefficient,
            factors) for coefficient, factors in products.terms])
        scale = reduced_bound+abs(mean.real)
        squared_scale = scale*scale
        if not math.isfinite(squared_scale) or scale and squared_scale == 0:
            raise ReferenceUnavailable('The squared energy scale is outside binary64 variance arithmetic.')
        # This is a conservative dimensional roundoff *indicator*, qualified
        # on small controls, not a rigorous error bound or a physical tolerance.
        relative = 16*np.finfo(np.float64).eps*state.L*max(bonds)*max(mpo.chi)*max(products.dimensions)
        resolution = relative*squared_scale
        values = (mean, first, second, variance, resolution)
        if not all(np.isfinite(value) for value in values):
            raise FloatingPointError('Nonfinite native variance diagnostic.')
        imaginary = max(abs(mean.imag), abs(first.imag))
        if imaginary > relative*scale or abs(variance.imag) > resolution or variance.real < -resolution:
            status = 'numerically_inconsistent'
        elif variance.real <= resolution:
            status = 'roundoff_limited'
        else:
            status = 'resolved_above_roundoff_indicator'
        measured = {'status': status, 'energy': products.scalar_offset+mean.real+first.real,
            'scalar_offset': products.scalar_offset, 'reduced_energy': mean.real+first.real,
            'variance': float(variance.real), 'variance_imaginary': float(variance.imag),
            'centered_mean': {'real': first.real, 'imaginary': first.imag},
            'centered_second_moment': {'real': second.real, 'imaginary': second.imag},
            'roundoff_indicator': float(resolution),
            'roundoff_scope': 'Heuristic contraction roundoff scale, not a certified bound or an observable accuracy tolerance; unresolved signed values are retained.',
            'residual_norm_estimate': math.sqrt(variance.real) if status == 'resolved_above_roundoff_indicator' else None,
            'internal_norm_squared': norm, 'resource_estimate': estimate,
            'centering_elapsed_seconds': center_seconds, 'second_moment_elapsed_seconds': second_seconds,
            'scope': 'Normalized energy variance of this finite variational state. Exact excited states also have zero variance; small variance neither certifies a ground state nor bounds a target observable without additional spectral information.'}
    except Exception:
        _emit(observer, 'mps_variance_failure', elapsed_seconds=time.monotonic()-start)
        raise
    measured['contraction_elapsed_seconds'] = time.monotonic()-start
    measured['elapsed_seconds'] = time.monotonic()-started
    _emit(observer, 'mps_variance_return', status=status, elapsed_seconds=measured['elapsed_seconds'])
    return measured


def _options(options):
    options = deepcopy(options)
    for value, name in ((options.get('max_sweeps'), 'max_sweeps'),
                        (options.get('trunc_params', {}).get('chi_max'), 'trunc_params.chi_max')):
        if type(value) is not int or value < 1:
            raise ValueError(f'Supply an explicit positive integer {name}.')
    if 'max_hours' in options and options['max_hours'] != math.inf:
        raise ValueError('Walltime is a review reminder, not a DMRG stop threshold.')
    options['max_hours'] = math.inf
    options.setdefault('N_sweeps_check', 1)
    # An inaccurate finite-chi state is retained with its truncation diagnostics.
    options.setdefault('max_trunc_err', None)
    return options


def _sector(sector, options):
    if sector is not None:
        if (not isinstance(sector, dict) or set(sector) != {'charges', 'label'} or
                not isinstance(sector['charges'], list) or not sector['charges'] or
                not isinstance(sector['label'], list) or len(sector['label']) != len(sector['charges']) or
                any(type(v) is not int for v in sector['label'])):
            raise ValueError('Supply explicit diagonal charges and one integer sector label per charge.')
        sector = deepcopy(sector)
        if any(not isinstance(c, dict) for c in sector['charges']):
            raise ValueError('Each charge needs kind and local_values.')
        if any(c.get('kind') == 'product' and value not in (-1, 1)
               for c, value in zip(sector['charges'], sector['label'])):
            raise ValueError('A parity-sector label must be -1 or +1.')
        if options.get('diag_method') == 'ED_all':
            raise ValueError('Native ED_all may change charge; use a sector-preserving local solver.')
    return sector


def _charge_shape_bounds(dimensions, sector, bonds):
    """Possible bond blocks, without assuming future Schmidt populations.

    Bound each block by its two physical charge-sector dimensions and the
    requested total bond. All populations satisfying these bounds remain
    possible; an initial product state's sparsity is not a future saving factor.
    """
    if sector is None:
        return None
    charges = sector['charges']
    if conserved_sectors.charge_table_size_bound(dimensions, charges) > conserved_sectors.SCHMIDT_COUNT_CROSSOVER:
        return None
    mod = tuple(1 if c['kind'] == 'sum' else 2 for c in charges)

    def native(values):
        return tuple(v if m == 1 else (1-v)//2 for v, m in zip(values, mod))

    blocks = [{(0,)*len(mod): 1}]
    for i in range(1, len(dimensions)):
        counted = conserved_sectors.schmidt_dimensions(dimensions, sector, list(range(i)), memory_bytes=None)
        blocks.append({native(b['left_charge']): min(bonds[i], b['left_dimension'], b['right_dimension'])
                       for b in counted['blocks']})
    blocks.append({native(sector['label']): 1})
    physical = []
    for i, d in enumerate(dimensions):
        counts = {}
        for j in range(d):
            q = native([c['local_values'][i][j] for c in charges])
            counts[q] = counts.get(q, 0)+1
        physical.append(counts)
    return mod, blocks, physical


def _mpo_charge_histograms(mpo, mod, *, identity=False):
    result = []
    for i in range(mpo.L+1):
        leg = mpo.get_W(min(i, mpo.L-1)).get_leg('wL' if i < mpo.L else 'wR')
        counts = _leg_histogram(leg.charges, leg.slices)
        if identity and 0 < i < mpo.L:
            counts[(0,)*len(mod)] = counts.get((0,)*len(mod), 0)+2
        for q, number in list(counts.items()):
            opposite = _charge_add((0,)*len(mod), q, mod, -1)
            counts[opposite] = max(counts.get(opposite, 0), number)
        result.append(counts)
    return result


def _charge_add(left, right, mod, sign=1):
    return tuple(a+sign*b if m == 1 else (a+sign*b) % m for a, b, m in zip(left, right, mod))


def _charge_product(left, right, mod):
    result = {}
    for a, x in left.items():
        for b, y in right.items():
            q = _charge_add(a, b, mod)
            result[q] = result.get(q, 0)+x*y
    return result


def _charge_outer_bound(left, right, left_total, right_total, kernel, mod):
    """Upper count for any bond populations under both total/block caps.

    For a fixed row the largest weighted column sum fills its highest weights
    first. Maximizing that row and multiplying by the total left population
    is an upper bound; use the tighter symmetric bound as well. No fitted
    sparsity fraction or assumed equal population of charge blocks enters.
    """
    def weighted(weights, total):
        if sum(cap for _, cap in weights) <= total:
            return sum(weight*cap for weight, cap in weights)
        value = 0
        for weight, cap in sorted(weights, reverse=True):
            take = min(total, cap)
            value += weight*take
            total -= take
            if not total:
                break
        return value

    # Iterate allowed charge differences, not every pair of virtual charges.
    # Physical/MPO kernels are sparse. Retained populations are known exactly,
    # so neither row maximization nor sorting is needed in that common case.
    if sum(left.values()) <= left_total and sum(right.values()) <= right_total:
        return sum(count*weight*right.get(_charge_add(a, shift, mod), 0)
                   for a, count in left.items() for shift, weight in kernel.items())
    rows, columns, exact = {}, {}, 0
    for a, count in left.items():
        row = []
        for shift, weight in kernel.items():
            b = _charge_add(a, shift, mod)
            cap = right.get(b, 0)
            if weight and cap:
                row.append((weight, cap))
                columns.setdefault(b, []).append((weight, count))
                exact += count*weight*cap
        rows[a] = row
    first = left_total*max((weighted(row, right_total) for row in rows.values()), default=0)
    second = right_total*max((weighted(column, left_total) for column in columns.values()), default=0)
    return min(first, second, exact)


def _storage_estimate(products, native, options, initial, sector, orthogonal_to=()):
    """Count the supported native workspaces from physical/MPO/bond dimensions.

    Charge-sector dimensions bound unknown bond populations. They are not
    replaced by a saving factor inferred from an initial product state.
    Runtime and allocator allowances are estimates, not an OS RSS theorem.
    """
    dimensions = products.dimensions
    if len(dimensions) < 3:
        raise ValueError('Use ED for fewer than three physical factors.')
    method = options.get('diag_method', 'default')
    if method not in ('default', 'lanczos', 'ED_block', 'ED_all'):
        raise ReferenceUnavailable('Memory planning covers native default/Lanczos/Hermitian dense local solves.')
    mixer = options.get('mixer', False)
    if mixer not in (False, None, True, 'DensityMatrixMixer'):
        raise ReferenceUnavailable('Memory planning covers the native two-site density-matrix mixer.')
    krylov = options.get('lanczos_params', {})
    steps, cache = krylov.get('N_max', 20), krylov.get('N_cache', krylov.get('N_max', 20))
    for value, name in ((steps, 'N_max'), (cache, 'N_cache')):
        if type(value) is not int or value < 2:
            raise ValueError(f'Native Lanczos {name} must be an integer at least two.')
    threshold = options.get('max_N_for_ED', 400)
    if type(threshold) is not int or threshold < 0:
        raise ValueError('max_N_for_ED must be a nonnegative integer.')
    cap = options['trunc_params']['chi_max']
    schedule = options.get('chi_list') or {}
    for sweep, value in schedule.items():
        if type(sweep) is not int or sweep < 0 or (value is not None and (type(value) is not int or value < 1)):
            raise ValueError('chi_list maps nonnegative integer sweeps to positive caps or None.')
        cap = max(cap, value or cap)
    retained = 0
    if isinstance(initial, MPSResult):
        if initial.model.document != products.model.document or initial.diagnostics.get('sector') != sector:
            raise ValueError('This warm start requires the identical physical model and sector.')
        cap = max(cap, *map(int, initial.state.chi))
        retained = state_bytes(initial.state)
    bonds = [1]
    for d in dimensions:
        bonds.append(min(cap, bonds[-1]*d))
    bonds[-1] = 1
    for i in range(len(dimensions)-1, -1, -1):
        bonds[i] = min(bonds[i], dimensions[i]*bonds[i+1])
    if mixer:
        # Native mixing independently truncates both eigenspaces to chi_max;
        # its generally rectangular bond matrix is not a Schmidt spectrum.
        # Use those explicit caps, including temporarily redundant directions.
        bonds = [1]+[cap]*(len(dimensions)-1)+[1]
    mpo_bonds = list(map(int, native.H_MPO.chi))
    item = products.dtype.itemsize
    # Mixer-expanded virtual charges also need not have a physical partner on
    # the other side of this cut. Pure-state charge bounds do not cover them.
    charge_shapes = None if mixer else _charge_shape_bounds(dimensions, sector, bonds)
    if charge_shapes is not None:
        mod, blocks, physical = charge_shapes
        mpo_charges = _mpo_charge_histograms(native.H_MPO, mod)
    constraint_bytes = constraint_envs = 0
    constraint_bonds = []
    for result in orthogonal_to:
        if (not isinstance(result, MPSResult) or result.model.document != products.model.document or
                result.diagnostics.get('sector') != sector):
            raise ValueError('Orthogonality constraints require the identical physical model and native sector.')
        _check_state(result.state, products.model, real=products.dtype.kind == 'f')
        _check_sector(result.state, sector)
        # Preserve originals and give the native engine independent copies.
        constraint_bytes += 2*state_bytes(result.state)
        constraint_bytes += result.diagnostics.get('resource_estimate', {}).get('native_statistics_bytes', 0)
        other_bonds = [1]+list(map(int, result.state.chi))+[1]
        constraint_bonds.append(other_bonds)
        constraint_envs += 2*item*sum(b*c for b, c in zip(bonds, other_bonds))
    mps_bytes = item*sum(d*bonds[i]*bonds[i+1] if charge_shapes is None else
        _charge_outer_bound(blocks[i], blocks[i+1], bonds[i], bonds[i+1], physical[i], mod)
        for i, d in enumerate(dimensions))
    schmidt = 8*sum(bonds) + (item*sum(b*b for b in bonds) if mixer else 0)
    mpo_bytes = sum(_tensor_bytes(native.H_MPO.get_W(i)) for i in range(len(dimensions)))
    env_sizes = [item*b*b*w if charge_shapes is None else item*_charge_outer_bound(
        blocks[i], blocks[i], b, b, mpo_charges[i], mod) for i, (b, w) in enumerate(zip(bonds, mpo_bonds))]
    # Finite Sweep.update_env/free_no_longer_needed_envs deletes the obsolete
    # center and opposite environment. One set spans the chain, plus the new
    # environment temporarily coexisting at an update; never two whole sets.
    environments = sum(env_sizes)+max(env_sizes)
    local = []
    for i in range(len(dimensions)-1):
        left, right = bonds[i]*dimensions[i], dimensions[i+1]*bonds[i+2]
        n, rank = left*right, min(left, right)
        theta_elements = n
        if charge_shapes is not None:
            pair_charges = _charge_product(physical[i], physical[i+1], mod)
            theta_elements = _charge_outer_bound(blocks[i], blocks[i+2], bonds[i], bonds[i+2], pair_charges, mod)
        # The native matvec contracts a theta-sized array with one MPO leg.
        # Besides the contraction inputs/output, transposed charge blocks are
        # packed into contiguous BLAS operands. Reserve both packed operands:
        # their released allocations can remain resident across contractions
        # with different shapes. A three-buffer count alone underestimated an
        # actual non-mixer sweep. Keep this dimension-dependent reserve separate
        # from the runtime and general allocator allowances.
        intermediate = item*n*max(mpo_bonds[i:i+3])
        if charge_shapes is not None:
            intermediate = min(intermediate, item*max(_charge_outer_bound(
                blocks[i], blocks[i+2], bonds[i], bonds[i+2],
                _charge_product(pair_charges, charge, mod), mod) for charge in mpo_charges[i:i+3]))
        packing = 2*intermediate
        contraction = 3*intermediate+packing
        heff = (item*(left*left+right*right)*mpo_bonds[i+1]
                if options.get('combine', False) or mixer else 0)
        if heff and charge_shapes is not None:
            left_blocks = _charge_product(blocks[i], physical[i], mod)
            negative = {_charge_add((0,)*len(mod), q, mod, -1): value
                        for q, value in physical[i+1].items()}
            right_blocks = _charge_product(blocks[i+2], negative, mod)
            heff = min(heff, item*(
                _charge_outer_bound(left_blocks, left_blocks, left, left, mpo_charges[i+1], mod)+
                _charge_outer_bound(right_blocks, right_blocks, right, right, mpo_charges[i+1], mod)))
        lanczos = (item*(min(steps, cache)+5)*theta_elements + 8*(steps*steps+(steps+1)**2) + contraction
                   if method in ('default', 'lanczos') else 0)
        # Default switches on the actual local dimension; earlier/smaller bonds
        # can use dense ED even when the planned maximum needs Lanczos.
        dense_n = (min(n, threshold-1) if method == 'default' and dimensions[i]*dimensions[i+1] < threshold else
                   n if method in ('ED_block', 'ED_all') else 0)
        dense = 12*item*dense_n*dense_n
        if dense_n and not options.get('combine', False):
            # Native uncombined to_matrix contracts LP-W0-W1 before RP.
            # Default uses this branch only when chi_L*d0*d1*chi_R < threshold.
            # Bound its earlier/smaller bonds under that condition, instead of
            # combining a small dense solve with the eventual Lanczos bond cap.
            dense_left = min(left, dense_n//(dimensions[i]*dimensions[i+1])*dimensions[i])
            dense += 2*item*max(dense_left*dense_left*mpo_bonds[i+1],
                dense_left*dense_left*dimensions[i+1]**2*mpo_bonds[i+2])
        # With combine=True, native to_matrix directly contracts the LHeff and
        # RHeff already counted above into the dense matrix; no pre-RP tensor.
        # Native economy SVD plus input/output copies, LAPACK work and its
        # standard gesvd fallback. No full physical ket is formed.
        decomposition = item*(5*n+6*rank*rank)+8*(8*rank*rank+10*rank)
        if mixer:
            decomposition = max(decomposition, 12*item*(left*left+right*right)+contraction)
        # Contract each reference into the local frame, native Gram-Schmidt,
        # and P H P application. Dense projection also retains its projector.
        reference_theta = max((4*item*dimensions[i]*dimensions[i+1]*
            (other[i]*other[i+2]+bonds[i]*other[i+2]+bonds[i]*bonds[i+2])
            for other in constraint_bonds), default=0)
        projection = (4*item*n*len(orthogonal_to) + reference_theta +
                      (4*item*dense_n*dense_n if orthogonal_to else 0))
        local.append({'sites': [i, i+1], 'dimension_upper_bound': n,
            'charge_allowed_theta_elements_upper': theta_elements,
            'contraction_intermediate_bytes': intermediate,
            'contraction_packing_reserve_bytes': packing,
            'effective_action_bytes': heff, 'lanczos_bytes': lanczos,
            'dense_local_bytes': dense, 'decomposition_bytes': decomposition,
            'orthogonal_projection_bytes': projection,
            'peak_bytes': heff+projection+max(lanczos, dense, decomposition)})
    # Native update/sweep histories remain resident through serialization.
    checks = options['N_sweeps_check']
    if type(checks) is not int or checks < 1:
        raise ValueError('N_sweeps_check must be a positive integer.')
    stats = 4096*(len(dimensions)-1)*(options['max_sweeps']+checks+1)
    local_peak = max(row['peak_bytes'] for row in local)
    resident = (products.compiler_storage_bytes+mpo_bytes+mps_bytes+schmidt+environments+retained+stats+
                constraint_bytes+constraint_envs)
    # Prefix spectra, norm/overlap contraction, final energy and HDF5 streaming.
    # Arbitrary-region RDMs, TEE/MES/S/T or H^2 variance need a separate request.
    measurement = max(3*mps_bytes+schmidt, 4*item*max(b*b for b in bonds)*max(dimensions)**2)
    runtime = RUNTIME_ALLOWANCE_BYTES
    before_allowance = max(products.mpo_compile_peak_bytes+retained+constraint_bytes,
                           runtime+resident+max(local_peak, measurement))
    headroom = (before_allowance+3)//4
    return {'estimated_peak_bytes': before_allowance+headroom,
        'runtime_allowance_bytes': runtime, 'allocator_headroom_bytes': headroom,
        'compiler_peak_bytes': products.mpo_compile_peak_bytes,
        'compiler_storage_bytes': products.compiler_storage_bytes,
        'mpo_bytes': mpo_bytes, 'mps_bytes_upper_bound': mps_bytes,
        'schmidt_bytes_upper_bound': schmidt, 'environment_bytes_upper_bound': environments,
        'retained_initial_bytes': retained, 'native_statistics_bytes': stats,
        'orthogonal_state_count': len(orthogonal_to), 'orthogonal_state_bytes': constraint_bytes,
        'orthogonal_environment_bytes': constraint_envs,
        'local_solve_peak_bytes': local_peak, 'result_workspace_bytes': measurement,
        'bond_dimensions_upper_bound': bonds, 'mpo_bond_dimensions': mpo_bonds,
        'local_workspaces': local, 'scalar_dtype': products.dtype.name,
        'planned_bond_cap': cap, 'lanczos_cached_vectors': min(steps, cache),
        'charge_blocks_counted': charge_shapes is not None,
        'environment_lifetime': 'one finite-sweep chain set plus one update environment',
        'scope': 'Finite two-site TeNPy solve, initialization, retained warm start and explicit orthogonality references, final energy/overlaps/prefix entropies and native HDF5 persistence. Count allowed charge blocks when tractable without fixing their future populations; otherwise retain dense bounds. Runtime/allocator allowances are empirical upper planning margins, not an RSS guarantee or a kill threshold. Selected measurements extend the same finite calculation; combine sequential stage peaks by maximum.'}


def storage_estimate(document, *, options, memory_bytes, sector=None, initial=None, observer=None, orthogonal_to=()):
    """Plan one finite MPS experiment without running sweeps or allocating a ket."""
    options = _options(options)
    sector = _sector(sector, options)
    products, native = compile_mpo(document, memory_bytes=memory_bytes,
        charges=None if sector is None else sector['charges'], observer=observer,
        orthogonal_projection=bool(orthogonal_to))
    return _storage_estimate(products, native, options, initial, sector, orthogonal_to)


def measurement_estimate(result, *, memory_bytes, operands=None, other=None):
    """Plan the existing ordered-word, overlap or prefix-entropy contraction.

    ``operands`` selects an expectation; ``other`` selects a normalized overlap;
    neither selects prefix spectra/entropies. No full-ket or region-RDM cost is
    inferred from this estimate. Multiple measurements run sequentially.
    """
    if operands is not None and other is not None:
        raise ValueError('Select an expectation or an overlap.')
    if other is not None and (result.model.document != other.model.document or
            result.diagnostics.get('sector') != other.diagnostics.get('sector')):
        raise ValueError('Overlap planning requires the identical physical model and sector.')
    states = [result.state] + ([] if other is None or other is result else [other.state])
    dtype = np.result_type(*(state.dtype for state in states))
    compiler = 0
    if operands is not None:
        products, _ = _prepare_word(result, operands, memory_bytes)
        dtype = np.result_type(dtype, products.dtype)
        compiler = max(products.compilation_peak[0]-128*2**20,
                       getattr(products, 'charge_component_bytes', 0))
    return _measurement_cost(states, dtype, compiler)


def _prepare_word(result, operands, memory_bytes):
    products = compile_local_products(product_document(result.model, operands), memory_bytes=memory_bytes)
    return products, list(_neutral_products(products, result.state.sites))


def _measurement_cost(states, dtype, compiler=0):
    resident = sum(state_bytes(state) for state in states)
    bond = int(max(max(state.chi) for state in states))
    dimension = int(max(site.dim for state in states for site in state.sites))
    workspace = 4*np.dtype(dtype).itemsize*bond*bond*dimension*dimension + 2*resident
    peak = RUNTIME_ALLOWANCE_BYTES+resident+compiler+workspace
    headroom = (peak+3)//4
    return {'estimated_peak_bytes': peak+headroom, 'runtime_allowance_bytes': RUNTIME_ALLOWANCE_BYTES,
        'retained_state_bytes': resident, 'compiler_workspace_bytes': compiler,
        'contraction_workspace_bytes': workspace, 'allocator_headroom_bytes': headroom,
        'scalar_dtype': np.dtype(dtype).name,
        'scope': 'One existing MPS ordered-word expectation, normalized overlap or prefix entropy. Native block contractions, no full ket, arbitrary-region density matrix, TEE, MES or modular action.'}


def product_expectations(results, products, *, memory_bytes):
    """Diagonal expectations, preparing each requested word once for the trials.

    Estimates and contractions use the same prepared physical action. Words
    run sequentially and no cross-trial transition elements are computed.
    Returned costs include all simultaneously resident native states; callers
    separately account for retained diagnostic histories and text context.
    """
    if not results or not isinstance(products, dict) or any(
            r.model.document != results[0].model.document or
            r.diagnostics.get('sector') != results[0].diagnostics.get('sector') for r in results):
        raise ValueError('Expectations require trials of the identical physical model and native sector.')
    states = [r.state for r in results]
    for state in states:
        require_double_dtype(state.dtype, 'MPS expectation state')
    dtype = np.result_type(*(state.dtype for state in states))
    costs = [_measurement_cost(states, dtype)]
    measured = {}
    for name, operands in products.items():
        compiled, terms = _prepare_word(results[0], operands, memory_bytes)
        compiler = max(compiled.compilation_peak[0]-128*2**20,
                       getattr(compiled, 'charge_component_bytes', 0))
        cost = _measurement_cost(states, np.result_type(dtype, compiled.dtype), compiler)
        measured[name] = [sum((coefficient*(state.expectation_value_term(term, autoJW=False)
                             if term else 1.0) for coefficient, term in terms), 0.0) for state in states]
        if not np.all(np.isfinite(measured[name])):
            raise FloatingPointError('Nonfinite MPS observation.')
        costs.append(cost)
        # Native operator blocks from one word need not survive its contraction.
        del compiled, terms
    return measured, {'estimated_peak_bytes': max(row['estimated_peak_bytes'] for row in costs),
                      'contractions': costs}


def _check_state(state, model, *, real=False):
    from tenpy.linalg import np_conserved as npc

    dimensions = tuple(model.spaces[s].dimension for s in model.assignment)
    if state.bc != 'finite' or tuple(site.dim for site in state.sites) != dimensions:
        raise ValueError('MPS must use the complete finite physical chain in its declared order.')
    require_double_dtype(state.dtype, 'MPS', real=real)
    for i in range(state.L):
        tensor = state.get_B(i)
        require_double_dtype(tensor.dtype, 'MPS tensor', real=real)
        if not np.isfinite(npc.norm(tensor)):
            raise FloatingPointError('Nonfinite MPS tensor.')
        spectrum = double_array(state.get_SR(i), 'Schmidt values', real=True)
        if not np.all(np.isfinite(spectrum)):
            raise FloatingPointError('Nonfinite Schmidt values.')
    if not math.isfinite(state.norm) or state.norm <= 0:
        raise FloatingPointError('Invalid retained MPS norm.')


def operator_matrix(results, operands, *, memory_bytes, observer=None, norms=None):
    """Normalized <candidate_i|word|candidate_j> from native environments.

    Compile the full ordered physical word once, including its JW strings and
    repeated sites. No intermediate projection or full ket is constructed.
    The current route requires identical native sectors; charge-changing terms
    have zero matrix elements within that sector, including off-diagonal ones.
    A caller measuring an unchanged ordered frame may pass its already computed
    Gram diagonal as ``norms``; it remains responsible for that correspondence.
    """
    from tenpy.networks.mps import MPSEnvironment

    if not results or any(r.model.document != results[0].model.document or
            r.diagnostics.get('sector') != results[0].diagnostics.get('sector') for r in results):
        raise ValueError('Operator matrices require candidates of the same physical model and native sector.')
    for r in results:
        require_double_dtype(r.state.dtype, 'MPS operator-matrix candidate')
    products, terms = _prepare_word(results[0], operands, memory_bytes)
    dtype = np.result_type(products.dtype, *(r.state.dtype for r in results))
    resident = sum(state_bytes(r.state) for r in results)
    bond = max(max(r.state.chi) for r in results)
    dimension = max(site.dim for site in results[0].state.sites)
    compiler = max(products.compilation_peak[0]-128*2**20,
                   getattr(products, 'charge_component_bytes', 0))
    q = len(results)
    workspace = 4*dtype.itemsize*int(bond)**2*int(dimension)**2+2*resident+8*dtype.itemsize*q*q
    peak = RUNTIME_ALLOWANCE_BYTES+resident+compiler+workspace
    cost = {'estimated_peak_bytes': (5*peak+3)//4, 'retained_state_bytes': resident,
            'compiler_workspace_bytes': compiler, 'contraction_workspace_bytes': workspace,
            'scalar_dtype': dtype.name,
            'scope': 'One compiled physical word and sequential native MPS cross environments; no full ket or intermediate subspace projection.'}
    started = time.monotonic()
    _emit(observer, 'mps_operator_start', total=q*q)
    try:
        norms = (np.asarray([r.state.overlap(r.state).real for r in results], np.float64)
                 if norms is None else double_array(norms, 'MPS candidate norms', real=True))
        if norms.shape != (q,) or not np.all(np.isfinite(norms)) or np.any(norms <= 0):
            raise FloatingPointError('Invalid MPS operator-matrix normalization.')
        matrix = np.empty((q, q), dtype=dtype)
        for i, bra in enumerate(results):
            for j, ket in enumerate(results):
                env = MPSEnvironment(bra.state, ket.state)
                value = sum(coefficient*(env.expectation_value_term(term, autoJW=False)
                    if term else env.full_contraction(0)) for coefficient, term in terms)
                matrix[i, j] = value/math.sqrt(norms[i]*norms[j])
                _emit(observer, 'mps_operator_progress', completed=i*q+j+1, total=q*q)
        if not np.all(np.isfinite(matrix)):
            raise FloatingPointError('Nonfinite MPS operator matrix.')
    except Exception:
        _emit(observer, 'mps_operator_failure', elapsed_seconds=time.monotonic()-started)
        raise
    _emit(observer, 'mps_operator_return', completed=q*q, total=q*q,
          elapsed_seconds=time.monotonic()-started)
    return matrix, cost


@dataclass
class MPSResult:
    model: object
    state: object
    energy: float
    diagnostics: dict

    def summary(self):
        """Finite variational evidence; never an ED spectrum or coverage claim."""
        return _plain({'method': 'finite_mps', 'dimension': int(self.model.dimension),
            'energy': self.energy, 'quality': {'status': 'variational_state_returned',
                'native_sweep_stable': self.diagnostics['native_sweep_stable'],
                'canonical_norm_defect': self.diagnostics['canonical_norm_defect'],
                'scope': 'One variational state; no certified ground energy, lowest-k spectrum, GSD or gap.'},
            'sector': self.diagnostics.get('sector'), 'diagnostics': self.diagnostics,
            'bond_entanglement': self.bond_entanglement(),
            'costs': {'estimate': self.diagnostics.get('resource_estimate'),
                'solve_elapsed_seconds': self.diagnostics['elapsed_seconds']}})

    def expectation(self, operands, *, memory_bytes):
        """Normalized expectation of an ordered local/string/loop word.

        The operand format is the existing ED product format. Repeated sites
        and parity-odd operators keep their full physical action.
        """
        measured, _ = product_expectations([self], {'word': operands}, memory_bytes=memory_bytes)
        return measured['word'][0]

    def bond_entanglement(self):
        """Schmidt probabilities and entropy for every ordered chain prefix.

        Natural logarithms. These are ordinary bipartite entropies, not TEE,
        MES or arbitrary disconnected physical-region reductions. This solver
        diagnostic does not qualify physical fermion parity; the entanglement
        measurement owns that check, without changing the saved pure state.
        """
        # A native return with an active mixer can retain noncanonical tensors.
        # Their stored S values are not yet the physical Schmidt spectrum. Use
        # native QR/SVD on a copy, also for historical retained states, without
        # changing the candidate, its gauge or its recorded convergence evidence.
        state = self.state.copy()
        if state.L > 1:
            state.canonical_form_finite(renormalize=False, cutoff=0.)
        probabilities = [np.sort(double_array(state.get_SR(i), 'Schmidt values', real=True)**2)[::-1]
                         for i in range(state.L-1)]
        return {'prefix_lengths': list(range(1, state.L)),
                'probability_order': 'descending',
                'canonical_norm_defect': float(np.linalg.norm(state.norm_test())),
                'scope': 'Pure-MPS chain-prefix Schmidt diagnostics; no physical fermion-parity check. Use the entanglement measurement for physical entropy qualification; no TEE or MES.',
                'probabilities': probabilities,
                'entropy': double_array(state.entanglement_entropy(), 'Entropy', real=True)}

    def overlap(self, other):
        """Normalized physical overlap for the same model and declared sector."""
        if (self.model.document != other.model.document or
                self.diagnostics.get('sector') != other.diagnostics.get('sector')):
            raise ValueError('MPS overlap requires the identical physical model and sector.')
        norms = [float(np.real(r.state.overlap(r.state))) for r in (self, other)]
        if not all(math.isfinite(x) and x > 0 for x in norms):
            raise FloatingPointError('Invalid MPS overlap normalization.')
        value = self.state.overlap(other.state)/math.sqrt(norms[0]*norms[1])
        if not np.isfinite(value):
            raise FloatingPointError('Nonfinite MPS overlap.')
        return value

    def save(self, path, *, observer=None):
        """Retain the native MPS and inputs in a new HDF5 file; never a full ket."""
        import h5py
        from tenpy.tools import hdf5_io
        _check_state(self.state, self.model)
        start = time.monotonic()
        _emit(observer, 'mps_persist_start')
        try:
            # Native generic list serialization creates an HDF5 object per
            # scalar and memoizes every handle. Long sweep histories then cost
            # far more memory than the MPS. Keep the complete public diagnostic
            # values in one JSON dataset, with round-tripping binary64 numbers;
            # undefined deltas use the same null convention as summary().
            diagnostics = json.dumps(_plain(self.diagnostics), allow_nan=False,
                                     separators=(',', ':'))
            with h5py.File(Path(path), 'x') as handle:
                hdf5_io.save_to_hdf5(handle, {'document': self.model.document, 'state': self.state,
                                            'energy': self.energy, 'diagnostics': diagnostics})
        except Exception:
            _emit(observer, 'mps_persist_failure', elapsed_seconds=time.monotonic()-start)
            raise
        _emit(observer, 'mps_persist_return', byte_count=Path(path).stat().st_size,
              elapsed_seconds=time.monotonic()-start)


def _leg_histogram(charges, slices):
    result = {}
    for q, begin, end in zip(charges, slices, slices[1:]):
        key = tuple(map(int, q))
        result[key] = result.get(key, 0)+int(end-begin)
    return result


def _physical_charge_layout(mod, tensors):
    """Express native virtual charges in the physical prefix convention."""
    zero = (0,)*len(mod)
    first = tensors[0][0]
    if len(first) != 1 or sum(first.values()) != 1:
        return None
    shift = _charge_add(zero, next(iter(first)), mod, -1)
    bonds, physical = [], []
    for left, site, right, total in tensors:
        bonds.append({_charge_add(q, shift, mod): n for q, n in left.items()})
        physical.append(site)
        shift = _charge_add(shift, total, mod)
    bonds.append({_charge_add(q, shift, mod): n for q, n in right.items()})
    return {'mod': mod, 'bonds': bonds, 'physical': physical}


def state_charge_layout(state):
    tensors = []
    for i in range(state.L):
        tensor = state.get_B(i, form=None)
        legs = [tensor.get_leg(label) for label in ('vL', 'p', 'vR')]
        if [leg.qconj for leg in legs] != [1, 1, -1]:
            return None
        tensors.append((*(_leg_histogram(leg.charges, leg.slices) for leg in legs), tuple(tensor.qtotal)))
    return _physical_charge_layout(tuple(map(int, state.chinfo.mod)), tensors)


def retained_storage(path):
    """Plan deserialization from stored block shapes, not former solve caps.

    Read small charge labels and JSON diagnostics, never tensor amplitudes.
    HDF5 compression/file length is not the in-memory tensor size. Keep native
    aliases' operator storage conservative and account for decoded histories.
    """
    import h5py
    total, operators, tensors = 0, 0, []
    with h5py.File(Path(path), 'r') as handle:
        def account(name, obj):
            nonlocal total
            if name.startswith('state/sites/'):
                return
            total += 512  # native objects, labels and container metadata
            if isinstance(obj, h5py.Dataset):
                if obj.dtype.kind in 'OSU':
                    # Native diagnostics/document strings contain serialized
                    # JSON; decoded Python records exceed their source bytes.
                    value = obj.asstr()[()]
                    total += 16*sum(len(str(v).encode()) for v in np.asarray(value).flat)
                else:
                    total += int(obj.size)*obj.dtype.itemsize
        handle.visititems(account)
        for site in handle['state/sites'].values():
            for name in site['opnames'].values():
                operators += sum(int(block.size)*block.dtype.itemsize+256
                             for block in site[name.asstr()[()]]['blocks'].values())
        for i in range(len(handle['state/tensors'])):
            tensor = handle[f'state/tensors/{i}']
            labels = {value.asstr()[()]: key for key, value in tensor['labels'].items()}
            legs = [tensor['legs'][labels[label]] for label in ('vL', 'p', 'vR')]
            if [int(leg.attrs['qconj']) for leg in legs] != [1, 1, -1]:
                tensors = []
                break
            tensors.append((*(_leg_histogram(leg['charges'][()], leg['slices'][()]) for leg in legs),
                            tuple(map(int, tensor['total_charge'][()]))))
        layout = (_physical_charge_layout(tuple(map(int, handle['state/chinfo/U1_ZN'][()])), tensors)
                  if tensors else None)
    return {'retained_bytes': total+operators, 'site_operator_bytes': operators, 'charge_layout': layout}


def load_result(path):
    """Reopen an owned native MPS artifact without a solve or dense expansion."""
    import h5py
    from tenpy.tools import hdf5_io
    with h5py.File(Path(path), 'r') as handle:
        # Old archives have one native object per statistic. Read independent
        # list entries through separate native loaders so their handle memos
        # do not accumulate across the entire history. The MPS object graph
        # still loads as a whole, preserving its native internal references.
        histories = {}
        for name in ('sweep_stats', 'update_stats'):
            group = handle.get('diagnostics/'+name)
            if isinstance(group, h5py.Group) and group.attrs.get(hdf5_io.ATTR_TYPE) == hdf5_io.REPR_DICT_SIMPLE:
                histories[name] = group
        data = hdf5_io.load_from_hdf5(handle, ignore_unknown=False,
            exclude=[group.name for group in histories.values()])
        for name, group in histories.items():
            columns = {}
            for key, column in group.items():
                if isinstance(column, h5py.Group) and column.attrs.get(hdf5_io.ATTR_TYPE) == hdf5_io.REPR_LIST:
                    columns[key] = [hdf5_io.load_from_hdf5(handle,
                        path=column.name+'/'+str(i), ignore_unknown=False)
                        for i in range(int(column.attrs[hdf5_io.ATTR_LEN]))]
                else:
                    columns[key] = hdf5_io.load_from_hdf5(handle, path=column.name, ignore_unknown=False)
            data['diagnostics'][name] = columns
    # Completed native-dictionary archives remain readable without migration.
    if isinstance(data['diagnostics'], str):
        data['diagnostics'] = json.loads(data['diagnostics'])
    model = interpret(data['document'])
    _check_state(data['state'], model)
    _check_sector(data['state'], data['diagnostics'].get('sector'))
    energy = double_array(data['energy'], 'Retained energy', real=True)
    if energy.ndim or not np.isfinite(energy):
        raise ValueError('Invalid retained MPS energy.')
    return MPSResult(model, data['state'], float(energy), data['diagnostics'])


def compare_results(results, *, observables, energy_tolerance, observable_tolerance, memory_bytes):
    """Compare explicit starts/refinements of one finite physical problem.

    Report variational energy, overlap and selected-observable changes without
    certifying a global ground state or interpreting different degenerate
    states as a measurement bug. The caller selects refinements and accuracy;
    native sweep stability alone is never the returned scientific verdict.
    """
    from autotqft.realization.observables import matrix_record

    if len(results) < 2 or not isinstance(observables, dict):
        raise ValueError('Compare at least two MPS results and explicitly named observables.')
    for value in (energy_tolerance, observable_tolerance):
        if isinstance(value, bool) or not math.isfinite(value) or value <= 0:
            raise ValueError('Comparison tolerances must be finite and positive.')
    first = results[0]
    if any(r.model.document != first.model.document or
           r.diagnostics.get('sector') != first.diagnostics.get('sector') for r in results):
        raise ValueError('Compare refinements of the identical physical model and sector.')
    if any(not math.isfinite(r.energy) for r in results):
        raise FloatingPointError('Nonfinite variational energy.')
    measured, estimate = product_expectations(results, observables, memory_bytes=memory_bytes)
    best = min(range(len(results)), key=lambda i: results[i].energy)
    pairs = []
    for i, j in itertools.combinations(range(len(results)), 2):
        overlap = results[i].overlap(results[j])
        changes = {name: float(abs(values[i]-values[j])) for name, values in measured.items()}
        delta = results[j].energy-results[i].energy
        pairs.append({'indices': [i, j], 'energy_change': delta,
            'energy_agrees': abs(delta) <= energy_tolerance,
            'normalized_overlap': {'real': float(np.real(overlap)), 'imaginary': float(np.imag(overlap))},
            'fidelity': float(abs(overlap)**2), 'observable_changes': changes,
            'selected_observables_agree': all(v <= observable_tolerance for v in changes.values()) if changes else None})
    return {'status': 'compared_variational_results', 'resource_estimate': estimate,
            'lowest_trial_energy_index': best,
            'higher_trial_energy_indices': [i for i, r in enumerate(results)
                if r.energy-results[best].energy > energy_tolerance],
            'energies': [r.energy for r in results],
            'native_sweep_stable': [r.diagnostics['native_sweep_stable'] for r in results],
            'bond_caps': [r.diagnostics['options']['trunc_params']['chi_max'] for r in results],
            'measured_observables': {name: matrix_record(np.asarray(values, dtype=np.complex128)[:, None])
                                     for name, values in measured.items()},
            'pairs': pairs, 'energy_tolerance': float(energy_tolerance),
            'observable_tolerance': float(observable_tolerance),
            'scope': 'Agreement of selected finite trials is empirical. A lower trial energy challenges a higher estimate only for the same variational target; differently constrained candidates can legitimately have different energies. Agreement does not certify the global ground space, its multiplicity or a gap. Different states in a degenerate space can have different observables.'}


def ed_overlap_estimate(result, reference, qs):
    """Bound selected-coordinate MPS contractions and original ED projections."""
    if result.model.document != reference.model.document:
        raise ValueError('ED overlap requires the identical physical Hamiltonian and geometry.')
    require_double_dtype(result.state.dtype, 'MPS overlap input')
    if not qs or any(type(q) is not int or not 1 <= q <= len(reference.energies) for q in qs):
        raise ValueError('Select nonempty prefixes of the retained ED states.')
    require_double_dtype(reference.states.dtype, 'Reference ED states')
    require_double_dtype(reference.energies.dtype, 'Reference ED energies', real=True)
    dimensions = [int(site.dim) for site in result.state.sites]
    full = math.prod(dimensions)
    indices = getattr(reference, 'physical_indices', None)
    rows = full if indices is None else len(indices)
    if not 0 < len(reference.energies) <= rows or reference.states.shape != (rows, len(reference.energies)):
        raise ValueError('ED states do not use the declared physical coordinates.')
    if indices is not None:
        indices = product_indices.array(indices, full, ordered=False)
        if len(np.unique(indices)) != len(indices):
            raise ValueError('Invalid ED physical coordinates.')
    # Retain only prefixes present in the original ED coordinate set. Native
    # canonicalization does not increase the source bonds; dense local arrays
    # and overlap/SVD work still need space even for charge-sparse MPS tensors.
    prefix, largest = 1, 1
    for dimension, bond in zip(dimensions, list(result.state.chi)+[1]):
        prefix *= dimension
        largest = max(largest, min(rows, prefix)*int(bond))
    item = np.dtype(np.result_type(result.state.dtype, reference.states.dtype)).itemsize
    retained = state_bytes(result.state) + reference.states.nbytes + reference.energies.nbytes
    if indices is not None:
        retained += product_indices.storage_bytes(full, len(indices))
    q = max(qs)
    bonds = [1]+list(map(int, result.state.chi))+[1]
    native_workspace = item*24*max(a*d*b for a, d, b in zip(bonds, dimensions, bonds[1:]))
    coordinate_bytes = 8*rows*(len(dimensions)+12)+item*(8*largest+4*rows)+native_workspace
    coordinate_bytes += 4*product_indices.storage_bytes(full, rows)
    svd_bytes = item*(12*rows*q+8*q*q+8*rows)
    peak = RUNTIME_ALLOWANCE_BYTES + 3*retained + coordinate_bytes + svd_bytes
    headroom = (peak+3)//4
    return {'estimated_peak_bytes': int(peak+headroom), 'runtime_allowance_bytes': RUNTIME_ALLOWANCE_BYTES,
        'retained_state_bytes': int(retained), 'coordinate_workspace_bytes': int(coordinate_bytes),
        'svd_workspace_bytes': int(svd_bytes), 'allocator_headroom_bytes': int(headroom),
        'full_dimension': full, 'reference_coordinate_count': rows,
        'scope': 'Selected ED coordinate prefixes, native finite-MPS canonicalization and sequential standard SVD projections; no complete physical ket. Includes dense native workspace and allocator margin.'}


def _ed_coordinate_amplitudes(source, indices, rows):
    """Contract requested amplitudes and disjoint omitted branches directly.

    In right-canonical form the uncontracted suffix is an isometry. Thus the
    squared norm of a prefix vector is the norm of its whole remaining branch.
    Sorted coordinate groups let us add omitted branch norms without forming
    their kets or subtracting nearly equal probabilities. Selected amplitudes
    keep the original ED row order and the MPS phase.
    """
    state = source.copy()
    state.canonical_form_finite(renormalize=False, cutoff=0.)
    dimensions = [int(site.dim) for site in state.sites]
    order = np.arange(rows) if indices is None else np.argsort(indices)
    values = order.astype(np.int64) if indices is None else product_indices.array(
        indices, math.prod(dimensions), ordered=False)[order].copy()
    digits = np.empty((rows, state.L), dtype=np.int64)
    for site in range(state.L-1, -1, -1):
        digits[:, site] = values % dimensions[site]
        values //= dimensions[site]
    starts = np.array([0], dtype=np.int64)
    prefixes = np.ones((1, 1), dtype=state.dtype)
    outside = 0.
    for site, dimension in enumerate(dimensions):
        labels = digits[:, site]
        boundaries = np.r_[True, labels[1:] != labels[:-1]]
        boundaries[starts] = True
        children = np.flatnonzero(boundaries)
        parents = np.searchsorted(starts, children, side='right')-1
        child_labels = labels[children]
        tensor = state.get_B(site, form='B').transpose(['vL', 'p', 'vR']).to_ndarray()
        require_double_dtype(tensor.dtype, 'MPS overlap tensor')
        following = np.empty((len(children), tensor.shape[2]), dtype=tensor.dtype)
        for physical in range(dimension):
            evolved = prefixes @ tensor[:, physical, :]
            selected = child_labels == physical
            kept = parents[selected]
            following[selected] = evolved[kept]
            omitted = np.ones(len(starts), dtype=bool)
            omitted[kept] = False
            outside = math.hypot(outside, float(np.linalg.norm(evolved[omitted])))
        starts, prefixes = children, following
    selected = np.empty(rows, dtype=state.dtype)
    selected[order] = prefixes[:, 0]
    norm = math.hypot(float(np.linalg.norm(selected)), outside)
    if not math.isfinite(norm) or norm <= 0:
        raise FloatingPointError('Invalid contracted MPS state.')
    return selected/norm, outside/norm


def ed_overlap(result, reference, *, qs, memory_bytes):
    """Compare a normalized MPS with selected retained ED spans, not GSD labels."""
    from scipy.linalg import svd
    from autotqft.realization.observables import matrix_record

    estimate = ed_overlap_estimate(result, reference, qs)
    indices = getattr(reference, 'physical_indices', None)
    selected, outside = _ed_coordinate_amplitudes(result.state, indices, estimate['reference_coordinate_count'])
    prefixes = []
    for q in sorted(set(qs)):
        states = reference.states[:, :q]
        u, singular, _ = svd(states, full_matrices=False, check_finite=True, lapack_driver='gesdd')
        threshold = np.finfo(np.float64).eps*max(states.shape)*singular[0]
        rank = int(np.count_nonzero(singular > threshold))
        basis = u[:, :rank]
        coordinates = basis.conj().T @ selected
        projection = basis @ coordinates
        residual = selected-projection
        prefixes.append({'q': q, 'rank': rank, 'energies': reference.energies[:q].tolist(),
            'reference_gram_defect': float(np.linalg.norm(states.conj().T @ states-np.eye(q))),
            'overlaps': matrix_record((states.conj().T @ selected)[:, None]),
            'projected_weight': float(np.linalg.norm(coordinates)**2),
            'distance_to_span': math.hypot(float(np.linalg.norm(residual)), outside)})
    return {'mps_energy': result.energy, 'normalized_state': True,
        'reference_coordinate_weight': float(np.linalg.norm(selected)**2), 'prefixes': prefixes,
        'scope': 'Normalized MPS overlap with original selected ED spans. SVD determines span rank and projector without replacing the original ED columns. ED convergence, lowest-index coverage, sector completeness and physical manifold selection remain separate; no GSD or gap certificate.'}


def solve(document, *, options, memory_bytes, sector=None, initial=None, seed=0, observer=None, orthogonal_to=(),
          stop_requested=None):
    """One explicit finite DMRG experiment using native TeNPy options.

    Require a bond cap and sweep allocation. Native precision tolerances remain
    configurable; they change convergence requests, never float precision.
    ``initial`` is an explicit product state or a previous result for the same
    model. A previous result is copied, preserving the earlier experiment.
    Otherwise the recorded seed generates normalized real product amplitudes,
    or one exact basis product in the requested diagonal-charge sector. Sector
    charges/labels have the same definition as ED and are enforced natively.
    ``orthogonal_to`` supplies explicit retained same-model/sector MPS to the
    native engine. Approximate references and finite bonds can bias the result;
    this is not a lowest-index or ground-manifold completeness certificate.

    ``memory_bytes`` is an optional prior estimate, never an execution limit.
    Complete-path and native RAM estimates are returned as diagnostics; the
    caller owns admission. This method does not own C or a research policy.
    An optional ``stop_requested`` callable represents an explicit external
    decision. After a completed native sweep iteration it can request ordinary
    native cleanup and return of the current MPS, without declaring convergence.
    """
    from tenpy.algorithms.dmrg import TwoSiteDMRGEngine
    from tenpy.networks.mps import MPS

    if stop_requested is not None and not callable(stop_requested):
        raise TypeError('stop_requested must be a callable or None.')
    options = _options(options)
    sector = _sector(sector, options)
    products, native = compile_mpo(document, memory_bytes=memory_bytes,
        charges=None if sector is None else sector['charges'], observer=observer,
        orthogonal_projection=bool(orthogonal_to))
    cost = _storage_estimate(products, native, options, initial, sector, orthogonal_to)
    _emit(observer, 'dmrg_resource_estimate', **cost)
    if len(products.dimensions) < 3:
        raise ValueError('This native two-site sweep needs at least three physical factors; use ED below that.')
    if isinstance(initial, MPSResult):
        if initial.model.document != products.model.document or initial.diagnostics.get('sector') != sector:
            raise ValueError('This warm start requires the identical physical model and sector.')
        state = initial.state.copy()
        start_kind = 'retained_mps_copy'
    else:
        if initial is None:
            if sector is None:
                rng = np.random.default_rng(seed)
                initial = [rng.standard_normal(d) for d in products.dimensions]
                initial = [x/np.linalg.norm(x) for x in initial]
                start_kind = 'seeded_real_product'
            else:
                initial = conserved_sectors.product_state(products.dimensions, sector,
                    memory_bytes=memory_bytes, seed=seed)['basis_indices']
                start_kind = 'seeded_sector_product'
        else:
            start_kind = 'explicit_product'
        if len(initial) != len(products.dimensions):
            raise ValueError('Supply one initial state per physical factor.')
        for axis, local in enumerate(initial):
            if isinstance(local, int) and (isinstance(local, bool) or not 0 <= local < products.dimensions[axis]):
                raise ValueError('Initial physical basis indices must be in range.')
            if not isinstance(local, (int, str)):
                values = double_array(local, 'Initial product amplitudes', real=products.dtype.kind == 'f')
                if values.shape != (products.dimensions[axis],) or not np.all(np.isfinite(values)) or np.linalg.norm(values) == 0:
                    raise ValueError('Invalid initial product state.')
                if sector is not None:
                    charges = native.lat.mps_sites()[axis].leg.to_qflat()[values != 0]
                    if np.any(charges != charges[0]):
                        raise ValueError('A sector product start cannot superpose different local charges.')
        state = MPS.from_product_state(native.lat.mps_sites(), initial, bc='finite',
                                       dtype=products.dtype, unit_cell_width=len(initial))
    _check_state(state, products.model, real=products.dtype.kind == 'f')
    _check_sector(state, sector)
    # TrivialLattice stores every (possibly different) chain site in one unit
    # cell. Its "sites per ring" is therefore the full finite chain length,
    # not a physical transverse width. Admit that already costed chain through
    # the native geometry sanity option instead of its default 18-site limit.
    options['max_N_sites_per_ring'] = len(products.dimensions)
    start = time.monotonic()
    _emit(observer, 'dmrg_initialize_start', dimension=products.model.dimension, options=deepcopy(options))
    warnings = _KrylovWarnings(observer)
    native_logger = logging.getLogger('tenpy.linalg.krylov_based')
    native_logger.addHandler(warnings)
    try:
        constraints = [r.state.copy() for r in orthogonal_to]
        explicitly_stopped = False
        engine_type = TwoSiteDMRGEngine
        if stop_requested is not None:
            class ControlledDMRG(TwoSiteDMRGEngine):
                # Extend the public native stopping hook, not its iteration or
                # eigensolver. run() still owns cleanup, canonicalization and
                # return of its completed iteration's result.
                def stopping_criterion(self, iteration_start_time):
                    nonlocal explicitly_stopped
                    if super().stopping_criterion(iteration_start_time):
                        return True
                    if self.sweeps > 0 and stop_requested():
                        explicitly_stopped = True
                        _emit(observer, 'dmrg_stop_requested', sweep=self.sweeps)
                        return True
                    return False
            engine_type = ControlledDMRG
        engine = engine_type(state, native, options, orthogonal_to=constraints)
        estimate = float(engine.estimate_RAM(mem_saving_factor=1.0))
        _emit(observer, 'dmrg_initialize_return', native_ram_estimate_MB=estimate)

        def progress(current):
            # Native checkpoint events are between sweeps. Observation is passive.
            values = {k: v[-1] for k, v in current.sweep_stats.items() if v}
            if 'E' in values:
                values['E'] -= products.projection_energy_shift
            _emit(observer, 'dmrg_sweep', **values)

        engine.checkpoint.connect(progress)
        _emit(observer, 'dmrg_solve_start')
        native_energy, state = engine.run()
        progress(engine)
        _check_state(state, products.model, real=products.dtype.kind == 'f')
        _check_sector(state, sector)
        shift = products.projection_energy_shift
        energy = native.H_MPO.expectation_value(state)-shift
        if not np.isfinite(energy) or abs(np.imag(energy)) > 1e-10*max(1., abs(energy)):
            raise FloatingPointError('Invalid Hermitian MPS energy expectation.')
        diagnostics = {'backend': 'TeNPy TwoSiteDMRGEngine',
            'backend_version': importlib.metadata.version('physics-tenpy'),
            'scalar_dtype': products.dtype.name, 'full_dimension': products.model.dimension,
            'hermiticity': products.hermiticity,
            'real_arithmetic_evidence': products.real_arithmetic_evidence,
            'coefficient_conversion_operator_norm_error_estimate': products.conversion_error,
            'mpo_bonds': list(native.H_MPO.chi), 'mps_bonds': list(state.chi),
            'native_ram_estimate_MB': estimate, 'initial_state': start_kind,
            'resource_estimate': cost,
            'initial_seed': seed if start_kind.startswith('seeded_') else None,
            'sector': sector, 'sector_invariance': products.charge_invariance,
            'physical_charge': state.get_total_charge(only_physical_legs=True).tolist(),
            'options': engine.options.as_dict(), 'sweep_stats': deepcopy(engine.sweep_stats),
            'update_stats': deepcopy(engine.update_stats),
            'native_sweep_stable': bool(engine.is_converged()),
            'termination_reason': ('explicit_stop_at_native_checkpoint' if explicitly_stopped
                                   else 'native_stopping_criterion'),
            'native_local_energy': float(np.real(native_energy))-shift,
            'projection_energy_shift': shift,
            'projection_norm_upper_estimate': products.projection_norm_upper_estimate,
            'sweep_energy_convention': 'native shifted MPO' if constraints else 'physical Hamiltonian',
            'canonical_norm_defect': float(np.linalg.norm(state.norm_test())),
            'krylov_reconstruction_norms': list(warnings.norms),
            'elapsed_seconds': time.monotonic()-start,
            'scope': 'One variational MPS. Sweep stability does not certify its ground-state or observable accuracy.'}
        if constraints:
            from autotqft.realization.observables import matrix_record
            result = MPSResult(products.model, state, float(np.real(energy)), diagnostics)
            _emit(observer, 'dmrg_orthogonality_start', total=len(constraints))
            overlaps = []
            for i, reference in enumerate(orthogonal_to):
                overlaps.append(result.overlap(reference))
                _emit(observer, 'dmrg_orthogonality_progress', completed=i+1, total=len(constraints))
            diagnostics['orthogonality'] = {'reference_count': len(constraints),
                'reference_energies': [r.energy for r in orthogonal_to],
                'normalized_overlaps': matrix_record(np.asarray(overlaps)[:, None]),
                'maximum_absolute_overlap': float(max(abs(x) for x in overlaps)),
                'scope': 'Overlap with explicit variational references, not an eigenvalue index, gap or complete manifold. Inaccurate references may exclude physical low-energy components.'}
            _emit(observer, 'dmrg_orthogonality_return', completed=len(constraints), total=len(constraints))
        diagnostics['elapsed_seconds'] = time.monotonic()-start
    except Exception as exc:
        _emit(observer, 'dmrg_failure', reason=str(exc), elapsed_seconds=time.monotonic()-start)
        raise
    finally:
        native_logger.removeHandler(warnings)
    _emit(observer, 'dmrg_return', energy=float(np.real(energy)),
          native_sweep_stable=diagnostics['native_sweep_stable'],
          elapsed_seconds=diagnostics['elapsed_seconds'])
    return MPSResult(products.model, state, float(np.real(energy)), diagnostics)
