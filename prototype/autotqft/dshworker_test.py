"""Focused worker controls: public verbs, parameter binding, refusals and stdin hygiene."""

from __future__ import annotations

from autotqft.search import execution as EXECUTION
from autotqft.identity import spine as FUSION
from autotqft.completion import ConstructionUnsupported

import io
import copy
import json
import os
from pathlib import Path
import tempfile
import sys
import threading
import unittest
from unittest.mock import patch

from autotqft import dshworker as WORKER
from autotqft.evidence import category as CATEGORY_PROOF
from autotqft.evidence import category_record as RECORD
from autotqft.backends import category_execution as VERIFICATION


def _z5():
    """Complete pointed fifth-root control, shared by backend and reader tests."""
    return {"schema": "spec@v3", "indexing": "scalar@v1",
            "labels": [str(a) for a in range(5)], "unit": "0", "ring": "Z5", "cat": "Z5-control",
            "multiplicity_free": True, "unrecognised": [],
            "N": [[str(a), str(b), str((a+b) % 5), 1] for a in range(5) for b in range(5)],
            "F": {"|".join(map(str, (a, b, c, (a+b+c) % 5, (a+b) % 5, (b+c) % 5))):
                  {"rat": [1, 1]} for a in range(1, 5) for b in range(1, 5) for c in range(1, 5)},
            "R": {"|".join(map(str, (a, b, (a+b) % 5))):
                  {"coeffs": [1, 1, 1, 1, 1], "root_order": "real_imag_lex_exact@v1",
                   "root_index": {1: 4, 2: 2, 3: 1, 4: 3}[(a*b) % 5]}
                  for a in range(1, 5) for b in range(1, 5)}}


def _serve(run_root, program, frames):
    stdin = io.StringIO("".join(json.dumps(f) + "\n" for f in frames))
    stdout = io.StringIO()
    previous = {k: os.environ.get(k) for k in ("AUTOTQFT_RUN_ROOT", "AUTOTQFT_PROGRAM")}
    os.environ["AUTOTQFT_RUN_ROOT"] = run_root
    os.environ["AUTOTQFT_PROGRAM"] = program
    try:
        WORKER.serve(stdin, stdout)
    finally:
        for key, value in previous.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
    return {frame["id"]: frame for frame in (json.loads(line) for line in stdout.getvalue().splitlines())}


