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
import math
from pathlib import Path
import time

import numpy as np

from autotqft.lattice.model import interpret
from autotqft.realization.matrix_free import compile_local_products, ReferenceUnavailable
from autotqft.realization import conserved_sectors
from autotqft.realization.numerical_precision import double_array, require_double_dtype
from autotqft.realization.observables import product_document


def _emit(observer, phase, **values):
    def scalar(value):
        if isinstance(value, np.generic):
            value = value.item()
        if isinstance(value, float) and not math.isfinite(value):
            return None  # Native first-sweep deltas are undefined; walltime limit is disabled.
        if isinstance(value, dict):
            return {k: scalar(v) for k, v in value.items()}
        if isinstance(value, (list, tuple)):
            return [scalar(v) for v in value]
        return value
    if observer is not None:
        try:
            observer({'phase': phase, **scalar(values)})
        except Exception:
            pass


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
    cache, estimated = {}, 128*2**20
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
        if estimated > products.memory_bytes:
            raise ReferenceUnavailable('Native charge-component expansion exceeds the compiler allocation.')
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


def compile_mpo(document, *, memory_bytes, charges=None, observer=None):
    """Return checked local products and their finite, untruncated native MPO.

    All geometry, winding, operator order and JW strings are already explicit
    in the shared products. Optional diagonal charges use the same integer
    sum/product convention as ED, after exact conservation checks. Native sites
    preserve the physical basis order and add no grading. A periodic physical
    Hamiltonian still has a finite open MPS; its
    boundary-crossing interactions remain in the MPO.
    """
    from tenpy.models.lattice import TrivialLattice
    from tenpy.models.model import MPOModel
    from tenpy.networks.mpo import MPOGraph
    from tenpy.networks.terms import TermList

    start = time.monotonic()
    _emit(observer, 'mpo_compile_start')
    try:
        products = compile_local_products(document, memory_bytes=memory_bytes, hermitian=True,
                                          real_factors=True, observer=observer)
        sites, evidence = _sites(products, charges)
        products.charge_invariance = evidence
        terms, strengths = [], []
        for j, (coefficient, factors) in enumerate(_neutral_products(products, sites)):
            term = []
            for matrix, i in factors:
                name = f'product{j}'
                sites[i].add_op(name, matrix, need_JW=False)
                term.append((name, i))
            terms.append(term or [('Id', 0)])
            strengths.append(coefficient)
        # Keep the exact zero Hamiltonian representable as well.
        if not terms:
            terms, strengths = [[('Id', 0)]], [0.0]
        graph = MPOGraph.from_term_list(TermList(terms, np.asarray(strengths, dtype=products.dtype)),
                                       sites, 'finite', unit_cell_width=len(sites))
        mpo = graph.build_MPO()
        require_double_dtype(mpo.dtype, 'MPO', real=products.dtype.kind == 'f')
        native = MPOModel(TrivialLattice(sites, bc_MPS='finite', bc='open'), mpo)
    except Exception as exc:
        _emit(observer, 'mpo_compile_failure', reason=str(exc))
        raise
    _emit(observer, 'mpo_compile_return', sites=len(sites), dimension=products.model.dimension,
          bonds=list(mpo.chi), scalar_dtype=products.dtype.name,
          elapsed_seconds=time.monotonic()-start)
    return products, native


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


@dataclass
class MPSResult:
    model: object
    state: object
    energy: float
    diagnostics: dict

    def expectation(self, operands, *, memory_bytes):
        """Normalized expectation of an ordered local/string/loop word.

        The operand format is the existing ED product format. Repeated sites
        and parity-odd operators keep their full physical action.
        """
        products = compile_local_products(product_document(self.model, operands),
                                          memory_bytes=memory_bytes)
        value = 0.0
        for coefficient, term in _neutral_products(products, self.state.sites):
            value += coefficient*(self.state.expectation_value_term(term, autoJW=False)
                                  if term else 1.0)
        if not np.isfinite(value):
            raise FloatingPointError('Nonfinite MPS observation.')
        return value

    def bond_entanglement(self):
        """Schmidt probabilities and entropy for every ordered chain prefix.

        Natural logarithms. These are ordinary bipartite entropies, not TEE,
        MES or arbitrary disconnected physical-region reductions.
        """
        probabilities = [np.sort(double_array(self.state.get_SR(i), 'Schmidt values', real=True)**2)[::-1]
                         for i in range(self.state.L-1)]
        return {'prefix_lengths': list(range(1, self.state.L)),
                'probability_order': 'descending',
                'probabilities': probabilities,
                'entropy': double_array(self.state.entanglement_entropy(), 'Entropy', real=True)}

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

    def save(self, path):
        """Retain the native MPS and inputs in a new HDF5 file; never a full ket."""
        import h5py
        from tenpy.tools import hdf5_io
        _check_state(self.state, self.model)
        with h5py.File(Path(path), 'x') as handle:
            hdf5_io.save_to_hdf5(handle, {'document': self.model.document, 'state': self.state,
                                        'energy': self.energy, 'diagnostics': self.diagnostics})


