"""Actual state retention/measurement controls, with no solver-result fixtures."""

from dataclasses import replace
import itertools
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from autotqft.numerical.basis import ProductBasis, reorder_factors
from autotqft.numerical import vectors, mps


class IndexOnly:
    """An integer coordinate without ordering or numeric-conversion methods."""
    def __init__(self, value):
        self.value = value

    def __index__(self):
        return self.value


def basis_for(dimensions, parities=None):
    return ProductBasis([((i,), 'site') for i in range(len(dimensions))],
                        [tuple(range(d)) for d in dimensions],
                        parities or [(1,)*d for d in dimensions])


def native(column, basis):
    from tenpy.linalg import np_conserved as npc
    from tenpy.networks.site import Site
    from tenpy.networks.mps import MPS
    sites = [Site(npc.LegCharge.from_trivial(d), sort_charge=False) for d in basis.dimensions]
    tensor = npc.Array.from_ndarray(column.reshape(basis.dimensions), [s.leg for s in sites],
                                   labels=[f'p{i}' for i in range(len(sites))], cutoff=0.)
    return MPS.from_full(sites, tensor, cutoff=0., unit_cell_width=1)


def dicke(sites_count, particles):
    """Analytical equal-amplitude fixed-number state, without a full ket."""
    from tenpy.networks.site import FermionSite
    from tenpy.networks.mps import MPS
    tensors = []
    for i in range(sites_count):
        left = list(range(max(0, particles-(sites_count-i)), min(i, particles)+1))
        right = list(range(max(0, particles-(sites_count-i-1)), min(i+1, particles)+1))
        tensor = np.zeros((2, len(left), len(right)), np.float64)
        for a, count in enumerate(left):
            for occupation in (0, 1):
                if count+occupation in right:
                    remaining = particles-count if occupation else sites_count-i-particles+count
                    tensor[occupation, a, right.index(count+occupation)] = math.sqrt(remaining/(sites_count-i))
        tensors.append(tensor)
    return MPS.from_Bflat([FermionSite(conserve='N') for _ in range(sites_count)],
                         tensors, bc='finite', unit_cell_width=1)


def independent_schmidt(column, basis, region):
    """Enumerate graded product coordinates independently of the production permutation."""
    region = sorted(region)
    rest = [i for i in range(len(basis.factors)) if i not in region]
    order = region+rest
    coefficients = np.zeros((math.prod(basis.dimensions[i] for i in region),
                             math.prod(basis.dimensions[i] for i in rest)), dtype=column.dtype)
    for amplitude, ket in zip(column, itertools.product(*(range(d) for d in basis.dimensions))):
        negative = sum(order.index(i) > order.index(j)
                       and basis.parities[i][ket[i]] == basis.parities[j][ket[j]] == -1
                       for i in range(len(ket)) for j in range(i+1, len(ket)))
        a = np.ravel_multi_index(tuple(ket[i] for i in region), tuple(basis.dimensions[i] for i in region))
        b = np.ravel_multi_index(tuple(ket[i] for i in rest), tuple(basis.dimensions[i] for i in rest))
        coefficients[a, b] = (-1)**negative*amplitude
    probabilities = np.linalg.svd(coefficients, compute_uv=False)**2
    positive = probabilities > 0
    return float(-np.dot(probabilities[positive], np.log(probabilities[positive])))


def spin_model(*, complex_action=False):
    """A small Hamiltonian fixture using only the public physical contract."""
    from autotqft.lattice.operators import standard_local_space
    doc = {'format': 'lattice-model@v2', 'id': 'state-coordinate-control',
           'units': {'energy': 'E0', 'length': 'a'},
           'lattice': {'vectors': [[1]], 'basis': [{'id': 's', 'position': [0]}]},
           'local_spaces': {'Q': standard_local_space('spin_half')}, 'assignment': {'s': 'Q'},
           'domains': {}, 'terms': [], 'reference_order': {'axes': [0], 'basis': ['s']},
           'instance': {'shape': [4], 'periodic': [True], 'parameters': {}}}
    def term(coefficient, operators):
        key = str(len(doc['terms']))
        members = {str(k): {'basis': 's', 'cell': [site]} for k, (site, _) in enumerate(operators)}
        doc['domains'][key] = {'members': list(members), 'records': [{'id': 'r', 'members': members}]}
        doc['terms'].append({'id': key, 'domain': key, 'coefficient': coefficient,
                             'operators': [['Q', op, str(k)] for k, (_, op) in enumerate(operators)]})
    for i in range(4):
        for op, denominator in [('x', 5), ('z', 13)]+([('y', 17)] if complex_action else []):
            term({'rational': [i+1, denominator]}, [(i, op)])
        term({'rational': [3, 7]}, [(i, 'z'), ((i+1) % 4, 'z')])
    return doc


