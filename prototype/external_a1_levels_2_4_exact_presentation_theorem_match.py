"""Apply the approved A1 levels 2--4 braided theorem bridge.

The public route consumes one frozen 3DB scope and one exact process-local A1
handoff.  It reopens/validates those parents once, preserves all six external
occurrences, and returns a sealed process-local theorem capability.  The
serialized result is deliberately a nonauthoritative control and cannot be
promoted by reminting its JSON.

No candidate occurrence is joined here.  The route reruns no construction,
C4, C5, or Julia SP2 algebra and grants no ribbon, database-disposition,
novelty, admission, release, writer, or product authority.
"""

from functools import lru_cache
import hashlib
import os

import jsonschema

import canonical_identity as CI
import db_schema as DBS
import external_a1_levels_2_4_exact_presentation_bridge_decision as DECISION
import solver_verifier_causal_symmetry_a1_verified_category_adapter as A1
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_verified_category as COMMON
import solver_verifier_three_database_reference_scope as SCOPE


SCHEMA = (
    "external-a1-levels-2-4-exact-presentation-theorem-match@v1-candidate")
AUTHORITY = (
    "six_occurrence_three_level_braided_exact_presentation_theorem_match_"
    "no_candidate_overlay_no_ribbon_no_disposition")
SERIALIZED_AUTHORITY = (
    "nonauthoritative_a1_levels_2_4_theorem_application_control_"
    "process_local_execution_required")
RESULT_PREFIX = "external-a1-levels-2-4-theorem-match-sha256:"
RESULT_TAG = b"autotqft-external-a1-levels-2-4-theorem-match@v1-candidate"
MATCH_STATUS = "EXACT_PRESENTATION_THEOREM_MATCH"
CONTROL_STATUS = "NONPRODUCTION_EXACT_PRESENTATION_THEOREM_CONTROL"
_LEVELS = (2, 3, 4)
_RANKS = (3, 4, 5)

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "external_a1_levels_2_4_exact_presentation_theorem_match_"
    "v1_candidate.schema.json")

_NONPRODUCTION_INJECTED_TEST_SEAM = object()
_PRODUCTION_APPLICATION_FACTORY = object()

_MATCH_AUTHORITIES = (
    "exact_six_occurrence_braided_theorem_application_authority",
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


class ExternalA1LevelsTwoThroughFourTheoremMatchRejected(ValueError):
    """The theorem application disagreed with exact evidence."""


class ExternalA1LevelsTwoThroughFourTheoremMatchUnavailable(RuntimeError):
    """Required exact bytes or a production capability are unavailable."""


# Capture the complete direct public route once.  Replacement module
# attributes are rejected before the replacement callable can run.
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
_PRODUCTION_SP2_VALIDATE = COMMON.K2.validate_spine_identity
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
    (COMMON.K2, "validate_spine_identity", _PRODUCTION_SP2_VALIDATE),
    (COMMON.RELEASE, "validate_membership_with_dependencies",
     _PRODUCTION_MEMBERSHIP_VALIDATE),
)


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "A1 levels 2--4 theorem match is not exact JSON") from exc


def _sha256(value):
    raw = value if isinstance(value, bytes) else CI.canonical_bytes(value)
    return hashlib.sha256(raw).hexdigest()


def _result_id(body):
    return RESULT_PREFIX + _sha256(
        RESULT_TAG + b"\0" + CI.canonical_bytes(body))


def _require_repository(repo):
    if not isinstance(repo, str) or not repo:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "repository root is absent")
    root = os.path.realpath(repo)
    if root != os.path.realpath(REPO) or not os.path.isdir(root):
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "theorem application requires its imported repository root")
    return root


def _require_production_callpoints():
    if any(getattr(module, name, None) is not expected
           for module, name, expected in _PRODUCTION_BINDINGS):
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "A1 levels 2--4 theorem production callpoint changed")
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
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "A1 levels 2--4 theorem capability surface changed")


def _approved_decision(root):
    try:
        return _PRODUCTION_DECISION_REQUIRE(
            _PRODUCTION_DECISION_BUILD(repo=root), repo=root)
    except (DECISION.ExternalA1LevelsTwoThroughFourBridgeRejected,
            DECISION.ExternalA1LevelsTwoThroughFourBridgeApprovalRequired) as exc:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "approved A1 levels 2--4 decision is invalid") from exc


