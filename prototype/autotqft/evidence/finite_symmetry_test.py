"""Read authentic compact archives without retaining their retired producer."""

import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from autotqft.evidence import exact_json as CI, construction as CONSTRUCTION, files as FILES
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import scalar as SCALAR
from autotqft.evidence import finite_symmetry as RESULT
from autotqft.verification import closed_object as CLOSED, receipt as RECEIPT

FIXTURE = Path(__file__).resolve().parents[2] / "fixtures/original_category_archives.json"


def original_archive(name, destination):
    """Materialize recorded test bytes, never recompute a proof or old format."""
    files = json.loads(FIXTURE.read_bytes())[name]
    root = Path(destination)
    root.mkdir()
    for leaf, raw in files.items():
        FILES.write_bytes_new(root / leaf, raw.encode("utf-8"))
    return root


def _rejects(action, label, error=RESULT.FiniteSymmetryVerifiedCategoryRejected):
    try:
        action()
    except error:
        return
    raise AssertionError("original archive accepted " + label)


def _exercise_constructed_splitting_selection():
    """Recorded proof inputs, not today's optimization, govern reopening."""
    from autotqft.search import representation as REP
    reference = REFERENCE.build("subject", "spec@v3", b"{}")
    data = {"simple_modules": [{"label":"1","vector_space_dimension":1}],
            "fusion_basis": {"channels":[]}}
    resolved = {"spec":{"indexing":"multiplicity@v2"},
                "construction_data":{"construction":{"body":{"representation_data":data}}}}
    witness = CONSTRUCTION.splitting_basis(resolved["spec"], resolved["construction_data"]["construction"]["body"])
    assert witness == data
    body = {"subject":reference,"outcome":"PROVED","execution_trace":[{"evidence_artifacts":[]}]}
    # Mock only the already-qualified proof reader to isolate the exact join;
    # native positive/adverse tests qualify the scientific basis proof itself.
    with patch.object(CLOSED,"validate_proof",return_value={"receipt":{"body":body}}):
        RESULT._proved_proof(reference,b"",b"",constructed=resolved)
        raw = CI.canonical_bytes(witness)
        body["execution_trace"][0]["evidence_artifacts"] = [REFERENCE.build(
            "splitting-basis-sha256-"+hashlib.sha256(raw).hexdigest(),CLOSED.SPLITTING_BASIS_SCHEMA,raw)]
        RESULT._proved_proof(reference,b"",b"",constructed=resolved)
        wrong = copy.deepcopy(resolved)
        wrong["construction_data"]["construction"]["body"]["representation_data"]["fusion_basis"] = {}
        _rejects(lambda: RESULT._proved_proof(reference,b"",b"",constructed=wrong),"changed constructed basis")
        _rejects(lambda: RESULT._proved_proof(reference,b"",b""),"absent recorded basis")
        _rejects(lambda: RESULT._proved_proof(reference,b"",b"",constructed=resolved,splitting_basis={}),
                 "different explicit basis")
        # Projective coordinates use the existing untrusted splitting input,
        # never the ordinary representation/metric contract.
        projective = dict(witness,graded_associator={"unit":0,"multiplication_table":[[0]],
            "object_grades":{"1":[0]},"values":[[[{"rat":[1,1]}]]]})
        for constructor, group in ((REP.S3_TWISTED_DOUBLE, "S3"), (REP.A4_TWISTED_DOUBLE, "A4")):
            # Public routing only: constructor mathematics has separate native controls.
            with patch.object(REP.REP, "quantum_double", return_value=({"labels":["1"]},projective)) as build:
                construction = constructor.construct(constructor.build_parameter(cyclic_cocycle=1))["body"]
            build.assert_called_once_with(group=group, cyclic_cocycle=1, with_splitting_basis=True)
            assert construction["splitting_basis"] == projective and "representation_data" not in construction
            assert CONSTRUCTION.splitting_basis({"indexing":"scalar@v1"},construction) is None
        resolved["construction_data"]["construction"]["body"] = {"splitting_basis":projective}
        assert CONSTRUCTION.splitting_basis(resolved["spec"], resolved["construction_data"]["construction"]["body"]) == projective
        raw = CI.canonical_bytes(projective)
        body["execution_trace"][0]["evidence_artifacts"] = [REFERENCE.build(
            "splitting-basis-sha256-"+hashlib.sha256(raw).hexdigest(),CLOSED.SPLITTING_BASIS_SCHEMA,raw)]
        RESULT._proved_proof(reference,b"",b"",constructed=resolved)
        projective["graded_associator"]["values"][0][0][0] = {"rat":[-1,1]}
        _rejects(lambda: RESULT._proved_proof(reference,b"",b"",constructed=resolved),"changed recorded associator")


class OriginalArchiveTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="original-compact-reader-")
        self.addCleanup(self.temporary.cleanup)
        self.parent = Path(self.temporary.name)
        self.root = original_archive("pointed", self.parent/"original")

    def test_original_read_and_ordered_members_without_current_science(self):
        for name in ("pointed", "presented", "named-nf"):
            root = original_archive(name, self.parent/name)
            original = {p.name:p.read_bytes() for p in root.iterdir()}
            with patch.object(subprocess, "Popen", side_effect=AssertionError("reader ran algebra")), \
                    patch.object(SCALAR, "check_stages", side_effect=AssertionError("reader verified")), \
                    patch.object(SCALAR, "check", side_effect=AssertionError("reader verified")):
                summary = RESULT.reopen(root)
                view = RESULT.inspect_retained_result(root, summary)
                self.assertEqual(RESULT.inspect_retained_result(root), view)
                references = [*view["result"]["body"]["artifacts"].values(),
                              *view["construction_artifacts"]["references"].values(), view["result_reference"]]
                ordered = references[::-1] + references[:1]
                expected = [RESULT.read_retained_artifact(root, ref) for ref in ordered]
                with patch.object(RESULT, "_topology", wraps=RESULT._topology) as topology:
                    self.assertEqual(RESULT.read_retained_artifacts(root, iter(ordered)), expected)
                    self.assertEqual(topology.call_count, 1)
                self.assertEqual(RESULT.read_retained_artifacts(root, []), [])
                for prior in ({}, dict(summary, result_id="different")):
                    _rejects(lambda: RESULT.inspect_retained_result(root, prior), "changed prior summary")
                for reference in references:
                    for field, value in (("byte_count", 0), ("artifact_schema", "wrong"),
                                         ("artifact_id", "not-a-member"), ("media_type", "text/plain")):
                        _rejects(lambda: RESULT.read_retained_artifact(root, dict(reference, **{field:value})),
                                 "changed member " + field)
                if name == "named-nf":
                    self.assertEqual(view["parameter_reference"]["artifact_id"], "recorded-parameter-address")
            self.assertEqual(original, {p.name:p.read_bytes() for p in root.iterdir()})

    def test_cold_consumer_needs_no_current_constructor_or_verifier(self):
        program = """
import sys, subprocess
for name in ("autotqft.search.execution", "autotqft.completion.scalar", "autotqft.dshworker",
             "autotqft.completion.representations", "autotqft.completion.pointed",
             "autotqft.verification.category", "autotqft.verification.local_batch",
             "autotqft.backends.category_execution"):
    sys.modules[name] = None
def refuse(*args, **kwargs):
    raise AssertionError("original reader launched algebra")
subprocess.Popen = refuse
from autotqft.realization.category_input import export_category_input
from autotqft.evidence.exact_json import source_bytes
sys.stdout.buffer.write(source_bytes(export_category_input(sys.argv[1])))
"""
        from autotqft.realization.category_input import export_category_input
        for name in ("pointed", "presented", "named-nf"):
            root = original_archive(name, self.parent/name)
            result = subprocess.run([sys.executable, "-B", "-c", program, str(root)], capture_output=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr.decode())
            self.assertEqual(json.loads(result.stdout), export_category_input(root))

    def test_damage_is_not_hidden_by_a_previous_positive_read(self):
        summary = RESULT.reopen(self.root)
        for path in self.root.iterdir():
            raw = path.read_bytes()
            try:
                path.write_bytes(raw + b"\n")
                for prior in (None, summary):
                    _rejects(lambda: RESULT.inspect_retained_result(self.root, prior), "damaged " + path.name)
            finally:
                path.write_bytes(raw)
        self.assertEqual(RESULT.reopen(self.root), summary)

    def test_rebound_terminal_counts_and_inventory_are_not_proofs(self):
        path = self.root/RESULT.RESULT_FILE
        raw = path.read_bytes()
        for mutate in (
                lambda body: body.update(verified_category_count=2),
                lambda body: body["proposal_artifact_inventory"].append(body["proposal_artifact_inventory"][-1]),
                lambda body: body["proposal_artifact_inventory"].pop(),
                lambda body: body["proposal_artifact_inventory"][0].update(byte_count=0)):
            document = json.loads(raw)
            mutate(document["body"])
            document["result_id"] = RESULT._content_id(document["body"])
            try:
                path.write_bytes(CI.canonical_bytes(document))
                _rejects(lambda: RESULT.reopen(self.root), "reminted contradictory result")
            finally:
                path.write_bytes(raw)

    def test_missing_linked_and_extra_members_never_reconstruct(self):
        leaf = self.root/"CONSTRUCTION.json"
        raw = leaf.read_bytes()
        with patch.object(subprocess, "Popen", side_effect=AssertionError("reader rebuilt category")):
            leaf.unlink()
            _rejects(lambda: RESULT.reopen(self.root), "missing original member")
            other = self.parent/"original-bytes"
            other.write_bytes(raw)
            for linked in ("symlink", "hardlink"):
                if linked == "symlink":
                    leaf.symlink_to(other)
                else:
                    os.link(other, leaf)
                _rejects(lambda: RESULT.reopen(self.root), linked + " member")
                leaf.unlink()
            leaf.write_bytes(raw)
            extra = self.root/"EXTRA"
            extra.write_bytes(b"not a member")
            _rejects(lambda: RESULT.reopen(self.root), "extra member")
            extra.unlink()
            RESULT.reopen(self.root)

    def test_scientific_join_rejects_rebound_false_proofs(self):
        # Change authentic proof material, not a mock positive certificate.
        receipt = json.loads((self.root/RESULT._RECEIPT_FILE).read_bytes())
        original_kernel = json.loads((self.root/RESULT._VERIFIER_KERNEL_FILE).read_bytes())
        for mutation in ("negative-kernel", "wrong-route", "missing-predicate"):
            body, kernel = copy.deepcopy(receipt["body"]), copy.deepcopy(original_kernel)
            if mutation == "negative-kernel":
                kernel.update(outcome="DISPROVED", braided=None)
                kernel["fusion"]["outcome"] = "DISPROVED"
            elif mutation == "wrong-route":
                body["verification_route_profile"] = "exact-matrix-closed-object@v1"
            else:
                body["predicate_plan"] = body["predicate_plan"][:-1]
                body["execution_trace"] = body["execution_trace"][:-1]
            reference, raw = CLOSED.kernel_reference(kernel)
            for row in body["execution_trace"]:
                row["evidence_artifacts"] = [reference]
            changed = dict(receipt, body=body)
            changed["receipt_id"] = "verification-receipt-sha256-" + RECEIPT._document_digest(body)
            _rejects(lambda: RESULT._proved_proof(body["subject"], CI.canonical_bytes(changed), raw),
                     mutation)

    def test_inventory_does_not_reuse_a_previous_positive_read(self):
        from autotqft.search.programs import retained
        with patch.object(retained, "_roots", return_value=(self.root,)):
            inventory = list(retained.retained_roots(None))
            self.assertEqual(len(inventory), 1)
            identity = inventory[0]["result_id"]
            self.assertEqual(list(retained.retained_roots(None, result_ids={identity})), inventory)
            path = self.root/RESULT._SPEC_FILE
            raw = path.read_bytes()
            try:
                path.write_bytes(raw + b" ")
                unavailable = []
                self.assertEqual(list(retained.retained_roots(None, unavailable=unavailable)), [])
                self.assertEqual(len(unavailable), 1)
                self.assertEqual(list(retained.retained_roots(None, result_ids={identity})), [])
            finally:
                path.write_bytes(raw)
            self.assertEqual(list(retained.retained_roots(None)), inventory)

    def test_constructed_witness_selection_keeps_original_premises(self):
        _exercise_constructed_splitting_selection()


if __name__ == "__main__":
    unittest.main()
