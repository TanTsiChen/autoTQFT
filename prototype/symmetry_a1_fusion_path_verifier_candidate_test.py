#!/usr/bin/env python3
"""Cheap static/adversarial gates for the unactivated Julia path candidate.

This test never starts Julia and never constructs or verifies a real object.
The later runtime qualification must independently exercise complete exact
dense-versus-path verdicts on supplied A1 scalar specifications.
"""

from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import unittest

import jsonschema


HERE = Path(__file__).resolve().parent
REPO = HERE.parent
CANDIDATE = HERE / "jl" / "src" / (
    "SymmetryA1FusionPathVerifierCandidate.jl")
DRIVER = HERE / "jl" / (
    "symmetry_a1_fusion_path_verifier_candidate_differential.jl")
VERIFY = HERE / "jl" / "src" / "Verify.jl"
SCHEMA = HERE / "schemas" / (
    "symmetry_a1_fusion_path_verifier_differential_v1_candidate."
    "schema.json")
QUALIFICATION = HERE / "campaigns" / (
    "symmetry_a1_fusion_path_scheduler_qualification_v1.json")

VERIFY_SHA256 = (
    "d6cc331b90a8495826a2568ace80f012166170a8109512ff299863b4a63a6be2")
QUALIFICATION_ID = (
    "symmetry-a1-fusion-path-scheduler-qualification-sha256:"
    "15a83b23400cc0800f9d013295188f9862effa9808fbe5dd52a958a971bacb0e")
QUALIFICATION_SHA256 = (
    "14ab5aabef4b57f2b6d061ddd53f84b375d92e06aa32710222435dd827c47233")