def load_result(path):
    """Reopen an owned native MPS artifact without a solve or dense expansion."""
    import h5py
    from tenpy.tools import hdf5_io
    with h5py.File(Path(path), 'r') as handle:
        data = hdf5_io.load_from_hdf5(handle, ignore_unknown=False)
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
    measured = {name: [r.expectation(word, memory_bytes=memory_bytes) for r in results]
                for name, word in observables.items()}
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
    return {'status': 'compared_variational_results', 'lowest_trial_energy_index': best,
            'higher_trial_energy_indices': [i for i, r in enumerate(results)
                if r.energy-results[best].energy > energy_tolerance],
            'energies': [r.energy for r in results],
            'native_sweep_stable': [r.diagnostics['native_sweep_stable'] for r in results],
            'bond_caps': [r.diagnostics['options']['trunc_params']['chi_max'] for r in results],
            'measured_observables': {name: matrix_record(np.asarray(values, dtype=np.complex128)[:, None])
                                     for name, values in measured.items()},
            'pairs': pairs, 'energy_tolerance': float(energy_tolerance),
            'observable_tolerance': float(observable_tolerance),
            'scope': 'Agreement of selected finite trials is empirical. A lower trial energy challenges a higher-energy result; agreement does not certify the global ground space, its multiplicity or a gap. Different states in a degenerate space can have different observables.'}


def solve(document, *, options, memory_bytes, sector=None, initial=None, seed=0, observer=None):
    """One explicit finite DMRG experiment using native TeNPy options.

    Require a bond cap and sweep allocation. Native precision tolerances remain
    configurable; they change convergence requests, never float precision.
    ``initial`` is an explicit product state or a previous result for the same
    model. A previous result is copied, preserving the earlier experiment.
    Otherwise the recorded seed generates normalized real product amplitudes,
    or one exact basis product in the requested diagonal-charge sector. Sector
    charges/labels have the same definition as ED and are enforced natively.

    ``memory_bytes`` is the shared compiler's planning allocation, not a task
    kill threshold or a certified MPS peak estimate. Native RAM estimates are
    returned as diagnostics. This method does not own C or a research policy.
    """
    from tenpy.algorithms.dmrg import TwoSiteDMRGEngine
    from tenpy.networks.mps import MPS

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
    products, native = compile_mpo(document, memory_bytes=memory_bytes,
        charges=None if sector is None else sector['charges'], observer=observer)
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
    start = time.monotonic()
    _emit(observer, 'dmrg_initialize_start', dimension=products.model.dimension, options=deepcopy(options))
    try:
        engine = TwoSiteDMRGEngine(state, native, options)
        estimate = float(engine.estimate_RAM(mem_saving_factor=1.0))
        _emit(observer, 'dmrg_initialize_return', native_ram_estimate_MB=estimate)

        def progress(current):
            # Native checkpoint events are between sweeps. Observation is passive.
            _emit(observer, 'dmrg_sweep', **{k: v[-1] for k, v in current.sweep_stats.items() if v})

        engine.checkpoint.connect(progress)
        _emit(observer, 'dmrg_solve_start')
        native_energy, state = engine.run()
        progress(engine)
        _check_state(state, products.model, real=products.dtype.kind == 'f')
        _check_sector(state, sector)
        energy = native.H_MPO.expectation_value(state)
        if not np.isfinite(energy) or abs(np.imag(energy)) > 1e-10*max(1., abs(energy)):
            raise FloatingPointError('Invalid Hermitian MPS energy expectation.')
        diagnostics = {'backend': 'TeNPy TwoSiteDMRGEngine',
            'backend_version': importlib.metadata.version('physics-tenpy'),
            'scalar_dtype': products.dtype.name, 'full_dimension': products.model.dimension,
            'hermiticity': products.hermiticity,
            'real_arithmetic_evidence': products.real_arithmetic_evidence,
            'mpo_bonds': list(native.H_MPO.chi), 'mps_bonds': list(state.chi),
            'native_ram_estimate_MB': estimate, 'initial_state': start_kind,
            'initial_seed': seed if start_kind.startswith('seeded_') else None,
            'sector': sector, 'sector_invariance': products.charge_invariance,
            'physical_charge': state.get_total_charge(only_physical_legs=True).tolist(),
            'options': engine.options.as_dict(), 'sweep_stats': deepcopy(engine.sweep_stats),
            'update_stats': deepcopy(engine.update_stats),
            'native_sweep_stable': bool(engine.is_converged()),
            'native_local_energy': float(np.real(native_energy)),
            'canonical_norm_defect': float(np.linalg.norm(state.norm_test())),
            'elapsed_seconds': time.monotonic()-start,
            'scope': 'One variational MPS. Sweep stability does not certify its ground-state or observable accuracy.'}
    except Exception as exc:
        _emit(observer, 'dmrg_failure', reason=str(exc), elapsed_seconds=time.monotonic()-start)
        raise
    _emit(observer, 'dmrg_return', energy=float(np.real(energy)),
          native_sweep_stable=diagnostics['native_sweep_stable'],
          elapsed_seconds=diagnostics['elapsed_seconds'])
    return MPSResult(products.model, state, float(np.real(energy)), diagnostics)