class DshWorkerTest(unittest.TestCase):
    def test_complete_input_writer_preserves_exact_values_and_occurrences(self):
        from autotqft.search import candidate as CANDIDATE
        from autotqft.evidence import exact_json as CI
        from autotqft.search.deligne_test import _z2

        spec = _z2()
        spec["F"][next(iter(spec["F"]))] = {"rat": [2**80 + 1, 1]}
        original = copy.deepcopy(spec)
        with tempfile.TemporaryDirectory() as root:
            first = CANDIDATE.write_complete_input(root, 9999, spec, "braided_fusion_category")
            second = CANDIDATE.write_complete_input(root, 10000, spec, "braided_fusion_category")
            self.assertNotEqual(first["candidate_record_id"], second["candidate_record_id"])
            self.assertEqual((Path(root)/first["artifact"]).read_bytes(), CI.canonical_bytes(spec))
            self.assertEqual((Path(root)/second["artifact"]).read_bytes(), CI.canonical_bytes(spec))
            # Failed ingestion may leave an uncommitted, partial input. It is
            # scratch, not a completed proof or a reason to block the next try.
            (Path(root)/"candidates/10001-input.json").write_bytes(b'{"partial":')
            retry = CANDIDATE.write_complete_input(root, 10001, spec, "braided_fusion_category")
            self.assertEqual((Path(root)/retry["artifact"]).read_bytes(), CI.canonical_bytes(spec))
            for ordinal, profile in ((True, "fusion_category"), (0, "fusion_category"), (1, "unknown")):
                with self.assertRaises(ValueError):
                    CANDIDATE.write_complete_input(root, ordinal, spec, profile)
            self.assertEqual(len(list((Path(root)/"candidates").iterdir())), 3)
        self.assertEqual(spec, original)

    def test_checkout_observation_does_not_infer_a_frozen_snapshot(self):
        for branch, kind in (("main", "main-worktree"), ("research", "branch-worktree"),
                             ("HEAD", "detached-worktree")):
            for status in ("", " M changed.py"):
                with self.subTest(branch=branch, status=status), patch.object(
                        WORKER, "_git", side_effect=["a" * 40, status, branch]):
                    hello = WORKER.Worker(None, "finite-symmetry").hello({})
                    self.assertEqual(hello["checkout_commit"], "a" * 40)
                    self.assertEqual(hello["checkout_kind"], kind)
                    self.assertEqual(hello["dirty_tree"], bool(status))
        with patch.object(WORKER.subprocess, "run", side_effect=OSError("git unavailable")):
            worker = WORKER.Worker(None, "finite-symmetry")
            hello = worker.hello({})
            self.assertIsNone(hello["checkout_commit"])
            self.assertIsNone(hello["checkout_kind"])
            self.assertIsNone(hello["dirty_tree"])
            self.assertTrue(hello["programs"])
            self.assertNotIn("module_sha256", hello)
            self.assertNotIn("manifest_sha256", hello["programs"][0])

    def test_operator_is_served_alone_and_confines_paths(self):
        with tempfile.TemporaryDirectory() as root:
            roots = Path(root) / "roots"
            (roots / "foreign").mkdir(parents=True)
            previous = os.environ.get("AUTOTQFT_OPERATOR_ROOTS")
            os.environ["AUTOTQFT_OPERATOR_ROOTS"] = os.fspath(roots)
            try:
                replies = _serve(os.fspath(Path(root) / "run"), "operator", [
                    {"jsonrpc": "2.0", "id": 1, "method": "hello", "params": {}},
                    {"jsonrpc": "2.0", "id": 2, "method": "operator.inventory", "params": {}},
                    {"jsonrpc": "2.0", "id": 3, "method": "operator.inspect", "params": {"path": root}},
                    {"jsonrpc": "2.0", "id": 4, "method": "operator.dispatch", "params": {"prepared": 1}},
                    {"jsonrpc": "2.0", "id": 5, "method": "finite-symmetry.propose", "params": {"slots": 1}},
                    {"jsonrpc": "2.0", "id": 6, "method": "operator.prepare", "params": {"transition": "lattice_task", "category_root": root, "brief": "x", "note": "free text"}},
                    {"jsonrpc": "2.0", "id": 9, "method": "shutdown", "params": {}},
                ])
            finally:
                if previous is None:
                    os.environ.pop("AUTOTQFT_OPERATOR_ROOTS", None)
                else:
                    os.environ["AUTOTQFT_OPERATOR_ROOTS"] = previous
            hello = replies[1]["result"]
            self.assertEqual([p["name"] for p in hello["programs"]], ["operator"])
            self.assertEqual({v["role"] for v in hello["programs"][0]["verbs"]}, {"describe", "knowledge", "author", "dispatch"})
            rows = replies[2]["result"]["rows"]
            self.assertEqual([(r["name"], r["kind"]) for r in rows], [("foreign", "unreadable")])
            self.assertEqual(replies[3]["error"]["data"]["class"], "invalid_request")
            self.assertIn("outside", replies[3]["error"]["data"]["reason"])
            self.assertEqual(replies[4]["error"]["data"]["class"], "invalid_request")
            self.assertEqual(replies[5]["error"]["data"]["class"], "invalid_request")
            self.assertEqual(replies[6]["error"]["data"]["class"], "invalid_request")
            on_disk = json.loads((Path(root) / "run" / "worker" / "ledger.json").read_text(encoding="utf-8"))
            self.assertEqual(on_disk["operator"]["dispatches"], [])
            self.assertTrue((Path(root) / "run" / "operator" / "dispatches").is_dir())

    def test_hello_propose_validate_and_refusals(self):
        with tempfile.TemporaryDirectory() as root:
            replies = _serve(root, "finite-symmetry", [
                {"jsonrpc": "2.0", "id": 1, "method": "hello", "params": {}},
                {"jsonrpc": "2.0", "id": 2, "method": "finite-symmetry.propose", "params": {"slots": 2}},
                {"jsonrpc": "2.0", "id": 3, "method": "finite-symmetry.propose", "params": {"slots": 1, "matrix_codes": ["zzzz"]}},
                {"jsonrpc": "2.0", "id": 4, "method": "other.describe", "params": {}},
                {"jsonrpc": "2.0", "id": 5, "method": "finite-symmetry.validate", "params": {"candidate_record_id": "theory-candidate-sha256:" + "0" * 64}},
                {"jsonrpc": "2.0", "id": 6, "method": "ledger", "params": {}},
                {"jsonrpc": "2.0", "id": 7, "method": "list_programs", "params": {}},
                {"jsonrpc": "2.0", "id": 9, "method": "shutdown", "params": {}},
            ])
            hello = replies[1]["result"]
            self.assertEqual(hello["module"], "autotqft.dshworker")
            self.assertEqual(hello["selected_program"], "finite-symmetry")
            self.assertEqual([p["name"] for p in hello["programs"]], ["finite-symmetry"])
            self.assertEqual([v["name"] for v in hello["programs"][0]["verbs"]],
                             ["describe", "stratum", "parameter_orbits", "propose", "validate", "identify"])
            proposed = replies[2]["result"]["candidates"]
            self.assertEqual([c["outcome"] for c in proposed], ["proposed", "proposed"])
            self.assertTrue(all(c["candidate_record_id"].startswith("theory-candidate-sha256:") for c in proposed))
            self.assertTrue((Path(root) / "candidates" / "0001-candidate.json").is_file())
            self.assertEqual(replies[3]["result"]["candidates"][0]["outcome"], "malformed_or_off_stratum")
            self.assertEqual(replies[4]["error"]["data"]["class"], "invalid_request")
            self.assertEqual(replies[5]["error"]["data"]["class"], "invalid_request")
            ledger = replies[6]["result"]
            self.assertEqual(len(ledger["candidates"]), 3)
            self.assertEqual(ledger["validations"], [])
            listed = {p["name"]: p for p in replies[7]["result"]["programs"]}
            self.assertEqual(set(listed), {"rings", "symmetry", "finite-symmetry", "gauging", "extension", "method-development",
                                           "stacking", "orbifold", "free-exploration"})
            self.assertTrue(listed["finite-symmetry"]["served_in_this_session"])
            self.assertFalse(listed["rings"]["served_in_this_session"])
            self.assertEqual(listed["rings"]["constructor_state"], "proposal_only")
            self.assertEqual(replies[9]["result"], {"ok": True})
            on_disk = json.loads((Path(root) / "worker" / "ledger.json").read_text(encoding="utf-8"))
            self.assertEqual(len(on_disk["candidates"]), 3)
            self.assertEqual(on_disk["candidates"], ledger["candidates"])
            self.assertEqual([r["producer_kind"] for r in on_disk["candidates"]],
                             ["deterministic_enumerator", "deterministic_enumerator", "untrusted_worker"])
            self.assertTrue(all(r["program"] == "finite-symmetry" and r["ruleset"]
                                for r in on_disk["candidates"]))
            self.assertEqual(on_disk["authority"], WORKER.AUTHORITY)
            # Validation in a fresh session cannot adopt an old candidate ledger.
            replies = _serve(root, "finite-symmetry", [
                {"jsonrpc": "2.0", "id": 1, "method": "finite-symmetry.validate",
                 "params": {"candidate_record_id": proposed[0]["candidate_record_id"]}},
                {"jsonrpc": "2.0", "id": 9, "method": "shutdown", "params": {}},
            ])
            self.assertEqual(replies[1]["error"]["data"]["class"], "invalid_request")

    def test_advertised_family_choices_match_each_program_and_verb(self):
        from autotqft.search.programs.finite_symmetry import verbs as FINITE
        orbit_families = {"pointed-quadratic-v4", "pointed-quadratic-z2-z4",
                          "pointed-quadratic-z3-z3", "braided-ty-v4", "braided-ty-e3"}
        expected = {"finite-symmetry": set(FINITE.FAMILIES),
                    "symmetry": {"a1-wzw", "odd-metaplectic-so5"},
                    "extension": {"pointed-quadratic-z2-z4"}}
        with tempfile.TemporaryDirectory() as root:
            worker = WORKER.Worker(root, "free-exploration")
            programs = {p["name"]:p for p in worker.hello({})["programs"]}
            for name in (*expected, "stacking", "method-development"):
                self.assertIn("identify", [verb["name"] for verb in programs[name]["verbs"]])
            # The current gauging program produces only matrix data; do not
            # advertise a scalar-only operation that can never apply there.
            self.assertNotIn("identify", [verb["name"] for verb in programs["gauging"]["verbs"]])
            for name, families in expected.items():
                for verb in programs[name]["verbs"]:
                    field = verb["parameters"].get("properties", {}).get("family")
                    if field is None:
                        continue
                    allowed = families & orbit_families if verb["name"] == "parameter_orbits" else families
                    self.assertEqual(set(field["enum"]), allowed, (name, verb["name"]))
                    if verb["name"] in ("describe", "parameter_orbits"):
                        for family in FINITE.FAMILIES:
                            with self.subTest(program=name, verb=verb["name"], family=family):
                                if family in allowed:
                                    worker.dispatch(name+"."+verb["name"], {"family":family})
                                else:
                                    with self.assertRaises(WORKER.WorkerRefused) as failure:
                                        worker.dispatch(name+"."+verb["name"], {"family":family})
                                    self.assertEqual(failure.exception.cls, "unsupported")
            # One caller cannot mutate a shared schema and poison another program.
            programs["symmetry"]["verbs"][0]["parameters"]["properties"]["family"]["enum"].append("foreign")
            again = worker.registry["symmetry"].advertise()["verbs"][0]
            self.assertEqual(set(again["parameters"]["properties"]["family"]["enum"]), expected["symmetry"])

    def test_extension_program_proposes_exact_z2_z4_parameters(self):
        from autotqft.search import candidate as CANDIDATE, pointed_quadratic
        with tempfile.TemporaryDirectory() as root:
            worker = WORKER.Worker(root, "extension")
            result = worker.dispatch("extension.propose", {"slots": 1, "parameter_codes": ["p00-q0"]})
            record, = result["candidates"]
            envelope = json.loads((Path(root) / record["artifact"]).read_bytes())
            original_read = Path.read_bytes
            reads = []
            def read_once(path):
                reads.append(path)
                return original_read(path)
            with patch.object(Path, "read_bytes", read_once):
                loaded, parameter, parameter_raw = CANDIDATE.load_parameter_candidate(
                    envelope, root=Path(root) / "candidates")
            self.assertEqual(loaded, envelope)
            self.assertEqual(len(reads), 1)
            with patch.object(Path, "read_bytes", side_effect=AssertionError("frozen input touched disk")):
                self.assertEqual(CANDIDATE.load_parameter_candidate(envelope, parameter_raw=parameter_raw),
                                 (envelope, parameter, parameter_raw))
                for invalid in (parameter_raw + b"\n", b"{}", "not bytes"):
                    with self.assertRaises(ValueError):
                        CANDIDATE.load_parameter_candidate(envelope, parameter_raw=invalid)
            self.assertEqual(parameter, pointed_quadratic.Z2_Z4.build_parameter([0, 0], 0))
            self.assertEqual(worker.ledger["validations"], [])
            with self.assertRaises(WORKER.WorkerRefused):
                worker.dispatch("extension.propose", {"slots": 1, "extension_group": "Z3 x Z9"})
            with self.assertRaises(WORKER.WorkerRefused):
                worker.dispatch("extension.validate", {"candidate_record_id": "unknown"})

    def test_symmetry_program_reuses_all_five_quantum_group_inputs(self):
        from autotqft.search.programs.finite_symmetry import verbs as FINITE
        outputs = {}
        for name in ("finite-symmetry", "symmetry"):
            with tempfile.TemporaryDirectory() as root:
                worker = WORKER.Worker(root, name)
                if name == "symmetry":
                    described = worker.dispatch(name + ".describe", {})
                    self.assertEqual(described["family_key"], "a1-wzw")
                    self.assertEqual(described["denominator"], {"kind": "finite", "count": 4})
                    self.assertEqual(described["supported_families"], ["a1-wzw", "odd-metaplectic-so5"])
                    self.assertEqual([v["name"] for v in worker.registry[name].advertise()["verbs"]],
                                     ["describe", "stratum", "propose", "validate", "identify"])
                    for invalid in ({"family": "s3-drinfeld-double"}, {"sketch": "another root"},
                                    {"global_form": "unimplemented"}):
                        with self.assertRaises(WORKER.WorkerRefused) as caught:
                            worker.dispatch(name + ".propose", {"slots": 1, **invalid})
                        self.assertEqual(caught.exception.cls, "unsupported")
                    self.assertEqual(worker.ledger["candidates"], [])
                outputs[name] = []
                for family, constructor in (("a1-wzw", FINITE.QUANTUM_GROUP.A1),
                                            ("odd-metaplectic-so5", FINITE.QUANTUM_GROUP.SO5)):
                    points = worker.dispatch(name + ".stratum", {"family": family})["stratum_view"]
                    self.assertTrue(points["complete_parameter_list_returned"])
                    with patch.object(constructor, "construct", side_effect=AssertionError("propose constructed")):
                        records = worker.dispatch(name + ".propose", {
                            "family": family, "slots": len(points["parameter_points"]),
                            "point_ordinals": [p["ordinal"] for p in points["parameter_points"]]})["candidates"]
                    for record, expected in zip(records, constructor.all_parameters()):
                        self.assertEqual(record["outcome"], "proposed")
                        parameter = Path(root) / "candidates" / ("%04d-parameter.json" % record["ordinal"])
                        self.assertEqual(json.loads(parameter.read_bytes()), expected)
                        outputs[name].append((parameter.read_bytes(), (Path(root) / record["artifact"]).read_bytes()))
                self.assertEqual(len(outputs[name]), 5)
                self.assertEqual(worker.ledger["validations"], [])
        self.assertEqual(outputs["symmetry"], outputs["finite-symmetry"])

    def test_native_constructor_failures_remain_operational(self):
        from autotqft.completion import quantum_group as MATERIALIZER
        from autotqft.search.programs.method_development import candidate_outcome
        for family in ("a1-wzw", "odd-metaplectic-so5"):
            for failure in (ValueError("constructor output is malformed"),
                            KeyError("missing generated coordinate"),
                            TypeError("invalid generated value")):
                with self.subTest(family=family, failure=type(failure).__name__), \
                        tempfile.TemporaryDirectory() as root:
                    worker = WORKER.Worker(root, "symmetry")
                    row = worker.dispatch("symmetry.propose", {
                        "family": family, "slots": 1, "point_ordinals": [1]})["candidates"][0]
                    with patch.object(MATERIALIZER, "_native_spec", side_effect=failure):
                        result = worker.dispatch("symmetry.validate", {
                            "candidate_record_id": row["candidate_record_id"]})
                    self.assertEqual(result["outcome"], "unresolved", result)
                    self.assertEqual(result["stage_reached"], "completion")
                    self.assertFalse(result["verification_proved"])
                    self.assertEqual(candidate_outcome(worker.ledger["validations"])[0], "unresolved")
                    self.assertFalse(list(Path(root).rglob("RESULT.json")))

    @unittest.skipUnless(os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT"),
                         "requires the configured Julia verifier environment")
    def test_missing_native_dependency_is_not_a_proposal_rejection(self):
        from autotqft.search.programs.method_development import candidate_outcome
        with tempfile.TemporaryDirectory() as root:
            project = Path(root) / "empty-project"
            project.mkdir()
            (project / "Project.toml").write_text("[deps]\n", encoding="utf-8")
            worker = WORKER.Worker(Path(root) / "run", "symmetry")
            row = worker.dispatch("symmetry.propose", {
                "family": "a1-wzw", "slots": 1, "point_ordinals": [1]})["candidates"][0]
            with patch.dict(os.environ, {"JULIA_VERIFY_PROJECT": str(project), "JULIA_SYSIMAGE": "",
                                         "JULIA_LOAD_PATH": "@:@stdlib"}):
                result = worker.dispatch("symmetry.validate", {"candidate_record_id": row["candidate_record_id"]})
            self.assertEqual(result["outcome"], "unresolved", result)
            self.assertEqual(result["stage_reached"], "completion")
            self.assertFalse(result["verification_proved"])
            self.assertFalse(list(Path(root).rglob("RESULT.json")))
            self.assertEqual(candidate_outcome(worker.ledger["validations"])[0], "unresolved")
            # Restoring the real environment permits the same input to reach
            # a complete verified result; the earlier failure is not sticky.
            retry = worker.dispatch("symmetry.validate", {"candidate_record_id": row["candidate_record_id"]})
            self.assertEqual(retry["outcome"], "verifier_positive", retry)
            self.assertTrue(retry["verification_proved"])
            self.assertEqual(candidate_outcome(worker.ledger["validations"])[0],
                             "complete_verified_identity_unresolved")

    def test_proposal_only_programs_refuse_as_unsupported(self):
        for program in ("rings", "orbifold"):
            with tempfile.TemporaryDirectory() as root:
                replies = _serve(root, program, [
                    {"jsonrpc": "2.0", "id": 1, "method": "hello", "params": {}},
                    {"jsonrpc": "2.0", "id": 2, "method": program + ".describe", "params": {}},
                    {"jsonrpc": "2.0", "id": 3, "method": program + ".propose", "params": {"slots": 1, "sketch": "a sketch"}},
                    {"jsonrpc": "2.0", "id": 9, "method": "shutdown", "params": {}},
                ])
                self.assertEqual([v["name"] for v in replies[1]["result"]["programs"][0]["verbs"]], ["describe", "propose"])
                self.assertEqual(replies[2]["result"]["constructor_state"], "proposal_only")
                self.assertEqual(replies[3]["error"]["data"]["class"], "unsupported")
                self.assertFalse((Path(root) / "candidates").exists())

    def test_gauging_binds_complete_parent_and_explicit_split_section(self):
        from autotqft.completion import representations as REP
        from autotqft.search import execution as COMPLETE
        from autotqft.search.representation import A4_QUOTIENT_GAUGING as GAUGING
        from autotqft.search import candidate as CANDIDATE
        from autotqft.search.programs import retained as RETAINED, validate as VALIDATE
        spec = REP.quantum_double(group="A4")
        original = copy.deepcopy(spec)
        row = {"result_id": "retained-parent", "spec": spec,
               "categorical_profile": "braided-fusion-category-validity@v1"}
        with tempfile.TemporaryDirectory() as root, patch.object(RETAINED,"retained_roots",return_value=[row]):
            worker = WORKER.Worker(root,"gauging")
            description = worker.dispatch("gauging.describe",{})
            self.assertEqual(description["constructor_state"],"exists")
            self.assertEqual(description["output_profile"],"matrix-N/F/R")
            advertised = worker.registry["gauging"].advertise()
            proposal = next(v for v in advertised["verbs"] if v["name"] == "propose")
            self.assertEqual(proposal["parameters"]["properties"]["slots"]["maximum"],1)
            for request in ({"slots":1}, {"parent_id":"retained-parent"},
                            {"parent_id":"retained-parent","section":[0,1,2,3]},
                            {"parent_id":"retained-parent","section":[1,2,3,0]},
                            {"parent_id":"retained-parent","section":[0,1,3,2],"cyclic_cocycle":True},
                            {"parent_id":"retained-parent","section":[0,1,3,2],"cyclic_cocycle":2},
                            {"parent_id":"retained-parent","section":[0,1,3,2],"slots":2},
                            {"parent_id":"retained-parent","section":[0,1,3,2],"action":[]}):
                with self.assertRaises(WORKER.WorkerRefused):
                    worker.dispatch("gauging.propose",request)
            self.assertEqual(worker.ledger["candidates"],[])
            self.assertFalse((Path(root)/"candidates").exists())
            proposed = worker.dispatch("gauging.propose",{"parent_id":"retained-parent","section":[0,1,3,2]})
            candidate = json.loads((Path(root)/proposed["candidates"][0]["artifact"]).read_bytes())
            _,parameter,_ = CANDIDATE.load_parameter_candidate(candidate,root=Path(root)/"candidates")
            self.assertEqual(parameter["body"]["parent"]["spec"],spec)
            self.assertNotIn("cyclic_cocycle",parameter["body"])
            self.assertEqual(candidate["body"]["requested_claim"]["presentation_profile"],"multiplicity@v2")
            for invalid in (dict(parameter,body={**parameter["body"],"action":[]}),
                            dict(parameter,body={**parameter["body"],"parent":{"retained_root_id":"name-only"}})):
                with self.assertRaises(CANDIDATE.ParameterRejected):
                    GAUGING.validate_parameter(invalid)
            incomplete = copy.deepcopy(parameter)
            incomplete["body"]["parent"]["spec"]["F"].pop(next(iter(spec["F"])))
            with self.assertRaises(CANDIDATE.ParameterRejected):
                GAUGING.validate_parameter(incomplete)
            for failure,outcome in ((RuntimeError("backend failed"),"unresolved"),
                                    (ValueError("parent gauge is unsupported"),"unresolved"),
                                    (ConstructionUnsupported("outside the original gauge"),"unsupported")):
                with patch.object(REP,"a4_quotient_gauging",side_effect=failure):
                    try:
                        COMPLETE.complete_parameter(parameter)
                    except (COMPLETE.FiniteSymmetryCompletionUnavailable, ConstructionUnsupported) as exc:
                        self.assertEqual(VALIDATE.classify(exc)[0],outcome)
                    else:
                        self.fail("gauging backend failure became a mathematical result")
            self.assertEqual(worker.ledger["validations"],[])
            proposed = worker.dispatch("gauging.propose",{
                "parent_id":"retained-parent","section":[0,1,3,2],"cyclic_cocycle":1})
            candidate = json.loads((Path(root)/proposed["candidates"][0]["artifact"]).read_bytes())
            _,parameter,_ = CANDIDATE.load_parameter_candidate(candidate,root=Path(root)/"candidates")
            self.assertEqual(parameter["body"]["cyclic_cocycle"],1)
            with patch.object(REP,"a4_quotient_gauging",return_value=({},{},{})) as construct:
                completed = GAUGING.construct(parameter)
            self.assertEqual(construct.call_args.kwargs["cyclic_cocycle"],1)
            self.assertIn("splitting_basis",completed["body"])
            self.assertNotIn("representation_data",completed["body"])
        self.assertEqual(spec,original)

    def test_finite_family_selection_preserves_occurrences_and_exact_parameters(self):
        from autotqft.evidence import exact_json as CI
        from autotqft.search import candidate as CANDIDATE
        from autotqft.search.programs.finite_symmetry import verbs as FINITE
        with tempfile.TemporaryDirectory() as root:
            worker = WORKER.Worker(root, "free-exploration")
            for family, constructor in FINITE.FAMILIES.items():
                stratum = constructor.stratum_document()
                count = stratum["body"]["parameter_count"]
                first = len(worker.ledger["candidates"]) + 1
                # Selecting two points never builds every full parameter or
                # silently quotients a repeated proposal occurrence.
                with patch.object(constructor, "all_parameters", side_effect=AssertionError("full parameter sweep")), \
                     patch.object(constructor, "construct", side_effect=AssertionError("construction during proposal")):
                    result = worker.dispatch("finite-symmetry.propose", {
                        "family": family, "slots": 3, "point_ordinals": [count, 1, count]})
                records = result["candidates"]
                self.assertEqual([r["ordinal"] for r in records], [first, first + 1, first + 2])
                self.assertEqual([r["point_ordinal"] for r in records], [count, 1, count])
                self.assertTrue(all(r["producer_kind"] == "untrusted_worker" for r in records))
                for record in records:
                    envelope = json.loads((Path(root) / record["artifact"]).read_text())
                    self.assertEqual(envelope["body"]["requested_claim"]["presentation_profile"],
                                     "multiplicity@v2" if family in ("a4-drinfeld-double", "a4-cyclic-twisted-double")
                                     else "scalar@v1", family)
                    _, parameter, parameter_raw = CANDIDATE.load_parameter_candidate(
                        envelope, root=Path(root) / "candidates")
                    constructor.validate_parameter(parameter)
                    self.assertEqual(parameter["schema"], constructor.PARAMETER_SCHEMA)
                    if constructor is FINITE.BICHARACTER:
                        self.assertEqual(parameter["body"]["matrix_code"],
                            stratum["body"]["parameter_points"][record["point_ordinal"] - 1]["matrix_code"])
                    elif constructor is FINITE.QUANTUM_GROUP.SO5:
                        self.assertEqual(record["point_ordinal"], 1)
                    else:
                        self.assertEqual(parameter["body"]["point_ordinal"], record["point_ordinal"])
                    self.assertEqual(CI.canonical_bytes(parameter), parameter_raw)
            self.assertEqual(len(worker.ledger["candidates"]), 3 * len(FINITE.FAMILIES))
            self.assertEqual(worker.ledger["validations"], [])

    def test_finite_parameter_views_preserve_the_whole_denominator(self):
        from autotqft.search.programs.finite_symmetry import verbs as FINITE
        worker = WORKER.Worker(None, "free-exploration")
        for family, constructor in FINITE.FAMILIES.items():
            source = constructor.stratum_document()
            rows = source["body"]["parameter_points"]
            collected, start = [], 1
            while start is not None:
                reply = worker.dispatch("finite-symmetry.stratum", {"family": family, "start": start})
                self.assertNotIn("stratum", reply)
                view = reply["stratum_view"]
                self.assertEqual(view["source_stratum_id"], source["stratum_id"])
                self.assertEqual(view["source_schema"], source["schema"])
                self.assertEqual(view["source_metadata"], {k: v for k, v in source["body"].items() if k != "parameter_points"})
                self.assertEqual(view["parameter_points"], rows[start - 1:start + 15])
                self.assertEqual(view["returned_count"], len(view["parameter_points"]))
                self.assertEqual(view["complete_parameter_list_returned"], len(rows) <= 16)
                collected.extend(view["parameter_points"])
                start = view["next_start"]
            self.assertEqual(collected, rows)
        for params in ({"start": True}, {"start": 0}, {"start": 9}, {"limit": False}, {"limit": 33}, {"limit": 0}):
            with self.assertRaises(WORKER.WorkerRefused):
                worker.dispatch("finite-symmetry.stratum", params)
        extension = worker.dispatch("extension.stratum", {"start": 60, "limit": 32})["stratum_view"]
        self.assertEqual(extension["returned_count"], 5)
        self.assertIsNone(extension["next_start"])
        self.assertFalse(extension["complete_parameter_list_returned"])

    def test_parameter_orbits_select_representatives_without_changing_source_or_occurrences(self):
        from autotqft.search import pointed_quadratic as Q
        from autotqft.search import braided_ty as TY
        with tempfile.TemporaryDirectory() as root:
            worker = WORKER.Worker(root, "free-exploration")
            for family, constructor in (("pointed-quadratic-v4", Q.V4),
                                        ("pointed-quadratic-z2-z4", Q.Z2_Z4),
                                        ("pointed-quadratic-z3-z3", Q.Z3_Z3),
                                        ("braided-ty-v4", TY.V4),
                                        ("braided-ty-e3", TY.E3)):
                before = constructor.stratum_document()
                with patch.object(constructor, "construct", side_effect=AssertionError("query constructs category")):
                    view = worker.dispatch("finite-symmetry.parameter_orbits", {
                        "family": family})["parameter_orbits"]
                self.assertEqual(before, constructor.stratum_document())
                self.assertFalse(view["category_validity_established"])
                self.assertFalse(view["sp2_identity_partition_computed"])
                self.assertEqual(sorted(i for orbit in view["orbits"]
                                        for i in orbit["member_point_ordinals"]),
                                 list(range(1, before["body"]["parameter_count"] + 1)))
                selected = [orbit["representative_point_ordinal"] for orbit in view["orbits"][:2]]
                selected.append(selected[0])
                records = worker.dispatch("finite-symmetry.propose", {
                    "family": family, "slots": 3, "point_ordinals": selected})["candidates"]
                self.assertEqual([r["point_ordinal"] for r in records], selected)
                self.assertTrue(all(r["outcome"] == "proposed" for r in records))
            self.assertEqual(worker.ledger["validations"], [])
            extension = worker.dispatch("extension.parameter_orbits", {
                "family": "pointed-quadratic-z2-z4"})["parameter_orbits"]
            self.assertEqual(extension, Q.Z2_Z4.parameter_orbits())
            with self.assertRaises(WORKER.WorkerRefused):
                worker.dispatch("finite-symmetry.parameter_orbits", {"family": "a1-wzw"})

    def test_natural_parameters_equal_selected_source_points_and_refuse_bad_inputs(self):
        from autotqft.search.programs.finite_symmetry import verbs as FINITE
        with tempfile.TemporaryDirectory() as root:
            worker = WORKER.Worker(root, "free-exploration")
            for family, constructor in FINITE.FAMILIES.items():
                rows = constructor.stratum_document()["body"]["parameter_points"]
                row = rows[479] if family == "braided-ty-e3" else rows[-1]
                keys = (constructor.INPUT_KEYS if isinstance(constructor, (FINITE.QUANTUM_GROUP.QuantumGroupConstructor, FINITE.RepresentationConstructor)) else
                        ("matrix",) if constructor is FINITE.BICHARACTER else
                        ("matrix", "tau_sign", "generator_delta_signs", "epsilon_sign") if constructor in (FINITE.TY.V4, FINITE.TY.E3) else
                        ("p_parameters", "q01_parameter"))
                natural = {key: row[key] for key in keys}
                controls = ({"parameters": [natural]}, {"point_ordinals": [row["ordinal"]]})
                payloads = []
                for selection in controls:
                    with patch.object(constructor, "all_parameters", side_effect=AssertionError("full parameter sweep")), \
                         patch.object(constructor, "validate_parameter", side_effect=AssertionError("fresh parameter self-validation")):
                        record = worker.dispatch("finite-symmetry.propose", {
                            "family": family, "slots": 1, **selection})["candidates"][0]
                    self.assertEqual(record["outcome"], "proposed")
                    self.assertEqual(record["point_ordinal"], row["ordinal"])
                    self.assertEqual(record["producer_kind"], "untrusted_worker")
                    envelope = json.loads((Path(root) / record["artifact"]).read_text())
                    payloads.append((Path(root) / "candidates" / envelope["body"]["payload"]["file"]).read_bytes())
                self.assertEqual(*payloads)
                wrong = dict(natural)
                if "matrix" in wrong:
                    wrong["matrix"] = [[0] * len(wrong["matrix"]) for _ in wrong["matrix"]]
                elif "rotation_order" in wrong:
                    wrong["rotation_order"] = 13
                else:
                    wrong["p_parameters"] = [99, 99]
                malformed_inputs = ({}, {**natural, "unexpected": 0}, wrong,
                                    {**natural, keys[0]: True}) if keys else (
                                    {"unexpected": 0}, {"p": 3}, {"p": True}, {"level": 1})
                for malformed in malformed_inputs:
                    record = worker.dispatch("finite-symmetry.propose", {
                        "family": family, "slots": 1, "parameters": [malformed]})["candidates"][0]
                    self.assertEqual(record["outcome"], "malformed_or_off_stratum")
                    self.assertNotIn("artifact", record)
                    self.assertEqual(record["producer_kind"], "untrusted_worker")
                    self.assertEqual(record["program"], "finite-symmetry")
                    self.assertEqual(record["ruleset"], FINITE.PRODUCER_RULESET if constructor is FINITE.BICHARACTER
                                     else "dsh-tools-on-" + family + "-selection@v1")
            for params in ({"parameters": [0]}, {"parameters": {}},
                           {"parameters": [{}], "point_ordinals": [1]}):
                with self.assertRaises(WORKER.WorkerRefused):
                    worker.dispatch("finite-symmetry.propose", {"slots": 1, **params})
            self.assertEqual(worker.ledger["validations"], [])

    def test_fresh_family_catalogues_and_mathematical_inputs(self):
        import copy
        from autotqft.search.programs.finite_symmetry import verbs as FINITE
        for constructor in FINITE.FAMILIES.values():
            document = constructor.stratum_document()
            original = copy.deepcopy(document)
            document["body"]["parameter_points"].clear()
            self.assertEqual(constructor.stratum_document(), original)
            parameter = constructor.all_parameters()[0]
            self.assertEqual(constructor.validate_parameter(parameter), parameter)
            parameter["body"]["requested_output"] = "partial"
            with self.assertRaises(ValueError):
                constructor.validate_parameter(parameter)

    def test_dihedral_window_is_explicit_and_proposal_does_not_construct(self):
        from autotqft.search.representation import DIHEDRAL
        from autotqft.completion import representations as REP
        worker = WORKER.Worker(None, "free-exploration")
        described = worker.dispatch("finite-symmetry.describe", {"family": "dihedral-representation"})
        self.assertEqual(described["denominator"], {"kind": "finite", "count": 10})
        self.assertEqual(described["output_scope"], DIHEDRAL.stratum_document()["body"]["output_scope"])
        for n in (True, False, 2, 13, "3", 3.0, None):
            with self.assertRaises(ValueError):
                DIHEDRAL.build_parameter(n)
        for n in DIHEDRAL.ROTATION_ORDERS:
            parameter = DIHEDRAL.build_parameter(n)
            self.assertEqual(parameter["body"]["point_ordinal"], n - 2)
            annotated = {**parameter, "note": "untrusted explanatory metadata"}
            self.assertEqual(DIHEDRAL.validate_parameter(annotated), annotated)
            with self.assertRaises(ValueError):
                DIHEDRAL.validate_parameter({**parameter, "body": {**parameter["body"], "rotation_order": 13}})
        with tempfile.TemporaryDirectory() as root:
            worker = WORKER.Worker(root, "free-exploration")
            with patch.object(REP, "group_representation", side_effect=AssertionError("construction during proposal")):
                records = worker.dispatch("finite-symmetry.propose", {
                    "family": "dihedral-representation", "slots": 10})["candidates"]
            self.assertEqual([r["point_ordinal"] for r in records], list(range(1, 11)))
            self.assertTrue(all(r["outcome"] == "proposed" for r in records))
            self.assertTrue(all(r["producer_kind"] == "deterministic_enumerator" for r in records))
            self.assertEqual(worker.ledger["validations"], [])

    def test_constructed_product_keeps_original_group_and_representation_data(self):
        from autotqft.evidence import construction as INFORMATION
        from autotqft.completion import representations as REP
        from autotqft.search.programs import retained as RETAINED
        from autotqft.realization import category_input, category_handoff
        with tempfile.TemporaryDirectory() as root, patch.dict(os.environ, {"AUTOTQFT_RETAINED_ROOTS": ""}):
            worker = WORKER.Worker(root, "finite-symmetry")
            candidate, = worker.dispatch("finite-symmetry.propose", {
                "family": "dihedral-representation", "slots": 1, "point_ordinals": [1]})["candidates"]
            with patch.object(EXECUTION, "complete_parameter", wraps=EXECUTION.complete_parameter) as construct:
                result = worker.dispatch("finite-symmetry.validate", {
                    "candidate_record_id": candidate["candidate_record_id"]})
            construct.assert_called_once()
            self.assertTrue(result["verification_proved"], result)
            worker.checkpoint()  # Match the actual dispatch loop before receiving.
            product = Path(root) / result["retained_root"]
            self.assertFalse((Path(root) / "validations").exists())
            proof = CATEGORY_PROOF.read(product)
            saved = INFORMATION.read(product, proof["complete_presentation_reference"])[0]["information"]["representation_data"]
            self.assertEqual(len(saved["fusion_basis"]["channels"]), 11)
            original = {p.name: p.read_bytes() for p in product.iterdir()}
            with patch.object(REP, "group_representation", side_effect=AssertionError("read reconstructed category")), \
                    patch.object(VERIFICATION, "verify_record", side_effect=AssertionError("read reverified category")) as verify, \
                    patch("subprocess.Popen", side_effect=AssertionError("read launched a backend")):
                view, _artifacts = category_input.read_category_input(product)
                represented, = [s for s in view["construction_context"]["structures"]
                                if s["kind"] == "representation_construction"]
                self.assertEqual(represented["data"], saved)
                retained, = RETAINED.retained_roots(worker, include_representation=True,
                                                  include_mathematical_inputs=True)
                self.assertEqual(retained["representation_data"], saved)
                self.assertEqual(category_handoff.inspect_category_run(root)["complete_category_input_ordinals"], [1])
            verify.assert_not_called()
            self.assertEqual({p.name: p.read_bytes() for p in product.iterdir()}, original)

    def test_graded_doubles_are_fixed_and_proposal_does_not_construct(self):
        from autotqft.search.representation import S3_DOUBLE, A4_DOUBLE
        from autotqft.completion import representations as REP
        worker = WORKER.Worker(None, "free-exploration")
        program = next(p for p in worker.dispatch("list_programs", {})["programs"]
                       if p["name"] == "finite-symmetry")
        skill = (Path(WORKER.__file__).resolve().parents[2] /
                 worker.registry["finite-symmetry"].manifest["skill"])
        for constructor in (S3_DOUBLE, A4_DOUBLE):
            with self.subTest(family=constructor.key), tempfile.TemporaryDirectory() as root:
                worker = WORKER.Worker(root, "free-exploration")
                described = worker.dispatch("finite-symmetry.describe", {"family": constructor.key})
                self.assertEqual(described["denominator"], {"kind": "finite", "count": 1})
                self.assertEqual(described["output_scope"], constructor.stratum_document()["body"]["output_scope"])
                # Both domains must reach the actual proposer context.
                self.assertIn(constructor.key, program["description"])
                self.assertIn("`" + constructor.key + "`", skill.read_text())
                for argument in (None, True, 3, "S3", {}, []):
                    with self.assertRaises(ValueError):
                        constructor.build_parameter(argument)
                parameter = constructor.build_parameter()
                self.assertEqual(constructor.validate_parameter(parameter), parameter)
                annotated = {**parameter, "note": "untrusted explanatory metadata"}
                self.assertEqual(constructor.validate_parameter(annotated), annotated)
                with self.assertRaises(ValueError):
                    constructor.validate_parameter({**parameter, "body": {**parameter["body"], "requested_output": "partial"}})
                with patch.object(REP, "quantum_double", side_effect=AssertionError("construction during proposal")):
                    for selection in ({}, {"point_ordinals": [1]}, {"parameters": [{}]}):
                        record = worker.dispatch("finite-symmetry.propose", {
                            "family": constructor.key, "slots": 1, **selection})["candidates"][0]
                        self.assertEqual(record["outcome"], "proposed")
                        self.assertEqual(record["point_ordinal"], 1)
                    for selection in ({"point_ordinals": [2]}, {"parameters": [{"group": "S4"}]},
                                      {"parameters": [{"rotation_order": None}]}):
                        record = worker.dispatch("finite-symmetry.propose", {
                            "family": constructor.key, "slots": 1, **selection})["candidates"][0]
                        self.assertEqual(record["outcome"], "malformed_or_off_stratum")
                        self.assertNotIn("artifact", record)
                self.assertEqual(worker.ledger["validations"], [])

    def test_cyclic_double_parameters_reach_shared_completion_without_early_construction(self):
        from autotqft.search.representation import S3_TWISTED_DOUBLE, A4_TWISTED_DOUBLE, S3_DOUBLE, A4_DOUBLE
        from autotqft.completion import representations as REP
        from autotqft.search import execution as COMPLETION
        from autotqft.evidence import exact_json as CI
        from autotqft.search import candidate as CANDIDATE
        for constructor, count in ((S3_TWISTED_DOUBLE, 1), (A4_TWISTED_DOUBLE, 2)):
            with self.subTest(family=constructor.key), tempfile.TemporaryDirectory() as root:
                worker = WORKER.Worker(root, "free-exploration")
                described = worker.dispatch("finite-symmetry.describe", {"family": constructor.key})
                self.assertEqual(described["denominator"], {"kind": "finite", "count": count})
                self.assertIn(constructor.key, next(p for p in worker.dispatch("list_programs", {})["programs"]
                                                   if p["name"] == "finite-symmetry")["description"])
                page = worker.dispatch("finite-symmetry.stratum", {"family": constructor.key})["stratum_view"]
                self.assertEqual([r["cyclic_cocycle"] for r in page["parameter_points"]], list(range(1, count + 1)))
                with patch.object(REP, "quantum_double", side_effect=AssertionError("construction during proposal")):
                    for power in range(1, count + 1):
                        for selection in ({"point_ordinals": [power]}, {"parameters": [{"cyclic_cocycle": power}]}):
                            record = worker.dispatch("finite-symmetry.propose", {
                                "family": constructor.key, "slots": 1, **selection})["candidates"][0]
                            self.assertEqual(record["outcome"], "proposed")
                            self.assertEqual(record["point_ordinal"], power)
                            raw = Path(CANDIDATE.resolve_file(root, record["artifact"])).read_bytes()
                            _candidate, parameter, _raw = CANDIDATE.load_parameter_candidate(
                                CI.loads_exact_json(raw.decode("utf-8")), root=Path(root) / "candidates")
                            self.assertEqual(parameter, constructor.build_parameter(cyclic_cocycle=power))
                            self.assertIs(COMPLETION.FAMILIES[parameter["schema"]]["constructor"], constructor)
                    for value in (None, True, 0, -1, count + 1, "1", 1.0):
                        with self.assertRaises(ValueError):
                            constructor.build_parameter(cyclic_cocycle=value)
                    malformed = worker.dispatch("finite-symmetry.propose", {
                        "family": constructor.key, "slots": 1, "parameters": [{"cyclic_cocycle": 1, "group": "S4"}]})
                    self.assertEqual(malformed["candidates"][0]["outcome"], "malformed_or_off_stratum")
                self.assertEqual(worker.ledger["validations"], [])
        for constructor in (S3_DOUBLE, A4_DOUBLE):
            with self.assertRaises(ValueError):
                constructor.build_parameter(cyclic_cocycle=0)

    def test_s4_tensor_constructions_use_existing_candidate_boundary(self):
        from autotqft.search.representation import S4
        from autotqft.completion import representations as REP
        from autotqft.evidence import exact_json as CI
        from autotqft.search import candidate as CANDIDATE
        with tempfile.TemporaryDirectory() as root:
            worker = WORKER.Worker(root, "free-exploration")
            view = worker.dispatch("finite-symmetry.describe", {"family": S4.key})
            self.assertEqual(view["denominator"], {"kind": "finite", "count": 2})
            with patch.object(REP, "symmetric_four", side_effect=AssertionError("proposal constructed F/R")):
                for selection in ({}, {"point_ordinals": [2, 1]}, {"parameters": [
                        {"construction": mode} for mode in S4.S4_CONSTRUCTIONS]}):
                    rows = worker.dispatch("finite-symmetry.propose", {
                        "family": S4.key, "slots": 2, **selection})["candidates"]
                    self.assertTrue(all(row["outcome"] == "proposed" for row in rows))
                    for row in rows:
                        envelope = CI.loads_canonical_document((Path(root) / row["artifact"]).read_bytes())
                        _, parameter, _ = CANDIDATE.load_parameter_candidate(
                            envelope, root=Path(root) / "candidates")
                        self.assertEqual(S4.validate_parameter(parameter), parameter)
                for parameters in ({}, {"construction": None}, {"construction": True},
                                   {"construction": "unknown"}, {"rotation_order": 4},
                                   {"construction": "representation", "twist": 1}):
                    row = worker.dispatch("finite-symmetry.propose", {
                        "family": S4.key, "slots": 1, "parameters": [parameters]})["candidates"][0]
                    self.assertEqual(row["outcome"], "malformed_or_off_stratum")
            self.assertEqual(worker.ledger["validations"], [])

    def test_finite_family_refusals_and_frozen_parameter_binding(self):
        from autotqft.evidence import exact_json as CI
        from autotqft.search.programs.finite_symmetry import verbs as FINITE
        with tempfile.TemporaryDirectory() as root:
            worker = WORKER.Worker(root, "free-exploration")
            for params in (
                {"slots": 1, "family": "not-implemented"},
                {"slots": 1, "point_ordinals": [True]},
                {"slots": 1, "point_ordinals": [1], "matrix_codes": ["0010"]},
                {"slots": 1, "family": "braided-ty-v4", "matrix_codes": ["0110"]},
            ):
                with self.assertRaises(WORKER.WorkerRefused):
                    worker.dispatch("finite-symmetry.propose", params)
            for params in ({"slots": 1, "extension_group": 8},
                           {"slots": 1, "family": "braided-ty-v4"}):
                with self.assertRaises(WORKER.WorkerRefused):
                    worker.dispatch("extension.propose", params)
            invalid = worker.dispatch("finite-symmetry.propose", {
                "slots": 2, "family": "braided-ty-v4", "point_ordinals": [0, 65]})
            self.assertEqual([r["outcome"] for r in invalid["candidates"]], ["malformed_or_off_stratum"] * 2)
            result = worker.dispatch("finite-symmetry.propose", {
                "slots": 1, "family": "pointed-quadratic-v4", "point_ordinals": [1]})
            record = result["candidates"][0]
            parameter_file = Path(root) / "candidates" / "0003-parameter.json"
            parameter_file.write_bytes(CI.canonical_bytes(FINITE.QUADRATIC.V4.build_parameter([0, 0], 1)))
            refused = worker.dispatch("finite-symmetry.validate", {"candidate_record_id": record["candidate_record_id"]})
            self.assertEqual(refused["outcome"], "unresolved")
            self.assertFalse(refused["verification_proved"])
            self.assertIsNone(refused["complete_verification_root"])
            self.assertFalse(list(Path(root).rglob("RECEIPT.json")))

    def test_malformed_selection_lists_do_not_become_deterministic_proposals(self):
        from autotqft.search.programs import retained as RETAINED
        for program in ("finite-symmetry", "symmetry", "extension", "stacking"):
            fields = (("pairs", "subcategories", "product_subcategories") if program == "stacking"
                      else ("matrix_codes", "parameter_codes", "point_ordinals", "parameters"))
            requests = [{"id": i, "method": program + ".propose", "params": {
                "slots": 1, field: value}} for i, (field, value) in enumerate(
                    ((field, value) for field in fields for value in (None, "", {}, False)), 1)]
            with self.subTest(program=program), tempfile.TemporaryDirectory() as root, \
                    patch.object(RETAINED, "retained_roots", side_effect=AssertionError(
                        "malformed selection must refuse before reading parents")):
                replies = _serve(root, program, requests + [
                    {"id": 100, "method": "ledger", "params": {}},
                    {"id": 101, "method": "shutdown", "params": {}}])
                for request in requests:
                    self.assertIn("error", replies[request["id"]], request)
                    self.assertEqual(replies[request["id"]]["error"]["data"]["class"], "invalid_request")
                ledger = replies[100]["result"]
                self.assertEqual(ledger["candidates"], [])
                self.assertEqual(ledger["validations"], [])
                self.assertEqual(len(ledger["errors"]), len(requests))
                self.assertFalse((Path(root) / "candidates").exists())

    def test_interrupted_proposal_batches_keep_completed_slots(self):
        from autotqft.search.deligne_test import _z2
        from autotqft.search.representation import DIHEDRAL
        from autotqft.search.programs import retained as RETAINED
        from autotqft.search.programs.stacking import verbs as STACKING
        from autotqft.search import candidate as CANDIDATE

        parent = {"result_id": "parent", "spec": _z2(), "rational_only": True}
        for program in ("finite-symmetry", "stacking"):
            for refused in (False, True):
                with self.subTest(program=program, refused=refused), tempfile.TemporaryDirectory() as root:
                    worker = WORKER.Worker(root, program)
                    if program == "finite-symmetry":
                        owner, name = DIHEDRAL, "build_parameter"
                        request = {"family": "dihedral-representation", "slots": 2, "point_ordinals": [1, 2]}
                    else:
                        owner, name = STACKING, "_product_input"
                        request = {"slots": 2, "pairs": [["parent", "parent"]] * 2}
                    original = getattr(owner, name)
                    calls = []

                    def construct(*args, **kwargs):
                        calls.append(None)
                        if len(calls) == 2:
                            raise KeyboardInterrupt("controlled later-slot interruption")
                        if refused:
                            raise ValueError("controlled off-domain first input")
                        return original(*args, **kwargs)

                    with patch.object(owner, name, side_effect=construct), \
                            patch.object(RETAINED, "retained_roots", return_value=[parent]):
                        with self.assertRaises(KeyboardInterrupt):
                            worker.dispatch(program + ".propose", request)
                    path = Path(root) / "worker/ledger.json"
                    saved = json.loads(path.read_text()) if path.exists() else {}
                    self.assertEqual(len(saved.get("candidates", [])), 1)
                    row = saved["candidates"][0]
                    self.assertEqual(row["outcome"], "malformed_or_off_stratum" if refused else "proposed")
                    self.assertEqual(saved["validations"], [])
                    if refused:
                        self.assertNotIn("artifact", row)
                    else:
                        supplied = json.loads((Path(root) / row["artifact"]).read_text())
                        if program == "stacking":
                            self.assertEqual(supplied["schema"], "spec@v3")
                            self.assertEqual(row["categorical_profile"], "braided_fusion_category")
                            self.assertEqual(row["candidate_record_id"], "complete-input:1")
                        else:
                            checked, _, _ = CANDIDATE.load_parameter_candidate(supplied, root=Path(root) / "candidates")
                            self.assertEqual(checked["candidate_record_id"], row["candidate_record_id"])

    def test_stacking_admits_exact_algebraic_factors_without_validation_authority(self):
        from autotqft.search.pointed_quadratic import V4
        from autotqft.search.programs import retained as RETAINED
        spec = V4.construct(V4.build_parameter([1, 0], 0))["body"]["spec"]
        self.assertTrue(any("rat" not in value for value in spec["R"].values()))
        row = {"result_id": "finite-symmetry-verified-category-sha256-" + "a" * 64,
               "rational_only": False, "spec": spec}
        with tempfile.TemporaryDirectory() as root, \
                patch.object(RETAINED, "retained_roots", return_value=[row]) as retained:
            worker = WORKER.Worker(root, "stacking")
            self.assertEqual(worker.dispatch("stacking.describe", {})["output_profile"], "complete-N/F-or-N/F/R")
            candidate = worker.dispatch("stacking.propose", {"slots": 1})["candidates"][0]
            self.assertEqual(candidate["outcome"], "proposed")
            retained.assert_called_with(worker, result_ids=None, unavailable=[], include_representation=False)
            pair = [row["result_id"], row["result_id"]]
            selected = worker.dispatch("stacking.propose", {"slots": 1, "pairs": [pair]})["candidates"][0]
            self.assertEqual(selected["pair"], pair)
            self.assertEqual(selected["outcome"], "proposed")
            retained.assert_called_with(worker, result_ids={row["result_id"]}, unavailable=[], include_representation=False)
            other = dict(row, result_id="finite-symmetry-verified-category-sha256-" + "b" * 64)
            retained.return_value = [row, other]
            default = worker.dispatch("stacking.propose", {"slots": 3})["candidates"]
            self.assertEqual([c["pair"] for c in default], [pair,
                [row["result_id"], other["result_id"]], [other["result_id"], other["result_id"]]])
            retained.assert_called_with(worker, result_ids=None, unavailable=[], include_representation=False)
            self.assertEqual(worker.ledger["validations"], [])

    def test_retained_catalogue_is_available_in_each_research_program(self):
        from autotqft.search.deligne_test import _z2
        from autotqft.search.programs import retained as RETAINED
        spec = _z2()
        row = {"result_id": "proved-parent", "spec": spec, "rank": 2,
               "categorical_profile": "braided-fusion-category-validity@v1",
               "indexing": spec["indexing"], "complete_proof_only": True,
               "identity_id": None, "reopened_by_evidence_owner": True}
        reference = {}
        for program in ("method-development", "stacking", "gauging", "free-exploration"):
            entry = "method-development" if program == "free-exploration" else program
            with self.subTest(program=program):
                worker = WORKER.Worker(None, program)
                advertised = worker.registry[entry].advertise()
                self.assertIn("list_retained", [verb["name"] for verb in advertised["verbs"]])
                original_ledger = copy.deepcopy(worker.ledger)
                for structure in (False, True):
                    with patch.object(RETAINED, "retained_roots", return_value=iter([row])) as reader:
                        view = worker.dispatch(entry + ".list_retained", {"include_structure": structure})
                    reader.assert_called_once_with(worker, unavailable=[])
                    reference.setdefault(structure, view)
                    self.assertEqual(view, reference[structure])
                    parent, = view["retained"]
                    self.assertEqual(parent["result_id"], row["result_id"])
                    self.assertIsNone(parent["identity_id"])
                    self.assertEqual("structure" in parent, structure)
                    self.assertNotIn("F", parent.get("structure", {}))
                with patch.object(RETAINED, "retained_roots", side_effect=AssertionError("invalid listing read")):
                    with self.assertRaises(WORKER.WorkerRefused) as failure:
                        worker.dispatch(entry + ".list_retained", {"include_structure": "true"})
                self.assertEqual(failure.exception.cls, "invalid_request")
                self.assertEqual(worker.ledger, original_ledger)

    def test_stacking_full_subcategory_structure_selection_and_refusal(self):
        from autotqft.evidence import exact_json as CI
        from autotqft.search import subcategory as SUBCATEGORY
        from autotqft.completion import subcategory as SUBCATEGORY_MATH
        from autotqft.search.pointed_quadratic import V4
        from autotqft.search.programs import retained as RETAINED
        spec = V4.construct(V4.build_parameter([1, 0], 0))["body"]["spec"]
        row = {"result_id": "retained-parent", "rank": 4, "spec": spec,
               "constructor_route": V4.CONSTRUCTOR_ROUTE, "parameter_schema": V4.PARAMETER_SCHEMA,
               "identity_id": "test-identity", "identity_domain": "test-domain",
               "rational_only": False, "reopened_by_evidence_owner": True}
        with tempfile.TemporaryDirectory() as root, \
                patch.object(RETAINED, "retained_roots", return_value=[row]) as retained:
            worker = WORKER.Worker(root, "stacking")
            plain = worker.dispatch("stacking.list_retained", {})["retained"][0]
            self.assertNotIn("structure", plain)
            view = worker.dispatch("stacking.list_retained", {"include_structure": True})["retained"][0]["structure"]
            self.assertEqual(view["N"], spec["N"])
            self.assertNotIn("F", view)
            self.assertEqual(view["invertible_fusion_group"]["simple_labels"], spec["labels"])
            self.assertEqual(view["invertible_fusion_group"], FUSION.invertible_fusion_group(spec))
            self.assertEqual(view["fusion_grading"], FUSION.fusion_grading(spec))
            self.assertEqual(view["fusion_grading"]["adjoint_simple_labels"], [spec["unit"]])
            self.assertEqual(len(view["fusion_grading"]["universal_grading"]["components"]), 4)
            self.assertEqual(view["braiding_transparency"], FUSION.braiding_transparency(spec))
            self.assertIn("conditional", view["braiding_transparency"]["scope"])
            all_rows = []
            start = 1
            while start is not None:
                page = worker.dispatch("stacking.list_subcategories", {
                    "parent_id": row["result_id"], "start_ordinal": start, "limit": 2})
                self.assertEqual(page["total_subcategory_count"], None if page["next_ordinal"] else 5)
                self.assertEqual(page["enumeration_order"], "lectic_parent_basis")
                self.assertFalse(page["complete_list"])
                self.assertEqual(page["returned_count"], len(page["subcategories"]))
                all_rows.extend(page["subcategories"])
                start = page["next_ordinal"]
            self.assertEqual([r.pop("ordinal") for r in all_rows], list(range(1, 6)))
            self.assertEqual(all_rows, SUBCATEGORY_MATH.subcategory_structure(spec)["subcategories"])
            complete = worker.dispatch("stacking.list_subcategories", {"parent_id": row["result_id"]})
            self.assertTrue(complete["complete_list"])
            self.assertEqual(complete["authority"], "untrusted_proposal_only_no_verdict_no_writer")
            empty = worker.dispatch("stacking.list_subcategories", {
                "parent_id": row["result_id"], "start_ordinal": 6})
            self.assertEqual(empty["subcategories"], [])
            self.assertIsNone(empty["next_ordinal"])
            self.assertFalse(empty["complete_list"])
            for invalid in ({"parent_id": "absent"}, {"parent_id": row["result_id"], "limit": True},
                            {"parent_id": row["result_id"], "start_ordinal": 0}):
                with self.assertRaises(WORKER.WorkerRefused):
                    worker.dispatch("stacking.list_subcategories", invalid)
            self.assertEqual(view["stored_self_braiding"], {
                k: v for k, v in spec["R"].items() if k.split("|")[0] == k.split("|")[1]})
            chosen = [spec["unit"], next(a for a in spec["labels"] if a != spec["unit"])]
            answer = worker.dispatch("stacking.propose", {"slots": 1, "subcategories": [
                {"parent_id": row["result_id"], "simple_labels": chosen}]})
            retained.assert_called_with(worker, result_ids={row["result_id"]}, unavailable=[], include_representation=True)
            self.assertEqual(answer["candidates"][0]["outcome"], "proposed")
            parameter = CI.loads_exact_json((Path(root) / "candidates/0001-parameter.json").read_text())
            self.assertEqual(parameter, SUBCATEGORY.BRAIDED.build_parameter(row["result_id"], spec, chosen))
            for parent_id, selected in ((row["result_id"], spec["labels"][:3]), ("unknown", chosen)):
                result = worker.dispatch("stacking.propose", {"slots": 1, "subcategories": [
                    {"parent_id": parent_id, "simple_labels": selected}]})
                self.assertEqual(result["candidates"][0]["outcome"], "malformed_or_off_stratum")
                self.assertEqual(result["candidates"][0]["program"], "stacking")
                self.assertEqual(result["candidates"][0]["producer_kind"], "untrusted_worker")
                self.assertEqual(result["candidates"][0]["ruleset"], result["ruleset"])
            with self.assertRaises(WORKER.WorkerRefused):
                worker.dispatch("stacking.propose", {"slots": 1, "pairs": [], "subcategories": [
                    {"parent_id": row["result_id"], "simple_labels": chosen}]})
            self.assertEqual(worker.ledger["validations"], [])

    def test_stacking_direct_product_subcategory_keeps_each_selection_and_failure(self):
        from autotqft.evidence import exact_json as CI
        from autotqft.completion import deligne as STACKED
        from autotqft.search.deligne_test import _z2
        from autotqft.search.programs import retained as RETAINED
        from autotqft.backends import algebraic_products as PRODUCTS
        rows = [{"result_id": "left", "spec": _z2()},
                {"result_id": "right", "spec": _z2(semion=True)}]
        valid = {"left_id": "left", "right_id": "right", "simple_pairs": [["1", "1"], ["x", "x"]]}
        selections = [valid, valid, dict(valid, simple_pairs=[]), dict(valid, simple_pairs=None),
                      dict(valid, simple_pairs=[["1", "1"], ["x", "1"], ["1", "x"]]),
                      dict(valid, simple_pairs=[["x", "x"]]), dict(valid, left_id="unknown")]
        with tempfile.TemporaryDirectory() as root, \
                patch.object(RETAINED, "retained_roots", return_value=rows) as retained, \
                patch.object(PRODUCTS, "multiply", wraps=PRODUCTS.multiply) as arithmetic:
            worker = WORKER.Worker(root, "stacking")
            out = worker.dispatch("stacking.propose", {"slots": len(selections), "product_subcategories": selections})
            self.assertEqual([r["outcome"] for r in out["candidates"]],
                             ["proposed"] * 2 + ["malformed_or_off_stratum"] * 5)
            self.assertEqual(arithmetic.call_count, 2)
            retained.assert_called_with(worker, result_ids={"left", "right", "unknown"},
                                        unavailable=[], include_representation=False)
            self.assertEqual(len(worker.ledger["candidates"]), len(selections))
            self.assertNotEqual(out["candidates"][0]["candidate_record_id"], out["candidates"][1]["candidate_record_id"])
            self.assertEqual((Path(root)/"candidates/0001-input.json").read_bytes(),
                             (Path(root)/"candidates/0002-input.json").read_bytes())
            for row, choice in zip(out["candidates"], selections):
                self.assertEqual(row["product_subcategory"], choice)
                self.assertEqual(row["producer_kind"], "untrusted_worker")
            supplied = CI.loads_exact_json((Path(root)/"candidates/0001-input.json").read_text())
            self.assertEqual(supplied, STACKED.product_spec(
                rows[0]["spec"], rows[1]["spec"], simple_pairs=valid["simple_pairs"]))
            self.assertEqual(len(list((Path(root)/"candidates").iterdir())), 2)
            self.assertTrue(all(row["proposal_cost"]["wall_seconds"] > 0 for row in out["candidates"]))
            for extra in ({"pairs": []}, {"subcategories": []}):
                with self.assertRaises(WORKER.WorkerRefused):
                    worker.dispatch("stacking.propose", {"slots": 1, "product_subcategories": [valid], **extra})
            with self.assertRaises(WORKER.WorkerRefused):
                worker.dispatch("stacking.propose", {"slots": 1, "product_subcategories": None})
            self.assertEqual(worker.ledger["validations"], [])

    def test_stacking_backend_failures_are_not_parameter_refutations(self):
        from autotqft.backends import algebraic_products as PRODUCTS
        from autotqft.search.programs import retained as RETAINED
        # A complete pointed Z5 presentation needs fifth roots, outside the
        # selected order-dividing-48 phase arithmetic. Its native failures
        # remain unresolved construction, never a mathematical refutation.
        spec = _z5()
        row = {"result_id": "stacking-failure-control", "rational_only": False, "spec": spec}
        failures = (ValueError("exact coefficient multiplication did not complete"),
                    PRODUCTS.JULIA.ExactBackendProcessConfigurationError("runtime unavailable"),
                    OSError("process unavailable"), MemoryError("resource unavailable"))
        for failure in failures:
            with self.subTest(failure=type(failure).__name__), tempfile.TemporaryDirectory() as root, \
                    patch.object(RETAINED, "retained_roots", return_value=[row]), \
                    patch.object(PRODUCTS, "_native_products", side_effect=failure):
                worker = WORKER.Worker(root, "stacking")
                candidate = worker.dispatch("stacking.propose", {"slots": 1})["candidates"][0]
                self.assertEqual(candidate["outcome"], "unresolved")
                self.assertNotIn("candidate_record_id", candidate)
                self.assertGreater(candidate["proposal_cost"]["wall_seconds"], 0)
                self.assertEqual(worker.ledger["validations"], [])
                self.assertFalse(list((Path(root) / "candidates").iterdir()))
                self.assertFalse(list(Path(root).rglob("RESULT.json")))

    def test_selected_retained_reads_do_not_grant_header_authority(self):
        from autotqft.search.programs import retained as RETAINED
        from autotqft.evidence import exact_json as CI
        from autotqft.search.pointed_quadratic import BICHARACTER as POINTED
        spec = POINTED.construct(POINTED.all_parameters()[0])["body"]["spec"]
        inspected = {"result": {"result_id": "wanted", "body": {}},
                     "result_reference": {"artifact_id": "wanted"}, "execution": None,
                     "proposition_profile": "braided-fusion-category-validity@v1",
                     "complete_presentation_reference": {"artifact_schema": "complete-exact-nfr-presentation@v1"},
                     "complete_spec_raw": CI.canonical_bytes(spec)}
        with tempfile.TemporaryDirectory() as root, \
                patch.dict(os.environ, {"AUTOTQFT_RETAINED_ROOTS": ""}):
            worker = WORKER.Worker(root, "stacking")
            for identifier in ("wanted", "unselected"):
                member = Path(root) / "validations" / identifier
                member.mkdir(parents=True)
                (member / "RESULT.json").write_bytes(CI.canonical_bytes({"result_id": identifier}))
                (member / "SPEC.json").write_bytes(b"{}")
            with patch.object(RETAINED.CATEGORY, "read", return_value=inspected) as reader:
                selected = RETAINED.retained_roots(worker, result_ids={"wanted"})
                self.assertEqual([row["result_id"] for row in selected], ["wanted"])
                reader.assert_called_once_with(Path(root) / "validations" / "wanted", include_construction=False)
                inspected["result"]["result_id"] = "different-checked-result"
                inspected["result_reference"]["artifact_id"] = "different-checked-result"
                self.assertEqual(list(RETAINED.retained_roots(worker, result_ids={"wanted"})), [])
            with patch.object(RETAINED.CATEGORY, "read", side_effect=ValueError("corrupt selected proof")):
                self.assertEqual(list(RETAINED.retained_roots(worker, result_ids={"wanted"})), [])
            with patch.object(RETAINED.CATEGORY, "read", side_effect=AssertionError("unrequested proof read")):
                self.assertEqual(list(RETAINED.retained_roots(worker, result_ids={"absent"})), [])

    def test_selected_current_category_reads_only_its_original_record(self):
        from autotqft.verification.category_test import check, c2
        from autotqft.evidence import category_record as RECORD
        from autotqft.search.programs import retained as RETAINED
        from autotqft.search.programs.method_development import verbs
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"AUTOTQFT_RETAINED_ROOTS": ""}):
            worker = WORKER.Worker(Path(tmp), "method-development")
            paths, ids = [], []
            for ordinal in range(3):
                spec = dict(c2(), cat="lookup control %d" % ordinal)
                record = check(spec)
                self.assertEqual(record.outcome, "PROVED")
                path = Path(tmp)/"verification"/str(ordinal)/RECORD.FILE
                path.parent.mkdir(parents=True)
                RECORD.retain(record, path)
                paths.append(path)
                ids.append(RECORD.reference(record)["artifact_id"])
            originals = {path: path.read_bytes() for path in paths}
            wanted = {"chosen.json": ids[-1]}
            read = RETAINED.FILES.read_regular
            full_reads = []

            def trace(path, *args, **kwargs):
                if path.name == RECORD.FILE:
                    full_reads.append(path)
                return read(path, *args, **kwargs)

            with patch.object(RETAINED.FILES, "read_regular", trace):
                files = verbs._input_files(worker, wanted)
            self.assertEqual(json.loads(files["chosen.json"])["spec"]["cat"], "lookup control 2")
            self.assertEqual(full_reads, [paths[-1]])
            # A missing or stale hint is not missing evidence. Direct reads and
            # complete inventory require no index, and selection falls back.
            hint = paths[-1].with_name(RECORD.FILE + ".id")
            hint_raw = hint.read_bytes()
            for replaced in (None, b"stale lookup", ids[0].encode("ascii")):
                if replaced is None:
                    hint.unlink()
                else:
                    hint.write_bytes(replaced)
                self.assertEqual(verbs._input_files(worker, wanted), files)
            hint.write_bytes(hint_raw)
            self.assertEqual(len(list(RETAINED.retained_roots(worker))), 3)
            # Correct routing cannot bless an altered original. A later repair
            # is observable without invalidating any cache or refreshing hints.
            paths[-1].write_bytes(b"damaged original")
            failures = []
            self.assertEqual(list(RETAINED.retained_roots(worker, result_ids={ids[-1]}, unavailable=failures)), [])
            self.assertEqual(len(failures), 1)
            paths[-1].write_bytes(originals[paths[-1]])
            self.assertEqual(verbs._input_files(worker, wanted), files)
            # A false matching hint on another proof cannot supply that ID.
            other_hint = paths[0].with_name(RECORD.FILE + ".id")
            other_hint.write_bytes(hint_raw)
            self.assertEqual(verbs._input_files(worker, wanted), files)
            self.assertEqual({path: path.read_bytes() for path in paths}, originals)

    def test_method_inputs_include_recorded_construction_without_changing_proof_inputs(self):
        from autotqft.evidence import exact_json as CI
        from autotqft.search.programs import retained as RETAINED
        from autotqft.search.programs.method_development import kit, verbs
        spec = kit.presentation(["1"], "1", [["1", "1", "1", 1]], {}, {}, indexing="multiplicity@v2")
        basis = {"simple_modules": [{"label": "1", "vector_space_dimension": 1}],
                 "fusion_basis": {"channels": []}}
        inspected = {"result": {"result_id": "parent", "body": {}},
            "result_reference": {"artifact_id": "parent"}, "execution": None,
            "proposition_profile": "braided-fusion-category-validity@v1",
            "complete_presentation_reference": {"artifact_schema": "complete-exact-nfr-presentation@v1"},
            "complete_spec_raw": CI.canonical_bytes(spec), "proof_inputs": {},
            "construction": {"representation_data": basis}}
        # Mock only the proof reader: these exercise data routing, not a
        # scientific assertion about the intentionally incomplete basis.
        with tempfile.TemporaryDirectory() as root, \
                patch.dict(os.environ, {"AUTOTQFT_RETAINED_ROOTS": ""}), \
                patch.object(RETAINED.CATEGORY, "read", return_value=inspected):
            worker = WORKER.Worker(root, "method-development")
            member = Path(root) / "validations" / "parent"
            member.mkdir(parents=True)
            (member / "RESULT.json").write_text('{"result_id":"parent"}')
            original = copy.deepcopy(inspected)
            selected = lambda: json.loads(verbs._input_files(worker, {"parent.json": "parent"})["parent.json"])
            self.assertEqual(selected(), {"spec": spec, "splitting_basis": basis})
            self.assertEqual(inspected, original)  # Do not rewrite the old proof's input selection.
            plain, = RETAINED.retained_roots(worker)
            self.assertNotIn("mathematical_inputs", plain)
            # Explicit prior inputs retain precedence, even a basis that was
            # inapplicable and therefore not a positive coherence certificate.
            source = {"group_orders": [], "pairing": [[{"rat": [1, 1]}]],
                      "a": [{"rat": [1, 1]}], "b": [{"rat": [1, 1]}], "c": {"rat": [1, 1]}}
            for supplied in ({"splitting_basis": {}}, {"near_group_source": source}):
                inspected["proof_inputs"] = supplied
                with patch.object(RETAINED.CONSTRUCTION, "splitting_basis",
                                  side_effect=AssertionError("selected input was replaced")):
                    self.assertEqual(selected(), {"spec": spec, **supplied})
            inspected["proof_inputs"] = {}
            body = inspected["construction"]
            projective = {**basis, "graded_associator": {"untrusted": True}}
            body["splitting_basis"] = projective
            self.assertEqual(selected(), {"spec": spec, "splitting_basis": projective})
            body.clear()
            self.assertEqual(selected(), {"spec": spec})  # No constructor call or guessed basis.
            inspected["proof_inputs"] = {"coefficient_coordinates": {"values": []}}
            body["representation_data"] = basis
            self.assertEqual(selected(), {"spec": spec, "splitting_basis": basis,
                                         "coefficient_coordinates": {"values": []}})
            scalar = dict(spec, indexing="scalar@v1")
            inspected["complete_spec_raw"] = CI.canonical_bytes(scalar)
            inspected["proof_inputs"] = {}
            self.assertEqual(selected(), {"spec": scalar})

    def test_retained_inventory_reopens_each_observation_and_uses_inspected_bytes(self):
        from autotqft.evidence import exact_json as CI
        from autotqft.search.pointed_quadratic import BICHARACTER as POINTED
        from autotqft.search.programs import retained as RETAINED
        spec = POINTED.construct(POINTED.all_parameters()[0])["body"]["spec"]
        inspected = {
            "result_reference": {"artifact_id": "inspected-result"}, "execution": None,
            "proposition_profile": "braided-fusion-category-validity@v1",
            "result": {"result_id": "inspected-result", "body": {
                "constructor_route": "inspected-route", "parameter_schema": "inspected-schema",
                "braided_category_identity": {"id": "inspected-identity", "domain": "test"}}},
            "complete_spec_raw": CI.canonical_bytes(spec),
            "complete_presentation_reference": {"artifact_schema": "complete-exact-nfr-presentation@v1"},
        }
        # These are reader-routing controls, not actual verified category roots.
        for initially_valid in (True, False):
            with self.subTest(initially_valid=initially_valid), \
                    tempfile.TemporaryDirectory() as root:
                member = Path(root) / "validations" / "member"
                member.mkdir(parents=True)
                (member / "RESULT.json").write_text("{}", encoding="utf-8")
                (member / "SPEC.json").write_text("{}", encoding="utf-8")
                worker = WORKER.Worker(root, "stacking")
                outcomes = [inspected, ValueError("damaged input")] if initially_valid else [
                    ValueError("incomplete input"), inspected]
                with patch.dict(os.environ, {"AUTOTQFT_RETAINED_ROOTS": ""}), \
                        patch.object(RETAINED.CATEGORY, "read",
                                     side_effect=outcomes) as inspector:
                    first = list(RETAINED.retained_roots(worker))
                    second = list(RETAINED.retained_roots(worker))
                self.assertEqual(inspector.call_count, 2)
                good, bad = (first, second) if initially_valid else (second, first)
                self.assertEqual(bad, [])
                self.assertEqual(len(good), 1)
                self.assertEqual(good[0]["result_id"], "inspected-result")
                self.assertEqual(good[0]["rank"], 4)
                self.assertEqual(good[0]["spec"], spec)

    def test_retained_listing_does_not_accumulate_complete_presentations(self):
        import weakref
        from autotqft.evidence import exact_json as CI
        from autotqft.search.deligne_test import _z2
        from autotqft.search.programs import retained as RETAINED

        class Presentation(dict):
            pass

        # Exercise the actual reader/listing flow with routing-only proof mocks.
        # Liveness, not a tiny fixture's RSS, detects whole-pool accumulation.
        raw = CI.canonical_bytes(_z2())
        loads = json.loads
        for structure in (False, True):
            references, peaks = [], []

            def decode(value):
                decoded = loads(value)
                if isinstance(decoded, dict) and decoded.get("schema") == "spec@v3":
                    decoded = Presentation(decoded)
                    references.append(weakref.ref(decoded))
                    peaks.append(sum(ref() is not None for ref in references))
                return decoded

            def inspect(path, *, include_construction):
                number = int(path.name)
                return {"result_reference": {"artifact_id": "result-%02d" % number}, "execution": None,
                        "proposition_profile": "braided-fusion-category-validity@v1",
                        "result": {"result_id": "result-%02d" % number, "body": {
                            "braided_category_identity": {"id": "identity-%d" % (number % 3), "domain": "control"}}},
                        "complete_spec_raw": raw,
                        "complete_presentation_reference": {"artifact_schema": "complete-exact-nfr-presentation@v1"}}

            with self.subTest(structure=structure), tempfile.TemporaryDirectory() as root:
                worker = WORKER.Worker(root, "stacking")
                members = [Path(root) / str(i) for i in range(12)]
                for member in members:
                    member.mkdir()
                    (member / "RESULT.json").write_text("{}", encoding="utf-8")
                with patch.object(RETAINED, "_roots", return_value=iter(members)), \
                        patch.object(RETAINED.CATEGORY, "read", side_effect=inspect) as reader, \
                        patch.object(RETAINED, "loads_source_json", side_effect=decode):
                    listed = worker.dispatch("stacking.list_retained", {"include_structure": structure})
                self.assertEqual(reader.call_count, len(members))
                self.assertEqual(listed["unavailable_inputs"], [])
                self.assertEqual([row["result_id"] for row in listed["retained"]],
                                 ["result-%02d" % i for i in sorted(range(12), key=lambda n: (n % 3, n))])
                self.assertTrue(all(("structure" in row) == structure for row in listed["retained"]))
                self.assertEqual(len(references), len(members))
                self.assertLessEqual(max(peaks), 2)
                self.assertFalse(any(ref() is not None for ref in references))

    def test_deterministic_pairs_retain_only_the_selected_prefix(self):
        import weakref
        from itertools import combinations_with_replacement, islice
        from autotqft.search.deligne_test import _z2
        from autotqft.search.programs import retained as RETAINED

        class Presentation(dict):
            pass

        # Include unsorted identities, a repeated source occurrence and a
        # nonbraided parent; compare with the original complete-pool ordering.
        for size, slots in ((2, 3), (8, 1), (8, 3), (8, 9)):
            references, peaks = [], []
            identifiers = ["finite-symmetry-verified-category-sha256-%064x" % i for i in range(size)]
            order = list(reversed(range(size))) + [1]
            expected = sorted(identifiers, key=lambda key: ("identity-%d" % (identifiers.index(key) % 3), key))

            def roots(*args, **kwargs):
                for number in order:
                    spec = Presentation(_z2())
                    references.append(weakref.ref(spec))
                    peaks.append(sum(ref() is not None for ref in references))
                    yield {"result_id": identifiers[number], "identity_id": "identity-%d" % (number % 3),
                           "spec": spec, "categorical_profile": "braided-fusion-category-validity@v1"}
                yield {"result_id": "nf-only", "spec": _z2(), "categorical_profile": "fusion-category-validity@v1"}
                kwargs["unavailable"].append({"input_ordinal": len(order) + 2, "error_type": "ValueError"})

            with self.subTest(size=size, slots=slots), tempfile.TemporaryDirectory() as root, \
                    patch.object(RETAINED, "retained_roots", side_effect=roots):
                worker = WORKER.Worker(root, "stacking")
                result = worker.dispatch("stacking.propose", {"slots": slots})
                self.assertEqual([row["pair"] for row in result["candidates"]],
                                 list(map(list, islice(combinations_with_replacement(expected, 2), slots))))
                self.assertTrue(all(row["outcome"] == "proposed" for row in result["candidates"]))
                self.assertEqual(len(result["unavailable_inputs"]), 1)
                self.assertEqual(len(references), len(order))
                self.assertLessEqual(max(peaks), min(size, slots) + 2)
                self.assertFalse(any(ref() is not None for ref in references))

    def test_retained_matrix_roots_survive_unavailable_braiding_diagnostics(self):
        from autotqft.evidence import exact_json as CI
        from autotqft.realization.tqft_interpretation_test import fibonacci_presentation
        fifth_roots = _z5()
        supported = dict(fifth_roots, R={key: {"rat": [1, 1]} for key in fifth_roots["R"]})
        with tempfile.TemporaryDirectory() as root, patch.dict(os.environ, {"AUTOTQFT_RETAINED_ROOTS": ""}):
            worker = WORKER.Worker(root, "stacking")
            proofs = Path(root) / "verification"
            proofs.mkdir()
            parents, original = {}, {}
            for ordinal, scalar in enumerate((fifth_roots, fibonacci_presentation(), supported)):
                # Only the coordinate indexing changes; each Hom dimension is one.
                spec = dict(scalar, indexing="multiplicity@v2",
                            F={key + "|1|1|1|1": value for key, value in scalar["F"].items()},
                            R={key + "|1|1": value for key, value in scalar["R"].items()})
                raw = CI.canonical_bytes(spec)
                execution = VERIFICATION.verify_record(raw, braided=True)
                self.assertEqual(execution.outcome, "PROVED")
                parent_root = proofs / str(ordinal)
                parent_root.mkdir()
                RECORD.retain(execution, parent_root / RECORD.FILE)
                original.update({path: path.read_bytes() for path in parent_root.iterdir()})
                parents[RECORD.reference(execution)["artifact_id"]] = (spec, ordinal == 2)
            with patch.object(VERIFICATION, "verify_record", side_effect=AssertionError("reader recomputed proof")), \
                    patch("subprocess.Popen", side_effect=AssertionError("reader launched native process")):
                listed = worker.dispatch("stacking.list_retained", {"include_structure": True})
                self.assertEqual(listed["unavailable_inputs"], [])
                self.assertEqual({row["result_id"] for row in listed["retained"]}, set(parents))
                for row in listed["retained"]:
                    spec, available = parents[row["result_id"]]
                    self.assertTrue(row["complete_proof_only"])
                    self.assertIsNone(row["identity_id"])
                    view = row["structure"]
                    self.assertEqual(view["N"], spec["N"])
                    self.assertEqual(view["invertible_fusion_group"], FUSION.invertible_fusion_group(spec))
                    self.assertEqual(view["fusion_grading"], FUSION.fusion_grading(spec))
                    self.assertEqual(view["stored_self_braiding"], {
                        key: value for key, value in spec["R"].items() if key.split("|")[0] == key.split("|")[1]})
                    self.assertTrue(view["unit_braiding_implicit_identity"])
                    if available:
                        self.assertEqual(view["braiding_transparency"], FUSION.braiding_transparency(spec))
                    else:
                        self.assertEqual(view["braiding_transparency"]["status"], "not_computed")
                        self.assertNotIn("transparent_simple_objects", view["braiding_transparency"])
                    pages = [worker.dispatch("stacking.list_subcategories", {
                        "parent_id": row["result_id"], "start_ordinal": start, "limit": 1}) for start in (1, 2)]
                    self.assertEqual([page["next_ordinal"] for page in pages], [2, None])
                    self.assertEqual([page["total_subcategory_count"] for page in pages], [None, 2])
                    self.assertTrue(all(page["returned_count"] == 1 and not page["complete_list"] for page in pages))
                    self.assertEqual([page["subcategories"][0]["simple_labels"] for page in pages],
                                     [[spec["unit"]], spec["labels"]])
                    for page in pages:
                        child = page["subcategories"][0]
                        for field in ("centralizer_simple_labels", "transparent_simple_labels", "nondegenerate"):
                            self.assertEqual(field in child, available)
                        self.assertEqual("ambient_transparent_simple_labels" in page, available)
                        if not available:
                            self.assertEqual(page["braiding_transparency"], view["braiding_transparency"])
                            self.assertNotIn("evaluated_nonunit_channel_products", page)
                    proposed = worker.dispatch("stacking.propose", {"slots": 1, "subcategories": [{
                        "parent_id": row["result_id"], "simple_labels": [spec["unit"]]}]})
                    self.assertEqual(proposed["candidates"][0]["outcome"], "proposed")
            self.assertEqual({path: path.read_bytes() for path in original}, original)
            self.assertEqual(worker.ledger["validations"], [])

    def test_complete_matrix_proofs_drive_subcategory_proposal_and_verification(self):
        from autotqft.completion import representations as REP
        from autotqft.evidence import exact_json as CI
        from autotqft.search.programs import retained as RETAINED
        from autotqft.realization.category_input import export_category_input
        from autotqft.realization import category_handoff as HANDOFF
        from autotqft.search.programs import validate as VALIDATE
        from autotqft.identity import spine as SPINE
        from autotqft.search import subcategory as SUBCATEGORY
        from autotqft.completion import subcategory as SUBCATEGORY_MATH
        spec = REP.alternating_four()
        with tempfile.TemporaryDirectory() as root, patch.dict(os.environ, {"AUTOTQFT_RETAINED_ROOTS": ""}):
            worker = WORKER.Worker(root, "stacking")
            proofs = Path(root) / "verification"
            proofs.mkdir()
            original = {}
            parents = []
            for braided in (False, True):
                source = spec if braided else dict(spec, R={})
                raw = CI.canonical_bytes(source)
                execution = VERIFICATION.verify_record(raw, braided=braided)
                self.assertEqual(execution.outcome, "PROVED")
                parent_root = proofs / ("parent-nfr" if braided else "parent-nf")
                parent_root.mkdir()
                RECORD.retain(execution, parent_root / RECORD.FILE)
                original.update({path: path.read_bytes() for path in parent_root.iterdir()})
                parents.append((source, RECORD.reference(execution)["artifact_id"], braided))
            with patch.object(VERIFICATION, "verify_record", side_effect=AssertionError("reader recomputed proof")), \
                    patch.object(REP, "alternating_four", side_effect=AssertionError("reader reconstructed parent")), \
                    patch("subprocess.Popen", side_effect=AssertionError("reader launched native process")):
                listed = worker.dispatch("stacking.list_retained", {"include_structure": True})
                self.assertEqual(len(listed["retained"]), 2)
                self.assertEqual(listed["unavailable_inputs"], [])
                for row in listed["retained"]:
                    self.assertTrue(row["complete_proof_only"])
                    self.assertIsNone(row["identity_id"])
                    self.assertEqual(row["indexing"], "multiplicity@v2")
                    self.assertEqual("braiding_transparency" in row["structure"],
                                     row["categorical_profile"] == "braided-fusion-category-validity@v1")
                for source, parent_id, braided in parents:
                    page = worker.dispatch("stacking.list_subcategories", {"parent_id": parent_id})
                    self.assertEqual([row["simple_labels"] for row in page["subcategories"]],
                                     SPINE.full_fusion_subcategories(source))
                    if not braided:
                        self.assertTrue(all("nondegenerate" not in row for row in page["subcategories"]))
                    # Whole and proper children, duplicate selection, and a nonclosed failure.
                    selections = [source["labels"], ["1", "1p", "1pp"], source["labels"], ["1", "3"]]
                    rows = worker.dispatch("stacking.propose", {"slots": 4, "subcategories": [
                        {"parent_id": parent_id, "simple_labels": labels} for labels in selections]})["candidates"]
                    self.assertEqual([row["outcome"] for row in rows], ["proposed"] * 3 + ["malformed_or_off_stratum"])
            # Matrix categories are not silently sent to scalar-only product construction.
            with self.assertRaises(WORKER.WorkerRefused) as refusal:
                worker.dispatch("stacking.propose", {"slots": 1})
            self.assertEqual(refusal.exception.cls, "unsupported")
            proposed = [row for row in worker.ledger["candidates"] if row["outcome"] == "proposed"]
            with patch.object(WORKER, "Worker", return_value=worker):
                replies = _serve(root, "stacking", [{"id": i, "method": "stacking.validate", "params": {
                    "candidate_record_id": row["candidate_record_id"]}} for i, row in enumerate(proposed, 1)] +
                    [{"id": 100, "method": "shutdown", "params": {}}])
            for i, row in enumerate(proposed, 1):
                self.assertNotIn("error", replies[i], replies[i])
                result = replies[i]["result"]
                self.assertTrue(result["verification_proved"], result)
                self.assertEqual(result["verification_outcome"], "PROVED")
                self.assertEqual(result["identity"]["status"], "not_computed")
                self.assertIsNotNone(result["complete_verification_root"])
                exported = export_category_input(Path(root) / result["complete_verification_root"])
                source, _, braided = next(p for p in parents if p[1] == row["subcategory"]["parent_id"])
                expected = SUBCATEGORY_MATH.restrict_spec(source, row["subcategory"]["simple_labels"], braided=braided)
                self.assertEqual(exported["complete_presentation"], expected)
                self.assertEqual(exported["presentation_summary"]["completeness"], "complete_N_F_R" if braided else "complete_N_F")
            self.assertEqual({path: path.read_bytes() for path in original}, original)
            with patch("subprocess.Popen", side_effect=AssertionError("consumer reverified a recorded proof")), \
                    patch.object(SUBCATEGORY.BRAIDED, "construct", side_effect=AssertionError("reader reconstructed child")), \
                    patch.object(SUBCATEGORY.FUSION, "construct", side_effect=AssertionError("reader reconstructed child")):
                receiving = HANDOFF.inspect_category_run(root)
                self.assertEqual(len(receiving["complete_category_input_ordinals"]), 6)
                self.assertEqual(receiving["positive_validation_ordinals"], [])
                for source, parent_id, braided in parents:
                    ids = [row["candidate_record_id"] for row in worker.ledger["candidates"]
                           if row["subcategory"] == {"parent_id": parent_id, "simple_labels": source["labels"]}]
                    partition = VALIDATE.read_matrix_partition(root, ids,
                        "braided_fusion_category" if braided else "fusion_category")
                    self.assertEqual(partition["status"], "COMPLETE")
                    self.assertEqual(len(partition["classes"]), 1)
                    with patch.object(WORKER, "Worker", return_value=worker):
                        reply = _serve(root, "stacking", [{"id": 1, "method": "stacking.compare_matrix", "params": {
                            "presentation_ids": ids, "categorical_profile": partition["categorical_profile"],
                            "seconds": 5}}, {"id": 2, "method": "shutdown", "params": {}}])[1]
                    self.assertNotIn("error", reply, reply)
                    same = reply["result"]
                    self.assertEqual(same["outcome"], "EQUIVALENT")
                    self.assertEqual(VALIDATE.read_matrix_comparison(root, same)["proof_kind"],
                                     "IDENTICAL_COMPLETE_PRESENTATION")
                self.assertEqual(len(worker.ledger["candidates"]), 8)
                self.assertEqual(sum("candidate_record_id" not in row for row in worker.ledger["candidates"]), 2)
            # Damaged selected proof is unavailable, not an absent or disproved category.
            path = proofs / "parent-nf" / RECORD.FILE
            path.write_bytes(b"damaged test-only evidence")
            failures = []
            self.assertEqual(list(RETAINED.retained_roots(worker, result_ids={parents[0][1]}, unavailable=failures)), [])
            self.assertEqual(len(failures), 1)
            path.write_bytes(original[path])
            self.assertEqual(len(list(RETAINED.retained_roots(worker, result_ids={parents[0][1]}))), 1)


    def test_complete_products_bypass_presented_parameters_and_share_independent_proofs(self):
        from autotqft.completion import representations as REP
        from autotqft.evidence import exact_json as CI
        from autotqft.completion import deligne as DELIGNE
        from autotqft.search import candidate as CANDIDATE, presented as PRESENTED
        from autotqft.search.deligne_test import _z2
        from autotqft.realization.category_input import export_category_input
        from autotqft.realization import category_handoff as HANDOFF
        from autotqft.search.programs import validate as VALIDATE
        source = REP.alternating_four()
        with tempfile.TemporaryDirectory() as root, patch.dict(os.environ, {"AUTOTQFT_RETAINED_ROOTS": ""}), \
                patch.object(CANDIDATE, "build_parameter_candidate", side_effect=AssertionError("product became structured parameter")), \
                patch.object(PRESENTED.BRAIDED, "build_parameter", side_effect=AssertionError("braided product rewrapped")), \
                patch.object(PRESENTED.FUSION, "build_parameter", side_effect=AssertionError("fusion product rewrapped")):
            worker = WORKER.Worker(root, "stacking")
            proofs = Path(root) / "verification"
            proofs.mkdir()
            identifiers, original = {}, {}
            for name, spec, braided in (("nf", dict(source, R={}), False),
                                        ("nfr", source, True), ("z2", _z2(), True),
                                        ("z2nf", dict(_z2(), R={}), False), ("semion", _z2(semion=True), True)):
                raw = CI.canonical_bytes(spec)
                execution = VERIFICATION.verify_record(raw, braided=braided)
                self.assertEqual(execution.outcome, "PROVED")
                parent = proofs / ("parent-" + name)
                parent.mkdir()
                RECORD.retain(execution, parent / RECORD.FILE)
                original.update({path: path.read_bytes() for path in parent.iterdir()})
                identifiers[name] = RECORD.reference(execution)["artifact_id"]
            pairs = [[identifiers[name], identifiers["z2"]] for name in ("nf", "nfr", "nfr")]
            candidates = worker.dispatch("stacking.propose", {"slots": 3, "pairs": pairs})["candidates"]
            self.assertEqual([row["outcome"] for row in candidates], ["proposed"] * 3)
            candidates += worker.dispatch("stacking.propose", {"slots": 2, "product_subcategories": [{
                "left_id": identifiers[name], "right_id": identifiers["z2"],
                "simple_pairs": [[a, _z2()["unit"]] for a in source["labels"]]}
                for name in ("nf", "nfr")]})["candidates"]
            self.assertTrue(all(row["outcome"] == "proposed" for row in candidates[-2:]))
            candidates += worker.dispatch("stacking.propose", {"slots": 2, "pairs": [
                [identifiers[name], identifiers["semion"]] for name in ("z2", "z2nf")]})["candidates"]
            self.assertTrue(all(row["proposal_cost"]["wall_seconds"] > 0 for row in candidates))
            inputs = [CI.loads_canonical_document((Path(root) / row["artifact"]).read_bytes())
                      for row in candidates]
            self.assertEqual(len(list((Path(root) / "candidates").iterdir())), len(candidates))
            for row, spec, braided, rank, multiplicity in zip(candidates, inputs,
                    (False, True, True, False, True, True, False),
                    (8, 8, 8, 4, 4, 4, 4), (2, 2, 2, 2, 2, 1, 1)):
                self.assertEqual(spec["schema"], "spec@v3")
                self.assertEqual(row["categorical_profile"],
                                 "braided_fusion_category" if braided else "fusion_category")
                self.assertEqual(row["method_origin"]["origin"], "deterministic-construction")
                self.assertEqual(spec["indexing"],
                                 "multiplicity@v2" if multiplicity == 2 else "scalar@v1")
                self.assertEqual(len(spec["labels"]), rank)
                self.assertEqual(max(row[3] for row in spec["N"]), multiplicity)
                self.assertEqual(bool(spec["R"]), braided)
            with patch.object(WORKER, "Worker", return_value=worker), \
                    patch.object(DELIGNE, "product_spec", side_effect=AssertionError("validation reconstructed proposal")), \
                    patch.object(EXECUTION, "resolve_parameter", side_effect=AssertionError("complete input entered parameter dispatch")):
                replies = _serve(root, "stacking", [{"id": i, "method": "stacking.validate", "params": {
                    "candidate_record_id": row["candidate_record_id"]}} for i, row in enumerate(candidates, 1)] +
                    [{"id": 100, "method": "shutdown", "params": {}}])
            for i, spec in enumerate(inputs, 1):
                self.assertNotIn("error", replies[i], replies[i])
                result = replies[i]["result"]
                self.assertTrue(result["verification_proved"], result)
                if spec["indexing"] == "multiplicity@v2" or not spec["R"]:
                    self.assertEqual(result["identity"]["status"], "not_computed")
                exported = export_category_input(Path(root) / result["complete_verification_root"])
                self.assertEqual(exported["complete_presentation"], spec)
            with patch("subprocess.Popen", side_effect=AssertionError("read started a process")), \
                    patch.object(DELIGNE, "product_spec", side_effect=AssertionError("read constructed product")), \
                    patch.object(EXECUTION, "complete_parameter", side_effect=AssertionError("read constructed proposal")):
                receiving = HANDOFF.inspect_category_run(root)
                self.assertEqual(receiving["complete_category_input_ordinals"], [1, 2, 3, 4, 5, 6, 7])
                ids = [row["candidate_record_id"] for row in candidates[1:3]]
                partition = VALIDATE.read_matrix_partition(root, ids, "braided_fusion_category")
                self.assertEqual(partition["status"], "COMPLETE")
                self.assertEqual(len(partition["classes"]), 1)
            self.assertEqual({path: path.read_bytes() for path in original}, original)

    def test_matrix_product_proposal_preserves_incomplete_and_operational_slots(self):
        from autotqft.search.deligne_test import MatrixDeligneTest, _z2
        from autotqft.search.programs import retained as RETAINED
        from autotqft.backends import algebraic_products as PRODUCTS
        matrix = MatrixDeligneTest._rational_control()
        rows = [{"result_id": "matrix", "spec": matrix}, {"result_id": "scalar", "spec": _z2()}]
        with tempfile.TemporaryDirectory() as root, patch.object(RETAINED, "retained_roots", return_value=rows):
            worker = WORKER.Worker(root, "stacking")
            for failure in (ValueError("coefficient calculation failed"), MemoryError("allocation failed"),
                            OSError("runtime unavailable"), TypeError("backend output type"),
                            KeyError("backend output field")):
                with patch.object(PRODUCTS, "multiply", side_effect=failure):
                    result = worker.dispatch("stacking.propose", {"slots": 1, "pairs": [["matrix", "scalar"]]})
                self.assertEqual(result["candidates"][0]["outcome"], "unresolved")
                self.assertNotIn("candidate_record_id", result["candidates"][0])
            for arithmetic in (lambda pairs: [], lambda pairs: [None for _ in pairs],
                               lambda pairs: [{"rat": [1, 0]} for _ in pairs]):
                with patch.object(PRODUCTS, "multiply", side_effect=arithmetic):
                    result = worker.dispatch("stacking.propose", {"slots": 1, "pairs": [["matrix", "scalar"]]})
                self.assertEqual(result["candidates"][0]["outcome"], "unresolved")
                self.assertNotIn("candidate_record_id", result["candidates"][0])
            broken = copy.deepcopy(matrix)
            broken["F"].pop(next(iter(broken["F"])))
            rows[0]["spec"] = broken
            result = worker.dispatch("stacking.propose", {"slots": 1, "pairs": [["matrix", "scalar"]]})
            self.assertEqual(result["candidates"][0]["outcome"], "malformed_or_off_stratum")
            self.assertEqual(len(worker.ledger["candidates"]), 9)
            self.assertFalse(list((Path(root) / "candidates").iterdir()))
            self.assertEqual(worker.ledger["validations"], [])
            rows[0]["spec"] = matrix
            retry = worker.dispatch("stacking.propose", {"slots": 1, "pairs": [["matrix", "scalar"]]})
            self.assertEqual(retry["candidates"][0]["outcome"], "proposed")
            self.assertIn("candidate_record_id", retry["candidates"][0])

    def test_unreadable_retained_inputs_remain_operational(self):
        from autotqft.search.programs import retained as RETAINED
        with tempfile.TemporaryDirectory() as root, \
                patch.dict(os.environ, {"AUTOTQFT_RETAINED_ROOTS": ""}):
            worker = WORKER.Worker(root, "stacking")
            member = Path(root) / "validations" / "broken"
            member.mkdir(parents=True)
            # Deliberately invalid marker, not a synthetic positive category.
            # Missing SPEC must not silently remove it from the observation.
            marker = member / "RESULT.json"
            marker.write_text('{"result_id":"wanted"}', encoding="utf-8")
            original = marker.read_bytes()
            view = worker.dispatch("stacking.list_retained", {})
            self.assertEqual(view["retained"], [])
            self.assertEqual(len(view["unavailable_inputs"]), 1)
            self.assertEqual(set(view["unavailable_inputs"][0]), {"input_ordinal", "error_type"})
            self.assertNotIn(root, json.dumps(view))
            for method, params in (
                    ("stacking.propose", {"slots": 1}),
                    ("stacking.list_subcategories", {"parent_id": "wanted"})):
                with self.assertRaises(WORKER.WorkerRefused) as raised:
                    worker.dispatch(method, params)
                self.assertEqual(raised.exception.cls, "unavailable")
            selected = worker.dispatch("stacking.propose", {
                "slots": 1, "pairs": [["wanted", "wanted"]]})
            record = selected["candidates"][0]
            self.assertEqual(record["outcome"], "unresolved")
            self.assertNotIn("candidate_record_id", record)
            self.assertEqual(record["program"], "stacking")
            self.assertEqual(record["producer_kind"], "untrusted_worker")
            self.assertEqual(record["ruleset"], selected["ruleset"])
            self.assertEqual(worker.ledger["candidates"], [record])
            self.assertTrue(selected["unavailable_inputs"])
            self.assertEqual(marker.read_bytes(), original)
            self.assertFalse(list((Path(root) / "candidates").iterdir()))
            for failure in (AssertionError("unexpected internal error"), MemoryError("resource failure")):
                with patch.object(RETAINED.CATEGORY, "read", side_effect=failure):
                    with self.assertRaises(type(failure)):
                        list(RETAINED.retained_roots(worker))

    def test_unknown_program_refuses_before_any_verb(self):
        with tempfile.TemporaryDirectory() as root:
            replies = _serve(root, "no-such-program", [
                {"jsonrpc": "2.0", "id": 1, "method": "hello", "params": {}},
                {"jsonrpc": "2.0", "id": 9, "method": "shutdown", "params": {}},
            ])
            self.assertEqual(replies[1]["error"]["data"]["class"], "invalid_request")

    def test_free_exploration_uses_the_executable_method_loop(self):
        with tempfile.TemporaryDirectory() as root:
            replies = _serve(root, "free-exploration", [
                {"jsonrpc": "2.0", "id": 1, "method": "hello", "params": {}},
                {"jsonrpc": "2.0", "id": 2, "method": "free-exploration.describe", "params": {}},
                {"jsonrpc": "2.0", "id": 3, "method": "finite-symmetry.propose", "params": {"slots": 1}},
                {"jsonrpc": "2.0", "id": 4, "method": "method-development.describe", "params": {}},
                {"jsonrpc": "2.0", "id": 5, "method": "free-exploration.propose_program", "params": {}},
                {"jsonrpc": "2.0", "id": 7, "method": "rings.propose", "params": {"slots": 1}},
                {"jsonrpc": "2.0", "id": 9, "method": "shutdown", "params": {}},
            ])
            programs = {p["name"]: p for p in replies[1]["result"]["programs"]}
            self.assertEqual(set(programs), {"finite-symmetry", "symmetry", "stacking", "extension", "gauging", "method-development", "free-exploration"})
            self.assertTrue(all(p["constructor_state"] == "exists" for n, p in programs.items() if n != "free-exploration"))
            self.assertEqual([v["name"] for v in programs["free-exploration"]["verbs"]], ["describe"])
            method_verbs = {v["name"] for v in programs["method-development"]["verbs"]}
            self.assertTrue({"propose_method", "run_method", "validate", "feedback", "revise_method",
                             "list_methods", "apply_method", "compare_matrix"} <= method_verbs)
            self.assertEqual(replies[2]["result"]["constructor_backed_programs_in_this_session"],
                             ["extension", "finite-symmetry", "gauging", "method-development", "stacking", "symmetry"])
            self.assertEqual(replies[3]["result"]["candidates"][0]["outcome"], "proposed")
            self.assertIn("result", replies[4])
            self.assertEqual(replies[5]["error"]["data"]["class"], "invalid_request")
            self.assertEqual(replies[7]["error"]["data"]["class"], "invalid_request")
            self.assertFalse((Path(root) / "program-proposals").exists())

    def test_no_unverified_preview_is_advertised_or_executed(self):
        with tempfile.TemporaryDirectory() as root:
            worker = WORKER.Worker(root, "free-exploration")
            for name in ("finite-symmetry", "symmetry", "extension", "stacking", "gauging"):
                verbs = worker.registry[name].advertise()["verbs"]
                self.assertNotIn("materialize", [row["name"] for row in verbs])
                with self.assertRaises(WORKER.WorkerRefused):
                    worker.dispatch(name + ".materialize", {"candidate_record_id": "unused"})
            self.assertEqual(worker.ledger["validations"], [])

    def test_refusals_survive_the_module_entry_point(self):
        """Run the worker exactly as dsh does (python -m) and check typed refusals are not implementation failures."""
        import subprocess
        with tempfile.TemporaryDirectory() as root:
            frames = [
                {"jsonrpc": "2.0", "id": 1, "method": "hello", "params": {}},
                {"jsonrpc": "2.0", "id": 2, "method": "finite-symmetry.propose", "params": {"slots": 99}},
                {"jsonrpc": "2.0", "id": 3, "method": "finite-symmetry.validate", "params": {"candidate_record_id": "nope"}},
                {"jsonrpc": "2.0", "id": 9, "method": "shutdown", "params": {}},
            ]
            env = dict(os.environ, AUTOTQFT_RUN_ROOT=root, AUTOTQFT_PROGRAM="finite-symmetry",
                       PYTHONPATH=os.fspath(Path(WORKER.__file__).resolve().parents[1]))
            completed = subprocess.run(
                [sys.executable, "-B", "-m", "autotqft.dshworker"], input="".join(json.dumps(f) + "\n" for f in frames),
                capture_output=True, text=True, env=env, timeout=120, check=False)
            self.assertEqual(completed.returncode, 0, completed.stderr[-500:])
            replies = {f["id"]: f for f in (json.loads(l) for l in completed.stdout.splitlines() if l.startswith("{"))}
            self.assertEqual(replies[1]["result"]["selected_program"], "finite-symmetry")
            self.assertEqual(replies[2]["error"]["data"]["class"], "invalid_request")
            self.assertEqual(replies[3]["error"]["data"]["class"], "invalid_request")
            self.assertEqual(replies[9]["result"], {"ok": True})
        with tempfile.TemporaryDirectory() as root:
            env = dict(os.environ, AUTOTQFT_RUN_ROOT=root, AUTOTQFT_PROGRAM="rings",
                       PYTHONPATH=os.fspath(Path(WORKER.__file__).resolve().parents[1]))
            completed = subprocess.run(
                [sys.executable, "-B", "-m", "autotqft.dshworker"],
                input=json.dumps({"jsonrpc": "2.0", "id": 2, "method": "rings.propose", "params": {"slots": 1}}) + "\n"
                + json.dumps({"jsonrpc": "2.0", "id": 9, "method": "shutdown", "params": {}}) + "\n",
                capture_output=True, text=True, env=env, timeout=120, check=False)
            replies = {f["id"]: f for f in (json.loads(l) for l in completed.stdout.splitlines() if l.startswith("{"))}
            self.assertEqual(replies[2]["error"]["data"]["class"], "unsupported")

    def test_invalid_validation_id_does_not_reclassify_failed_proposals(self):
        from autotqft.search.programs import validate as VALIDATE
        for program in ("finite-symmetry", "symmetry", "extension"):
            with self.subTest(program=program), tempfile.TemporaryDirectory() as root:
                worker = WORKER.Worker(root, program)
                failed = worker.dispatch(program + ".propose", {
                    "slots": 1, "point_ordinals": [999999]})["candidates"][0]
                self.assertEqual(failed["outcome"], "malformed_or_off_stratum")
                self.assertNotIn("candidate_record_id", failed)
                before = json.dumps(worker.ledger, sort_keys=True)
                for params in ({}, *({"candidate_record_id": value}
                                    for value in (None, False, 0, [], {}, "", "unknown"))):
                    with patch.object(EXECUTION, "resolve_parameter") as science, \
                            patch.object(worker, "checkpoint") as checkpoint:
                        with self.assertRaises(WORKER.WorkerRefused) as failure:
                            worker.dispatch(program + ".validate", params)
                        self.assertEqual(failure.exception.cls, "invalid_request")
                        science.assert_not_called()
                        checkpoint.assert_not_called()
                    self.assertEqual(json.dumps(worker.ledger, sort_keys=True), before)
                    self.assertFalse((Path(root) / "validations").exists())
                    self.assertFalse((Path(root) / "verification").exists())

    def test_failed_retries_do_not_borrow_an_earlier_terminal(self):
        from autotqft.evidence import construction as CONSTRUCTION
        from autotqft.identity import complete_scalar as IDENTITY
        from autotqft.realization import category_handoff, category_input, lattice_task
        import subprocess

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            worker = WORKER.Worker(root / "category", "finite-symmetry")
            proposal, = worker.dispatch("finite-symmetry.propose", {"slots": 1})["candidates"]
            request = {"candidate_record_id": proposal["candidate_record_id"]}
            first = worker.dispatch("finite-symmetry.validate", request)
            first = worker.dispatch("finite-symmetry.identify", {"validation_ordinal": first["validation_ordinal"]})
            self.assertEqual(first["outcome"], category_handoff.POSITIVE)
            original_root = worker.run_root / first["retained_root"]
            original = {p.name: p.read_bytes() for p in original_root.iterdir()}
            original_spec = category_input.export_category_input(original_root)["complete_presentation"]

            def fail(*args, **kwargs):
                # The in-flight snapshot must describe this attempt, not an
                # earlier success. This is an operational fault, not a verdict.
                snapshot = json.loads((worker.run_root / "worker/ledger.json").read_bytes())
                current = snapshot["candidates"][0]
                self.assertEqual(current["outcome"], "unresolved")
                self.assertNotIn("identity_id", current)
                self.assertNotIn("retained_root_reference", current)
                raise MemoryError("retry resource control")

            for owner, function, stage, proved in (
                    (EXECUTION, "resolve_parameter", "completion", False),
                    (VERIFICATION, "verify_record", "verification", False),
                    (CONSTRUCTION, "retain", "retention", True)):
                with patch.object(owner, function, side_effect=fail):
                    result = worker.dispatch("finite-symmetry.validate", request)
                expected = "verifier_positive" if proved else "unresolved"
                self.assertEqual((result["outcome"], "MemoryError" in result["reason"]), (expected, True))
                self.assertEqual(result["stage_reached"], stage)
                self.assertEqual(result["verification_proved"], proved)
                self.assertEqual(result["identity"], {"status": "not_computed"})
                self.assertEqual(result["retained_root_reference"] is not None, proved)
                self.assertNotIn("identity_id", worker.ledger["candidates"][0])
                self.assertEqual("retained_root_reference" in worker.ledger["candidates"][0], proved)
            worker.checkpoint()
            brief = root / "brief.md"
            brief.write_text("Read the complete retained category and full attempt history.\n")
            with patch.object(subprocess, "Popen", side_effect=AssertionError("handoff recomputed science")):
                before = category_handoff.inspect_category_run(worker.run_root)
                self.assertEqual(before["positive_validation_ordinals"], [1])
                self.assertEqual(before["complete_category_input_ordinals"], [1, 4])
                ready = category_handoff.prepare_category_run_task(
                    root / "task", run_root=worker.run_root, validation=1, brief=brief)
                self.assertEqual(ready["status"], "proposal_input_ready")
                _, files, _ = lattice_task.read_task(root / "task")
                feedback = json.loads(files["category-feedback.json"])
                self.assertEqual(feedback, ready["category_feedback"])
                # All attempt history survives transport, but selecting the
                # first result does not qualify a later positive or compare
                # identities across uninspected products.
                inspection_fields = {"identity_comparison", "evidence_checked", "retained_root",
                    "retained_result_reference", "complete_category_input_ready", "identity"}
                self.assertEqual(
                    [{k: v for k, v in row.items() if k not in inspection_fields}
                     for row in feedback["validations"]],
                    [{k: v for k, v in row.items() if k not in inspection_fields}
                     for row in before["validations"]])
                self.assertEqual(feedback["positive_validation_ordinals"], [1])
                self.assertEqual(feedback["complete_category_input_ordinals"], [1])
                self.assertEqual([r["evidence_checked"] for r in feedback["validations"]],
                                 [True, False, False, False])
                self.assertTrue(all(r["identity_comparison"]["status"] == "not_computed"
                                    for r in feedback["validations"]))
                unavailable = category_handoff.prepare_category_run_task(
                    root / "no-task", run_root=worker.run_root, validation=3, brief=brief)
                self.assertEqual(unavailable["status"], "category_not_ready")
                self.assertEqual(unavailable["category_feedback"]["complete_category_input_ordinals"], [])
                self.assertFalse((root / "no-task").exists())
            last = worker.dispatch("finite-symmetry.validate", request)
            last = worker.dispatch("finite-symmetry.identify", {"validation_ordinal": last["validation_ordinal"]})
            self.assertEqual(last["outcome"], category_handoff.POSITIVE)
            self.assertEqual(last["identity_comparison"]["prior_validation_ordinals"], [1])
            self.assertEqual(last["identity"]["id"], first["identity"]["id"])
            self.assertEqual(worker.ledger["candidates"][0]["retained_root_reference"], last["retained_root_reference"])
            self.assertEqual(category_input.export_category_input(worker.run_root / last["retained_root"])["complete_presentation"],
                             original_spec)
            self.assertEqual([row["outcome"] for row in worker.ledger["validations"]],
                             [category_handoff.POSITIVE, "unresolved", "unresolved",
                              "verifier_positive", category_handoff.POSITIVE])
            self.assertTrue(all(row["seconds"] >= 0 and row["cpu_seconds"] >= 0 and
                                row["verifier_cpu_seconds"] >= 0 for row in worker.ledger["validations"]))
            self.assertEqual({p.name: p.read_bytes() for p in original_root.iterdir()}, original)

    def test_optional_identity_does_not_replace_validation_diagnostics(self):
        from autotqft.evidence import construction as CONSTRUCTION
        from autotqft.identity import complete_scalar as IDENTITY
        from autotqft.realization.category_handoff import inspect_category_run
        with tempfile.TemporaryDirectory() as root:
            worker = WORKER.Worker(root, "finite-symmetry")
            row, = worker.dispatch("finite-symmetry.propose", {"slots": 1})["candidates"]
            with patch.object(CONSTRUCTION, "retain", side_effect=OSError("optional metadata unavailable")):
                verified = worker.dispatch("finite-symmetry.validate", {"candidate_record_id": row["candidate_record_id"]})
            self.assertTrue(verified["verification_proved"])
            self.assertIn("OSError", verified["reason"])
            request = {"validation_ordinal": verified["validation_ordinal"]}
            with patch.object(IDENTITY, "compute_complete_scalar_braided_identity_kernel", side_effect=MemoryError()):
                failed = worker.dispatch("finite-symmetry.identify", request)
            self.assertEqual(failed["reason"], verified["reason"])
            self.assertEqual(failed["identification"], {"status": "unresolved", "reason": "MemoryError"})
            received = inspect_category_run(root)["validations"][0]
            self.assertEqual(received["identification"], failed["identification"])
            succeeded = worker.dispatch("finite-symmetry.identify", request)
            self.assertEqual(succeeded["identification"], {"status": "computed"})
            self.assertEqual(succeeded["reason"], verified["reason"])
            self.assertEqual(len(worker.ledger["validations"]), 1)

    def test_optional_identity_selection_order_and_retry_preserve_validation_history(self):
        from autotqft.identity import complete_scalar as IDENTITY
        from autotqft.realization.category_handoff import inspect_category_run
        with tempfile.TemporaryDirectory() as root:
            worker = WORKER.Worker(root, "free-exploration")
            row, = worker.dispatch("finite-symmetry.propose", {"slots": 1})["candidates"]
            request = {"candidate_record_id": row["candidate_record_id"]}
            with patch.object(IDENTITY, "compute_complete_scalar_braided_identity_kernel",
                              side_effect=AssertionError("validation entered optional identity")):
                for _ in range(2):
                    self.assertEqual(worker.dispatch("finite-symmetry.validate", request)["outcome"], "verifier_positive")
            original = {p.relative_to(root): p.read_bytes() for p in (Path(root)/"verification").rglob('*') if p.is_file()}
            before = json.dumps(worker.ledger, sort_keys=True)
            for params in ({}, *({"validation_ordinal": n} for n in (None, False, 0, -1, 3, 1.0)),
                           *({"validation_ordinal": 1, "seconds": s} for s in (True, 0, -1, float('inf'), float('nan')))):
                with self.subTest(params=params), self.assertRaises(WORKER.WorkerRefused):
                    worker.dispatch("finite-symmetry.identify", params)
                self.assertEqual(json.dumps(worker.ledger, sort_keys=True), before)
            with self.assertRaises(WORKER.WorkerRefused):
                worker.dispatch("symmetry.identify", {"validation_ordinal": 1})
            with patch.object(VERIFICATION, "verify_record", side_effect=AssertionError("identification verified again")) as verify:
                second = worker.dispatch("finite-symmetry.identify", {"validation_ordinal": 2})
                self.assertEqual(second["identity_comparison"]["status"], "first_observed")
                first = worker.dispatch("finite-symmetry.identify", {"validation_ordinal": 1})
                self.assertEqual(first["identity_comparison"]["status"], "first_observed")
                self.assertEqual(worker.ledger["validations"][1]["identity_comparison"]["prior_validation_ordinals"], [1])
            verify.assert_not_called()
            with patch.object(EXECUTION, "resolve_parameter", side_effect=RuntimeError("later construction unavailable")):
                self.assertEqual(worker.dispatch("finite-symmetry.validate", request)["outcome"], "unresolved")
            with patch.object(IDENTITY, "compute_complete_scalar_braided_identity_kernel",
                              side_effect=AssertionError("recorded identity recomputed")):
                self.assertEqual(worker.dispatch("finite-symmetry.identify", {"validation_ordinal": 1})["identification"]["status"], "computed")
            self.assertEqual(worker.ledger["candidates"][0]["outcome"], "unresolved")
            self.assertNotIn("identity_id", worker.ledger["candidates"][0])
            with self.assertRaises(WORKER.WorkerRefused):
                worker.dispatch("finite-symmetry.identify", {"validation_ordinal": 3})
            received = inspect_category_run(root)
            self.assertEqual(received["complete_category_input_ordinals"], [1, 2])
            self.assertEqual(received["positive_validation_ordinals"], [1, 2])
            self.assertEqual(len(worker.ledger["validations"]), 3)
            self.assertEqual(original, {p.relative_to(root): p.read_bytes() for p in (Path(root)/"verification").rglob('*') if p.is_file()})

    def test_invalid_optional_identity_budget_preserves_the_complete_category(self):
        from autotqft.identity import complete_scalar as IDENTITY

        with tempfile.TemporaryDirectory() as root:
            worker = WORKER.Worker(root, "finite-symmetry")
            row, = worker.dispatch("finite-symmetry.propose", {"slots": 1})["candidates"]
            params = {"candidate_record_id": row["candidate_record_id"]}
            with patch.object(IDENTITY, "compute_complete_scalar_braided_identity_kernel",
                              side_effect=AssertionError("validation computes identity")):
                verified = worker.dispatch("finite-symmetry.validate", params)
            request = {"validation_ordinal": verified["validation_ordinal"]}
            for value in ("NaN", "nan", "Infinity", "-inf", "1e999", "0", "-1", "bad"):
                with self.subTest(value=value), patch.dict(os.environ, {
                        "AUTOTQFT_IDENTITY_WALL_SECONDS": value}), \
                        patch.object(IDENTITY, "compute_complete_scalar_braided_identity_kernel") as identity:
                    result = worker.dispatch("finite-symmetry.identify", request)
                    identity.assert_not_called()
                self.assertEqual(result["outcome"], "verifier_positive")
                self.assertEqual(result["identification"]["status"], "unresolved")
                saved = RECORD.reopen(Path(root) / result["retained_root"] / RECORD.FILE)
                self.assertEqual(saved.outcome, "PROVED")
                self.assertIsNone(result["identity_wall_budget_seconds"])
                json.dumps(worker.ledger, allow_nan=False)
            # A repaired optional setting can identify the same candidate;
            # earlier independently proved products remain available.
            with patch.dict(os.environ, {"AUTOTQFT_IDENTITY_WALL_SECONDS": "100"}):
                repaired = worker.dispatch("finite-symmetry.identify", request)
            self.assertEqual(repaired["outcome"], "verifier_positive_identity_terminal")
            self.assertEqual(repaired["identity_wall_budget_seconds"], 100.0)
            self.assertEqual(len(worker.ledger["validations"]), 1)
            self.assertEqual(repaired["retained_root"], verified["retained_root"])
            worker.checkpoint()
            self.assertEqual(json.loads((Path(root) / "worker/ledger.json").read_bytes())["validations"],
                             worker.ledger["validations"])

    def test_validation_consumes_only_this_attempts_writer_result(self):
        from autotqft.identity import complete_scalar as IDENTITY

        with tempfile.TemporaryDirectory() as root:
            worker = WORKER.Worker(root, "finite-symmetry")
            proposal, = worker.dispatch("finite-symmetry.propose", {"slots": 1})["candidates"]
            request = {"candidate_record_id": proposal["candidate_record_id"]}
            with patch.object(RECORD, "retain", wraps=RECORD.retain) as write, \
                    patch.object(RECORD, "reopen", side_effect=AssertionError("writer reopened its checked proof")):
                first = worker.dispatch("finite-symmetry.validate", request)
                self.assertTrue(first["verification_proved"])
                write.assert_called_once()

            existing = worker.run_root / "verification/0002"
            existing.mkdir()
            with patch.object(RECORD, "reopen") as read:
                refused = worker.dispatch("finite-symmetry.validate", request)
                read.assert_not_called()
            self.assertEqual((refused["outcome"], refused["stage_reached"]), ("unresolved", "retention"))
            self.assertFalse(refused["verification_proved"])
            self.assertIsNone(refused["complete_verification_root"])

            persist = RECORD.retain
            def fail_after_write(execution, target):
                persist(execution, target)
                raise OSError("writer did not return successfully")
            with patch.object(RECORD, "retain", side_effect=fail_after_write):
                failed = worker.dispatch("finite-symmetry.validate", request)
            self.assertEqual((failed["outcome"], failed["stage_reached"]), ("unresolved", "retention"))
            self.assertFalse(failed["verification_proved"])
            self.assertIsNone(failed["complete_verification_root"])
            self.assertEqual(RECORD.reopen(
                worker.run_root / "verification/0003" / RECORD.FILE).outcome, "PROVED")

            verified = worker.dispatch("finite-symmetry.validate", request)
            with patch.object(IDENTITY, "compute_complete_scalar_braided_identity_kernel",
                              side_effect=KeyboardInterrupt()), self.assertRaises(KeyboardInterrupt):
                worker.dispatch("finite-symmetry.identify", {"validation_ordinal": verified["validation_ordinal"]})
            interrupted = worker.ledger["validations"][-1]
            self.assertTrue(interrupted["verification_proved"])
            self.assertEqual(interrupted["complete_verification_root"], "verification/0004")
            self.assertEqual(interrupted["outcome"], "verifier_positive")
            self.assertEqual(interrupted["identification"]["status"], "unresolved")
            self.assertEqual(interrupted["retained_root"], "verification/0004")
            self.assertEqual(interrupted["retained_root_reference"], interrupted["verification_record_id"])

    def test_bound_verification_outcomes_reach_accounting_without_exceptions(self):
        from autotqft.search.candidate import ParameterRejected

        for outcome, expected in (("DISPROVED", "verifier_rejection"),
                                  ("INPUT_INVALID", "verifier_rejection"),
                                  ("UNSUPPORTED", "unsupported"),
                                  ("INPUT_INCOMPLETE", "unresolved"),
                                  ("UNRESOLVED", "unresolved")):
            with self.subTest(outcome=outcome), tempfile.TemporaryDirectory() as root:
                worker = WORKER.Worker(root, "finite-symmetry")
                proposal, = worker.dispatch("finite-symmetry.propose", {"slots": 1})["candidates"]
                request = {"candidate_record_id": proposal["candidate_record_id"]}
                def controlled(raw, *, braided, **_options):
                    return RECORD.CategoryRecord.build(raw=raw, braided=braided,
                        checks=[dict(stage="intake",outcome="PROVED",detail="controlled intake"),
                                dict(stage="fusion",outcome=outcome,detail="typed accounting control")],
                        runtime={}, sources={})
                with patch.object(VERIFICATION, "verify_record", side_effect=controlled):
                    result = worker.dispatch("finite-symmetry.validate", request)
                self.assertEqual((result["outcome"], result["stage_reached"]), (expected, "verification"))
                self.assertEqual(result["verification_outcome"], outcome)
                self.assertIsNone(result["retained_root"])
                saved = RECORD.reopen(worker.run_root / result["complete_verification_root"] / RECORD.FILE)
                self.assertEqual(saved.outcome, outcome)

                # A misplaced constructor exception cannot impersonate that
                # verifier result or borrow the first attempt's proof.
                with patch.object(VERIFICATION, "verify_record", side_effect=ParameterRejected("DISPROVED")):
                    failed = worker.dispatch("finite-symmetry.validate", request)
                self.assertEqual((failed["outcome"], failed["stage_reached"]), ("unresolved", "verification"))
                self.assertIsNone(failed["verification_outcome"])

    def test_operation_failures_do_not_mint_verifier_outcomes(self):
        from autotqft.search.programs import validate as VALIDATE
        from autotqft.search.candidate import ParameterRejected
        from autotqft.evidence import finite_symmetry as BRIDGE
        for message in ("DISPROVED", "UNSUPPORTED", "candidate parameter", "publication reopen"):
            for error, expected in (
                    (ParameterRejected(message), "verifier_rejection"),
                    (ConstructionUnsupported(message), "unsupported"),
                    (RuntimeError(message), "unresolved"),
                    (ValueError(message), "unresolved"),
                    (type("ConstructionUnsupported", (ValueError,), {})(message), "unresolved")):
                with self.subTest(error=type(error).__name__, message=message):
                    outcome, reason = VALIDATE.classify(error)
                    self.assertEqual(outcome, expected)
                    self.assertNotIn("Traceback", reason)
            # Even a formerly receipt-carrying exception is not proof authority.
            error = BRIDGE.FiniteSymmetryVerifiedCategoryRejected(message)
            error.receipt_outcome = "DISPROVED"
            self.assertEqual(VALIDATE.classify(error)[0], "unresolved")

    def test_research_diagnostics_are_owned_not_selected_by_class_name(self):
        from autotqft.search.programs import validate as VALIDATE
        message = "selected proof has no complete NF premise"
        outcome, reason = VALIDATE.classify(VALIDATE.ResearchInputError(message))
        self.assertEqual(outcome, "unresolved")
        self.assertIn(message, reason)
        # Keep the constructor owner's diagnosis, not its foreign cause's text.
        unavailable = VALIDATE.EXECUTION.FiniteSymmetryCompletionUnavailable("constructor did not finish")
        unavailable.__cause__ = OSError("private command detail")
        self.assertEqual(VALIDATE.classify(unavailable), (
            "unresolved", "FiniteSymmetryCompletionUnavailable: constructor did not finish (OSError)"))
        # A foreign exception with a familiar name does not expose its message.
        foreign = type("MatrixPairEquivalenceRejected", (ValueError,), {})("private command detail")
        self.assertEqual(VALIDATE.classify(foreign), ("unresolved", "MatrixPairEquivalenceRejected"))
        with tempfile.TemporaryDirectory() as temporary:
            worker = WORKER.Worker(Path(temporary), "method-development")
            self.addCleanup(worker.close)
            reply = worker.dispatch("method-development.compare_matrix", {
                "presentation_ids": ["missing-first", "missing-second"],
                "categorical_profile": "fusion_category", "seconds": 1})
            self.assertEqual((reply["outcome"], reply["stage"]), ("unresolved", "parents"))
            self.assertIn("selected original complete proof", reply["reason"])

    def test_optional_construction_damage_preserves_structured_research_input(self):
        from autotqft.evidence import construction as CONSTRUCTION, exact_json as JSON
        from autotqft.search.programs import validate as VALIDATE
        from autotqft.realization import category_handoff
        with tempfile.TemporaryDirectory() as temporary:
            worker = WORKER.Worker(Path(temporary), "finite-symmetry")
            self.addCleanup(worker.close)
            proposed, = worker.dispatch("finite-symmetry.propose", {"slots": 1})["candidates"]
            checked = worker.dispatch("finite-symmetry.validate", {
                "candidate_record_id": proposed["candidate_record_id"]})
            self.assertEqual(checked["verification_outcome"], "PROVED", checked)
            worker.checkpoint()
            candidate, = worker.ledger["candidates"]
            validation, = worker.ledger["validations"]
            root = worker.run_root / checked["complete_verification_root"]
            original = (root / RECORD.FILE).read_bytes()
            path = root / CONSTRUCTION.FILE
            damaged = json.loads(path.read_bytes())
            damaged["subject"]["sha256"] = "0" * 64
            path.write_bytes(JSON.source_bytes(damaged))
            with patch.object(VERIFICATION, "verify_record", side_effect=AssertionError("input read reran proof")):
                proof = VALIDATE.read_validation_proof(worker.run_root, validation)
                inputs = VALIDATE.read_validation_input(candidate, validation, worker.run_root, proof)
                self.assertEqual(inputs["spec"], json.loads(proof["complete_spec_raw"]))
                selected = category_handoff.select_category(category_run=temporary, validation=1)
                self.assertIsNotNone(selected)
                # The occurrence must still bind its actual supplied source.
                changed = dict(validation, parameter_reference={})
                with self.assertRaisesRegex(ValueError, "recorded parameter source"):
                    VALIDATE.read_validation_input(candidate, changed, worker.run_root, proof)
            self.assertEqual((root / RECORD.FILE).read_bytes(), original)

    def test_validation_cause_depth_preserves_nonresults_and_stage(self):
        from autotqft.search.programs import validate as VALIDATE
        from autotqft.search.candidate import ParameterRejected
        from autotqft.evidence import finite_symmetry as BRIDGE

        def wrapped(error, link="__cause__"):
            for _ in range(16):
                outer = ValueError("intermediate adapter")
                setattr(outer, link, error)
                error = outer
            return error

        for link in ("__cause__", "__context__"):
            for failure, outcome in ((OSError("backend unavailable"), "unresolved"),
                                     (MemoryError("backend exhausted"), "unresolved"),
                                     (ConstructionUnsupported("outside construction domain"), "unsupported")):
                with self.subTest(link=link, failure=type(failure).__name__):
                    outer = ParameterRejected("outer parameter diagnostic")
                    setattr(outer, link, wrapped(failure, link))
                    self.assertEqual(VALIDATE.classify(outer)[0], outcome)
            self.assertEqual(VALIDATE.classify(wrapped(
                ParameterRejected("invalid parameter"), link))[0], "verifier_rejection")

        # A cycle ends by object identity, not by discarding a deep cause.
        domain = ConstructionUnsupported("unsupported construction")
        failure = ParameterRejected("outer parameter diagnostic")
        failure.__cause__ = wrapped(domain)
        domain.__cause__ = failure
        self.assertEqual(VALIDATE.classify(failure)[0], "unsupported")

        # Exercise the actual candidate/attempt/ledger consumer, not just the
        # classifier: an operational failure never produces a negative proof.
        owner = BRIDGE.FiniteSymmetryVerifiedCategoryRejected("completion unavailable")
        owner.stage_reached = "completion"
        owner.__cause__ = OSError("backend unavailable")
        with tempfile.TemporaryDirectory() as root:
            worker = WORKER.Worker(root, "finite-symmetry")
            proposal, = worker.dispatch("finite-symmetry.propose", {"slots": 1})["candidates"]
            with patch.object(EXECUTION, "resolve_parameter", side_effect=wrapped(owner)):
                result = worker.dispatch("finite-symmetry.validate", {
                    "candidate_record_id": proposal["candidate_record_id"]})
            self.assertEqual((result["outcome"], result["stage_reached"]), ("unresolved", "completion"))
            self.assertFalse(result["verification_proved"])
            self.assertIsNone(result["verification_outcome"])
            worker.checkpoint()
            saved = json.loads((Path(root) / "worker/ledger.json").read_bytes())
            self.assertEqual(saved["validations"], worker.ledger["validations"])
            self.assertEqual(saved["candidates"][0]["outcome"], "unresolved")

    def test_integer_conversion_limit_replies_and_preserves_next_request(self):
        import subprocess
        for limit in (640, 4300, 0):
            with self.subTest(limit=limit), tempfile.TemporaryDirectory() as root:
                digits = limit or 4300
                accepted, oversized = "1" * digits, "1" * (digits + 1)
                frames = (
                    '{"id":1,"method":"list_programs","params":{"n":' + accepted + '}}\n'
                    '{"id":2,"method":"list_programs","params":{"n":' + oversized + '}}\n'
                    '{"id":3,"method":"list_programs","params":{"nested":[-' + oversized + ']}}\n'
                    '{"id":4,"method":"list_programs","params":{}}\n'
                    '{"id":5,"method":"shutdown","params":{}}\n')
                env = {**os.environ, "AUTOTQFT_PROGRAM": "method-development",
                       "AUTOTQFT_RUN_ROOT": root, "PYTHONINTMAXSTRDIGITS": str(limit)}
                result = subprocess.run([sys.executable, "-B", "-m", "autotqft.dshworker"],
                                        input=frames, text=True, capture_output=True, env=env, timeout=15)
                self.assertEqual(result.returncode, 0, result.stderr)
                replies = [json.loads(line) for line in result.stdout.splitlines()]
                self.assertEqual([reply["id"] for reply in replies], [1, 2, 3, 4, 5])
                for index in (0, 3, 4):
                    self.assertIn("result", replies[index])
                if limit:
                    for index in (1, 2):
                        error = replies[index]["error"]["data"]
                        self.assertEqual(error["class"], "unsupported")
                        self.assertIn("no method was dispatched", error["reason"])
                else:
                    for index in (1, 2):
                        self.assertIn("result", replies[index])
                ledger = json.loads((Path(root) / "worker/ledger.json").read_text())
                self.assertEqual(len(ledger["errors"]), 2 if limit else 0)
                self.assertEqual(ledger["candidates"], [])
                self.assertEqual(ledger["validations"], [])

    def test_reader_survives_a_nonblocking_stdin_descriptor(self):
        """A backend child that flips the shared stdin to O_NONBLOCK must not end the session."""
        read_fd, write_fd = os.pipe()
        os.set_blocking(read_fd, False)
        frames = [
            {"jsonrpc": "2.0", "id": 1, "method": "list_programs", "params": {}},
            {"jsonrpc": "2.0", "id": 9, "method": "shutdown", "params": {}},
        ]

        def writer():
            import time
            time.sleep(0.2)
            for frame in frames:
                os.write(write_fd, (json.dumps(frame) + "\n").encode("utf-8"))
                time.sleep(0.2)
            os.close(write_fd)

        thread = threading.Thread(target=writer)
        thread.start()
        stdout = io.StringIO()
        previous = os.environ.get("AUTOTQFT_PROGRAM")
        os.environ["AUTOTQFT_PROGRAM"] = "finite-symmetry"
        try:
            with os.fdopen(read_fd, "r", encoding="utf-8") as stdin:
                WORKER.serve(stdin, stdout)
        finally:
            thread.join()
            if previous is None:
                os.environ.pop("AUTOTQFT_PROGRAM", None)
            else:
                os.environ["AUTOTQFT_PROGRAM"] = previous
        replies = {f["id"]: f for f in (json.loads(l) for l in stdout.getvalue().splitlines())}
        self.assertIn(1, replies)
        self.assertEqual(replies[9]["result"], {"ok": True})

    def test_run_manifest_contract_is_enforced_by_the_worker(self):
        example = Path(__file__).resolve().parents[2] / "integrations" / "dsh" / "contracts" / "examples" / "v4_s1_fake_provider.autotqft-dsh-run.json"
        manifest = json.loads(example.read_text(encoding="utf-8"))
        worker = WORKER.Worker("", "finite-symmetry")
        verdict = worker.dispatch("validate_run_manifest", {"manifest": manifest})
        self.assertEqual((verdict["conforms"], verdict["errors"]), (True, []))
        saved = json.loads(json.dumps(manifest))
        saved["body"]["validation_requests"][0]["complete_verification_root"] = "verification/0001"
        self.assertTrue(worker.dispatch("validate_run_manifest", {"manifest": saved})["conforms"])
        saved["body"]["validation_requests"][0]["complete_verification_root"] = "../old-proof"
        self.assertFalse(worker.dispatch("validate_run_manifest", {"manifest": saved})["conforms"])
        broken = json.loads(json.dumps(manifest))
        broken["body"]["terminal"]["state"] = "weird"
        del broken["body"]["session"]["canary_denied"]
        broken["body"]["validation_requests"][0]["stage"] = "guessing"
        verdict = worker.dispatch("validate_run_manifest", {"manifest": broken})
        self.assertFalse(verdict["conforms"])
        self.assertEqual(len(verdict["errors"]), 3)
        self.assertTrue(any("canary_denied" in e for e in verdict["errors"]))
        with self.assertRaises(WORKER.WorkerRefused):
            worker.dispatch("validate_run_manifest", {"manifest": "no"})

    def test_program_manifests_are_validated_against_the_contract_at_load(self):
        from autotqft.search import programs as PROGRAMS
        for program in PROGRAMS.registry().values():
            self.assertEqual(PROGRAMS.contract_errors(program.manifest, PROGRAMS.PROGRAM_SCHEMA), [])
        with tempfile.TemporaryDirectory() as root:
            bad = Path(root) / "bad"
            bad.mkdir()
            manifest = dict(PROGRAMS.registry()["finite-symmetry"].manifest)
            manifest["heavy"] = "no"
            (bad / "program.json").write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaises(ValueError) as caught:
                PROGRAMS.Program(bad)
            self.assertIn("does not satisfy autotqft-program@v1", str(caught.exception))

    def test_closed_calibration_is_not_a_current_program_verb(self):
        worker = WORKER.Worker("", "finite-symmetry")
        self.assertNotIn("task", [row["name"] for row in worker.registry[
            "finite-symmetry"].advertise()["verbs"]])
        with self.assertRaises(WORKER.WorkerRefused):
            worker.dispatch("finite-symmetry.task", {})



if __name__ == "__main__":
    unittest.main()