AUTHORITY_FIELDS = (
    "production_verifier_change_authority",
    "construction_execution_authority",
    "local_validity_authority",
    "category_identity_authority",
    "category_equivalence_authority",
    "external_database_comparison_authority",
    "novelty_authority",
    "admission_authority",
    "release_authority",
    "product_authority",
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _function_body(source: str, name: str, following: str) -> str:
    start = source.index(f"function {name}")
    end = source.index(f"function {following}", start)
    return source[start:end]


def _julia_integer_tuple(source: str, name: str) -> tuple[int, ...]:
    start = source.index(f"const {name} = (")
    body = source[start:source.index("\n)", start)]
    return tuple(
        int(token.replace("_", ""))
        for token in re.findall(r"\b[0-9][0-9_]*\b", body))


def _sample() -> dict:
    verdict = {"status": "PROVED", "message": "exact gate passed"}
    summary = {
        "scope": "single_exact_scalar_presentation",
        "fusion": verdict,
        "braided": verdict,
        "classification": {
            "status": "MTC_pseudounitary",
            "message": "exact classification",
        },
    }
    return {
        "schema": (
            "symmetry-a1-fusion-path-verifier-differential@v1-candidate"),
        "level": 5,
        "candidate_activated": False,
        "verify_source_sha256": VERIFY_SHA256,
        "scheduler_qualification_id": QUALIFICATION_ID,
        "scheduler_qualification_sha256": QUALIFICATION_SHA256,
        "dense_full_verifier_invocation_count": 1,
        "path_candidate_invocation_count": 1,
        "dense_and_path_verdicts_exactly_equal": True,
        "first_failure_coordinate_and_message_equal": True,
        "dense_first_equation_failure": None,
        "path_first_equation_failure": None,
        "dense": summary,
        "path_candidate": deepcopy(summary),
        "full_pentagon_equation_set_semantics": True,
        "both_full_hexagon_equation_sets_semantics": True,
        "preserves_dense_label_traversal_order": True,
        "sample_or_cap_used": False,
        "timeout_used": False,
        "authority_boundaries": {
            field: False for field in AUTHORITY_FIELDS
        },
    }


class PathCandidateStaticTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.candidate = CANDIDATE.read_text(encoding="utf-8")
        cls.driver = DRIVER.read_text(encoding="utf-8")
        cls.verify = VERIFY.read_text(encoding="utf-8")
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.validator = jsonschema.Draft202012Validator(cls.schema)
        cls.qualification = json.loads(
            QUALIFICATION.read_text(encoding="utf-8"))

    def assert_rejected(self, document: dict) -> None:
        with self.assertRaises(jsonschema.ValidationError):
            self.validator.validate(document)

    def test_exact_frozen_dependencies_are_bound(self) -> None:
        self.assertEqual(_sha256(VERIFY), VERIFY_SHA256)
        self.assertEqual(
            self.qualification["qualification_id"], QUALIFICATION_ID)
        self.assertEqual(_sha256(QUALIFICATION), QUALIFICATION_SHA256)
        self.assertEqual(
            self.qualification["body"]["levels"], list(range(5, 15)))
        self.assertIn(f'"{VERIFY_SHA256}"', self.candidate)
        self.assertIn(QUALIFICATION_ID.split(":", 1)[0], self.candidate)
        self.assertIn(QUALIFICATION_ID.split(":", 1)[1], self.candidate)
        self.assertIn(f'"{QUALIFICATION_SHA256}"', self.candidate)
        self.assertIn("_verify_source_gate()", self.candidate)

    def test_candidate_keeps_dense_order_and_exact_pentagon_failure(self) -> None:
        body = _function_body(
            self.candidate,
            "_verify_fusion_category_path_loaded",
            "_verify_braided_after_fusion_path_loaded")
        ordered_fragments = (
            "for a in labels, b in labels, c in labels,",
            "Nc(a, b, f) || continue",
            "for g in labels",
            "(Nc(g, d, e) && Nc(f, c, g)) || continue",
            "for k in labels",
            "Nc(a, k, e) || continue",
            "for l in labels",
            "(Nc(c, d, l) && Nc(b, l, k)) || continue",
            "for h in labels",
            "(Nc(b, c, h) && Nc(a, h, g) && Nc(h, d, k)) ||",
            '"pentagon ($a,$b,$c,$d,$e,$f | $g,$k,$l)"',
        )
        positions = [body.index(fragment) for fragment in ordered_fragments]
        self.assertEqual(positions, sorted(positions))
        self.assertIn(
            '"pentagon ($a,$b,$c,$d,$e,$f | $g,$k,$l)"',
            self.verify)
        self.assertNotIn("sample", body.lower())
        self.assertNotRegex(body.lower(), r"\b(cap|timeout)\b")

    def test_candidate_keeps_dense_order_and_both_hexagon_failures(self) -> None:
        body = _function_body(
            self.candidate,
            "_verify_braided_after_fusion_path_loaded",
            "_verify_closed_a1_path_loaded")
        ordered_fragments = (
            "for a in labels, b in labels, c in labels",
            "braided commutativity:",
            "for a in labels, b in labels, c in labels, d in labels, e in labels",
            "(Nc(e, b, d) && Nc(a, c, e)) || continue",
            "for g in labels",
            "(Nc(a, g, d) && Nc(c, b, g)) || continue",
            "for f in labels",
            "(Nc(a, b, f) && Nc(f, c, d)) || continue",
            '"hexR ($a,$b,$c,$d,$e,$g)"',
            '"hexRinv ($a,$b,$c,$d,$e,$g)"',
        )
        positions = [body.index(fragment) for fragment in ordered_fragments]
        self.assertEqual(positions, sorted(positions))
        for message in ordered_fragments[-2:]:
            self.assertIn(message, self.verify)

    def test_path_hexagon_reuses_only_locally_validated_r_inverses(self) -> None:
        body = _function_body(
            self.candidate,
            "_verify_braided_after_fusion_path_loaded",
            "_verify_closed_a1_path_loaded")
        ordered_fragments = (
            "Rinvtab = Dict{NTuple{3,String},typeof(O)}()",
            "if !haskey(Rtab, coordinate)",
            "if iszero(Rtab[coordinate])",
            "Rinvtab[coordinate] = O / Rtab[coordinate]",
            "Rinv(a, b, c) = !Nc(a, b, c) ? Z :",
            'progress, "PATH_HEXAGON"',
        )
        positions = [body.index(fragment) for fragment in ordered_fragments]
        self.assertEqual(positions, sorted(positions))
        self.assertEqual(body.count("O / Rtab[coordinate]"), 1)
        self.assertNotIn("O / value", body)
        self.assertIn("Rinvtab[(a, b, c)]", body)
        self.assertNotIn("get(Rinvtab", body)

    def test_candidate_does_not_call_dense_kernel_as_its_implementation(self) -> None:
        candidate_only = _function_body(
            self.candidate,
            "verify_closed_a1_path_candidate",
            "_verdict_summary")
        self.assertNotIn("Verify.verify_closed_scalar_object", candidate_only)
        self.assertNotIn("Verify._verify_fusion_category_loaded", self.candidate)
        self.assertNotIn(
            "Verify._verify_braided_after_fusion_loaded", self.candidate)
        differential = self.candidate[
            self.candidate.index(
                "function differential_closed_a1_path_candidate"):]
        self.assertEqual(
            differential.count("Verify.verify_closed_scalar_object("), 1)
        self.assertEqual(
            differential.count("verify_closed_a1_path_candidate("), 1)

    def test_driver_is_standalone_default_unrun_and_claim_neutral(self) -> None:
        self.assertEqual(
            self.driver.count(
                "differential_closed_a1_path_candidate("), 1)
        self.assertIn("dense_progress = verifier_progress_callback(", self.driver)
        self.assertIn("path_progress = verifier_progress_callback(", self.driver)
        for forbidden in (
                "run(`", "pipeline(", "Downloads", "HTTP.",
                "Distributed", "addprocs("):
            self.assertNotIn(forbidden, self.driver)
        self.assertIn("CANDIDATE_ACTIVATED = false", self.candidate)
        for field in AUTHORITY_FIELDS:
            self.assertRegex(
                self.candidate,
                rf"{re.escape(field)}\s*=\s*false")

    def test_progress_denominators_match_the_frozen_scheduler(self) -> None:
        rows = self.qualification["body"]["counts"]
        self.assertEqual(
            _julia_integer_tuple(
                self.candidate, "PATH_PENTAGON_ROW_COUNTS"),
            tuple(row["path_pentagon_row_count"] for row in rows))
        self.assertEqual(
            _julia_integer_tuple(
                self.candidate, "PATH_HEXAGON_ROW_COUNTS"),
            tuple(row["path_hexagon_row_count"] for row in rows))
        self.assertIn(
            "() -> 2 * PATH_HEXAGON_ROW_COUNTS[level - 4]", self.candidate)

    def test_pre_equation_progress_covers_the_actual_path_preflight(self) -> None:
        fusion_body = _function_body(
            self.candidate,
            "_verify_fusion_category_path_loaded",
            "_verify_braided_after_fusion_path_loaded")
        fusion_phases = (
            "PATH_FUSION_PREPARATION",
            "PATH_F_TABLE_CLOSURE",
            "PATH_RIGIDITY",
            "PATH_ASSOCIATOR_INVERTIBILITY",
            "PATH_PENTAGON",
        )
        self.assertEqual(
            [fusion_body.index(f'"{phase}"') for phase in fusion_phases],
            sorted(fusion_body.index(f'"{phase}"') for phase in fusion_phases))
        braided_body = _function_body(
            self.candidate,
            "_verify_braided_after_fusion_path_loaded",
            "_verify_closed_a1_path_loaded")
        braided_phases = (
            "PATH_BRAIDED_PREPARATION",
            "PATH_BRAIDED_COMMUTATIVITY",
            "PATH_R_TABLE_INVERTIBILITY",
            "PATH_HEXAGON",
        )
        self.assertEqual(
            [braided_body.index(f'"{phase}"') for phase in braided_phases],
            sorted(
                braided_body.index(f'"{phase}"')
                for phase in braided_phases))
        input_body = _function_body(
            self.candidate,
            "verify_closed_a1_path_candidate",
            "_verdict_summary")
        self.assertIn('"PATH_INPUT_LOAD"', input_body)
        self.assertIn(
            "_load_scalar_spec_envelope(\n"
            "            input_path; progress = progress)",
            input_body)
        self.assertLess(
            input_body.index('"PATH_INPUT_LOAD"'),
            input_body.index("_verify_source_gate()"))
        for denominator in (
                "length(Ftab) +",
                "length(nonunit)^3 * length(labels)^3",
                "() -> length(nonunit)",
                "() -> length(labels)^4",
                "() -> length(labels)^3",
                "length(Rtab) + length(nonunit)^2 * length(labels)"):
            self.assertIn(denominator, self.candidate)
        self.assertIn('unit_kind = "VERIFIER_PREDICATE"', self.driver)

    def test_schema_is_strict_and_accepts_pass_and_mismatch_observations(self) -> None:
        jsonschema.Draft202012Validator.check_schema(self.schema)
        passing = _sample()
        self.validator.validate(passing)

        mismatch = deepcopy(passing)
        mismatch["dense_and_path_verdicts_exactly_equal"] = False
        mismatch["first_failure_coordinate_and_message_equal"] = False
        mismatch["dense_first_equation_failure"] = {
            "rung": "fusion",
            "status": "DISPROVED",
            "message": "pentagon (0,1,2,3,4,5 | 1,2,3)",
        }
        mismatch["path_first_equation_failure"] = {
            "rung": "fusion",
            "status": "PROVED",
            "message": "all pentagon equations hold",
        }
        self.validator.validate(mismatch)

    def test_schema_rejects_authority_activation_and_protocol_faults(self) -> None:
        mutations = []
        activated = deepcopy(_sample())
        activated["candidate_activated"] = True
        mutations.append(activated)
        wrong_count = deepcopy(_sample())
        wrong_count["path_candidate_invocation_count"] = 2
        mutations.append(wrong_count)
        wrong_source = deepcopy(_sample())
        wrong_source["verify_source_sha256"] = "0" * 64
        mutations.append(wrong_source)
        wrong_qualification = deepcopy(_sample())
        wrong_qualification["scheduler_qualification_id"] += "-changed"
        mutations.append(wrong_qualification)
        wrong_qualification_bytes = deepcopy(_sample())
        wrong_qualification_bytes["scheduler_qualification_sha256"] = "0" * 64
        mutations.append(wrong_qualification_bytes)
        outside_scope = deepcopy(_sample())
        outside_scope["level"] = 4
        mutations.append(outside_scope)
        extra = deepcopy(_sample())
        extra["released"] = True
        mutations.append(extra)
        for document in mutations:
            self.assert_rejected(document)

        for field in AUTHORITY_FIELDS:
            forged = deepcopy(_sample())
            forged["authority_boundaries"][field] = True
            self.assert_rejected(forged)

    def test_persisted_text_has_no_machine_local_or_private_endpoint(self) -> None:
        combined = "\n".join(
            path.read_text(encoding="utf-8")
            for path in (CANDIDATE, DRIVER, SCHEMA, Path(__file__)))
        local_path_pattern = "/" + r"Users/|/" + r"home/|[A-Za-z]:\\"
        forbidden_endpoint_suffix = "autotqft" + ".local"
        self.assertNotRegex(combined, local_path_pattern)
        self.assertNotIn(forbidden_endpoint_suffix, combined.lower())
        self.assertIn("https://example.invalid/autotqft/", combined)


if __name__ == "__main__":
    unittest.main()