def _validate_reference(reference, schema, label):
    try:
        _PRODUCTION_VALIDATE_ARTIFACT_REFERENCE(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            label + " is not an exact artifact reference") from exc
    if schema is not None and reference["artifact_schema"] != schema:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            label + " changed artifact profile")
    return reference


def _load_json(loader, reference, schema, label):
    _validate_reference(reference, schema, label)
    try:
        raw = loader(reference["artifact_id"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchUnavailable(
            label + " exact bytes are absent") from exc
    if not isinstance(raw, bytes):
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            label + " is not exact bytes")
    expected = _PRODUCTION_ARTIFACT_REFERENCE(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            label + " differs from its exact reference")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            label + " is not canonical exact JSON")
    return document, raw


def _decision_binding(decision):
    raw = CI.canonical_bytes(decision)
    return {
        "schema": decision["schema"],
        "decision_id": decision["decision_id"],
        "canonical_sha256": _sha256(raw),
        "approved_theorem_binding_sha256": _sha256(
            decision["body"]["approved_theorem_binding"]),
    }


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
            if (
                row["source_id"], row["record_id"], row["source_locator"],
                row["occurrence_ordinal"]
            ) == (
                approved["source_id"], approved["record_id"],
                approved["source_locator"],
                approved["scope_occurrence_ordinal"]
            )
        ]
        if len(matches) != approved["scope_occurrence_cardinality_required"]:
            raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
                "approved source coordinate/ordinal is not unique in scope")
        targets.append((approved, matches[0]))
    ordinals = [row["occurrence_ordinal"] for _approved, row in targets]
    if len(targets) != 6 or len(set(ordinals)) != 6:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "approved A1 levels 2--4 source occurrences collapsed")
    return targets


def _endpoint(a1_result, loader, specialization):
    body = a1_result["body"]
    if (
            body["levels"] != [1, 2, 3, 4] or
            body["ranks"] != [2, 3, 4, 5] or
            body["member_count"] != 4 or
            [row["level"] for row in body["members"]] != [1, 2, 3, 4]):
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "A1 handoff changed its complete four-level source scope")
    level = specialization["level"]
    rank = specialization["rank"]
    rows = [row for row in body["members"] if row["level"] == level]
    if len(rows) != 1 or rows[0]["rank"] != rank:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "A1 handoff lacks one exact requested level/rank endpoint")
    row = rows[0]
    member, _member_raw = _load_json(
        loader, row["verified_category_member"], COMMON.SCHEMA,
        "A1 level-%d lane-neutral member" % level)
    member = _PRODUCTION_COMMON_VALIDATE_MEMBER(member)
    if _PRODUCTION_MEMBER_REFERENCE(member) != row["verified_category_member"]:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "A1 level-%d member reference changed" % level)
    mbody = member["body"]
    expected_joins = (
        (mbody["source_member_key"], "causal-a1/level-%04d" % level,
         "member key"),
        (mbody["source_lane"], "symmetry_coordinates", "source lane"),
        (mbody["simple_object_rank"], rank, "simple-object rank"),
        (mbody["local_validity_assurance"], row["source_c6_member"],
         "C6 join"),
        (mbody["identity_assurance"], row["source_c7_member"], "C7 join"),
        (mbody["origin_evidence"], row["source_construction_membership"],
         "construction join"),
        (mbody["fusion_membership"], row["fusion_membership"],
         "fusion membership join"),
        (mbody["braided_membership"], row["braided_membership"],
         "braided membership join"),
        (mbody["braided_mathematical_category_identity"],
         row["braided_mathematical_category_identity"],
         "braided identity join"),
    )
    for left, right, label in expected_joins:
        if left != right:
            raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
                "A1 level-%d %s changed" % (level, label))
    if (
            row["level_1_crosspath_support"] is not None or
            mbody["category_level"] != "R" or
            mbody["categorical_profile"] != "braided-fusion-category@v1" or
            mbody["braided_mathematical_ruleset"] !=
                "equivalence@v1-joint-fr-gauge@2" or
            mbody["braided_source_sp2_identity"].get("id") !=
                specialization["expected_internal_sp2_r_identity"] or
            mbody["braided_mathematical_category_identity"].get("id") !=
                specialization[
                    "expected_internal_braided_category_identity"]):
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "A1 endpoint lost its exact positive joint-F/R profile")

    spec, spec_raw = _load_json(
        loader, mbody["braided_production_spec_v3"], DBS.SPEC_V3,
        "A1 level-%d complete N/F/R presentation" % level)
    try:
        _PRODUCTION_SPEC_VALIDATE(spec)
    except Exception as exc:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "A1 complete N/F/R presentation is invalid") from exc
    if _sha256(spec_raw) != specialization[
            "expected_internal_complete_n_f_r_sha256"]:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "A1 complete N/F/R endpoint changed")
    fusion_membership, _ = _load_json(
        loader, mbody["fusion_membership"], None,
        "A1 level-%d fusion membership" % level)
    braided_membership, _ = _load_json(
        loader, mbody["braided_membership"], None,
        "A1 level-%d braided membership" % level)
    try:
        _PRODUCTION_MEMBERSHIP_VALIDATE(fusion_membership)
        _PRODUCTION_MEMBERSHIP_VALIDATE(
            braided_membership, fusion_parent=fusion_membership)
        _PRODUCTION_MATH_VALIDATE(
            mbody["braided_mathematical_category_identity"],
            expected_level="R")
    except (KeyError, TypeError, ValueError) as exc:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "A1 ADR-0042 membership or braided identity is invalid") from exc

    return {
        "level": level,
        "rank": rank,
        "q_repository": specialization["q"],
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
        "source_sp2_r_identity": _copy_exact(
            mbody["braided_source_sp2_identity"]),
        "braided_mathematical_category_identity": _copy_exact(
            row["braided_mathematical_category_identity"]),
        "level_1_crosspath_support": None,
        "complete_n_f_r_sha256": _sha256(spec_raw),
        "positive_chirality": True,
        "reverse_or_conjugate_braiding_matched": False,
    }


