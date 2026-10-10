"""Direct matrix comparison, complete current parents and original-evidence reads."""

import copy
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE
from autotqft.identity import presentation_pair as EXECUTOR
from autotqft.evidence import category as CATEGORY_PROOF, category_record as RECORD
from autotqft.backends import category_execution as VERIFY


HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("pair-equivalence executor accepted " + label)


def recorded_comparison_controls(raw, parents):
    """Adverse joins and certificate coverage on the new original product path."""
    original = EXECUTOR.read_comparison(raw, parents)
    opposite = "NF" if original["check"]["scope"] == "NFR" else "NFR"
    changes = [
        (("format",), "different-format"),
        (("parents", 0, "sha256"), "0"*64),
        (("check", "scope"), opposite),
        (("check", "outcome"), "DISTINCT"),
        (("check", "proof_kind"), "IDENTICAL_COMPLETE_PRESENTATION"),
        (("check", "result", "categorical_profile"), "unsupported"),
        (("check", "result", "subjects", "candidate", "sha256"), "0"*64),
        (("check", "runtime", "backend"), "unobserved"),
        (("check", "replay", "replay_state"), "REPLAY_REJECTED"),
        (("check", "replay", "proof_replay", "proof_replay_kind"), "not-a-witness"),
        (("check", "replay", "proof_replay", "implementation_independent"), True),
        (("check", "replay", "proof_replay", "unit_fixing_based_ring_isomorphism_count_recomputed"), 0),
        (("check", "replay", "proof_replay", "witness_checker_ruleset"), "not-qualified"),
    ]
    if original["supplied_witness"] is not None:
        changes.extend([
            (("check", "result", "evidence", "based_ring_isomorphism_count"), 1),
            (("check", "result", "evidence", "witness_search_route"), "DIRECT_EXACT_WITNESS_REPLAY"),
            (("check", "replay", "proof_replay", "supplied_witness_only"), False),
            (("check", "replay", "proof_replay", "supplied_witness_only"), 1),
        ])
    for path, value in changes:
        altered, target = copy.deepcopy(original), None
        target = altered
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value
        rejects(lambda: EXECUTOR.read_comparison(CI.source_bytes(altered), parents), repr(path))
    # Logs and descriptions neither grant validity nor change a valid witness.
    annotated = copy.deepcopy(original)
    annotated["check"]["detail"] = "different wording"
    annotated["check"]["replay"]["proof_replay"]["elapsed_nanoseconds"] = 9
    EXECUTOR.read_comparison(CI.source_bytes(annotated), parents)
    return len(changes)


def _remint_pair(pair, mutation):
    changed = copy.deepcopy(pair)
    mutation(changed["body"])
    changed["pair_id"] = EXECUTOR._pair_id(changed["body"])
    return changed


