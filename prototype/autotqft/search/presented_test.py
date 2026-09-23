"""Complete untrusted scalar/matrix N/F(/R) through existing stage owners.

The family binds one complete scalar presentation emitted by an untrusted
generated method.  These controls check the exact parameter contract, the
refusals that keep structural invalidity and oversized ranks out of the
chain, and one real vertical through the unchanged bridge: a presented
semion presentation reaches a retained identity and a wrong associator is a
DISPROVED verifier rejection, never a nonresult.
"""

from __future__ import annotations

import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from autotqft.completion import finite_symmetry as COMPLETION
from autotqft.evidence import exact_json as CI
from autotqft.evidence import finite_symmetry as RESULT
from autotqft.search import candidate as CANDIDATE
from autotqft.search.presented import SCALAR as PRESENTED, FUSION, BRAIDED
from autotqft.search.programs import validate as VALIDATE

METHOD = {"method_id": "cyclic-pointed", "version_id": "method-version-sha256-" + "a" * 64,
          "source_sha256": "b" * 64, "statement_sha256": "c" * 64, "origin": "generated-method"}


def legacy_parameter(constructor, spec, input_parameters=None):
    """Original v1 parameter shape and strata from published main 6426df9b.

    These retained input identifiers are fixtures, not locks on current prose.
    """
    strata = {
        "scalar": "d7f5cfc9cb96263e9d6ad036992fdf652d19a820aa5d3efb7875a5322c9a3541",
        "fusion": "e8cfedb2eeb29ffcfeb2d131e1be4d6f23199aa6c069dba1db2d333ac65c66f2",
        "braided": "3656c49cc6954f277e86880d18d50c58ef081ab7f5d8c8c7e7078c4499a65fae",
    }
    return constructor._document("parameter", {
        "family": constructor.FAMILY,
        "stratum_id": "symmetry-presented-%s-stratum-sha256-%s" %
                      (constructor.name, strata[constructor.name]),
        "method": CI.copy_exact(METHOD), "input_parameters": input_parameters or {},
        "spec": CI.copy_exact(spec), "requested_output": constructor.PRESENTATION_PROFILE,
        "scientific_verdict": "NONE",
    })


def z2(*, semion=False, wrong_associator=False):
    unit, x = "1", "x"
    return {"schema": "spec@v3", "indexing": "scalar@v1", "labels": [unit, x], "unit": unit,
            "ring": "Z2", "cat": "Z2-presented",
            "N": [[unit, unit, unit, 1], [unit, x, x, 1], [x, unit, x, 1], [x, x, unit, 1]],
            "F": {"|".join((x,) * 4 + (unit,) * 2): {"rat": [-1 if (semion or wrong_associator) else 1, 1]}},
            "R": {"|".join((x, x, unit)): (
                {"coeffs": [1, 0, 1], "root_order": "real_imag_lex_exact@v1", "root_index": 2}
                if semion else {"rat": [1, 1]})},
            "unrecognised": [], "multiplicity_free": True}


def cyclic_trivial(n):
    """The complete pointed presentation of Z_n with trivial associator and braiding."""
    labels = [str(i) for i in range(n)]
    nonunit = labels[1:]
    F = {"|".join((a, b, c, str((int(a) + int(b) + int(c)) % n), str((int(a) + int(b)) % n), str((int(b) + int(c)) % n))): {"rat": [1, 1]}
         for a in nonunit for b in nonunit for c in nonunit}
    R = {"|".join((a, b, str((int(a) + int(b)) % n))): {"rat": [1, 1]} for a in nonunit for b in nonunit}
    return {"schema": "spec@v3", "indexing": "scalar@v1", "labels": labels, "unit": "0", "ring": "Z%d" % n,
            "cat": "cyclic-trivial", "N": [[a, b, str((int(a) + int(b)) % n), 1] for a in labels for b in labels],
            "F": F, "R": R, "unrecognised": [], "multiplicity_free": True}


def write_candidate(root, stem, parameter, ruleset="dsh-generated-method@v1:test"):
    (root / (stem + "-parameter.json")).write_bytes(CI.canonical_bytes(parameter))
    envelope = CANDIDATE.build_parameter_candidate(
        os.fspath(root), stem + "-parameter.json", parameter["schema"],
        "symmetry_coordinate", "untrusted_worker", ruleset,
        presentation_profile=parameter["body"]["spec"]["indexing"],
        blocking_profile=("fusion_category" if parameter["body"]["requested_output"] ==
                          FUSION.PRESENTATION_PROFILE else "braided_fusion_category"))
    (root / (stem + "-candidate.json")).write_bytes(CI.canonical_bytes(envelope))
    return envelope


