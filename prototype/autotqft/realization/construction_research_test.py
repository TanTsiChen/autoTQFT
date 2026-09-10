"""Exact-version feedback and fresh-session reuse; fixtures carry no science authority."""

from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

from autotqft.dshworker import Worker, WorkerRefused
from autotqft.realization.construction_research import prepare_construction_task
from autotqft.realization.lattice_task import binding, freeze_task, json_text, read_task


class ConstructionResearchTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="autotqft-construction-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.task = self.base("initial")
        self.worker = Worker(self.root / "first", "lattice-proposal", self.task)

    def base(self, name, target="transport fixture, not a verified category"):
        path = self.root / (name + "-input")
        freeze_task(path, role="lattice_proposer", files={
            "category.json": ("category", json_text({"fixture": target}).encode()),
            "brief.md": ("brief", b"A transport test, not a scientific study.\n")})
        return path

    def record(self, worker, **changes):
        worker.dispatch("lattice-proposal.write", {"name": "principle.md", "text": "An explicitly scoped conjecture.\n"})
        params = {"title": "A transport-only construction principle", "note": "principle.md",
                  "claims": [{"id": "c1", "statement": "Fixture statement", "assumptions": ["Fixture domain"], "scope": "No physics claim"}],
                  "decision": "propose", "reason": "Retain a hypothesis for later review.",
                  "sources": ["inputs/brief.md"], "feedback": []}
        params.update(changes)
        result = worker.dispatch("lattice-proposal.principle", params)
        worker.checkpoint()
        return result

    def check(self, record, **changes):
        subject = self.worker.lattice_session.resources[record["resource"]]
        report = {"subject": {"principle_binding": binding(subject)}, "phase_assessment": "not_assessed",
                  "checker": {"name": "scripted transport fixture, not independent evidence",
                              "source_binding": binding(b"transport fixture")},
                  "checks": [{"id": "c1", "area": "mechanism", "status": "failed", "claim": "Fixture statement",
                              "scope": "Transport only", "findings": "Injected counterexample for boundary testing."}]}
        report.update(changes)
        path = self.root / "check.json"
        path.write_text(json_text(report))
        return path

    def handoff(self, record, checks=(), run="first", name="next"):
        output = self.root / (name + "-task")
        prepare_construction_task(output, base_task=self.base(name), research_run=self.root / run,
                                  principle=record["resource"], checks=checks)
        return output

    def test_three_sessions_preserve_old_bytes_feedback_and_new_target(self):
        initial = self.record(self.worker)
        original = dict(self.worker.lattice_session.resources)
        second = Worker(self.root / "second", "lattice-proposal", self.handoff(initial, [self.check(initial)]))
        parent = second.dispatch("lattice-proposal.recall", {})["matches"][0]
        revised = self.record(second, predecessor=parent["resource"], decision="revise",
                              reason="Restrict the failed hypothesis to a narrower domain.",
                              feedback=[{"resource": parent["required_feedback"][0], "response": "Retain the failure; amend the scope."}])
        self.assertEqual(revised["predecessor"]["sha256"], binding(original[initial["resource"]])["sha256"])
        self.assertEqual(revised["scientific_assessment"], "not_independently_established")
        next_task = self.root / "reuse-task"
        prepare_construction_task(next_task, base_task=self.base("reuse", target="a different transport target"),
                                  research_run=self.root / "second", principle=revised["resource"])
        third = Worker(self.root / "third", "lattice-proposal", next_task)
        imported = third.dispatch("lattice-proposal.recall", {})["matches"][0]
        self.assertEqual(imported["decision"], "revise")
        reused = self.record(third, decision="reuse", predecessor=imported["resource"],
                             reason="The new instance needs its own applicability analysis.")
        self.assertEqual(reused["phase_assessment"], "not_assessed")
        self.assertEqual(self.worker.lattice_session.resources, original)
        for name, raw in original.items():
            self.assertEqual((self.root / "first/lattice" / name).read_bytes(), raw)
        # Old checks remain research context; they cannot check a new version.
        kinds = [e["kind"] for e in third.lattice_session.manifest["files"]]
        self.assertNotIn("construction_check", kinds)
        self.assertEqual(third.lattice_session.ledger["revisions"], [])
        with self.assertRaises(WorkerRefused):
            third.dispatch("numerical-study.describe", {})

    def test_required_feedback_cannot_be_omitted_or_self_authored(self):
        initial = self.record(self.worker)
        second = Worker(self.root / "second", "lattice-proposal", self.handoff(initial, [self.check(initial)]))
        parent = second.lattice_session.principles[0]
        with self.assertRaisesRegex(WorkerRefused, "every required"):
            self.record(second, predecessor=parent["resource"], decision="retain")
        with self.assertRaises(WorkerRefused):
            self.record(second, predecessor=parent["resource"], decision="retain", feedback=[
                {"resource": parent["required_feedback"][0], "response": "Read the supplied outcome."},
                {"resource": "drafts/principle.md", "response": "Invented positive"}])
        self.assertEqual(second.lattice_session.ledger["research"], [])

    def test_stale_check_cannot_be_used_for_a_new_version(self):
        initial = self.record(self.worker)
        second = Worker(self.root / "second", "lattice-proposal", self.handoff(initial, [self.check(initial)]))
        parent = second.lattice_session.principles[0]
        feedback = [{"resource": parent["required_feedback"][0], "response": "Withdraw this argument; no phase refutation."}]
        revised = self.record(second, predecessor=parent["resource"], decision="withdraw", feedback=feedback)
        with self.assertRaisesRegex(WorkerRefused, "exact subject"):
            self.record(second, predecessor=revised["resource"], decision="retain", feedback=feedback)

    def test_wrong_subject_and_phase_verdict_are_refused_before_handoff(self):
        initial = self.record(self.worker)
        for i, changed in enumerate(({"subject": {"principle_binding": binding(b"other version")}},
                                     {"phase_assessment": "realizes_target"})):
            with self.subTest(changed=changed), self.assertRaisesRegex(ValueError, "exact subject"):
                self.handoff(initial, [self.check(initial, **changed)], name="bad%d" % i)

    def test_changed_dependency_is_not_hidden_by_the_top_record(self):
        initial = self.record(self.worker)
        path = self.root / "first/lattice" / initial["files"][0]["resource"]
        path.write_text("Replaced derivation after recording.")
        with self.assertRaisesRegex(ValueError, "Changed research artifact"):
            self.handoff(initial)

    def test_changed_import_and_missing_predecessor_are_refused(self):
        initial = self.record(self.worker)
        task = self.handoff(initial)
        index = json.loads((task / "construction-history.json").read_text())
        path = task / index["principle"]["resource"].removeprefix("inputs/")
        path.write_text("{}")
        with self.assertRaisesRegex(ValueError, "bytes changed"):
            Worker(self.root / "bad", "lattice-proposal", task)
        with self.assertRaises(WorkerRefused):
            self.record(self.worker, decision="revise")
        with self.assertRaises(WorkerRefused):
            self.record(self.worker, decision="revise", predecessor="inputs/brief.md")

    def test_duplicate_claims_and_source_drafts_are_refused(self):
        claim = {"id": "same", "statement": "x", "assumptions": [], "scope": "fixture"}
        with self.assertRaisesRegex(WorkerRefused, "distinct"):
            self.record(self.worker, claims=[claim, deepcopy(claim)])
        with self.assertRaises(WorkerRefused):
            self.record(self.worker, sources=["drafts/principle.md"])

    def test_import_cannot_hide_a_check_or_offer_a_checkless_duplicate(self):
        initial = self.record(self.worker)
        task = self.handoff(initial, [self.check(initial)])
        manifest, inputs, _ = read_task(task)
        for mutation in ("omit", "duplicate"):
            files = {e["name"]: (e["kind"], inputs[e["name"]]) for e in manifest["files"]}
            index = json.loads(inputs["construction-history.json"])
            index["required_feedback"] = []
            name = "construction-history.json" if mutation == "omit" else "duplicate.json"
            files[name] = ("construction_history", json_text(index).encode())
            output = self.root / mutation
            freeze_task(output, role="lattice_proposer", files=files)
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                Worker(self.root / (mutation + "-run"), "lattice-proposal", output)

    def test_multiple_selections_keep_checks_search_and_reuse_separate(self):
        first = self.record(self.worker, title="Isolated mediator elimination",
                            claims=[{"id": "c1", "statement": "Eliminate a mediator",
                                     "assumptions": ["Large separation"], "scope": "Isolated cluster"}])
        first_task = self.handoff(first, [self.check(first)])
        original = {p.name: p.read_bytes() for p in first_task.iterdir()}
        second = self.record(self.worker, title="Closed strings",
                             claims=[{"id": "c2", "statement": "Disjoint support",
                                      "assumptions": [], "scope": "Finite operators only"}])
        combined = self.root / "combined"
        prepare_construction_task(combined, base_task=first_task, research_run=self.root / "first",
                                  principle=second["resource"], checks=[self.check(second)])
        worker = Worker(self.root / "combined-run", "lattice-proposal", combined)
        for name, raw in original.items():
            if name != "inputs.json":
                self.assertEqual((combined / name).read_bytes(), raw)
        catalogue = worker.dispatch("lattice-proposal.recall", {"count": 1})
        self.assertEqual((catalogue["total_principles"], catalogue["total_matches"], catalogue["next_offset"]), (2, 2, 1))
        tail = worker.dispatch("lattice-proposal.recall", {"offset": 1, "count": 1})
        self.assertIsNone(tail["next_offset"])
        self.assertEqual(tail["matches"][0]["title"], "Closed strings")
        found = worker.dispatch("lattice-proposal.recall", {"query": "MEDIATOR counterexample"})
        self.assertEqual(found["total_matches"], 1)
        parent = found["matches"][0]
        read = worker.dispatch("lattice-proposal.read", {"resource": parent["resource"], "characters": 40})
        view = read["construction_principle"]
        self.assertEqual(view["sha256"], parent["sha256"])
        for dependency in view["dependencies"]:
            self.assertEqual(binding(worker.lattice_session.resources[dependency["resource"]])["sha256"],
                             dependency["sha256"])
        tail_read = worker.dispatch("lattice-proposal.read", {"resource": parent["resource"], "offset": read["next_offset"]})
        self.assertNotIn("construction_principle", tail_read)
        check = parent["required_feedback"][0]
        self.assertIn(check, [r["resource"] for r in parent["matched_resources"]])
        self.assertEqual(json.loads(worker.lattice_session.resources[check])["checks"][0]["status"], "failed")
        with self.assertRaisesRegex(WorkerRefused, "every required"):
            self.record(worker, predecessor=parent["resource"], decision="reuse")
        reused = self.record(worker, predecessor=parent["resource"], decision="reuse",
                             sources=[tail["matches"][0]["resource"]], feedback=[
                                 {"resource": check, "response": "The counterexample restricts applicability."}])
        self.assertEqual(reused["predecessor"]["sha256"], parent["sha256"])
        self.assertEqual(reused["sources"][0]["sha256"], tail["matches"][0]["sha256"])
        self.assertEqual(worker.lattice_session.ledger["revisions"], [])
        self.assertEqual({p.name: p.read_bytes() for p in first_task.iterdir()}, original)
        with self.assertRaises(WorkerRefused):
            worker.dispatch("numerical-study.describe", {})

    def test_appending_cannot_duplicate_a_checked_version_or_hide_corruption(self):
        first = self.record(self.worker)
        task = self.handoff(first, [self.check(first)])
        output = self.root / "duplicate-append"
        with self.assertRaisesRegex(ValueError, "once with all required"):
            prepare_construction_task(output, base_task=task, research_run=self.root / "first",
                                      principle=first["resource"])
        self.assertFalse(output.exists())
        (task / "construction-check-0001.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "bytes changed"):
            prepare_construction_task(output, base_task=task, research_run=self.root / "first",
                                      principle=first["resource"])

    def test_recall_keeps_withdrawals_and_does_not_search_unrelated_context(self):
        initial = self.record(self.worker, title="A questioned construction")
        withdrawal = self.record(self.worker, predecessor=initial["resource"], decision="withdraw",
                                 reason="Counterexample invalidates the unrestricted claim.")
        result = self.worker.dispatch("lattice-proposal.recall", {"query": "INVALIDATES"})
        self.assertEqual([p["resource"] for p in result["matches"]], [withdrawal["resource"]])
        self.assertEqual(result["matches"][0]["decision"], "withdraw")
        # This term occurs only in the input category, not in retained claims or notes.
        empty = self.worker.dispatch("lattice-proposal.recall", {"query": "verified category"})
        self.assertEqual(empty["total_matches"], 0)
        for params in ({"offset": 3}, {"count": 21}, {"count": 0}):
            with self.subTest(params=params), self.assertRaises(WorkerRefused):
                self.worker.dispatch("lattice-proposal.recall", params)

    def test_resource_catalogue_pages_preserve_every_identifier_in_order(self):
        self.record(self.worker)
        resources = list(self.worker.lattice_session.resources)
        found, offset = [], 0
        while offset is not None:
            page = self.worker.dispatch("lattice-proposal.describe", {"offset": offset, "count": 2})
            self.assertEqual(page["total_resources"], len(resources))
            self.assertEqual(page["construction_research"]["total_principles"], 1)
            found.extend(item["resource"] for item in page["resources"])
            offset = page["next_offset"]
        self.assertEqual(found, resources)
        end = self.worker.dispatch("lattice-proposal.describe", {"offset": len(resources)})
        self.assertEqual(end["resources"], [])
        self.assertIsNone(end["next_offset"])
        for params in ({"offset": len(resources) + 1}, {"count": 51}, {"count": 0}):
            with self.subTest(params=params), self.assertRaises(WorkerRefused):
                self.worker.dispatch("lattice-proposal.describe", params)

    def test_original_pdf_and_extracted_text_survive_research_reuse(self):
        raw = b"%PDF-1.7\n\xff\x00 transport fixture, not a parsed or fetched paper"
        material = self.worker.lattice_session.record_research("literature_fetch",
            {"status": "transport_fixture_not_fetched"}, {"article.pdf": raw, "text.txt": b"Extracted text fixture."})
        initial = self.record(self.worker, sources=[ref["resource"] for ref in material["files"]])
        task = self.handoff(initial)
        second = Worker(self.root / "second", "lattice-proposal", task)
        pdf = next(d["resource"] for d in second.lattice_session.principles[0]["dependencies"]
                   if d["original_resource"].endswith(".pdf"))
        self.assertEqual(second.lattice_session.resources[pdf], raw)
        with self.assertRaisesRegex(WorkerRefused, "extracted text"):
            second.dispatch("lattice-proposal.read", {"resource": pdf})
        with self.assertRaises(ValueError):
            freeze_task(self.root / "binary-check", role="lattice_proposer",
                        files={"check.pdf": ("construction_check", raw)})
        with self.assertRaises(WorkerRefused):
            second.dispatch("lattice-proposal.write", {"name": "invented.pdf", "text": "not an original source"})


if __name__ == "__main__":
    unittest.main()