def _build_body(
        scope_document, a1_result, loader, decision, *, _factory_token=None):
    if _factory_token not in {
            _PRODUCTION_APPLICATION_FACTORY,
            _NONPRODUCTION_INJECTED_TEST_SEAM}:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "theorem application lacks its exact route capability")
    targets = _target_occurrences(scope_document, decision)
    specializations = decision["body"]["decision_scope"][
        "level_specializations"]
    endpoints = {
        row["level"]: _endpoint(a1_result, loader, row)
        for row in specializations
    }
    theorem_hash = _sha256(decision["body"]["approved_theorem_binding"])
    receipts = []
    for receipt_ordinal, (approved, occurrence) in enumerate(targets):
        level = approved["level"]
        endpoint = endpoints[level]
        receipts.append({
            "receipt_ordinal": receipt_ordinal,
            "level": level,
            "status": CONTROL_STATUS,
            "source_occurrence": _copy_exact(occurrence),
            "approved_role_after_decision": approved["role_after_decision"],
            "source_subject": "unextended Rep_HL(V_sl2,%d)" % level,
            "wzw_realization": "simply-connected SU(2)_%d" % level,
            "source_locator_encodes_global_form_or_chirality": False,
            "equivalence_notion": (
                "braided fusion category equivalence under "
                "equivalence@v1-joint-fr-gauge@2"),
            "common_mode_group": approved["common_mode_group"],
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
            "target_source_sp2_r_identity": _copy_exact(
                endpoint["source_sp2_r_identity"]),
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
            "result": _copy_exact(_PRODUCTION_A1_RESULT_REFERENCE(a1_result)),
            "levels": list(_LEVELS),
            "endpoints": [endpoints[level] for level in _LEVELS],
        },
        "match_receipts": receipts,
        "match_receipt_count": 6,
        "matched_levels": list(_LEVELS),
        "source_occurrence_multiplicity_preserved": True,
        "common_mode_groups": [
            "kac-derived-a1-level-%d" % level for level in _LEVELS],
        "independent_scientific_corroboration_count": 0,
        "candidate_occurrence_joined": False,
        "candidate_dossier_reference": None,
        "candidate_join_p0_successor":
            "CONTENT_BOUND_CANDIDATE_OCCURRENCE_JOIN_REQUIRED",
        "topology": {
            "frozen_scope_reopen_or_focused_validation_count": 1,
            "a1_handoff_validation_or_focused_result_validation_count": 1,
            "theorem_application_receipt_count": 6,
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
        raise ExternalA1LevelsTwoThroughFourTheoremMatchUnavailable(
            "A1 levels 2--4 theorem-match schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def validate_result(document, *, repo=REPO):
    _require_production_callpoints()
    root = _require_repository(repo)
    exact = _copy_exact(document)
    try:
        _schema_validator().validate(exact)
    except jsonschema.ValidationError as exc:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "A1 levels 2--4 theorem-match schema rejected result") from exc
    body = exact["body"]
    decision = _approved_decision(root)
    endpoints = body["validated_a1_handoff"]["endpoints"]
    receipts = body["match_receipts"]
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
            body["matched_levels"] != list(_LEVELS) or
            body["validated_a1_handoff"]["levels"] != list(_LEVELS) or
            [row["level"] for row in endpoints] != list(_LEVELS) or
            [row["rank"] for row in endpoints] != list(_RANKS) or
            body["match_receipt_count"] != 6 or len(receipts) != 6 or
            [row["receipt_ordinal"] for row in receipts] != list(range(6)) or
            [row["level"] for row in receipts] != [2, 2, 3, 3, 4, 4] or
            any(row["status"] != CONTROL_STATUS for row in receipts) or
            any(row["independent_scientific_corroboration"] is not False
                for row in receipts) or
            body["common_mode_groups"] != [
                "kac-derived-a1-level-2", "kac-derived-a1-level-3",
                "kac-derived-a1-level-4"] or
            body["candidate_occurrence_joined"] is not False or
            body["candidate_dossier_reference"] is not None or
            body["candidate_join_p0_successor"] !=
                "CONTENT_BOUND_CANDIDATE_OCCURRENCE_JOIN_REQUIRED" or
            body["source_occurrence_multiplicity_preserved"] is not True or
            body["independent_scientific_corroboration_count"] != 0 or
            any(body[field] is not False for field in _MATCH_AUTHORITIES) or
            any(body[field] is not False for field in _FALSE_AUTHORITIES)):
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "A1 levels 2--4 theorem match crossed its authority boundary")

    specializations = decision["body"]["decision_scope"][
        "level_specializations"]
    specialization_by_level = {row["level"]: row for row in specializations}
    endpoint_by_level = {row["level"]: row for row in endpoints}
    for endpoint in endpoints:
        level = endpoint["level"]
        specialization = specialization_by_level[level]
        if (
                endpoint["rank"] != specialization["rank"] or
                endpoint["q_repository"] != specialization["q"] or
                endpoint["level_1_crosspath_support"] is not None or
                endpoint["positive_chirality"] is not True or
                endpoint["reverse_or_conjugate_braiding_matched"] is not False or
                endpoint["source_sp2_r_identity"].get("id") !=
                    specialization["expected_internal_sp2_r_identity"] or
                endpoint["braided_mathematical_category_identity"].get("id") !=
                    specialization[
                        "expected_internal_braided_category_identity"] or
                endpoint["complete_n_f_r_sha256"] != specialization[
                    "expected_internal_complete_n_f_r_sha256"]):
            raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
                "A1 theorem endpoint changed level, q, or chirality")
        for reference, schema, label in (
                (endpoint["source_c7_result"], A1.C7.SCHEMA, "source C7 result"),
                (endpoint["source_c7_member"], A1.C7.MEMBER_SCHEMA,
                 "source C7 member"),
                (endpoint["source_c6_member"], A1.C6.MEMBER_SCHEMA,
                 "source C6 member"),
                (endpoint["source_primary_qualification"],
                 A1.PRIMARY.QUALIFICATION_SCHEMA, "source qualification"),
                (endpoint["source_construction_membership"],
                 A1.CONSTRUCTION.MEMBERSHIP_SCHEMA, "source construction"),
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
                (endpoint["fusion_membership"],
                 COMMON.RELEASE.MEMBERSHIP_SCHEMA, "fusion membership"),
                (endpoint["braided_membership"],
                 COMMON.RELEASE.MEMBERSHIP_SCHEMA, "braided membership")):
            _validate_reference(reference, schema, label)
        if endpoint["complete_n_f_r_sha256"] != endpoint[
                "complete_n_f_r_presentation"]["sha256"]:
            raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
                "complete N/F/R digest changed")
        try:
            _PRODUCTION_SP2_VALIDATE(
                endpoint["source_sp2_r_identity"], expected_level="R")
            _PRODUCTION_MATH_VALIDATE(
                endpoint["braided_mathematical_category_identity"],
                expected_level="R")
        except (KeyError, TypeError, ValueError) as exc:
            raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
                "target braided identity is invalid") from exc

    _validate_reference(
        body["validated_a1_handoff"]["result"], A1.SCHEMA,
        "A1 handoff result")
    if (
            len({row["source_c7_result"]["artifact_id"]
                 for row in endpoints}) != 1 or
            len({row["source_sp2_r_identity"]["id"]
                 for row in endpoints}) != 3 or
            len({row["braided_mathematical_category_identity"]["id"]
                 for row in endpoints}) != 3):
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "A1 theorem endpoints collapsed distinct exact identities")

    approved_rows = decision["body"]["decision_scope"]["source_occurrences"]
    theorem_hash = _sha256(decision["body"]["approved_theorem_binding"])
    for receipt, approved in zip(receipts, approved_rows):
        endpoint = endpoint_by_level[approved["level"]]
        occurrence = receipt["source_occurrence"]
        if (
                receipt["common_mode_group"] != approved["common_mode_group"] or
                receipt["source_subject"] !=
                    "unextended Rep_HL(V_sl2,%d)" % approved["level"] or
                receipt["wzw_realization"] !=
                    "simply-connected SU(2)_%d" % approved["level"] or
                receipt["target_braided_mathematical_category_identity"] !=
                    endpoint["braided_mathematical_category_identity"] or
                receipt["target_source_sp2_r_identity"] !=
                    endpoint["source_sp2_r_identity"] or
                receipt["target_complete_n_f_r_presentation"] !=
                    endpoint["complete_n_f_r_presentation"] or
                receipt["target_physical_braided_presentation"] !=
                    endpoint["physical_braided_presentation"] or
                receipt["target_source_c6_member"] != endpoint["source_c6_member"] or
                receipt["target_source_c7_member"] != endpoint["source_c7_member"] or
                receipt["target_source_construction_membership"] !=
                    endpoint["source_construction_membership"] or
                receipt["target_braided_membership"] !=
                    endpoint["braided_membership"] or
                receipt["approved_role_after_decision"] !=
                    approved["role_after_decision"] or
                receipt["approved_decision_id"] != decision["decision_id"] or
                receipt["approved_theorem_binding_sha256"] != theorem_hash or
                receipt["source_locator_encodes_global_form_or_chirality"]
                    is not False or
                receipt["ribbon_equivalence_claimed"] is not False or
                receipt["umtc_equivalence_claimed"] is not False or
                occurrence["occurrence_ordinal"] !=
                    approved["scope_occurrence_ordinal"] or
                isinstance(occurrence["occurrence_ordinal"], bool)):
            raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
                "occurrence receipt differs from its exact endpoint")
    triples = [
        (row["source_occurrence"]["source_id"],
         row["source_occurrence"]["record_id"],
         row["source_occurrence"]["source_locator"],
         row["source_occurrence"]["occurrence_ordinal"])
        for row in receipts
    ]
    expected_triples = [
        (row["source_id"], row["record_id"], row["source_locator"],
         row["scope_occurrence_ordinal"])
        for row in approved_rows
    ]
    if triples != expected_triples:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "theorem receipts changed exact source coordinates")
    topology = body["topology"]
    if any(isinstance(value, bool) or not isinstance(value, int) or value < 0
           for value in topology.values()) or topology != {
            "frozen_scope_reopen_or_focused_validation_count": 1,
            "a1_handoff_validation_or_focused_result_validation_count": 1,
            "theorem_application_receipt_count": 6,
            "post_handoff_candidate_c4_execution_count": 0,
            "post_handoff_candidate_c5_execution_count": 0,
            "post_handoff_candidate_julia_sp2_execution_count": 0,
            "post_handoff_a1_construction_execution_count": 0,
    }:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "theorem application topology changed")
    return exact


