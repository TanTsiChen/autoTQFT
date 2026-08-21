"""Apply the approved external A1 theorem to exact production evidence.

The public route reopens one frozen three-database scope and validates one
process-local A1 handoff.  It then joins the two exact source occurrences to
the complete level-one N/F/R presentation, its C6/C7/construction chain, and
its ADR-0042 joint-F/R mathematical identity.  No category algebra is rerun.

This increment deliberately stops before a discover-candidate occurrence
join.  Its target identity is content-bound, but overlay authority remains
false until a successor joins that identity to exact candidate/dossier bytes.
"""

import hashlib
from functools import lru_cache
import os

import jsonschema

import canonical_identity as CI
import db_schema as DBS
import external_a1_exact_presentation_bridge_decision as DECISION
import solver_verifier_causal_symmetry_a1_verified_category_adapter as A1
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_verified_category as COMMON
import solver_verifier_three_database_reference_scope as SCOPE


SCHEMA = "external-a1-exact-presentation-theorem-match@v1-candidate"
AUTHORITY = (
    "two_occurrence_braided_exact_presentation_theorem_match_"
    "no_candidate_overlay_no_ribbon_no_disposition")
SERIALIZED_AUTHORITY = (
    "nonauthoritative_exact_presentation_theorem_application_control_"
    "process_local_execution_required")
RESULT_PREFIX = "external-a1-theorem-match-sha256:"
RESULT_TAG = b"autotqft-external-a1-theorem-match@v1-candidate"
MATCH_STATUS = "EXACT_PRESENTATION_THEOREM_MATCH"
CONTROL_STATUS = "NONPRODUCTION_EXACT_PRESENTATION_THEOREM_CONTROL"
COMMON_MODE_GROUP = "kac-derived-a1-level-1"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "external_a1_exact_presentation_theorem_match_v1_candidate.schema.json")

_NONPRODUCTION_INJECTED_TEST_SEAM = object()
_PRODUCTION_APPLICATION_FACTORY = object()

_MATCH_AUTHORITIES = (
    "exact_two_occurrence_braided_theorem_application_authority",
    "category_reference_role_change_authority",
    "exact_presentation_capability_authority",
    "category_mapping_authority",
    "category_equivalence_authority",
    "external_known_match_authority",
)

_FALSE_AUTHORITIES = (
    "source_correctness_authority",
    "ribbon_equivalence_authority",
    "umtc_equivalence_authority",
    "candidate_occurrence_join_authority",
    "discover_overlay_authority",
    "three_database_disposition_authority",
    "three_database_unmatched_verdict_authority",
    "external_error_authority",
    "novelty_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
    "census_authority",
    "scientific_authority",
    "standalone_durable_authority",
    "focused_synthetic_application_authority",
)

_EXPECTED_LEVEL_ONE_SPEC = {
    "F": {
        "1|1|1|1|0|0|1|1|1|1": {"rat": [-1, 1]},
    },
    "N": [
        ["0", "0", "0", 1],
        ["0", "1", "1", 1],
        ["1", "0", "1", 1],
        ["1", "1", "0", 1],
    ],
    "R": {
        "1|1|0|1|1": {
            "coeffs": [1, 0, 1],
            "root_index": 2,
            "root_order": "real_imag_lex_exact@v1",
        },
    },
    "cat": "scalar-a1-release-remint",
    "indexing": "multiplicity@v2",
    "labels": ["0", "1"],
    "multiplicity_free": True,
    "ring": "complete-logical-presentation",
    "schema": "spec@v3",
    "unit": "0",
    "unrecognised": [],
}
_EXPECTED_LEVEL_ONE_BRAIDED_ID = (
    "CRI2-sha256-a4accaf13475d8424b3197ef911073320f7ab1c1e246ce33391605f4f6e37545")
_EXPECTED_LEVEL_ONE_BRAIDED_ID_SHA256 = (
    "e73c554bc717885abb0d8215c825a90e9d6466f3ae43b81532471f2404b3f01b")


class ExternalA1ExactPresentationTheoremMatchRejected(ValueError):
    """The theorem application disagreed with exact evidence."""


class ExternalA1ExactPresentationTheoremMatchUnavailable(RuntimeError):
    """Required exact bytes or a production capability are unavailable."""