def recorded_matrix_controls(record, artifacts):
    """Hash-consistent but semantically false result/replay joins must fail."""
    from autotqft.verification import closed_object as OBJECT
    original = EXECUTOR.read_matrix_pair_evidence(record, artifacts)
    cases = [
        ("result", ("subjects", "candidate", "sha256"), "0"*64),
        ("result", ("subjects", "reference", "sha256"), "0"*64),
        ("replay", ("proposal_terminal_replay_valid",), False),
        ("replay", ("proof_replay", "implementation_independent"), True),
        ("replay", ("proof_replay", "repeated_object_verification_skipped"), 1),
        ("replay", ("proof_replay", "unit_fixing_based_ring_isomorphism_count_recomputed"), True),
        ("replay", ("proof_replay", "closed_object_proposition_consumed_from_parent_receipts"), "not-proved"),
        ("replay", ("authority", "category_identity"), True),
    ]
    cases.extend(("replay", ("bindings", key, "sha256"), "0"*64)
        for key in ("candidate", "reference", "serialized_result", "proved_parent_pair"))
    if original["replay"]["proof_replay"].get("supplied_witness_only") is True:
        cases.extend([
            ("result", ("evidence", "based_ring_isomorphism_count"), 1),
            ("result", ("evidence", "witness_search_route"), "DIRECT_EXACT_WITNESS_REPLAY"),
            ("replay", ("proof_replay", "supplied_witness_only"), False),
            ("replay", ("proof_replay", "supplied_witness_only"), 1),
        ])
    with mock.patch.object(subprocess, "run", side_effect=AssertionError("recorded read ran algebra")):
        for kind, path, value in cases:
            document = copy.deepcopy(original[kind])
            target = document
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = value
            raw = CI.canonical_bytes(document)
            ref = REFERENCE.build("matrix-join-negative-"+hashlib.sha256(raw).hexdigest(),
                record[kind]["artifact_schema"], raw)
            changed = {**record, kind:ref}
            changed_artifacts = {**artifacts, ref["artifact_id"]:raw}
            if kind == "result":
                # Keep the byte join consistent, so rejection must inspect
                # the changed proposition rather than a stale result digest.
                replay = copy.deepcopy(original["replay"])
                replay["bindings"]["serialized_result"] = EXECUTOR._replay_binding(ref, "serialized_pair_result")
                replay_raw = CI.canonical_bytes(replay)
                replay_ref = REFERENCE.build("matrix-join-rebound-"+hashlib.sha256(replay_raw).hexdigest(),
                    record["replay"]["artifact_schema"], replay_raw)
                changed["replay"] = replay_ref
                changed_artifacts[replay_ref["artifact_id"]] = replay_raw
            rejects(lambda: EXECUTOR.read_matrix_pair_evidence(changed, changed_artifacts), "changed exact pair/replay proposition")
        rejects(lambda: EXECUTOR.read_matrix_pair_evidence({k:v for k,v in record.items() if k != "result"}, artifacts), "missing pair result")
        # Pair claims still bind their actual endpoints and positive profile.
        for mutation in (
                lambda body: body["members"][0].__setitem__("subject", body["members"][1]["subject"]),
                lambda body: body.__setitem__("member_proposition_profile",
                    "fusion-category-validity@v1" if body["member_proposition_profile"] == "braided-fusion-category-validity@v1"
                    else "braided-fusion-category-validity@v1")):
            pair = _remint_pair(original["pair"], mutation)
            pair_raw = CI.canonical_bytes(pair)
            pair_ref = REFERENCE.build(pair["pair_id"], EXECUTOR.PAIR_SCHEMA, pair_raw)
            changed_artifacts = {**artifacts, pair["pair_id"]:pair_raw}
            rejects(lambda: EXECUTOR.read_matrix_pair_evidence({**record, "pair":pair_ref}, changed_artifacts), "changed pair premise")
    return len(cases)+3


def original_pair_controls(path):
    """Read captured original producer output, never translate a new record."""
    data = CI.loads_source_json(Path(path).read_bytes(), "original pair qualification")
    artifacts = {key: raw.encode("utf-8") for key, raw in data["artifacts"].items()}
    counts = []
    with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("original pair ran algebra")):
        for record in data["records"]:
            counts.append(recorded_matrix_controls(record, artifacts))
    assert artifacts == {key: raw.encode("utf-8") for key, raw in data["artifacts"].items()}
    print("ORIGINAL_PAIR_READ_PASS pairs=%d semantic_negatives=%d" % (len(counts), sum(counts)), flush=True)


