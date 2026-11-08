"""Native allocation controls for selected-operation estimates; no resource gates."""
from contextlib import nullcontext
from pathlib import Path
import gc
import json
import tempfile
import tracemalloc
import unittest
import warnings
import weakref
from unittest.mock import patch

import numpy as np
from tenpy.algorithms import dmrg
from tenpy.algorithms.mps_common import TwoSiteH
from tenpy.linalg import np_conserved as npc
from tenpy.networks.mps import MPS
from tenpy.networks.mpo import MPOEnvironment
from tenpy.models.fermions_spinless import FermionChain
from autotqft.numerical import mps, mps_mes
from autotqft.numerical.states_test import native, dicke, basis_for
from autotqft.numerical.mps_mes_test import charged, NO_DISCARD
from autotqft.numerical import mps_memory as r


def payload(value):
    return value.size*np.dtype(value.dtype).itemsize


def phase_products(mpo, terms):
    """The same H with a complex first factor and compensating coefficient."""
    from tenpy.networks.terms import TermList
    products, coefficients = [], []
    for term, coefficient in terms:
        changed = list(term)
        name, i = changed[0]
        alternate = 'phase_' + name
        if alternate not in mpo.sites[i].opnames:
            mpo.sites[i].add_op(alternate, 1j*mpo.sites[i].get_op(name), hc=False)
        changed[0] = (alternate, i)
        products.append(changed)
        coefficients.append(-1j*coefficient)
    return TermList(products, coefficients)


