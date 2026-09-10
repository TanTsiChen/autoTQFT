"""Complete pilots, partial frames, blind history and persistent role controls."""

from copy import deepcopy
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from autotqft.dshworker import Worker
from autotqft.lattice.expressions import load
from autotqft.realization import dense_reference as dense, first_round as first
from autotqft.realization import low_energy as low, numerical_program as numerical
from autotqft.realization import numerical_jobs as jobs
from autotqft.realization import numerical_jobs_test as execution_controls
from autotqft.realization.study_handoff import reopen_numerical


EXAMPLES = Path(__file__).resolve().parents[3] / "harness/contracts/examples/lattice-v2"
blind_history = execution_controls.blind_history
POLICY = {"max_dimension": 256, "max_cells": 4, "max_runs": 2, "quality_tolerance": 1e-8,
          "low_energy": {"dense_pilot_max_dimension": 16, "initial_count": 2,
                         "max_count": 24, "memory_bytes": 512 * 2**20},
          "first_round": {**first.DEFAULT, "size_plan": [
              {"shape": [2, 1], "role": "smoke"}, {"shape": [4, 1], "role": "spectrum"}]}}


def noncommuting_model():
    document = load(EXAMPLES / "binary-cell.json")
    document["local_spaces"]["Q"]["operators"]["X"] = {"matrix": [[0, 1], [1, 0]]}
    document["terms"].append({"id": "transverse", "domain": "cells", "coefficient": {"rational": [1, 5]},
                               "operators": [["Q", "X", "a"]]})
    document["id"] = "RESTRICTED_TARGET_CANARY"
    return document


def finish(worker):
    while True:
        report = worker.dispatch("numerical-study.guide", {})
        action = report["next"]
        if action is None:
            break
        worker.dispatch("numerical-study." + action["verb"], action["arguments"])
        worker.checkpoint()
        if action["verb"] == "analyze":
            break
    return report


class PartialStudyTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "source.json"
        self.source.write_bytes(numerical.encoded(noncommuting_model()))

    def worker(self, name, policy=None, history=None):
        task = self.root / (name + "-task")
        numerical.prepare_task(self.source, task, policy or POLICY, history=history)
        return Worker(self.root / name, "numerical-study", numerical_task=task)

    def test_complete_pilot_drives_partial_plan_and_preserves_the_archive(self):
        worker = self.worker("mixed")
        with patch.object(dense, "solve", wraps=dense.solve) as solve, contextlib.redirect_stdout(io.StringIO()):
            report = finish(worker)
        self.assertEqual(solve.call_count, 1)
        session = worker.numerical_session
        self.assertEqual([p[1]["method"] for p in session.plans.values()],
                         ["complete_dense_reference", "matrix_free_low_energy"])
        plan = session.plans["p0002"][1]
        self.assertEqual(plan["pilot_allocation"]["status"], "planned")
        self.assertGreater(plan["solver_options"]["initial_count"], POLICY["low_energy"]["initial_count"])
        self.assertEqual(plan["pilot_inputs"][0]["summary"], session.runs["p0001"]["summary"])
        result = session.runs["p0002"]
        self.assertEqual(result["status"], "computed")
        with np.load(session.root / result["arrays"]["resource"]) as arrays:
            self.assertEqual(set(arrays.files), {"energies", "states"})
            self.assertLess(arrays["states"].shape[1], arrays["states"].shape[0])
        reopened = reopen_numerical(worker.run_root, session.document)
        self.assertIn(result["low_energy_archive"]["resource"], reopened["files"])
        numerical.validate_history(blind_history(reopened, session.document), session.document)
        partial = json.loads(session.resources[result["first_round"]["resource"]])["spectrum"]
        self.assertEqual(partial["coverage"], "unresolved")
        self.assertFalse(partial["lowest_indices_checked"])
        self.assertTrue(partial["candidate_q"])
        self.assertFalse(any(row["probe_allocation"] for row in partial["prefixes"]))
        self.assertEqual(report["size_comparison"]["computed_spectrum_sizes"], 1)
        self.assertEqual(report["conditional_observations_plan"], "p0002")
        for item in report["conditional_observations"]:
            if item["quantity"] in ("S", "T_or_modular_word"):
                self.assertIn("covered_candidate_subspace", item["missing"])
        for series in report["size_comparison"]["series"]:
            self.assertEqual(series["points"][0]["coverage"], "unresolved")
            self.assertNotIn("splitting_gap_ratio_with_error", series["points"][0])
        self.assertNotIn(b"RESTRICTED_TARGET_CANARY", b"\n".join(session.resources.values()))

    def test_history_pilot_reuse_does_not_reload_arrays_or_solve_again(self):
        policy = deepcopy(POLICY)
        policy["first_round"]["size_plan"] = policy["first_round"]["size_plan"][:1]
        first = self.worker("pilot", policy)
        with contextlib.redirect_stdout(io.StringIO()):
            finish(first)
        history = blind_history(reopen_numerical(first.run_root, first.numerical_session.document), first.numerical_session.document)
        policy["first_round"]["size_plan"] = [{"shape": [4, 1], "role": "spectrum"}]
        second = self.worker("followup", policy, history)
        action = second.dispatch("numerical-study.guide", {})["next"]
        with patch.object(np, "load", side_effect=AssertionError("metadata-only pilot planning")), \
             patch.object(dense, "solve", side_effect=AssertionError("must reuse the completed pilot")):
            plan = second.dispatch("numerical-study.plan", action["arguments"])
        self.assertEqual(plan["pilot_allocation"]["status"], "planned")
        self.assertTrue(plan["pilot_inputs"][0]["summary"]["resource"].startswith("history/s0001/"))

    def test_optional_padding_preserves_observed_counts_and_blind_history(self):
        policy = deepcopy(POLICY)
        policy["low_energy"]["block_padding"] = 2
        worker = self.worker("padded", policy)
        with contextlib.redirect_stdout(io.StringIO()):
            finish(worker)
        session = worker.numerical_session
        request = session.plans["p0002"][1]
        self.assertEqual(request["solver_options"]["block_padding"], 2)
        result = session.runs["p0002"]
        self.assertEqual(result["status"], "computed")
        summary = json.loads(session.resources[result["summary"]["resource"]])
        self.assertEqual(summary["returned_count"], len(summary["energies"]))
        self.assertEqual(summary["quality"]["coverage"], "unresolved")
        for attempt in summary["attempts"]:
            self.assertEqual(attempt["working_count"], attempt["requested_count"] + 2)
            self.assertEqual(attempt["returned_count"], attempt["requested_count"])
        with patch.object(np, "load", side_effect=AssertionError("metadata-only history")), \
             patch.object(low, "lobpcg", side_effect=AssertionError("must not solve")):
            reopened = reopen_numerical(worker.run_root, session.document)
            numerical.validate_history(blind_history(reopened, session.document), session.document)
        self.assertNotIn(b"RESTRICTED_TARGET_CANARY", b"\n".join(session.resources.values()))

    def test_padding_policy_rejects_noninteger_and_negative_allocations(self):
        for value in (-1, True, 1.5, 2.0):
            policy = deepcopy(POLICY)
            policy["low_energy"]["block_padding"] = value
            with self.subTest(value=value), self.assertRaises((ValueError, numerical.jsonschema.ValidationError)):
                self.worker("invalid-padding", policy)

    def test_memory_preflight_retains_unaffordable_shapes_without_solving(self):
        policy = deepcopy(POLICY)
        policy.update(memory_bytes=129 * 2**20, max_dimension=65536, max_cells=8)
        policy["low_energy"]["memory_bytes"] = policy["memory_bytes"]
        policy["first_round"]["size_plan"] = [
            {"shape": [2, 1], "role": "smoke"},
            {"shape": [6, 1], "role": "spectrum"},
            {"shape": [8, 1], "role": "spectrum"}]
        with patch.object(dense, "solve", side_effect=AssertionError("preflight cannot solve")), \
             patch.object(low, "compile_hamiltonian", side_effect=AssertionError("preflight cannot compile")):
            worker = self.worker("memory-preview", policy)
            report = worker.dispatch("numerical-study.guide", {})
        rows = report["instance_schedule"]
        self.assertEqual([row["instance"]["shape"] for row in rows], [[2, 1], [6, 1], [8, 1]])
        self.assertEqual(rows[0]["availability"], "ready")
        self.assertTrue(all(row["availability"] == "initial_block_memory_estimate_exceeds_allocation"
                            for row in rows[1:]))
        self.assertEqual(report["size_comparison"]["requested_spectrum_sizes"], 2)
        self.assertEqual(report["size_comparison"]["computed_spectrum_sizes"], 0)
        self.assertEqual(report["next"]["arguments"]["shape"], [2, 1])

    def test_memory_limited_dense_preference_can_use_the_declared_partial_method(self):
        policy = deepcopy(POLICY)
        policy["memory_bytes"] = 132 * 2**20
        policy["low_energy"].update(memory_bytes=policy["memory_bytes"],
                                      dense_pilot_max_dimension=256, block_padding=2)
        policy["first_round"]["size_plan"] = [{"shape": [4, 1], "role": "spectrum"}]
        worker = self.worker("dense-budget", policy)
        action = worker.dispatch("numerical-study.guide", {})["next"]
        request = worker.dispatch("numerical-study.plan", action["arguments"])
        self.assertEqual(request["method"], "matrix_free_low_energy")
        self.assertEqual(request["method_selection_reason"], "dense_pilot_memory_unavailable")
        self.assertGreater(request["dense_resource_estimate"]["estimated_peak_bytes"], policy["memory_bytes"])
        self.assertLess(request["resource_estimate"]["estimated_peak_bytes"], policy["memory_bytes"])
        with patch.object(dense, "solve", side_effect=AssertionError("must not allocate dense H")), \
             contextlib.redirect_stdout(io.StringIO()):
            finish(worker)
        self.assertEqual(worker.numerical_session.runs["p0001"]["status"], "computed")
        policy.pop("low_energy")
        schedule = first.instance_schedule(worker.numerical_session.document, policy)
        self.assertEqual(schedule[0]["availability"], "dense_memory_estimate_exceeds_allocation")

    def test_study_memory_ceiling_must_cover_the_solver_allocation(self):
        policy = deepcopy(POLICY)
        policy["memory_bytes"] = 256 * 2**20
        with self.assertRaisesRegex(ValueError, "solver memory allocation exceeds"):
            self.worker("oversized-solver", policy)

    def test_partial_metadata_cannot_drop_its_archive_or_upgrade_coverage(self):
        worker = self.worker("boundaries")
        with contextlib.redirect_stdout(io.StringIO()):
            finish(worker)
        session = worker.numerical_session
        original = session.runs["p0002"]
        for kind in ("missing_archive", "foreign_physical", "arrays", "coverage", "observations"):
            record = deepcopy(original)
            files = {name: json.loads(raw) for name, raw in session.resources.items() if name.endswith(".json")}
            if kind == "missing_archive":
                record.pop("low_energy_archive")
            elif kind == "foreign_physical":
                files["runs/p0002/low-energy/physical.json"]["instance"]["shape"] = [2, 1]
            elif kind == "arrays":
                record["arrays"]["sha256"] = "0" * 64
            elif kind == "coverage":
                files[record["summary"]["resource"]]["quality"]["coverage"] = "numerically_checked_lowest_prefix"
            else:
                files[record["first_round"]["resource"]]["spectrum"]["lowest_indices_checked"] = True
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                numerical.read_result(record, lambda ref: None if ref["resource"].endswith(".npz") else files[ref["resource"]],
                                      session.plans["p0002"][0])

    def test_incompatible_pilots_and_unaffordable_windows_are_explicit(self):
        worker = self.worker("pilot-only")
        with contextlib.redirect_stdout(io.StringIO()):
            for verb in ("plan", "run"):
                action = worker.dispatch("numerical-study.guide", {})["next"]
                worker.dispatch("numerical-study." + verb, action["arguments"])
        session = worker.numerical_session
        pilot = {"physical": session.plans["p0001"][0],
                 "summary": json.loads(session.resources[session.runs["p0001"]["summary"]["resource"]]),
                 "references": {}}
        target = deepcopy(session.document)
        target["instance"]["shape"] = [3, 1]
        allocation = first.method_request(target, POLICY, [pilot])
        self.assertEqual(allocation["incompatible_pilots"], 1)
        self.assertEqual(allocation["pilot_allocation"]["reason"], "no_compatible_complete_pilot")
        target["instance"]["shape"] = [4, 1]
        horizon_policy = deepcopy(POLICY)
        horizon_policy["low_energy"]["minimum_count"] = 2
        horizon = first.method_request(target, horizon_policy, [pilot])
        self.assertEqual(horizon["configured_minimum_count"], 2)
        self.assertEqual(horizon["solver_options"]["minimum_count"], horizon["solver_options"]["initial_count"])
        self.assertGreater(horizon["solver_options"]["minimum_count"], 2)
        policy = deepcopy(POLICY)
        policy["low_energy"].update(initial_count=1, max_count=1)
        allocation = first.method_request(target, policy, [pilot])
        self.assertEqual(allocation["availability"], "pilot_window_exceeds_allocation")
        self.assertGreater(allocation["pilot_allocation"]["desired_count"], 1)
        pilot["summary"]["energies"] = [0.0] * pilot["summary"]["dimension"]
        allocation = first.method_request(target, POLICY, [pilot])
        self.assertEqual(allocation["availability"], "pilot_has_no_isolated_prefix")
        self.assertIsNone(allocation["pilot_allocation"]["desired_count"])

    def test_nonconvergence_retains_failed_states_summary_and_history(self):
        policy = deepcopy(POLICY)
        policy["first_round"]["size_plan"] = [{"shape": [4, 1], "role": "spectrum"}]
        policy["low_energy"]["max_iterations"] = 1
        worker = self.worker("failed", policy)
        with contextlib.redirect_stdout(io.StringIO()):
            report = finish(worker)
        result = worker.numerical_session.runs["p0001"]
        self.assertEqual(result["status"], "quality_failed")
        summary = json.loads(worker.numerical_session.resources[result["summary"]["resource"]])
        self.assertEqual(summary["returned_count"], 0)
        self.assertTrue(summary["attempts"])
        self.assertEqual(report["size_comparison"]["computed_spectrum_sizes"], 0)
        reopened = reopen_numerical(worker.run_root, worker.numerical_session.document)
        history = blind_history(reopened, worker.numerical_session.document)
        numerical.validate_history(history, worker.numerical_session.document)
        self.assertEqual(history["studies"][0]["attempts"][0]["status"], "quality_failed")

    def test_partial_only_study_does_not_qualify_modular_subspace(self):
        policy = deepcopy(POLICY)
        policy["first_round"]["size_plan"] = [{"shape": [4, 1], "role": "spectrum"}]
        policy["low_energy"]["allow_empirical_observables"] = True
        worker = self.worker("empirical", policy)
        with contextlib.redirect_stdout(io.StringIO()):
            report = finish(worker)
        for item in report["conditional_observations"]:
            if item["quantity"] in ("S", "T_or_modular_word"):
                self.assertIn("covered_candidate_subspace", item["missing"])
        result = worker.numerical_session.runs["p0001"]
        observations = json.loads(worker.numerical_session.resources[result["first_round"]["resource"]])
        self.assertEqual(observations["spectrum"]["prefix_basis"], "empirical_block_stability_only")
        self.assertTrue(any(r["probe_allocation"] for r in observations["spectrum"]["prefixes"]))
        self.assertNotEqual(observations["local"]["status"], "deferred_no_isolated_prefix")

    def test_memory_and_method_refusals_stay_nonresults(self):
        for kind in ("memory", "method"):
            policy = deepcopy(POLICY)
            policy["first_round"]["size_plan"] = [{"shape": [2, 1], "role": "spectrum"}]
            policy["low_energy"].update(dense_pilot_max_dimension=1,
                                         **({"memory_bytes": 1} if kind == "memory" else {"initial_count": 4}))
            worker = self.worker(kind, policy)
            with contextlib.redirect_stdout(io.StringIO()):
                report = finish(worker)
            self.assertEqual(worker.numerical_session.runs["p0001"]["status"], "unavailable")
            self.assertEqual(report["size_comparison"]["computed_spectrum_sizes"], 0)


