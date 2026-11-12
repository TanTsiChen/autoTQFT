"""Complete small physical references and ordinary retained-state consumers."""

from copy import deepcopy
from contextlib import nullcontext
import gc
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import weakref

import numpy as np
from scipy.linalg import eigh
from tenpy.linalg import np_conserved as npc
from tenpy.networks.mps import MPS
from tenpy.networks.mpo import MPOEnvironment, MPOGraph
from tenpy.networks.terms import TermList

from autotqft.lattice import interpret
from autotqft.numerical import hamiltonian, mps, mps_moments
from autotqft.numerical.basis import ProductBasis
from autotqft.numerical.hamiltonian_test import chain, reference, native_matrix


def native_ray(column, sites, charge):
    array = npc.Array.from_ndarray(column.reshape([s.dim for s in sites]),
        [s.leg for s in sites], labels=[f'p{i}' for i in range(len(sites))],
        qtotal=charge, cutoff=0.)
    return MPS.from_full(sites, array, cutoff=0., normalize=False, unit_cell_width=1)


def signature(state):
    return (state.norm, tuple(state.form),
            tuple(state.get_B(i, form=None).to_ndarray().tobytes() for i in range(state.L)),
            tuple(state.get_SR(i).tobytes() for i in range(state.L)))


class LocalVariance(unittest.TestCase):
    def test_selected_products_match_independent_matrices_in_order_and_norm(self):
        rng = np.random.default_rng(410)
        for family in ('hardcore_boson', 'spinless_fermion'):
            physical = interpret(chain(family, 5))
            model, _ = hamiltonian.mpo(physical, charges=[[0, 1]]*5, return_terms=True)
            sites, mpo = model.H_MPO.sites, model.H_MPO
            for site in sites:
                site.add_op('probeN', np.diag([0., 1.]), permute_dense=False)
                site.add_op('probeC', np.array([[0., 1.], [0., 0.]]),
                            need_JW=family == 'spinless_fermion', permute_dense=False)
            full = reference(physical)
            ray = rng.normal(size=32)+1j*rng.normal(size=32)
            ray[[i.bit_count() != 2 for i in range(32)]] = 0
            ray /= np.linalg.norm(ray)
            for charge in (1, 2):
                other = rng.normal(size=32)+1j*rng.normal(size=32)
                other[[i.bit_count() != charge for i in range(32)]] = 0
                other *= (1.3-.4j)/np.linalg.norm(other)
                ket, bra = native_ray(.7j*ray, sites, [2]), native_ray(other, sites, [charge])
                products = [[], [('probeN', 0)], [('probeN', 0), ('probeN', 3)],
                            [('probeC', 1)], [('probeN', 0)]]
                if family == 'spinless_fermion':
                    products[3].insert(0, ('JW', 0))
                strengths = np.array([1., .3j, -.7, 1., -.2j], np.complex128)
                terms = TermList(products, strengths)
                before = [signature(state) for state in (bra, ket)]
                for shift in (0., .37):
                    events = []
                    result = mps_moments.product_matrix_elements(
                        bra, mpo, ket, terms, shift=shift, observer=events.append)
                    expected = []
                    for product, coefficient in terms:
                        factors = {i: sites[i].get_op(name).to_ndarray() for name, i in product}
                        operator = np.array([[1.]])
                        for i in range(5):
                            operator = np.kron(operator, factors.get(i, np.eye(2)))
                        expected.append(coefficient*np.vdot(
                            other, operator @ ((full-shift*np.eye(32)) @ (.7j*ray))))
                    np.testing.assert_allclose(result['matrix_elements'], expected, atol=3e-13, rtol=0)
                    self.assertEqual(result['term_count'], len(terms.terms))
                    returned = [e for e in events if e['phase'].endswith('_term_return')]
                    self.assertEqual(returned[-1]['completed'], len(terms.terms))
                    self.assertEqual(result['observer_failures'], 0)
                self.assertEqual([signature(state) for state in (bra, ket)], before)

    def test_selected_components_can_miss_the_whole_residual(self):
        from tenpy.networks.site import SpinHalfSite
        sites = [SpinHalfSite(conserve=None) for _ in range(2)]
        terms = TermList([[('Sx', 0)]], [2.])
        mpo = MPOGraph.from_term_list(terms, sites, 'finite', unit_cell_width=1).build_MPO()
        state = MPS.from_product_state(sites, ['up', 'up'], dtype=np.float64, unit_cell_width=1)
        insertions = TermList([[('Sz', 0)], [('Sx', 0)]])
        values = mps_moments.product_matrix_elements(state, mpo, state, insertions)['matrix_elements']
        self.assertLess(abs(values[0]), 1e-14)
        self.assertAlmostEqual(values[1].real, .5, delta=1e-14)
        # An unmeasured direction carries the residual even when the first
        # selected component is exactly zero. A component is not a full norm.
        self.assertAlmostEqual(mpo.variance(state), 1., delta=1e-14)

    def test_native_ritz_residuals_allow_an_exact_ray_and_energy_shifts(self):
        from tenpy.networks.site import BosonSite

        sites = [BosonSite(Nmax=1, conserve='N') for _ in range(3)]
        terms = TermList([[('N', 0)], [('N', 1)]], [3., 1.])
        mpo = MPOGraph.from_term_list(terms, sites, 'finite', unit_cell_width=1).build_MPO()
        full = np.diag([3*((i >> 2) & 1)+((i >> 1) & 1) for i in range(8)])
        frame = np.zeros((8, 2), np.complex128)
        frame[1] = 1/np.sqrt(2)
        frame[2] = [.5, -.5]
        frame[4] = [.5, -.5]
        # Each input is inaccurate, while their span contains an exact eigenray.
        # Change norms/phases and nonorthogonality without changing that span.
        transforms = (np.eye(2), np.diag([.7, 1.3j]),
                      np.array([[1., .35j], [0., 1.2]], np.complex128),
                      np.array([[.8+.2j, .3-.1j], [.2j, 1.4+.6j]], np.complex128))
        for transform in transforms:
            columns = frame @ transform
            states = [native_ray(column, sites, [1]) for column in columns.T]
            before = [signature(state) for state in states]
            g = np.array([[a.overlap(b) for b in states] for a in states])
            h = np.array([[a.norm.conjugate()*b.norm*MPOEnvironment(a, mpo, b).full_contraction(0)
                           for b in states] for a in states])
            np.testing.assert_allclose(g, columns.conj().T @ columns, atol=2e-13, rtol=0)
            np.testing.assert_allclose(h, columns.conj().T @ full @ columns, atol=2e-13, rtol=0)
            energies, c = eigh((h+h.conj().T)/2, (g+g.conj().T)/2)
            rays = columns @ c
            residuals = full @ rays-rays*energies
            expected = residuals.conj().T @ residuals
            self.assertLess(np.linalg.norm(residuals[:, 0]), 1e-13)
            self.assertGreater(np.linalg.norm(residuals[:, 1]), .9)
            projector = columns @ np.linalg.solve(columns.conj().T @ columns, columns.conj().T)
            outside = (np.eye(8)-projector) @ full @ columns
            for shift in (0., 2.3):
                with self.subTest(transform=transform, shift=shift):
                    b = np.array([[mps_moments.second_moment(a, mpo, b, terms,
                        shift=shift)['second_moment'] for b in states] for a in states])
                    action = (full-shift*np.eye(8)) @ columns
                    np.testing.assert_allclose(b, action.conj().T @ action, atol=2e-13, rtol=0)
                    k = h-shift*g
                    d = b-k @ np.linalg.solve(g, k)
                    measured = c.conj().T @ b @ c-np.diag((energies-shift)**2)
                    np.testing.assert_allclose(measured, expected, atol=2e-13, rtol=0)
                    np.testing.assert_allclose(d, outside.conj().T @ outside, atol=2e-13, rtol=0)
                    # Check the raw near-zero result; its floating-point sign
                    # is not an assertion about whether the measurement succeeded.
                    self.assertLess(abs(measured[0, 0]), 2e-13)
                    eigenvalues = eigh((d+d.conj().T)/2, (g+g.conj().T)/2, eigvals_only=True)
                    np.testing.assert_allclose(eigenvalues, [0., 1.], atol=2e-13, rtol=0)
            self.assertEqual([signature(state) for state in states], before)

    def test_serial_calls_release_environments_without_cyclic_collection(self):
        length = 6
        document = chain('hardcore_boson', length)
        document['instance']['periodic'] = [True]
        document['terms'][0]['coefficient'] = {'complex': [-1, .3]}
        physical = interpret(document)
        model, terms = hamiltonian.mpo(physical, charges=[[0, 1]]*length, return_terms=True)
        rng = np.random.default_rng(73)
        states = []
        for _ in range(2):
            ray = rng.normal(size=2**length)+1j*rng.normal(size=2**length)
            ray[[i.bit_count() != 3 for i in range(2**length)]] = 0
            ray /= np.linalg.norm(ray)
            states.append(native_ray(ray, model.H_MPO.sites, [3]))
        before = [signature(state) for state in states]
        references = []
        initialize = MPOEnvironment.__init__

        def track(environment, *args, **kwargs):
            initialize(environment, *args, **kwargs)
            references.append(weakref.ref(environment))

        def measure(kind, failed):
            # Handle the error here so the caller retains no failure traceback.
            started = False
            inner = npc.inner

            def observe(event):
                nonlocal started
                started |= event['phase'].endswith('_term_start')

            def broken_inner(*args, **kwargs):
                if started:
                    raise RuntimeError('contraction failed')
                return inner(*args, **kwargs)

            failure = patch.object(npc, 'inner', broken_inner) if failed else nullcontext()
            with failure:
                try:
                    if kind == 'variance':
                        return mps_moments.variance(states[0], model.H_MPO, terms, observer=observe)
                    if kind == 'product_matrix_elements':
                        return mps_moments.product_matrix_elements(
                            states[0], model.H_MPO, states[1], terms,
                            shift=-1., observer=observe)
                    return mps_moments.second_moment(states[0], model.H_MPO, states[1], terms,
                                                     shift=-1., observer=observe)
                except RuntimeError as error:
                    self.assertTrue(failed)
                    self.assertEqual(str(error), 'contraction failed')
                    self.assertTrue(started)
            self.assertTrue(failed)

        enabled = gc.isenabled()
        gc.disable()  # Require return/unwind to release buffers, not a GC trigger.
        try:
            with patch.object(MPOEnvironment, '__init__', track):
                for kind in ('variance', 'second_moment', 'product_matrix_elements'):
                    for failed in (False, True):
                        for call in range(3):
                            with self.subTest(kind=kind, failed=failed, call=call):
                                references.clear()
                                result = measure(kind, failed)
                                self.assertEqual(result is None, failed)
                                self.assertTrue(references, 'Exercise a constructed environment')
                                self.assertTrue(all(ref() is None for ref in references))
            self.assertEqual([signature(state) for state in states], before)
        finally:
            if enabled:
                gc.enable()

    def test_shared_products_preserve_order_constants_and_complex_cross_moments(self):
        from tenpy.networks.site import SpinHalfSite
        sites = [SpinHalfSite(conserve='Sz') for _ in range(6)]
        products = [[('Sp', 0), ('Sm', 4)], [('Sm', 0), ('Sp', 4)],
                    [('Sp', 0), ('Sz', 2), ('Sm', 4)],
                    [('Sm', 0), ('Sz', 2), ('Sp', 4)],
                    [('Sp', 0), ('Sm', 3)], [('Sm', 0), ('Sp', 3)],
                    [('Sz', 0)], [('Sz', 0), ('Sz', 2)],
                    [('Sz', 0), ('Sz', 2), ('Sz', 5)], [],
                    [('Sp', 0), ('Sm', 4)]]
        strengths = [.3+.2j, .4-.2j, .17j, -.17j, -.5, -.5, .2, .7, -.4, 2., .1]
        terms = TermList(products, np.asarray(strengths, np.complex128))
        build = TermList([term or [('Id', 0)] for term in products], terms.strength)
        mpo = MPOGraph.from_term_list(build, sites, 'finite', unit_cell_width=1).build_MPO()
        full = np.zeros((64, 64), complex)
        for term, strength in terms:
            factors = dict((i, sites[i].get_op(name).to_ndarray()) for name, i in term)
            matrix = np.array([[1.]])
            for i in range(6):
                matrix = np.kron(matrix, factors.get(i, np.eye(2)))
            full += strength*matrix
        np.testing.assert_allclose(full, full.conj().T, atol=1e-14, rtol=0)
        rng = np.random.default_rng(2710)
        rays = [rng.normal(size=64)+1j*rng.normal(size=64) for _ in range(2)]
        for ray in rays:
            ray[np.array([i.bit_count() for i in range(64)]) != 3] = 0
            ray /= np.linalg.norm(ray)
        states = [native_ray(ray, sites, [0]) for ray in rays]
        before = [signature(state) for state in states]
        residuals = [full@ray+.3*ray for ray in rays]
        reference = np.vdot(*residuals)
        for order in (np.arange(len(products)), np.arange(len(products))[::-1],
                      rng.permutation(len(products))):
            selected = TermList([products[i] for i in order], terms.strength[order])
            result = mps_moments.second_moment(states[0], mpo, states[1], selected, shift=-.3)
            self.assertLess(abs(result['second_moment']-reference), 2e-12)
            self.assertLess(result['contracted_sites'], result['term_support_sites'])
            self.assertEqual(result['term_count'], len(products)+1)
        self.assertEqual([signature(state) for state in states], before)

    def test_long_fermion_string_remains_exact_without_retaining_every_prefix(self):
        length = 96
        document = chain('spinless_fermion', length)
        document['instance']['periodic'] = [True]
        document['terms'] = [dict(document['terms'][0], coefficient=-1)]
        model, terms = hamiltonian.mpo(interpret(document), charges=[[0, 1]]*length,
                                       return_terms=True)
        state = MPS.from_product_state(model.H_MPO.sites, ['1']+['0']*(length-1),
                                      dtype=np.float64, unit_cell_width=1)
        before = signature(state)
        measured = mps_moments.variance(state, model.H_MPO, terms)
        # The one-particle basis ray has two orthogonal hopping destinations.
        self.assertAlmostEqual(measured['energy'], 0., delta=1e-13)
        self.assertAlmostEqual(measured['variance'], 2., delta=1e-12)
        self.assertEqual(signature(state), before)

    def test_cross_moments_match_full_residual_inner_products(self):
        rng = np.random.default_rng(1606)
        for family, conserved, complex_ in (
            ('spin_half', False, False), ('spin_half', True, True),
            ('hardcore_boson', True, True), ('spinless_fermion', True, True)):
            with self.subTest(family=family, conserved=conserved, complex=complex_):
                document = chain(family, 5)
                document['instance']['periodic'] = [True]
                if complex_:
                    document['terms'][0]['coefficient'] = {'complex': [-1, .3]}
                physical = interpret(document)
                full = reference(physical)
                charges = [[0, 1]]*5 if conserved else None
                model, terms = hamiltonian.mpo(physical, charges=charges, return_terms=True)
                rows = (hamiltonian.Hamiltonian(physical).sector(charges, [2])[1]
                        if conserved else np.arange(len(full)))
                a = np.zeros(len(full), dtype=full.dtype)
                b = np.zeros_like(a)
                # Different ranks, norms, phases and nonorthogonality exercise
                # bra and ket separately; a diagonal-only probe cannot do so.
                a[rows[0]] = 1.7j if complex_ else 1.7
                b[rows] = rng.normal(size=len(rows))
                if complex_:
                    b[rows] += 1j*rng.normal(size=len(rows))
                states = [native_ray(ray, model.H_MPO.sites, [2] if conserved else [])
                          for ray in (a, b)]
                before = [signature(state) for state in states]
                for shift in (0., -2.13):
                    residuals = [full @ ray-shift*ray for ray in (a, b)]
                    matrix = np.empty((2, 2), complex)
                    for i in range(2):
                        for j in range(2):
                            measured = mps_moments.second_moment(
                                states[i], model.H_MPO, states[j], terms, shift=shift)
                            matrix[i, j] = measured['second_moment']
                    expected = np.array([[np.vdot(x, y) for y in residuals]
                                         for x in residuals])
                    np.testing.assert_allclose(matrix, expected, atol=2e-10, rtol=1e-13)
                    np.testing.assert_allclose(matrix, matrix.conj().T, atol=2e-11, rtol=0)
                self.assertEqual([signature(state) for state in states], before)

    def test_cross_moment_reopen_and_no_coherent_state_construction(self):
        document = chain('hardcore_boson', 4)
        model, terms = hamiltonian.mpo(interpret(document), return_terms=True)
        full = reference(interpret(document))
        _, columns = eigh(full)
        rays = [2.3*columns[:, 0], columns[:, 0]+.1j*columns[:, -1]]
        basis = ProductBasis.from_model(interpret(document))
        with tempfile.TemporaryDirectory() as root:
            paths = [Path(root)/f'state-{i}.h5' for i in range(2)]
            for path, ray in zip(paths, rays):
                mps.save(path, native_ray(ray, model.H_MPO.sites, []), basis)
            originals = [path.read_bytes() for path in paths]
            states = [mps.load(path)[0] for path in paths]
            def broken_observer(event):
                raise RuntimeError('Observer unavailable')
            with patch.object(MPS, 'add', side_effect=AssertionError('No coherent sum')), \
                 patch.object(MPS, 'canonical_form', side_effect=AssertionError('Already prepared')):
                result = mps_moments.second_moment(states[0], model.H_MPO, states[1], terms,
                    shift=-1.1, observer=broken_observer)
            residuals = [full @ ray+1.1*ray for ray in rays]
            self.assertLess(abs(result['second_moment']-np.vdot(*residuals)), 2e-11)
            self.assertGreater(result['observer_failures'], 0)
            self.assertEqual([path.read_bytes() for path in paths], originals)
        for shift in (np.nan, np.inf, 1j, [1.]):
            with self.subTest(shift=shift), self.assertRaisesRegex(ValueError, 'finite real'):
                mps_moments.second_moment(states[0], model.H_MPO, states[1], terms, shift=shift)

    def test_cross_moment_parity_multiple_charges_and_distinct_sectors(self):
        rng = np.random.default_rng(387)
        pairing = chain('spinless_fermion', 4)
        pairing['terms'].append(dict(id='pair', domain='bonds', hc=True,
            coefficient={'complex': [.3, .2]},
            operators=[['q', 'ad', 'a'], ['q', 'ad', 'b']]))
        spinful = chain('spinful_fermion', 3)
        spinful['terms'].append(dict(id='down', domain='bonds', hc=True,
            coefficient={'complex': [-.9, .2]},
            operators=[['q', 'dd', 'a'], ['q', 'd', 'b']]))
        for document, charges, moduli, targets in (
            (pairing, [[0, 1]]*4, [2], ([0], [0])),
            (spinful, [[[0, 0], [1, 0], [0, 1], [1, 1]]]*3, [1, 1], ([1, 1], [1, 1])),
            (chain('hardcore_boson', 4), [[0, 1]]*4, [1], ([1], [2]))):
            physical = interpret(document)
            full = reference(physical)
            model, terms = hamiltonian.mpo(physical, charges=charges, moduli=moduli, return_terms=True)
            states, residuals = [], []
            for target in targets:
                _, rows = hamiltonian.Hamiltonian(physical).sector(charges, target, moduli=moduli)
                ray = np.zeros(len(full), complex)
                ray[rows] = rng.normal(size=len(rows))+1j*rng.normal(size=len(rows))
                ray /= np.linalg.norm(ray)
                states.append(native_ray(ray, model.H_MPO.sites, target))
                residuals.append(full @ ray+.51*ray)
            measured = mps_moments.second_moment(states[0], model.H_MPO, states[1], terms, shift=-.51)
            self.assertLess(abs(measured['second_moment']-np.vdot(*residuals)), 2e-11)

    def receive(self, document, charges=None, moduli=None, target=None):
        physical = interpret(document)
        full = reference(physical)
        model, terms = hamiltonian.mpo(physical, charges=charges, moduli=moduli,
                                       return_terms=True)
        # The native term output and native MPO must both match the independent
        # exact physical interpreter; contraction agreement alone is insufficient.
        reconstructed = np.zeros_like(full)
        dimensions = [site.dim for site in model.H_MPO.sites]
        for term, coefficient in terms:
            factors = {i: model.H_MPO.sites[i].get_op(name).to_ndarray() for name, i in term}
            product = np.array([[1.]])
            for i, d in enumerate(dimensions):
                product = np.kron(product, factors.get(i, np.eye(d)))
            reconstructed += coefficient*product
        np.testing.assert_allclose(reconstructed, full, atol=2e-12, rtol=0)
        np.testing.assert_allclose(native_matrix(model), full, atol=2e-12, rtol=0)
        if charges is None:
            rows = np.arange(len(full))
        else:
            _, rows = hamiltonian.Hamiltonian(physical).sector(charges, target, moduli=moduli)
        _, vectors = eigh(full[np.ix_(rows, rows)])
        rng = np.random.default_rng(759)
        random = rng.normal(size=len(rows))+1j*rng.normal(size=len(rows))
        random /= np.linalg.norm(random)
        for column in (vectors[:, 0], vectors[:, 0]+1e-7*vectors[:, -1], 2.3*random):
            ray = np.zeros(len(full), dtype=np.complex128)
            ray[rows] = column
            state = native_ray(ray, model.H_MPO.sites, [] if target is None else target)
            original = signature(state)
            events = []
            result = mps_moments.variance(state, model.H_MPO, terms, observer=events.append)
            normalized = ray/np.linalg.norm(ray)
            energy = np.vdot(normalized, full @ normalized)
            residual = full @ normalized - energy.real*normalized
            expected = np.vdot(residual, residual)
            self.assertLess(abs(result['energy']-energy), 2e-11)
            self.assertLess(abs(result['variance']-expected), 2e-11)
            centered = model.H_MPO + MPOGraph.from_term_list(
                TermList([[('Id', 0)]], [-energy.real]), model.H_MPO.sites, 'finite',
                unit_cell_width=model.H_MPO.unit_cell_width).build_MPO()
            self.assertLess(abs(result['variance']-centered.variance(state, exp_val=0)), 2e-11)
            self.assertEqual(signature(state), original)
            returned = [e for e in events if e['phase'] == 'variance_term_return']
            self.assertEqual([e['completed'] for e in returned], list(range(1, len(terms.terms)+2)))
            self.assertEqual(result['observer_failures'], 0)
            json.dumps(events)  # Progress remains consumable by ordinary scripts.
        return model, terms, state, result

    def test_local_spaces_real_complex_and_conserved(self):
        for family, length, options in (
            ('spinless_fermion', 5, {}), ('spinful_fermion', 3, {}),
            ('hardcore_boson', 5, {}), ('boson', 3, {'cutoff': 2}),
            ('spin_half', 5, {}), ('spin_one', 3, {}),
            ('spin_three_half', 3, {}), ('spin', 2, {'twice_spin': 5})):
            for complex_ in (False, True):
                document = chain(family, length, **options)
                document['instance']['periodic'] = [True]
                if complex_:
                    document['terms'][0]['coefficient'] = {'complex': [-1, {'rational': [1, 7]}]}
                dimensions = ProductBasis.from_model(interpret(document)).dimensions
                for conserved in (False, True):
                    with self.subTest(family=family, complex=complex_, conserved=conserved):
                        charges = [list(range(d)) for d in dimensions] if conserved else None
                        target = [sum(d-1 for d in dimensions)//2] if conserved else None
                        self.receive(document, charges=charges, target=target)

    def test_mixed_charge_spin_factors_and_constant_zero(self):
        for strength in (0, 1):
            document = chain('spin_half', 4)
            document['terms'] = [dict(id=op, domain='bonds', coefficient=strength,
                operators=[['q', op, 'a'], ['q', op, 'b']]) for op in ('x', 'y', 'z')]
            for offset in (0, 3):
                with self.subTest(strength=strength, offset=offset):
                    variant = deepcopy(document)
                    variant['terms'].append(dict(id='constant', domain='sites',
                                                coefficient=offset, operators=[]))
                    self.receive(variant, [[0, 1]]*4, target=[2])

    def test_pairing_parity_and_two_charges(self):
        document = chain('spinless_fermion', 5)
        document['instance']['periodic'] = [True]
        document['terms'].append(dict(id='pair', domain='bonds', hc=True,
            coefficient={'complex': [{'rational': [1, 3]}, {'rational': [1, 7]}]},
            operators=[['q', 'ad', 'a'], ['q', 'ad', 'b']]))
        self.receive(document, [[0, 1]]*5, moduli=[2], target=[0])
        document = chain('spinful_fermion', 3)
        document['terms'].append(dict(id='down', domain='bonds', hc=True,
            coefficient={'complex': [-1, {'rational': [1, 7]}]},
            operators=[['q', 'dd', 'a'], ['q', 'd', 'b']]))
        self.receive(document, [[[0, 0], [1, 0], [0, 1], [1, 1]]]*3, target=[1, 1])

    def test_retained_state_and_failed_observer(self):
        document = chain('spin_half', 4)
        model, terms, state, expected = self.receive(document)
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)/'state.h5'
            basis = ProductBasis.from_model(interpret(document))
            mps.save(path, state, basis)
            original = path.read_bytes()
            loaded, _ = mps.load(path)
            def failed_observer(event):
                raise RuntimeError('Observation unavailable')
            actual = mps_moments.variance(loaded, model.H_MPO, terms, observer=failed_observer)
            self.assertLess(abs(actual['variance']-expected['variance']), 2e-11)
            self.assertGreater(actual['observer_failures'], 0)
            self.assertEqual(path.read_bytes(), original)

    def test_invalid_terms_and_unsupported_mpo(self):
        model, terms = hamiltonian.mpo(interpret(chain('hardcore_boson', 3)), return_terms=True)
        state = MPS.from_product_state(model.H_MPO.sites, ['0', '1', '0'], dtype=np.float64,
                                      unit_cell_width=1)
        for term in ([('Id', 3)], [('Id', 1), ('Id', 0)], [('Id', 1), ('Id', 1)]):
            with self.subTest(term=term), self.assertRaisesRegex(ValueError, 'ordered, distinct'):
                mps_moments.variance(state, model.H_MPO, TermList([term]))
        model.H_MPO.explicit_plus_hc = True
        with self.assertRaisesRegex(ValueError, 'complete physical MPO'):
            mps_moments.variance(state, model.H_MPO, terms)

    def test_real_tensors_and_non_double_input(self):
        model, terms = hamiltonian.mpo(interpret(chain('hardcore_boson', 4)), return_terms=True)
        full = native_matrix(model)
        _, columns = eigh(full)
        ray = np.asarray(columns[:, 0]+.1*columns[:, -1], dtype=np.float64)
        state = native_ray(ray, model.H_MPO.sites, [])
        self.assertEqual(state.dtype, np.dtype(np.float64))
        result = mps_moments.variance(state, model.H_MPO, terms)
        ray /= np.linalg.norm(ray)
        residual = full @ ray - result['energy'].real*ray
        self.assertLess(abs(result['variance']-np.vdot(residual, residual)), 2e-11)
        with self.assertRaisesRegex(ValueError, 'requires float64'):
            mps_moments.variance(state, model.H_MPO,
                TermList(terms.terms, np.asarray(terms.strength, dtype=np.float32)))


if __name__ == '__main__':
    unittest.main()
