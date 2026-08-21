"""Lane-neutral candidate handoff for one exact braided-category member.

This module owns only the common boundary between lane-specific evidence and
the existing ADR-0042 mathematical identity/membership proposition.  It
transports complete logical N/F/R bytes, remints the route-neutral F and R
mathematical identities, and builds the exact F-to-R membership parent chain.

Lane evidence, assurance receipts, and origins remain support metadata.  They
never enter either mathematical identity or ADR-0042 membership identity.
The module performs no solver, pentagon, hexagon, C6, C7, quotient, reference,
admission, release, current-view, writer, or product operation.
"""

import hashlib
import os
import re
from functools import lru_cache

import jsonschema

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_n_primary_artifact as N_ARTIFACT
import atlas_r_primary_artifact as R_ARTIFACT
import canonical_identity as CI
import db_schema as DBS
import kb_identity_v2 as K2
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_contract as CONTRACT


SCHEMA = "scientific-lane-neutral-verified-category-member@v1-candidate"
AUTHORITY = (
    "one_exact_complete_braided_presentation_content_bound_assurance_"
    "candidate_no_admission_no_release_no_reference_no_writer")
ASSURANCE_PROFILE = "candidate-two-path-c6-plus-independent-c7@v1"

MEMBER_PREFIX = "lane-neutral-verified-category-member-sha256-"
MEMBER_TAG = "autotqft-lane-neutral-verified-category-member@v1"

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_lane_neutral_verified_category_member_v1_candidate.schema.json")

_TRUE_FIELDS = (
    "complete_logical_n_f_r_bound",
    "complete_physical_n_f_r_parent_closure_bound",
    "primary_independent_composite_c6_receipts_bound",
    "exact_f_and_r_sp2_identities_bound",
    "route_neutral_mathematical_identities_reminted",
    "route_neutral_membership_parent_chain_built",
    "origin_support_retained_without_identity_effect",
    "category_algebra_not_recomputed",
)

_FALSE_FIELDS = (
    "standalone_durable_authority",
    "independent_c7_recomputed",
    "global_equivalence_quotient_authority",
    "category_admission_authority",
    "release_qualification_established",
    "release_authority",
    "own_canon_reference_authority",
    "three_database_comparison_authority",
    "novelty_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "solution_family_exhaustion_authority",
    "symmetry_family_exhaustion_authority",
    "category_rank_census_authority",
    "external_union_authority",
    "genesis_authority",
    "scientific_authority",
)

_REFERENCE_FIELDS = {
    "source_execution_root": None,
    "local_validity_assurance": None,
    "identity_assurance": None,
    "origin_evidence": None,
    "physical_fusion_presentation": "complete-exact-nf-presentation@v1",
    "physical_braided_presentation": "complete-exact-nfr-presentation@v1",
    "logical_n": N_ARTIFACT.LOGICAL_SCHEMA,
    "logical_f": F_ARTIFACT.LOGICAL_SCHEMA,
    "logical_r": R_ARTIFACT.LOGICAL_SCHEMA,
    "primary_fusion_validity_receipt": CONTRACT.RECEIPT_SCHEMA,
    "independent_fusion_validity_receipt": CONTRACT.RECEIPT_SCHEMA,
    "fusion_assurance_receipt": CONTRACT.RECEIPT_SCHEMA,
    "primary_braided_validity_receipt": CONTRACT.RECEIPT_SCHEMA,
    "independent_braided_validity_receipt": CONTRACT.RECEIPT_SCHEMA,
    "braided_assurance_receipt": CONTRACT.RECEIPT_SCHEMA,
    "fusion_production_spec_v3": DBS.SPEC_V3,
    "braided_production_spec_v3": DBS.SPEC_V3,
    "fusion_membership": RELEASE.MEMBERSHIP_SCHEMA,
    "braided_membership": RELEASE.MEMBERSHIP_SCHEMA,
}

