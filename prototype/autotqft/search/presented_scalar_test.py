"""Focused controls for the presented-scalar passthrough family.

The family binds one complete scalar presentation emitted by an untrusted
generated method.  These controls check the exact parameter contract, the
refusals that keep structural invalidity and oversized ranks out of the
chain, and one real vertical through the unchanged bridge: a presented
semion presentation reaches a retained identity and a wrong associator is a
DISPROVED verifier rejection, never a nonresult.
"""

from __future__ import annotations

import copy
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from autotqft.completion import finite_symmetry as COMPLETION
from autotqft.evidence import exact_json as CI
from autotqft.evidence import finite_symmetry as RESULT
from autotqft.search import candidate as CANDIDATE
from autotqft.search import presented_scalar as PRESENTED
from autotqft.search.programs import validate as VALIDATE

METHOD = {"method_id": "cyclic-pointed", "version_id": "method-version-sha256-" + "a" * 64,
          "source_sha256": "b" * 64, "statement_sha256": "c" * 64, "origin": "generated-method"}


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
        os.fspath(root), stem + "-parameter.json", PRESENTED.PARAMETER_SCHEMA,
        "symmetry_coordinate", "untrusted_worker", ruleset)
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
        # A changed byte inside a bound parameter is refused, not silently reread.
        altered = CI.loads_canonical_document(CI.canonical_bytes(parameter))
        altered["body"]["input_parameters"]["n"] = 3
        with self.assertRaises(ValueError):
            PRESENTED.validate_parameter(altered)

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

    def test_a_recorded_parameter_is_read_against_its_recorded_ceiling(self):
        """A launch-declared ceiling is an operational scope; it never makes recorded evidence unreadable."""
        default = PRESENTED.build_parameter(METHOD, {}, cyclic_trivial(PRESENTED.MAX_RANK))
        with patch.dict(os.environ, {"AUTOTQFT_PRESENTED_MAX_RANK": str(PRESENTED.MAX_RANK_CAP)}):
            self.assertEqual(PRESENTED.validate_parameter(default), default)
            wide = PRESENTED.build_parameter(METHOD, {}, cyclic_trivial(PRESENTED.MAX_RANK + 1))
        self.assertNotEqual(wide["body"]["stratum_id"], default["body"]["stratum_id"])
        # Back under the default ceiling the wider record still reads, bound to the ceiling it recorded.
        self.assertEqual(PRESENTED.validate_parameter(wide), wide)
        self.assertEqual(PRESENTED.recorded_ceiling(wide["body"]["stratum_id"]), PRESENTED.MAX_RANK_CAP)
        self.assertEqual(PRESENTED.recorded_ceiling(default["body"]["stratum_id"]), PRESENTED.MAX_RANK)
        self.assertIsNone(PRESENTED.recorded_ceiling("symmetry-presented-scalar-stratum-sha256-" + "0" * 64))
        # A record cannot claim a ceiling it was not written under, nor a rank above the one it recorded.
        relabelled = copy.deepcopy(wide)
        relabelled["body"]["stratum_id"] = default["body"]["stratum_id"]
        with self.assertRaisesRegex(ValueError, "unsupported"):
            PRESENTED.validate_parameter(relabelled)
        foreign = copy.deepcopy(default)
        foreign["body"]["stratum_id"] = "symmetry-presented-scalar-stratum-sha256-" + "0" * 64
        with self.assertRaisesRegex(ValueError, "changed its exact contract"):
            PRESENTED.validate_parameter(foreign)

    def test_real_vertical_and_mathematical_counterexample(self):
        """The unchanged bridge decides a presented spec: retained identity or DISPROVED."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "candidates"
            root.mkdir()
            write_candidate(root, "semion", PRESENTED.build_parameter(METHOD, {"n": 2, "semion": True}, z2(semion=True)))
            output = Path(tmp) / "semion-output"
            summary = RESULT.run_real("semion-candidate.json", source_root=os.fspath(root),
                                      output_directory=os.fspath(output))
            self.assertEqual(summary["disposition"], "TERMINAL_COMPLETE_VERIFIED_IDENTITY")
            self.assertEqual(RESULT.reopen(output), summary)
            inspected = RESULT.inspect_retained_result(output, summary)
            self.assertEqual(inspected["result"]["body"]["constructor_route"], PRESENTED.CONSTRUCTOR_ROUTE)
            self.assertEqual(inspected["result"]["body"]["parameter_schema"], PRESENTED.PARAMETER_SCHEMA)
            write_candidate(root, "wrong", PRESENTED.build_parameter(METHOD, {"n": 2, "wrong": True}, z2(wrong_associator=True)))
            with self.assertRaises(RESULT.FiniteSymmetryVerifiedCategoryRejected) as caught:
                RESULT.run_real("wrong-candidate.json", source_root=os.fspath(root),
                                output_directory=os.fspath(Path(tmp) / "wrong-output"))
            outcome, reason = VALIDATE.classify(caught.exception)
            self.assertEqual(outcome, "verifier_rejection")
            self.assertIn("DISPROVED", reason)
            self.assertEqual(VALIDATE.stage_of(caught.exception), "verification")
            self.assertFalse((Path(tmp) / "wrong-output").exists())


if __name__ == "__main__":
    unittest.main()
