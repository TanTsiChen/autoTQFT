"""Independent dense controls for complete Pauli character counts and bounds."""

from copy import deepcopy
from fractions import Fraction
from itertools import product
import os
import sys
import unittest
from unittest.mock import patch

import numpy as np

from autotqft.realization import dense_reference as dense, pauli_count as count, low_energy as low, low_energy_run as run
from autotqft.realization.matrix_free_test import EXAMPLES, MEMORY, physical
from autotqft.lattice.expressions import load


def value(encoded):
    return Fraction(*encoded["rational"])


class PauliCountTest(unittest.TestCase):
    @unittest.skipUnless(sys.platform == "darwin" and os.environ.get("JULIA_BIN"), "Configured confined Julia required")
    def test_shared_native_primitives_preserve_complete_numerical_outputs(self):
        from autotqft.realization.symbolic_input_test import dimer, toric
        cases = []
        for je, jm in ((1, 1), (1, 2), (0, 1), (1, 0), (0, 0), (-1, 2)):
            doc = toric()
            doc["instance"]["parameters"] = {"Jv": je, "Jp": jm}
            cases.append((doc, 64, 256))
        cases.extend([(dimer(), 4, 4), (physical("edge-qubits"), 256, 256), (toric(), 2, 256)])
        totals = {"python": 0., "julia": 0.}
        peak = 0
        for doc, limit, requested in cases:
            options = dict(memory_bytes=MEMORY, max_sectors=limit, requested_count=requested)
            expected = count.interval_counts(doc, **options)
            actual = count.interval_counts(doc, pauli_backend="julia", **options)
            totals["python"] += expected.pop("seconds")
            totals["julia"] += actual.pop("seconds")
            execution = actual.pop("native_execution")
            peak = max(peak, execution.get("peak_sampled_rss", 0))
            with self.subTest(parameters=doc["instance"]["parameters"], limit=limit):
                self.assertEqual(execution["status"], "completed", execution)
                self.assertEqual(actual, expected)
        print("\nComplete Pauli comparison: %d cases, python %.3fs, julia %.3fs, native peak %d bytes" %
              (len(cases), totals["python"], totals["julia"], peak), flush=True)

    def test_selected_native_failure_never_falls_back_to_baseline(self):
        from autotqft.backends import symbolic
        for status in ("unavailable", "resource_limit", "implementation_failure"):
            with patch.object(symbolic, "pauli_reference", return_value=({"status": status, "execution": {"status": status}}, {})), \
                    patch.object(count, "_baseline_characters", side_effect=AssertionError("No fallback")):
                result = count.interval_counts(physical("edge-qubits"), memory_bytes=MEMORY,
                    max_sectors=256, requested_count=8, pauli_backend="julia")
            self.assertEqual(result["status"], "unavailable")
            self.assertEqual(result["counted_sectors"], 0)
            self.assertEqual(result["native_execution"]["status"], status)

    def test_four_qubit_dependent_characters_against_dense_matrix_products(self):
        import sympy as sp
        doc = load(EXAMPLES / "binary-cell.json")
        doc["instance"]["shape"] = [2, 1]
        model = dense.interpret(doc)
        self.assertEqual(model.dimension, 16)
        paulis = [sp.ImmutableMatrix(sp.eye(2)), sp.ImmutableMatrix([[0, 1], [1, 0]]),
                  sp.ImmutableMatrix([[0, -sp.I], [sp.I, 0]]), sp.ImmutableMatrix(sp.diag(1, -1))]
        dense_paulis = {}
        for word in product(range(4), repeat=4):
            matrix = np.array([[1.]])
            for letter in word:
                matrix = np.kron(matrix, np.array(paulis[letter], complex))
            dense_paulis[word] = matrix
        generators = [dense_paulis[word] for word in [(1, 1, 0, 0), (3, 3, 0, 0), (0, 0, 1, 1), (0, 0, 3, 3)]]
        # Form the group by independent ordinary dense multiplication. The
        # scalar match keeps signs such as XX*ZZ=-YY outside the bit routine.
        for seed in (15, 21, 38):
            rng, terms, matrix = np.random.default_rng(seed), {}, np.zeros((16, 16), complex)
            for mask in range(16):
                element = np.eye(16, dtype=complex)
                for j, generator in enumerate(generators):
                    if mask & (1 << j):
                        element = element @ generator
                weight = int(rng.integers(-6, 7))
                matrix += weight * element
                for word, pauli in dense_paulis.items():
                    sign = np.trace(pauli.conj().T @ element).real / 16
                    if abs(sign) == 1:
                        terms[tuple((axis, paulis[letter]) for axis, letter in enumerate(word) if letter)] = sp.Integer(weight * int(sign))
                        break
            with patch.object(count, "exact_local_products", return_value=(model, terms)):
                result = count.interval_counts(doc, memory_bytes=MEMORY, max_sectors=16, requested_count=16)
            actual = sorted(float(value(band["energy"])) for band in result["reference_low_bands"]
                            for _ in range(band["multiplicity"]))
            np.testing.assert_allclose(actual, np.linalg.eigvalsh(matrix), atol=1e-12)
            self.assertEqual(result["counted_sectors"] * result["sector_multiplicity"], 16)

    def test_count_catches_consistently_missing_ground_partner(self):
        doc = physical("edge-qubits")
        reference = dense.solve(doc, max_dimension=256, tolerance=1e-8)
        def missing(operator, initial, **kwargs):
            indices = [0, 1, 2, *range(4, initial.shape[1]+1)]
            return reference.energies[indices], reference.states[:, indices], [np.zeros(len(indices))]
        with patch.object(low, "lobpcg", side_effect=missing):
            result = low.solve_matrix_free(doc, initial_count=4, max_count=8, memory_bytes=MEMORY,
                                          count_max_sectors=256)
        self.assertEqual(result.window["status"], "unresolved")
        self.assertEqual(result.window["reason"], "independent_interval_count_conflict")
        self.assertEqual(result.window["diagnostic_candidates"], [])
        self.assertTrue(result.quality["interval_count_evidence"]["frame_conflict"])
        self.assertEqual(result.quality["interval_count_evidence"]["frame_checks"][0]["returned_below"], 3)
        run.validate_prefix_evidence(result.summary())
        promoted = deepcopy(result.summary())
        promoted["window"]["diagnostic_candidates"] = [3]
        with self.assertRaises(ValueError):
            run.validate_prefix_evidence(promoted)

    def test_interval_subspace_support_and_bound_only_boundary(self):
        doc = physical("edge-qubits")
        result = low.solve_matrix_free(doc, initial_count=2, max_count=8, memory_bytes=MEMORY,
                                      count_max_sectors=256)
        checks = result.quality["interval_count_evidence"]["frame_checks"]
        self.assertEqual(checks[0]["status"], "counted_subspace_numerically_checked")
        self.assertEqual(checks[0]["count"], 4)
        self.assertEqual(result.quality["coverage"], "unresolved")
        run.validate_prefix_evidence(result.summary())
        for mutation in ("denominator", "threshold", "leakage", "zero_leakage", "separation"):
            changed = deepcopy(result.summary())
            evidence = changed["quality"]["interval_count_evidence"]
            if mutation == "denominator":
                evidence["counted_sectors"] -= 1
            elif mutation == "threshold":
                evidence["frame_checks"][0]["threshold"]["rational"][0] += 1
            elif mutation == "zero_leakage":
                evidence["frame_checks"][0]["leakage_frobenius_estimate"] = 0.
            elif mutation == "separation":
                evidence["frame_checks"][0]["exterior_separation_lower_estimate"] *= 2
            else:
                evidence["frame_checks"][0]["leakage_frobenius_estimate"] = 1.
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                run.validate_prefix_evidence(changed)

    def test_zero_identity_and_memory_bound_keep_the_full_denominator(self):
        import sympy as sp
        doc = physical("binary-cell")
        model = dense.interpret(doc)
        for products, energy in (({}, 0), ({(): sp.Rational(-7, 3)}, -7/3)):
            with patch.object(count, "exact_local_products", return_value=(model, products)):
                result = count.interval_counts(doc, memory_bytes=MEMORY, max_sectors=1, requested_count=2)
            self.assertEqual(result["reference_ground_multiplicity"], model.dimension)
            self.assertEqual(float(value(result["reference_low_bands"][0]["energy"])), energy)
            self.assertEqual(result["intervals"], [])
        result = count.interval_counts(physical("edge-qubits"), memory_bytes=count.RUNTIME_ALLOWANCE_BYTES+20000,
                                       max_sectors=256, requested_count=8)
        self.assertEqual(result["status"], "unavailable")
        self.assertEqual(result["counted_sectors"], 0)
        with self.assertRaises(ValueError):
            count.interval_counts(doc, memory_bytes=MEMORY, max_sectors=256, requested_count=model.dimension+1)

    def test_character_signs_and_multiplicities_match_complete_independent_matrices(self):
        doc = load(EXAMPLES / "binary-cell.json")
        doc["instance"]["shape"] = [1, 1]
        doc["local_spaces"]["Q"]["operators"].update(
            X={"matrix": [[0, 1], [1, 0]]}, Y={"matrix": [[0, {"complex": [0, -1]}], [{"complex": [0, 1]}, 0]]})
        for suffix in ("X", "Y"):
            doc["terms"] = [{"id": "one", "domain": "cells", "coefficient": -2,
                             "operators": [["Q", suffix, "a"]]}]
            result = count.interval_counts(doc, memory_bytes=MEMORY, max_sectors=256, requested_count=2)
            reference = dense.solve(doc, max_dimension=256, tolerance=1e-8)
            bands = [(float(value(b["energy"])), b["multiplicity"]) for b in result["reference_low_bands"]]
            self.assertEqual(bands[0], (-2., 2))
            self.assertEqual(result["reference_rank"], 1)
            for row in result["intervals"]:
                self.assertEqual(np.count_nonzero(reference.energies < float(value(row["threshold"]))), row["count"])

    def test_dependent_pauli_product_has_correct_minus_sign(self):
        # XX * ZZ = -YY; all three commute, but only two are independent.
        import sympy as sp
        doc = load(EXAMPLES / "binary-cell.json")
        doc["instance"]["shape"] = [1, 1]
        model = dense.interpret(doc)
        x, y, z = sp.ImmutableMatrix([[0, 1], [1, 0]]), sp.ImmutableMatrix([[0, -sp.I], [sp.I, 0]]), sp.ImmutableMatrix(sp.diag(1, -1))
        products = {((0, x), (1, x)): sp.Integer(-2), ((0, z), (1, z)): sp.Integer(-3),
                    ((0, y), (1, y)): sp.Integer(-5)}
        with patch.object(count, "exact_local_products", return_value=(model, products)):
            result = count.interval_counts(doc, memory_bytes=MEMORY, max_sectors=4, requested_count=4)
        expected = np.linalg.eigvalsh(-2*np.kron(np.array(x,complex), np.array(x,complex))
                                     -3*np.kron(np.array(z,complex), np.array(z,complex))
                                     -5*np.kron(np.array(y,complex), np.array(y,complex)))
        actual = sorted(e for band in result["reference_low_bands"]
                        for e in [float(value(band["energy"]))] * band["multiplicity"])
        np.testing.assert_allclose(actual, expected, atol=1e-12)
        self.assertEqual(result["reference_rank"], 2)
        self.assertEqual(result["counted_sectors"], 4)

    def test_square_edge_count_and_nonseparating_perturbations(self):
        doc = load(EXAMPLES / "edge-qubits.json")
        doc["instance"]["parameters"].update(hx={"rational": [1, 20]}, hz={"rational": [3, 100]})
        original = deepcopy(doc)
        result = count.interval_counts(doc, memory_bytes=MEMORY, max_sectors=65536, requested_count=8)
        self.assertEqual(doc, original)
        self.assertEqual(result["reference_ground_multiplicity"], 4)
        self.assertEqual(value(result["perturbation_norm_upper_bound"]), Fraction(16, 25))
        self.assertEqual(result["intervals"][0]["count"], 4)
        self.assertEqual(value(result["intervals"][0]["threshold"]), -6)
        reference = dense.solve(doc, max_dimension=256, tolerance=1e-8)
        for row in result["intervals"]:
            self.assertEqual(np.count_nonzero(reference.energies < float(value(row["threshold"]))), row["count"])
        doc["instance"]["parameters"].update(hx={"rational": [1, 5]}, hz={"rational": [13, 100]})
        result = count.interval_counts(doc, memory_bytes=MEMORY, max_sectors=65536, requested_count=8)
        self.assertEqual(result["status"], "counted_reference")
        self.assertEqual(result["intervals"], [])

    def test_complete_denominator_refusal_and_unsupported_local_factors(self):
        doc = physical("edge-qubits")
        refused = count.interval_counts(doc, memory_bytes=MEMORY, max_sectors=2, requested_count=8)
        self.assertEqual(refused["status"], "unavailable")
        self.assertEqual(refused["counted_sectors"], 0)
        self.assertEqual(refused["intervals"], [])
        doc = load(EXAMPLES / "binary-cell.json")
        doc["local_spaces"]["Q"]["operators"]["M"] = {"matrix": [[1, 2], [2, 3]]}
        doc["terms"] = [{"id": "general", "domain": "cells", "coefficient": 1,
                         "operators": [["Q", "M", "a"]]}]
        result = count.interval_counts(doc, memory_bytes=MEMORY, max_sectors=256, requested_count=2)
        self.assertEqual(result["status"], "unavailable")
        self.assertIn("scalar Pauli", result["reason"])
        for invalid in (True, 0, -1):
            with self.assertRaises(ValueError):
                count.interval_counts(doc, memory_bytes=MEMORY, max_sectors=invalid, requested_count=2)


if __name__ == "__main__":
    unittest.main()
