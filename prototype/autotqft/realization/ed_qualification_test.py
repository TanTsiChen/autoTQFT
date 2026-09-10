"""Complete-spectrum adversaries for the actual iterative ED and gap policy.

The fixed finite cohort measures false acceptance and useful recovery. It is
not a statistical estimate of an implementation-wide missed-state probability.
Only the Hamiltonian factory is replaced; native eigensolvers, independent
starts, window growth, complement probes and gap assessment all execute.
"""

from unittest.mock import patch
import unittest
from contextlib import redirect_stdout
from copy import deepcopy
import io
import json
from pathlib import Path
import tempfile

import numpy as np

from autotqft.lattice import load
from autotqft.lattice.model import interpret
from autotqft.realization import ed_qualification as qualification, low_energy as low, low_energy_run, spectral_window
from autotqft.realization.matrix_free import Hamiltonian
from autotqft.realization.matrix_free_test import EXAMPLES


class EDQualificationTest(unittest.TestCase):
    def check_spectrum(self, exact, *, required=(), forbidden=False):
        document = load(EXAMPLES / "edge-qubits.json")
        model = interpret(document)
        n = model.dimension
        self.assertEqual(n, len(exact))
        for seed in range(4):
            with self.subTest(seed=seed, complex=bool(seed % 2)):
                rng = np.random.default_rng(8099+seed)
                rotation = rng.normal(size=(n, n))
                if seed % 2:
                    rotation = rotation+1j*rng.normal(size=(n, n))
                basis = np.linalg.qr(rotation)[0]
                matrix = (basis*exact) @ basis.conj().T
                operator = Hamiltonian(model, {}, {"status":"exact", "method":"complete_synthetic_control"},
                    memory_bytes=2**30, chunk_rows=n, observer=None)
                operator.dtype = matrix.dtype
                operator.norm_bound = float(max(abs(exact)))
                operator._matmat = lambda v: matrix @ v
                operator.diagonal = lambda: np.diag(matrix).real.copy()
                with patch.object(low, "compile_hamiltonian", return_value=operator):
                    result = low.solve_matrix_free(document, initial_count=2, minimum_count=8,
                        max_count=24, memory_bytes=2**30, max_iterations=160, subspace_max_basis=128,
                        seed=seed, solver="adaptive", count_max_sectors=0)
                summary = result.summary()
                spectral_window.validate(summary)
                supported = []
                for row in spectral_window.gap_report(summary)["prefixes"]:
                    if not row["subspace_supported"]:
                        continue
                    q = row["q"]
                    supported.append(q)
                    self.assertNotEqual(exact[q-1], exact[q], "A qualified boundary cut an exact multiplet.")
                    np.testing.assert_allclose(result.energies[:q], exact[:q], atol=1e-6, rtol=0)
                    states = result.states[:, :q]
                    leakage = np.linalg.norm(states-basis[:, :q] @ (basis[:, :q].conj().T @ states), "fro")
                    self.assertLess(leakage, 1e-4)
                    interval = row["gap_interval_estimate"]
                    if interval is not None:
                        truth = float(exact[q]-exact[q-1])
                        self.assertLessEqual(interval[0], truth+1e-12)
                        self.assertGreaterEqual(interval[1]+1e-12, truth)
                self.assertTrue(set(required) <= set(supported), "All-unresolved is not useful recovery.")
                if forbidden:
                    self.assertEqual(supported, [])

    def test_twenty_fold_ground_cluster_grows_past_the_initial_window(self):
        self.check_spectrum(np.r_[np.zeros(20), np.linspace(.5, 5, 236)], required=(20,))

    def test_ground_cluster_larger_than_the_budget_never_becomes_a_smaller_manifold(self):
        self.check_spectrum(np.r_[np.zeros(30), np.linspace(.5, 5, 226)], forbidden=True)

    def test_nested_manifolds_preserve_multiple_possible_boundaries(self):
        self.check_spectrum(np.r_[np.linspace(0, .0001, 3), np.linspace(.001, .002, 5),
            np.linspace(.02, .03, 8), np.linspace(1, 5, 240)], required=(3, 8))

    def test_large_first_gap_does_not_stop_observation_at_one_state(self):
        self.check_spectrum(np.r_[-100., np.linspace(0, .01, 15), np.linspace(1, 5, 240)], required=(1, 8))

    def test_large_excited_multiplet_is_not_an_invented_closing_gap(self):
        self.check_spectrum(np.r_[np.linspace(0, .01, 8), np.ones(32), np.linspace(1.00001, 5, 216)], required=(8,))

    def test_small_energy_units_remain_unresolved_at_the_declared_absolute_resolution(self):
        self.check_spectrum(1e-10*np.r_[np.zeros(4), np.linspace(1, 5, 252)], forbidden=True)

    def test_large_energy_origin_does_not_hide_the_missing_resolution(self):
        self.check_spectrum(1e8+np.r_[np.zeros(4), np.linspace(.0001, 1, 252)], forbidden=True)


