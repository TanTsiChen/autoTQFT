"""Finite MPS method adapter, using TeNPy's standard two-site DMRG.

The physical model and ordered, graded operator products have the same owners
as ED. TeNPy supplies MPO construction, contractions, SVD and local solvers.
This module does not infer phases, select research parameters, count ground
states or treat sweep stability as ground-state/observable convergence.
"""

from copy import deepcopy
from dataclasses import dataclass
import importlib.metadata
import math
from pathlib import Path
import time

import numpy as np

from autotqft.lattice.model import interpret
from autotqft.realization.matrix_free import compile_local_products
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


def compile_mpo(document, *, memory_bytes, observer=None):
    """Return checked local products and their finite, untruncated native MPO.

    All geometry, winding, operator order and JW strings are already explicit
    in the shared products. Native sites have trivial charges and no additional
    grading. A periodic physical Hamiltonian still has a finite open MPS; its
    boundary-crossing interactions remain in the MPO.
    """
    from tenpy.linalg import np_conserved as npc
    from tenpy.models.lattice import TrivialLattice
    from tenpy.models.model import MPOModel
    from tenpy.networks.mpo import MPOGraph
    from tenpy.networks.site import Site
    from tenpy.networks.terms import TermList

    start = time.monotonic()
    _emit(observer, 'mpo_compile_start')
    try:
        products = compile_local_products(document, memory_bytes=memory_bytes, hermitian=True,
                                          real_factors=True, observer=observer)
        sites = [Site(npc.LegCharge.from_trivial(d), sort_charge=False)
                 for d in products.dimensions]
        terms, strengths = [], []
        for j, (coefficient, factors) in enumerate(products.terms):
            term = []
            for i, matrix in factors:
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
    dimensions = tuple(model.spaces[s].dimension for s in model.assignment)
    if state.bc != 'finite' or tuple(site.dim for site in state.sites) != dimensions:
        raise ValueError('MPS must use the complete finite physical chain in its declared order.')
    require_double_dtype(state.dtype, 'MPS', real=real)
    for i in range(state.L):
        tensor = state.get_B(i)
        require_double_dtype(tensor.dtype, 'MPS tensor', real=real)
        if not np.all(np.isfinite(tensor.to_ndarray())):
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
        from tenpy.linalg import np_conserved as npc
        products = compile_local_products(product_document(self.model, operands),
                                          memory_bytes=memory_bytes)
        value = 0.0
        for coefficient, factors in products.terms:
            term = []
            for i, matrix in factors:
                leg = self.state.sites[i].leg
                tensor = npc.Array.from_ndarray(matrix, [leg, leg.conj()], labels=['p', 'p*'])
                term.append((tensor, i))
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
        probabilities = [double_array(self.state.get_SR(i), 'Schmidt values', real=True)**2
                         for i in range(self.state.L-1)]
        return {'prefix_lengths': list(range(1, self.state.L)),
                'probabilities': probabilities,
                'entropy': double_array(self.state.entanglement_entropy(), 'Entropy', real=True)}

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
    energy = double_array(data['energy'], 'Retained energy', real=True)
    if energy.ndim or not np.isfinite(energy):
        raise ValueError('Invalid retained MPS energy.')
    return MPSResult(model, data['state'], float(energy), data['diagnostics'])


def solve(document, *, options, memory_bytes, initial=None, seed=0, observer=None):
    """One explicit finite DMRG experiment using native TeNPy options.

    Require a bond cap and sweep allocation. Native precision tolerances remain
    configurable; they change convergence requests, never float precision.
    ``initial`` is an explicit product state or a previous result for the same
    model. A previous result is copied, preserving the earlier experiment.
    Otherwise the recorded seed generates normalized real product amplitudes.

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
    products, native = compile_mpo(document, memory_bytes=memory_bytes, observer=observer)
    if len(products.dimensions) < 3:
        raise ValueError('This native two-site sweep needs at least three physical factors; use ED below that.')
    if isinstance(initial, MPSResult):
        if initial.model.document != products.model.document:
            raise ValueError('This warm start requires the identical physical model.')
        state = initial.state.copy()
        start_kind = 'retained_mps_copy'
    else:
        if initial is None:
            rng = np.random.default_rng(seed)
            initial = [rng.standard_normal(d) for d in products.dimensions]
            initial = [x/np.linalg.norm(x) for x in initial]
            start_kind = 'seeded_real_product'
        else:
            start_kind = 'explicit_product'
        if len(initial) != len(products.dimensions):
            raise ValueError('Supply one initial state per physical factor.')
        for local in initial:
            if not isinstance(local, (int, str)):
                values = double_array(local, 'Initial product amplitudes', real=products.dtype.kind == 'f')
                if not np.all(np.isfinite(values)) or np.linalg.norm(values) == 0:
                    raise ValueError('Invalid initial product state.')
        state = MPS.from_product_state(native.lat.mps_sites(), initial, bc='finite',
                                       dtype=products.dtype, unit_cell_width=len(initial))
    _check_state(state, products.model, real=products.dtype.kind == 'f')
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
            'initial_seed': seed if start_kind == 'seeded_real_product' else None,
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
