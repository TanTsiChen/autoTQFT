"""Complete pilots, partial frames, blind history and persistent role controls."""

from copy import deepcopy
from importlib.util import find_spec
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
from autotqft.lattice.model import interpret
from autotqft.realization import numerical_program
from autotqft.realization import dense_reference as dense, first_round as first
from autotqft.realization import low_energy as low, numerical_program as numerical
from autotqft.realization import numerical_jobs as jobs
from autotqft.realization import numerical_jobs_test as execution_controls
from autotqft.realization.study_handoff import reopen_numerical
from autotqft.realization.matrix_free_test import checked_boundary_result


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
    @unittest.skipUnless(find_spec("primme"), "Optional requirements-primme.txt is not installed")
    def test_requested_count_native_option_survives_public_study_and_blind_history(self):
        from autotqft.realization import block_ritz, primme_solver
        policy = deepcopy(POLICY)
        policy["low_energy"].update(native_solver="primme", preconditioner="none")
        worker = self.worker("primme", policy)
        with patch.object(low, "lobpcg", side_effect=AssertionError("No implicit native substitution")), \
             patch.object(block_ritz, "solve", side_effect=AssertionError("No custom fallback")), \
             contextlib.redirect_stdout(io.StringIO()):
            finish(worker)
        session = worker.numerical_session
        plan = session.plans["p0002"][1]
        self.assertEqual(plan["solver_options"]["native_solver"], "primme")
        self.assertEqual(plan["solver_options"]["preconditioner"], "none")
        record = session.runs["p0002"]
        self.assertEqual(record["status"], "computed")
        summary = json.loads(session.resources[record["summary"]["resource"]])
        self.assertEqual(summary["window"]["native_request_completion"], "full_count")
        self.assertTrue(all(a["native"]["requested_count"] == a["requested_count"] for a in summary["attempts"]))
        rules = json.loads(session.resources["inputs/first-round.json"])
        self.assertIn("primme_solver.py", rules["implementation"])
        with patch.object(primme_solver, "solve", side_effect=AssertionError("History cannot solve")):
            reopened = reopen_numerical(worker.run_root, session.document)
            numerical.validate_history(blind_history(reopened, session.document), session.document)

    def test_native_preflight_uses_selected_method_and_declared_basis(self):
        from autotqft.realization import primme_solver
        document = noncommuting_model()
        document["instance"]["shape"] = [1, 3]
        policy = deepcopy(POLICY)
        policy["memory_bytes"] = 512*2**20
        policy["low_energy"].update(initial_count=8, max_count=8, native_solver="primme")
        with patch.object(primme_solver, "runtime"), \
             patch.object(low, "compile_hamiltonian", side_effect=AssertionError("Preflight cannot compile")):
            request = numerical_program.method_request(document, policy)
            self.assertNotIn("availability", request)
            self.assertEqual(request["native_basis_size"], 48)
            policy["low_energy"]["subspace_max_basis"] = 9
            request = numerical_program.method_request(document, policy)
            self.assertEqual(request["availability"], "primme_runtime_or_basis_unavailable")
            with self.assertRaises(dense.ReferenceUnavailable):
                low.solve_matrix_free(document, **request["solver_options"])
            policy["low_energy"].update(initial_count=33, max_count=33, subspace_max_basis=128)
            request = numerical_program.method_request(document, policy)
            self.assertEqual(request["availability"], "initial_primme_working_allocation_exceeds_dimension")
            with self.assertRaisesRegex(dense.ReferenceUnavailable, "working allocation exceeds"):
                low.solve_matrix_free(document, **request["solver_options"])

    def test_exact_block_count_survives_shared_study_freeze_and_blind_history(self):
        from autotqft.realization import pauli_reference, pauli_block_counts, pauli_count
        from autotqft.realization.matrix_free_test import physical, OPTIONS
        document = physical('edge-qubits')
        reference = pauli_reference.prepare(document, dtype=np.dtype('complex128'), memory_bytes=2**29)
        counts = pauli_block_counts.interval_counts(reference, requested_count=8, max_sectors=256)
        self.assertTrue(counts['intervals'])
        with patch.object(pauli_count, 'interval_counts', return_value=counts):
            result = low.solve_matrix_free(document, **OPTIONS,
                minimum_count=8, solver='adaptive', count_max_sectors=256)
        self.source.write_bytes(numerical.encoded(result.model.document))
        policy = deepcopy(POLICY)
        policy['first_round']['size_plan'] = [{'shape':[2, 2], 'role':'spectrum'}]
        worker = self.worker('exact-block-count', policy)
        with patch.object(low, 'solve_matrix_free', return_value=result), contextlib.redirect_stdout(io.StringIO()):
            finish(worker)
        session = worker.numerical_session
        with patch.object(pauli_block_counts, 'interval_counts', side_effect=AssertionError('history cannot count')):
            reopened = reopen_numerical(worker.run_root, session.document)
            numerical.validate_history(blind_history(reopened, session.document), session.document)
        first = next(iter(session.runs.values()))
        observed = numerical.read_result(first, lambda ref: None if ref['resource'].endswith('.npz') else json.loads(session.resources[ref['resource']]), session.plans[first['plan']][0])['first_round']
        self.assertEqual(observed['spectrum']['interval_count_evidence']['method'], pauli_block_counts.METHOD)
        assessment = observed['spectrum']['gap_assessment']
        self.assertEqual(assessment['status'], 'assessed')
        self.assertIsNone(assessment['selected_manifold_count'])
        report = json.loads(session.resources['first-round.json'])
        compact = report['attempts'][0]['screen']['prefix_evidence']
        for row in observed['spectrum']['prefixes']:
            self.assertEqual(compact[row['q']-1]['gap_assessment'], row['gap_assessment'])
        self.assertTrue(all('gap_assessment' in point for series in report['size_comparison']['series']
                            for point in series['points']))
        self.assertIsNone(report['size_comparison']['topological_GSD'])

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

    def test_boundary_subspace_evidence_survives_blind_freeze_and_history(self):
        result, _ = checked_boundary_result()
        self.source.write_bytes(numerical.encoded(result.model.document))
        policy = deepcopy(POLICY)
        policy["low_energy"].update(initial_count=2, max_count=12, minimum_count=8,
                                     allow_empirical_observables=True)
        policy["first_round"]["size_plan"] = [{"shape": [2, 2], "role": "spectrum"}]
        worker = self.worker("boundary", policy)
        with patch.object(low, "solve_matrix_free", return_value=result), contextlib.redirect_stdout(io.StringIO()):
            report = finish(worker)
        session = worker.numerical_session
        point = next(series for series in report["size_comparison"]["series"] if series["q"] == 4)["points"][0]
        self.assertFalse(point["candidate_at_this_size"])
        self.assertEqual(point["evidence"]["subspace_status"], "empirically_stable")
        self.assertEqual(point["evidence"]["exterior_status"], "missing_exterior_level")
        self.assertFalse(point["probe_allocation"])
        observations = numerical.read_result(session.runs["p0001"], lambda ref: None if ref["resource"].endswith(".npz") else json.loads(session.resources[ref["resource"]]), session.plans["p0001"][0])["first_round"]
        self.assertFalse(observations["spectrum"]["lowest_indices_checked"])
        with patch.object(low, "lobpcg", side_effect=AssertionError("history must not solve")):
            reopened = reopen_numerical(worker.run_root, session.document)
            numerical.validate_history(blind_history(reopened, session.document), session.document)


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
        partial = json.loads(session.resources[result["prefixes"]["resource"]])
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
        policy["low_energy"].update(block_padding=2, solver="lobpcg")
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
        allocation = numerical_program.method_request(target, POLICY, [pilot])
        self.assertEqual(allocation["incompatible_pilots"], 1)
        self.assertEqual(allocation["pilot_allocation"]["reason"], "no_compatible_complete_pilot")
        target["instance"]["shape"] = [4, 1]
        horizon_policy = deepcopy(POLICY)
        horizon_policy["low_energy"]["minimum_count"] = 2
        horizon = numerical_program.method_request(target, horizon_policy, [pilot])
        self.assertEqual(horizon["configured_minimum_count"], 2)
        self.assertEqual(horizon["solver_options"]["minimum_count"], horizon["solver_options"]["initial_count"])
        self.assertGreater(horizon["solver_options"]["minimum_count"], 2)
        policy = deepcopy(POLICY)
        policy["low_energy"].update(initial_count=1, max_count=1)
        allocation = numerical_program.method_request(target, policy, [pilot])
        self.assertEqual(allocation["availability"], "pilot_window_exceeds_allocation")
        self.assertGreater(allocation["pilot_allocation"]["desired_count"], 1)
        pilot["summary"]["energies"] = [0.0] * pilot["summary"]["dimension"]
        allocation = numerical_program.method_request(target, POLICY, [pilot])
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
        observations = numerical.read_result(result, lambda ref: None if ref["resource"].endswith(".npz") else json.loads(worker.numerical_session.resources[ref["resource"]]), worker.numerical_session.plans[result["plan"]][0])["first_round"]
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

    def test_oversized_working_block_without_memory_preflight_stays_unavailable(self):
        document = load(EXAMPLES / "square-fermion.json")
        self.assertEqual(interpret(document).dimension, 64)
        self.source.write_bytes(numerical.encoded(document))
        for name, options in (("adaptive-default", {}),
                              ("lobpcg", {"solver": "lobpcg"}),
                              ("padded-lobpcg", {"solver": "lobpcg", "block_padding": 30})):
            with self.subTest(solver=name):
                policy = deepcopy(POLICY)
                policy.update(max_cells=6, max_runs=1)
                policy["first_round"]["size_plan"] = [
                    {"shape": document["instance"]["shape"], "role": "spectrum"}]
                policy["low_energy"].update(dense_pilot_max_dimension=1,
                                             initial_count=40, max_count=40, **options)
                self.assertNotIn("memory_bytes", policy)
                worker = self.worker(name, policy)
                with patch.object(low, "compile_hamiltonian", side_effect=AssertionError("method refusal cannot compile")), \
                     patch.object(low, "lobpcg", side_effect=AssertionError("method refusal cannot solve")), \
                     contextlib.redirect_stdout(io.StringIO()):
                    report = finish(worker)
                session = worker.numerical_session
                request = session.plans["p0001"][1]
                self.assertEqual(request["availability"], "ready")
                self.assertEqual(request["method"], "matrix_free_low_energy")
                result = session.runs["p0001"]
                self.assertEqual(result["status"], "unavailable")
                self.assertEqual(result["reason"], "Requested initial block requires SciPy's dense fallback.")
                self.assertIsNone(result["arrays"])
                self.assertEqual(report["size_comparison"]["computed_spectrum_sizes"], 0)
                reopened = reopen_numerical(worker.run_root, session.document)
                history = blind_history(reopened, session.document)
                numerical.validate_history(history, session.document)
                self.assertEqual(history["studies"][0]["attempts"],
                                 [{"plan": "p0001", "status": "unavailable"}])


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

    def test_preview_and_solver_share_adaptive_memory_refusal(self):
        document = json.loads(self.source.read_bytes())
        document["instance"]["shape"] = [1, 4]
        model = interpret(document)
        old_estimate = low.matrix_free_storage_estimate(model, 8, working_count=10)
        adaptive_estimate = low.matrix_free_storage_estimate(model, 8, working_count=16)
        budget = adaptive_estimate["estimated_peak_bytes"] - 1
        self.assertLess(old_estimate["estimated_peak_bytes"], budget)
        policy = deepcopy(POLICY)
        policy.update(memory_bytes=budget, max_dimension=1024, max_cells=5)
        policy["low_energy"].update(dense_pilot_max_dimension=4, initial_count=8,
                                    max_count=8, block_padding=2, memory_bytes=budget)
        policy["first_round"]["size_plan"] = [
            {"shape": [1, 1], "role": "smoke"},
            {"shape": [1, 4], "role": "spectrum"},
            {"shape": [1, 5], "role": "spectrum"}]
        for solver, working, availability in (
                ("lobpcg", 10, "ready"),
                ("adaptive", 16, "initial_block_memory_estimate_exceeds_allocation")):
            with self.subTest(solver=solver):
                policy["low_energy"]["solver"] = solver
                task = self.root / (solver + "-task")
                numerical.prepare_task(self.source, task, policy)
                original = numerical.task_inputs(task)
                with patch.object(low, "compile_hamiltonian", side_effect=AssertionError("preflight cannot compile")), \
                     patch.object(dense, "solve", side_effect=AssertionError("preflight cannot solve")):
                    report = jobs.preview(task, self.pool.root, threads=1,
                                          memory_bytes=512 * 2**20, wall_seconds=20)
                    rows = report["instance_schedule"]
                    self.assertEqual([r["instance"]["shape"] for r in rows], [[1, 1], [1, 4], [1, 5]])
                    self.assertEqual(rows[0]["availability"], "ready")
                    self.assertEqual(rows[1]["availability"], availability)
                    request = rows[1]["resource_preflight"]
                    self.assertEqual(request["resource_estimate"]["working_count"], working)
                    self.assertEqual(rows[2]["availability"], "initial_block_memory_estimate_exceeds_allocation")
                    if solver == "adaptive":
                        with self.assertRaisesRegex(dense.ReferenceUnavailable, "exceeds the numerical allocation"):
                            low.solve_matrix_free(document, **request["solver_options"])
                self.assertEqual(report["allocation"]["memory_bytes"], 512 * 2**20)
                self.assertEqual(report["policy"]["memory_bytes"], budget)
                self.assertEqual(report["policy"]["low_energy"]["memory_bytes"], budget)
                self.assertEqual(report["policy"]["first_round"]["size_plan"], policy["first_round"]["size_plan"])
                self.assertEqual(numerical.task_inputs(task), original)
        self.assertEqual(list((self.pool.root / "jobs").iterdir()), [])

    def test_preview_and_solver_share_adaptive_method_refusal(self):
        document = json.loads(self.source.read_bytes())
        document["instance"]["shape"] = [1, 3]
        policy = deepcopy(POLICY)
        policy.update(memory_bytes=512 * 2**20, max_cells=3)
        policy["low_energy"].update(dense_pilot_max_dimension=4, initial_count=8,
                                    max_count=8, block_padding=2)
        policy["first_round"]["size_plan"] = [{"shape": [1, 3], "role": "spectrum"}]
        for solver, status, availability in (
                ("lobpcg", "planned", "ready"),
                ("adaptive", "no_ready_instances", "initial_working_block_requires_dense_fallback")):
            with self.subTest(solver=solver):
                policy["low_energy"]["solver"] = solver
                task = self.root / (solver + "-task")
                numerical.prepare_task(self.source, task, policy)
                with patch.object(low, "compile_hamiltonian", side_effect=AssertionError("preflight cannot compile")):
                    report = jobs.preview(task, self.pool.root, threads=1,
                                          memory_bytes=512 * 2**20, wall_seconds=20)
                    self.assertEqual(report["status"], status)
                    row, = report["instance_schedule"]
                    self.assertEqual(row["availability"], availability)
                    if solver == "adaptive":
                        with self.assertRaisesRegex(dense.ReferenceUnavailable, "requires SciPy's dense fallback"):
                            low.solve_matrix_free(document, **row["resource_preflight"]["solver_options"])
        self.assertEqual(list((self.pool.root / "jobs").iterdir()), [])

    def test_partial_study_collects_before_blind_analysis_and_preserves_history(self):
        self.source.write_bytes(numerical.encoded(noncommuting_model()))
        policy = deepcopy(POLICY)
        policy.update(max_cells=10, max_dimension=2**20)
        policy["low_energy"]["block_padding"] = 2
        policy["first_round"]["size_plan"].append({"shape": [10, 1], "role": "spectrum"})
        original_task = self.root / "requested-task"
        numerical.prepare_task(self.source, original_task, policy)
        original_inputs = numerical.task_inputs(original_task)
        report = jobs.preview(original_task, self.pool.root, threads=1, memory_bytes=512 * 2**20, wall_seconds=20)
        self.assertEqual([r["availability"] for r in report["instance_schedule"]],
                         ["ready", "ready", "initial_block_memory_estimate_exceeds_allocation"])
        task, receipt, job = self.prepare("partial", policy=report["policy"], memory=report["allocation"]["memory_bytes"])
        frozen = self.pool.prepared(job)["specification"]
        self.assertEqual(frozen["memory_bytes"], report["allocation"]["memory_bytes"])
        for module in ("block_ritz", "pauli_count"):
            relative = "prototype/autotqft/realization/" + module + ".py"
            self.assertEqual(frozen["files"]["source/" + relative],
                             numerical.binding((Path(__file__).resolve().parents[3] / relative).read_bytes()))
        initial = self.worker("initial", task, receipt)
        initial.dispatch("numerical-study.submit", {})
        self.done(job)
        fresh = self.worker("fresh", task, receipt)
        with patch.object(low, "lobpcg", side_effect=AssertionError("collection must not solve")), \
             patch.object(np, "load", side_effect=AssertionError("collection must not load arrays")):
            fresh.dispatch("numerical-study.collect", {})
            reopened = self.finish(fresh)
        session = fresh.numerical_session
        self.assertEqual(numerical.task_inputs(original_task), original_inputs)
        self.assertEqual(len(session.runs), 2)
        study = json.loads(reopened["files"]["first-round.json"])
        self.assertEqual([r["instance"]["shape"] for r in study["instance_schedule"]],
                         [[2, 1], [4, 1], [10, 1]])
        self.assertEqual(study["instance_schedule"][-1]["availability"], "initial_block_memory_estimate_exceeds_allocation")
        self.assertEqual(study["instance_schedule"][-1]["execution"], "not_attempted")
        self.assertIn("low_energy_archive", session.runs["p0002"])
        numerical.validate_history(blind_history(reopened, session.document), session.document)
        progress = fresh.dispatch("numerical-study.inspect", {})["solver_progress"]
        summary = json.loads(session.resources[session.runs["p0002"]["summary"]["resource"]])
        actual_blocks = {(a["requested_count"], a["working_count"]) for a in summary["attempts"]}
        actual_degrees = {a["completed_degree"] for a in summary["costs"].get("complement_searches", [])}
        # The bounded log tail can end in the independent spectral challenge.
        # Its degree must refer to a retained real probe, just as solve events
        # must refer to a retained real block allocation.
        self.assertTrue(any(
            (e["phase"] in {"eigensolve_start", "eigensolve_return"} and
             (e.get("requested"), e.get("working_count")) in actual_blocks) or
            (e["phase"] == "complement_search_return" and e.get("completed_degree") in actual_degrees)
            for e in progress))
        self.assertTrue(any(e["phase"] == "matrix_free_action_return" and e.get("call", 0) > 0
                            for e in progress))


if __name__ == "__main__":
    unittest.main()