class StateOperations(unittest.TestCase):
    def test_native_observables_on_retained_physical_sites(self):
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.mps import MPS
        from autotqft.lattice import interpret
        from autotqft.numerical import hamiltonian
        from autotqft.numerical.hamiltonian_test import chain

        rng = np.random.default_rng(486)
        for family, options, conserved, probe in (
            ('spin_half', {}, False, 'y'),
            ('spin_one', {}, True, 'z'),
            ('boson', {'cutoff': 2}, True, 'n'),
            ('hardcore_boson', {}, True, 'n'),
            ('spinless_fermion', {}, True, 'n')):
            with self.subTest(family=family):
                physical = interpret(chain(family, 4, **options))
                basis = ProductBasis.from_model(physical)
                charges = [list(range(d)) for d in basis.dimensions] if conserved else None
                native_model = hamiltonian.mpo(physical, charges=charges)
                sites = native_model.H_MPO.sites
                digits = np.array(list(itertools.product(*(range(d) for d in basis.dimensions))))
                target = sum(d-1 for d in basis.dimensions)//2
                column = rng.normal(size=basis.dimension)+1j*rng.normal(size=basis.dimension)
                if conserved:
                    column[np.sum(digits, axis=1) != target] = 0
                column /= np.linalg.norm(column)
                tensor = npc.Array.from_ndarray(column.reshape(basis.dimensions),
                    [s.leg for s in sites], labels=[f'p{i}' for i in range(4)],
                    qtotal=[target] if conserved else [], cutoff=0.)
                prepared = MPS.from_full(sites, tensor, cutoff=0., unit_cell_width=1)
                prepared.norm = 2.3
                state_path = self.root / f'{family}.h5'
                mps.save(state_path, prepared, basis)
                saved = state_path.read_bytes()
                state, retained_basis = mps.load(state_path)
                self.assertEqual(retained_basis, basis)
                before = [state.get_B(i, form=None).to_ndarray().tobytes() for i in range(4)]
                expected = []
                for i, site in enumerate(state.sites):
                    matrix = np.asarray(physical.spaces[physical.assignment[i]].matrix(probe),
                                        dtype=np.complex128)
                    site.add_op('measured_local', matrix, need_JW=False, permute_dense=False)
                    full = np.ones((1, 1))
                    for j, d in enumerate(basis.dimensions):
                        full = np.kron(full, matrix if i == j else np.eye(d))
                    expected.append(np.vdot(column, full @ column))
                np.testing.assert_allclose(state.expectation_value('measured_local'), expected,
                                           rtol=0, atol=2e-12)
                np.testing.assert_allclose(state.expectation_value(
                    [s.get_op('measured_local') for s in state.sites]), expected, rtol=0, atol=2e-12)
                if family == 'spinless_fermion':
                    local = physical.spaces['q']
                    annihilation = np.asarray(local.matrix('a'), dtype=np.complex128)
                    full_operators = []
                    for i, site in enumerate(state.sites):
                        site.add_op('annihilate', annihilation, need_JW=True, permute_dense=False)
                        site.add_op('create', annihilation.conj().T, need_JW=True, permute_dense=False)
                        full = np.ones((1, 1))
                        for j, parity in enumerate(basis.parities):
                            full = np.kron(full, np.diag(parity) if j < i else
                                           annihilation if j == i else np.eye(2))
                        full_operators.append(full)
                    expected = [[np.vdot(a @ column, b @ column) for b in full_operators]
                                for a in full_operators]
                    np.testing.assert_allclose(state.correlation_function('create', 'annihilate'),
                                               expected, rtol=0, atol=2e-12)
                self.assertEqual(state.norm, 2.3)
                self.assertEqual(before, [state.get_B(i, form=None).to_ndarray().tobytes()
                                          for i in range(4)])
                self.assertEqual(state_path.read_bytes(), saved)

    def test_numpy_spatial_coordinates_reach_physical_entropy(self):
        from autotqft.lattice.geometry import Geometry
        for cell_vectors in ([[1, 0], [0, 1]], [[2, 0], [1, 2]]):
            geometry = Geometry({'vectors': cell_vectors, 'basis': [
                {'id': 'a', 'position': [0, 0]}, {'id': 'b', 'position': [0.5, 0.5]}]},
                {'shape': [2, 2], 'periodic': [True, True]})
            basis = ProductBasis(geometry.factors, [(0, 1)]*8, [(1, 1)]*8)
            rng = np.random.default_rng(187)
            column = rng.normal(size=256)+1j*rng.normal(size=256)
            column /= np.linalg.norm(column)
            band = geometry.torus_band(tuple(np.asarray([1, -1], dtype=np.int64)))
            factors = []
            for i in band['factor_indices']:
                cell, site = geometry.factors[i]
                # A full-period translation is the same physical factor, with
                # exact winding retained by the spatial owner.
                lifted = tuple(np.asarray(cell, dtype=np.int64)+[2, -2])
                member = geometry.member(lifted, site)
                self.assertEqual(member['winding'], (1, -1))
                factors.append(member['factor'])
            region = basis.indices(factors)
            measured = vectors.entropy(column[:, None], basis, region=region)
            expected = independent_schmidt(column, basis, region)
            self.assertAlmostEqual(measured['states'][0]['entropy_nats'], expected, places=12)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def test_index_protocol_entropy_metadata_matches_graded_physical_cut(self):
        import json
        basis = basis_for([2]*4, [(1, -1)]*4)
        support = np.array([3, 5, 6, 9, 10, 12])
        amplitudes = np.arange(1., 7.)+1j*np.arange(6.)
        amplitudes /= np.linalg.norm(amplitudes)
        full = np.zeros(16, np.complex128); full[support] = amplitudes
        expected = independent_schmidt(full, basis, [0, 2])
        for indices, columns in ((None, full[:, None]), (support, amplitudes[:, None])):
            for region in ([IndexOnly(2), IndexOnly(0)], np.array([2, 0], np.uint64),
                           (IndexOnly(i) for i in (2, 0))):
                with self.subTest(reduced=indices is not None, region=repr(region)):
                    result = vectors.entropy(columns, basis, indices=indices, region=region)
                    self.assertEqual(json.loads(json.dumps(result))['region'], [0, 2])
                    self.assertTrue(all(type(i) is int for i in result['region']))
                    self.assertAlmostEqual(result['states'][0]['entropy_nats'], expected, places=12)
        result = mps.entropy(native(full, basis), basis, region=[IndexOnly(2), IndexOnly(0)])
        self.assertEqual(result['region'], [0, 2])
        self.assertAlmostEqual(result['entropy_nats'], expected, places=11)

    def test_numpy_integer_regions_match_independent_graded_entropy(self):
        from autotqft.numerical import mps_memory
        basis = basis_for([2]*4, [(1, -1)]*4)
        rng = np.random.default_rng(366)
        column = rng.normal(size=16)+1j*rng.normal(size=16)
        column[[i for i in range(16) if i.bit_count() != 2]] = 0
        column /= np.linalg.norm(column)
        state = native(column, basis)
        expected = independent_schmidt(column, basis, [0, 2])
        expected_cost = mps_memory.entropy_requirements(state, basis, region=[0, 2], method='swap')
        for region in (np.flatnonzero([True, False, True, False]),
                       np.array([2, 0], dtype=np.uint64),
                       [np.int32(2), np.int64(0)]):
            with self.subTest(region=repr(region)):
                self.assertEqual(basis.partition(region), ((0, 2), (1, 3)))
                self.assertTrue(all(type(i) is int for i in basis.partition(region)[0]))
                self.assertEqual(mps_memory.entropy_requirements(state, basis, region=region, method='swap'),
                                 expected_cost)
                self.assertAlmostEqual(vectors.entropy(column[:, None], basis, region=region)
                                       ['states'][0]['entropy_nats'], expected, places=12)
                self.assertAlmostEqual(mps.entropy(state, basis, region=region)
                                       ['entropy_nats'], expected, places=11)
                prepared, changed, _ = mps.prepare_cut(state, basis, region=region,
                    trunc_params={'chi_max': None, 'svd_min': None, 'trunc_cut': None})
                self.assertEqual(changed.factors[:2], (basis.factors[0], basis.factors[2]))
                self.assertAlmostEqual(mps.entropy(prepared, changed, region=[0, 1])
                                       ['entropy_nats'], expected, places=11)

    def test_numpy_integer_permutations_preserve_tensor_order_and_fermionic_sign(self):
        from autotqft.numerical import mps_memory
        basis = basis_for([2]*4, [(1, -1)]*4)
        rng = np.random.default_rng(367)
        column = rng.normal(size=16)+1j*rng.normal(size=16)
        column /= np.linalg.norm(column)
        state = native(column, basis)
        order = [2, 1, 0, 3]
        expected_cost = mps_memory.reorder_requirements(state, order)
        expected = np.zeros_like(column)
        for i, ket in enumerate(itertools.product(range(2), repeat=4)):
            exchanges = sum(order[a] > order[b] and ket[order[a]] and ket[order[b]]
                            for a in range(4) for b in range(a+1, 4))
            index = np.ravel_multi_index(tuple(ket[j] for j in order), (2,)*4)
            expected[index] = (-1)**exchanges*column[i]
        for supplied in (np.asarray(order, dtype=np.int64),
                         np.asarray(order, dtype=np.uint32), list(map(np.int32, order))):
            with self.subTest(order=repr(supplied)):
                self.assertEqual(mps_memory.reorder_requirements(state, supplied), expected_cost)
                np.testing.assert_allclose(reorder_factors(column[:, None], basis.dimensions,
                                           basis.parities, supplied)[:, 0], expected, atol=1e-14)
                active, same, _ = vectors.permute(column[:, None], basis, supplied)
                self.assertEqual(same, basis)
                np.testing.assert_allclose(active[:, 0], expected, atol=1e-14)
                passive, changed, _ = mps.reorder(state, basis, supplied,
                    trunc_params={'chi_max': None, 'svd_min': None, 'trunc_cut': None})
                self.assertEqual(changed.factors, tuple(basis.factors[i] for i in order))
                active, same, _ = mps.permute(state, basis, supplied,
                    trunc_params={'chi_max': None, 'svd_min': None, 'trunc_cut': None})
                self.assertEqual(same, basis)
                for result in (passive, active):
                    np.testing.assert_allclose(result.get_theta(0, 4).to_ndarray().reshape(-1),
                                               expected, atol=1e-12, rtol=0)

    def test_integer_selection_acceptance_does_not_coerce_invalid_inputs(self):
        from autotqft.numerical import mps_memory
        basis = basis_for([2]*4)
        column = np.zeros((16, 1)); column[0, 0] = 1.
        state = native(column[:, 0], basis)
        for bad in (False, np.bool_(False), 0., np.float64(0), '0', -1, 4):
            with self.subTest(bad=repr(bad)):
                for measure in (lambda: vectors.entropy(column, basis, region=[bad]),
                                lambda: mps.entropy(state, basis, region=[bad]),
                                lambda: mps_memory.entropy_requirements(state, basis, region=[bad], method='swap'),
                                lambda: mps_memory.reorder_requirements(state, [bad, 1, 2, 3]),
                                lambda: vectors.permute(column, basis, [bad, 1, 2, 3]),
                                lambda: mps.reorder(state, basis, [bad, 1, 2, 3]),
                                lambda: mps.permute(state, basis, [bad, 1, 2, 3])):
                    with self.assertRaises(ValueError):
                        measure()
        for bad in ([], np.array([0, 0]), np.arange(4)):
            with self.assertRaises(ValueError):
                basis.partition(bad)

    def test_physical_factor_lookup_follows_current_order_and_json_coordinates(self):
        factors = [((x, y), name) for y in range(2) for x in range(3) for name in ('a', 'b')]
        basis = ProductBasis(factors, [(0, 1)]*12, [(1, -1)]*12)
        # Names distinguish co-located degrees of freedom. A region is a
        # physical factor set, not the integers used in one tensor ordering.
        physical = [([2, 1], 'b'), ([0, 0], 'a'), ([2, 1], 'a')]
        self.assertEqual(basis.indices(physical), (11, 0, 10))
        order = (11, 10, 1, 0, 2, 3, 4, 5, 6, 7, 8, 9)
        changed = ProductBasis([factors[i] for i in order], [(0, 1)]*12, [(1, -1)]*12)
        self.assertEqual(changed.indices(physical), (0, 3, 1))
        self.assertEqual(changed.indices([]), ())
        with self.assertRaises(KeyError):
            changed.indices([((9, 0), 'a')])
        with self.assertRaises(KeyError):
            changed.indices([((0, 0), 'missing')])

    def test_analytical_vectors_survive_relocation_and_measure_without_a_solve(self):
        basis = basis_for([2]*4)
        for dtype in (np.float64, np.complex128):
            with self.subTest(dtype=dtype):
                columns = np.zeros((16, 2), dtype=dtype)
                columns[[0, 15], 0] = 1/math.sqrt(2)
                columns[0, 1] = 1  # Nonorthogonal to the first column, still a valid pure state.
                producer = self.root/np.dtype(dtype).name
                producer.mkdir()
                path = producer/'state.npz'
                vectors.save(path, columns, basis)
                target = self.root/(np.dtype(dtype).name+'.npz')
                path.rename(target)
                producer.rmdir()
                saved, coordinates, indices = vectors.load(target)
                self.assertEqual(saved.dtype, dtype)
                self.assertEqual(coordinates, basis)
                np.testing.assert_array_equal(saved, columns)
                measured = vectors.entropy(saved, coordinates, region=[2, 0])
                np.testing.assert_allclose([r['entropy_nats'] for r in measured['states']],
                                           [math.log(2), 0], atol=1e-13, rtol=0)

    def test_analytical_mps_survives_relocation_and_measure_without_a_solve(self):
        basis = basis_for([2]*4)
        for dtype in (np.float64, np.complex128):
            with self.subTest(dtype=dtype):
                column = np.zeros(16, dtype=dtype)
                column[[0, 15]] = 1/math.sqrt(2)
                state = native(column, basis)
                producer = self.root/np.dtype(dtype).name
                producer.mkdir()
                path = producer/'state.h5'
                mps.save(path, state, basis)
                target = self.root/(np.dtype(dtype).name+'.h5')
                path.rename(target)
                producer.rmdir()
                saved, coordinates = mps.load(target)
                original = saved.copy()
                measured = mps.entropy(saved, coordinates, region=[2, 0])
                self.assertAlmostEqual(measured['entropy_nats'], math.log(2), places=12)
                self.assertEqual(coordinates, basis)
                self.assertEqual(saved.dtype, dtype)
                self.assertAlmostEqual(abs(saved.overlap(original)), 1., places=12)
                for i in range(state.L):
                    np.testing.assert_array_equal(saved.get_B(i, form=None).to_ndarray(),
                                                  original.get_B(i, form=None).to_ndarray())

    def test_native_file_reads_only_the_state_and_explicit_coordinates(self):
        import h5py
        from tenpy.tools import hdf5_io
        basis = basis_for([2]*4)
        column = np.zeros(16, np.float64); column[[0, 15]] = 1/math.sqrt(2)
        path = self.root/'native.h5'
        with h5py.File(path, 'x') as h:
            hdf5_io.save_to_hdf5(h, {'state': native(column, basis),
                                    'energy': 'not measured', 'diagnostics': 'not a solve report'})
        with self.assertRaisesRegex(ValueError, 'physical basis'):
            mps.load(path)
        state, coordinates = mps.load(path, basis=basis)
        self.assertAlmostEqual(mps.entropy(state, coordinates, region=[0])['entropy_nats'], math.log(2))
        # Next retention does not import unrelated solve fields or need a producer.
        next_path = self.root/'retained.h5'
        mps.save(next_path, state, coordinates)
        path.unlink()
        saved, coordinates = mps.load(next_path)
        self.assertAlmostEqual(mps.entropy(saved, coordinates, region=[1, 3])['entropy_nats'], math.log(2))

    def test_native_payload_counts_operators_without_copying_shared_sites(self):
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.site import Site
        from tenpy.networks.mps import MPS
        # Operator storage dominates this low-bond, large-local-space state.
        site = Site(npc.LegCharge.from_trivial(128), X=2*np.eye(128, dtype=np.float64))
        state = MPS.from_product_state([site]*3, [0]*3, bc='finite', unit_cell_width=1)
        path = self.root/'large-site.h5'
        mps.save(path, state, basis_for([128]*3))
        # Id/JW alias one native operator; both boundary Schmidt arrays alias.
        expected = 8*(2*128**2 + 3*128 + 3)
        with patch.object(npc.Array, 'sparse_stats', side_effect=AssertionError('payload scan')), \
             patch.object(npc.Array, 'to_ndarray', side_effect=AssertionError('dense conversion')), \
             patch.object(MPS, 'canonical_form', side_effect=AssertionError('gauge conversion')):
            self.assertEqual(mps.storage_bytes(state), expected)
        # Serialization also stores small floating metadata, without duplicating
        # the shared sites or reading the numeric arrays for this observation.
        import h5py
        with patch.object(h5py.Dataset, '__getitem__', side_effect=AssertionError('array read')):
            retained = mps.stored_tensor_bytes(path)
        self.assertGreaterEqual(retained, expected)
        self.assertLess(retained, 2*expected)

    def test_retained_payload_counts_native_charge_blocks_not_dense_shapes(self):
        import h5py
        state = dicke(16, 8)
        path = self.root/'charged.h5'
        mps.save(path, state, basis_for([2]*16, [(1, -1)]*16))
        dense_tensors = 8*sum(math.prod(state.get_B(i, form=None).shape) for i in range(state.L))
        self.assertLess(mps.storage_bytes(state), dense_tensors)
        self.assertLess(mps.stored_tensor_bytes(path), dense_tensors)
        # An unrelated result or array in the file is not part of this state.
        before = mps.stored_tensor_bytes(path)
        with h5py.File(path, 'a') as handle:
            handle.create_dataset('unrelated', shape=(100000,), dtype=np.complex128)
        self.assertEqual(mps.stored_tensor_bytes(path), before)

    def test_seven_local_spaces_and_graded_cuts_against_independent_coordinates(self):
        families = [('spinless', 2, (1, -1)), ('spinful', 4, (1, -1, -1, 1)),
                    ('hardcore_boson', 2, (1, 1)), ('finite_boson', 4, (1,)*4),
                    ('spin_half', 2, (1, 1)), ('spin_one', 3, (1,)*3),
                    ('spin_three_half', 4, (1,)*4)]
        rng = np.random.default_rng(128)
        for family, d, signs in families:
            basis = basis_for([d]*4, [signs]*4)
            column = rng.normal(size=basis.dimension)+1j*rng.normal(size=basis.dimension)
            for i, ket in enumerate(itertools.product(range(d), repeat=4)):
                if math.prod(signs[k] for k in ket) == -1:
                    column[i] = 0
            column /= np.linalg.norm(column)
            state = native(column, basis)
            for region in ([0], [0, 2], [1, 3]):
                with self.subTest(family=family, region=region):
                    expected = independent_schmidt(column, basis, region)
                    self.assertAlmostEqual(vectors.entropy(column[:, None], basis, region=region)
                                           ['states'][0]['entropy_nats'], expected, places=12)
                    self.assertAlmostEqual(mps.entropy(state, basis, region=region)['entropy_nats'], expected, places=11)

    def test_parity_mixed_is_a_pure_ray_with_schmidt_values_and_parity_evidence(self):
        basis = basis_for([2]*4, [(1, -1)]*4)
        column = np.zeros(16, np.float64); column[[0, 8]] = 1/math.sqrt(2)
        state = native(column, basis)
        for measured in (vectors.entropy(column[:, None], basis, region=[0])['states'][0],
                         mps.entropy(state, basis, region=[0])):
            self.assertAlmostEqual(measured['entropy_nats'], 0.)
            self.assertNotIn('parity', measured)
        for measured in (vectors.parity(column[:, None], basis)[0], mps.parity(state, basis)):
            self.assertAlmostEqual(measured['even_weight'], .5)
            self.assertAlmostEqual(measured['odd_weight'], .5)

    def test_graded_identity_and_bosonic_prefix_need_no_amplitude_copy_or_parity_scan(self):
        column = np.zeros((2**16, 1), np.float64)
        column[[0, -1], 0] = 1/math.sqrt(2)
        for graded in (False, True):
            basis = basis_for([2]*16, [(1, -1) if graded else (1, 1)]*16)
            same = reorder_factors(column, basis.dimensions, basis.parities, tuple(range(16)))
            self.assertTrue(np.shares_memory(same, column))
            np.testing.assert_array_equal(same, column)
            with patch.object(vectors.product_indices, 'digits', side_effect=AssertionError('no parity diagnostic')):
                measured = vectors.entropy(column, basis, region=[0])
            self.assertAlmostEqual(measured['states'][0]['entropy_nats'], math.log(2), places=12)

    def test_generic_native_prefix_reads_its_schmidt_values_without_global_diagnostics(self):
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.mps import MPS
        basis = basis_for([2]*4, [(1, -1)]*4)
        column = np.zeros(16); column[[0, 7]] = 1/math.sqrt(2)
        state = native(column, basis)  # No conserved charge-to-parity metadata.
        with patch.object(MPS, 'test_sanity', side_effect=AssertionError('no repeated full validation')), \
             patch.object(npc.Array, 'to_ndarray', side_effect=AssertionError('no whole-state parity')), \
             patch.object(mps, 'parity', side_effect=AssertionError('independent measurement')):
            measured = mps.entropy(state, basis, region=[0, 1])
        self.assertAlmostEqual(measured['entropy_nats'], math.log(2), places=12)
        self.assertAlmostEqual(mps.parity(state, basis)['odd_weight'], .5)

    def test_mps_storage_checks_payloads_and_measurements_check_consumed_schmidt_data(self):
        import h5py
        from tenpy.tools import hdf5_io
        basis = basis_for([2]*4)
        column = np.zeros(16); column[0] = 1.
        for single in (False, True):
            state = native(column, basis)
            if single:
                state._B[1] = state._B[1].astype(np.float32)
            else:
                state._B[1]._data[0].flat[0] = np.nan
            with self.subTest(single=single):
                with self.assertRaises(ValueError):
                    mps.save(self.root/'rejected.h5', state, basis)
                path = self.root/f'foreign-{single}.h5'
                with h5py.File(path, 'x') as stream:
                    hdf5_io.save_to_hdf5(stream, {'state': state})
                with self.assertRaises(ValueError):
                    mps.load(path, basis=basis)
        for value in (np.nan, np.inf):
            state = native(column, basis)
            state._S[1][0] = value
            with self.assertRaises(ValueError):
                mps.entropy(state, basis, region=[0])

    def test_entropy_validity_settings_do_not_change_parity_or_graded_cut(self):
        basis = basis_for([2]*4, [(1, -1)]*4)
        even = np.array([sum(ket) % 2 == 0 for ket in itertools.product(range(2), repeat=4)])
        rng = np.random.default_rng(71)
        parts = []
        for support in (even, ~even):
            column = rng.normal(size=16)+1j*rng.normal(size=16)
            column[~support] = 0.
            parts.append(column/np.linalg.norm(column))
        region = [1, 2, 3]
        for minority in (.05, .0005, 5e-9):
            column = math.sqrt(1-minority**2)*parts[0]+minority*parts[1]
            state = native(column, basis)
            expected = independent_schmidt(column, basis, region)
            for measured in (vectors.parity(column[:, None], basis)[0], mps.parity(state, basis)):
                self.assertAlmostEqual(measured['minority_amplitude'], minority, delta=2e-15)
            for normalization, canonical in ((1e-8, 1e-8), (.001, 1e-8), (.1, 1e-8), (1e-8, .1)):
                tensor = mps.entropy(state, basis, region=region,
                                     canonical_tolerance=canonical)
                self.assertEqual(tensor['rearrangement']['factor_order'][:tensor['bond']], region)
                for indices in (None, np.arange(16)):
                    vector = vectors.entropy(column[:, None], basis, indices=indices, region=region,
                                             normalization_tolerance=normalization)['states'][0]
                    for measured in (vector, tensor):
                        self.assertAlmostEqual(measured['entropy_nats'], expected, places=12)
                        self.assertNotIn('parity', measured)

    def test_overall_scale_does_not_control_entropy_or_canonical_accuracy(self):
        basis = basis_for([2]*4)
        rng = np.random.default_rng(18)
        column = rng.normal(size=16); column /= np.linalg.norm(column)
        state = native(column, basis)
        for scale in (math.sqrt(1+5e-5), 2., 1e-200, 1e200):
            state.norm = scale
            for region in ([0, 1], [1, 2], [1, 3]):
                for method in (None, 'segment', 'segment2', 'swap'):
                    measured = mps.entropy(state, basis, region=region, method=method)
                    self.assertAlmostEqual(measured['entropy_nats'], independent_schmidt(column, basis, region), places=12)
                    self.assertEqual(state.norm, scale)
        self.assertGreater(measured['rearrangement']['canonical_norm_defect'], 1e-20)
        with self.assertRaisesRegex(FloatingPointError, 'canonical'):
            mps.entropy(state, basis, region=[1, 3], method='swap', canonical_tolerance=1e-20)

    def test_native_regions_match_explicit_partial_trace_without_reordering(self):
        from tenpy.networks.mps import MPS
        rng = np.random.default_rng(76192)
        for dimensions in ([2]*6, [3, 2, 3, 2, 3]):
            basis = basis_for(dimensions)
            for complex_state in (False, True):
                column = rng.normal(size=basis.dimension)
                if complex_state:
                    column = column+1j*rng.normal(size=basis.dimension)
                column /= np.linalg.norm(column)
                state = native(column, basis)
                tensors = [b.to_ndarray().copy() for b in state._B]
                with patch.object(MPS, 'swap_sites', side_effect=AssertionError('direct partial trace')), \
                     patch.object(MPS, 'canonical_form', side_effect=AssertionError('reuse prepared state')), \
                     patch.object(MPS, 'copy', side_effect=AssertionError('read-only native contraction')):
                    for region in ([0, 1], [1, 2, 3], [0, 2], [1, 3], [0, 2, 4]):
                        rest = [i for i in range(state.L) if i not in region]
                        matrix = column.reshape(dimensions).transpose(region+rest).reshape(
                            math.prod(dimensions[i] for i in region), -1)
                        probabilities = np.linalg.eigvalsh(matrix @ matrix.conj().T)
                        probabilities = probabilities[probabilities > 1e-14]
                        for n in (1, 2, math.inf):
                            expected = (-float(probabilities @ np.log(probabilities)) if n == 1 else
                                -math.log(max(probabilities)) if n == math.inf else
                                -math.log(float(probabilities@probabilities)))
                            for method in (None, 'segment', 'segment2'):
                                measured = mps.entropy(state, basis, region=region, n=n, method=method)
                                self.assertAlmostEqual(measured['entropy_nats'], expected, places=11)
                                self.assertNotIn('rearrangement', measured)
                                self.assertNotIn('schmidt_probabilities', measured)
                for old, tensor in zip(tensors, state._B):
                    np.testing.assert_array_equal(old, tensor.to_ndarray())

    def test_disconnected_fermion_trace_keeps_the_mode_subsystem(self):
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.site import FermionSite
        from tenpy.networks.mps import MPS
        basis = basis_for([2]*4, [(1, -1)]*4)
        sites = [FermionSite(conserve='N') for _ in range(4)]
        column = np.zeros(16); column[[12, 9, 6, 3]] = .5
        tensor = npc.Array.from_ndarray(column.reshape([2]*4), [s.leg for s in sites],
                                       labels=[f'p{i}' for i in range(4)], cutoff=0.)
        state = MPS.from_full(sites, tensor, cutoff=0., unit_cell_width=4)
        # The ordinary tensor trace has a different spectrum even at fixed N.
        self.assertAlmostEqual(state.entanglement_entropy_segment([0, 2], first_site=[0])[0], 0., places=12)
        measured = mps.entropy(state, basis, region=[0, 2])
        self.assertEqual(measured['method'], 'swap')
        self.assertAlmostEqual(measured['entropy_nats'], math.log(2), places=12)
        self.assertAlmostEqual(measured['entropy_nats'], independent_schmidt(column, basis, [0, 2]), places=12)
        for method in ('segment', 'segment2'):
            with self.assertRaisesRegex(ValueError, 'fermionic cut'):
                mps.entropy(state, basis, region=[0, 2], method=method)
        # The continuous interval can use charge-aware native contractions.
        with patch.object(MPS, 'swap_sites', side_effect=AssertionError('continuous native region')), \
             patch.object(npc.Array, 'to_ndarray', side_effect=AssertionError('preserve native charge blocks')):
            for method in ('segment', 'segment2'):
                measured = mps.entropy(state, basis, region=[1, 2], method=method)
                self.assertAlmostEqual(measured['entropy_nats'], independent_schmidt(column, basis, [1, 2]), places=12)

    def test_long_native_regions_use_physical_or_boundary_contractions(self):
        from tenpy.networks.mps import MPS
        state = dicke(64, 32)
        state.canonical_form()
        basis = basis_for([2]*64, [(1, -1)]*64)
        with patch.object(MPS, 'swap_sites', side_effect=AssertionError('native region')), \
             patch.object(MPS, 'copy', side_effect=AssertionError('read-only region')):
            for region, method in (([31, 32], 'segment'), (list(range(24, 40)), 'segment2'),
                                   (list(range(20, 44)), 'segment2')):
                count = len(region)
                probabilities = np.array([math.comb(count, q)*math.comb(64-count, 32-q)/math.comb(64, 32)
                                          for q in range(count+1)], np.float64)
                other = 'entanglement_entropy_segment2' if method == 'segment' else 'get_rho_segment'
                with patch.object(MPS, other, side_effect=AssertionError('do not construct the other density matrix')):
                    actual = mps.entropy(state, basis, region=region)
                self.assertEqual(actual['method'], method)
                self.assertAlmostEqual(actual['entropy_nats'], -float(probabilities @ np.log(probabilities)), places=11)

    def test_truncation_settings_belong_only_to_rearrangement(self):
        basis = basis_for([2]*4)
        column = np.zeros(16); column[[0, 15]] = 1/math.sqrt(2)
        state = native(column, basis)
        for region in ([0, 1], [1, 2], [1, 3]):
            with self.assertRaisesRegex(ValueError, 'trunc_params belongs'):
                mps.entropy(state, basis, region=region, trunc_params={'chi_max': 1})
        with self.assertRaisesRegex(ValueError, 'Schmidt cut'):
            mps.entropy(state, basis, region=[1, 2], method='bond')
        # Explicit swap requests remain independently useful and report their work.
        measured = mps.entropy(state, basis, region=[1, 3], method='swap', trunc_params={'chi_max': 1})
        self.assertEqual(measured['method'], 'swap')
        self.assertGreater(measured['rearrangement']['discarded_weight_sum'], 0.)
        self.assertAlmostEqual(measured['entropy_nats'], 0., places=12)

    def test_charge_supported_parity_keeps_the_cheap_complement(self):
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.site import FermionSite
        from tenpy.networks.mps import MPS
        basis = basis_for([2]*6, [(1, -1)]*6)
        sites = [FermionSite(conserve='N') for _ in basis.factors]
        charge = np.array([sum(ket) for ket in itertools.product(range(2), repeat=6)])
        rng = np.random.default_rng(9)
        for particles in (2, 3):
            column = rng.normal(size=64)+1j*rng.normal(size=64)
            column[charge != particles] = 0.
            column /= np.linalg.norm(column)
            tensor = npc.Array.from_ndarray(column.reshape([2]*6), [s.leg for s in sites],
                                           labels=[f'p{i}' for i in range(6)], cutoff=0.)
            state = MPS.from_full(sites, tensor, cutoff=0., unit_cell_width=1)
            for tolerance in (1e-8, .1):
                measured = mps.entropy(state, basis, region=[1, 2, 3, 4, 5], canonical_tolerance=tolerance)
                self.assertEqual(measured['method'], 'bond')
                self.assertEqual(measured['bond'], 1)
                self.assertNotIn('rearrangement', measured)
                self.assertEqual(mps.parity(state, basis)['odd_weight'], float(particles % 2))
                self.assertAlmostEqual(measured['entropy_nats'], independent_schmidt(column, basis, [1, 2, 3, 4, 5]), places=12)

    def test_long_charge_supported_cut_matches_the_hypergeometric_entropy(self):
        length, cut = 64, 24
        basis = basis_for([2]*length, [(1, -1)]*length)
        for particles in (31, 32):
            state = dicke(length, particles)
            probabilities = np.array([math.comb(cut, q)*math.comb(length-cut, particles-q)/math.comb(length, particles)
                                      for q in range(cut+1)], np.float64)
            measured = mps.entropy(state, basis, region=list(range(cut, length)))
            self.assertEqual(measured['method'], 'bond')
            self.assertEqual(measured['bond'], cut)
            self.assertNotIn('rearrangement', measured)
            self.assertEqual(mps.parity(state, basis)['odd_weight'], float(particles % 2))
            self.assertAlmostEqual(measured['entropy_nats'], -float(probabilities @ np.log(probabilities)), places=12)

    def test_generic_native_charges_keep_cheap_complement_without_parity_scan(self):
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.site import Site
        from tenpy.networks.mps import MPS
        basis = basis_for([2]*12, [(1, -1)]*12)
        state = dicke(12, 5)
        # Generic native sites can carry the exact N legs without the optional
        # parity map or JW operator. The separate basis owns physical grading.
        state.sites = [Site(site.leg, sort_charge=False) for site in state.sites]
        before = [dict(site.__dict__) for site in state.sites]
        with patch.object(mps, 'parity', side_effect=AssertionError('no amplitude diagnostic')), \
             patch.object(npc.Array, 'to_ndarray', side_effect=AssertionError('no amplitudes')):
            self.assertAlmostEqual(mps.entropy(state, basis, region=list(range(1, 12)))['entropy_nats'],
                                   state.entanglement_entropy(bonds=[1])[0], places=12)
            measured = mps.entropy(state, basis, region=list(range(2, 12)), method='swap',
                                   trunc_params={'chi_max': None, 'svd_min': None, 'trunc_cut': None})
            self.assertEqual(measured['rearrangement']['adjacent_swaps'], 0)
            self.assertEqual(measured['bond'], 2)
        for old, site in zip(before, state.sites):
            self.assertEqual(old.keys(), site.__dict__.keys())
        # Exact charge information and the declared grading must agree. A
        # charge with odd modulus cannot imply a nontrivial parity character.
        sites = [Site(npc.LegCharge.from_qflat(npc.ChargeInfo([3]), [[0], [1]]),
                      sort_charge=False) for _ in range(4)]
        vector = np.zeros(16); vector[[0, 7]] = 1/math.sqrt(2)
        tensor = npc.Array.from_ndarray(vector.reshape([2]*4), [s.leg for s in sites],
                                       labels=[f'p{i}' for i in range(4)], cutoff=0.)
        mixed = MPS.from_full(sites, tensor, cutoff=0., unit_cell_width=1)
        mixed_basis = basis_for([2]*4, [(1, -1)]*4)
        region = [1, 2, 3]
        measured = mps.entropy(mixed, mixed_basis, region=region)
        self.assertEqual(measured['method'], 'swap')
        self.assertEqual(measured['rearrangement']['adjacent_swaps'], 3)
        self.assertAlmostEqual(measured['entropy_nats'],
                               independent_schmidt(vector, mixed_basis, region), places=12)

    def test_canonical_charge_prefixes_do_not_copy_prepare_or_expand_native_tensors(self):
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.mps import MPS
        length, particles = 64, 31
        state = dicke(length, particles)
        basis = basis_for([2]*length, [(1, -1)]*length)
        with patch.object(MPS, 'copy', side_effect=AssertionError('unchanged bond measurement')), \
             patch.object(MPS, 'canonical_form_finite', side_effect=AssertionError('already canonical')), \
             patch.object(MPS, 'norm_test', side_effect=AssertionError('no rearrangement')), \
             patch.object(npc.Array, 'to_ndarray', side_effect=AssertionError('native charges already determine parity')):
            for cut in (8, 24, 32):
                expected = [math.comb(cut, q)*math.comb(length-cut, particles-q)/math.comb(length, particles)
                            for q in range(cut+1) if 0 <= particles-q <= length-cut]
                measured = mps.entropy(state, basis, region=list(range(cut, length)))
                self.assertEqual(mps.parity(state, basis)['odd_weight'], 1.)
                self.assertEqual(measured['method'], 'bond')
                self.assertNotIn('rearrangement', measured)
                self.assertAlmostEqual(measured['entropy_nats'],
                    -sum(p*math.log(p) for p in expected if p), places=12)

    def test_independent_native_preparation_is_reused_without_changing_source(self):
        basis = basis_for([2]*4)
        rng = np.random.default_rng(718)
        column = rng.normal(size=16); column /= np.linalg.norm(column)
        state = native(column, basis)
        # A noncanonical gauge with the same physical ray. Native metadata
        # records that preparation is needed; there is no project state flag.
        state.convert_form('B')
        state.set_B(0, 2*state.get_B(0, form=None), form=None)
        state.set_B(1, state.get_B(1, form=None)/2, form=None)
        before = [b.to_ndarray().copy() for b in state._B]
        with self.assertRaisesRegex(ValueError, 'Prepare'):
            mps.entropy(state, basis, region=[0, 1])
        prepared = state.copy()
        prepared.canonical_form()
        for region in ([0, 1], [1, 3]):
            actual = mps.entropy(prepared, basis, region=region)
            self.assertAlmostEqual(actual['entropy_nats'], independent_schmidt(column, basis, region), places=12)
        self.assertIsNone(state.form[0])
        for old, tensor in zip(before, state._B):
            np.testing.assert_array_equal(old, tensor.to_ndarray())
        self.assertAlmostEqual(mps.entropy(prepared, basis, region=[0, 1])['entropy_nats'],
                               independent_schmidt(column, basis, [0, 1]), places=12)

    def test_loading_preserves_explicit_native_norm(self):
        basis = basis_for([2]*4)
        column = np.zeros(16, np.complex128); column[[0, 15]] = [1/math.sqrt(2), 1j/math.sqrt(2)]
        state = native(column, basis)
        state.norm = 2.
        path = self.root/'nonunit.h5'
        mps.save(path, state, basis)
        original = path.read_bytes()
        loaded, coordinates = mps.load(path)
        self.assertEqual(coordinates, basis)
        self.assertAlmostEqual(loaded.norm, 2., places=13)
        np.testing.assert_allclose(loaded.norm*loaded.get_theta(0, 4).to_ndarray().reshape(-1),
                                   2*column, atol=1e-13, rtol=0)
        self.assertEqual(path.read_bytes(), original)

    def test_loading_normalizes_tensor_amplitude_before_measurement(self):
        basis = basis_for([2]*4)
        rng = np.random.default_rng(83)
        for complex_state in (False, True):
            column = rng.normal(size=16)
            if complex_state:
                column = column+1j*rng.normal(size=16)
            column /= np.linalg.norm(column)
            for scale in (1.+5e-5, 2.):
                with self.subTest(complex_state=complex_state, scale=scale):
                    state = native(column, basis)
                    # Before declaring raw tensors, absorb the constructor's
                    # mixed-form bond factors into one consistent B chain.
                    state.convert_form('B')
                    state.set_B(0, scale*state.get_B(0, form=None), form=None)
                    contracted = np.ones((1, 1), dtype=column.dtype)
                    for tensor in state._B:
                        values = tensor.transpose(['vL', 'p', 'vR']).to_ndarray()
                        contracted = np.tensordot(contracted, values, axes=(-1, 0))
                    np.testing.assert_allclose(contracted.reshape(-1), scale*column, atol=1e-12, rtol=0)
                    tensors = [b.to_ndarray().copy() for b in state._B]
                    path = self.root/f'scaled-{complex_state}-{scale}.h5'
                    mps.save(path, state, basis)
                    content = path.read_bytes()
                    loaded, coordinates = mps.load(path)
                    self.assertEqual(loaded.norm, state.norm)
                    np.testing.assert_allclose(loaded.get_theta(0, 4).to_ndarray().reshape(-1),
                                               column, atol=1e-12, rtol=0)
                    self.assertAlmostEqual(loaded.overlap(loaded).real, 1., places=12)
                    for region in ([0, 1], [1, 3]):
                        self.assertAlmostEqual(mps.entropy(loaded, coordinates, region=region)['entropy_nats'],
                                               independent_schmidt(column, basis, region), places=11)
                    self.assertEqual(path.read_bytes(), content)
                    for before, tensor in zip(tensors, state._B):
                        np.testing.assert_array_equal(before, tensor.to_ndarray())

    def test_native_parity_map_must_respect_physical_grading_and_charge_modulus(self):
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.site import Site
        from tenpy.networks.mps import MPS
        basis = basis_for([2]*3, [(1, -1)]*3)
        # Z3 charge alone cannot distinguish N=0 from N=3 parity. A supplied
        # local helper is not a total-parity proof for this conserved modulus.
        leg = npc.LegCharge.from_qflat(npc.ChargeInfo([3]), [[0], [1]])
        sites = [Site(leg, sort_charge=False, JW=np.diag([1., -1.])) for _ in range(3)]
        for site in sites:
            site.charge_to_JW_parity = np.array([1])
        column = np.zeros(8); column[[0, 7]] = 1/math.sqrt(2)
        tensor = npc.Array.from_ndarray(column.reshape([2]*3), [s.leg for s in sites],
                                       labels=['p0', 'p1', 'p2'], cutoff=0.)
        state = MPS.from_full(sites, tensor, cutoff=0., unit_cell_width=1)
        actual = mps.entropy(state, basis, region=[1, 2])
        self.assertEqual(actual['rearrangement']['factor_order'][:actual['bond']], [1, 2])
        self.assertAlmostEqual(mps.parity(state, basis)['odd_weight'], .5)
        self.assertAlmostEqual(actual['entropy_nats'], math.log(2), places=12)
        # A native fermion charge map also cannot override different supplied
        # local grading in the same tensor coordinates.
        state = dicke(6, 3)
        basis = basis_for([2]*6, [(1, -1)]*5+[(1, 1)])
        actual = mps.entropy(state, basis, region=[0])
        self.assertAlmostEqual(mps.parity(state, basis)['odd_weight'], .5)

    def test_native_swaps_reconcile_generic_sites_without_changing_source_helpers(self):
        from tenpy.networks.mps import MPS
        basis = basis_for([2, 3, 4, 2], [(1, -1), (1, 1, 1), (1, -1, -1, 1), (1, -1)])
        rng = np.random.default_rng(37)
        column = rng.normal(size=basis.dimension)+1j*rng.normal(size=basis.dimension)
        column /= np.linalg.norm(column)
        state = native(column, basis)  # Generic Site has identity JW.
        before = [site.JW.to_ndarray().copy() for site in state.sites]
        swaps, events = [], []
        original = MPS.swap_sites
        def swapping(current, i, swap_op='auto', trunc_par=None):
            swaps.append(swap_op)
            return original(current, i, swap_op=swap_op, trunc_par=trunc_par)
        with patch.object(MPS, 'swap_sites', swapping):
            actual = mps.entropy(state, basis, region=[1, 3], observer=events.append)
        self.assertTrue(swaps)
        self.assertEqual(set(swaps), {'auto'})
        self.assertAlmostEqual(actual['entropy_nats'], independent_schmidt(column, basis, [1, 3]), places=12)
        progress = [e for e in events if e['phase'] == 'mps_reorder_progress']
        self.assertEqual(progress[-1]['completed'], progress[-1]['total'])
        for old, site in zip(before, state.sites):
            np.testing.assert_array_equal(old, site.JW.to_ndarray())

    def test_mixed_local_dimensions_preserve_graded_coordinates(self):
        basis = basis_for([2, 3, 4, 2], [(1, -1), (1, 1, 1), (1, -1, -1, 1), (1, -1)])
        rng = np.random.default_rng(9)
        column = rng.normal(size=basis.dimension)+1j*rng.normal(size=basis.dimension)
        for i, ket in enumerate(itertools.product(*(range(d) for d in basis.dimensions))):
            if math.prod(signs[k] for signs, k in zip(basis.parities, ket)) == -1:
                column[i] = 0
        column /= np.linalg.norm(column)
        state = native(column, basis)
        for region in ([0, 2], [1, 3], [2], [0, 1, 3]):
            with self.subTest(region=region):
                expected = independent_schmidt(column, basis, region)
                self.assertAlmostEqual(vectors.entropy(column[:, None], basis, region=region)
                                       ['states'][0]['entropy_nats'], expected, places=12)
                self.assertAlmostEqual(mps.entropy(state, basis, region=region)['entropy_nats'],
                                       expected, places=11)

    def test_all_graded_cuts_preserve_entropy_and_exact_swap_progress(self):
        basis = basis_for([2]*5, [(1, -1)]*5)
        rng = np.random.default_rng(46)
        column = rng.normal(size=32)+1j*rng.normal(size=32)
        column[[i for i in range(32) if i.bit_count() % 2]] = 0.
        column /= np.linalg.norm(column)
        state = native(column, basis)
        for mask in range(1, 31):
            region = [i for i in range(5) if mask & (1 << i)]
            with self.subTest(region=region):
                events = []
                result = mps.entropy(state, basis, region=region, observer=events.append)
                self.assertAlmostEqual(result['entropy_nats'],
                                       independent_schmidt(column, basis, region), places=11)
                order = result.get('rearrangement', {}).get('factor_order', list(range(5)))
                inversions = sum(a > b for i, a in enumerate(order) for b in order[i+1:])
                self.assertEqual(result.get('rearrangement', {}).get('adjacent_swaps', 0), inversions)
                progress = [e for e in events if e['phase'] == 'mps_reorder_progress']
                self.assertEqual([e['completed'] for e in progress], list(range(1, inversions+1)))
                self.assertTrue(all(e['total'] == inversions for e in progress))

    def test_native_truncated_region_refinement_matches_independent_entropy(self):
        from tenpy.networks.site import FermionSite, SpinHalfSite
        rng = np.random.default_rng(519)
        for fermionic in (False, True):
            with self.subTest(fermionic=fermionic):
                basis = basis_for([2]*8, [(1, -1) if fermionic else (1, 1)]*8)
                column = rng.normal(size=256)+1j*rng.normal(size=256)
                if fermionic:
                    column[[i for i in range(256) if i.bit_count() != 4]] = 0.
                column /= np.linalg.norm(column)
                state = native(column, basis)
                region = [0, 1, 2, 4]  # One physical swap; no path-order ambiguity.
                expected = independent_schmidt(column, basis, region)
                before = [state.get_B(i, form=None).to_ndarray().copy() for i in range(8)]
                errors = []
                for cap in (2, 4, 16):
                    options = {'chi_max': cap, 'svd_min': None, 'trunc_cut': None}
                    measured = mps.entropy(state, basis, region=region, method='swap', trunc_params=options)
                    self.assertEqual(options, {'chi_max': cap, 'svd_min': None, 'trunc_cut': None})
                    self.assertEqual(measured['rearrangement']['trunc_params']['chi_max'], cap)
                    self.assertLess(measured['rearrangement']['canonical_norm_defect'], 1e-8)
                    direct = state.copy()
                    site = FermionSite(conserve=None) if fermionic else SpinHalfSite(conserve=None)
                    direct.sites = [site]*8
                    direct.swap_sites(3, swap_op='auto', trunc_par=options.copy())
                    # Independent full vector of the truncated native state;
                    # do not use its potentially stale stored Schmidt values.
                    ray = direct.norm*direct.get_theta(0, 8).to_ndarray().reshape(16, 16)
                    weights = np.linalg.svd(ray, compute_uv=False)**2
                    weights /= weights.sum()
                    positive = weights[weights > 0]
                    reference = -float(np.dot(positive, np.log(positive)))
                    self.assertAlmostEqual(measured['entropy_nats'], reference, places=11)
                    errors.append(abs(measured['entropy_nats']-expected))
                self.assertGreater(errors[0], .1)
                self.assertLess(errors[-1], 1e-10)
                self.assertAlmostEqual(mps.entropy(state, basis, region=region)['entropy_nats'], expected, places=11)
                for i, old in enumerate(before):
                    np.testing.assert_array_equal(state.get_B(i, form=None).to_ndarray(), old)

    def test_swap_chain_bond_default_is_visible_and_native_override_refines(self):
        from tenpy.networks.mps import MPS
        from tenpy.networks.site import FermionSite, SpinHalfSite
        length = 14
        region = list(range(0, length, 2))
        for fermionic in (False, True):
            site = FermionSite(conserve='N') if fermionic else SpinHalfSite(conserve=None)
            labels = {'up': 'full', 'down': 'empty'} if fermionic else {}
            state = MPS.from_singlets(site, length, [(i, i+1) for i in region],
                                      unit_cell_width=length, **labels)
            if fermionic:
                state.apply_local_op(0, site.Id+(1j-1)*site.N, unitary=True)
            state.canonical_form()
            basis = basis_for([2]*length, [(1, -1) if fermionic else (1, 1)]*length)
            before = [b.to_ndarray().copy() for b in state._B]
            # The same native source has bond 2 but the regrouped cut needs 128.
            # The default is a visible starting cap, not an entropy certificate.
            cases = [(None, 2), ({}, 2), ({'svd_min': 1e-14}, 2),
                     ({'chi_max': 16}, 16), ({'chi_max': None}, 128)]
            for options, rank in cases:
                with self.subTest(fermionic=fermionic, options=options):
                    original = None if options is None else dict(options)
                    events = []
                    result = mps.entropy(state, basis, region=region, method='swap',
                                         trunc_params=options, observer=events.append)
                    # Sequential truncation of a degenerate spectrum need not
                    # leave a flat spectrum of exactly chi_max values.
                    self.assertLessEqual(result['entropy_nats'], math.log(rank)+1e-11)
                    expected_cap = None if rank == 128 else rank
                    movement = result['rearrangement']
                    self.assertEqual(movement['trunc_params']['chi_max'], expected_cap)
                    self.assertEqual(next(e for e in events if e['phase'] == 'mps_reorder_start')['chi_max'],
                                     expected_cap)
                    self.assertEqual(options, original)
                    if rank == 128:
                        self.assertAlmostEqual(result['entropy_nats'], 7*math.log(2), places=11)
                        self.assertLess(movement['discarded_weight_sum'], 1e-24)
                    else:
                        self.assertGreater(movement['discarded_weight_sum'], .1)
            for previous, current in zip(before, state._B):
                np.testing.assert_array_equal(previous, current.to_ndarray())

    def test_swap_default_uses_current_bond_above_native_one_hundred(self):
        length, particles = 256, 128
        state = dicke(length, particles)
        # Interpret its fixed-population tensors as ordinary qubits. The
        # symmetric Dicke amplitudes have the same entropy for any 128 sites.
        basis = basis_for([2]*length)
        region = list(range(127))+[128]  # One swap, with native charge blocks.
        result = mps.entropy(state, basis, region=region, method='swap',
                             trunc_params={'svd_min': 1e-14})
        probabilities = np.array([math.comb(128,k)**2/math.comb(256,128) for k in range(129)])
        expected = -float(probabilities @ np.log(probabilities))
        self.assertEqual(max(state.chi), 129)
        self.assertEqual(result['rearrangement']['trunc_params']['chi_max'], 129)
        self.assertEqual(result['rearrangement']['adjacent_swaps'], 1)
        self.assertAlmostEqual(result['entropy_nats'], expected, places=11)

    def test_successive_truncated_swaps_do_not_turn_canonical_defect_into_rejection(self):
        from tenpy.networks.site import SpinHalfSite
        from tenpy.networks.mps import MPS
        state = MPS.from_singlets(SpinHalfSite(conserve=None), 12,
                                 [(i, i+1) for i in range(0, 12, 2)], unit_cell_width=12)
        basis = basis_for([2]*12)
        events = []
        approximate = mps.entropy(state, basis, region=list(range(0, 12, 2)),
                                  method='swap', trunc_params={'chi_max': 8}, observer=events.append)
        exact = mps.entropy(state, basis, region=list(range(0, 12, 2)))
        self.assertAlmostEqual(approximate['entropy_nats'], math.log(8), places=11)
        self.assertAlmostEqual(exact['entropy_nats'], 6*math.log(2), places=11)
        self.assertGreater(approximate['rearrangement']['discarded_weight_sum'], 1.)
        self.assertLess(approximate['rearrangement']['canonical_norm_defect'], 1e-8)
        self.assertEqual(sum(e['phase'] == 'mps_reorder_canonicalize' for e in events), 1)
        self.assertEqual(max(state.chi), 2)

    def test_sixty_four_site_native_ghz_needs_no_dense_ket(self):
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.site import Site
        from tenpy.networks.mps import MPS
        basis = basis_for([2]*64)
        sites = [Site(npc.LegCharge.from_trivial(2), sort_charge=False) for _ in basis.factors]
        zero = MPS.from_product_state(sites, [0]*64, bc='finite', dtype=np.float64, unit_cell_width=1)
        one = MPS.from_product_state(sites, [1]*64, bc='finite', dtype=np.float64, unit_cell_width=1)
        state = zero.add(one, 1/math.sqrt(2), 1/math.sqrt(2), cutoff=0.)
        path = self.root/'large.h5'
        mps.save(path, state, basis)
        loaded, basis = mps.load(path)
        measured = mps.entropy(loaded, basis, region=list(range(32)))
        self.assertAlmostEqual(measured['entropy_nats'], math.log(2), places=12)
        self.assertEqual(measured['method'], 'bond')
        self.assertEqual(max(loaded.chi), 2)

    def test_native_charge_labels_survive_retention(self):
        from tenpy.linalg import np_conserved as npc
        from tenpy.networks.site import Site
        from tenpy.networks.mps import MPS
        basis = basis_for([2]*4, [(1, -1)]*4)
        sites = [Site(npc.LegCharge.from_qflat(npc.ChargeInfo([1]), [[0], [1]]), sort_charge=False)
                 for _ in basis.factors]
        column = np.zeros(16, np.complex128); column[[3, 12]] = [1/math.sqrt(2), 1j/math.sqrt(2)]
        tensor = npc.Array.from_ndarray(column.reshape([2]*4), [s.leg for s in sites],
                                       labels=[f'p{i}' for i in range(4)], cutoff=0.)
        state = MPS.from_full(sites, tensor, cutoff=0., unit_cell_width=1)
        path = self.root/'charged.h5'; mps.save(path, state, basis)
        loaded, basis = mps.load(path)
        np.testing.assert_array_equal(loaded.get_total_charge(), state.get_total_charge())
        for region in ([0], [0, 2]):
            self.assertAlmostEqual(mps.entropy(loaded, basis, region=region)['entropy_nats'],
                                   independent_schmidt(column, basis, region), places=12)

    def test_invalid_numeric_and_coordinate_inputs_are_not_repaired(self):
        basis = basis_for([2]*4)
        column = np.zeros(16, np.float64); column[0] = 1.
        for bad in (column.astype(np.float32)[:, None], column[:-1, None],
                    np.full((16, 1), np.nan, np.float64)):
            with self.subTest(shape=bad.shape, dtype=bad.dtype), self.assertRaises(ValueError):
                vectors.save(self.root/'bad.npz', bad, basis)
        state = native(column, basis)
        with self.assertRaises(ValueError):
            mps.save(self.root/'wrong.h5', state, basis_for([2]*3))
        wrong = replace(basis, states=((1, 0),)+basis.states[1:])
        path = self.root/'state.h5'; mps.save(path, state, basis)
        with self.assertRaisesRegex(ValueError, 'disagrees'):
            mps.load(path, basis=wrong)
        with self.assertRaises(ValueError):
            vectors.entropy(2*column[:, None], basis, region=[0])
        state.norm = 0.
        with self.assertRaisesRegex(ValueError, 'nonzero'):
            mps.entropy(state, basis, region=[0])
        for region in ([], [0, 0], [0, 1, 2, 3], [4]):
            with self.subTest(region=region), self.assertRaises(ValueError):
                basis.partition(region)

    def test_outputs_are_not_overwritten(self):
        basis = basis_for([2]*4)
        column = np.zeros(16, np.float64); column[0] = 1.
        for filename, operation, value in [('state.npz', vectors.save, column[:, None]),
                                           ('state.h5', mps.save, native(column, basis))]:
            path = self.root/filename
            operation(path, value, basis)
            original = path.read_bytes()
            with self.assertRaises((OSError, FileExistsError)):
                operation(path, value, basis)
            self.assertEqual(path.read_bytes(), original)

    def test_basis_extraction_does_not_depend_on_coupling_or_model_name(self):
        from copy import deepcopy
        from autotqft.lattice.model import interpret
        doc = spin_model()
        original = ProductBasis.from_model(interpret(doc))
        changed = deepcopy(doc)
        changed['id'] = 'different-display-name'
        changed['terms'] = []
        self.assertEqual(ProductBasis.from_model(interpret(changed)), original)
        changed['local_spaces']['Q']['basis']['states'].reverse()
        self.assertNotEqual(ProductBasis.from_model(interpret(changed)), original)

    def test_native_double_precision_and_observer_failure(self):
        basis = basis_for([2]*4)
        column = np.zeros(16, np.float64); column[[0, 15]] = 1/math.sqrt(2)
        state = native(column, basis)
        def unavailable_observer(_event):
            raise OSError('log unavailable')
        measured = mps.entropy(state, basis, region=[0, 2], observer=unavailable_observer)
        self.assertAlmostEqual(measured['entropy_nats'], math.log(2))
        invalid = state.copy()
        invalid._S[1] = invalid._S[1].astype(np.float32)
        with self.assertRaises(ValueError):
            mps.save(self.root/'single.h5', invalid, basis)
        invalid = state.copy(); invalid.norm = float('nan')
        with self.assertRaisesRegex(ValueError, 'finite'):
            mps.save(self.root/'nonfinite.h5', invalid, basis)

    def test_small_complete_ed_state_reaches_both_measurements(self):
        from scipy.linalg import eigh
        from autotqft.lattice.model import interpret
        model = interpret(spin_model(complex_action=True))
        hamiltonian = np.asarray(model.matrix(model.full_basis()).evalf(), dtype=np.complex128)
        energies, columns = eigh(hamiltonian)
        basis = ProductBasis.from_model(model)
        path = self.root/'eigenvectors.npz'
        vectors.save(path, columns[:, :3], basis)
        saved, coordinates, indices = vectors.load(path)
        np.testing.assert_allclose(hamiltonian@saved, saved*energies[:3], atol=1e-12, rtol=0)
        state = native(saved[:, 1], coordinates)
        path = self.root/'ray.h5'; mps.save(path, state, coordinates)
        state, coordinates = mps.load(path)
        expected = independent_schmidt(columns[:, 1], basis, [0, 2])
        self.assertAlmostEqual(vectors.entropy(saved[:, [1]], coordinates, region=[0, 2])
                               ['states'][0]['entropy_nats'], expected, places=12)
        self.assertAlmostEqual(mps.entropy(state, coordinates, region=[0, 2])['entropy_nats'], expected, places=12)