_SOURCE_MEMBER_KEY = re.compile(r"^[a-z0-9][a-z0-9._:@/-]*$")


class LaneNeutralVerifiedCategoryRejected(ValueError):
    """The common exact member handoff failed closed."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(value):
    raw = value if isinstance(value, bytes) else CI.canonical_bytes(value)
    return hashlib.sha256(raw).hexdigest()


def _content_id(body):
    return MEMBER_PREFIX + _sha256([MEMBER_TAG, body])


@lru_cache(maxsize=1)
def _schema_validator():
    try:
        with open(SCHEMA_PATH, encoding="utf-8") as handle:
            schema = CI.loads_exact_json(handle.read())
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, ValueError, jsonschema.SchemaError) as exc:
        raise LaneNeutralVerifiedCategoryRejected(
            "lane-neutral member schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _schema_validate(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise LaneNeutralVerifiedCategoryRejected(
            "lane-neutral member schema rejected the document") from exc


def _validate_reference(reference, schema, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralVerifiedCategoryRejected(
            label + " is not an exact artifact reference") from exc
    if schema is not None and reference["artifact_schema"] != schema:
        raise LaneNeutralVerifiedCategoryRejected(label + " changed profile")
    return reference


def _same_identity(left, right, label):
    try:
        same = (
            left.get("id") == right.get("id") and
            CI.compare_identity_for_write(left, right))
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralVerifiedCategoryRejected(
            label + " is not one exact identity") from exc
    if not same:
        raise LaneNeutralVerifiedCategoryRejected(label + " identities differ")
    return left


def _logical_reference(identity, schema):
    raw = CI.canonical_bytes(identity)
    return CONTRACT.artifact_reference(identity["id"], schema, raw)


def _reference_matches_raw(reference, raw, label):
    if not isinstance(raw, bytes):
        raise LaneNeutralVerifiedCategoryRejected(label + " is not exact bytes")
    expected = CONTRACT.artifact_reference(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        raise LaneNeutralVerifiedCategoryRejected(
            label + " differs from its exact reference")
    return raw


def _load_json(artifacts, reference, label):
    try:
        raw = artifacts[reference["artifact_id"]]
        _reference_matches_raw(reference, raw, label)
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (KeyError, UnicodeDecodeError, TypeError, ValueError) as exc:
        if isinstance(exc, LaneNeutralVerifiedCategoryRejected):
            raise
        raise LaneNeutralVerifiedCategoryRejected(
            label + " is absent or not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise LaneNeutralVerifiedCategoryRejected(label + " is not canonical")
    return document


def _validate_receipt(
        artifacts, reference, *, subject, role, profile, label):
    receipt = _load_json(artifacts, reference, label)
    try:
        CONTRACT.validate_verification_receipt(receipt)
    except Exception as exc:
        raise LaneNeutralVerifiedCategoryRejected(
            label + " is not a valid exact receipt") from exc
    body = receipt["body"]
    if (
            body["subject"] != subject or
            body["verifier_role"] != role or
            body["proposition_profile"] != profile or
            body["outcome"] != "PROVED"):
        raise LaneNeutralVerifiedCategoryRejected(
            label + " changed subject, role, profile, or outcome")
    return receipt


def _validate_origin_support(values):
    if (
            not isinstance(values, list) or not values or
            values != sorted(values, key=lambda row: row["artifact_id"]) or
            len({row["artifact_id"] for row in values}) != len(values)):
        raise LaneNeutralVerifiedCategoryRejected(
            "origin support is empty, repeated, or noncanonical")
    for reference in values:
        _validate_reference(reference, None, "origin support")
    return values


def validate_member(document):
    """Validate the standalone candidate envelope, without source bytes."""
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise LaneNeutralVerifiedCategoryRejected(
            "lane-neutral member is not exact JSON") from exc
    _schema_validate(exact)
    body = exact["body"]
    if (
            exact["schema"] != SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            exact["member_id"] != _content_id(body) or
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            body["source_lane"] not in {
                "category_coordinates", "symmetry_coordinates"} or
            not _SOURCE_MEMBER_KEY.fullmatch(body["source_member_key"]) or
            body["assurance_profile"] != ASSURANCE_PROFILE or
            body["category_level"] != "R" or
            body["categorical_profile"] != "braided-fusion-category@v1" or
            body["fusion_mathematical_ruleset"] != "equivalence@v1" or
            body["braided_mathematical_ruleset"] !=
                "equivalence@v1-joint-fr-gauge@2" or
            any(body[field] is not True for field in _TRUE_FIELDS) or
            any(body[field] is not False for field in _FALSE_FIELDS)):
        raise LaneNeutralVerifiedCategoryRejected(
            "lane-neutral member crossed its candidate authority boundary")
    rank = body["simple_object_rank"]
    if isinstance(rank, bool) or not isinstance(rank, int) or rank < 1:
        raise LaneNeutralVerifiedCategoryRejected(
            "lane-neutral member has an invalid rank")
    for field, schema in _REFERENCE_FIELDS.items():
        _validate_reference(body[field], schema, "member " + field)
    _validate_origin_support(body["origin_support"])
    try:
        K2.validate_spine_identity(
            body["fusion_source_sp2_identity"], expected_level="F")
        K2.validate_spine_identity(
            body["braided_source_sp2_identity"], expected_level="R")
        RELEASE.validate_mathematical_identity(
            body["fusion_mathematical_category_identity"],
            expected_level="F")
        RELEASE.validate_mathematical_identity(
            body["braided_mathematical_category_identity"],
            expected_level="R")
    except (KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralVerifiedCategoryRejected(
            "lane-neutral member has an invalid category identity") from exc
    _same_identity(
        K2.expected_f_parent_identity(body["braided_source_sp2_identity"]),
        body["fusion_source_sp2_identity"],
        "source SP2 R-to-F projection")
    _same_identity(
        body["braided_mathematical_category_identity"]["payload"]
            ["fusion_parent_category_identity"],
        body["fusion_mathematical_category_identity"],
        "route-neutral R-to-F mathematical projection")
    based_ring = body["fusion_source_sp2_identity"]["payload"][
        "based_ring_identity"]
    if (
            based_ring["payload"]["rank"] != rank or
            len(based_ring["payload"]["labels"]) != rank):
        raise LaneNeutralVerifiedCategoryRejected(
            "member rank differs from its exact based ring")
    return exact


def member_reference(document):
    exact = validate_member(document)
    raw = CI.canonical_bytes(exact)
    return CONTRACT.artifact_reference(
        exact["member_id"], SCHEMA, raw)


def validate_member_with_artifacts(document, artifacts):
    """Replay all common exact joins without invoking category algebra."""
    exact = validate_member(document)
    if not isinstance(artifacts, dict):
        raise LaneNeutralVerifiedCategoryRejected(
            "member dependency validation requires exact artifact bytes")
    body = exact["body"]
    for field in (
            "source_execution_root", "local_validity_assurance",
            "identity_assurance", "origin_evidence"):
        reference = body[field]
        try:
            raw = artifacts[reference["artifact_id"]]
        except (KeyError, TypeError) as exc:
            raise LaneNeutralVerifiedCategoryRejected(
                field + " exact supporting bytes are absent") from exc
        _reference_matches_raw(reference, raw, field)
    for index, reference in enumerate(body["origin_support"]):
        try:
            raw = artifacts[reference["artifact_id"]]
        except (KeyError, TypeError) as exc:
            raise LaneNeutralVerifiedCategoryRejected(
                "origin support exact bytes are absent") from exc
        _reference_matches_raw(
            reference, raw, "origin support " + str(index))
    logical_n = _load_json(artifacts, body["logical_n"], "logical N")
    logical_f = _load_json(artifacts, body["logical_f"], "logical F")
    logical_r = _load_json(artifacts, body["logical_r"], "logical R")
    try:
        N_ARTIFACT.validate_logical_presentation_identity(logical_n)
        F_ARTIFACT.validate_logical_presentation_identity(logical_f)
        R_ARTIFACT.validate_logical_presentation_identity(logical_r)
    except (KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralVerifiedCategoryRejected(
            "member logical N/F/R presentation is invalid") from exc
    _same_identity(
        logical_f["payload"]["n_logical_presentation"], logical_n,
        "logical F-to-N parent")
    _same_identity(
        logical_r["payload"]["f_logical_presentation"], logical_f,
        "logical R-to-F parent")
    expected_f_spec_raw = RELEASE.canonical_spec_v3_from_logical(
        logical_f, level="F")
    expected_r_spec_raw = RELEASE.canonical_spec_v3_from_logical(
        logical_r, level="R")

    physical_f = _load_json(
        artifacts, body["physical_fusion_presentation"],
        "physical fusion presentation")
    physical_r = _load_json(
        artifacts, body["physical_braided_presentation"],
        "physical braided presentation")
    try:
        DBS.validate_spec_v3(physical_f)
        DBS.validate_spec_v3(physical_r)
    except Exception as exc:
        raise LaneNeutralVerifiedCategoryRejected(
            "member physical presentation is not exact spec@v3") from exc
    expected_f = _copy_exact(physical_r)
    expected_f["R"] = {}
    if physical_f != expected_f:
        raise LaneNeutralVerifiedCategoryRejected(
            "physical braided presentation changed its exact F parent")
    # The source presentation may use scalar@v1 keys while ADR-0042's
    # canonical production transport uses multiplicity@v2 keys, so raw whole-
    # document equality would reject the valid A1 lane on representation-only
    # metadata.  Bind the exact common N fields, then replay the public
    # lossless F/R representation transport and compare the resulting logical
    # identities.  This is byte-deterministic transport, not category algebra.
    transported_r = CI.loads_exact_json(expected_r_spec_raw.decode("utf-8"))
    if any(physical_r[field] != transported_r[field] for field in (
            "schema", "labels", "unit", "N", "multiplicity_free",
            "unrecognised")):
        raise LaneNeutralVerifiedCategoryRejected(
            "physical and logical presentations changed exact N data")
    try:
        physical_f_blob = F_ARTIFACT.blob_document_from_spec_v3(
            physical_f, logical_n)
        physical_r_blob = R_ARTIFACT.blob_document_from_spec_v3(
            physical_r, logical_f)
        physical_logical_f = F_ARTIFACT.decode_f_blob(
            CI.canonical_bytes(physical_f_blob))["logical_presentation"]
        physical_logical_r = R_ARTIFACT.decode_r_blob(
            CI.canonical_bytes(physical_r_blob))["logical_presentation"]
    except Exception as exc:
        raise LaneNeutralVerifiedCategoryRejected(
            "physical presentation failed exact logical transport") from exc
    _same_identity(
        physical_logical_f, logical_f,
        "physical-to-logical F transport")
    _same_identity(
        physical_logical_r, logical_r,
        "physical-to-logical R transport")

    f_spec_raw = artifacts.get(body["fusion_production_spec_v3"][
        "artifact_id"])
    r_spec_raw = artifacts.get(body["braided_production_spec_v3"][
        "artifact_id"])
    if (
            f_spec_raw != expected_f_spec_raw or
            r_spec_raw != expected_r_spec_raw):
        raise LaneNeutralVerifiedCategoryRejected(
            "member production spec transport changed")
    _reference_matches_raw(
        body["fusion_production_spec_v3"], f_spec_raw,
        "fusion production spec")
    _reference_matches_raw(
        body["braided_production_spec_v3"], r_spec_raw,
        "braided production spec")

    expected_f_math = RELEASE.remint_mathematical_identity(
        body["fusion_source_sp2_identity"], logical_f, f_spec_raw)
    expected_r_math = RELEASE.remint_mathematical_identity(
        body["braided_source_sp2_identity"], logical_r, r_spec_raw,
        fusion_parent=expected_f_math)
    _same_identity(
        body["fusion_mathematical_category_identity"], expected_f_math,
        "fusion mathematical remint")
    _same_identity(
        body["braided_mathematical_category_identity"], expected_r_math,
        "braided mathematical remint")

    fusion_membership = _load_json(
        artifacts, body["fusion_membership"], "fusion membership")
    braided_membership = _load_json(
        artifacts, body["braided_membership"], "braided membership")
    try:
        RELEASE.validate_membership_with_dependencies(fusion_membership)
        RELEASE.validate_membership_with_dependencies(
            braided_membership, fusion_parent=fusion_membership)
    except (KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralVerifiedCategoryRejected(
            "route-neutral membership parent chain is invalid") from exc
    if (
            RELEASE.membership_reference(fusion_membership) !=
                body["fusion_membership"] or
            RELEASE.membership_reference(braided_membership) !=
                body["braided_membership"]):
        raise LaneNeutralVerifiedCategoryRejected(
            "member membership bytes changed")
    f_membership_body = fusion_membership["canonical_identity"]["payload"]
    r_membership_body = braided_membership["canonical_identity"]["payload"]
    if (
            f_membership_body["presentation"] != body["logical_f"] or
            r_membership_body["presentation"] != body["logical_r"]):
        raise LaneNeutralVerifiedCategoryRejected(
            "membership names another logical presentation")
    _same_identity(
        f_membership_body["mathematical_category_identity"],
        expected_f_math, "fusion membership mathematical identity")
    _same_identity(
        r_membership_body["mathematical_category_identity"],
        expected_r_math, "braided membership mathematical identity")

    receipt_specs = (
        ("primary_fusion_validity_receipt", "primary_exact",
         "fusion-category-validity@v1", body["physical_fusion_presentation"]),
        ("independent_fusion_validity_receipt", "independent_exact_replay",
         "fusion-category-validity@v1", body["physical_fusion_presentation"]),
        ("fusion_assurance_receipt", "assurance_composite_exact_replay",
         "fusion-category-validity@v1", body["physical_fusion_presentation"]),
        ("primary_braided_validity_receipt", "dependent_exact",
         "braided-fusion-category-validity@v1",
         body["physical_braided_presentation"]),
        ("independent_braided_validity_receipt",
         "independent_exact_replay",
         "braided-fusion-category-validity@v1",
         body["physical_braided_presentation"]),
        ("braided_assurance_receipt", "assurance_composite_exact_replay",
         "braided-fusion-category-validity@v1",
         body["physical_braided_presentation"]),
    )
    receipts = {}
    for field, role, profile, subject in receipt_specs:
        receipts[field] = _validate_receipt(
            artifacts, body[field], subject=subject, role=role,
            profile=profile, label=field)
    for prefix in ("fusion", "braided"):
        primary = receipts["primary_" + prefix + "_validity_receipt"]
        independent = receipts[
            "independent_" + prefix + "_validity_receipt"]
        assurance = receipts[prefix + "_assurance_receipt"]["body"]
        required = sorted([
            primary["receipt_id"], independent["receipt_id"],
        ])
        if (
                independent["body"]["parent_receipt_ids"] != [
                    primary["receipt_id"]] or
                independent["body"]["parent_implementation_ids"] != [
                    primary["body"]["implementation"]["artifact_id"]] or
                assurance["parent_receipt_ids"] != required or
                assurance["parent_implementation_ids"] != sorted([
                    primary["body"]["implementation"]["artifact_id"],
                    independent["body"]["implementation"]["artifact_id"],
                ])):
            raise LaneNeutralVerifiedCategoryRejected(
                prefix + " assurance changed its exact receipt or "
                "implementation parents")
    if receipts["primary_braided_validity_receipt"]["body"][
            "parent_receipt_ids"] != [
                receipts["primary_fusion_validity_receipt"]["receipt_id"]]:
        raise LaneNeutralVerifiedCategoryRejected(
            "primary braided validity changed its exact fusion parent")
    return exact


def build_braided_member_candidate(
        *, source_lane, source_member_key, simple_object_rank,
        source_execution_root, local_validity_assurance,
        identity_assurance, origin_evidence, origin_support,
        physical_fusion_presentation, physical_braided_presentation,
        logical_n, logical_f, logical_r,
        primary_fusion_validity_receipt,
        independent_fusion_validity_receipt, fusion_assurance_receipt,
        primary_braided_validity_receipt,
        independent_braided_validity_receipt, braided_assurance_receipt,
        fusion_source_sp2_identity, braided_source_sp2_identity):
    """Build one common candidate plus its four generated exact artifacts."""
    try:
        N_ARTIFACT.validate_logical_presentation_identity(logical_n)
        F_ARTIFACT.validate_logical_presentation_identity(logical_f)
        R_ARTIFACT.validate_logical_presentation_identity(logical_r)
        K2.validate_spine_identity(
            fusion_source_sp2_identity, expected_level="F")
        K2.validate_spine_identity(
            braided_source_sp2_identity, expected_level="R")
    except (KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralVerifiedCategoryRejected(
            "member builder received invalid exact logical or SP2 data") from exc
    _same_identity(
        logical_f["payload"]["n_logical_presentation"], logical_n,
        "builder logical F-to-N parent")
    _same_identity(
        logical_r["payload"]["f_logical_presentation"], logical_f,
        "builder logical R-to-F parent")
    _same_identity(
        K2.expected_f_parent_identity(braided_source_sp2_identity),
        fusion_source_sp2_identity, "builder source SP2 R-to-F projection")
    for reference, schema, label in (
            (source_execution_root, None, "source execution root"),
            (local_validity_assurance, None, "local-validity assurance"),
            (identity_assurance, None, "identity assurance"),
            (origin_evidence, None, "origin evidence"),
            (physical_fusion_presentation,
             "complete-exact-nf-presentation@v1", "physical F"),
            (physical_braided_presentation,
             "complete-exact-nfr-presentation@v1", "physical R"),
            (primary_fusion_validity_receipt, CONTRACT.RECEIPT_SCHEMA,
             "primary F receipt"),
            (independent_fusion_validity_receipt, CONTRACT.RECEIPT_SCHEMA,
             "independent F receipt"),
            (fusion_assurance_receipt, CONTRACT.RECEIPT_SCHEMA,
             "fusion assurance"),
            (primary_braided_validity_receipt, CONTRACT.RECEIPT_SCHEMA,
             "primary R receipt"),
            (independent_braided_validity_receipt, CONTRACT.RECEIPT_SCHEMA,
             "independent R receipt"),
            (braided_assurance_receipt, CONTRACT.RECEIPT_SCHEMA,
             "braided assurance")):
        _validate_reference(reference, schema, label)
    origins = _validate_origin_support(_copy_exact(origin_support))
    if source_lane not in {"category_coordinates", "symmetry_coordinates"}:
        raise LaneNeutralVerifiedCategoryRejected(
            "member builder received an unknown source lane")
    if not isinstance(source_member_key, str) or not (
            _SOURCE_MEMBER_KEY.fullmatch(source_member_key)):
        raise LaneNeutralVerifiedCategoryRejected(
            "member builder received an invalid source key")
    if (
            isinstance(simple_object_rank, bool) or
            not isinstance(simple_object_rank, int) or
            simple_object_rank < 1):
        raise LaneNeutralVerifiedCategoryRejected(
            "member builder received an invalid rank")

    logical_n_reference = _logical_reference(
        logical_n, N_ARTIFACT.LOGICAL_SCHEMA)
    logical_f_reference = _logical_reference(
        logical_f, F_ARTIFACT.LOGICAL_SCHEMA)
    logical_r_reference = _logical_reference(
        logical_r, R_ARTIFACT.LOGICAL_SCHEMA)
    fusion_spec_raw = RELEASE.canonical_spec_v3_from_logical(
        logical_f, level="F")
    braided_spec_raw = RELEASE.canonical_spec_v3_from_logical(
        logical_r, level="R")
    fusion_spec_reference = RELEASE.production_spec_reference(fusion_spec_raw)
    braided_spec_reference = RELEASE.production_spec_reference(
        braided_spec_raw)
    fusion_math = RELEASE.remint_mathematical_identity(
        fusion_source_sp2_identity, logical_f, fusion_spec_raw)
    braided_math = RELEASE.remint_mathematical_identity(
        braided_source_sp2_identity, logical_r, braided_spec_raw,
        fusion_parent=fusion_math)
    fusion_membership = RELEASE.build_membership_candidate(
        fusion_math, logical_f_reference)
    braided_membership = RELEASE.build_membership_candidate(
        braided_math, logical_r_reference, fusion_parent=fusion_membership)
    fusion_membership_raw = CI.canonical_bytes(fusion_membership)
    braided_membership_raw = CI.canonical_bytes(braided_membership)
    fusion_membership_reference = RELEASE.membership_reference(
        fusion_membership)
    braided_membership_reference = RELEASE.membership_reference(
        braided_membership)

    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "source_lane": source_lane,
        "source_member_key": source_member_key,
        "assurance_profile": ASSURANCE_PROFILE,
        "category_level": "R",
        "categorical_profile": "braided-fusion-category@v1",
        "simple_object_rank": simple_object_rank,
        "fusion_mathematical_ruleset": "equivalence@v1",
        "braided_mathematical_ruleset":
            "equivalence@v1-joint-fr-gauge@2",
        "source_execution_root": _copy_exact(source_execution_root),
        "local_validity_assurance": _copy_exact(local_validity_assurance),
        "identity_assurance": _copy_exact(identity_assurance),
        "origin_evidence": _copy_exact(origin_evidence),
        "origin_support": origins,
        "physical_fusion_presentation": _copy_exact(
            physical_fusion_presentation),
        "physical_braided_presentation": _copy_exact(
            physical_braided_presentation),
        "logical_n": logical_n_reference,
        "logical_f": logical_f_reference,
        "logical_r": logical_r_reference,
        "primary_fusion_validity_receipt": _copy_exact(
            primary_fusion_validity_receipt),
        "independent_fusion_validity_receipt": _copy_exact(
            independent_fusion_validity_receipt),
        "fusion_assurance_receipt": _copy_exact(fusion_assurance_receipt),
        "primary_braided_validity_receipt": _copy_exact(
            primary_braided_validity_receipt),
        "independent_braided_validity_receipt": _copy_exact(
            independent_braided_validity_receipt),
        "braided_assurance_receipt": _copy_exact(braided_assurance_receipt),
        "fusion_source_sp2_identity": _copy_exact(
            fusion_source_sp2_identity),
        "braided_source_sp2_identity": _copy_exact(
            braided_source_sp2_identity),
        "fusion_production_spec_v3": fusion_spec_reference,
        "braided_production_spec_v3": braided_spec_reference,
        "fusion_mathematical_category_identity": fusion_math,
        "braided_mathematical_category_identity": braided_math,
        "fusion_membership": fusion_membership_reference,
        "braided_membership": braided_membership_reference,
        **{field: True for field in _TRUE_FIELDS},
        **{field: False for field in _FALSE_FIELDS},
    }
    document = {
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "member_id": _content_id(body),
        "body": body,
    }
    validate_member(document)
    assignments = (
        (fusion_spec_reference, fusion_spec_raw),
        (braided_spec_reference, braided_spec_raw),
        (fusion_membership_reference, fusion_membership_raw),
        (braided_membership_reference, braided_membership_raw),
    )
    return document, assignments