# Direct public callpoints and capability surfaces are captured once.  The
# guard closes only this module's direct production route.
_PRODUCTION_SCOPE_TYPE = SCOPE.FrozenThreeDatabaseReferenceScope
_PRODUCTION_SCOPE_DOCUMENT = SCOPE.FrozenThreeDatabaseReferenceScope.document
_PRODUCTION_SCOPE_RAW_BYTES = SCOPE.FrozenThreeDatabaseReferenceScope.raw_bytes
_PRODUCTION_SCOPE_REOPEN = SCOPE.reopen_reference_scope
_PRODUCTION_SCOPE_VALIDATE = SCOPE.validate_reference_scope
_PRODUCTION_A1_TYPE = A1.CausalA1VerifiedCategoryHandoffExecution
_PRODUCTION_A1_RESULT = A1.CausalA1VerifiedCategoryHandoffExecution.result
_PRODUCTION_A1_ARTIFACT_IDS = (
    A1.CausalA1VerifiedCategoryHandoffExecution.artifact_ids)
_PRODUCTION_A1_ARTIFACT_BYTES = (
    A1.CausalA1VerifiedCategoryHandoffExecution.artifact_bytes)
_PRODUCTION_A1_VALIDATE_EXECUTION = A1.validate_execution
_PRODUCTION_A1_VALIDATE_RESULT = A1.validate_result
_PRODUCTION_A1_RESULT_REFERENCE = A1.result_reference
_PRODUCTION_DECISION_BUILD = DECISION.build_decision_candidate
_PRODUCTION_DECISION_REQUIRE = DECISION.require_approved_bridge
_PRODUCTION_COMMON_VALIDATE_MEMBER = COMMON.validate_member
_PRODUCTION_MEMBER_REFERENCE = COMMON.member_reference
_PRODUCTION_SPEC_VALIDATE = DBS.validate_spec_v3
_PRODUCTION_ARTIFACT_REFERENCE = CONTRACT.artifact_reference
_PRODUCTION_VALIDATE_ARTIFACT_REFERENCE = CONTRACT._validate_artifact_reference
_PRODUCTION_MATH_VALIDATE = COMMON.RELEASE.validate_mathematical_identity
_PRODUCTION_MEMBERSHIP_VALIDATE = (
    COMMON.RELEASE.validate_membership_with_dependencies)

_PRODUCTION_BINDINGS = (
    (SCOPE, "reopen_reference_scope", _PRODUCTION_SCOPE_REOPEN),
    (SCOPE, "validate_reference_scope", _PRODUCTION_SCOPE_VALIDATE),
    (A1, "validate_execution", _PRODUCTION_A1_VALIDATE_EXECUTION),
    (A1, "validate_result", _PRODUCTION_A1_VALIDATE_RESULT),
    (A1, "result_reference", _PRODUCTION_A1_RESULT_REFERENCE),
    (DECISION, "build_decision_candidate", _PRODUCTION_DECISION_BUILD),
    (DECISION, "require_approved_bridge", _PRODUCTION_DECISION_REQUIRE),
    (COMMON, "validate_member", _PRODUCTION_COMMON_VALIDATE_MEMBER),
    (COMMON, "member_reference", _PRODUCTION_MEMBER_REFERENCE),
    (DBS, "validate_spec_v3", _PRODUCTION_SPEC_VALIDATE),
    (CONTRACT, "artifact_reference", _PRODUCTION_ARTIFACT_REFERENCE),
    (CONTRACT, "_validate_artifact_reference",
     _PRODUCTION_VALIDATE_ARTIFACT_REFERENCE),
    (COMMON.RELEASE, "validate_mathematical_identity",
     _PRODUCTION_MATH_VALIDATE),
    (COMMON.RELEASE, "validate_membership_with_dependencies",
     _PRODUCTION_MEMBERSHIP_VALIDATE),
)


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "external A1 theorem match is not exact JSON") from exc


def _sha256(raw):
    if not isinstance(raw, bytes):
        raw = CI.canonical_bytes(raw)
    return hashlib.sha256(raw).hexdigest()


def _result_id(body):
    return RESULT_PREFIX + _sha256(
        RESULT_TAG + b"\0" + CI.canonical_bytes(body))


def _require_repository(repo):
    if not isinstance(repo, str) or not repo:
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "repository root is absent")
    root = os.path.realpath(repo)
    expected = os.path.realpath(REPO)
    if root != expected or not os.path.isdir(root):
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "theorem application requires its imported repository root")
    return root


