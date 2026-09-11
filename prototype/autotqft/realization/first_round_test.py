"""Scientific controls and executable ordering for the initial numerical guide."""

from copy import deepcopy
from dataclasses import replace
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from autotqft.dshworker import Worker, WorkerRefused
from autotqft.lattice.expressions import load
from autotqft.lattice.model import interpret
from autotqft.realization import spectral_window
from autotqft.realization import dense_reference as dense, numerical_program as numerical
from autotqft.realization import first_round as first
from autotqft.realization import first_round_observables as obs
from autotqft.realization.numerical_input import prepare_numerical_input
from autotqft.realization.study_handoff import reopen_numerical
from autotqft.realization import finite_size


ROOT = Path(__file__).resolve().parents[3]
EXAMPLES = ROOT / "harness/contracts/examples/lattice-v2"
POLICY = {"max_dimension": 256, "max_cells": 4, "max_runs": 3, "quality_tolerance": 1e-9,
          "first_round": first.DEFAULT}


def two_spins():
    document = load(EXAMPLES / "binary-cell.json")
    document["instance"]["shape"] = [1, 1]
    document["local_spaces"]["Q"]["operators"] = {
        "Z": {"matrix": [[1, 0], [0, -1]]}, "X": {"matrix": [[0, 1], [1, 0]]}}
    document["terms"] = [{"id": "zz", "domain": "cells", "coefficient": -1,
                          "operators": [["Q", "Z", "a"], ["Q", "Z", "b"]]}]
    return document


def spectral_summary(energies, error=0):
    return {"energies": energies, "dimension": len(energies),
            "quality": {"status": "passed_finite_matrix_checks", "ordered_energy_error_estimate": error,
                        "coverage": "complete_unreduced_finite_product_space"}}


def counted_summary(energies, q, exterior):
    """Retained scalar evidence for a complete band, with no empirical credit."""
    return {"method": "adaptive_matrix_free_block", "energies": energies,
            "window": {"status": "unresolved"},
            "quality": {"status": "passed_returned_pair_checks", "coverage": "unresolved",
                "ordered_energy_error_estimate": None, "residuals": [1e-9]*len(energies),
                "orthonormality_frobenius_error": 0., "interval_count_evidence": {
                    "frame_checks": [{"count": q, "status": "counted_subspace_numerically_checked"}],
                    "intervals": [{"count": q, "outside_lower_bound": {"rational": exterior}}]}},
            "costs": {"operator": {"conversion_operator_norm_error_estimate": 0.}}}


class FirstRoundTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def worker(self, document=None, policy=None):
        document = document or two_spins()
        source = self.root / "source.json"
        source.write_bytes(numerical.encoded(document))
        numerical.prepare_task(source, self.root / "input", policy or POLICY)
        return Worker(self.root / "run", "numerical-study", numerical_task=self.root / "input")

    def drive(self, worker):
        while True:
            guide = worker.dispatch("numerical-study.guide", {})
            action = guide["next"]
            if action is None:
                break
            worker.dispatch("numerical-study." + action["verb"], action["arguments"])
            worker.checkpoint()
            if action["verb"] == "analyze":
                break
        return json.loads(worker.numerical_session.resources["first-round.json"])

    def test_batch_rules_bind_reused_numerical_owners(self):
        worker = self.worker()
        rules = json.loads(worker.numerical_session.resources["inputs/first-round.json"])
        for name in ("numerical_program.py", "spectral_window.py", "finite_size.py"):
            self.assertEqual(rules["implementation"][name], numerical.binding((Path(__file__).parent / name).read_bytes()))

    def test_all_prefixes_error_margins_and_competing_multiplicities(self):
        result = spectral_window.screen(spectral_summary([0, 0, 0, .002, .02, 1]), first.DEFAULT)
        self.assertEqual([x["q"] for x in result["prefixes"]], list(range(1, 7)))
        self.assertIn(3, result["candidate_q"])
        self.assertNotIn(4, result["candidate_q"])
        self.assertIn(5, result["candidate_q"])
        self.assertEqual(result["prefixes"][-1]["reason"], "missing_exterior_level")
        result = spectral_window.screen(spectral_summary([0, 1e-9, 1, 2], 1e-12), first.DEFAULT)
        self.assertIn(1, result["candidate_q"])
        self.assertIn(2, result["candidate_q"])
        self.assertEqual(result["ground_cluster_at_diagnostic_resolution"], 1)
        self.assertIsNone(result["ground_state_degeneracy"])
        result = spectral_window.screen(spectral_summary([0, 1e-9, 1, 2], 1e-8), first.DEFAULT)
        self.assertNotIn(1, result["candidate_q"])

    def test_spectral_rejection_and_flat_spectrum(self):
        for energies, radius in (([0, -1], 0), ([0, float("nan")], 0), ([0, 1], -1)):
            with self.assertRaises(ValueError):
                spectral_window.screen(spectral_summary(energies, radius), first.DEFAULT)
        incomplete = spectral_summary([0, 1])
        incomplete["quality"]["coverage"] = "selected_states_only"
        with self.assertRaises(ValueError):
            spectral_window.screen(incomplete, first.DEFAULT)
        for limit in (True, 0, 1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                spectral_window.screen(spectral_summary([0, 1]), {**first.DEFAULT, "multiplet_ratio_max": limit})
        self.assertEqual(spectral_window.screen(spectral_summary([0, 0, 0]), first.DEFAULT)["candidate_q"], [])

    def test_complete_gap_intervals_preserve_error_scope_without_state_precision_credit(self):
        summary = spectral_summary([0., .001, 1., 2.], error=1e-4)
        before = deepcopy(summary)
        screened = spectral_window.screen(summary, first.DEFAULT)
        gaps = [row["gap_assessment"] for row in screened["prefixes"]]
        self.assertEqual(summary, before)
        self.assertEqual([g["q"] for g in gaps], [1, 2, 3, 4])
        self.assertTrue(all(g["spectral_prefix_supported"] for g in gaps))
        self.assertTrue(all(not g["subspace_supported"] and not g["floating_point_certified"] for g in gaps))
        self.assertAlmostEqual(gaps[1]["gap_interval_estimate"][0], .9988)
        self.assertAlmostEqual(gaps[1]["gap_interval_estimate"][1], .9992)
        self.assertIsNone(gaps[-1]["gap_interval_estimate"])
        unresolved = spectral_window.screen(spectral_summary([0., 1e-9, 1.], error=1e-8), first.DEFAULT)
        self.assertEqual(unresolved["prefixes"][0]["gap_assessment"]["gap_lower_estimate"], 0.)
        shifted = spectral_window.screen(spectral_summary([2.**40, 2.**40+1.]), first.DEFAULT)
        self.assertGreater(shifted["prefixes"][0]["gap_assessment"]["subtraction_roundoff_allowance"], 0.)

    def test_dense_and_partial_gaps_share_a_declared_conditional_series(self):
        attempts, schedule = [], []
        for length in range(4, 10):
            energies = [0., 1.+1/length, 3.]
            summary = (spectral_summary(energies, error=1e-9) if length % 2 == 0 else
                       counted_summary(energies, 2, [2, 1]))
            attempts.append({"plan": str(length), "shape": [length], "status": "computed",
                "size_role": "spectrum", "screen": spectral_window.screen(summary, first.DEFAULT)})
            schedule.append({"instance": {"shape": [length]}, "size_role": "spectrum", "availability": "ready"})
        before = deepcopy(attempts)
        assumptions = {"coordinates": [{"shape": [l], "length": l} for l in range(4, 10)],
            "models": [{"id": "declared", "powers": [1], "remainder_amplitude": 0, "remainder_power": 2}]}
        result = finite_size.size_comparison(attempts, schedule, finite_size=assumptions)
        self.assertEqual(attempts, before)
        q1 = next(s for s in result["finite_size_assessment"]["series"] if s["q"] == 1)
        self.assertEqual(q1["status"], "positive_within_declared_checks")
        self.assertTrue(all(p["status"] == "usable_finite_estimate" for p in q1["points"]))
        self.assertIsNone(result["bulk_gap"])
        self.assertIsNone(result["finite_size_assessment"]["selected_q"])
        cut = finite_size.size_comparison(attempts, schedule, finite_size={**assumptions, "max_vertices": 0})
        self.assertTrue(all(s["status"] == "unresolved_model_range_or_coverage"
                            for s in cut["finite_size_assessment"]["series"]))
        self.assertTrue(any(f["status"] == "resource_limit" for s in cut["finite_size_assessment"]["series"] for f in s["fits"]))

    def test_declared_finite_size_study_freezes_and_reopens_without_solving(self):
        # An independent product-spin gap is an integration control, not a
        # topological candidate or a scientific thermodynamic-size recommendation.
        document = two_spins()
        document["lattice"]["basis"] = document["lattice"]["basis"][:1]
        document["assignment"] = {"A": "Q"}
        document["domains"]["cells"]["members"] = ["a"]
        del document["domains"]["cells"]["patterns"][0]["members"]["b"]
        document["terms"] = [{"id": "field", "domain": "cells", "coefficient": -1,
                              "operators": [["Q", "Z", "a"]]}]
        shapes = [[l, 1] for l in range(2, 7)]
        assumptions = {"coordinates": [{"shape": s, "length": s[0]} for s in shapes],
            "models": [{"id": "constant", "powers": [], "remainder_amplitude": 0, "remainder_power": 1}]}
        policy = {**POLICY, "max_dimension": 64, "max_cells": 6, "max_runs": 5,
            "first_round": {**first.DEFAULT, "finite_size": assumptions,
                "size_plan": [{"shape": s, "role": "spectrum"} for s in shapes]}}
        worker = self.worker(document, policy)
        report = self.drive(worker)
        result = report["size_comparison"]["finite_size_assessment"]
        q1 = next(s for s in result["series"] if s["q"] == 1)
        self.assertEqual(q1["status"], "positive_within_declared_checks")
        for point in q1["points"]:
            self.assertLessEqual(point["interval"][0], 2.)
            self.assertGreaterEqual(point["interval"][1], 2.)
        self.assertIsNone(result["bulk_gap"])
        self.assertIsNone(result["selected_q"])
        session = worker.numerical_session
        rules = json.loads(session.resources["inputs/first-round.json"])
        self.assertIn("finite_size.py", rules["implementation"])
        self.assertLess(rules["order"].index("size_comparison"), rules["order"].index("conditional_gap_assessment"))
        before = {p.relative_to(self.root/"run"): p.read_bytes() for p in (self.root/"run").rglob("*") if p.is_file()}
        with patch.object(dense, "solve", side_effect=AssertionError("No archive re-solve")), \
             patch.object(finite_size, "assess", side_effect=AssertionError("No archive re-fit")):
            reopened = reopen_numerical(self.root/"run", session.document)
        self.assertEqual(json.loads(reopened["files"]["first-round.json"]), report)
        self.assertEqual(before, {p.relative_to(self.root/"run"): p.read_bytes() for p in (self.root/"run").rglob("*") if p.is_file()})

    def test_scaling_assumptions_are_validated_before_task_output_or_computation(self):
        valid = {"coordinates": [{"shape": [1, 1], "length": 1}],
            "models": [{"id": "declared", "powers": [], "remainder_amplitude": 0, "remainder_power": 1}]}
        changes = [{"drop_smallest": [1]}, {"minimum_points": 1}, {"max_vertices": -1},
            {"coordinates": [{"shape": [1, 1], "length": 0}]},
            {"models": [{"id": "declared", "powers": [1], "remainder_amplitude": 1, "remainder_power": 1}]},
            {"coordinates": [{"shape": [2, 2], "length": 1}]}]
        source = self.root/"source.json"
        source.write_bytes(numerical.encoded(two_spins()))
        for i, changeset in enumerate(changes):
            policy = {**POLICY, "first_round": {**first.DEFAULT, "finite_size": {**valid, **changeset},
                "size_plan": [{"shape": [1, 1], "role": "spectrum"}]}}
            target = self.root/f"refused-{i}"
            with self.assertRaises((ValueError, numerical.jsonschema.ValidationError)):
                numerical.prepare_task(source, target, policy)
            self.assertFalse(target.exists())
        policy["first_round"]["finite_size"] = valid
        policy["first_round"]["size_plan"][0]["role"] = "smoke"
        with self.assertRaisesRegex(ValueError, "spectrum shapes"):
            numerical.prepare_task(source, self.root/"smoke", policy)

    def test_counted_terminal_band_keeps_one_sided_gap_without_allocating_probes(self):
        summary = counted_summary([0., .001, .002], 3, [1, 2])
        original = deepcopy(summary)
        screen = spectral_window.screen(summary, first.DEFAULT, allow_empirical=True)
        terminal = screen["prefixes"][-1]
        gap = terminal["gap_assessment"]
        self.assertEqual(summary, original)
        self.assertNotIn(3, screen["candidate_q"])
        self.assertFalse(terminal["probe_allocation"])
        self.assertTrue(gap["subspace_supported"])
        self.assertEqual(gap["gap_status"], "lower_estimate_only")
        self.assertAlmostEqual(gap["gap_lower_estimate"], .498, places=7)
        self.assertIsNone(gap["gap_interval_estimate"])
        self.assertIsNone(terminal["exterior_gap"])
        self.assertIsNone(screen["ground_state_degeneracy"])
        attempts = [{"plan": "p0001", "shape": [2, 2], "status": "computed",
                     "size_role": "spectrum", "screen": screen}]
        schedule = [{"instance": {"shape": [2, 2]}, "size_role": "spectrum", "availability": "ready"}]
        series = finite_size.size_comparison(attempts, schedule)
        point = next(row for row in series["series"] if row["q"] == 3)["points"][0]
        self.assertFalse(point["candidate_at_this_size"])
        self.assertEqual(point["gap_assessment"], gap)
        self.assertIsNone(series["bulk_gap"])

    def test_counted_band_does_not_qualify_interior_vectors_or_returned_gap(self):
        summary = counted_summary([0., 0., 1e-7, 1e-7, 1.], 4, [3, 4])
        screen = spectral_window.screen(summary, first.DEFAULT, allow_empirical=True)
        interior = screen["prefixes"][1]
        self.assertTrue(interior["gap_assessment"]["spectral_prefix_supported"])
        self.assertGreater(interior["gap_assessment"]["gap_lower_estimate"], 0)
        self.assertFalse(interior["gap_assessment"]["subspace_supported"])
        self.assertFalse(interior["probe_allocation"])
        band = screen["prefixes"][3]
        self.assertGreater(band["exterior_gap"], .99)
        self.assertLess(band["gap_assessment"]["gap_lower_estimate"], .75)
        self.assertEqual(band["gap_assessment"]["gap_lower_evidence"], "counted_interval_exterior")
        summary["quality"]["interval_count_evidence"]["frame_conflict"] = True
        rejected = spectral_window.screen(summary, first.DEFAULT, allow_empirical=True)
        self.assertTrue(all(r["gap_assessment"]["gap_interval_estimate"] is None
                            for r in rejected["prefixes"]))
        self.assertFalse(any(r["probe_allocation"] for r in rejected["prefixes"]))

    def test_symmetry_breaking_is_visible_under_subspace_rotation(self):
        result = dense.solve(two_spins(), max_dimension=4, tolerance=1e-9)
        self.assertEqual(spectral_window.screen(result.summary(), first.DEFAULT)["candidate_q"], [2])
        original = obs.local_diagnostics(result, [2])["manifolds"][0]
        states = result.states.copy()
        states[:, :2] = states[:, :2] @ (np.array([[1, 1], [1, -1]])/np.sqrt(2))
        rotated = obs.local_diagnostics(replace(result, states=states), [2])["manifolds"][0]
        self.assertAlmostEqual(original["maximum_onsite_scalar_deviation"], .5)
        self.assertAlmostEqual(rotated["maximum_onsite_scalar_deviation"], .5)
        # The GHZ basis has equal diagonal expectations; the full matrices
        # still expose the local operator through its off-diagonal entries.
        projected = rotated["onsite"][0]["projected_matrix"]["real"]
        self.assertAlmostEqual(projected[0][0], projected[1][1])
        self.assertGreater(abs(projected[0][1]), .49)
        self.assertTrue(any(abs(x["connected"]-.25) < 1e-12 for x in original["connected_correlations"]))

    def test_bell_entropy_is_total_and_not_TEE_or_a_chiral_estimate(self):
        document = two_spins()
        document["terms"].append({"id": "xx", "domain": "cells", "coefficient": -1,
                                  "operators": [["Q", "X", "a"], ["Q", "X", "b"]]})
        result = dense.solve(document, max_dimension=4, tolerance=1e-9)
        measured = obs.ordinary_entanglement(result, [1])
        record = measured["regions"][0]["states"][0]
        self.assertAlmostEqual(record["entropy_nats"], math.log(2))
        np.testing.assert_allclose(record["schmidt_probabilities"], [.5, .5])
        self.assertIsNone(measured["gamma"])
        self.assertIsNone(measured["chiral_central_charge"])
        self.assertFalse(obs.local_diagnostics(result, [1])["manifolds"][0]["local_indistinguishability_test_informative"])

    def test_graded_physical_region_differs_from_ungraded_axis_permutation(self):
        document = load(EXAMPLES / "binary-cell.json")
        document["local_spaces"]["Q"]["parity"] = [1, -1]
        model = interpret(document)  # Four factors in physical order.
        state = np.zeros((16, 1), complex)
        for bits in ((0, 0, 0, 0), (0, 1, 0, 1), (1, 0, 1, 0), (1, 1, 1, 1)):
            state[int("".join(map(str, bits)), 2), 0] = .5
        actual = obs.subsystem_columns(model, state, [0, 2])[:, :, 0]
        expected = np.zeros((4, 4), complex)
        for index, amplitude in enumerate(state[:, 0]):
            b = tuple((index >> shift) & 1 for shift in (3, 2, 1, 0))
            expected[2*b[0]+b[2], 2*b[1]+b[3]] = amplitude*(-1)**(b[1]*b[2])
        np.testing.assert_array_equal(actual, expected)
        ungraded = state.reshape(2, 2, 2, 2).transpose(0, 2, 1, 3).reshape(4, 4)
        self.assertFalse(np.array_equal(actual, ungraded))
        self.assertEqual(np.linalg.matrix_rank(ungraded), 1)
        self.assertEqual(np.linalg.matrix_rank(actual), 2)
        self.assertEqual(len(obs.onsite_basis(model.spaces[model.assignment[0]])[0]), 2)

    def test_region_membership_uses_cell_coordinates_not_a_prefix_of_sites(self):
        document = load(EXAMPLES / "binary-cell.json")
        document["instance"]["shape"] = [2, 2]
        model = interpret(document)
        regions = obs.entropy_regions(model)
        self.assertEqual(len(regions), 2)
        for region in regions:
            expected = [i for i, (cell, _) in enumerate(model.geometry.factors) if cell[region["axis"]] < 1]
            self.assertEqual(region["factor_indices"], expected)
        self.assertNotEqual(regions[0]["factor_indices"], regions[1]["factor_indices"])

    def test_conditional_measurements_cannot_be_enabled_by_spectrum_or_an_entropy(self):
        facts = {"two_spatial_dimensions": True, "qualified_states": True, "covered_candidate_subspace": True}
        decisions = first.conditional_requests(facts)
        self.assertTrue(all(row["status"] == "deferred" for row in decisions))
        needed = next(row["missing"] for row in decisions if row["quantity"] == "TEE")
        ready = first.conditional_requests({**facts, **{key: True for key in needed}})
        self.assertEqual(ready[0]["status"], "ready_to_attempt")
        self.assertTrue(all(row["status"] == "deferred" for row in ready[1:]))
        with self.assertRaises(ValueError):
            first.conditional_requests({"target_rank": True})
        with self.assertRaises(ValueError):
            first.conditional_requests({"qualified_states": "yes"})

    def test_task_enforces_order_and_freezes_complete_report_with_handoff(self):
        worker = self.worker(policy={**POLICY, "max_runs": 1})
        call = lambda name, **args: worker.dispatch("numerical-study." + name, args)
        with self.assertRaises(WorkerRefused):
            call("plan", shape=[2, 2], reason="Skip the baseline.")
        with self.assertRaises(WorkerRefused):
            call("plan", parameters={"alpha": 3}, reason="Retune the candidate.")
        p = call("plan", reason="Use the declared baseline.")
        with self.assertRaises(WorkerRefused):
            call("plan", reason="Skip within-instance checks.")
        call("run", plan=p["plan"])
        report = self.drive(worker)
        observations = json.loads(worker.numerical_session.resources["runs/p0001/first-round.json"])
        self.assertEqual(observations["steps"], ["eigensystem_quality_passed", "spectral_manifolds",
                                                "local_diagnostics", "ordinary_EE_and_ES"])
        self.assertEqual(report["attempts"][0]["screen"]["candidate_q"], [2])
        self.assertNotIn("prefixes", report["attempts"][0]["screen"])
        result = reopen_numerical(self.root / "run", prepare_numerical_input(two_spins()))
        self.assertIn("first-round.json", result["files"])
        self.assertIn("runs/p0001/first-round.json", result["files"])
        (self.root / "run/numerical/runs/p0001/first-round.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "Changed"):
            reopen_numerical(self.root / "run", prepare_numerical_input(two_spins()))

    def test_handoff_refuses_omitted_first_round_report_even_with_matching_bindings(self):
        worker = self.worker(policy={**POLICY, "max_runs": 1})
        self.drive(worker)
        analysis_path = self.root / "run/numerical/analysis.json"
        analysis = json.loads(analysis_path.read_bytes())
        del analysis["first_round"]
        raw = numerical.encoded(analysis)
        analysis_path.write_bytes(raw)
        ledger_path = self.root / "run/worker/ledger.json"
        ledger = json.loads(ledger_path.read_bytes())
        ledger["numerical_study"]["analysis"] = {"resource": "analysis.json", **numerical.binding(raw)}
        ledger_path.write_bytes(numerical.encoded(ledger))
        with self.assertRaisesRegex(ValueError, "frozen first-round report is required"):
            reopen_numerical(self.root / "run", prepare_numerical_input(two_spins()))

    def test_quality_failure_stops_dependent_measurements_and_growth(self):
        worker = self.worker()
        with patch.object(dense, "solve", side_effect=dense.NumericalQualityFailed("test failure")), \
                patch.object(first, "observe", side_effect=AssertionError("must not observe")):
            report = self.drive(worker)
        self.assertEqual([item["status"] for item in report["attempts"]], ["quality_failed"])
        self.assertIn("last_attempt", report["stop_reason"])
        self.assertIsNone(report["size_comparison"]["bulk_gap"])

    def test_estimator_failure_preserves_spectrum_and_independent_entropy(self):
        result = dense.solve(two_spins(), max_dimension=4, tolerance=1e-9)
        with patch.object(obs, "local_diagnostics", side_effect=RuntimeError("private details")):
            record = first.observe(result, first.DEFAULT)
        self.assertEqual(record["spectrum"]["candidate_q"], [2])
        self.assertEqual(record["local"]["status"], "implementation_failure")
        self.assertEqual(record["entanglement"]["status"], "computed")
        self.assertNotIn("private details", json.dumps(record))

    def test_probe_budget_preserves_spectrum_and_affordable_independent_entropy(self):
        result = dense.solve(two_spins(), max_dimension=4, tolerance=1e-9)
        with patch.object(obs, "local_diagnostics", side_effect=AssertionError("must not allocate local probes")):
            record = first.observe(result, {**first.DEFAULT, "max_probe_elements": 100})
        self.assertEqual(record["spectrum"]["candidate_q"], [2])
        self.assertEqual(record["local"]["status"], "deferred_probe_budget")
        self.assertEqual(record["entanglement"]["status"], "computed")
        self.assertGreater(record["probe_allocation"]["estimated_elements"]["local"], 100)

    def test_no_model_metadata_or_target_affects_first_round(self):
        a, b = two_spins(), two_spins()
        a["id"], b["id"] = "target_one", "target_two"
        a["source_map"], b["source_map"] = {"expected": 4}, {"expected": 9}
        self.assertEqual(prepare_numerical_input(a), prepare_numerical_input(b))
        for invalid in ({**first.DEFAULT, "target_rank": 4}, {**first.DEFAULT, "version": True},
                        {**first.DEFAULT, "multiplet_ratio_max": float("nan")}):
            with self.assertRaises(Exception):
                numerical.validate_policy({**POLICY, "first_round": invalid})

    def test_standalone_cli_runs_two_sizes_without_a_model_provider(self):
        document = load(EXAMPLES / "binary-cell.json")
        document["instance"]["shape"] = [1, 1]
        source = self.root / "source.json"
        source.write_bytes(numerical.encoded(document))
        numerical.prepare_task(source, self.root / "input", POLICY)
        result = subprocess.run([sys.executable, "-B", "-m", "autotqft.realization.first_round",
                                 "--task", str(self.root / "input"), "--output", str(self.root / "run")],
                                check=True, text=True, capture_output=True)
        terminal = json.loads(result.stdout.splitlines()[-1])
        self.assertEqual(terminal["status"], "frozen")
        self.assertEqual(terminal["run_count"], 2)
        self.assertEqual(terminal["size_coverage"], "not_requested")
        self.assertEqual(terminal["computed_spectrum_sizes"], 0)
        self.assertEqual(terminal["scaling_assessment"], "not_performed")
        report = json.loads((self.root / "run/numerical/first-round.json").read_bytes())
        self.assertEqual([r["shape"] for r in report["attempts"]], [[1, 1], [2, 2]])
        self.assertEqual(report["size_comparison"]["status"], "insufficient_spectrum_sizes")
        self.assertEqual(report["size_comparison"]["size_coverage"], "not_requested")
        self.assertEqual(report["size_comparison"]["excluded_smoke_plans"], ["p0001", "p0002"])
        self.assertEqual(report["size_comparison"]["series"], [])
        self.assertIsNone(report["size_comparison"]["bulk_gap"])
        self.assertIn("declared_shape_sequence_accounted", report["stop_reason"])
        self.assertEqual(report["instance_schedule"][-1]["availability"], "cell_budget_exceeded_before_expansion")
        reopen_numerical(self.root / "run", prepare_numerical_input(document))

    def test_unavailable_stdout_preserves_all_declared_sizes_and_frozen_output(self):
        document = two_spins()
        policy = {"max_dimension": 16, "max_cells": 2, "max_runs": 2, "quality_tolerance": 1e-9,
                  "first_round": {**first.DEFAULT, "size_plan": [
                      {"shape": [1, 1], "role": "smoke"}, {"shape": [1, 2], "role": "smoke"}]}}
        source = self.root / "source.json"
        source.write_bytes(numerical.encoded(document))
        numerical.prepare_task(source, self.root / "input", policy)
        args = ["first_round", "--task", str(self.root / "input"), "--output", str(self.root / "run")]
        with patch.object(sys, "argv", args), patch("builtins.print", side_effect=BrokenPipeError("No stdout reader")):
            first.main()
        report = json.loads((self.root / "run/numerical/first-round.json").read_bytes())
        self.assertEqual([row["shape"] for row in report["attempts"]], [[1, 1], [1, 2]])
        self.assertTrue(all(row["status"] == "computed" for row in report["attempts"]))
        reopen_numerical(self.root / "run", prepare_numerical_input(document))

    def test_large_scientific_size_requirements_are_not_replaced_by_smoke(self):
        plan = [{"shape": [2, 2], "role": "smoke"}] + [
            {"shape": shape, "role": "spectrum"} for shape in ([3, 3], [3, 4], [4, 4])]
        worker = self.worker(load(EXAMPLES / "edge-qubits.json"),
                             {**POLICY, "max_cells": 16, "first_round": {**first.DEFAULT, "size_plan": plan}})
        with patch.object(dense, "solve", wraps=dense.solve) as solve:
            report = self.drive(worker)
        self.assertEqual(solve.call_count, 1)
        self.assertEqual([r["dimension"] for r in report["instance_schedule"]], [256, 262144, 16777216, 4294967296])
        self.assertEqual([r["availability"] for r in report["instance_schedule"]],
                         ["ready", "dimension_budget_exceeded", "dimension_budget_exceeded", "dimension_budget_exceeded"])
        comparison = report["size_comparison"]
        self.assertEqual(comparison["requested_spectrum_sizes"], 3)
        self.assertEqual(comparison["computed_spectrum_sizes"], 0)
        self.assertEqual(comparison["size_coverage"], "incomplete")
        self.assertEqual(comparison["excluded_smoke_plans"], ["p0001"])
        self.assertIsNone(comparison["bulk_gap"])

    def test_explicit_scientific_role_does_not_certify_small_size_scaling(self):
        document = two_spins()
        source = self.root / "source.json"
        source.write_bytes(numerical.encoded(document))
        plan = [{"shape": [1, 1], "role": "spectrum"}, {"shape": [2, 1], "role": "spectrum"}]
        plan_path = self.root / "size-plan.json"
        plan_path.write_bytes(numerical.encoded(plan))
        subprocess.run([sys.executable, "-B", "-m", "autotqft.realization.numerical_program",
                        "--model", str(source), "--output", str(self.root / "input"),
                        "--max-dimension", "16", "--max-cells", "2", "--max-runs", "2",
                        "--quality-tolerance", "1e-9", "--first-round", "--size-plan", str(plan_path)],
                       check=True, text=True, capture_output=True)
        worker = Worker(self.root / "run", "numerical-study", numerical_task=self.root / "input")
        report = self.drive(worker)
        comparison = report["size_comparison"]
        self.assertEqual(comparison["status"], "raw_series_available")
        self.assertEqual(comparison["size_coverage"], "declared_sizes_completed")
        self.assertEqual(comparison["computed_spectrum_sizes"], 2)
        self.assertEqual(comparison["excluded_smoke_plans"], [])
        self.assertTrue(comparison["series"])
        self.assertEqual(comparison["scaling_assessment"], "not_performed")
        self.assertIsNone(comparison["topological_GSD"])
        self.assertIsNone(comparison["bulk_gap"])
        geometry = comparison["geometry"]
        self.assertEqual(geometry["periodic_axes"], document["instance"]["periodic"])
        self.assertEqual(len(geometry["uniform_growth_families"]), 2)
        self.assertEqual(geometry["fixed_transverse_extent_families"][0]["varying_axis"], 0)
        self.assertEqual(geometry["correlation_length_separation"], "not_assessed")
        reopened = reopen_numerical(self.root / "run", prepare_numerical_input(document))
        self.assertEqual(json.loads(reopened["files"]["plans/p0001/request.json"])["size_role"], "spectrum")

    def test_geometry_preserves_orientation_parity_and_unfulfilled_sizes(self):
        document = two_spins()
        document["lattice"]["vectors"] = [[3, 0], [1, 2]]
        shapes = [(2, 2), (2, 3), (4, 6), (3, 2), (2, 4), (3, 3), (4, 4)]
        computed = {(2, 3), (3, 2), (2, 4), (3, 3)}
        schedule = [{"instance": {"shape": list(s)},
                     "size_role": "smoke" if i == 0 else "spectrum",
                     "availability": "ready" if s in computed else "dimension_budget_exceeded"}
                    for i, s in enumerate(shapes)]
        geometry = finite_size.geometry_comparison(document, schedule, computed | {(2, 2)})
        families = {tuple(f["cell_shape_ratio"]): f for f in geometry["uniform_growth_families"]}
        self.assertEqual(families[(2, 3)]["requested_shapes"], [[2, 3], [4, 6]])
        self.assertEqual(families[(2, 3)]["computed_shapes"], [[2, 3]])
        self.assertEqual(families[(3, 2)]["computed_shapes"], [[3, 2]])
        self.assertEqual(families[(1, 1)]["computed_scales"], [3])
        self.assertEqual(families[(1, 1)]["computed_parities"], [[1, 1]])
        spans = geometry["points"][0]["cell_domain_axis_spans"]
        np.testing.assert_allclose(spans, [6, 3 * math.sqrt(5)])
        self.assertTrue(any(s["computed_shapes"] == [[2, 3], [2, 4]] and s["varying_axis"] == 1
                            for s in geometry["fixed_transverse_extent_families"]))
        self.assertEqual(geometry["hamiltonian_symmetry_assessment"], "not_performed")
        self.assertEqual(geometry["commensurability_assessment"], "not_performed")

    def test_series_retains_broad_prefixes_missing_windows_and_error_scope(self):
        a = spectral_window.screen(spectral_summary([0, .001, 1, 2], error=1e-6), first.DEFAULT)
        b = spectral_window.screen(spectral_summary([0, .8, 1, 2], error=1e-6), first.DEFAULT)
        partial = {"candidate_q": [1], "coverage": "unresolved", "prefix_basis": "returned_eigenpairs_only",
                   "prefixes": [{"q": 1, "splitting": 0, "exterior_gap": None,
                                 "residual_conversion_margin": 1e-8, "probe_allocation": False}]}
        attempts = [{"plan": "p000%d" % i, "shape": [i, i], "status": "computed",
                     "size_role": "spectrum", "screen": screen}
                    for i, screen in enumerate((a, b, partial), 1)]
        schedule = [{"instance": {"shape": [i, i]}, "size_role": "spectrum",
                     "availability": "ready" if i < 4 else "memory_unavailable"} for i in range(1, 5)]
        result = finite_size.size_comparison(attempts, schedule, two_spins())
        q2 = next(row for row in result["series"] if row["q"] == 2)
        self.assertEqual([p["candidate_at_this_size"] for p in q2["points"]], [True, False])
        self.assertAlmostEqual(q2["points"][0]["splitting_plus_error"], .001002)
        self.assertAlmostEqual(q2["points"][0]["exterior_gap_minus_error"], .998998)
        self.assertEqual([p["reason"] for p in q2["missing_points"]],
                         ["returned_window_does_not_reach_prefix", "spectrum_not_computed"])
        q1_last = next(row for row in result["series"] if row["q"] == 1)["points"][-1]
        self.assertEqual(q1_last["coverage"], "unresolved")
        self.assertNotIn("exterior_gap_minus_error", q1_last)
        self.assertEqual(result["geometry"]["uniform_growth_families"][0]["computed_parities"], [[1, 1], [0, 0]])
        self.assertIsNone(result["bulk_gap"])
        self.assertEqual(result["scaling_assessment"], "not_performed")

    def test_run_limit_keeps_ready_scientific_sizes_unfulfilled(self):
        plan = [{"shape": [1, 1], "role": "smoke"}, {"shape": [2, 1], "role": "spectrum"}]
        worker = self.worker(policy={**POLICY, "max_runs": 1, "first_round": {**first.DEFAULT, "size_plan": plan}})
        report = self.drive(worker)
        self.assertEqual(report["instance_schedule"][1]["availability"], "ready")
        self.assertEqual(report["instance_schedule"][1]["execution"], "not_attempted")
        self.assertEqual(report["size_comparison"]["size_coverage"], "incomplete")
        self.assertEqual(report["stop_reason"], "declared_run_budget_exhausted")

    def test_size_plan_rejects_ambiguous_roles_shapes_and_target_fields(self):
        source = self.root / "source.json"
        source.write_bytes(numerical.encoded(two_spins()))
        bad_plans = [[], [{"shape": [1, 1], "role": "smoke"}, {"shape": [1, 1], "role": "spectrum"}],
                     [{"shape": [1], "role": "spectrum"}], [{"shape": [1, 1], "role": "validated_phase"}],
                     [{"shape": [1, 1], "role": "spectrum", "target_q": 4}],
                     [{"shape": [1, 1], "role": "spectrum"}, {"shape": [2, 1], "role": "smoke"}]]
        for i, plan in enumerate(bad_plans):
            with self.subTest(plan=plan), self.assertRaises((ValueError, numerical.jsonschema.ValidationError)):
                numerical.prepare_task(source, self.root / ("bad-%d" % i),
                                       {**POLICY, "first_round": {**first.DEFAULT, "size_plan": plan}})
            self.assertFalse((self.root / ("bad-%d" % i)).exists())

    def test_toric_reference_is_locally_scalar_but_not_admitted_as_a_phase(self):
        document = load(EXAMPLES / "edge-qubits.json")
        result = dense.solve(document, max_dimension=256, tolerance=1e-9)
        measured = first.observe(result, first.DEFAULT)
        self.assertEqual(measured["spectrum"]["candidate_q"], [4])
        self.assertLess(measured["local"]["manifolds"][0]["maximum_onsite_scalar_deviation"], 1e-12)
        self.assertIsNone(measured["entanglement"]["gamma"])

    def test_preflight_records_unaffordable_sizes_without_assembly(self):
        worker = self.worker(policy={**POLICY, "max_dimension": 4, "max_cells": 9})
        with patch.object(dense, "solve", wraps=dense.solve) as solve:
            report = self.drive(worker)
        self.assertEqual(solve.call_count, 1)
        self.assertEqual([r["availability"] for r in report["instance_schedule"]],
                         ["ready", "dimension_budget_exceeded", "dimension_budget_exceeded"])
        self.assertEqual(len(report["attempts"]), 1)

    def test_unsupported_baseline_has_an_explicit_no_execution_result(self):
        document = load(EXAMPLES / "ordinary-boson.json")
        worker = self.worker(document, {**POLICY, "max_cells": 100})
        report = worker.dispatch("numerical-study.guide", {})
        self.assertIsNone(report["next"])
        self.assertEqual(report["attempts"], [])
        self.assertTrue(all(r["availability"] == "infinite_local_space_requires_projection"
                            for r in report["instance_schedule"]))


if __name__ == "__main__":
    unittest.main()