class PartialExecutionTest(unittest.TestCase):
    # Reuse the backend fixture lifecycle without importing its test cases.
    setUp = execution_controls.JobsTest.setUp
    tearDown = execution_controls.JobsTest.tearDown
    prepare = execution_controls.JobsTest.prepare
    worker = execution_controls.JobsTest.worker
    done = execution_controls.JobsTest.done
    finish = execution_controls.JobsTest.finish

    def test_solver_allocation_cannot_exceed_the_execution_grant(self):
        task = self.root / "oversized-task"
        numerical.prepare_task(self.source, task, POLICY)
        with self.assertRaisesRegex(ValueError, "exceeds the granted"):
            jobs.prepare(task, self.pool.root, self.root / "receipt.json", threads=1,
                         memory_bytes=256 * 2**20, wall_seconds=20)

    def test_partial_study_collects_before_blind_analysis_and_preserves_history(self):
        self.source.write_bytes(numerical.encoded(noncommuting_model()))
        policy = deepcopy(POLICY)
        policy["low_energy"]["block_padding"] = 2
        task, receipt, job = self.prepare("partial", policy=policy, memory=512 * 2**20)
        initial = self.worker("initial", task, receipt)
        initial.dispatch("numerical-study.submit", {})
        self.done(job)
        fresh = self.worker("fresh", task, receipt)
        with patch.object(low, "lobpcg", side_effect=AssertionError("collection must not solve")), \
             patch.object(np, "load", side_effect=AssertionError("collection must not load arrays")):
            fresh.dispatch("numerical-study.collect", {})
            reopened = self.finish(fresh)
        session = fresh.numerical_session
        self.assertIn("low_energy_archive", session.runs["p0002"])
        numerical.validate_history(blind_history(reopened, session.document), session.document)
        progress = fresh.dispatch("numerical-study.inspect", {})["solver_progress"]
        self.assertTrue(any(e.get("working_count", 0) == e.get("requested", -2) + 2
                            for e in progress if e["phase"] == "eigensolve_start"))


if __name__ == "__main__":
    unittest.main()