class PresentedScalarTest(unittest.TestCase):
    def test_parameter_contract_round_trip(self):
        parameter = PRESENTED.build_parameter(METHOD, {"n": 2, "semion": True}, z2(semion=True))
        self.assertEqual(parameter["schema"], PRESENTED.PARAMETER_SCHEMA)
        self.assertEqual(PRESENTED.validate_parameter(parameter), parameter)
        reference, raw = PRESENTED.parameter_reference(parameter)
        self.assertEqual(raw, CI.canonical_bytes(parameter))
        self.assertEqual(reference["artifact_schema"], PRESENTED.PARAMETER_SCHEMA)
        self.assertEqual(PRESENTED.stratum_reference()[0]["artifact_schema"], PRESENTED.STRATUM_SCHEMA)
        self.assertEqual(PRESENTED.ruleset_reference()[0]["artifact_schema"], PRESENTED.RULESET_SCHEMA)
        construction = PRESENTED.construct(parameter)
        self.assertEqual(construction["schema"], PRESENTED.CONSTRUCTION_SCHEMA)
        self.assertEqual(construction["body"]["spec"], z2(semion=True))
        self.assertEqual(construction["body"]["constructor_route"], PRESENTED.CONSTRUCTOR_ROUTE)
        self.assertTrue(construction["body"]["structural_checks"]["passthrough"])
        self.assertEqual(construction["body"]["structural_checks"]["method_version_id"], METHOD["version_id"])
        # The completion table binds the family exactly once, by its parameter schema.
        family = COMPLETION.FAMILIES[PRESENTED.PARAMETER_SCHEMA]
        self.assertIs(family["constructor"], PRESENTED)
        self.assertEqual(family["route"], PRESENTED.CONSTRUCTOR_ROUTE)
        self.assertTrue(family["origin_suffix"](parameter).startswith("method-"))
        # Untrusted input changes are allowed; a previously bound candidate
        # must still refuse changed source bytes at its actual file boundary.
        altered = CI.loads_canonical_document(CI.canonical_bytes(parameter))
        altered["body"]["input_parameters"]["n"] = 3
        self.assertEqual(PRESENTED.validate_parameter(altered), altered)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            envelope = write_candidate(root, "bound", parameter)
            (root / "bound-parameter.json").write_bytes(CI.canonical_bytes(altered))
            with self.assertRaisesRegex(ValueError, "bytes changed"):
                CANDIDATE.load_parameter_candidate(envelope, root=root)

    def test_refusals_precede_any_candidate(self):
        with self.assertRaisesRegex(ValueError, "not one complete canonical spec@v3"):
            incomplete = z2()
            incomplete["F"] = {}
            PRESENTED.build_parameter(METHOD, {}, incomplete)
        with self.assertRaisesRegex(ValueError, "must be a JSON object"):
            PRESENTED.build_parameter(METHOD, {}, [1, 2])
        with self.assertRaisesRegex(ValueError, "unsupported"):
            # A complete presentation above the declared ceiling is refused as unsupported.
            PRESENTED.build_parameter(METHOD, {}, cyclic_trivial(PRESENTED.MAX_RANK + 1))
        self.assertEqual(len(PRESENTED.build_parameter(METHOD, {}, cyclic_trivial(PRESENTED.MAX_RANK))["body"]["spec"]["labels"]),
                         PRESENTED.MAX_RANK)
        for broken in (dict(METHOD, origin="human"), {k: v for k, v in METHOD.items() if k != "origin"},
                       dict(METHOD, source_sha256="zz"), dict(METHOD, method_id="")):
            with self.assertRaises(ValueError):
                PRESENTED.build_parameter(broken, {}, z2())
        with self.assertRaisesRegex(ValueError, "JSON object"):
            PRESENTED.build_parameter(METHOD, ["not", "an", "object"], z2())
        with self.assertRaisesRegex(ValueError, "exceeds"):
            PRESENTED.build_parameter(METHOD, {"pad": "x" * 20000}, z2())

    def test_real_vertical_and_mathematical_counterexample(self):
        """The unchanged bridge decides a presented spec: retained identity or DISPROVED."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "candidates"
            root.mkdir()
            write_candidate(root, "semion", legacy_parameter(PRESENTED, z2(semion=True), {"n": 2, "semion": True}))
            output = Path(tmp) / "semion-output"
            summary = RESULT.run_real("semion-candidate.json", source_root=os.fspath(root),
                                      output_directory=os.fspath(output))
            self.assertEqual(summary["disposition"], "TERMINAL_COMPLETE_VERIFIED_IDENTITY")
            self.assertEqual(RESULT.reopen(output), summary)
            inspected = RESULT.inspect_retained_result(output, summary)
            self.assertEqual(inspected["result"]["body"]["constructor_route"], PRESENTED.CONSTRUCTOR_ROUTE)
            self.assertEqual(inspected["result"]["body"]["parameter_schema"], PRESENTED.PARAMETER_SCHEMA)
            write_candidate(root, "wrong", legacy_parameter(PRESENTED, z2(wrong_associator=True), {"n": 2, "wrong": True}))
            with self.assertRaises(RESULT.FiniteSymmetryVerifiedCategoryRejected) as caught:
                RESULT.run_real("wrong-candidate.json", source_root=os.fspath(root),
                                output_directory=os.fspath(Path(tmp) / "wrong-output"))
            outcome, reason = VALIDATE.classify(caught.exception)
            self.assertEqual(outcome, "verifier_rejection")
            self.assertIn("DISPROVED", reason)
            self.assertEqual(VALIDATE.stage_of(caught.exception), "verification")
            self.assertFalse((Path(tmp) / "wrong-output").exists())


class PresentedMatrixTest(unittest.TestCase):
    @staticmethod
    def fusion_spec():
        path = Path(__file__).resolve().parents[2] / "fixtures" / "a4_neargroup_classification_certificate.json"
        return CI.loads_exact_json(path.read_text())["classes"][0]["representative_spec"]

    def test_complete_profiles_and_exact_completion(self):
        nf = self.fusion_spec()
        self.assertGreater(max(row[3] for row in nf["N"]), 1)
        self.assertEqual(nf["indexing"], "multiplicity@v2")
        for constructor, spec in ((FUSION, nf), (BRAIDED, z2()), (FUSION, dict(z2(), R={}))):
            with self.subTest(profile=constructor.PRESENTATION_PROFILE, indexing=spec["indexing"]), tempfile.TemporaryDirectory() as tmp:
                parameter = constructor.build_parameter(METHOD, {}, spec)
                envelope = write_candidate(Path(tmp), "input", parameter)
                self.assertEqual(envelope["body"]["requested_claim"]["presentation_profile"], spec["indexing"])
                self.assertEqual(envelope["body"]["requested_claim"]["blocking_profile"],
                                 "braided_fusion_category" if constructor.braided else "fusion_category")
                batch = COMPLETION.complete_candidate(CI.canonical_bytes(envelope), root=tmp)
                subject, raw = batch.proposal(batch.proposal_ids[0])
                self.assertEqual(raw, CI.canonical_bytes(spec))
                self.assertEqual(subject["artifact_schema"], constructor.PRESENTATION_PROFILE)
                self.assertEqual(batch.request["body"]["target_profile"],
                                 "braided-fusion-category-validity@v1" if constructor.braided else "fusion-category-validity@v1")
                self.assertEqual(batch.bundle["body"]["proposals"][0]["verification_state"], "NOT_YET_VERIFIED")
                # Caller mutation cannot change a later candidate's claim scope.
                envelope["body"]["requested_claim"]["blocking_claims"].append("family_coverage")
                envelope["candidate_record_id"] = CANDIDATE._candidate_id(envelope["body"])
                with self.assertRaises(ValueError):
                    CANDIDATE.load_parameter_candidate(envelope, root=tmp)
                fresh = write_candidate(Path(tmp), "fresh", parameter)
                self.assertEqual(fresh["body"]["requested_claim"]["blocking_claims"], ["object_existence"])
        with self.assertRaises(ValueError):
            BRAIDED.build_parameter(METHOD, {}, nf)  # Missing R never becomes complete N/F/R.
        with self.assertRaises(ValueError):
            FUSION.build_parameter(METHOD, {}, z2())  # No silently discarded braiding.
        with self.assertRaises(ValueError):
            PRESENTED.build_parameter(METHOD, {}, nf)  # Existing scalar scope stays scalar.
        missing = CI.copy_exact(nf)
        missing["F"].pop(next(iter(missing["F"])))
        with self.assertRaises(ValueError):
            FUSION.build_parameter(METHOD, {}, missing)
        basis = {"simple_modules": [], "fusion_basis": {}}
        parameter = FUSION.build_parameter(METHOD, {}, nf, splitting_basis=basis)
        self.assertEqual(FUSION.validate_parameter(parameter), parameter)
        self.assertEqual(parameter["body"]["splitting_basis"], basis)
        self.assertEqual(FUSION.construct(parameter)["body"]["spec"], nf)
        basis["fusion_basis"]["changed"] = True
        self.assertNotEqual(parameter["body"]["splitting_basis"], basis)
        with self.assertRaises(ValueError):
            FUSION.build_parameter(METHOD, {}, nf, splitting_basis=[])
        with self.assertRaises(ValueError):
            BRAIDED.build_parameter(METHOD, {}, z2(), splitting_basis={})

    def test_no_global_rank_ceiling_on_complete_profile(self):
        spec = cyclic_trivial(17)
        self.assertEqual(len(BRAIDED.build_parameter(METHOD, {}, spec)["body"]["spec"]["labels"]), 17)

    def test_general_braided_scalar_terminal(self):
        # The shared braided profile may use the already qualified scalar
        # identity route when its actual coordinates are scalar.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            parameter = BRAIDED.build_parameter(METHOD, {}, z2(semion=True))
            write_candidate(root, "input", parameter)
            terminal = root / "terminal"
            summary = RESULT.run_real("input-candidate.json", source_root=root,
                                      output_directory=terminal)
            self.assertEqual(summary["disposition"], "TERMINAL_COMPLETE_VERIFIED_IDENTITY")
            inspected = RESULT.inspect_retained_result(terminal)
            self.assertEqual(inspected["complete_spec_raw"], CI.canonical_bytes(z2(semion=True)))
            self.assertEqual(inspected["result"]["body"]["parameter_schema"], BRAIDED.PARAMETER_SCHEMA)


class RecordedParameterBoundaryTest(unittest.TestCase):
    def test_unchanged_legacy_parameters_reach_public_completion(self):
        cases = ((PRESENTED, z2()), (FUSION, dict(z2(), R={})),
                 (BRAIDED, z2()), (FUSION, PresentedMatrixTest.fusion_spec()))
        for constructor, spec in cases:
            with self.subTest(route=constructor.name, indexing=spec["indexing"]), tempfile.TemporaryDirectory() as tmp:
                parameter = legacy_parameter(constructor, spec)
                raw = CI.canonical_bytes(parameter)
                with patch.object(constructor, "build_parameter", side_effect=AssertionError("rebuild input")), \
                     patch.object(constructor, "stratum_document", side_effect=AssertionError("current description")):
                    self.assertEqual(constructor.validate_parameter(parameter), parameter)
                root = Path(tmp)
                envelope = write_candidate(root, "old", parameter)
                batch = COMPLETION.complete_candidate(CI.canonical_bytes(envelope), root=root)
                _, output = batch.proposal(batch.proposal_ids[0])
                self.assertEqual(output, CI.canonical_bytes(spec))
                self.assertEqual((root / "old-parameter.json").read_bytes(), raw)
                self.assertEqual(CI.canonical_bytes(parameter), raw)

    def test_legacy_metadata_cannot_hide_invalid_scientific_input(self):
        for constructor in (PRESENTED, FUSION, BRAIDED):
            spec = z2() if constructor.braided else dict(z2(), R={})
            parameter = legacy_parameter(constructor, spec)
            for field in ("family", "requested_output"):
                wrong = CI.copy_exact(parameter)
                wrong["body"][field] = "wrong"
                with self.subTest(route=constructor.name, field=field), self.assertRaises(ValueError):
                    constructor.validate_parameter(wrong)
            incomplete = CI.copy_exact(parameter)
            incomplete["body"]["spec"]["F"] = {}
            with self.subTest(route=constructor.name, field="F"), self.assertRaisesRegex(ValueError, "complete canonical"):
                constructor.validate_parameter(incomplete)

    def test_recorded_subcategory_read_checks_coordinates_without_proposal_validation(self):
        from autotqft.evidence.finite_symmetry_test import _write_source
        constructor = COMPLETION.SUBCATEGORY.SCALAR
        spec = z2()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            parameter = constructor.build_parameter("parent", spec, spec["labels"])
            name, _ = _write_source(root, "input", parameter, constructor,
                                    "deterministic_constructor", "subcategory-control")
            output = root / "category"
            result = RESULT.run_real(name, source_root=root, output_directory=output)
            child = constructor.construct(parameter)["body"]["spec"]
            before = {p.relative_to(output): p.read_bytes() for p in output.rglob("*") if p.is_file()}
            with patch.object(constructor, "validate_parameter", side_effect=AssertionError("current proposal validator")), \
                 patch.object(constructor, "construct", side_effect=AssertionError("current constructor")), \
                 patch("subprocess.Popen", side_effect=AssertionError("read launches backend")):
                self.assertEqual(RESULT.reopen(output), result)
                constructor.check_presentation(parameter, child)
                wrong = CI.copy_exact(child)
                wrong["F"][next(iter(wrong["F"]))] = {"rat": [-1, 1]}
                with self.assertRaises(ValueError):
                    constructor.check_presentation(parameter, wrong)
                reordered = CI.copy_exact(parameter)
                reordered["body"]["simple_labels"].reverse()
                with self.assertRaises(ValueError):
                    constructor.check_presentation(reordered, child)
            after = {p.relative_to(output): p.read_bytes() for p in output.rglob("*") if p.is_file()}
            self.assertEqual(after, before)


if __name__ == "__main__":
    unittest.main()