def _document(body, *, repo):
    return validate_result({
        "schema": SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "result_id": _result_id(body),
        "body": body,
    }, repo=repo)


def _validated_production_application(scope_path, a1_execution, root):
    """Reopen and validate the two exact causal parents once."""
    _require_production_callpoints()
    if type(a1_execution) is not _PRODUCTION_A1_TYPE:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "theorem application requires the exact process-local A1 handoff")
    decision = _approved_decision(root)
    try:
        scope = _PRODUCTION_SCOPE_REOPEN(scope_path, repo=root)
    except (OSError, SCOPE.ThreeDatabaseReferenceScopeUnavailable) as exc:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchUnavailable(
            "frozen three-database scope is unavailable") from exc
    except SCOPE.ThreeDatabaseReferenceScopeRejected as exc:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "frozen three-database scope is invalid") from exc
    if type(scope) is not _PRODUCTION_SCOPE_TYPE:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "scope reopen did not return the exact frozen capability")
    scope_document = _PRODUCTION_SCOPE_DOCUMENT.__get__(
        scope, _PRODUCTION_SCOPE_TYPE)
    scope_raw = _PRODUCTION_SCOPE_RAW_BYTES.__get__(scope, _PRODUCTION_SCOPE_TYPE)
    if CI.canonical_bytes(scope_document) != scope_raw:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "reopened scope capability changed its exact bytes")
    try:
        a1_result = _PRODUCTION_A1_VALIDATE_EXECUTION(a1_execution)
    except (KeyError, TypeError, ValueError, RuntimeError) as exc:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "process-local A1 handoff validation failed") from exc
    loader = lambda artifact_id: _PRODUCTION_A1_ARTIFACT_BYTES(
        a1_execution, artifact_id)
    body = _build_body(
        scope_document, a1_result, loader, decision,
        _factory_token=_PRODUCTION_APPLICATION_FACTORY)
    return _document(body, repo=root), scope_raw