class GeneratedQualificationTest(unittest.TestCase):
    def test_generator_reproduces_full_inputs_and_varies_structures(self):
        hashes = set()
        for family in qualification.FAMILIES:
            first = qualification.make_case(family, 13, 6)
            again = qualification.make_case(family, 13, 6)
            self.assertEqual(first["matrix_sha256"], again["matrix_sha256"])
            self.assertEqual(first["document"], again["document"])
            hashes.add(first["matrix_sha256"])
        self.assertEqual(len(hashes), len(qualification.FAMILIES))

    def test_random_local_models_match_independent_complete_kronecker_actions(self):
        from autotqft.realization.matrix_free import compile_hamiltonian
        for family in qualification.PAULI_FAMILIES:
            for seed in (0, 1):
                case = qualification.make_case(family, seed, 6)
                operator = compile_hamiltonian(case["document"], memory_bytes=2**30)
                np.testing.assert_allclose(operator @ np.eye(64), case["matrix"], atol=1e-13, rtol=0)

    def test_biased_generic_subspace_keeps_energies_but_cannot_claim_state_accuracy(self):
        case = qualification.make_case("closing_gap", 1, 7, fault="biased_boundary")
        result, summary = qualification.run_case(case)
        self.assertEqual(result["status"], "passed", result["errors"])
        rows = result["gap_report"]["prefixes"]
        self.assertTrue(rows[1]["spectral_prefix_supported"])
        self.assertFalse(rows[1]["subspace_supported"])
        self.assertTrue(rows[2]["subspace_supported"])
        self.assertGreater(summary["quality"]["prefix_precision"]["checks"][1]["leakage_frobenius_estimate"], 1e-5)
        low_energy_run.validate_prefix_evidence(summary)
        corrupted = deepcopy(summary)
        corrupted["quality"]["prefix_precision"]["checks"][1]["status"] = "passed"
        with self.assertRaisesRegex(ValueError, "Subspace precision"):
            low_energy_run.validate_prefix_evidence(corrupted)
        corrupted = deepcopy(summary)
        corrupted["quality"]["stability"]["observed_prefixes"][1]["evidence"]["spectral_candidate"] = False
        with self.assertRaisesRegex(ValueError, "separate spectrum"):
            low_energy_run.validate_prefix_evidence(corrupted)

    def test_omitting_the_same_lowest_state_is_challenged_across_generated_models(self):
        for seed in (0, 1):
            case = qualification.make_case("degenerate", seed, 7, fault="omit_lowest")
            result, _ = qualification.run_case(case)
            self.assertEqual(result["status"], "passed", result["errors"])
            self.assertFalse(result["accepted_counts"])

    def test_counted_physical_models_use_the_same_independent_oracle_checks(self):
        case = qualification.make_case("local_fields", 2, 8, count_physical=True)
        result, summary = qualification.run_case(case)
        self.assertEqual(result["status"], "passed", result["errors"])
        self.assertTrue(result["accepted_counts"])
        self.assertTrue(summary["quality"]["interval_count_evidence"]["intervals"])
        synthetic = qualification.make_case("degenerate", 0, 7, count_physical=True)
        self.assertEqual(synthetic["options"]["count_max_sectors"], 0)

    def test_small_exact_count_cannot_stop_the_declared_broader_observation(self):
        case = qualification.make_case("ising_disorder", 2, 7, count_physical=True)
        result, summary = qualification.run_case(case)
        self.assertEqual(result["status"], "passed", result["errors"])
        self.assertTrue({2, 4, 8} <= set(result["accepted_counts"]))
        self.assertGreaterEqual(summary["window"]["search_assessment"]["checked_prefix_count"], 8)
        self.assertEqual(summary["quality"]["interval_count_evidence"]["intervals"][0]["count"], 2)
        changed = deepcopy(summary)
        changed["window"]["counted_minimum_count"] = 1
        with self.assertRaises(ValueError):
            low_energy_run.validate_prefix_evidence(changed)

    def test_last_coarse_window_recovers_a_comparison_before_the_method_ceiling(self):
        case = qualification.make_case("first_gap", 100, 6)
        result, summary = qualification.run_case(case)
        self.assertEqual(result["status"], "passed", result["errors"])
        self.assertIn(1, result["accepted_counts"])
        self.assertEqual(result["returned_count"], case["options"]["max_count"])
        self.assertTrue(any(a["requested_count"] == 4 and a["method"] == "block_residual_rayleigh_ritz"
                            for a in summary["attempts"]))
        self.assertTrue(all(a["requested_count"] <= 6 for a in summary["attempts"]))
        self.assertEqual(summary["window"]["search_assessment"]["status"], "partially_checked")
        self.assertFalse(summary["window"]["search_assessment"]["whole_observation_window_checked"])
        low_energy_run.validate_prefix_evidence(summary)

    def test_counted_initial_jump_reserves_comparison_for_the_broader_observation(self):
        case = qualification.make_case("ising_disorder", 203, 6, count_physical=True)
        result, summary = qualification.run_case(case)
        self.assertEqual(result["status"], "passed", result["errors"])
        self.assertTrue({2, 4} <= set(result["accepted_counts"]))
        self.assertEqual(summary["window"]["initial_allocation"]["effective_count"], 4)
        self.assertEqual(summary["window"]["initial_allocation"]["reason"], "exact_count_with_reserved_comparison_width")
        self.assertEqual(result["returned_count"], 6)
        self.assertTrue(all(a["requested_count"] <= case["options"]["max_count"] for a in summary["attempts"]))
        low_energy_run.validate_prefix_evidence(summary)

    def test_arithmetic_floor_and_explicit_precision_allocation_are_separate_controls(self):
        fixed = qualification.make_case("energy_scale", 0, 7)
        self.assertEqual(fixed["options"]["tolerance"], 1e-8)
        self.assertEqual(fixed["recovery_expectation"]["status"], "reference_does_not_meet_requested_pair_accuracy")
        allocated = qualification.make_case("energy_scale", 0, 7, precision_policy="arithmetic_floor")
        self.assertEqual(fixed["matrix_sha256"], allocated["matrix_sha256"])
        self.assertEqual(allocated["recovery_expectation"]["status"], "required")
        self.assertEqual(allocated["options"]["subspace_tolerance"], fixed["options"]["subspace_tolerance"])
        result, _ = qualification.run_case(allocated)
        self.assertEqual(result["status"], "passed", result["errors"])

    def test_campaign_retains_failures_and_completes_the_declared_denominator(self):
        with tempfile.TemporaryDirectory() as root, redirect_stdout(io.StringIO()):
            output = Path(root)/"campaign"
            with patch.object(qualification, "run_case", side_effect=[ValueError("injected failure"),
                    ({"status": "passed", "errors": []}, {})]):
                result = qualification.campaign(output, families=["closing_gap"], seeds=iter([0, 1]), qubits=[6])
            self.assertEqual(result["planned"], 2)
            self.assertEqual(result["completed"], 2)
            self.assertEqual([r["status"] for r in result["cases"]], ["failed", "passed"])
            self.assertTrue((output/"closing_gap-q6-s0.oracle.npz").exists())
            failed = json.loads((output/"closing_gap-q6-s0.json").read_text())
            self.assertEqual(failed["options"]["tolerance"], 1e-8)
            self.assertTrue(failed["matrix_sha256"])
            self.assertIn("required_counts", failed)
            self.assertEqual(json.loads((output/"plan.json").read_text())["seeds"], [0, 1])
            with self.assertRaises(FileExistsError):
                qualification.campaign(output, families=["closing_gap"], seeds=[0], qubits=[6])

    def test_comparison_cannot_call_changed_accuracy_or_all_unresolved_a_repair(self):
        with tempfile.TemporaryDirectory() as root, redirect_stdout(io.StringIO()):
            before, after = Path(root)/"before", Path(root)/"after"
            for path, status in [(before, "failed"), (after, "passed")]:
                record = {"status": status, "errors": [{"kind": "inaccurate_accepted_subspace", "q": 2}] if status == "failed" else [],
                          "accepted_counts": [2, 3] if status == "failed" else [3], "required_counts": [],
                          "solve_costs": {"total_seconds": 1.}}
                with patch.object(qualification, "run_case", return_value=(record, {})):
                    qualification.campaign(path, families=["closing_gap"], seeds=[0], qubits=[6])
            comparison = qualification.compare_campaigns(before, after)
            self.assertTrue(comparison["eligible_for_disjoint_validation"])
            self.assertEqual(comparison["repaired_cases"], ["closing_gap-q6-s0"])
            path = after/"closing_gap-q6-s0.json"
            changed = json.loads(path.read_text())
            original = deepcopy(changed)
            changed["fault"] = "omit_lowest"
            path.write_text(json.dumps(changed))
            comparison = qualification.compare_campaigns(before, after)
            self.assertEqual(comparison["status"], "comparison_scope_changed")
            changed = original
            changed["accepted_counts"] = []
            path.write_text(json.dumps(changed))
            comparison = qualification.compare_campaigns(before, after)
            self.assertFalse(comparison["eligible_for_disjoint_validation"])
            self.assertEqual(comparison["regressions"][0]["reason"], "all_previously_correct_subspaces_lost")
            changed["options"]["tolerance"] *= 2
            path.write_text(json.dumps(changed))
            comparison = qualification.compare_campaigns(before, after)
            self.assertEqual(comparison["status"], "comparison_scope_changed")
            self.assertFalse(comparison["eligible_for_disjoint_validation"])


if __name__ == "__main__":
    unittest.main()
