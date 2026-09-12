"""Prepared context, immutable tool reuse and separately checked finite claims."""

from copy import deepcopy
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from autotqft.dshworker import Worker, WorkerRefused
from autotqft.backends.symbolic import read_scalar
from autotqft.realization import symbolic_program as program
from autotqft.realization.lattice_task import binding
from autotqft.realization.symbolic_input_test import dimer
from autotqft.search.programs import PROGRAM_SCHEMA, Program, contract_errors


class SymbolicProgramTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="autotqft-symbolic-session-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.worker = self.new_worker("first")

    def new_worker(self, name, **options):
        task = self.root / (name + "-task")
        program.prepare_task(task, dimer(), {"g": "real"}, **options)
        return Worker(self.root / name, "symbolic-study", symbolic_task=task)

    def call(self, verb, worker=None, **params):
        return (worker or self.worker).dispatch("symbolic-study." + verb, params)

    def draft(self, name, text, worker=None):
        self.call("write", worker=worker, name=name, text=text)

    def fake_execution(self, code, inputs, outputs, **kwargs):
        # Control transport only; no fake mathematical result enters a check.
        files = {"main.jl": code, **inputs, "stdout.txt": b"", "stderr.txt": b""}
        project = Path(os.environ["JULIA_VERIFY_PROJECT"])
        files.update({n: (project / n).read_bytes() for n in ("Project.toml", "Manifest.toml")})
        files.update({"output-" + name: b"{}" for name in outputs})
        return {"status": "completed"}, files

    def retain(self, text="research_tool(payload) = payload[\"input\"]", worker=None, **options):
        self.draft("tool.txt", text, worker)
        self.draft("tests.txt", 'using Test\n@test research_tool(research_input) == research_input["input"]\n', worker)
        return self.call("retain_tool", worker=worker, code="tool.txt", tests="tests.txt",
                         description="A transport control, not a scientific checker.", input_schema={"type": "object"},
                         test_input={"g": 2}, **options)

    def test_context_role_and_complete_paging(self):
        described = self.call("describe")
        self.assertEqual(described["context_mode"], "physical-only")
        self.assertEqual([p["name"] for p in self.worker.hello({})["programs"]], ["symbolic-study"])
        for method in ("finite-symmetry.propose", "lattice-proposal.read", "numerical-study.describe"):
            with self.assertRaises(WorkerRefused):
                self.worker.dispatch(method, {})
        with self.assertRaises(ValueError):
            self.new_worker("bad", target_context="TARGET_CONTEXT_SENTINEL")
        aware = self.new_worker("aware", mode="target-aware", target_context="TARGET_CONTEXT_SENTINEL")
        self.assertIn("TARGET_CONTEXT_SENTINEL", self.call("read", worker=aware, resource="inputs/target-context.md")["text"])
        self.assertNotIn(b"TARGET_CONTEXT_SENTINEL", b"".join(self.worker.symbolic_session.resources.values()))
        self.assertEqual(self.worker.symbolic_session.subject["domain"]["parameters"], {"p0": "real"})
        key = "inputs/SymbolicOperators.txt"
        parts, offset = [], 0
        while offset is not None:
            page = self.call("read", resource=key, offset=offset)
            parts.append(page["text"])
            offset = page["next_offset"]
        self.assertEqual("".join(parts).encode(), self.worker.symbolic_session.resources[key])

    def test_query_cannot_replace_physics_or_assumptions(self):
        for schema in ({"$ref": "https://example.invalid/schema"},
                       {"properties": {"value": {"$dynamicRef": "file:///unavailable"}}}):
            with self.assertRaisesRegex(ValueError, "reference resolution"):
                program.tool_validator(schema)
        with self.assertRaises(WorkerRefused):
            self.call("calculate", code="unused.txt", input={}, outputs=[], dependencies={"bad.txt": 4})
        for query in ({"operation": "check", "operators": {"H": 0}},
                      {"operation": "check", "domain": {}}, {"operation": "check", "problem": {}}):
            with self.assertRaises(ValueError):
                program.build_request(self.worker.symbolic_session, query)
        query = {"operation": "check", "specialization": {"p0": 1}, "relations": [{"left": "H", "right": "H"}]}
        request = program.build_request(self.worker.symbolic_session, query)
        self.assertEqual(request["domain"]["parameters"], {"p0": "real"})
        self.assertNotIn("specialization", self.worker.symbolic_session.subject["domain"])
        for field in ("domain", "problem"):
            changed_task = self.root / ("changed-"+field)
            shutil.copytree(self.root / "first-task", changed_task)
            changed = changed_task / "subject.json"
            subject = json.loads(changed.read_text())
            if field == "domain":
                subject[field]["parameters"]["p0"] = "complex"
            else:
                subject[field]["operators"]["H"] = 0
            changed.write_text(json.dumps(subject))
            with self.subTest(changed=field), self.assertRaises(ValueError):
                Worker(self.root / ("tampered-"+field), "symbolic-study", symbolic_task=changed_task)

    def test_versions_reopen_without_execution_and_reject_tampering(self):
        with patch.object(program, "isolated_julia", side_effect=self.fake_execution) as executor:
            first = self.retain()
            self.retain('research_tool(payload) = Dict("version"=>2)')
            self.worker.checkpoint()
            with patch.object(program.symbolic, "evaluate", side_effect=AssertionError("Reading must not check")):
                program.reopen_run(self.root / "first")
                imported = self.new_worker("imported", imports=[(self.root / "first", first["resource"])])
            key = imported.symbolic_session.spec["tools"][0]["resource"]
            self.call("run_tool", worker=imported, tool=key, input={"g": 1})
            self.assertEqual(executor.call_args.args[1]["tool.jl"], b'research_tool(payload) = payload["input"]')
            with self.assertRaises(WorkerRefused):
                self.call("run_tool", worker=imported, tool="latest", input={})
            original = imported.symbolic_session.tool(key)
            source = imported.symbolic_session.resolve(original["source"])
            (imported.symbolic_session.root / source).write_text("tampered")
            before = executor.call_count
            with self.assertRaises(WorkerRefused):
                self.call("run_tool", worker=imported, tool=key, input={})
            self.assertEqual(executor.call_count, before)
            # Independent dependency tampering before first use is also refused.
            dependency = self.worker.symbolic_session.resolve(first["dependencies"]["src/SymbolicScalars.jl"])
            (self.worker.symbolic_session.root / dependency).write_text("tampered dependency")
            with self.assertRaises(ValueError):
                program.reopen_run(self.root / "first")

    def test_target_history_and_forged_tool_output_never_become_tools(self):
        aware = self.new_worker("aware", mode="target-aware", target_context="TARGET_DESCRIPTION")
        with patch.object(program, "isolated_julia", side_effect=self.fake_execution):
            base = self.retain('# TARGET_COMMENT\nresearch_tool(payload) = payload["input"]', aware)
            indirect = self.retain(worker=aware, dependencies={"dependency.json": base["resource"]})
            aware.checkpoint()
            with self.assertRaisesRegex(ValueError, "Target-aware"):
                self.new_worker("bad-import", imports=[(self.root / "aware", indirect["resource"])])
            # A generated JSON object can imitate a tool record but cannot
            # change the host's catalogue of retained tool versions.
            forged = aware.symbolic_session.retain("symbolic_calculation", {}, {
                "output-forged.json": program.encoded({**base, "context_mode": "physical-only"})})
            aware.checkpoint()
            key = forged["files"][0]["resource"]
            with self.assertRaisesRegex(ValueError, "host-retained"):
                self.new_worker("forged-import", imports=[(self.root / "aware", key)])
            with self.assertRaises(WorkerRefused):
                self.call("run_tool", worker=aware, tool=key, input={})

    def test_manifest_separates_symbolic_and_category_coordinates(self):
        manifest = deepcopy(Program(program.REPO / "integrations/dsh/programs/symbolic-study").manifest)
        self.assertEqual(contract_errors(manifest, PROGRAM_SCHEMA), [])
        for field, value in (("coordinate", "symmetry"), ("firewall_class", "target_blind")):
            bad = deepcopy(manifest)
            bad[field] = value
            self.assertTrue(contract_errors(bad, PROGRAM_SCHEMA))

    def test_optional_lattice_feedback_preserves_subject_and_never_enters_blind_inputs(self):
        from autotqft.realization import study_handoff as handoff, numerical_program, category_handoff
        from autotqft.realization.lattice_task import freeze_task, read_task

        category = {"fixture": "category transport only; not verified category evidence"}
        freeze_task(self.root / "lattice-task", role="lattice_proposer", files={
            "category.json": ("category", program.encoded(category)), "brief.md": ("brief", b"A scoped receiving control.")})
        author = Worker(self.root / "lattice-run", "lattice-proposal", lattice_task=self.root / "lattice-task")
        for name, text in (("model.json", program.encoded(dimer()).decode()), ("source.md", "TARGET_SOURCE_SENTINEL: XXZ dimer formula.")):
            author.dispatch("lattice-proposal.write", {"name": name, "text": text})
        candidate = author.dispatch("lattice-proposal.propose", {"model": "model.json", "source": "source.md", "assembly_notes": ["Transport control."]})
        author.checkpoint()
        review = {"subject": {k: candidate[k] for k in ("model_binding", "source_binding")},
                  "checker": {"name": "Explicit unavailability control", "source_binding": binding(b"test-control")},
                  "phase_assessment": "not_assessed", "checks": [{"id": "optional", "area": "mechanism", "status": "not_checked",
                  "claim": "Optional solvability question", "scope": "This finite model", "findings": "Unavailable independent mechanism check."}]}
        path = self.root / "review.json"; path.write_bytes(program.encoded(review))
        source = self.root / "lattice-run/lattice/revisions/r0001/model.json"
        options = dict(proposal_run=self.root / "lattice-run", revision="r0001", category_root=self.root / "category")
        policy = {"max_dimension": 64, "max_cells": 4, "max_runs": 2, "quality_tolerance": 1e-9}
        numerical_program.prepare_task(source, self.root / "blind-before", policy)
        aware = self.new_worker("aware-join", mode="target-aware", target_context="TARGET_CONTEXT_SENTINEL")
        def unavailable(code, inputs, outputs, **kwargs):
            return {"status": "unavailable", "reason": "Runtime absence control"}, {"main.jl": code, **inputs}
        with patch.object(program.symbolic, "isolated_julia", side_effect=unavailable):
            checked = self.call("check", worker=aware, query={"operation": "check", "relations": [{"left": "H", "right": 0}]})
        self.call("freeze", worker=aware, notes="TARGET_NOTES_SENTINEL: no result was established.", checks=[{
            "resource": checked["resource"], "request_binding": checked["request_binding"]}])
        aware.checkpoint()
        with patch.object(handoff, "export_category_input", return_value=category), \
                patch.object(category_handoff, "select_category", return_value=(category, self.root / "category")), \
                patch.object(program.symbolic, "evaluate", side_effect=AssertionError("No algebra during receiving")):
            resources = program.lattice_research_resources(self.root / "aware-join", **options)
            handoff.prepare_check_feedback_task(self.root / "lattice-feedback", checks=[path], resources=resources, **options)
            route = handoff.prepare_initial_task(self.root / "blind-after", policy=policy, checks=[path], **options)
        self.assertEqual(route["status"], "numerical_input_ready")
        manifest, files, _ = read_task(self.root / "lattice-feedback")
        self.assertIn(b"TARGET_CONTEXT_SENTINEL", b"".join(files.values()))
        self.assertIn(b"TARGET_NOTES_SENTINEL", b"".join(files.values()))
        self.assertEqual(sum(e["kind"] == "proposal_check" for e in manifest["files"]), 1)
        index = next(json.loads(raw) for name, raw in resources if name.endswith(".json"))
        self.assertEqual(index["subject"], review["subject"])
        self.assertEqual(len(index["checks"]), 1)
        for before in (self.root / "blind-before").iterdir():
            after = (self.root / "blind-after" / before.name).read_bytes()
            self.assertEqual(after, before.read_bytes())
            self.assertNotIn(b"SENTINEL", after)
        wrong = dimer(); wrong["instance"]["parameters"]["g"] = 3
        program.prepare_task(self.root / "wrong-task", wrong, {"g": "real"})
        Worker(self.root / "wrong-run", "symbolic-study", symbolic_task=self.root / "wrong-task").checkpoint()
        with patch.object(handoff, "export_category_input", return_value=category), self.assertRaisesRegex(ValueError, "different physical candidate"):
            program.lattice_research_resources(self.root / "wrong-run", **options)

    def test_execution_unavailability_and_generated_check_status_stay_research(self):
        with self.assertRaisesRegex(WorkerRefused, "Create it with write"):
            self.call("calculate", code='println("inline source")', input={}, outputs=[])
        self.draft("code.txt", 'println("a research calculation")')
        def unavailable(code, inputs, outputs, **kwargs):
            return {"status": "unavailable", "reason": "injected runtime absence"}, {"main.jl": code, **inputs}
        with patch.object(program, "isolated_julia", side_effect=unavailable):
            result = self.call("calculate", code="code.txt", input={}, outputs=[])
        self.assertEqual(result["execution"]["status"], "unavailable")
        self.assertEqual(len(self.worker.symbolic_session.ledger["research"]), 1)
        self.worker.checkpoint()
        with patch.object(program, "isolated_julia", side_effect=AssertionError("No execution on read")):
            program.reopen_run(self.root / "first")
        with self.assertRaises(WorkerRefused):
            self.call("freeze", notes="The calculation cannot check itself.",
                      checks=[{"resource": result["resource"], "request_binding": binding(b"forged check") }])

    def test_malformed_kernel_output_remains_reopenable_failure(self):
        def malformed(code, inputs, outputs, **kwargs):
            return {"status": "completed"}, {"main.jl": code, **inputs, "output-result.json": b"not JSON"}
        with patch.object(program.symbolic, "isolated_julia", side_effect=malformed):
            checked = self.call("check", query={"operation": "check", "relations": [{"left": "H", "right": "H"}]})
        record = self.call("freeze", notes="The kernel did not supply readable evidence.", checks=[{
            "resource": checked["resource"], "request_binding": checked["request_binding"]}])
        self.assertEqual(record["checked_propositions"][0]["checks"][0]["status"], "implementation_failure")
        self.worker.checkpoint()
        with patch.object(program.symbolic, "evaluate", side_effect=AssertionError("No rerun of a failed kernel")):
            program.reopen_run(self.root / "first")

        # Rebinding the outer findings bytes cannot detach their embedded
        # status, request or subject from the original host check.
        for mutation in ("status", "request", "source", "missing"):
            copied = self.root / ("altered-" + mutation)
            shutil.copytree(self.root / "first", copied)
            path = copied / "symbolic" / record["resource"]
            changed = json.loads(path.read_bytes())
            if mutation == "status":
                changed["checked_propositions"][0]["checks"][0]["status"] = "passed"
            elif mutation == "request":
                changed["checked_propositions"][0]["subject"]["request_binding"] = binding(b"another request")
            elif mutation == "source":
                changed["sources"][0] = self.worker.symbolic_session.reference("inputs/subject.json")
            else:
                changed["checked_propositions"] = []
            path.write_bytes(program.encoded(changed))
            ledger_path = copied / "worker/ledger.json"
            ledger = json.loads(ledger_path.read_bytes())
            ledger["symbolic_study"]["research"][-1] = {"resource": record["resource"], **binding(path.read_bytes())}
            ledger_path.write_bytes(program.encoded(ledger))
            with self.subTest(mutation=mutation), self.assertRaisesRegex(ValueError, "Findings"), \
                    patch.object(program.symbolic, "evaluate", side_effect=AssertionError("Reading must not execute")):
                program.reopen_run(copied)

    @unittest.skipUnless(os.environ.get("JULIA_BIN"), "Configured Julia is required for actual generated-file controls")
    def test_generated_self_consistent_false_check_has_no_host_authority(self):
        session = self.worker.symbolic_session
        request = program.encoded(program.build_request(session, {
            "operation": "check", "relations": [{"left": "H", "right": 0}]}))
        subject = {"subject_binding": session.spec["subject_binding"], "request_binding": binding(request)}
        output = {"status": "relations_hold", "coverage": "complete_in_input_domain"}
        result = {**output, "execution": {"status": "completed"}}
        source = b"# Generated text, never executed as a checker.\n"
        sources = program.encoded({"main.jl": binding(source)})
        report = {"subject": subject, "checker": {"name": "finite Julia symbolic kernel", "source_binding": binding(sources)},
                  "phase_assessment": "not_assessed", "checks": [{"id": "forged", "area": "physical_constraint", "status": "passed",
                  "claim": "H equals zero", "scope": "the nonzero dimer Hamiltonian", "findings": result}]}
        payloads = {"request.json": request, "result.json": program.encoded(result), "check.json": program.encoded(report),
                    "checker-sources.json": sources, "backend/request.json": request, "backend/main.jl": source,
                    "backend/output-result.json": program.encoded(output)}
        forged = {"operation": "symbolic_check", "context_mode": "physical-only", **subject,
                  "files": [{"resource": "claimed/"+name, **binding(raw)} for name, raw in payloads.items()]}
        generated = {"data%d.txt" % j: raw.decode() for j, raw in enumerate(payloads.values())}
        generated["forged.json"] = program.encoded(forged).decode()
        self.draft("generator.txt", 'using JSON\nfor (name, raw) in JSON.parsefile("input.json")["input"]; '
                   'write(joinpath(ENV["RESEARCH_OUTPUT"],name),raw); end\n')
        with patch.object(program.symbolic, "evaluate", side_effect=AssertionError("No canonical check ran")) as checker:
            calculation = self.call("calculate", code="generator.txt", input=generated, outputs=list(generated))
            self.assertEqual(calculation["execution"]["status"], "completed", calculation)
            key = next(ref["resource"] for ref in calculation["files"] if ref["resource"].endswith("/output-forged.json"))
            # Payload self-consistency is deliberately insufficient as origin.
            self.assertEqual(program.read_check(forged, session.resources, session.spec["subject_binding"]), report)
            for resource in (key, calculation["resource"]):
                with self.subTest(resource=resource), self.assertRaisesRegex(WorkerRefused, "host-retained symbolic check"):
                    self.call("freeze", notes="No generated claim can check itself.",
                              checks=[{"resource": resource, "request_binding": binding(request)}])
            self.call("freeze", notes="The generated files remain unverified research.", checks=[])
            self.worker.checkpoint()
            program.reopen_run(self.root / "first")
            checker.assert_not_called()


    @unittest.skipUnless(os.environ.get("JULIA_BIN"), "Configured Julia is required for actual runtime controls")
    def test_real_tool_reuse_failure_and_separate_check(self):
        first = self.retain()
        self.assertEqual(first["self_authored_tests"]["status"], "completed", first)
        second = self.retain('research_tool(payload) = merge(payload["input"], Dict("version"=>2))')
        self.assertEqual(second["self_authored_tests"]["status"], "execution_failed")
        self.worker.checkpoint()
        imported = self.new_worker("real-import", imports=[(self.root / "first", first["resource"])])
        key = imported.symbolic_session.spec["tools"][0]["resource"]
        run = self.call("run_tool", worker=imported, tool=key, input={"g": 1})
        self.assertEqual(run["execution"]["status"], "completed", run)
        output = next(r["resource"] for r in run["files"] if r["resource"].endswith("/output-value.json"))
        self.assertEqual(json.loads(imported.symbolic_session.read(output)), {"g": 1})
        # The agent supplies a conserved charge; the reviewed kernel checks it.
        subject = self.worker.symbolic_session.subject
        sites = subject["problem"]["sites"]
        self.assertEqual(len(sites), 2)
        # Prepared local matrices retain their neutral identifiers: identify Z
        # by its exact diagonal action rather than a model or operator name.
        local_spaces = subject["problem"]["spaces"]
        space = next(iter(local_spaces.values()))
        z = next(name for name, node in space["operators"].items()
                 if [[read_scalar(x) for x in row] for row in node] == [[1, 0], [0, -1]])
        charge = {"sum": [{"local": [site, z]} for site in range(2)]}
        query = {"operation": "check", "operators": {"Q": charge},
                 "relations": [{"left": {"commutator": ["Q", "H"]}, "right": 0}]}
        check = self.call("check", query=query)
        report = program.read_check(check, self.worker.symbolic_session.resources, self.worker.symbolic_session.spec["subject_binding"])
        self.assertEqual(report["checks"][0]["status"], "passed", report)
        selection = {"resource": check["resource"], "request_binding": check["request_binding"]}
        findings = self.call("freeze", notes="The checked request asserts conservation on its declared domain.", checks=[selection])
        self.assertEqual(findings["narrative_authority"], "unverified_research_notes")
        with self.assertRaises(WorkerRefused):
            self.call("freeze", notes="Revised assumption", checks=[{**selection, "request_binding": binding(b"changed") }])
        self.worker.checkpoint()
        with patch.object(program.symbolic, "evaluate", side_effect=AssertionError("No rechecking")), \
                patch.object(program, "isolated_julia", side_effect=AssertionError("No execution")):
            program.reopen_run(self.root / "first")
        result = next(r for r in check["files"] if r["resource"].endswith("/result.json"))
        (self.worker.symbolic_session.root / result["resource"]).write_text('{"status":"relations_hold"}')
        with self.assertRaises(ValueError):
            program.reopen_run(self.root / "first")


if __name__ == "__main__":
    unittest.main()
