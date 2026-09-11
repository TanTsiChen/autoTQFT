"""Physical execution, failure retention and access controls for the numerical role."""

from copy import deepcopy
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from autotqft.dshworker import Worker, WorkerRefused
from autotqft.lattice.expressions import load
from autotqft.realization import dense_reference as dense, numerical_program as numerical


ROOT = Path(__file__).resolve().parents[3]
EXAMPLES = ROOT / "harness/contracts/examples/lattice-v2"
POLICY = {"max_dimension": 256, "max_cells": 8, "max_runs": 3, "quality_tolerance": 1e-9}


class NumericalProgramTest(unittest.TestCase):
    def test_progress_keeps_numerical_residuals_and_subspace_counts_without_private_context(self):
        event = {'phase': 'block_ritz_iteration', 'iteration': 2,
                 'relative_residuals': [1e-3, 1e-8], 'candidates': [2, 5], 'stable_candidates': [2],
                 'passed': False, 'detail': 'PRIVATE_NATIVE_CONTEXT'}
        self.assertEqual(numerical.progress_event(event), {k: v for k, v in event.items() if k != 'detail'})
        invalid = numerical.progress_event({'phase': 'native_solver_progress',
            'candidate_energy': float('nan'), 'candidate_residual_norm': -1., 'kernel': 'PRIVATE_NATIVE_CONTEXT'})
        self.assertNotIn('candidate_energy', invalid)
        self.assertEqual(invalid['invalid_numeric_fields'], ['candidate_energy', 'candidate_residual_norm'])
        self.assertEqual(numerical.progress_event(invalid), invalid)

    def test_majorana_progress_preserves_counts_without_native_context(self):
        for phase in ("majorana_count_start", "majorana_count_sectors", "majorana_count_return", "majorana_count_failure"):
            result = numerical.progress_event({"phase": phase, "total": 32, "completed": 16,
                "single_particle_dimension": 8, "elapsed_seconds": .25, "detail": "PRIVATE_NATIVE_CONTEXT"})
            self.assertEqual(result["phase"], phase)
            self.assertEqual((result["completed"], result["total"]), (16, 32))
            self.assertEqual(result["single_particle_dimension"], 8)
            self.assertNotIn("detail", result)

    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.source = self.root / "private-model.json"
        self.document = load(EXAMPLES / "binary-cell.json")
        self.document["id"] = "RESTRICTED_TARGET_CANARY"
        self.document["source_map"] = {"private_path": "RESTRICTED_SOURCE_CANARY"}
        self.source.write_bytes(numerical.encoded(self.document))
        numerical.prepare_task(self.source, self.root / "input", POLICY)
        self.worker = Worker(self.root / "run", "numerical-study", numerical_task=self.root / "input")

    def call(self, verb, **params):
        return self.worker.dispatch("numerical-study." + verb, params)

    def test_physical_plan_full_execution_and_frozen_analysis(self):
        self.assertEqual([p["name"] for p in self.worker.hello({})["programs"]], ["numerical-study"])
        p = self.call("plan", shape=[1, 1], reason="Finite input and complete-spectrum check.")
        self.assertEqual(p["dimension"], 4)
        result = self.call("run", plan=p["plan"])
        self.assertEqual(result["status"], "computed")
        arrays = np.load(self.worker.numerical_session.root / result["arrays"]["resource"], allow_pickle=False)
        self.addCleanup(arrays.close)
        reference = deepcopy(self.document)
        reference["instance"]["shape"] = [1, 1]
        expected = dense.solve(reference, max_dimension=4, tolerance=1e-9)
        np.testing.assert_array_equal(arrays["hamiltonian"], expected.matrix)
        np.testing.assert_allclose(arrays["energies"], expected.energies, atol=1e-12)
        record = self.call("analyze", observations="Complete finite results retained.",
                           limitations="One finite instance does not establish bulk physics.", next_questions="Size dependence.")
        self.assertEqual(record["status"], "frozen")
        for verb, args in (("plan", {"reason": "late"}), ("run", {"plan": "p0001"}),
                           ("analyze", {"observations": "replace", "limitations": "none", "next_questions": "none"})):
            with self.assertRaisesRegex(WorkerRefused, "frozen"):
                self.call(verb, **args)
        exported = b"\n".join(self.worker.numerical_session.resources.values())
        self.assertNotIn(b"RESTRICTED_TARGET_CANARY", exported)
        self.assertNotIn(b"RESTRICTED_SOURCE_CANARY", exported)
        self.assertEqual(json.loads(self.source.read_bytes()), self.document)

    def test_no_paths_indirect_references_or_other_role_calls(self):
        for key in (str(self.source), "../private-model.json", "file://" + str(self.source),
                    "inputs/../private-model.json", "inputs/%2e%2e/private-model.json", "inputs/category.json",
                    "inputs/model.json#/source_map", "worker/ledger.json"):
            with self.assertRaises(WorkerRefused) as caught:
                self.call("read", resource=key)
            self.assertNotIn(key, str(caught.exception))
        for method in ("finite-symmetry.propose", "lattice-proposal.read"):
            with self.assertRaisesRegex(WorkerRefused, "not served"):
                self.worker.dispatch(method, {})
        with self.assertRaises(WorkerRefused):
            self.call("plan", reason="unsupported code", code="open('private-model.json').read()")
        with self.assertRaises(WorkerRefused):
            self.call("plan", reason="unknown parameter", parameters={"target": 4})

    def test_progress_output_failure_preserves_complete_dense_results(self):
        plan = self.call("plan", shape=[1, 1], reason="Observation failure must not change science.")
        original = self.call("run", plan=plan["plan"])
        repeated = self.call("plan", shape=[1, 1], reason="Same physical input with unavailable progress output.")
        with patch("builtins.print", side_effect=BrokenPipeError("No progress reader")):
            observed_failure = self.call("run", plan=repeated["plan"])
        self.assertEqual(original["status"], "computed")
        self.assertEqual(observed_failure["status"], "computed")
        session = self.worker.numerical_session
        for result in (original, observed_failure):
            self.assertNotIn(result["arrays"]["resource"], session.resources)
            self.assertIn(result["arrays"], self.call("describe")["resources"])
            with self.assertRaisesRegex(WorkerRefused, "non-text"):
                self.call("read", resource=result["arrays"]["resource"])
        with np.load(session.root / original["arrays"]["resource"], allow_pickle=False) as expected, \
                np.load(session.root / observed_failure["arrays"]["resource"], allow_pickle=False) as actual:
            self.assertEqual(actual.files, expected.files)
            for name in actual.files:
                self.assertEqual(actual[name].dtype, expected[name].dtype)
                np.testing.assert_array_equal(actual[name], expected[name])
        # Inspection must not reload or rehash state archives of prior runs.
        with patch.object(Path, "open", side_effect=AssertionError("No archive reads on describe")):
            self.call("describe")

    def test_inputs_are_an_exact_catalogue_without_aliases_or_metadata(self):
        root = self.root / "input"
        (root / "category.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "only"):
            numerical.Session(self.root / "run", root)
        (root / "category.json").unlink()
        (root / "model.json").unlink()
        (root / "model.json").symlink_to(self.source)
        with self.assertRaisesRegex(ValueError, "regular"):
            numerical.Session(self.root / "run", root)
        (root / "model.json").unlink()
        (root / "model.json").hardlink_to(self.source)
        with self.assertRaisesRegex(ValueError, "regular"):
            numerical.Session(self.root / "run", root)
        (root / "model.json").unlink()
        (root / "model.json").write_bytes(self.source.read_bytes())
        with self.assertRaisesRegex(ValueError, "physical-only"):
            numerical.Session(self.root / "run", root)

    def test_observation_allocation_excludes_the_unused_dense_hamiltonian(self):
        import zipfile
        result = self.call("run", plan=self.call("plan", shape=[2, 2], reason="Full finite frame for memory accounting.")["plan"])
        session = self.worker.numerical_session
        with zipfile.ZipFile(session.root / result["arrays"]["resource"]) as archive:
            frame_bytes = sum(archive.getinfo(name+".npy").file_size for name in ("energies", "states"))
            old_estimate = 128*2**20 + 6*sum(info.file_size for info in archive.infolist())
        measured = self.call("measure", plan=result["plan"], kind="local", qs=[1], factor_indices=[0], pairs=[],
                             memory_bytes=2**29, reason="Only the retained state frame is consumed.")
        self.assertEqual(measured["status"], "computed")
        estimate = measured["resource_estimate"]
        self.assertEqual(estimate["loaded_frame_bytes"], frame_bytes)
        incremental = estimate["estimated_peak_bytes"] - estimate["prior_solver_workspace_bytes"] - estimate["resident_catalogue_bytes"]
        self.assertLess(incremental, old_estimate)
        self.assertGreater(estimate["prior_solver_workspace_bytes"], 0)

    def test_snapshot_and_pagination_preserve_complete_input(self):
        session = self.worker.numerical_session
        (self.root / "input/model.json").write_text("{}")
        first = self.call("read", resource="inputs/model.json", characters=13)
        second = self.call("read", resource="inputs/model.json", offset=first["next_offset"], characters=100000)
        self.assertIsNone(second["next_offset"])
        self.assertEqual((first["text"] + second["text"]).encode(), session.resources["inputs/model.json"])

    def test_unfinished_context_restores_plans_observations_and_sizes_without_solving(self):
        import hashlib
        from autotqft.realization import low_energy
        from autotqft.realization.study_handoff import reopen_numerical
        done = self.call("plan", shape=[1, 1], reason="Complete one finite instance.")
        self.call("run", plan=done["plan"])
        pending = self.call("plan", shape=[2, 1], reason="Retain an unsubmitted research choice.")
        self.call("measure", plan=done["plan"], kind="local", qs=[1], factor_indices=[0], pairs=[],
                  memory_bytes=2**29, reason="A completed physical observation.")
        self.call("compare_sizes", plans=[done["plan"], pending["plan"]], reason="Preserve an incomplete size series.")
        self.worker.checkpoint()
        original = self.worker
        original_files = {str(p.relative_to(original.run_root)): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in original.run_root.rglob("*") if p.is_file()}
        with patch.object(dense, "solve", side_effect=AssertionError("No solve on restoration")), \
             patch.object(low_energy, "solve_matrix_free", side_effect=AssertionError("No solve on restoration")):
            self.worker = Worker(self.root / "continued", "numerical-study", numerical_task=self.root / "input",
                                 numerical_context=original.run_root)
            session = self.worker.numerical_session
            self.assertEqual(session.ledger, original.numerical_session.ledger)
            self.assertEqual(session.plans, original.numerical_session.plans)
            self.assertFalse(session.workspace_reserve)
            self.assertFalse(any(k.endswith(".npz") for k in session.resources))
            observed = self.call("measure", plan=done["plan"], kind="entanglement", qs=[1], regions=[[0]],
                                 memory_bytes=2**29, reason="A new observation of the original frame.")
            self.assertEqual(observed["status"], "computed")
        self.assertEqual(self.call("run", plan=pending["plan"])["status"], "computed")
        self.call("analyze", observations="Continued original research.", limitations="No bulk conclusion.", next_questions="Other sizes.")
        self.worker.checkpoint()
        reopened = reopen_numerical(self.worker.run_root, session.document)
        self.assertEqual(len(reopened["runs"]), 2)
        self.assertEqual(len(reopened["measurements"]), 2)
        self.assertEqual(len(reopened["size_analyses"]), 1)
        self.assertEqual(original_files, {str(p.relative_to(original.run_root)): hashlib.sha256(p.read_bytes()).hexdigest()
                                         for p in original.run_root.rglob("*") if p.is_file()})

    def test_context_refuses_changed_policy_or_uncheckpointed_work(self):
        plan = self.call("plan", shape=[1, 1], reason="Retained initial choice.")
        self.worker.checkpoint()
        numerical.prepare_task(self.source, self.root / "changed-input", {**POLICY, "max_runs": 4})
        with self.assertRaisesRegex(ValueError, "original physical task"):
            Worker(self.root / "changed", "numerical-study", numerical_task=self.root / "changed-input",
                   numerical_context=self.worker.run_root)
        self.call("run", plan=plan["plan"])
        # Simulate loss before this synchronous result's ledger checkpoint.
        with self.assertRaisesRegex(ValueError, "attempt directory"):
            Worker(self.root / "incomplete", "numerical-study", numerical_task=self.root / "input",
                   numerical_context=self.worker.run_root)
        self.worker.checkpoint()
        self.call("measure", plan=plan["plan"], kind="local", qs=[1], factor_indices=[0], pairs=[],
                  memory_bytes=2**29, reason="Observation interrupted before checkpoint.")
        with self.assertRaisesRegex(ValueError, "observation or analysis is missing"):
            Worker(self.root / "incomplete-observation", "numerical-study", numerical_task=self.root / "input",
                   numerical_context=self.worker.run_root)
        self.worker.checkpoint()
        self.call("analyze", observations="Frozen evidence.", limitations="Finite instance.", next_questions="Fresh blind history.")
        self.worker.checkpoint()
        with self.assertRaisesRegex(ValueError, "unfinished research"):
            Worker(self.root / "frozen", "numerical-study", numerical_task=self.root / "input",
                   numerical_context=self.worker.run_root)

    def test_continuation_preserves_request_errors_without_counting_them_as_new(self):
        import hashlib
        import os
        from autotqft.dshworker import serve
        from autotqft.realization.study_handoff import reopen_numerical

        def turn(name, calls, context=None):
            directory = self.root / name
            env = {"AUTOTQFT_RUN_ROOT": str(directory), "AUTOTQFT_PROGRAM": "numerical-study",
                   "AUTOTQFT_NUMERICAL_TASK": str(self.root / "input")}
            if context is not None:
                env["AUTOTQFT_NUMERICAL_CONTEXT"] = str(context)
            frames = [json.dumps({"id": i, "method": "numerical-study." + verb, "params": params})
                      for i, (verb, params) in enumerate(calls)]
            with patch.dict(os.environ, env, clear=True):
                serve(io.StringIO("\n".join(frames) + "\n"), io.StringIO())
            return directory

        original = turn("errors-original", [("read", {"resource": "unprovided"}),
            ("plan", {"shape": [1, 1], "reason": "Retain one finite experiment."})])
        before = {p.relative_to(original): hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in original.rglob("*") if p.is_file()}
        physical = self.worker.numerical_session.document
        initial = reopen_numerical(original, physical, stage="research")["request_errors"]
        self.assertEqual(len(initial), 1)
        continued = turn("errors-continued", [("run", {"plan": "unknown"})], original)
        inherited = reopen_numerical(continued, physical, stage="research")["request_errors"]
        self.assertEqual(len(inherited), 2)
        self.assertEqual(inherited[:1], initial)
        current_errors = json.loads((continued / "worker/ledger.json").read_bytes())["errors"]
        self.assertEqual(len(current_errors), 1)
        final = turn("errors-final", [("run", {"plan": "p0001"}),
            ("analyze", {"observations": "Original finite experiment completed.",
                         "limitations": "No bulk conclusion.", "next_questions": "Other sizes."})], continued)
        self.assertEqual(reopen_numerical(final, physical)["request_errors"], inherited)
        self.assertEqual(json.loads((final / "worker/ledger.json").read_bytes())["errors"], [])
        self.assertEqual(before, {p.relative_to(original): hashlib.sha256(p.read_bytes()).hexdigest()
                                 for p in original.rglob("*") if p.is_file()})

    def test_large_read_remains_complete_through_explicit_pages(self):
        content = "\x01" * (numerical.PAGE_CHARACTERS + 10)
        self.worker.numerical_session.store("long.txt", content.encode())
        first = self.call("read", resource="long.txt", characters=1000000)
        self.assertEqual(first["next_offset"], numerical.PAGE_CHARACTERS)
        self.assertLess(len(json.dumps(first).encode()), 50000)
        second = self.call("read", resource="long.txt", offset=first["next_offset"], characters=1000000)
        self.assertIsNone(second["next_offset"])
        self.assertEqual(first["text"] + second["text"], content)

    def test_inapplicable_budget_and_admitted_failures_remain_distinct(self):
        refused = self.call("plan", shape=[1000000, 1000000], reason="Budget refusal before expansion.")
        self.assertEqual(refused["availability"], "cell_budget_exceeded_before_expansion")
        self.assertIsNone(refused["dimension"])
        for exception, status in ((dense.ReferenceUnavailable("unsupported reference"), "unavailable"),
                                  (dense.PhysicalCheckFailed("not Hermitian"), "physical_check_failed"),
                                  (dense.NumericalQualityFailed("bad eigenbasis"), "quality_failed")):
            plan = self.call("plan", reason="Typed failure retention control.")
            with patch.object(dense, "solve", side_effect=exception):
                result = self.call("run", plan=plan["plan"])
            self.assertEqual(result["status"], status)
        plan = self.call("plan", reason="Over session budget.")
        with self.assertRaisesRegex(WorkerRefused, "budget"):
            self.call("run", plan=plan["plan"])
        self.call("analyze", observations="All three attempts failed for separate reasons.",
                  limitations="No computed spectrum.", next_questions="Resolve the respective consumer failures.")
        analysis = json.loads(self.worker.numerical_session.resources["analysis.json"])
        self.assertEqual(len(analysis["runs"]), 3)

    def test_implementation_failure_is_retained_without_private_diagnostics(self):
        plan = self.call("plan", reason="Unexpected backend failure control.")
        with patch.object(dense, "solve", side_effect=RuntimeError(str(self.source))):
            result = self.call("run", plan=plan["plan"])
        self.assertEqual(result["status"], "implementation_failure")
        self.assertNotIn(str(self.source), json.dumps(result))
        self.call("analyze", observations="The only admitted attempt failed operationally.",
                  limitations="No spectrum was obtained.", next_questions="Repair the consumer.")
        analysis = json.loads(self.worker.numerical_session.resources["analysis.json"])
        self.assertEqual(analysis["runs"][0]["sha256"], result["sha256"])

    def test_dimension_refusal_precedes_assembly(self):
        plan = self.call("plan", shape=[4, 2], reason="Check applicability before matrix allocation.")
        self.assertEqual(plan["availability"], "dimension_budget_exceeded")
        with patch.object(dense, "solve", side_effect=AssertionError("must not solve")):
            result = self.call("run", plan=plan["plan"])
        self.assertEqual(result["status"], "unavailable")

    def test_policy_rejects_target_fields_and_nonfinite_numbers(self):
        for policy in ({**POLICY, "target_rank": 4}, {**POLICY, "quality_tolerance": float("inf")},
                       {**POLICY, "max_dimension": True}):
            with self.assertRaises(Exception):
                numerical.validate_policy(policy)

    def test_all_prefixes_preserve_final_missing_exterior(self):
        result = dense.spectral_prefixes({"energies": [0, 0.0001, 1, 2],
                                         "quality": {"ordered_energy_error_estimate": 1e-6}})
        rows = result["prefixes"]
        self.assertEqual([r["q"] for r in rows], [1, 2, 3, 4])
        self.assertEqual(rows[0]["splitting_plus_error"], 0)
        self.assertAlmostEqual(rows[1]["exterior_gap_minus_error"], 0.999898)
        self.assertIsNone(rows[-1]["exterior_gap"])
        self.assertFalse(rows[-1]["exterior_covered"])


class DirectExperimentTest(unittest.TestCase):
    def setUp(self):
        from autotqft.realization.ed_size_controls import translated_chain
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.source = self.root / "source.json"
        self.source.write_bytes(numerical.encoded(translated_chain("fermion_massive", 3)))
        self.policy = {"max_dimension": 256, "max_cells": 8, "max_runs": 5,
                       "quality_tolerance": 1e-9, "memory_bytes": 2**30}
        numerical.prepare_task(self.source, self.root / "task", self.policy)
        self.worker = Worker(self.root / "run", "numerical-study", numerical_task=self.root / "task")

    def call(self, verb, **params):
        result = self.worker.dispatch("numerical-study." + verb, params)
        self.worker.checkpoint()
        return result

    def finite(self, size):
        plan = self.call("plan", shape=[size], reason="Compare an independently selected finite instance.")
        return self.call("run", plan=plan["plan"])

    def test_independent_supports_match_analytic_fermion_observations_without_solving(self):
        import hashlib
        import math
        from autotqft.realization import low_energy
        result = self.finite(3)
        session = self.worker.numerical_session
        archive = session.root / result["arrays"]["resource"]
        before = hashlib.sha256(archive.read_bytes()).hexdigest()
        with patch.object(dense, "solve", side_effect=AssertionError("No repeated ED")), \
             patch.object(numerical.spectral_window, "screen", side_effect=AssertionError("Reuse the bound spectral view")), \
             patch.object(low_energy, "solve_matrix_free", side_effect=AssertionError("No repeated ED")):
            local = self.call("measure", plan=result["plan"], kind="local", qs=[1, 2, 3],
                              factor_indices=[0], pairs=[[0, 2]], memory_bytes=2**30,
                              reason="Selected physical projections and correlations, including a broad prefix.")
            entropy = self.call("measure", plan=result["plan"], kind="entanglement", qs=[1, 2],
                                regions=[[0]], memory_bytes=2**30, reason="One declared physical cut.")
        self.assertEqual(local["status"], "computed")
        values = json.loads(session.resources[local["resource"]])
        self.assertEqual(values["spectral_evidence_reference"], result["prefixes"])
        self.assertNotIn("spectral_evidence", values)
        q2 = values["result"]["manifolds"][1]
        self.assertEqual({row["factor_index"] for row in q2["onsite"]}, {0})
        projector = next(row for row in q2["onsite"] if row["operator_index"] == 0)
        self.assertAlmostEqual(projector["mean_over_subspace"], .875, places=11)
        self.assertAlmostEqual(projector["scalar_deviation_norm"], .125, places=11)
        pair = next(row for row in q2["connected_correlations"] if row["operator_indices"] == [1, 1])
        self.assertAlmostEqual(pair["connected"], -1/64, places=11)
        states = json.loads(session.resources[entropy["resource"]])["result"]["regions"][0]["states"]
        self.assertAlmostEqual(states[0]["entropy_nats"], 0, places=11)
        self.assertAlmostEqual(states[1]["entropy_nats"], -.25*math.log(.25)-.75*math.log(.75), places=11)
        self.assertEqual(before, hashlib.sha256(archive.read_bytes()).hexdigest())
        self.call("analyze", observations="Actual finite observations.", limitations="No phase inference.", next_questions="Further sizes.")
        from autotqft.realization.study_handoff import reopen_numerical
        reopened = reopen_numerical(self.worker.run_root, session.document)
        self.assertEqual(len(reopened["measurements"]), 2)
        (session.root / "measurements/m9999.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "accounting"):
            reopen_numerical(self.worker.run_root, session.document)

    def test_failed_experiment_does_not_stop_a_later_partial_experiment(self):
        from autotqft.realization.ed_size_controls import open_chain_spectrum
        import contextlib
        import io
        from autotqft.realization import low_energy, matrix_free
        plan = self.call("plan", shape=[3], reason="Retain a failed attempt.")
        stderr = io.StringIO()
        with patch.object(dense, "solve", side_effect=RuntimeError("private numerical cause")), contextlib.redirect_stderr(stderr):
            failed = self.call("run", plan=plan["plan"])
        self.assertEqual(failed["status"], "implementation_failure")
        self.assertIn("RuntimeError: private numerical cause", stderr.getvalue())
        self.assertNotIn("private numerical cause", json.dumps(failed))
        options = {"dense_pilot_max_dimension": 1, "initial_count": 2, "max_count": 4,
                   "memory_bytes": 2**30, "max_iterations": 80, "count_max_sectors": 0}
        plan = self.call("plan", shape=[6], method="matrix_free", low_energy=options,
                         reason="An independent larger finite experiment with an explicit partial method.")
        result = self.call("run", plan=plan["plan"])
        self.assertEqual(result["status"], "computed")
        summary = json.loads(self.worker.numerical_session.resources[result["summary"]["resource"]])
        expected = open_chain_spectrum("fermion_massive", 6)[:len(summary["energies"])]
        np.testing.assert_allclose(summary["energies"], expected, atol=1e-8, rtol=0)
        self.assertEqual(summary["quality"]["coverage"], "unresolved")
        with patch.object(low_energy, "solve_matrix_free", side_effect=AssertionError("Loading must not solve")), \
             patch.object(matrix_free, "compile_hamiltonian", side_effect=AssertionError("Loading must not compile H")), \
             patch.object(low_energy, "validate_pairs", side_effect=AssertionError("Reuse producer pair checks")), \
             patch.object(numerical.spectral_window, "screen", side_effect=AssertionError("Reuse producer spectral evidence")):
            observed = self.call("measure", plan=plan["plan"], kind="local", qs=[1], factor_indices=[0], pairs=[],
                                 memory_bytes=2**30, reason="Measure the returned frame with explicit uncertainty.")
            entropy = self.call("measure", plan=plan["plan"], kind="entanglement", qs=[1], regions=[[0]],
                                memory_bytes=2**30, reason="A second independent observation reuses the same evidence.")
        self.assertEqual(observed["status"], "computed")
        self.assertEqual(entropy["status"], "computed")
        session = self.worker.numerical_session
        reference = json.loads(session.resources[observed["resource"]])["spectral_evidence_reference"]
        self.assertEqual(reference, result["prefixes"])
        self.assertEqual(reference, json.loads(session.resources[entropy["resource"]])["spectral_evidence_reference"])
        self.assertIsNone(json.loads(session.resources[reference["resource"]])["ground_state_degeneracy"])

    def test_measurement_references_bind_the_original_plan_and_preserve_legacy_payloads(self):
        from autotqft.realization.study_handoff import read_file
        first, second = self.finite(2), self.finite(3)
        measured = self.call("measure", plan=first["plan"], kind="local", qs=[1],
                             factor_indices=[0], pairs=[], memory_bytes=2**30,
                             reason="Reference and historical-reading control.")
        session = self.worker.numerical_session
        original = json.loads(session.resources[measured["resource"]])

        def check(value):
            # Rebind only the measurement to test semantic joins independently
            # of the ordinary byte check; original run/spectral files stay fixed.
            ledger = deepcopy(session.ledger)
            ledger["measurements"] = [{"resource": measured["resource"], **numerical.binding(numerical.encoded(value))}]
            def read(ref):
                if ref["resource"] == measured["resource"]:
                    return value
                return json.loads(read_file(session.root, ref["resource"], ref))
            numerical.read_derived(None, ledger, read, ledger["input_bindings"])

        check(original)
        wrong = deepcopy(original)
        wrong["spectral_evidence_reference"] = second["prefixes"]
        with self.assertRaisesRegex(ValueError, "spectral evidence reference"):
            check(wrong)
        wrong = deepcopy(original)
        wrong["request"]["plan"] = second["plan"]
        with self.assertRaisesRegex(ValueError, "source plan"):
            check(wrong)
        legacy = deepcopy(original)
        reference = legacy.pop("spectral_evidence_reference")
        legacy["spectral_evidence"] = json.loads(session.resources[reference["resource"]])
        with patch.object(numerical.spectral_window, "screen", side_effect=AssertionError("Preserve historical evidence")):
            check(legacy)
        with self.assertRaisesRegex(ValueError, "spectral evidence reference"):
            check({**original, "spectral_evidence": legacy["spectral_evidence"]})
        missing = deepcopy(original)
        del missing["spectral_evidence_reference"]
        with self.assertRaisesRegex(ValueError, "missing.*spectral evidence"):
            check(missing)
        path = session.root / reference["resource"]
        path.write_text("{}")
        with self.assertRaisesRegex(ValueError, "Changed research artifact"):
            check(original)
        path.unlink()
        with self.assertRaisesRegex(ValueError, "Missing research artifact"):
            check(original)

    def test_fitting_is_explicit_and_inspection_never_repeats_it(self):
        from autotqft.realization import finite_size
        plans = [self.finite(size)["plan"] for size in (4, 2, 3)]
        assumptions = {"coordinates": [{"shape": [size], "length": size+1} for size in (4, 2, 3)],
                       "models": [{"id": "declared", "powers": [], "remainder_amplitude": 10, "remainder_power": 1}],
                       "drop_smallest": [0], "minimum_points": 2}
        with patch.object(finite_size, "assess", wraps=finite_size.assess) as assess:
            result = self.call("compare_sizes", plans=plans, qs=[1, 2], finite_size=assumptions,
                               reason="An explicit conditional analysis, not an assumed scaling law.")
            self.assertEqual(assess.call_count, 1)
            self.call("guide")
            self.call("guide")
            self.call("analyze", observations="Declared conditional size analysis.", limitations="The asymptotic model remains an assumption.", next_questions="Test another model.")
            self.assertEqual(assess.call_count, 1)
        self.assertEqual(result["scaling_assessment"], "conditional_on_declared_models_and_geometry")


class IndependentResearchTest(unittest.TestCase):
    def setUp(self):
        from autotqft.realization.observables_test import two_spins
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.source = self.root / "source.json"
        self.source.write_bytes(numerical.encoded(two_spins()))

    def worker(self, **limits):
        policy = {"max_dimension": 16, "max_cells": 1, "max_runs": 2, "quality_tolerance": 1e-9, **limits}
        numerical.prepare_task(self.source, self.root / "task", policy)
        return Worker(self.root / "run", "numerical-study", numerical_task=self.root / "task")

    def call(self, worker, verb, **args):
        result = worker.dispatch("numerical-study." + verb, args)
        worker.checkpoint()
        return result

    def freeze(self, worker):
        from autotqft.realization.study_handoff import reopen_numerical
        self.call(worker, "analyze", observations="Computed spectra and missing requested sizes are retained.",
                  limitations="The size series is incomplete; no bulk conclusion.", next_questions="Select a feasible follow-up experiment.")
        return reopen_numerical(worker.run_root, worker.numerical_session.document)

    def test_retired_policy_cannot_silently_change_meaning_in_a_new_task(self):
        policy = {**POLICY, "first_round": {"version": 1, "multiplet_ratio_max": .1, "max_probe_elements": 1000000}}
        with self.assertRaisesRegex(ValueError, "retired"):
            numerical.prepare_task(self.source, self.root / "task", policy)
        self.assertFalse((self.root / "task").exists())
        import subprocess, sys
        command = [sys.executable, "-B", "-m", "autotqft.realization.numerical_program", "--model", str(self.source),
                   "--output", str(self.root / "task"), "--max-dimension", "16", "--max-cells", "1", "--max-runs", "1",
                   "--quality-tolerance", "1e-9", "--first-round"]
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unrecognized arguments", result.stderr)
        self.assertFalse((self.root / "task").exists())

    def test_unavailable_declared_size_preserves_fss_and_does_not_block_freezing(self):
        from autotqft.realization import finite_size
        from autotqft.realization.numerical_jobs_test import blind_history
        worker = self.worker()
        first = self.call(worker, "plan", shape=[1, 1], reason="Finite control.")
        self.call(worker, "run", plan=first["plan"])
        normalizer = numerical.prepare_numerical_input
        def checked(document):
            self.assertEqual(document["instance"]["shape"], [1, 1])
            return normalizer(document)
        with patch.object(numerical, "prepare_numerical_input", side_effect=checked):
            missing = self.call(worker, "plan", shape=[1, 2], reason="Keep the requested next size even when unavailable.")
        self.assertEqual(missing["availability"], "cell_budget_exceeded_before_expansion")
        self.assertIsNone(missing["dimension"])
        assumptions = {"coordinates": [{"shape": [1, 1], "length": 1}, {"shape": [1, 2], "length": 2}],
                       "models": [{"id": "constant", "powers": [], "remainder_amplitude": 0, "remainder_power": 1}],
                       "minimum_points": 2, "drop_smallest": [0]}
        ref = self.call(worker, "compare_sizes", plans=[first["plan"], missing["plan"]], qs=[2],
                        finite_size=assumptions, reason="Explicit FSS with missing-size accounting.")
        report = json.loads(worker.numerical_session.resources[ref["resource"]])["result"]
        self.assertEqual(report["requested_spectrum_sizes"], 2)
        self.assertEqual(report["computed_spectrum_sizes"], 1)
        self.assertEqual(report["size_coverage"], "incomplete")
        self.assertTrue(report["series"][0]["missing_points"])
        self.assertIsNone(report["bulk_gap"])
        with patch.object(finite_size, "assess", side_effect=AssertionError("Inspection and freezing cannot fit")):
            self.assertIsNone(self.call(worker, "guide")["next"])
            study = self.freeze(worker)
        self.assertNotIn("first-round.json", study["files"])
        numerical.validate_history(blind_history(study,worker.numerical_session.document),worker.numerical_session.document)

    def test_run_budget_preserves_a_ready_uncomputed_size(self):
        worker = self.worker(max_cells=2, max_runs=1)
        first = self.call(worker, "plan", shape=[1, 1], reason="Finite control.")
        self.call(worker, "run", plan=first["plan"])
        pending = self.call(worker, "plan", shape=[1, 2], reason="Requested size beyond the current run count.")
        self.assertEqual(pending["availability"], "ready")
        with self.assertRaises(WorkerRefused):
            self.call(worker, "run", plan=pending["plan"])
        ref = self.call(worker, "compare_sizes", plans=[first["plan"], pending["plan"]], reason="Keep unexecuted intent.")
        result = json.loads(worker.numerical_session.resources[ref["resource"]])["result"]
        self.assertEqual(result["size_coverage"], "incomplete")
        self.assertEqual(result["scaling_assessment"], "not_performed")
        self.freeze(worker)

    def test_failed_measurement_does_not_discard_states_or_other_observations(self):
        from autotqft.realization import observables
        worker = self.worker()
        plan = self.call(worker, "plan", reason="One finite eigensystem, independent measurements.")
        run = self.call(worker, "run", plan=plan["plan"])
        before = (worker.numerical_session.root / run["arrays"]["resource"]).read_bytes()
        with patch.object(observables, "local_diagnostics", side_effect=RuntimeError("injected estimator failure")):
            failed = self.call(worker, "measure", plan=plan["plan"], kind="local", qs=[2], factor_indices=[0], pairs=[],
                               memory_bytes=2**28, reason="Local estimator failure control.")
        self.assertEqual(failed["status"], "implementation_failure")
        entropy = self.call(worker, "measure", plan=plan["plan"], kind="entanglement", qs=[2], regions=[[0]],
                            memory_bytes=2**28, reason="An independent entropy still uses the retained state.")
        self.assertEqual(entropy["status"], "computed")
        self.assertEqual(before, (worker.numerical_session.root / run["arrays"]["resource"]).read_bytes())
        self.assertEqual(len(self.freeze(worker)["measurements"]), 2)


if __name__ == "__main__":
    unittest.main()