def _require_production_callpoints():
    if any(getattr(module, name, None) is not expected
           for module, name, expected in _PRODUCTION_BINDINGS):
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "external A1 theorem production callpoint changed after import")
    if (
            SCOPE.FrozenThreeDatabaseReferenceScope is not
                _PRODUCTION_SCOPE_TYPE or
            SCOPE.FrozenThreeDatabaseReferenceScope.document is not
                _PRODUCTION_SCOPE_DOCUMENT or
            SCOPE.FrozenThreeDatabaseReferenceScope.raw_bytes is not
                _PRODUCTION_SCOPE_RAW_BYTES or
            A1.CausalA1VerifiedCategoryHandoffExecution is not
                _PRODUCTION_A1_TYPE or
            A1.CausalA1VerifiedCategoryHandoffExecution.result is not
                _PRODUCTION_A1_RESULT or
            A1.CausalA1VerifiedCategoryHandoffExecution.artifact_ids is not
                _PRODUCTION_A1_ARTIFACT_IDS or
            A1.CausalA1VerifiedCategoryHandoffExecution.artifact_bytes is not
                _PRODUCTION_A1_ARTIFACT_BYTES):
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "external A1 theorem capability surface changed after import")


def _approved_decision(root):
    try:
        return _PRODUCTION_DECISION_REQUIRE(
            _PRODUCTION_DECISION_BUILD(repo=root), repo=root)
    except (DECISION.ExternalA1ExactPresentationBridgeRejected,
            DECISION.ExternalA1ExactPresentationBridgeApprovalRequired) as exc:
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "approved external A1 theorem decision is invalid") from exc


def _validate_reference(reference, schema, label):
    try:
        _PRODUCTION_VALIDATE_ARTIFACT_REFERENCE(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            label + " is not an exact artifact reference") from exc
    if schema is not None and reference["artifact_schema"] != schema:
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            label + " changed artifact profile")
    return reference


def _load_json(loader, reference, schema, label):
    _validate_reference(reference, schema, label)
    try:
        raw = loader(reference["artifact_id"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ExternalA1ExactPresentationTheoremMatchUnavailable(
            label + " exact bytes are absent") from exc
    if not isinstance(raw, bytes):
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            label + " is not exact bytes")
    expected = _PRODUCTION_ARTIFACT_REFERENCE(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            label + " differs from its exact reference")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            label + " is not canonical exact JSON")
    return document


def _decision_binding(decision):
    raw = CI.canonical_bytes(decision)
    return {
        "schema": decision["schema"],
        "decision_id": decision["decision_id"],
        "canonical_sha256": _sha256(raw),
        "approved_theorem_binding_sha256": _sha256(
            decision["body"]["approved_theorem_binding"]),
    }


def _expected_level_one_spec_reference():
    raw = CI.canonical_bytes(_EXPECTED_LEVEL_ONE_SPEC)
    return _PRODUCTION_ARTIFACT_REFERENCE(
        "category-production-spec-v3-sha256-" + _sha256(raw),
        DBS.SPEC_V3, raw)


def _scope_binding(scope_document):
    raw = CI.canonical_bytes(scope_document)
    return {
        "schema": scope_document["schema"],
        "scope_id": scope_document["scope_id"],
        "canonical_sha256": _sha256(raw),
        "reference_occurrence_count": len(
            scope_document["body"]["reference_occurrences"]),
    }


def _target_occurrences(scope_document, decision):
    records = scope_document["body"]["reference_occurrences"]
    targets = []
    for approved in decision["body"]["decision_scope"]["source_occurrences"]:
        matches = [
            row for row in records
            if (row["source_id"], row["record_id"], row["source_locator"]) == (
                approved["source_id"], approved["record_id"],
                approved["source_locator"])
        ]
        if len(matches) != approved["scope_occurrence_cardinality_required"]:
            raise ExternalA1ExactPresentationTheoremMatchRejected(
                "approved source coordinate is not unique in the frozen scope")
        targets.append((approved, matches[0]))
    if len({row["occurrence_ordinal"] for _approved, row in targets}) != 2:
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "approved source occurrences collapsed")
    return targets


