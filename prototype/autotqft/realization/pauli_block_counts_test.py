"""Independent integer products, constructed inertia and full physical counts."""

from copy import copy
from fractions import Fraction
import unittest

import numpy as np

from autotqft.realization import pauli_block_counts as counts, pauli_reference as ref
from autotqft.realization.dense_reference import ReferenceUnavailable
from autotqft.realization.pauli_reference_test import dense_sum


class BlockCountTest(unittest.TestCase):
    def test_limb_products_match_python_integers_including_cancellation_and_range_edges(self):
        rng = np.random.default_rng(191)
        for n, bits in ((1, 29), (7, 27), (32, 26), (257, 21)):
            a = rng.integers(-2**bits, 2**bits, size=(4, n), dtype=np.int64)
            b = rng.integers(-2**bits, 2**bits, size=(n, 5), dtype=np.int64)
            expected = a.astype(object) @ b.astype(object)
            np.testing.assert_array_equal(counts.integer_product(a, b), expected)
        with self.assertRaises(ReferenceUnavailable):
            counts.integer_product(np.array([[-2**63]], dtype=np.int64), np.ones((1, 1), dtype=np.int64))
        with self.assertRaises(ReferenceUnavailable):
            counts.integer_product(np.full((2, 2), 2**40, dtype=np.int64), np.full((2, 2), 2**40, dtype=np.int64))

    def test_exact_complex_blocks_match_independent_tensor_products(self):
        terms = {(0, 1):Fraction(1, 3), (2, 2):Fraction(1, 5),
                 (0, 4):Fraction(1, 7), (4, 0):Fraction(1, 11)}
        plan = ref.reference_plan(terms, 3)
        for sector in range(plan['sectors']):
            real, imag, denominator = ref.integer_block(plan, sector)
            np.testing.assert_allclose((real+1j*imag)/denominator, ref.block_matrix(plan, sector), atol=1e-15)

    def test_inertia_of_constructed_rational_congruences_and_rejected_zero_boundary(self):
        rng = np.random.default_rng(301)
        for n in (4, 12):
            for negative in (0, 1, n//2, n):
                lower = np.eye(n, dtype=complex)
                lower += np.tril(rng.integers(-1, 2, size=(n, n))+
                                  1j*rng.integers(-1, 2, size=(n, n)), -1)/32
                diagonal = np.r_[-np.arange(1, negative+1), np.arange(1, n-negative+1)]
                matrix = (lower*diagonal) @ lower.conj().T*1024
                real, imag = matrix.real.astype(np.int64), matrix.imag.astype(np.int64)
                np.testing.assert_array_equal(matrix, real+1j*imag)
                coordinates = np.linalg.inv(lower.conj().T)
                rows = counts.congruence_rows(real, imag, coordinates)
                self.assertEqual(counts.inertia(rows, Fraction())['negative'], negative)
                # A numerical eigensolver independently confirms the fixture.
                self.assertEqual(np.count_nonzero(np.linalg.eigvalsh(matrix) < 0), negative)
        real = np.diag(np.array([-1, 0, 1], dtype=np.int64))
        rows = counts.congruence_rows(real, np.zeros_like(real), np.eye(3))
        self.assertIsNone(counts.inertia(rows, Fraction()))
        with self.assertRaises(ReferenceUnavailable):
            counts.congruence_rows(real, np.zeros_like(real), np.ones((3, 3)))

    def test_full_reference_counts_bound_the_perturbed_physical_spectrum(self):
        terms = {(0, 1):Fraction(-4), (0, 2):Fraction(-2), (4, 0):Fraction(1, 3),
                 (0, 4):Fraction(1, 5), (8, 8):Fraction(1, 7), (1, 0):Fraction(1, 65536)}
        plan = ref.reference_plan(terms, 4, max_block_dimension=4)
        inverse = ref.ReferenceInverse(plan, dtype=np.complex128, memory_bytes=2**29)
        spectrum = np.linalg.eigvalsh(dense_sum(terms, 4))
        result = counts.interval_counts(inverse, requested_count=12, max_sectors=16)
        self.assertTrue(result['intervals'])
        self.assertEqual(result['counted_sectors']*result['sector_multiplicity'], 16)
        for row in result['intervals']:
            q = row['count']
            inside = float(Fraction(*row['inside_upper_bound']['rational']))
            outside = float(Fraction(*row['outside_lower_bound']['rational']))
            cut = float(Fraction(*row['threshold']['rational']))
            self.assertLess(spectrum[q-1], inside)
            self.assertLess(outside, spectrum[q])
            self.assertEqual(np.count_nonzero(spectrum < cut), q)
            self.assertEqual(row['reference_threshold_counts'], [q, q])
            self.assertGreater(row['minimum_dominance_numerator'], 0)
        def broken(event):
            raise RuntimeError('no observer')
        observed = counts.interval_counts(inverse, requested_count=12, max_sectors=16, observer=broken)
        self.assertEqual(observed['intervals'], result['intervals'])
        incomplete = copy(inverse)
        incomplete.vectors = incomplete.vectors[:-1]
        for candidate, limit in ((inverse, 1), (incomplete, 16)):
            unavailable = counts.interval_counts(candidate, requested_count=12, max_sectors=limit)
            self.assertEqual(unavailable['status'], 'unavailable')
            self.assertEqual(unavailable['counted_sectors'], 0)
            self.assertEqual(unavailable['intervals'], [])


if __name__ == '__main__':
    unittest.main()
