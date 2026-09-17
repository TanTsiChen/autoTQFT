"""Independent dense Clifford, full-block denominator and inverse controls."""

from fractions import Fraction
from itertools import product
import os
import threading
import unittest
from unittest.mock import patch

import numpy as np

from autotqft.realization import pauli_reference as ref
from autotqft.realization.dense_reference import ReferenceUnavailable
from autotqft.realization.numerical_precision import PrecisionError


def pauli_matrix(pauli, n):
    x, z = pauli
    local = {(0, 0):np.eye(2), (1, 0):np.array([[0, 1], [1, 0]]),
             (0, 1):np.diag([1, -1]), (1, 1):np.array([[0, -1j], [1j, 0]])}
    result = np.ones((1, 1))
    for i in range(n):
        result = np.kron(result, local[(x >> i) & 1, (z >> i) & 1])
    return result


def gate_matrix(gate, n):
    kind, a, *remaining = gate
    if kind in ('h', 's'):
        local = np.array([[1, 1], [1, -1]])/np.sqrt(2) if kind == 'h' else np.diag([1, 1j])
        result = np.ones((1, 1))
        for i in range(n):
            result = np.kron(result, local if i == a else np.eye(2))
        return result
    result = np.zeros((1 << n, 1 << n))
    b = remaining[0]
    for column, bits in enumerate(product((0, 1), repeat=n)):
        target = list(bits)
        if kind == 'cx':
            target[b] ^= target[a]
        else:
            target[a], target[b] = target[b], target[a]
        row = sum(bit << (n-i-1) for i, bit in enumerate(target))
        result[row, column] = 1
    return result


def dense_sum(terms, n):
    return sum((float(c)*pauli_matrix(p, n) for p, c in terms.items()), np.zeros((1 << n,)*2, complex))