def _level_one_endpoint(a1_result, loader):
    body = a1_result["body"]
    if (
            body["levels"] != [1, 2, 3, 4] or
            body["ranks"] != [2, 3, 4, 5] or
            body["member_count"] != 4 or
            [row["level"] for row in body["members"]] != [1, 2, 3, 4]):
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "A1 handoff changed its complete four-level source scope")
    rows = [row for row in body["members"] if row["level"] == 1]
    if len(rows) != 1 or rows[0]["rank"] != 2:
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "A1 handoff lacks one exact level-one rank-two endpoint")
    row = rows[0]
    member = _PRODUCTION_COMMON_VALIDATE_MEMBER(_load_json(
        loader, row["verified_category_member"], COMMON.SCHEMA,
        "level-one lane-neutral member"))
    if _PRODUCTION_MEMBER_REFERENCE(member) != row["verified_category_member"]:
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "level-one member reference changed")
    mbody = member["body"]
    expected_joins = (
        (mbody["source_member_key"], "causal-a1/level-0001",
         "A1 member key"),
        (mbody["source_lane"], "symmetry_coordinates", "A1 source lane"),
        (mbody["simple_object_rank"], 2, "A1 simple-object rank"),
        (mbody["local_validity_assurance"], row["source_c6_member"],
         "A1 C6 join"),
        (mbody["identity_assurance"], row["source_c7_member"],
         "A1 C7 join"),
        (mbody["origin_evidence"], row["source_construction_membership"],
         "A1 construction join"),
        (mbody["fusion_membership"], row["fusion_membership"],
         "A1 fusion membership join"),
        (mbody["braided_membership"], row["braided_membership"],
         "A1 braided membership join"),
        (mbody["braided_mathematical_category_identity"],
         row["braided_mathematical_category_identity"],
         "A1 braided identity join"),
    )
    for left, right, label in expected_joins:
        if left != right:
            raise ExternalA1ExactPresentationTheoremMatchRejected(
                label + " changed")
    if (
            row["level_1_crosspath_support"] is None or
            mbody["category_level"] != "R" or
            mbody["categorical_profile"] != "braided-fusion-category@v1" or
            mbody["braided_mathematical_ruleset"] !=
                "equivalence@v1-joint-fr-gauge@2"):
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "level-one endpoint lost its joint-F/R braided profile")

    spec = _load_json(
        loader, mbody["braided_production_spec_v3"], DBS.SPEC_V3,
        "level-one complete N/F/R presentation")
    try:
        _PRODUCTION_SPEC_VALIDATE(spec)
    except Exception as exc:
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "level-one complete N/F/R presentation is invalid") from exc
    if spec != _EXPECTED_LEVEL_ONE_SPEC:
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "level-one exact N/F/R or positive braiding changed")
    if mbody["braided_production_spec_v3"] != (
            _expected_level_one_spec_reference()):
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "level-one complete N/F/R reference changed")

    fusion_membership = _load_json(
        loader, mbody["fusion_membership"], None,
        "level-one fusion membership")
    braided_membership = _load_json(
        loader, mbody["braided_membership"], None,
        "level-one braided membership")
    try:
        _PRODUCTION_MEMBERSHIP_VALIDATE(fusion_membership)
        _PRODUCTION_MEMBERSHIP_VALIDATE(
            braided_membership, fusion_parent=fusion_membership)
        _PRODUCTION_MATH_VALIDATE(
            mbody["braided_mathematical_category_identity"],
            expected_level="R")
    except (KeyError, TypeError, ValueError) as exc:
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "level-one ADR-0042 membership or identity is invalid") from exc
    braided_identity = mbody["braided_mathematical_category_identity"]
    if (
            braided_identity["id"] != _EXPECTED_LEVEL_ONE_BRAIDED_ID or
            _sha256(CI.canonical_bytes(braided_identity)) !=
                _EXPECTED_LEVEL_ONE_BRAIDED_ID_SHA256):
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "level-one ADR-0042 joint-F/R identity changed")

    return {
        "level": 1,
        "rank": 2,
        "source_c7_result": _copy_exact(body["source_c7_result"]),
        "source_c7_member": _copy_exact(row["source_c7_member"]),
        "source_c6_member": _copy_exact(row["source_c6_member"]),
        "source_primary_qualification": _copy_exact(
            row["source_primary_qualification"]),
        "source_construction_membership": _copy_exact(
            row["source_construction_membership"]),
        "verified_category_member": _copy_exact(
            row["verified_category_member"]),
        "physical_fusion_presentation": _copy_exact(
            mbody["physical_fusion_presentation"]),
        "physical_braided_presentation": _copy_exact(
            mbody["physical_braided_presentation"]),
        "logical_n": _copy_exact(mbody["logical_n"]),
        "logical_f": _copy_exact(mbody["logical_f"]),
        "logical_r": _copy_exact(mbody["logical_r"]),
        "complete_n_f_r_presentation": _copy_exact(
            mbody["braided_production_spec_v3"]),
        "fusion_membership": _copy_exact(row["fusion_membership"]),
        "braided_membership": _copy_exact(row["braided_membership"]),
        "braided_mathematical_category_identity": _copy_exact(
            row["braided_mathematical_category_identity"]),
        "level_1_crosspath_support": _copy_exact(
            row["level_1_crosspath_support"]),
        "exact_level_one_spec_sha256": _sha256(CI.canonical_bytes(spec)),
        "positive_R_value": "+i",
        "reverse_R_value_rejected_by_joint_fr_identity": "-i",
    }