class ExternalA1LevelsTwoThroughFourTheoremMatchExecution:
    """Sealed process-local authority for the six exact source receipts."""

    __slots__ = (
        "_scope_path", "_scope_raw", "_a1_execution", "_result_raw",
        "_repo", "_sealed")

    def __init__(
            self, scope_path, scope_raw, a1_execution, result, *, repo,
            _factory_token=None):
        if _factory_token is not _PRODUCTION_APPLICATION_FACTORY:
            raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
                "theorem execution lacks its exact factory")
        root = _require_repository(repo)
        if type(a1_execution) is not _PRODUCTION_A1_TYPE or not isinstance(
                scope_raw, bytes):
            raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
                "theorem execution lacks exact causal parents")
        exact = validate_result(result, repo=root)
        try:
            scope_document = CI.loads_exact_json(scope_raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
                "theorem execution scope bytes are invalid") from exc
        if (
                CI.canonical_bytes(scope_document) != scope_raw or
                exact["body"]["frozen_scope"] != _scope_binding(scope_document)):
            raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
                "theorem execution scope binding changed")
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

    @property
    def matched_levels(self):
        return _LEVELS


def apply_exact_presentation_theorem(scope_path, a1_execution, *, repo=REPO):
    """Return the sealed process-local braided theorem-match capability."""
    root = _require_repository(repo)
    result, scope_raw = _validated_production_application(
        scope_path, a1_execution, root)
    return ExternalA1LevelsTwoThroughFourTheoremMatchExecution(
        scope_path, scope_raw, a1_execution, result, repo=root,
        _factory_token=_PRODUCTION_APPLICATION_FACTORY)