class Requirements(unittest.TestCase):
    def test_selected_products_plan_charge_changes_and_retained_inputs(self):
        import h5py
        from tenpy.networks.terms import TermList
        from autotqft.lattice import interpret
        from autotqft.numerical import hamiltonian, mps_moments
        from autotqft.numerical.hamiltonian_test import chain
        from autotqft.numerical.mps_moments_test import native_ray
        physical = interpret(chain('spinless_fermion', 8))
        model, _ = hamiltonian.mpo(physical, charges=[[0, 1]]*8, return_terms=True)
        mpo = model.H_MPO
        for site in mpo.sites:
            site.add_op('annihilate', np.array([[0., 1.], [0., 0.]]),
                        need_JW=True, permute_dense=False)
        terms = TermList([[('annihilate', 0)],
                         [('JW', i) for i in range(5)]+[('annihilate', 5)]],
                        np.array([1., 1j], np.complex128))
        rng = np.random.default_rng(509)
        states = []
        for charge in (2, 3):
            ray = rng.normal(size=256)+1j*rng.normal(size=256)
            ray[[i.bit_count() != charge for i in range(256)]] = 0
            states.append(native_ray(ray/np.linalg.norm(ray), mpo.sites, [charge]))
        with patch.object(npc, 'tensordot', side_effect=AssertionError('Planning contraction')):
            planned = r.product_matrix_elements_requirements(states[0], mpo, states[1], terms)
        original, insert = npc.tensordot, mps_moments._products
        contractions, cached = [], []
        def contract(a, b, *args, **kwargs):
            value = original(a, b, *args, **kwargs)
            contractions.append(sum(payload(x) for x in (a, b, value)))
            return value
        def inspect(environment, *args):
            value = insert(environment, *args)
            arrays = {id(x): x for x in [*environment.cache.values(),
                *environment.cache.short_term_cache.values()] if isinstance(x, npc.Array)}
            cached.append(sum(payload(x) for x in arrays.values()))
            return value
        with patch.object(npc, 'tensordot', contract), patch.object(mps_moments, '_products', inspect):
            measured = mps_moments.product_matrix_elements(states[0], mpo, states[1], terms, shift=.3)
        self.assertGreater(np.linalg.norm(measured['matrix_elements']), 1e-4)
        self.assertLessEqual(max(contractions), planned['stage_workspace_bytes']['local_products'])
        self.assertLessEqual(max(cached), planned['environment_bytes'])
        self.assertEqual(measured['contracted_sites'], planned['contracted_sites'])
        self.assertNotIn('energy', planned['stage_workspace_bytes'])
        with tempfile.TemporaryDirectory() as directory:
            paths = [Path(directory)/f'state-{i}.h5' for i in range(2)]
            for path, state in zip(paths, states):
                mps.save(path, state, basis_for([2]*8))
            read = h5py.Dataset.__getitem__
            def metadata(dataset, key):
                if '/tensors/' in dataset.name and '/data/' in dataset.name:
                    raise AssertionError('Amplitude read')
                return read(dataset, key)
            with patch.object(h5py.Dataset, '__getitem__', metadata):
                stored = r.product_matrix_elements_requirements(paths[0], mpo, paths[1], terms)
            for key in ('environment_bytes', 'contracted_sites', 'dtype'):
                self.assertEqual(stored[key], planned[key])
            # Serialization may materialize native scalar/aliased payloads;
            # contraction shapes agree, byte-identical ownership is not assumed.
            self.assertGreaterEqual(stored['resident_bytes'], planned['resident_bytes'])
            self.assertGreater(stored['stage_workspace_bytes']['load_preparation'], 0)

    def test_moment_planning_releases_mpo_without_cyclic_collection(self):
        from autotqft.lattice import interpret
        from autotqft.numerical import hamiltonian
        from autotqft.numerical.hamiltonian_test import chain
        model, terms = hamiltonian.mpo(interpret(chain('hardcore_boson', 6)),
                                       charges=[[0, 1]]*6, return_terms=True)
        state = MPS.from_product_state(model.H_MPO.sites, ['1', '0']*3,
                                      dtype=np.float64, unit_cell_width=1)

        def broken_finish(*args, **kwargs):
            raise RuntimeError('report failed')

        def plan(cross, failed):
            mpo = model.H_MPO.copy()
            reference = weakref.ref(mpo)
            failure = patch.object(r, '_finish', broken_finish) if failed else nullcontext()
            with failure:
                try:
                    if cross == 'selected':
                        r.product_matrix_elements_requirements(state, mpo, state, terms)
                    elif cross:
                        r.local_second_moment_requirements(state, mpo, state, terms)
                    else:
                        r.local_variance_requirements(state, mpo, terms)
                    self.assertFalse(failed)
                except RuntimeError as error:
                    self.assertTrue(failed)
                    self.assertEqual(str(error), 'report failed')
            return reference

        enabled = gc.isenabled()
        gc.disable()
        try:
            for cross in (False, True, 'selected'):
                for failed in (False, True):
                    for call in range(3):
                        with self.subTest(cross=cross, failed=failed, call=call):
                            reference = plan(cross, failed)
                            self.assertIsNone(reference())
        finally:
            if enabled:
                gc.enable()

    def test_cross_moment_right_update_with_unequal_mpo_cuts(self):
        from tenpy.networks.site import Site
        from tenpy.networks.mpo import MPOGraph
        from tenpy.networks.terms import TermList
        from autotqft.numerical import mps_moments
        from autotqft.numerical.mps_moments_test import native_ray
        # H swaps the first two sites. Its large middle MPO bond contracts
        # unequal bra/ket bonds; the right update uses both neighbouring cuts.
        d = 12
        sites = [Site(npc.LegCharge.from_trivial(d), sort_charge=False) for _ in range(3)]
        products = []
        for i in range(d):
            for j in range(d):
                operator = np.zeros((d, d))
                operator[i, j] = 1.
                for site in sites[:2]:
                    site.add_op(f'E{i}_{j}', operator, hc=False)
                products.append([(f'E{i}_{j}', 0), (f'E{j}_{i}', 1)])
        terms = TermList(products, np.ones(len(products), dtype=np.float64))
        mpo = MPOGraph.from_term_list(terms, sites, 'finite', unit_cell_width=1).build_MPO()
        a = np.zeros((d, d, d))
        b = np.zeros_like(a)
        a[0, :, :] = np.eye(d)/np.sqrt(d)
        b[:, :, 0] = np.eye(d)/np.sqrt(d)
        states = [native_ray(ray.reshape(-1), sites, []) for ray in (a, b)]
        for bra, ket in (states, states[::-1]):
            with self.subTest(bra_bonds=bra.chi, ket_bonds=ket.chi):
                with patch.object(npc, 'tensordot', side_effect=AssertionError('No planning contraction')):
                    planned = r.local_second_moment_requirements(bra, mpo, ket, terms,
                                                                 runtime_bytes=0)
                native_contract = npc.tensordot
                contractions = []
                def contract(a, b, *args, **kwargs):
                    result = native_contract(a, b, *args, **kwargs)
                    contractions.append(sum(payload(v) for v in (a, b, result)))
                    return result
                with patch.object(npc, 'tensordot', contract):
                    result = mps_moments.second_moment(bra, mpo, ket, terms, shift=.3)
                self.assertLessEqual(max(contractions), planned['stage_workspace_bytes']['local_products'])
                # H**2=I, H|ket>=|ket> in one ordering, and overlap=1/d.
                self.assertAlmostEqual(result['second_moment'], .49/d, delta=2e-12)

    def test_cross_sector_moment_counts_entangled_right_environments(self):
        from autotqft.lattice import interpret
        from autotqft.numerical import hamiltonian, mps_moments
        from autotqft.numerical.hamiltonian_test import chain
        from autotqft.numerical.mps_moments_test import native_ray
        prefix, suffix = 12, 10
        length = prefix+suffix
        model, terms = hamiltonian.mpo(interpret(chain('hardcore_boson', length)),
                                     charges=[[0, 1]]*length, return_terms=True)
        ray = np.random.default_rng(417).normal(size=2**suffix)
        ray[np.array([i.bit_count() for i in range(len(ray))]) != suffix//2] = 0
        ray /= np.linalg.norm(ray)
        tail = native_ray(ray, model.H_MPO.sites[-suffix:], [suffix//2])
        tensors = [tail.get_B(i, form='B').transpose(['p', 'vL', 'vR']).to_ndarray()
                   for i in range(suffix)]
        states = [MPS.from_Bflat(model.H_MPO.sites,
            [np.eye(2)[digit].reshape(2, 1, 1)]*prefix+tensors,
            permute=False, unit_cell_width=1) for digit in (0, 1)]
        gauged = states[1].copy()
        tensor_charges = np.zeros((length, 1), dtype=int)
        tensor_charges[:2, 0] = [1, -1]
        gauged.gauge_total_charge(tensor_charges)
        for bra, ket in (states, states[::-1], (states[0], states[0]),
                         (states[0], gauged), (gauged, states[0])):
            with self.subTest(bra=bra.get_total_charge(only_physical_legs=True).tolist(),
                              ket=ket.get_total_charge(only_physical_legs=True).tolist()):
                with patch.object(npc, 'tensordot', side_effect=AssertionError('No planning contraction')):
                    planned = r.local_second_moment_requirements(bra, model.H_MPO, ket, terms,
                                                                 runtime_bytes=0)
                native_insert, native_contract = mps_moments._products, npc.tensordot
                cached, contractions = [], []
                def contract(a, b, *args, **kwargs):
                    result = native_contract(a, b, *args, **kwargs)
                    contractions.append(sum(payload(v) for v in (a, b, result)))
                    return result
                def inspect(environment, *args):
                    result = native_insert(environment, *args)
                    arrays = {id(a): a for a in [*environment.cache.values(),
                        *environment.cache.short_term_cache.values()] if isinstance(a, npc.Array)}
                    cached.append(sum(payload(a) for a in arrays.values()))
                    return result
                with patch.object(mps_moments, '_products', inspect), patch.object(npc, 'tensordot', contract):
                    measured = mps_moments.second_moment(bra, model.H_MPO, ket, terms, shift=-2.)
                self.assertLessEqual(max(cached), planned['environment_bytes'])
                self.assertLessEqual(max(contractions), planned['stage_workspace_bytes']['local_products'])
                if bra is not ket:
                    self.assertEqual(measured['second_moment'], 0.)

    def test_cross_moment_different_bonds_and_native_live_allocations(self):
        from autotqft.lattice import interpret
        from autotqft.numerical import hamiltonian, mps_moments
        from autotqft.numerical.hamiltonian_test import chain
        from autotqft.numerical.mps_moments_test import native_ray
        rng = np.random.default_rng(512)
        for conserved in (False, True):
            document = chain('spinless_fermion', 8)
            document['instance']['periodic'] = [True]
            document['terms'][0]['coefficient'] = {'complex': [-1, .3]}
            charges = [[0, 1]]*8 if conserved else None
            model, terms = hamiltonian.mpo(interpret(document), charges=charges, return_terms=True)
            ray = rng.normal(size=256)+1j*rng.normal(size=256)
            if conserved:
                ray[np.indices([2]*8).reshape(8, -1).sum(axis=0) != 4] = 0
            rich = native_ray(ray/np.linalg.norm(ray), model.H_MPO.sites, [4] if conserved else [])
            simple = MPS.from_product_state(model.H_MPO.sites, ['1', '0']*4,
                                           dtype=np.float64, unit_cell_width=1)
            for bra, ket in ((simple, rich), (rich, simple), (rich, rich)):
                with self.subTest(conserved=conserved, bra=max(bra.chi), ket=max(ket.chi)):
                    with patch.object(npc, 'tensordot', side_effect=AssertionError('No planning contraction')):
                        planned = r.local_second_moment_requirements(bra, model.H_MPO, ket, terms)
                    native_insert, native_contract = mps_moments._products, npc.tensordot
                    cached, contractions = [], []
                    def contract(a, b, *args, **kwargs):
                        result = native_contract(a, b, *args, **kwargs)
                        contractions.append(sum(payload(v) for v in (a, b, result)))
                        return result
                    def inspect(environment, *args):
                        value = native_insert(environment, *args)
                        tensors = {id(v): v for v in [*environment.cache.values(),
                            *environment.cache.short_term_cache.values()] if isinstance(v, npc.Array)}
                        cached.append(sum(payload(v) for v in tensors.values()))
                        return value
                    with patch.object(mps_moments, '_products', inspect), patch.object(npc, 'tensordot', contract):
                        result = mps_moments.second_moment(bra, model.H_MPO, ket, terms, shift=-2.)
                    self.assertLessEqual(max(cached), planned['environment_bytes'])
                    self.assertLessEqual(max(contractions), max(planned['stage_workspace_bytes'].values()))
                    self.assertEqual(planned['contracted_sites'], result['contracted_sites'])
                    self.assertNotIn('energy', planned['stage_workspace_bytes'])
                    self.assertNotIn('local_solve', planned['stage_workspace_bytes'])

    def test_cross_moment_paths_plan_metadata_and_both_residents(self):
        import h5py
        from autotqft.lattice import interpret
        from autotqft.numerical import hamiltonian
        from autotqft.numerical.hamiltonian_test import chain
        length = 20
        model, terms = hamiltonian.mpo(interpret(chain('hardcore_boson', length)),
                                     charges=[[0, 1]]*length, return_terms=True)
        states = [dicke(length, length//2),
                  MPS.from_product_state(model.H_MPO.sites, ['1', '1']+['0', '1']*(length//2-1),
                                         dtype=np.float64, unit_cell_width=1)]
        with tempfile.TemporaryDirectory() as directory:
            paths = [Path(directory)/f'state-{i}.h5' for i in range(2)]
            for path, state in zip(paths, states):
                mps.save(path, state, basis_for([2]*length, [(1, -1)]*length))
            read = h5py.Dataset.__getitem__
            def metadata(dataset, key):
                if '/tensors/' in dataset.name and '/data/' in dataset.name:
                    raise AssertionError('Amplitude read')
                return read(dataset, key)
            with patch.object(h5py.Dataset, '__getitem__', metadata):
                stored = r.local_second_moment_requirements(paths[0], model.H_MPO, paths[1], terms)
                diagonal = r.local_second_moment_requirements(paths[0], model.H_MPO, paths[0], terms)
            resident = r.local_second_moment_requirements(states[0], model.H_MPO, states[1], terms)
            for key in ('environment_bytes', 'centered_mpo_bytes', 'contracted_sites', 'dtype'):
                self.assertEqual(stored[key], resident[key])
            self.assertGreater(stored['resident_bytes'], diagonal['resident_bytes'])
            self.assertGreater(stored['stage_workspace_bytes']['load_preparation'], 0)
            self.assertNotIn('load_preparation', resident['stage_workspace_bytes'])

    def test_real_variance_with_complex_insertions_matches_matrix_and_live_allocations(self):
        from tenpy.networks.site import SpinHalfSite
        from tenpy.networks.terms import TermList
        from tenpy.networks.mpo import MPOGraph
        from autotqft.numerical import mps_moments
        for length, cap in ((6, 8), (18, 64)):
            with self.subTest(length=length, cap=cap):
                rng = np.random.default_rng(12018)
                sites = [SpinHalfSite(conserve=None) for _ in range(length)]
                products, coefficients = [], []
                for _ in range(2*length):
                    locations = [0, *sorted(rng.choice(range(1, length-1), 2, replace=False)), length-1]
                    products.append([(rng.choice(['Sigmax', 'Sigmaz']), int(i)) for i in locations])
                    coefficients.append(float(rng.normal()))
                terms = TermList(products, coefficients)
                mpo = MPOGraph.from_term_list(terms, sites, 'finite', unit_cell_width=1).build_MPO()
                phased = phase_products(mpo, terms)
                bonds = [min(cap, 2**i, 2**(length-i)) for i in range(length+1)]
                state = MPS.from_Bflat(sites, [rng.normal(size=(2, bonds[i], bonds[i+1]))
                    for i in range(length)], bc='finite', unit_cell_width=1)
                state.norm = 1.
                self.assertEqual(np.dtype(state.dtype), np.float64)
                self.assertEqual(np.dtype(mpo.dtype), np.float64)
                ordinary = r.local_variance_requirements(state, mpo, terms, runtime_bytes=0)
                with (patch.object(npc, 'tensordot', side_effect=AssertionError('planning contraction')),
                      patch.object(MPS, 'canonical_form', side_effect=AssertionError('planning preparation'))):
                    planned = r.local_variance_requirements(state, mpo, phased, runtime_bytes=0)
                self.assertEqual(planned['dtype'], 'complex128')
                for key in ('resident_bytes', 'environment_bytes', 'centered_mpo_bytes', 'contracted_sites'):
                    self.assertEqual(planned[key], ordinary[key])
                for stage in ('energy', 'center_mpo'):
                    self.assertEqual(planned['stage_workspace_bytes'][stage], ordinary['stage_workspace_bytes'][stage])
                self.assertGreater(planned['stage_workspace_bytes']['local_products'],
                                   ordinary['stage_workspace_bytes']['local_products'])
                # A complex scalar coefficient alone is applied after contraction.
                complex_coefficients = TermList(terms.terms, np.asarray(terms.strength, np.complex128))
                self.assertEqual(r.local_variance_requirements(state, mpo, complex_coefficients,
                                 runtime_bytes=0), ordinary)
                expected = mps_moments.variance(state, mpo, terms)
                gc.collect()
                tracemalloc.start()
                try:
                    measured = mps_moments.variance(state, mpo, phased)
                    peak = tracemalloc.get_traced_memory()[1]
                finally:
                    tracemalloc.stop()
                self.assertLess(abs(measured['variance']-expected['variance']), 1e-10)
                if length == 18:
                    # Significant native arrays; no process allowance masks a
                    # dtype omission. Existing inputs predate this trace.
                    self.assertLessEqual(peak+planned['resident_bytes'], planned['estimated_peak_bytes'])
                else:
                    matrices = []
                    for selected in (terms, phased):
                        full = np.zeros((2**length, 2**length), np.complex128)
                        for term, coefficient in selected:
                            factors = {i: sites[i].get_op(name).to_ndarray() for name, i in term}
                            product = np.array([[1.]])
                            for i in range(length):
                                product = np.kron(product, factors.get(i, np.eye(2)))
                            full += coefficient*product
                        matrices.append(full)
                    np.testing.assert_allclose(matrices[0], matrices[1], atol=1e-13, rtol=0)
                    ray = state.get_theta(0, length).to_ndarray().reshape(-1)
                    residual = matrices[0]@ray-np.vdot(ray, matrices[0]@ray).real*ray
                    self.assertLess(abs(measured['variance']-np.vdot(residual, residual)), 1e-11)

    def test_local_variance_charge_shifts_and_native_live_allocations(self):
        from autotqft.lattice import interpret
        from autotqft.numerical import hamiltonian, mps_moments
        from autotqft.numerical.hamiltonian_test import chain
        from autotqft.numerical.mps_moments_test import native_ray
        rng = np.random.default_rng(173)
        for family,length in (('spinless_fermion',10),('spin_one',5)):
            dimension = 2 if family == 'spinless_fermion' else 3
            for target in (None,1,length//2):
                for complex_action in (False,True):
                    with self.subTest(family=family,target=target,complex=complex_action):
                        document = chain(family,length)
                        document['instance']['periodic'] = [True]
                        if complex_action:
                            document['terms'][0]['coefficient'] = {'complex':[-.6,.17]}
                        charges = None if target is None else [list(range(dimension))]*length
                        model,terms = hamiltonian.mpo(interpret(document),charges=charges,return_terms=True)
                        digits = np.indices([dimension]*length).reshape(length,-1)
                        ray = rng.normal(size=dimension**length)
                        if complex_action:
                            ray = ray+1j*rng.normal(size=ray.size)
                        if target is not None:
                            ray[digits.sum(axis=0) != target] = 0
                        ray /= np.linalg.norm(ray)
                        state = native_ray(ray,model.H_MPO.sites,[] if target is None else [target])
                        with (patch.object(npc,'tensordot',side_effect=AssertionError('planning contraction')),
                              patch.object(MPS,'canonical_form',side_effect=AssertionError('planning preparation')),
                              patch.object(npc.Array,'to_ndarray',side_effect=AssertionError('planning densification'))):
                            planned = r.local_variance_requirements(state,model.H_MPO,terms)
                        json.dumps(planned,allow_nan=False)
                        native_insert = mps_moments._products
                        native_contraction = npc.tensordot
                        cached, contractions = [], []
                        def contract(a,b,*args,**kwargs):
                            result = native_contraction(a,b,*args,**kwargs)
                            contractions.append(sum(payload(v) for v in (a,b,result)))
                            return result
                        def inspect(environment,*args):
                            value = native_insert(environment,*args)
                            tensors = {id(v):v for v in [*environment.cache.values(),
                                *environment.cache.short_term_cache.values()] if isinstance(v,npc.Array)}
                            cached.append(sum(payload(v) for v in tensors.values()))
                            return value
                        tracemalloc.start()
                        try:
                            with (patch.object(mps_moments,'_products',inspect),
                                  patch.object(npc,'tensordot',contract)):
                                result = mps_moments.variance(state,model.H_MPO,terms)
                            peak = tracemalloc.get_traced_memory()[1]
                        finally:
                            tracemalloc.stop()
                        self.assertLessEqual(max(cached),planned['environment_bytes'])
                        self.assertLessEqual(max(contractions),max(planned['stage_workspace_bytes'].values()))
                        self.assertLessEqual(peak,planned['estimated_peak_bytes']-planned['resident_bytes'])
                        native_value = model.H_MPO.variance(state)
                        self.assertLess(abs(result['variance']-native_value),2e-11)
                        self.assertEqual(planned['contracted_sites'],result['contracted_sites'])
                        self.assertNotIn('local_solve',planned['stage_workspace_bytes'])

    def test_local_variance_archive_planning_reads_metadata_only(self):
        import h5py
        from autotqft.lattice import interpret
        from autotqft.numerical import hamiltonian
        from autotqft.numerical.hamiltonian_test import chain
        state = dicke(14,7)
        model,terms = hamiltonian.mpo(interpret(chain('hardcore_boson',14)),
                                      charges=[[0,1]]*14,return_terms=True)
        terms = phase_products(model.H_MPO, terms)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'state.h5'
            mps.save(path,state,basis_for([2]*14,[(1,-1)]*14))
            read = h5py.Dataset.__getitem__
            def metadata(dataset,key):
                if '/tensors/' in dataset.name and '/data/' in dataset.name:
                    raise AssertionError('amplitude read')
                return read(dataset,key)
            with (patch.object(h5py.Dataset,'__getitem__',metadata),
                  patch.object(npc,'tensordot',side_effect=AssertionError('planning contraction')),
                  patch.object(MPS,'canonical_form',side_effect=AssertionError('planning preparation'))):
                stored = r.local_variance_requirements(path,model.H_MPO,terms)
            resident = r.local_variance_requirements(state,model.H_MPO,terms)
            for key in ('environment_bytes','centered_mpo_bytes','contracted_sites','dtype'):
                self.assertEqual(stored[key],resident[key])
            self.assertGreater(stored['stage_workspace_bytes']['load_preparation'],0)
            self.assertNotIn('load_preparation',resident['stage_workspace_bytes'])
            self.assertEqual(stored['dtype'], 'complex128')
        from autotqft.numerical import mps_moments
        measured = mps_moments.variance(state,model.H_MPO,terms)
        self.assertLess(abs(measured['variance']-model.H_MPO.variance(state)), 1e-10)

    def test_incomplete_solve_query_names_settings_before_loading_states(self):
        # A real retained-state study omitted max_sweeps during planning.
        # The query must explain the same required settings as the solve,
        # without first opening an archive or constructing native workspaces.
        for options in ({'trunc_params': {'chi_max': 8}},
                        {'max_sweeps': 3},
                        {'max_sweeps': 0, 'trunc_params': {'chi_max': 8}},
                        {'max_sweeps': 3, 'trunc_params': {'chi_max': True}}):
            for operation in (mps.solve, r.solve_requirements):
                with self.subTest(options=options, operation=operation.__name__):
                    with self.assertRaisesRegex(ValueError, 'max_sweeps.*chi_max'):
                        operation(None, 'absent-native-state.h5', options=options)

    def test_native_lanczos_cache_and_reconstruction_owners(self):
        import sys
        from tenpy.linalg.krylov_based import LanczosGroundState
        rng = np.random.default_rng(383)
        steps, dimension = 20, 20
        for dtype in ('float64', 'complex128'):
            matrix = rng.normal(size=(dimension, dimension)).astype(dtype)
            initial = rng.normal(size=dimension).astype(dtype)
            if dtype == 'complex128':
                matrix += 1j*rng.normal(size=matrix.shape)
                initial += 1j*rng.normal(size=initial.shape)
            matrix += matrix.conj().T
            expected = np.linalg.eigh(matrix)[0][0]
            h = npc.Array.from_ndarray_trivial(matrix, labels=['v', 'v*'])
            guess = npc.Array.from_ndarray_trivial(initial, labels=['v'])
            for cache in (2, 6, 19, 20, 24):
                for reortho in (False, True):
                    with self.subTest(dtype=dtype, cache=cache, reortho=reortho):
                        solver = LanczosGroundState(h, guess, {'N_max':steps,
                            'N_cache':cache, 'P_tol':0., 'reortho':reortho})
                        rows = []
                        native = npc.Array.matvec
                        def trace(operator, vector):
                            arrays = [guess, solver.psi0, *solver._cache, vector]
                            frame = sys._getframe(1)
                            phase = None
                            # Include native local owners such as reortho's
                            # loop variable, even after removal from _cache.
                            while frame is not None:
                                if frame.f_globals.get('__name__') == 'tenpy.linalg.krylov_based':
                                    if phase is None:
                                        phase = frame.f_code.co_name
                                    arrays.extend(v for v in frame.f_locals.values()
                                                  if isinstance(v, npc.Array))
                                frame = frame.f_back
                            blocks = {id(b):b for a in arrays for b in a._data}
                            rows.append((phase, len(solver._cache),
                                any(v is solver.psi0 for v in solver._cache),
                                sum(b.nbytes for b in blocks.values())))
                            return native(operator, vector)
                        with patch.object(npc.Array, 'matvec', trace):
                            energy, result, used = solver.run()
                        self.assertAlmostEqual(energy, expected, places=10)
                        self.assertLess(npc.norm(h.matvec(result)-energy*result), 1e-8)
                        self.assertEqual(used, steps)
                        build = [row for row in rows if row[0] == '_build_krylov']
                        self.assertTrue(build[0][2])
                        if cache >= steps:
                            self.assertTrue(all(row[2] for row in build))
                            self.assertEqual(len(rows), steps)
                            self.assertEqual(max(row[3] for row in rows), (steps+1)*payload(guess))
                        else:
                            self.assertFalse(build[-1][2])
                            if cache < steps-1:
                                self.assertGreater(len(rows), steps)
                        # Full-cache psi0 aliases the first cached vector;
                        # limited reconstruction can retain psi0 and psif.
                        retained, _ = r._lanczos_workspace(payload(guess), 0,
                            steps=steps, cache=cache, reortho=reortho)
                        self.assertLessEqual(max(row[3] for row in rows), retained)
                        if reortho and cache == 2:
                            self.assertGreater(max(row[3] for row in rows), (cache+3)*payload(guess))

    def test_native_lanczos_vector_work_fits_without_process_allowance(self):
        from tenpy.linalg.krylov_based import LanczosGroundState
        size, steps = 16384, 12
        diagonal = np.linspace(-2., 3., size)
        class Diagonal:
            def matvec(self, state):
                return state.scale_axis(diagonal, 0)
        rng = np.random.default_rng(802)
        for dtype in ('float64', 'complex128'):
            data = rng.normal(size=size).astype(dtype)
            if dtype == 'complex128':
                data += 1j*rng.normal(size=size)
            guess = npc.Array.from_ndarray_trivial(data, labels=['v'])
            for cache in (2, 6, 11, 12):
                for reortho in (False, True):
                    with self.subTest(dtype=dtype, cache=cache, reortho=reortho):
                        _, predicted = r._lanczos_workspace(payload(guess), 2*payload(guess),
                            steps=steps, cache=cache, reortho=reortho)
                        tracemalloc.start()
                        try:
                            energy, state, used = LanczosGroundState(Diagonal(), guess,
                                {'N_max':steps, 'N_cache':cache, 'P_tol':0., 'reortho':reortho}).run()
                            peak = tracemalloc.get_traced_memory()[1]
                        finally:
                            tracemalloc.stop()
                        self.assertEqual(used, steps)
                        self.assertTrue(np.isfinite(energy))
                        self.assertLess(abs(npc.norm(state)-1), 1e-12)
                        self.assertLessEqual(payload(guess)+peak, predicted+64*1024)


    def test_runtime_allowance_is_added_once_without_changing_native_plan(self):
        state = dicke(8, 4)
        model = FermionChain({'L': 8, 'bc_MPS': 'finite', 'conserve': 'N'})
        options = {'max_sweeps': 3, 'trunc_params': {'chi_max': 16}}
        queries = [
            lambda value: r.solve_requirements(model, state, options=options, runtime_bytes=value),
            lambda value: r.reorder_requirements(state, list(reversed(range(8))), runtime_bytes=value),
            lambda value: r.entropy_requirements(state, basis_for([2]*8), region=[0, 1],
                                                 method='bond', runtime_bytes=value),
            lambda value: r.mes_requirements([state], region=[0, 1], runtime_bytes=value)]
        extra = 71*2**20
        for index, query in enumerate(queries):
            with self.subTest(operation=index):
                first, second = query(0), query(extra)
                self.assertEqual(second.pop('estimated_peak_bytes')-first.pop('estimated_peak_bytes'), extra)
                self.assertEqual(second.pop('runtime_allowance_bytes'), extra)
                self.assertEqual(first.pop('runtime_allowance_bytes'), 0)
                self.assertEqual(first, second)

    def test_driver_queries_do_not_allocate_matrices_or_run_decompositions(self):
        import scipy.linalg
        empty = np.empty
        def scalar(shape, *args, **kwargs):
            self.assertLessEqual(int(np.prod(shape)), 1)
            return empty(shape, *args, **kwargs)
        for helper in (r._svd_workspace, r._qr_workspace, r._eigh_workspace):
            helper.cache_clear()
        with (patch.object(np, 'empty', scalar),
              patch.object(np.linalg, 'qr', side_effect=AssertionError('QR executed')),
              patch.object(np.linalg, 'eigh', side_effect=AssertionError('EVD executed')),
              patch.object(scipy.linalg, 'svd', side_effect=AssertionError('SVD executed'))):
            for dtype in ('float64', 'complex128'):
                for m, n in ((4096, 2048), (2048, 4096), (4096, 4096)):
                    for driver in ('gesdd', 'gesvd'):
                        self.assertGreater(r._svd_workspace(m, n, dtype, driver), 0)
                    self.assertGreater(r._qr_workspace(m, n, dtype), 0)
                self.assertGreater(r._eigh_workspace(4096, dtype), 0)

    def test_native_driver_allocations_and_reconstruction(self):
        import scipy.linalg
        rng = np.random.default_rng(1369)
        for dtype in ('float64', 'complex128'):
            for m, n in ((192, 192), (384, 128), (128, 384)):
                a = rng.normal(size=(m, n)).astype(dtype)
                if dtype == 'complex128':
                    a += 1j*rng.normal(size=a.shape)
                cases = [('qr', lambda: np.linalg.qr(a), r._qr_workspace(m, n, dtype))]
                for driver in ('gesdd', 'gesvd'):
                    cases.append((driver, lambda driver=driver: scipy.linalg.svd(
                        a, full_matrices=False, lapack_driver=driver),
                        r._svd_workspace(m, n, dtype, driver)))
                if m == n:
                    a += a.conj().T
                    cases.append(('eigh', lambda: np.linalg.eigh(a), r._eigh_workspace(n, dtype)))
                for method, call, planned in cases:
                    with self.subTest(dtype=dtype, shape=a.shape, method=method):
                        tracemalloc.start()
                        try:
                            result = call()
                            peak = tracemalloc.get_traced_memory()[1]
                        finally:
                            tracemalloc.stop()
                        # Small Python objects are separate from tensor/work
                        # buffers. No 25% production headroom masks this check.
                        # SciPy C++ malloc is also covered by isolated RSS probes.
                        self.assertLessEqual(peak, planned+32*1024)
                        if method == 'qr':
                            reconstructed = result[0] @ result[1]
                        elif method == 'eigh':
                            reconstructed = (result[1]*result[0]) @ result[1].conj().T
                        else:
                            reconstructed = (result[0]*result[1]) @ result[2]
                        self.assertLess(np.linalg.norm(reconstructed-a)/np.linalg.norm(a), 1e-12)

    def test_native_charge_blocks_and_svd_fallback_lifetimes(self):
        rng = np.random.default_rng(348)
        chinfo = npc.ChargeInfo([1])
        rows, columns = {(0,): 160, (1,): 96, (2,): 32}, {(0,): 96, (1,): 128, (2,): 48}
        def leg(counts, sign):
            return npc.LegCharge.from_qind(chinfo, np.cumsum([0, *counts.values()]),
                                          list(counts), qconj=sign)
        for dtype in ('float64', 'complex128'):
            def values(shape):
                return rng.normal(size=shape)+(1j*rng.normal(size=shape) if dtype=='complex128' else 0)
            matrix = npc.Array.from_func(values, [leg(rows, 1), leg(columns, -1)], dtype=dtype)
            for method in ('qr', 'svd', 'svd_nan', 'svd_exception'):
                with self.subTest(dtype=dtype, method=method):
                    planned = r._decomposition_workspace(rows, columns, *matrix.shape, dtype, (1,),
                                                         method='qr' if method=='qr' else 'svd')
                    native_svd = npc.svd_flat
                    attempted = []
                    def trigger(*args, **kwargs):
                        driver = kwargs.get('lapack_driver', 'gesdd')
                        attempted.append(driver)
                        result = native_svd(*args, **kwargs)
                        if method=='svd_nan' and driver=='gesdd':
                            result[0][0, 0] = np.nan
                        return result
                    import scipy.linalg
                    flat_svd = scipy.linalg.svd
                    def fail(*args, **kwargs):
                        driver = kwargs.get('lapack_driver', args[5] if len(args)>5 else 'gesdd')
                        if method=='svd_exception' and driver=='gesdd':
                            raise np.linalg.LinAlgError('qualified fallback control')
                        return flat_svd(*args, **kwargs)
                    tracemalloc.start()
                    try:
                        # Count numerical work and warning objects, not the
                        # first warning renderer's source-file/linecache load.
                        # That Python runtime cost has its separate allowance.
                        with (warnings.catch_warnings(record=True) as messages,
                              patch.object(npc, 'svd_flat', trigger), patch.object(scipy.linalg, 'svd', fail)):
                            warnings.simplefilter('always')
                            result = npc.qr(matrix) if method=='qr' else npc.svd(matrix)
                        peak = tracemalloc.get_traced_memory()[1]
                    finally:
                        tracemalloc.stop()
                    self.assertLessEqual(peak+payload(matrix), planned)
                    if method=='svd_nan':
                        self.assertEqual(attempted, ['gesdd', 'gesvd']*3)
                        self.assertEqual(sum('NaNs' in str(w.message) for w in messages),3)
                    if method=='svd_exception':
                        self.assertEqual(sum('backup' in str(w.message) for w in messages),3)
                    if method=='qr':
                        reconstructed = npc.tensordot(*result, axes=1)
                    else:
                        reconstructed = npc.tensordot(result[0].scale_axis(result[1], 1), result[2], axes=1)
                    self.assertLess(npc.norm(reconstructed-matrix)/npc.norm(matrix), 1e-12)

    def test_matvec_workspace_covers_native_live_inputs_transposes_and_outputs(self):
        rng=np.random.default_rng(237)
        length=12
        for conserve in (False,True):
            for complex_action in (False,True):
                column=rng.normal(size=2**length)
                if complex_action:
                    column=column+1j*rng.normal(size=column.size)
                if conserve:
                    column[[i for i in range(column.size) if i.bit_count()!=length//2]]=0
                column/=np.linalg.norm(column)
                state=charged(column[:,None],length)[0] if conserve else native(column,basis_for([2]*length))
                model=FermionChain({'L':length,'bc_MPS':'finite','conserve':'N' if conserve else None,
                    'J':np.full(length-1,np.exp(.37j)) if complex_action else 1.,'V':.2})
                environment=MPOEnvironment(state,model.H_MPO,state)
                reference=None
                for combine in (False,True):
                    with self.subTest(conserve=conserve,complex_action=complex_action,combine=combine):
                        h=TwoSiteH(environment,5,combine=combine)
                        theta=h.combine_theta(state.get_theta(5,n=2))
                        theta.iscale_prefactor(1.)
                        retained=[theta,h.LP,h.RP,h.W0,h.W1]
                        if combine:
                            retained += [h.LHeff,h.RHeff]
                        retained_ids={id(a) for a in retained}
                        calls=[]
                        copies=r._matvec_copies(h.W0,h.W1)
                        original=npc.tensordot
                        def trace(a,b,axes=2):
                            # Read actual native transpose ownership, not a
                            # second copy of the estimator's shape formulas.
                            aa,bb,_=npc._tensordot_transpose_axes(a,b,axes)
                            copied=sum(block.nbytes for new,old in ((aa,a),(bb,b)) for block in new._data
                                if not any(np.shares_memory(block,x) for x in old._data))
                            if not copies:
                                self.assertEqual(copied,0)
                            del aa,bb
                            result=original(a,b,axes)
                            live=sum(payload(v) for v in (a,b) if id(v) not in retained_ids)
                            calls.append((payload(result),live+copied+payload(result)))
                            return result
                        with patch.object(npc,'tensordot',trace):
                            output=h.matvec(theta)
                        intermediates=[v[0] for v in calls[:3]] if not combine else [0,calls[0][0],0]
                        bound=r._matvec_workspace(payload(theta),intermediates,payload(h.LP),payload(h.RP),
                            [payload(h.W0),payload(h.W1)],
                            combined=[payload(h.LHeff),payload(h.RHeff)] if combine else None,
                            copy_intermediates=copies)
                        self.assertLessEqual(max(v[1] for v in calls),bound)
                        self.assertEqual(output.get_leg_labels(),theta.get_leg_labels())
                        if reference is None:
                            reference=output
                        else:
                            self.assertLess(npc.norm(output.split_legs()-reference)/npc.norm(reference),1e-12)

    def test_matvec_copy_bound_distinguishes_native_block_layouts(self):
        model=FermionChain({'L':12,'bc_MPS':'finite','conserve':'N'})
        w0,w1=[model.H_MPO.get_W(i) for i in (5,6)]
        cython=npc._tensordot_worker.__module__ == 'tenpy.linalg._npc_helper'
        self.assertEqual(r._matvec_copies(w0,w1),not cython)
        # Grouping identical charges preserves the operator but changes the
        # block strides. This needs the copy allowance even with Cython.
        grouped=w0.sort_legcharge()[1]
        self.assertTrue(r._matvec_copies(grouped,w1))
        plain=FermionChain({'L':12,'bc_MPS':'finite','conserve':None})
        self.assertTrue(r._matvec_copies(plain.H_MPO.get_W(5),plain.H_MPO.get_W(6)))
        options={'max_sweeps':2,'trunc_params':{'chi_max':256}}
        # The lower estimate is selected from metadata, without loading a
        # state, constructing an environment or touching an amplitude array.
        initial=dicke(32,16)
        model=FermionChain({'L':32,'bc_MPS':'finite','conserve':'N'})
        with (patch.object(npc,'tensordot',side_effect=AssertionError('contraction')),
              patch.object(MPS,'get_theta',side_effect=AssertionError('state array'))):
            predicted=r.solve_requirements(model,initial,options=options)
            with patch.object(r,'_matvec_copies',return_value=True):
                packed=r.solve_requirements(model,initial,options=options)
        if cython:
            self.assertLess(predicted['local_contraction_workspace_bytes'],packed['local_contraction_workspace_bytes'])
        else:
            self.assertEqual(predicted,packed)

    def test_environment_workspace_covers_native_contractions_in_both_directions(self):
        rng=np.random.default_rng(937)
        length=10
        original=npc.tensordot
        for conserve in (False,True):
            for complex_action in (False,True):
                column=rng.normal(size=2**length)
                if complex_action:
                    column=column+1j*rng.normal(size=column.size)
                if conserve:
                    column[[i for i in range(column.size) if i.bit_count()!=length//2]]=0
                column/=np.linalg.norm(column)
                state=charged(column[:,None],length)[0] if conserve else native(column,basis_for([2]*length))
                model=FermionChain({'L':length,'bc_MPS':'finite','conserve':'N' if conserve else None,
                    'J':np.full(length-1,np.exp(.37j)) if complex_action else 1.,'V':.2})
                environment=MPOEnvironment(state,model.H_MPO,state)
                for site in (3,5):
                    for rightward in (False,True):
                        with self.subTest(conserve=conserve,complex_action=complex_action,
                                          site=site,rightward=rightward):
                            entry=environment.get_LP(site) if rightward else environment.get_RP(site)
                            retained_ids={id(a) for a in [entry,model.H_MPO.get_W(site),*state._B]}
                            calls=[]
                            def trace(a,b,axes=2):
                                aa,bb,_=npc._tensordot_transpose_axes(a,b,axes)
                                copied=sum(block.nbytes for new,old in ((aa,a),(bb,b)) for block in new._data
                                    if not any(np.shares_memory(block,x) for x in old._data))
                                del aa,bb
                                result=original(a,b,axes)
                                live=sum(payload(v) for v in (a,b) if id(v) not in retained_ids)
                                calls.append((payload(result),live+copied+payload(result)))
                                return result
                            with patch.object(npc,'tensordot',trace):
                                output=(environment._contract_LP(site,entry) if rightward
                                        else environment._contract_RP(site,entry))
                            self.assertEqual(len(calls),3)
                            left,right=(payload(entry),payload(output)) if rightward else (payload(output),payload(entry))
                            first,second=(calls[0][0],calls[1][0]) if rightward else (calls[1][0],calls[0][0])
                            bound=r._environment_workspace(left,right,payload(state.get_B(site,form=None)),
                                first,second,payload(model.H_MPO.get_W(site)))
                            self.assertLessEqual(max(v[1] for v in calls),bound)

    def test_resident_metadata_never_contracts_or_scans_values(self):
        state=dicke(64,32)
        with (patch.object(MPS,'copy',side_effect=AssertionError('copy')),
              patch.object(npc.Array,'to_ndarray',side_effect=AssertionError('densify'))):
            info=r._state_layout(state)
            self.assertEqual(info['payload_bytes'],mps.storage_bytes(state))
            planned=r.entropy_requirements(state,basis_for([2]*64,[(1,-1)]*64),region=list(range(32)),method='bond')
            self.assertLess(planned['stage_workspace_bytes']['entropy'],10000)

    def test_stored_metadata_agrees_without_reading_tensor_payloads(self):
        import h5py
        state=dicke(14,7)
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'state.h5'
            mps.save(path,state,basis_for([2]*14,[(1,-1)]*14))
            read=h5py.Dataset.__getitem__
            def metadata(dataset,key):
                if '/tensors/' in dataset.name and '/data/' in dataset.name:
                    raise AssertionError('amplitude read')
                return read(dataset,key)
            with patch.object(h5py.Dataset,'__getitem__',metadata):
                loaded=r._stored_layout(path)
            resident=r._state_layout(state)
            for key in ('dimensions','bonds','blocks','physical','mod','dtype','copy_bytes'):
                self.assertEqual(resident[key],loaded[key],key)
            self.assertGreaterEqual(loaded['payload_bytes'],resident['payload_bytes'])

    def test_low_bond_large_local_space_retains_operators(self):
        from tenpy.networks.site import Site
        site=Site(npc.LegCharge.from_trivial(128),sort_charge=False,
                  X=np.diag(np.arange(128,dtype=np.float64)),
                  Y=np.diag(np.arange(128,dtype=np.complex128)))
        state=MPS.from_product_state([site]*3,[0]*3,bc='finite',dtype=np.float64,unit_cell_width=1)
        info=r._state_layout(state)
        self.assertGreater(info['payload_bytes'],10*info['copy_bytes'])
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'native.h5'
            basis=basis_for([128]*3)
            mps.save(path,state,basis)
            predicted=r.entropy_requirements(path,basis,region=[0],method='bond')
            self.assertGreaterEqual(predicted['resident_bytes'],mps.storage_bytes(state))
            self.assertIn('load_preparation',predicted['stage_workspace_bytes'])

    def test_native_partial_traces_fit_selected_workspace_and_agree(self):
        state=dicke(32,16)
        # Ordinary partial traces, including regions with holes, of the same
        # fixed-charge amplitudes interpreted as spin/qubit coordinates.
        basis=basis_for([2]*32)
        original=npc.tensordot
        observations=[]
        def trace(*args,**kwargs):
            result=original(*args,**kwargs)
            observations.append(sum(payload(a) for a in [*args[:2],result]))
            return result
        for region in ([10,11,12,13],[10,12,14,16],list(range(8,24))):
            measured=[]
            for method in ('segment','segment2'):
                if method=='segment' and len(region)>8:
                    continue  # The native dense RDM itself is intentionally expensive.
                predicted=r.entropy_requirements(state,basis,region=region,method=method)
                observations.clear()
                with patch.object(npc,'tensordot',trace):
                    measured.append(mps.entropy(state,basis,region=region,method=method)['entropy_nats'])
                self.assertLessEqual(max(observations),predicted['stage_workspace_bytes']['entropy'])
            if len(measured)==2:
                self.assertAlmostEqual(*measured,places=10)

    def test_file_forecast_uses_the_same_charge_proved_entropy_complement(self):
        from tenpy.networks.site import Site
        state=dicke(12,5)
        state.sites=[Site(s.leg,sort_charge=False) for s in state.sites]
        basis=basis_for([2]*12,[(1,-1)]*12)
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'native.h5'
            mps.save(path,state,basis)
            forecast=r.entropy_requirements(path,basis,region=list(range(2,12)),method='swap')
            measured=mps.entropy(state,basis,region=list(range(2,12)),method='swap')
            self.assertEqual(forecast['adjacent_swaps'],measured['rearrangement']['adjacent_swaps'])
            self.assertEqual(forecast['adjacent_swaps'],0)

    def test_contiguous_entropy_estimate_matches_native_theta_contraction(self):
        import math
        state=dicke(32,16)
        basis=basis_for([2]*32)
        original=npc.tensordot
        for complex_state in (False,True):
            if complex_state:
                # A local unitary changes arithmetic, not any regional entropy.
                leg=state.sites[15].leg
                phase=npc.Array.from_ndarray(np.diag([1.,1j]),
                    [leg,leg.conj()],labels=['p','p*'])
                state.apply_local_op(15,phase,unitary=True)
                state.canonical_form()
            for length in (4,8):
                region=list(range(12,12+length))
                observed=[]
                def trace(*args,**kwargs):
                    value=original(*args,**kwargs)
                    observed.append(sum(payload(a) for a in [*args[:2],value]))
                    return value
                predicted=r.entropy_requirements(state,basis,region=region,method='segment')
                with patch.object(npc,'tensordot',trace):
                    entropy=mps.entropy(state,basis,region=region,method='segment')['entropy_nats']
                probabilities=np.array([math.comb(length,k)*math.comb(32-length,16-k)
                    /math.comb(32,16) for k in range(length+1)])
                self.assertAlmostEqual(entropy,-float(probabilities @ np.log(probabilities)),places=11)
                workspace=predicted['stage_workspace_bytes']['entropy']
                self.assertLessEqual(max(observed),workspace)
                # Bound the actual native allocation class: ket theta plus RDM,
                # not an RDM retaining both right virtual bonds at every site.
                dimension=2**length
                dense_theta=state.get_SL(region[0]).size*dimension*state.get_SR(region[-1]).size
                allowed=np.dtype(state.dtype).itemsize*(6*dense_theta+12*dimension**2)
                self.assertLessEqual(workspace,allowed)

    def test_multiple_charges_cover_actual_rearranged_state_storage(self):
        from tenpy.networks.site import Site
        length=6
        table=np.array([[0,0],[1,0],[0,1],[1,1]])
        sites=[Site(npc.LegCharge.from_qflat(npc.ChargeInfo([1,1]),table),sort_charge=False)
               for _ in range(length)]
        rng=np.random.default_rng(793)
        column=rng.normal(size=4**length)+1j*rng.normal(size=4**length)
        for i,ket in enumerate(np.ndindex(*([4]*length))):
            if not np.array_equal(table[list(ket)].sum(axis=0),[2,2]):
                column[i]=0
        column/=np.linalg.norm(column)
        tensor=npc.Array.from_ndarray(column.reshape([4]*length),[s.leg for s in sites],
                                     labels=[f'p{i}' for i in range(length)],cutoff=0.)
        state=MPS.from_full(sites,tensor,cutoff=0.,unit_cell_width=1)
        basis=basis_for([4]*length,[(1,-1,-1,1)]*length)
        order=[2,4,1,0,5,3]
        prediction=r.reorder_requirements(state,order,trunc_params=NO_DISCARD)
        changed,_,_=mps.reorder(state,basis,order,trunc_params=NO_DISCARD)
        self.assertGreaterEqual(prediction['working_copy_bytes'],r._state_layout(changed)['copy_bytes'])

    def test_nontrivial_internal_charge_gauges_do_not_change_size_forecast(self):
        state=dicke(10,3)
        old=r._state_layout(state)
        state.gauge_total_charge(np.array([[1],[-1],[2],[-2],[0],[0],[0],[0],[0],[3]]))
        changed=r._state_layout(state)
        self.assertEqual(old,changed)

    def test_solve_forecast_covers_native_mps_and_environment_payloads(self):
        observations=[]
        native_update=dmrg.TwoSiteDMRGEngine.post_update_local
        def inspect(engine,*args,**kwargs):
            result=native_update(engine,*args,**kwargs)
            cached=[engine.env.cache[key] for key in engine.env.cache]
            cached+=list(engine.env.cache.short_term_cache.values())
            seen={id(value):value for value in cached if isinstance(value,npc.Array)}
            observations.append({'mps':sum(payload(b) for b in engine.psi._B),
                                 'env':sum(payload(a) for a in seen.values())})
            return result
        for charge in ('N',None):
            for complex_action in (False,True):
                for mixer in (False,True):
                    with self.subTest(charge=charge,complex_action=complex_action,mixer=mixer):
                        model=FermionChain({'L':8,'bc_MPS':'finite','conserve':charge,
                            'J':np.full(7,np.exp(.31j)) if complex_action else 1.,'V':.17,'mu':1.})
                        dtype=np.complex128 if complex_action else np.float64
                        initial=MPS.from_product_state(model.lat.mps_sites(),['full']+['empty']*7,
                            bc='finite',dtype=dtype,unit_cell_width=1)
                        options={'max_sweeps':3,'mixer':mixer,'max_N_for_ED':4,
                            'trunc_params':{'chi_max':16,'svd_min':1e-13},
                            'lanczos_params':{'N_max':40,'N_cache':12}}
                        prediction=r.solve_requirements(model,initial,options=options)
                        json.dumps(prediction,allow_nan=False)
                        observations.clear()
                        with patch.object(dmrg.TwoSiteDMRGEngine,'post_update_local',inspect):
                            energy,state,diagnostic=mps.solve(model,initial,options=options)
                        self.assertTrue(np.isfinite(energy))
                        self.assertGreater(len(observations),0)
                        self.assertLessEqual(max(v['mps'] for v in observations),prediction['working_mps_bytes'])
                        self.assertLessEqual(max(v['env'] for v in observations),
                                             prediction['environment_bytes'])
                        self.assertEqual(prediction['charge_blocks_counted'],not mixer)

    def test_dense_and_constrained_solve_forecasts_do_not_count_later_operations(self):
        model=FermionChain({'L':8,'bc_MPS':'finite','conserve':'N','J':1.,'mu':1.})
        state=dicke(8,4)
        options={'max_sweeps':2,'trunc_params':{'chi_max':16},'diag_method':'ED_block'}
        first=r.solve_requirements(model,state,options=options)
        second=r.solve_requirements(model,state,options=options,
                                    orthogonal_to=[state])
        self.assertGreater(second['estimated_peak_bytes'],first['estimated_peak_bytes'])
        self.assertEqual(set(second['stage_workspace_bytes']),
                         {'local_solve','environment_update','truncation_energy','final_preparation'})

    def test_native_dense_and_mixer_solve_allocation_peaks(self):
        rng = np.random.default_rng(291)
        length = 10
        for complex_action in (False, True):
            for method, conserve, mixer in (('ED_block', 'N', False),
                                             ('ED_all', None, False),
                                             ('lanczos', 'N', True),
                                             ('lanczos', None, True)):
                with self.subTest(complex_action=complex_action, method=method,
                                  conserve=conserve, mixer=mixer):
                    column = rng.normal(size=2**length)
                    if complex_action:
                        column = column+1j*rng.normal(size=column.size)
                    if conserve:
                        column[[i for i in range(column.size) if i.bit_count()!=length//2]] = 0
                    column /= np.linalg.norm(column)
                    model = FermionChain({'L':length, 'bc_MPS':'finite', 'conserve':conserve,
                        'J':np.full(length-1,np.exp(.31j)) if complex_action else 1., 'V':.3})
                    tensor = npc.Array.from_ndarray(column.reshape([2]*length),
                        [s.leg for s in model.lat.mps_sites()], labels=[f'p{i}' for i in range(length)], cutoff=0.)
                    initial = MPS.from_full(model.lat.mps_sites(), tensor, cutoff=0., unit_cell_width=1)
                    options = {'max_sweeps':1, 'mixer':mixer, 'diag_method':method,
                               'trunc_params':{'chi_max':32}}
                    if method=='lanczos':
                        options['lanczos_params'] = {'N_max':12, 'N_cache':6}
                    predicted = r.solve_requirements(model, initial, options=options, runtime_bytes=0)
                    tracemalloc.start()
                    try:
                        energy, state, _ = mps.solve(model, initial, options=options)
                        peak = tracemalloc.get_traced_memory()[1]
                    finally:
                        tracemalloc.stop()
                    self.assertTrue(np.isfinite(energy))
                    self.assertEqual(state.dtype, np.complex128 if complex_action else np.float64)
                    self.assertLessEqual(mps.storage_bytes(initial)+predicted['mpo_and_site_bytes']+peak,
                                         predicted['estimated_peak_bytes']-predicted['allocator_headroom_bytes'])

    def test_native_sweep_cache_matches_local_and_update_stages(self):
        # Main-cache deletion does not release a short-term-cache reference.
        # Check both actual owners rather than inferring residency from keys.
        rng=np.random.default_rng(427)
        length=10
        update=dmrg.TwoSiteDMRGEngine.update_local
        post=dmrg.TwoSiteDMRGEngine.post_update_local
        for conserve in ('N',None):
            model=FermionChain({'L':length,'bc_MPS':'finite','conserve':conserve,
                'J':np.full(length-1,np.exp(.23j)),'V':.17})
            column=rng.normal(size=2**length)+1j*rng.normal(size=2**length)
            if conserve:
                column[[i for i in range(column.size) if i.bit_count()!=length//2]]=0
            column/=np.linalg.norm(column)
            sites=model.lat.mps_sites()
            tensor=npc.Array.from_ndarray(column.reshape([2]*length),[s.leg for s in sites],
                labels=[f'p{i}' for i in range(length)],cutoff=0.)
            initial=MPS.from_full(sites,tensor,cutoff=0.,unit_cell_width=1)
            for mixer in (False,True):
                for combine in (False,True):
                    with self.subTest(conserve=conserve,mixer=mixer,combine=combine):
                        settings={'max_sweeps':2,'combine':combine,'mixer':mixer,
                                  'max_N_for_ED':4,'trunc_params':{'chi_max':32}}
                        prediction=r.solve_requirements(model,initial,options=settings)
                        observations=[]
                        def observe(engine,phase):
                            env=engine.env
                            cuts=[i for i,key in enumerate(env._LP_keys) if key in env.cache]
                            cuts += [i+1 for i,key in enumerate(env._RP_keys) if key in env.cache]
                            self.assertEqual(len(cuts),len(set(cuts)))
                            if phase=='local':
                                self.assertNotIn(engine.i0+1,cuts)
                            main={id(a):a for a in env.cache.values() if isinstance(a,npc.Array)}
                            held={**main,**{id(a):a for a in env.cache.short_term_cache.values()
                                          if isinstance(a,npc.Array)}}
                            observations.append((phase,engine.i0,engine.move_right,cuts,
                                sum(payload(a) for a in held.values()),
                                sum(payload(a) for key,a in held.items() if key not in main)))
                        def local(engine,*args,**kwargs):
                            observe(engine,'local')
                            return update(engine,*args,**kwargs)
                        def updated(engine,*args,**kwargs):
                            observe(engine,'updated')
                            return post(engine,*args,**kwargs)
                        with (patch.object(dmrg.TwoSiteDMRGEngine,'update_local',local),
                              patch.object(dmrg.TwoSiteDMRGEngine,'post_update_local',updated)):
                            energy,_,_=mps.solve(model,initial,options=settings)
                        self.assertTrue(np.isfinite(energy))
                        self.assertEqual({v[2] for v in observations},{False,True})
                        self.assertTrue(any(len(v[3])==length+1 for v in observations if v[0]=='updated'))
                        self.assertTrue(any(v[5]>0 for v in observations))
                        cache=prediction['stage_resident_bytes']
                        self.assertLess(cache['local_solve'],cache['environment_update'])
                        self.assertLessEqual(max(v[4] for v in observations if v[0]=='updated'),
                                             prediction['environment_bytes'])
                        selected_update=[v[4] for v in observations if v[0]=='updated'
                                         and v[1]==prediction['environment_update_peak_site']]
                        self.assertLessEqual(max(selected_update),cache['environment_update'])
                        selected=[v[4] for v in observations
                                  if v[0]=='local' and v[1]==prediction['local_solve_peak_site']]
                        self.assertTrue(selected)
                        self.assertLessEqual(max(selected),cache['local_solve'])

    def test_native_combined_and_adjoint_solve_allocation_peaks(self):
        # Full-bond random inputs exercise real allocations immediately, rather
        # than relying on a product state growing to the requested bond later.
        # Use enough tensor storage that the artificial zero-runtime control
        # is not dominated by small Python object/charge-table allocations.
        rng=np.random.default_rng(774)
        length=14
        options={'max_sweeps':1,'diag_method':'lanczos',
                 'trunc_params':{'chi_max':128},'lanczos_params':{'N_max':12,'N_cache':6}}
        for conserve in (False,True):
            column=rng.normal(size=2**length)+1j*rng.normal(size=2**length)
            if conserve:
                column[[i for i in range(column.size) if i.bit_count()!=length//2]]=0
            column/=np.linalg.norm(column)
            initial=charged(column[:,None],length)[0] if conserve else native(column,basis_for([2]*length))
            for combine in (False,True):
                for plus_hc in (False,True):
                    with self.subTest(conserve=conserve,combine=combine,plus_hc=plus_hc):
                        model=FermionChain({'L':length,'bc_MPS':'finite','conserve':'N' if conserve else None,
                            'J':np.full(length-1,np.exp(.37j)),'V':.2,'explicit_plus_hc':plus_hc})
                        settings={**options,'combine':combine}
                        prediction=r.solve_requirements(model,initial,options=settings,runtime_bytes=0)
                        tracemalloc.start()
                        try:
                            energy,state,_=mps.solve(model,initial,options=settings)
                            peak=tracemalloc.get_traced_memory()[1]
                        finally:
                            tracemalloc.stop()
                        self.assertTrue(np.isfinite(energy))
                        # Include the already-resident inputs, not only new
                        # Python/NumPy allocations traced during this solve.
                        retained=mps.storage_bytes(initial)+prediction['mpo_and_site_bytes']
                        # Allocator slack must not hide a native live-array
                        # omission. Process RSS is qualified separately.
                        self.assertLessEqual(retained+peak,prediction['estimated_peak_bytes']
                                             -prediction['allocator_headroom_bytes'])
                        self.assertEqual(state.dtype,np.complex128)

    def test_charged_local_svd_counts_serial_native_blocks(self):
        model=FermionChain({'L':12,'bc_MPS':'finite','conserve':'N','J':1.,'mu':1.})
        state=dicke(12,2)
        options={'max_sweeps':2,'trunc_params':{'chi_max':32},'diag_method':'lanczos'}
        prediction=r.solve_requirements(model,state,options=options)
        observed=[]
        original=npc.svd
        def trace(matrix,*args,**kwargs):
            result=original(matrix,*args,**kwargs)
            observed.append(payload(matrix)+sum(payload(x) for x in result))
            return result
        with patch.object(npc,'svd',trace):
            mps.solve(model,state,options=options)
        self.assertLessEqual(max(observed),prediction['local_decomposition_workspace_bytes'])
        # No-charge SVD bounds are larger for the same requested chi and sites.
        plain=FermionChain({'L':12,'bc_MPS':'finite','conserve':None,'J':1.,'mu':1.})
        product=MPS.from_product_state(plain.lat.mps_sites(),['full']*2+['empty']*10,
                                      bc='finite',dtype=np.float64,unit_cell_width=1)
        dense=r.solve_requirements(plain,product,options=options)
        self.assertLess(prediction['local_decomposition_workspace_bytes'],dense['local_decomposition_workspace_bytes'])

    def test_bond_batch_needs_no_charge_contraction_planning(self):
        state=dicke(64,32)
        basis=basis_for([2]*64)
        with patch.object(r,'_source',side_effect=AssertionError('no charge layout for native bond entropy')):
            first=r.entropy_requirements(state,basis,region=[0],method='bond')
            last=r.entropy_requirements(state,basis,region=list(range(63)),method='bond')
        self.assertEqual(first,last)
        self.assertGreater(first['estimated_peak_bytes'],mps.storage_bytes(state))
        values=state.entanglement_entropy()
        self.assertEqual(len(values),63)
        self.assertTrue(np.all(np.isfinite(values)))

    def test_projected_native_solve_covers_retained_constraint_environments(self):
        model=FermionChain({'L':8,'bc_MPS':'finite','conserve':'N','J':1.,'mu':1.})
        initial=MPS.from_product_state(model.lat.mps_sites(),['full']+['empty']*7,
            bc='finite',dtype=np.float64,unit_cell_width=1)
        options={'max_sweeps':4,'mixer':False,'max_N_for_ED':4,
                 'trunc_params':{'chi_max':16,'svd_min':1e-13}}
        energy,ground,_=mps.solve(model,initial,options=options)
        # Known one-particle excited ray: this allocation control must not
        # assume four sweeps from an arbitrary product state have converged.
        column=np.zeros(256)
        for site in range(8):
            column[2**(7-site)]=np.sqrt(2/9)*np.sin(2*np.pi*(site+1)/9)
        tensor=npc.Array.from_ndarray(column.reshape([2]*8),
            [site.leg for site in model.lat.mps_sites()],labels=[f'p{i}' for i in range(8)],cutoff=0.)
        initial=MPS.from_full(model.lat.mps_sites(),tensor,cutoff=0.,unit_cell_width=1)
        prediction=r.solve_requirements(model,initial,options=options,orthogonal_to=[ground])
        observations=[]
        update=dmrg.TwoSiteDMRGEngine.post_update_local
        def inspect(engine,*args,**kwargs):
            result=update(engine,*args,**kwargs)
            arrays={id(value):value for env in engine.ortho_to_envs
                    for value in [*env.cache.values(),*env.cache.short_term_cache.values()]}
            observations.append(sum(payload(value) for value in arrays.values()
                                    if isinstance(value,npc.Array)))
            return result
        with patch.object(dmrg.TwoSiteDMRGEngine,'post_update_local',inspect):
            excited,state,_=mps.solve(model,initial,options=options,orthogonal_to=[ground])
        self.assertAlmostEqual(energy,-1-2*np.cos(np.pi/9),places=10)
        self.assertAlmostEqual(excited,-1-2*np.cos(2*np.pi/9),places=10)
        self.assertLess(abs(ground.overlap(state)),1e-9)
        # A full chain plus one retained central cut; not two complete chains.
        self.assertLessEqual(max(observations),prediction['constraint_environment_bytes'])

    def test_native_final_resume_copy_belongs_to_final_preparation(self):
        model=FermionChain({'L':8,'bc_MPS':'finite','conserve':'N','J':1.,'mu':1.})
        state=dicke(8,3)
        options={'max_sweeps':2,'mixer':False,'norm_tol_final':0.,
                 'trunc_params':{'chi_max':16,'svd_min':1e-13}}
        prediction=r.solve_requirements(model,state,options=options)
        observations=[]
        cleanup=dmrg.TwoSiteDMRGEngine.post_run_cleanup
        def inspect(engine):
            result=cleanup(engine)
            observations.append(r._state_layout(engine._resume_psi)['copy_bytes'])
            return result
        with patch.object(dmrg.TwoSiteDMRGEngine,'post_run_cleanup',inspect):
            energy,_,_=mps.solve(model,state,options=options)
        self.assertTrue(np.isfinite(energy))
        self.assertGreater(max(observations),0)
        self.assertLessEqual(max(observations),prediction['final_resume_copy_bytes'])
        self.assertGreater(prediction['stage_workspace_bytes']['final_preparation'],max(observations))

    def test_reorder_bounds_actual_tensors_for_charged_and_ungraded_states(self):
        rng=np.random.default_rng(82)
        for conserve in (False,True):
            basis=basis_for([2]*8,[(1,-1)]*8 if conserve else None)
            column=rng.normal(size=256)+1j*rng.normal(size=256)
            if conserve:
                column[[i for i in range(256) if i.bit_count()!=3]]=0
            column/=np.linalg.norm(column)
            state=charged(column[:,None],8)[0] if conserve else native(column,basis)
            for cap in (None,4,16):
                order=[2,6,0,7,1,5,3,4]
                info=r._state_layout(state)
                params={'chi_max':cap,'svd_min':None,'trunc_cut':None}
                changed,plan=r._swap(info,order,params)
                moved,_,report=mps.reorder(state,basis,order,trunc_params=params)
                self.assertLessEqual(r._state_layout(moved)['copy_bytes'],plan['working_copy_bytes'])
                self.assertTrue(all(a<=b for a,b in zip([1]+moved.chi+[1],changed['bonds'])))

    def test_native_add_raw_storage_and_mes_frame_bounds(self):
        rng=np.random.default_rng(57)
        for conserve in (False,True):
            basis=basis_for([2]*8,[(1,-1)]*8 if conserve else None)
            columns=rng.normal(size=(256,3))+1j*rng.normal(size=(256,3))
            if conserve:
                columns[[i for i in range(256) if i.bit_count()!=3]]=0
            columns/=np.linalg.norm(columns,axis=0)
            states=charged(columns,8) if conserve else [native(v,basis) for v in columns.T]
            for region in (list(range(4)),[0,2,5,7]):
                forecast=r.mes_requirements(states,region=region,
                    trunc_params=NO_DISCARD)
                raw=[]
                construct=MPS.__init__
                add=MPS.add
                operand_bytes=[]
                def adding(left,right,*args,**kwargs):
                    operand_bytes.append(sum(payload(b) for s in (left,right) for b in s._B))
                    try:
                        return add(left,right,*args,**kwargs)
                    finally:
                        operand_bytes.pop()
                def init(obj,sites,Bs,Ss,*args,**kwargs):
                    if operand_bytes:
                        raw.append(sum(payload(b) for b in Bs))
                        self.assertLessEqual(raw[-1],operand_bytes[-1])
                    return construct(obj,sites,Bs,Ss,*args,**kwargs)
                with patch.object(MPS,'__init__',init),patch.object(MPS,'add',adding):
                    result=mps_mes.minimize_entropy(states,basis,region=region,
                        trunc_params=NO_DISCARD,starts=2,seed=1)
                actual=sum(r._state_layout(s)['copy_bytes'] for s in result['frame'])
                self.assertLessEqual(actual,forecast['frame_bytes_upper'])
                self.assertTrue(raw)


class EntropyOrderRequirements(unittest.TestCase):
    def test_documented_mes_planning_and_native_measurement(self):
        # The help example is an actual call boundary, independently checked
        # against a small physical partial trace, not a copied API signature.
        help_text = Path(mps.__file__).with_name('mps-operations.md').read_text()
        section = help_text.split('### Plan and run a selected MES search', 1)[1]
        example = section.split('```python\n', 1)[1].split('```', 1)[0]
        rng = np.random.default_rng(491)
        columns = rng.normal(size=(16, 2)) + 1j*rng.normal(size=(16, 2))
        columns[[i for i in range(16) if i.bit_count() != 2]] = 0
        columns /= np.linalg.norm(columns, axis=0)
        for fermion in (False, True):
            basis = basis_for([2]*4, [(1, -1)]*4 if fermion else None)
            states = charged(columns, 4, fermion=fermion)
            original = [s.get_theta(0, 4).to_ndarray().copy() for s in states]
            with tempfile.TemporaryDirectory() as directory:
                paths = [Path(directory)/f'state-{i}.h5' for i in range(2)]
                for path, state in zip(paths, states):
                    mps.save(path, state, basis)
                retained = [p.read_bytes() for p in paths]
                for n in (1, 2):
                    with self.subTest(fermion=fermion, n=n):
                        scope = dict(states=states, basis=basis, region=[0, 2],
                                     entropy_order=n, measurement_options=NO_DISCARD)
                        exec(compile(example, 'mps-operations.md MES example', 'exec'), scope)
                        estimate, result = scope['requirement'], scope['result']
                        with patch.object(mps, 'load', side_effect=AssertionError('Metadata planning does not load MPS')):
                            file_estimate = r.mes_requirements(paths, **scope['search_options'])
                        self.assertEqual(estimate['n'], n)
                        self.assertEqual(file_estimate['n'], n)
                        self.assertGreaterEqual(file_estimate['estimated_peak_bytes'], estimate['estimated_peak_bytes'])
                        frame = np.column_stack([s.norm*s.get_theta(0, 4).to_ndarray().reshape(-1)
                                                 for s in result['frame']])
                        for column, attempt in zip(result['coordinates'].T, result['attempts']):
                            ray = frame @ column
                            ray /= np.linalg.norm(ray)
                            matrix = ray.reshape(4, 4)
                            rho = matrix @ matrix.conj().T
                            if n == 2:
                                direct = -np.log(np.trace(rho @ rho).real)
                            else:
                                probabilities = np.linalg.eigvalsh(rho)
                                probabilities = probabilities[probabilities > 0]
                                direct = -np.sum(probabilities*np.log(probabilities))
                            self.assertAlmostEqual(attempt['entropy_nats'], direct, delta=2e-11)
                        self.assertEqual([p.read_bytes() for p in paths], retained)
                        for state, before in zip(states, original):
                            np.testing.assert_array_equal(state.get_theta(0, 4).to_ndarray(), before)

    def test_native_s1_evaluations_fit_the_selected_shape_and_charge_plan(self):
        rng = np.random.default_rng(396)
        for conserve in (False, True):
            for real in (False, True):
                basis = basis_for([2]*6, [(1,-1)]*6 if conserve else None)
                columns = rng.normal(size=(64, 2))
                if not real:
                    columns = columns+1j*rng.normal(size=columns.shape)
                if conserve:
                    columns[[i for i in range(64) if i.bit_count() != 3]] = 0
                columns /= np.linalg.norm(columns, axis=0)
                states = charged(columns, 6) if conserve else [native(v, basis) for v in columns.T]
                with self.subTest(conserve=conserve, real=real):
                    forecast = r.mes_requirements(states, region=[0, 2, 4],
                        trunc_params=NO_DISCARD, n=1, runtime_bytes=0)
                    self.assertNotIn('purity_cache', forecast['stage_workspace_bytes'])
                    self.assertIn('schmidt_construction', forecast['stage_workspace_bytes'])
                    self.assertIn('schmidt_entropy_gradient', forecast['stage_workspace_bytes'])
                    seen = []
                    caches = []
                    original = mps_mes.combine
                    coefficients = mps_mes._schmidt_coefficients
                    def observe(inputs, c, **kwargs):
                        result = original(inputs, c, **kwargs)
                        seen.append(r._state_layout(result)['copy_bytes']+
                                    sum(r._state_layout(s)['copy_bytes'] for s in inputs))
                        return result
                    def cached(*args):
                        blocks = coefficients(*args)
                        caches.append(sum(b.nbytes for b in blocks))
                        return blocks
                    with patch.object(mps_mes, 'combine', observe), \
                            patch.object(mps_mes, '_schmidt_coefficients', cached):
                        mps_mes.minimize_entropy(states, basis, region=[0, 2, 4],
                            trunc_params=NO_DISCARD, n=1, starts=1, max_iterations=1)
                    self.assertTrue(seen)
                    self.assertLessEqual(max(seen), forecast['estimated_peak_bytes'])
                    self.assertEqual(len(caches), 1)
                    self.assertLessEqual(caches[0], forecast['schmidt_cache_bytes_upper'])
                    default = r.mes_requirements(states, region=[0, 2, 4],
                        trunc_params=NO_DISCARD, runtime_bytes=0)
                    explicit = r.mes_requirements(states, region=[0, 2, 4],
                        trunc_params=NO_DISCARD, runtime_bytes=0, n=2)
                    self.assertEqual(default, explicit)
                    self.assertIn('purity_cache', default['stage_workspace_bytes'])
                    self.assertNotIn('schmidt_entropy_gradient', default['stage_workspace_bytes'])
                    single = r.mes_requirements(states[:1], region=[0, 2, 4],
                        trunc_params=NO_DISCARD, n=1, runtime_bytes=0)
                    self.assertEqual(single['schmidt_cache_bytes_upper'], 0)
                    self.assertNotIn('schmidt_construction', single['stage_workspace_bytes'])
        with self.assertRaisesRegex(ValueError, 'Select n'):
            r.mes_requirements(states, region=[0], n=3)


if __name__=='__main__':
    unittest.main(verbosity=2)