def _build_body(
        scope_document, a1_result, loader, decision, *, _factory_token=None):
    if _factory_token not in (
            _PRODUCTION_APPLICATION_FACTORY,
            _NONPRODUCTION_INJECTED_TEST_SEAM):
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "theorem application lacks its exact route capability")
    targets = _target_occurrences(scope_document, decision)
    endpoint = _level_one_endpoint(a1_result, loader)
    a1_reference = _PRODUCTION_A1_RESULT_REFERENCE(a1_result)
    theorem_hash = _sha256(decision["body"]["approved_theorem_binding"])
    receipts = []
    for receipt_ordinal, (approved, occurrence) in enumerate(targets):
        receipts.append({
            "receipt_ordinal": receipt_ordinal,
            "status": CONTROL_STATUS,
            "source_occurrence": _copy_exact(occurrence),
            "approved_role_after_decision": approved["role_after_decision"],
            "source_subject": "unextended Rep_HL(V_sl2,1)",
            "wzw_realization": "simply-connected SU(2)_1",
            "source_locator_encodes_global_form": False,
            "equivalence_notion": (
                "braided fusion category equivalence under "
                "equivalence@v1-joint-fr-gauge@2"),
            "common_mode_group": COMMON_MODE_GROUP,
            "independent_scientific_corroboration": False,
            "approved_decision_id": decision["decision_id"],
            "approved_theorem_binding_sha256": theorem_hash,
            "target_complete_n_f_r_presentation": _copy_exact(
                endpoint["complete_n_f_r_presentation"]),
            "target_physical_braided_presentation": _copy_exact(
                endpoint["physical_braided_presentation"]),
            "target_source_c6_member": _copy_exact(
                endpoint["source_c6_member"]),
            "target_source_c7_member": _copy_exact(
                endpoint["source_c7_member"]),
            "target_source_construction_membership": _copy_exact(
                endpoint["source_construction_membership"]),
            "target_braided_membership": _copy_exact(
                endpoint["braided_membership"]),
            "target_braided_mathematical_category_identity": _copy_exact(
                endpoint["braided_mathematical_category_identity"]),
            "ribbon_equivalence_claimed": False,
            "umtc_equivalence_claimed": False,
        })

    return {
        "activation": "nonproduction-focused-control",
        "authority": SERIALIZED_AUTHORITY,
        "status": CONTROL_STATUS,
        "production_capabilities_consumed": False,
        "approved_decision": _decision_binding(decision),
        "frozen_scope": _scope_binding(scope_document),
        "validated_a1_handoff": {
            "result": _copy_exact(a1_reference),
            "endpoint": endpoint,
        },
        "match_receipts": receipts,
        "match_receipt_count": 2,
        "source_occurrence_multiplicity_preserved": True,
        "common_mode_group": COMMON_MODE_GROUP,
        "independent_scientific_corroboration_count": 0,
        "candidate_occurrence_joined": False,
        "candidate_dossier_reference": None,
        "candidate_join_p0_successor":
            "CONTENT_BOUND_CANDIDATE_OCCURRENCE_JOIN_REQUIRED",
        "topology": {
            "frozen_scope_reopen_or_focused_validation_count": 1,
            "a1_handoff_validation_or_focused_result_validation_count": 1,
            "theorem_application_receipt_count": 2,
            "post_handoff_candidate_c4_execution_count": 0,
            "post_handoff_candidate_c5_execution_count": 0,
            "post_handoff_candidate_julia_sp2_execution_count": 0,
            "post_handoff_a1_construction_execution_count": 0,
        },
        **{field: False for field in _MATCH_AUTHORITIES},
        **{field: False for field in _FALSE_AUTHORITIES},
    }