def validate_execution(execution):
    """Replay both parents and retain process-local braided-only authority."""
    _require_production_callpoints()
    if (
            type(execution) is not
                ExternalA1LevelsTwoThroughFourTheoremMatchExecution or
            execution._sealed is not True):
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "theorem validation requires its sealed capability")
    root = _require_repository(execution._repo)
    expected, scope_raw = _validated_production_application(
        execution._scope_path, execution._a1_execution, root)
    if (
            scope_raw != execution._scope_raw or
            CI.canonical_bytes(expected) != execution._result_raw):
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "theorem capability differs from exact causal parents")
    return execution


def _nonproduction_apply_validated_documents(
        scope_document, a1_result, artifact_bytes, *, repo=REPO,
        _test_token=None):
    """Private focused seam; it can never emit match authority."""
    if _test_token is not _NONPRODUCTION_INJECTED_TEST_SEAM:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "synthetic theorem application lacks its private test capability")
    _require_production_callpoints()
    root = _require_repository(repo)
    try:
        scope_exact = _PRODUCTION_SCOPE_VALIDATE(scope_document, repo=root)
        a1_exact = _PRODUCTION_A1_VALIDATE_RESULT(a1_result)
    except (KeyError, TypeError, ValueError, RuntimeError) as exc:
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "focused theorem input validation failed") from exc
    if not isinstance(artifact_bytes, dict):
        raise ExternalA1LevelsTwoThroughFourTheoremMatchRejected(
            "focused theorem artifacts are not exact byte bindings")
    decision = _approved_decision(root)
    body = _build_body(
        scope_exact, a1_exact, artifact_bytes.__getitem__, decision,
        _factory_token=_NONPRODUCTION_INJECTED_TEST_SEAM)
    return _document(body, repo=root)