class ComparisonBoundaryTest(unittest.TestCase):
    """Operational failures cannot turn conditional mathematics into a verdict."""

    def test_identical_inputs_need_no_backend_but_supplied_witness_is_checked(self):
        with mock.patch.object(EXECUTOR.PROCESS, "capture_process", side_effect=AssertionError("identical input ran algebra")) as process:
            result = EXECUTOR.compare_inputs(b"same complete input", b"same complete input", braided=False)
        process.assert_not_called()
        self.assertEqual((result["outcome"], result["proof_kind"]),
                         ("EQUIVALENT", "IDENTICAL_COMPLETE_PRESENTATION"))
        for seconds in (True, 0, -1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                EXECUTOR.compare_inputs(b"a", b"a", braided=False, seconds=seconds)
        witness = dict(target_side="candidate", target_to_source_labels={}, target_basis_gauge={})
        with mock.patch.object(EXECUTOR.PROCESS, "capture_process", side_effect=OSError("backend unavailable")) as process, \
                mock.patch.object(EXECUTOR.PROCESS.JuliaProcessRuntime, "from_environment"):
            result = EXECUTOR.compare_inputs(b"a", b"a", braided=False, supplied_witness=witness)
        process.assert_called_once()
        self.assertEqual(result["outcome"], "UNRESOLVED")

    def test_deadline_includes_the_only_native_lifetime(self):
        with mock.patch.object(EXECUTOR.PROCESS.JuliaProcessRuntime, "command", return_value=[
                sys.executable, "-c", "import time; time.sleep(10)"]) as launch:
            started = time.monotonic()
            result = EXECUTOR.compare_inputs(b"a", b"b", braided=False, seconds=0.2,
                environment={"JULIA_BIN": "unused", "JULIA_VERIFY_PROJECT": "unused"})
        launch.assert_called_once()
        self.assertLess(time.monotonic() - started, 3)
        self.assertEqual(result["outcome"], "UNRESOLVED")
        self.assertIn("Timeout", result["detail"])

    def test_native_return_and_original_input_boundaries(self):
        # Conditional transport control, not a mathematical proof fixture.
        left, right = b'{"input":"left"}', b'{"input":"right"}'
        kernel = dict(schema=EXECUTOR.MATRIX_KERNEL_SCHEMA, ruleset=EXECUTOR.MATRIX_KERNEL_RULESET,
            claim_scope=EXECUTOR.MATRIX_KERNEL_SCOPE, categorical_profile="fusion_category",
            outcome="EQUIVALENT", proof_kind="EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH", detail="control",
            evidence={}, subjects=dict(schema="matrix-equivalence-subject-pair@proposal-v1", **{
                role: EXECUTOR._expected_subject_binding(raw, role)
                for role, raw in (("candidate", left), ("reference", right))}))
        replay = dict(replay_state="EXACT_TERMINAL_REPLAY_VALID", detail="", proof_replay=dict(
            proof_replay_kind="DUAL_LABEL_BASIS_EXACT_MATRIX_GAUGE_WITNESS",
            unit_fixing_based_ring_isomorphism_count_recomputed=1, implementation_independent=False,
            witness_checker_ruleset="equivalence@v2-matrix-gauge-witness-dual-basis@proposal-v1"))
        native = dict(result=kernel, replay=replay, runtime={"backend": "julia"})
        staged = []
        def call(data, *, returncode=0, changed_input=None, witness=None):
            def run(command, *, repo, environment, deadline, observe_stderr_line):
                root = Path(repo)
                staged.append(root)
                self.assertEqual((root / "left.json").read_bytes(), left)
                self.assertEqual((root / "right.json").read_bytes(), right)
                self.assertGreater(deadline, time.monotonic())
                (root / "check.json").write_bytes(data)
                if changed_input:
                    (root / changed_input).write_bytes(b"changed")
                return subprocess.CompletedProcess(command, returncode, b"", b"last comparison stage\n")
            with mock.patch.object(EXECUTOR.PROCESS, "capture_process", side_effect=run) as process:
                result = EXECUTOR.compare_inputs(left, right, braided=False, seconds=10,
                    supplied_witness=witness,
                    environment={"JULIA_BIN": "unused", "JULIA_VERIFY_PROJECT": "unused"})
            process.assert_called_once()
            self.assertFalse(staged[-1].exists())
            EXECUTOR.validate_comparison_check(result, left, right, braided=False, supplied_witness=witness)
            return result
        self.assertEqual(call(CI.source_bytes(native))["outcome"], "EQUIVALENT")
        changes = [
            (("extra",), True), (("runtime",), None),
            (("result", "outcome"), "DISTINCT"), (("result", "schema"), "different"),
            (("result", "categorical_profile"), "braided_fusion_category"),
            (("result", "subjects", "candidate", "sha256"), "0"*64),
            (("replay",), None), (("replay", "replay_state"), "REPLAY_REJECTED"),
            (("replay", "proof_replay", "implementation_independent"), True),
            (("replay", "proof_replay", "unit_fixing_based_ring_isomorphism_count_recomputed"), True),
            (("replay", "proof_replay", "proof_replay_kind"), "not-a-proof")]
        for path, value in changes:
            altered = copy.deepcopy(native)
            target = altered
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = value
            with self.subTest(path=path):
                self.assertEqual(call(CI.source_bytes(altered))["outcome"], "UNRESOLVED")
        for raw in (b"[]", b"not JSON", CI.source_bytes(native).replace(b'"outcome":', b'"outcome":"SHADOW","outcome":', 1)):
            self.assertEqual(call(raw)["outcome"], "UNRESOLVED")
        for code in (1, -9):
            failed = call(CI.source_bytes(native), returncode=code)
            self.assertEqual(failed["outcome"], "UNRESOLVED")
            self.assertIn(f"returncode={code}", failed["detail"])
            self.assertIn("last comparison stage", failed["detail"])
        self.assertEqual(call(CI.source_bytes(native), changed_input="left.json")["outcome"], "UNRESOLVED")
        witness = dict(target_side="candidate", target_to_source_labels={}, target_basis_gauge={})
        self.assertEqual(call(CI.source_bytes(native), changed_input="witness.json", witness=witness)["outcome"], "UNRESOLVED")
        supplied = copy.deepcopy(native)
        supplied["result"]["evidence"].update(witness_search_route="SUPPLIED_EXACT_WITNESS_REPLAY",
                                              based_ring_isomorphism_count=None)
        supplied["replay"]["proof_replay"].update(supplied_witness_only=True,
            unit_fixing_based_ring_isomorphism_count_recomputed=None)
        self.assertEqual(call(CI.source_bytes(supplied), witness=witness)["outcome"], "EQUIVALENT")
        supplied["result"]["evidence"]["based_ring_isomorphism_count"] = 1
        self.assertEqual(call(CI.source_bytes(supplied), witness=witness)["outcome"], "UNRESOLVED")
        self.assertTrue(all(not root.exists() for root in staged))


class NativeComparisonTest(unittest.TestCase):
    def test_complete_matrix_parents_witness_and_all_map_exclusion(self):
        base = CI.loads_source_json((Path(HERE) / "fixtures/mult_control_a4.spec.json").read_bytes())
        base = dict(base, R={})  # Explicit NF projection; original fixture stays unchanged.
        alternate = dict(base, cat="same-mathematics-different-description")
        classification = CI.loads_source_json((Path(HERE) / "fixtures/a4_neargroup_classification_certificate.json").read_bytes())
        twisted = next(row["representative_spec"] for row in classification["classes"] if "nontrivial" in row["class_id"])
        inputs = [CI.source_bytes(spec) for spec in (base, alternate, twisted)]
        self.assertGreater(max(row[3] for row in base["N"]), 1)
        with mock.patch.dict(sys.modules, {"autotqft.verification.closed_object": None,
                "autotqft.verification.local_batch": None}):
            with VERIFY.CategoryVerificationSession() as session:
                records = session.verify_many(inputs, braided=False, deadline=time.monotonic()+180)
            self.assertEqual([record.outcome for record in records], ["PROVED"] * 3)
            with tempfile.TemporaryDirectory(prefix="current-matrix-pair-") as root:
                parents = []
                for index, record in enumerate(records):
                    destination = Path(root) / str(index)
                    destination.mkdir()
                    RECORD.retain(record, destination / RECORD.FILE)
                    parents.append(CATEGORY_PROOF.read(destination))
                for index, outcome, kind in ((1, "EQUIVALENT", "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH"),
                        (2, "DISTINCT", "EXACT_ALL_ISOMORPHISM_UNIT_IDEAL_ORBIT_EXCLUSION")):
                    with mock.patch.object(VERIFY, "verify_record", side_effect=AssertionError("comparison repeated category verification")) as verify:
                        result = EXECUTOR.compare_inputs(inputs[0], inputs[index], braided=False, seconds=180,
                            progress=lambda line: print(line.decode("utf-8"), flush=True))
                    verify.assert_not_called()
                    self.assertEqual((result["outcome"], result["proof_kind"]), (outcome, kind), result["detail"])
                    selected = [parents[0], parents[index]]
                    retained = CI.source_bytes(EXECUTOR.comparison_record(result, selected))
                    with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("comparison read ran algebra")), \
                            mock.patch.object(VERIFY, "_sources", side_effect=AssertionError("current-source lock")) as sources:
                        opened = EXECUTOR.read_comparison(retained, selected)
                        if outcome == "EQUIVALENT":
                            self.assertEqual(recorded_comparison_controls(retained, selected), 13)
                        else:
                            self.assertEqual(len(opened["check"]["result"]["evidence"]["unit_ideal_certificates"]), 2)
                            self.assertEqual(opened["check"]["replay"]["proof_replay"]["unit_ideal_certificates_replayed"], 2)
                            altered = copy.deepcopy(opened)
                            altered["check"]["replay"]["proof_replay"]["unit_ideal_certificates_replayed"] = 1
                            rejects(lambda: EXECUTOR.read_comparison(CI.source_bytes(altered), selected), "partial finite-map replay")
                        rejects(lambda: EXECUTOR.read_comparison(retained, selected[::-1]), "changed original endpoints")
                    sources.assert_not_called()
                for index, record in enumerate(records):
                    self.assertEqual((Path(root) / str(index) / RECORD.FILE).read_bytes(), record.raw)

    def test_fusion_parent_to_braided_comparison_keeps_full_premises(self):
        from autotqft.verification.category_test import matrix_c2
        fusion = matrix_c2(braided=False)
        with mock.patch.dict(sys.modules, {"autotqft.verification.closed_object": None,
                "autotqft.verification.local_batch": None}):
            with VERIFY.CategoryVerificationSession() as session:
                parent, = session.verify_many([CI.source_bytes(fusion)], braided=False)
                inputs = [CI.source_bytes(dict(fusion, cat="braided-"+name,
                    R={"x|x|1|1|1": {"rat": [sign, 1]}})) for name, sign in (
                        ("a", 1), ("b", 1), ("c", -1), ("bad", 2))]
                records = session.verify_many(inputs, braided=True, fusion_parent=parent)
            self.assertEqual(parent.outcome, "PROVED")
            self.assertEqual([record.outcome for record in records], ["PROVED"]*3+["DISPROVED"])
            self.assertTrue(all(record.fusion_parent.raw == parent.raw for record in records))
            with tempfile.TemporaryDirectory(prefix="current-braided-pair-") as root:
                parents = []
                for index, record in enumerate((parent, *records)):
                    destination = Path(root) / str(index)
                    destination.mkdir()
                    RECORD.retain(record, destination / RECORD.FILE)
                    if record.outcome == "PROVED":
                        parents.append(CATEGORY_PROOF.read(destination))
                    else:
                        with self.assertRaisesRegex(ValueError, "positive proof"):
                            CATEGORY_PROOF.read(destination)
                for index, outcome in ((1, "EQUIVALENT"), (2, "DISTINCT")):
                    with mock.patch.object(VERIFY, "verify_record", side_effect=AssertionError("pair repeated F/R")) as verify:
                        result = EXECUTOR.compare_inputs(inputs[0], inputs[index], braided=True, seconds=90,
                            progress=lambda line: print(line.decode("utf-8"), flush=True))
                    verify.assert_not_called()
                    self.assertEqual(result["outcome"], outcome, result["detail"])
                    selected = [parents[1], parents[index+1]]
                    retained = CI.source_bytes(EXECUTOR.comparison_record(result, selected))
                    with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("braided read ran algebra")):
                        EXECUTOR.read_comparison(retained, selected)
                        rejects(lambda: EXECUTOR.comparison_record(result, [parents[0], selected[1]]), "NF parent as complete NFR")
                        if outcome == "EQUIVALENT":
                            self.assertEqual(recorded_comparison_controls(retained, selected), 13)
                        else:
                            self.assertEqual(result["proof_kind"], "EXACT_SELF_BRAIDING_TRACE_EXCLUSION")
                            altered = CI.loads_source_json(retained)
                            altered["check"]["replay"]["proof_replay"]["proof_replay_kind"] = "not-a-trace-proof"
                            rejects(lambda: EXECUTOR.read_comparison(CI.source_bytes(altered), selected), "missing trace replay")
                for index, record in enumerate((parent, *records)):
                    self.assertEqual((Path(root) / str(index) / RECORD.FILE).read_bytes(), record.raw)

                # The same two NFR products may answer an explicit NF question.
                # Their different braidings are not an obstruction to fusion
                # equivalence, nor permission to change the original proofs.
                from autotqft.dshworker import Worker
                from autotqft.search.programs import validate as VALIDATE
                worker = Worker(Path(root) / "research", "method-development")
                self.addCleanup(worker.close)
                ids = [p["result_reference"]["artifact_id"] for p in (parents[1], parents[3])]
                with mock.patch.dict(os.environ, {"AUTOTQFT_RETAINED_ROOTS": root}), \
                        mock.patch.object(VERIFY, "verify_record", side_effect=AssertionError("NF projection reran verification")):
                    answer = worker.dispatch("method-development.compare_matrix", dict(presentation_ids=ids,
                        categorical_profile="fusion_category", seconds=90))
                    self.assertEqual(answer["outcome"], "EQUIVALENT", answer)
                    with mock.patch.object(subprocess, "Popen", side_effect=AssertionError("NF comparison read ran algebra")):
                        self.assertEqual(VALIDATE.read_matrix_comparison(worker.run_root, answer)["scope"], "NF")
                        # NFR premises do not turn this NF comparison into an
                        # NFR conclusion: these two braidings are distinct.
                        altered = dict(answer, categorical_profile="braided_fusion_category")
                        with self.assertRaisesRegex(ValueError, "summary differs"):
                            VALIDATE.read_matrix_comparison(worker.run_root, altered)
                        # Reverse promotion is still refused before any native work.
                        refused = worker.dispatch("method-development.compare_matrix", dict(
                            presentation_ids=[parents[0]["result_reference"]["artifact_id"], ids[0]],
                            categorical_profile="braided_fusion_category", seconds=90))
                        self.assertEqual((refused["outcome"], refused["stage"]), ("unresolved", "parents"))
                        self.assertIn("does not establish", refused["reason"])
                self.assertEqual(worker.ledger["candidates"], [])
                self.assertEqual(worker.ledger["validations"], [])
                for index, record in enumerate((parent, *records)):
                    self.assertEqual((Path(root) / str(index) / RECORD.FILE).read_bytes(), record.raw)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--original-pairs":
        original_pair_controls(sys.argv[2])
    else:
        unittest.main()