@lru_cache(maxsize=1)
def _schema_validator():
    try:
        with open(SCHEMA_PATH, "rb") as handle:
            schema = CI.loads_exact_json(handle.read().decode("utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, UnicodeDecodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise ExternalA1ExactPresentationTheoremMatchUnavailable(
            "external A1 theorem-match schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def validate_result(document, *, repo=REPO):
    _require_production_callpoints()
    root = _require_repository(repo)
    exact = _copy_exact(document)
    try:
        _schema_validator().validate(exact)
    except jsonschema.ValidationError as exc:
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "external A1 theorem-match schema rejected the document") from exc
    body = exact["body"]
    decision = _approved_decision(root)
    if (
            exact["schema"] != SCHEMA or
            exact["canonicalizer"] != "autotqft-exact-json@v1" or
            exact["digest_algorithm"] != "sha256" or
            exact["result_id"] != _result_id(body) or
            body["authority"] != SERIALIZED_AUTHORITY or
            body["activation"] != "nonproduction-focused-control" or
            body["status"] != CONTROL_STATUS or
            body["production_capabilities_consumed"] is not False or
            body["approved_decision"] != _decision_binding(decision) or
            body["match_receipt_count"] != 2 or
            len(body["match_receipts"]) != 2 or
            [row["receipt_ordinal"] for row in body["match_receipts"]] !=
                [0, 1] or
            any(row["status"] != CONTROL_STATUS
                for row in body["match_receipts"]) or
            any(row["common_mode_group"] != COMMON_MODE_GROUP
                for row in body["match_receipts"]) or
            any(row["independent_scientific_corroboration"] is not False
                for row in body["match_receipts"]) or
            body["candidate_occurrence_joined"] is not False or
            body["candidate_dossier_reference"] is not None or
            body["candidate_join_p0_successor"] !=
                "CONTENT_BOUND_CANDIDATE_OCCURRENCE_JOIN_REQUIRED" or
            body["source_occurrence_multiplicity_preserved"] is not True or
            body["independent_scientific_corroboration_count"] != 0 or
            any(body[field] is not False for field in _MATCH_AUTHORITIES) or
            any(body[field] is not False for field in _FALSE_AUTHORITIES)):
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "external A1 theorem match crossed its exact authority boundary")
    endpoint = body["validated_a1_handoff"]["endpoint"]
    if (
            endpoint["level"] != 1 or endpoint["rank"] != 2 or
            endpoint["positive_R_value"] != "+i" or
            endpoint["reverse_R_value_rejected_by_joint_fr_identity"] != "-i" or
            endpoint["complete_n_f_r_presentation"] !=
                _expected_level_one_spec_reference() or
            endpoint["braided_mathematical_category_identity"].get("id") !=
                _EXPECTED_LEVEL_ONE_BRAIDED_ID or
            _sha256(CI.canonical_bytes(
                endpoint["braided_mathematical_category_identity"])) !=
                _EXPECTED_LEVEL_ONE_BRAIDED_ID_SHA256):
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "external A1 theorem match changed its level or braiding")
    for reference, schema, label in (
            (body["validated_a1_handoff"]["result"], A1.SCHEMA,
             "A1 handoff result"),
            (endpoint["source_c7_result"], A1.C7.SCHEMA,
             "source C7 result"),
            (endpoint["source_c7_member"], A1.C7.MEMBER_SCHEMA,
             "source C7 member"),
            (endpoint["source_c6_member"], A1.C6.MEMBER_SCHEMA,
             "source C6 member"),
            (endpoint["source_primary_qualification"],
             A1.PRIMARY.QUALIFICATION_SCHEMA, "source primary qualification"),
            (endpoint["source_construction_membership"],
             A1.CONSTRUCTION.MEMBERSHIP_SCHEMA,
             "source construction membership"),
            (endpoint["verified_category_member"], COMMON.SCHEMA,
             "lane-neutral member"),
            (endpoint["physical_fusion_presentation"],
             "complete-exact-nf-presentation@v1", "physical F"),
            (endpoint["physical_braided_presentation"],
             "complete-exact-nfr-presentation@v1", "physical R"),
            (endpoint["logical_n"], COMMON.N_ARTIFACT.LOGICAL_SCHEMA,
             "logical N"),
            (endpoint["logical_f"], COMMON.F_ARTIFACT.LOGICAL_SCHEMA,
             "logical F"),
            (endpoint["logical_r"], COMMON.R_ARTIFACT.LOGICAL_SCHEMA,
             "logical R"),
            (endpoint["complete_n_f_r_presentation"], DBS.SPEC_V3,
             "complete N/F/R"),
            (endpoint["fusion_membership"], COMMON.RELEASE.MEMBERSHIP_SCHEMA,
             "fusion membership"),
            (endpoint["braided_membership"], COMMON.RELEASE.MEMBERSHIP_SCHEMA,
             "braided membership"),
            (endpoint["level_1_crosspath_support"],
             "symmetry-category-crosspath-replay@v1", "level-one crosspath")):
        _validate_reference(reference, schema, label)
    if endpoint["exact_level_one_spec_sha256"] != _sha256(
            CI.canonical_bytes(_EXPECTED_LEVEL_ONE_SPEC)):
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "level-one complete N/F/R digest changed")
    try:
        _PRODUCTION_MATH_VALIDATE(
            endpoint["braided_mathematical_category_identity"],
            expected_level="R")
    except (KeyError, TypeError, ValueError) as exc:
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "external A1 target braided identity is invalid") from exc
    approved_rows = decision["body"]["decision_scope"]["source_occurrences"]
    theorem_hash = _sha256(decision["body"]["approved_theorem_binding"])
    for receipt, approved in zip(body["match_receipts"], approved_rows):
        occurrence = receipt["source_occurrence"]
        if (
                receipt["target_braided_mathematical_category_identity"] !=
                    endpoint["braided_mathematical_category_identity"] or
                receipt["target_complete_n_f_r_presentation"] !=
                    endpoint["complete_n_f_r_presentation"] or
                receipt["target_physical_braided_presentation"] !=
                    endpoint["physical_braided_presentation"] or
                receipt["target_source_c6_member"] !=
                    endpoint["source_c6_member"] or
                receipt["target_source_c7_member"] !=
                    endpoint["source_c7_member"] or
                receipt["target_source_construction_membership"] !=
                    endpoint["source_construction_membership"] or
                receipt["target_braided_membership"] !=
                    endpoint["braided_membership"] or
                receipt["approved_role_after_decision"] !=
                    approved["role_after_decision"] or
                receipt["approved_decision_id"] != decision["decision_id"] or
                receipt["approved_theorem_binding_sha256"] != theorem_hash or
                receipt["source_locator_encodes_global_form"] is not False or
                receipt["ribbon_equivalence_claimed"] is not False or
                receipt["umtc_equivalence_claimed"] is not False or
                not isinstance(occurrence["occurrence_ordinal"], int) or
                isinstance(occurrence["occurrence_ordinal"], bool)):
            raise ExternalA1ExactPresentationTheoremMatchRejected(
                "occurrence theorem receipt differs from its exact endpoint")
    triples = [
        (row["source_occurrence"]["source_id"],
         row["source_occurrence"]["record_id"],
         row["source_occurrence"]["source_locator"])
        for row in body["match_receipts"]]
    expected_triples = [
        (row["source_id"], row["record_id"], row["source_locator"])
        for row in decision["body"]["decision_scope"]["source_occurrences"]]
    if triples != expected_triples:
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "theorem receipts changed their exact source coordinates")
    topology = body["topology"]
    if any(isinstance(value, bool) or not isinstance(value, int) or value < 0
           for value in topology.values()) or topology != {
            "frozen_scope_reopen_or_focused_validation_count": 1,
            "a1_handoff_validation_or_focused_result_validation_count": 1,
            "theorem_application_receipt_count": 2,
            "post_handoff_candidate_c4_execution_count": 0,
            "post_handoff_candidate_c5_execution_count": 0,
            "post_handoff_candidate_julia_sp2_execution_count": 0,
            "post_handoff_a1_construction_execution_count": 0,
    }:
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "theorem application topology changed")
    return exact