class EDSchmidtRecovery(unittest.TestCase):
    def test_native_backup_preserves_full_and_supported_entropy_subtraction(self):
        from scipy import linalg
        from autotqft.numerical.entanglement import entropy_subtraction

        basis = basis_for([2]*6, [(1, -1)]*6)
        support = np.array([i for i in range(64) if i.bit_count() == 3])
        rng = np.random.default_rng(672)
        native_svd = linalg.svd
        for dtype in (np.float64, np.complex128):
            states = np.zeros((64, 2), dtype)
            states[support] = rng.normal(size=(len(support), 2))
            if dtype is np.complex128:
                states[support] += 1j*rng.normal(size=(len(support), 2))
            states /= np.linalg.norm(states, axis=0)
            for columns, indices in ((states, None), (states[support], support)):
                columns.setflags(write=False)
                original = columns.copy()
                for construction in ('kitaev_preskill', 'levin_wen'):
                    with self.subTest(dtype=dtype, supported=indices is not None, construction=construction):
                        def measure():
                            return entropy_subtraction(lambda r: [s['entropy_nats'] for s in
                                vectors.entropy(columns, basis, region=r, indices=indices)['states']],
                                regions=[[0, 2], [1], [4]], construction=construction)

                        expected = measure()
                        drivers = []
                        def retry(matrix, **options):
                            drivers.append(options['lapack_driver'])
                            if options['lapack_driver'] == 'gesdd':
                                raise linalg.LinAlgError('Injected native nonconvergence')
                            return native_svd(matrix, **options)

                        with patch.object(linalg, 'svd', side_effect=retry):
                            actual = measure()
                        self.assertTrue(drivers)
                        self.assertEqual(drivers, ['gesdd', 'gesvd']*(len(drivers)//2))
                        for a, b in zip(actual['terms'], expected['terms']):
                            np.testing.assert_allclose(a['entropy_nats'], b['entropy_nats'], atol=1e-12, rtol=0)
                        np.testing.assert_allclose(actual['gamma_finite_nats'], expected['gamma_finite_nats'],
                                                   atol=1e-12, rtol=0)
                        np.testing.assert_array_equal(columns, original)

    def test_default_uses_one_native_call_and_backup_failure_is_not_hidden(self):
        from scipy import linalg
        from autotqft.numerical.schmidt import schmidt_data

        matrix = np.eye(2)/math.sqrt(2)
        with patch.object(linalg, 'svd', wraps=linalg.svd) as calls:
            self.assertAlmostEqual(schmidt_data(matrix, tolerance=1e-8)['entropy_nats'], math.log(2))
        self.assertEqual(calls.call_count, 1)
        self.assertEqual(calls.call_args.kwargs['lapack_driver'], 'gesdd')
        with patch.object(linalg, 'svd', side_effect=linalg.LinAlgError('Both native drivers failed')) as calls:
            with self.assertRaisesRegex(linalg.LinAlgError, 'Both native drivers failed'):
                schmidt_data(matrix, tolerance=1e-8)
        self.assertEqual([c.kwargs['lapack_driver'] for c in calls.call_args_list], ['gesdd', 'gesvd'])
        with patch.object(linalg, 'svd', side_effect=ValueError('Not a convergence failure')) as calls:
            with self.assertRaisesRegex(ValueError, 'Not a convergence failure'):
                schmidt_data(matrix, tolerance=1e-8)
        self.assertEqual(calls.call_count, 1)

    def test_invalid_coefficients_fail_before_native_svd(self):
        from scipy import linalg
        from autotqft.numerical.schmidt import schmidt_data, schmidt_block_data

        for matrix in (np.array([[np.nan]]), np.array([[np.inf]]), np.ones((2, 2), np.float32)):
            with self.subTest(dtype=matrix.dtype), patch.object(linalg, 'svd') as calls:
                for operation, value in ((schmidt_data, matrix), (schmidt_block_data, [matrix])):
                    with self.assertRaises(ValueError):
                        operation(value, tolerance=1e-8)
                calls.assert_not_called()


if __name__ == '__main__':
    unittest.main()