class ReferenceTest(unittest.TestCase):
    def test_fused_parallel_circuits_match_independent_dense_unitaries(self):
        rng = np.random.default_rng(20260911)
        # Include non-involutive permutation runs: inverse must reverse the
        # composed map, not reuse it as if every Clifford gate were a CX.
        circuits = [[], [('cx', 0, 1), ('swap', 1, 2), ('cx', 2, 3)]]
        for _ in range(16):
            circuit = []
            for _ in range(50):
                a, b = rng.choice(4, size=2, replace=False).tolist()
                circuit.append([('h', a), ('s', a), ('cx', a, b), ('swap', a, b)][int(rng.integers(4))])
            circuits.append(circuit)
        for circuit in circuits:
            unitary = np.eye(16, dtype=np.complex128)
            for gate in circuit:
                unitary = gate_matrix(gate, 4) @ unitary
            for workers in (1, 2, 4):
                with patch.dict(os.environ, {'AUTOTQFT_EXECUTION_THREADS':str(workers)}):
                    action = ref.CliffordTransform(4, circuit)
                self.addCleanup(action.close)
                self.assertEqual(action.storage_bytes, action.storage_estimate(4, circuit))
                with patch.object(action, 'TASK_BYTES', 1):
                    for dtype in (np.float64, np.complex128):
                        values = rng.normal(size=(16, 14))
                        if dtype == np.complex128:
                            values = values+1j*rng.normal(size=values.shape)
                        for v in (values[:, ::2], np.asfortranarray(values[:, ::2])):
                            original = v.copy()
                            changed = action.apply(v)
                            np.testing.assert_allclose(changed, unitary @ v, atol=2e-14)
                            np.testing.assert_allclose(action.apply(v, inverse=True), unitary.conj().T @ v, atol=2e-14)
                            np.testing.assert_allclose(action.apply(changed, inverse=True), v, atol=4e-14)
                            np.testing.assert_array_equal(v, original)
                            self.assertEqual(changed.dtype, np.complex128)
                    self.assertEqual(action.maximum_workers, workers)

    def test_transform_grants_precision_and_writer_failure(self):
        with patch.dict(os.environ, {'AUTOTQFT_EXECUTION_THREADS':'4', 'OMP_NUM_THREADS':'8'}):
            action = ref.CliffordTransform(3, [('cx', 0, 1), ('swap', 1, 2), ('h', 0), ('s', 1)])
        self.addCleanup(action.close)
        self.assertEqual(action.thread_budget, 4)
        self.assertEqual(action.apply(np.empty((8, 0))).shape, (8, 0))
        action.apply(np.ones((8, 1)))
        self.assertEqual(action.maximum_workers, 1)
        for dtype in (np.float32, np.complex64):
            with self.assertRaises(PrecisionError):
                action.apply(np.ones((8, 4), dtype=dtype))
        with self.assertRaises(ValueError):
            action.apply(np.ones((4, 4)))
        native = action._columns
        barrier = threading.Barrier(4, timeout=5)
        completed = []
        def fail_one(v, inverse):
            barrier.wait()
            if v[0, 0] == 0:
                raise RuntimeError('injected transform failure')
            out = native(v, inverse)
            completed.append(int(v[0, 0]))
            return out
        values = np.tile(np.arange(4, dtype=np.float64), (8, 1))
        with patch.object(action, 'TASK_BYTES', 1), patch.object(action, '_columns', side_effect=fail_one):
            with self.assertRaisesRegex(RuntimeError, 'injected transform failure'):
                action.apply(values)
        self.assertEqual(sorted(completed), [1, 2, 3])
        np.testing.assert_allclose(action.apply(values), ref.transform(values, 3,
                                  [('cx', 0, 1), ('swap', 1, 2), ('h', 0), ('s', 1)]))

    def test_every_three_qubit_pauli_and_elementary_gate_preserves_exact_sign(self):
        n = 3
        gates = [('h', a) for a in range(n)]+[('s', a) for a in range(n)]
        gates += [('cx', a, b) for a in range(n) for b in range(n) if a != b]
        gates += [('swap', a, b) for a in range(n) for b in range(a+1, n)]
        for gate in gates:
            unitary = gate_matrix(gate, n)
            np.testing.assert_allclose(ref.transform(np.eye(8), n, [gate]), unitary, atol=1e-15)
            for x, z in product(range(8), repeat=2):
                changed, sign = ref.conjugate((x, z), gate)
                np.testing.assert_allclose(unitary @ pauli_matrix((x, z), n) @ unitary.conj().T,
                                           sign*pauli_matrix(changed, n), atol=1e-15)

    def test_random_clifford_references_include_every_sector_and_reproduce_full_matrix(self):
        rng = np.random.default_rng(601)
        n = 4
        original = {(0, 1):Fraction(3), (0, 2):Fraction(2), (4, 0):Fraction(1, 2),
                    (0, 4):Fraction(1, 3), (8, 0):Fraction(2, 3), (8, 8):Fraction(1, 7)}
        for seed in range(12):
            terms = dict(original)
            for _ in range(20):
                a, b = rng.choice(n, size=2, replace=False).tolist()
                gate = [('h', a), ('s', a), ('cx', a, b), ('swap', a, b)][int(rng.integers(4))]
                changed = {}
                for p, c in terms.items():
                    q, sign = ref.conjugate(p, gate)
                    changed[q] = c*sign
                terms = changed
            plan = ref.reference_plan(terms, n, max_block_dimension=4, max_sectors=16)
            self.assertEqual(plan['sectors']*plan['block_dimension'], 16)
            self.assertEqual(plan['perturbation_norm'], 0)
            u = np.eye(16, dtype=complex)
            for gate in plan['circuit']:
                u = gate_matrix(gate, n) @ u
            np.testing.assert_allclose(ref.transform(np.eye(16), n, plan['circuit']), u, atol=1e-14)
            np.testing.assert_allclose(ref.transform(u, n, plan['circuit'], inverse=True), np.eye(16), atol=1e-14)
            blocks = np.zeros((16, 16), complex)
            for sector in range(plan['sectors']):
                a = sector*plan['block_dimension']
                blocks[a:a+4, a:a+4] = ref.block_matrix(plan, sector)
            matrix = dense_sum(terms, n)
            np.testing.assert_allclose(blocks, u @ matrix @ u.conj().T, atol=1e-13)
            np.testing.assert_allclose(np.linalg.eigvalsh(blocks), np.linalg.eigvalsh(matrix), atol=1e-13)

    def test_weak_terms_are_accounted_and_never_change_the_reference_denominator(self):
        terms = {(0, 1):Fraction(1), (0, 2):Fraction(2),
                 (4, 0):Fraction(1, 2), (0, 4):Fraction(1, 3),
                 (1, 0):Fraction(1, 65536), (2, 0):Fraction(1, 65536)}
        plan = ref.reference_plan(terms, 3, max_block_dimension=2, max_sectors=8)
        self.assertEqual(plan['sectors'], 4)
        self.assertEqual(plan['perturbation_norm'], Fraction(1, 32768))
        delta = dense_sum(terms, 3)-dense_sum(plan['reference'], 3)
        self.assertLessEqual(np.linalg.norm(delta, 2), float(plan['perturbation_norm'])+1e-14)
        with self.assertRaises(ReferenceUnavailable):
            ref.reference_plan(terms, 3, max_block_dimension=2, max_sectors=2)
        terms[1, 0] = terms[2, 0] = Fraction(1, 4)
        with self.assertRaises(ReferenceUnavailable):
            ref.reference_plan(terms, 3, max_block_dimension=2, max_sectors=8)

    def test_reference_inverse_matches_independent_dense_resolvent_and_is_positive(self):
        terms = {(0, 1):Fraction(1), (4, 0):Fraction(1, 3), (0, 4):Fraction(1, 2),
                 (0, 2):Fraction(1, 7), (1, 0):Fraction(1, 65536)}
        plan = ref.reference_plan(terms, 3, max_block_dimension=2, max_sectors=8)
        matrix = dense_sum(plan['reference'], 3)
        rng = np.random.default_rng(681)
        v = rng.normal(size=(8, 3))+1j*rng.normal(size=(8, 3))
        for dtype in (np.float64, np.complex128):
            inverse = ref.ReferenceInverse(plan, dtype=dtype, memory_bytes=2**29)
            offset = max(2*float(plan['perturbation_norm']),
                         np.sqrt(np.finfo(float).eps)*max(abs(np.linalg.eigvalsh(matrix))))
            expected = offset*np.linalg.inv(matrix-inverse.shift*np.eye(8))
            if dtype == np.float64:
                expected = expected.real
            np.testing.assert_allclose(inverse @ np.eye(8), expected, atol=1e-11)
            np.testing.assert_allclose(inverse @ v, expected @ v, atol=1e-11)
            self.assertGreater(min(np.linalg.eigvalsh(inverse @ np.eye(8))), 0)

    def test_failed_observation_does_not_change_reference_or_inverse(self):
        terms = {(0, 1):Fraction(1), (2, 0):Fraction(1, 3), (0, 2):Fraction(1, 2)}
        plan = ref.reference_plan(terms, 2)
        def broken(event):
            raise RuntimeError('observer unavailable')
        a = ref.ReferenceInverse(plan, dtype=np.complex128, memory_bytes=2**29)
        b = ref.ReferenceInverse(plan, dtype=np.complex128, memory_bytes=2**29, observer=broken)
        np.testing.assert_array_equal(a @ np.eye(4), b @ np.eye(4))
        with self.assertRaises(ReferenceUnavailable):
            ref.ReferenceInverse(plan, dtype=np.complex128, memory_bytes=1)

    def test_cached_permutations_are_in_the_reference_allocation(self):
        terms = {(0, 3):Fraction(1), (4, 0):Fraction(1, 3), (0, 4):Fraction(1, 2)}
        plan = ref.reference_plan(terms, 3)
        inverse = ref.ReferenceInverse(plan, dtype=np.float64, memory_bytes=2**29)
        self.assertGreater(inverse.clifford.storage_bytes, 0)
        self.assertEqual(inverse.storage_bytes, inverse.vectors.nbytes+inverse.weights.nbytes
                         +inverse.clifford.storage_bytes)
        budget = inverse.storage_bytes+ref.RUNTIME_ALLOWANCE_BYTES
        with patch.object(ref, 'CliffordTransform', side_effect=AssertionError('Refusal must precede allocation')) as constructor:
            constructor.storage_estimate.return_value = inverse.clifford.storage_bytes
            with self.assertRaises(ReferenceUnavailable):
                ref.ReferenceInverse(plan, dtype=np.float64, memory_bytes=budget)


if __name__ == '__main__':
    unittest.main()