def _document(body, *, repo):
    document = {
        "schema": SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "result_id": _result_id(body),
        "body": body,
    }
    return validate_result(document, repo=repo)


def _validated_production_application(scope_path, a1_execution, root):
    """Reopen and validate the exact causal parents once for one application."""
    _require_production_callpoints()
    if type(a1_execution) is not _PRODUCTION_A1_TYPE:
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "theorem application requires the exact process-local A1 handoff")
    decision = _approved_decision(root)
    try:
        scope = _PRODUCTION_SCOPE_REOPEN(scope_path, repo=root)
    except (OSError, SCOPE.ThreeDatabaseReferenceScopeUnavailable) as exc:
        raise ExternalA1ExactPresentationTheoremMatchUnavailable(
            "frozen three-database scope is unavailable") from exc
    except SCOPE.ThreeDatabaseReferenceScopeRejected as exc:
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "frozen three-database scope is invalid") from exc
    if type(scope) is not _PRODUCTION_SCOPE_TYPE:
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "scope reopen did not return the exact frozen capability")
    scope_document = _PRODUCTION_SCOPE_DOCUMENT.__get__(
        scope, _PRODUCTION_SCOPE_TYPE)
    scope_raw = _PRODUCTION_SCOPE_RAW_BYTES.__get__(
        scope, _PRODUCTION_SCOPE_TYPE)
    if CI.canonical_bytes(scope_document) != scope_raw:
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "reopened scope capability changed its exact bytes")
    try:
        a1_result = _PRODUCTION_A1_VALIDATE_EXECUTION(a1_execution)
    except (KeyError, TypeError, ValueError, RuntimeError) as exc:
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "process-local A1 handoff validation failed") from exc
    loader = lambda artifact_id: _PRODUCTION_A1_ARTIFACT_BYTES(
        a1_execution, artifact_id)
    body = _build_body(
        scope_document, a1_result, loader, decision,
        _factory_token=_PRODUCTION_APPLICATION_FACTORY)
    return _document(body, repo=root), scope_raw


class ExternalA1ExactPresentationTheoremMatchExecution:
    """Sealed process-local authority for one exact theorem application.

    ``result`` is intentionally a nonauthoritative serialized control.  A
    consumer obtains theorem-match authority only by requiring this exact
    capability and calling :func:`validate_execution`.
    """

    __slots__ = (
        "_scope_path", "_scope_raw", "_a1_execution", "_result_raw",
        "_repo", "_sealed")

    def __init__(
            self, scope_path, scope_raw, a1_execution, result, *, repo,
            _factory_token=None):
        if _factory_token is not _PRODUCTION_APPLICATION_FACTORY:
            raise ExternalA1ExactPresentationTheoremMatchRejected(
                "theorem-match execution lacks its exact factory")
        root = _require_repository(repo)
        if (
                type(a1_execution) is not _PRODUCTION_A1_TYPE or
                not isinstance(scope_raw, bytes)):
            raise ExternalA1ExactPresentationTheoremMatchRejected(
                "theorem-match execution lacks its exact causal parents")
        exact = validate_result(result, repo=root)
        try:
            scope_document = CI.loads_exact_json(scope_raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise ExternalA1ExactPresentationTheoremMatchRejected(
                "theorem-match execution scope bytes are invalid") from exc
        if (
                CI.canonical_bytes(scope_document) != scope_raw or
                exact["body"]["frozen_scope"] !=
                    _scope_binding(scope_document)):
            raise ExternalA1ExactPresentationTheoremMatchRejected(
                "theorem-match execution scope binding changed")
        object.__setattr__(self, "_scope_path", os.path.realpath(scope_path))
        object.__setattr__(self, "_scope_raw", bytes(scope_raw))
        object.__setattr__(self, "_a1_execution", a1_execution)
        object.__setattr__(self, "_result_raw", CI.canonical_bytes(exact))
        object.__setattr__(self, "_repo", root)
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("theorem-match executions are immutable")

    def __reduce__(self):
        raise TypeError("theorem-match executions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("theorem-match executions are process-local")

    @property
    def result(self):
        return validate_result(CI.loads_exact_json(
            self._result_raw.decode("utf-8")), repo=self._repo)

    @property
    def authority(self):
        return AUTHORITY

    @property
    def match_status(self):
        return MATCH_STATUS


def apply_exact_presentation_theorem(scope_path, a1_execution, *, repo=REPO):
    """Return the sealed process-local braided theorem-match capability."""
    root = _require_repository(repo)
    result, scope_raw = _validated_production_application(
        scope_path, a1_execution, root)
    return ExternalA1ExactPresentationTheoremMatchExecution(
        scope_path, scope_raw, a1_execution, result, repo=root,
        _factory_token=_PRODUCTION_APPLICATION_FACTORY)


def validate_execution(execution):
    """Replay the scope/A1 causal chain and retain process-local authority."""
    _require_production_callpoints()
    if (
            type(execution) is not
                ExternalA1ExactPresentationTheoremMatchExecution or
            execution._sealed is not True):
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "theorem-match validation requires its sealed capability")
    root = _require_repository(execution._repo)
    expected, scope_raw = _validated_production_application(
        execution._scope_path, execution._a1_execution, root)
    if (
            scope_raw != execution._scope_raw or
            CI.canonical_bytes(expected) != execution._result_raw):
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "theorem-match capability differs from its exact causal parents")
    return execution


def _nonproduction_apply_validated_documents(
        scope_document, a1_result, artifact_bytes, *, repo=REPO,
        _test_token=None):
    """Private focused seam; it can never emit match authority."""
    if _test_token is not _NONPRODUCTION_INJECTED_TEST_SEAM:
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "synthetic theorem application lacks its private test capability")
    _require_production_callpoints()
    root = _require_repository(repo)
    try:
        scope_exact = _PRODUCTION_SCOPE_VALIDATE(scope_document, repo=root)
        a1_exact = _PRODUCTION_A1_VALIDATE_RESULT(a1_result)
    except (KeyError, TypeError, ValueError, RuntimeError) as exc:
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "focused theorem input validation failed") from exc
    if not isinstance(artifact_bytes, dict):
        raise ExternalA1ExactPresentationTheoremMatchRejected(
            "focused theorem artifacts are not exact byte bindings")
    decision = _approved_decision(root)
    body = _build_body(
        scope_exact, a1_exact, artifact_bytes.__getitem__, decision,
        _factory_token=_NONPRODUCTION_INJECTED_TEST_SEAM)
    return _document(body, repo=root)
