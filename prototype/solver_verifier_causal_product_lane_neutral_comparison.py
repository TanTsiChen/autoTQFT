"""ADR-0050 authority-free P0/P1/P2/P3 product comparison.

The public entry reopens one already committed causal product through the
common authenticated current-view reader.  It resolves the selected
six-member lane-neutral package, derives the semantic scope before projecting
the comparison layers, and retains exact evidence and transaction history in
P3.  It performs no category algebra, equivalence search, admission, release,
writer, trust-selection, or activation operation.
"""

from __future__ import annotations

import hashlib
import os
import re
from functools import lru_cache

import jsonschema

import canonical_identity as CI
import solver_verifier_causal_product_current_view as PRODUCT
import solver_verifier_contract as CONTRACT
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_lane_neutral_factorized_siblings_a1_release_package \
    as PACKAGE
import solver_verifier_lane_neutral_factorized_siblings_a1_product_projection \
    as SOURCE_PROJECTION
import solver_verifier_lane_neutral_verified_category as MEMBER


SCHEMA = "scientific-lane-neutral-product-comparison@v1-candidate"
BODY_SCHEMA = "scientific-lane-neutral-product-comparison-body@v1"
POLICY = "LN-PRODUCT-P012-T1"
AUTHORITY = "lane_neutral_product_comparison_candidate_no_activation"

COMPARISON_PREFIX = "lane-neutral-product-comparison-sha256-"
COMPARISON_TAG = "autotqft-lane-neutral-product-comparison@v1"
SCOPE_PREFIX = "lane-neutral-product-scope-sha256-"
SCOPE_TAG = "autotqft-lane-neutral-product-scope@v1"
P0_PREFIX = "lane-neutral-product-p0-sha256-"
P0_TAG = "autotqft-lane-neutral-product-p0@v1"
P1_PREFIX = "lane-neutral-product-p1-sha256-"
P1_TAG = "autotqft-lane-neutral-product-p1@v1"
P2_PREFIX = "lane-neutral-product-p2-sha256-"
P2_TAG = "autotqft-lane-neutral-product-p2@v1"
P3_PREFIX = "lane-neutral-product-p3-sha256-"
P3_TAG = "autotqft-lane-neutral-product-p3@v1"

COMPONENT_SCHEMA = (
    "lane-neutral-product-comparison-component-source@v1-candidate")
COMPONENT_PREFIX = "lane-neutral-product-comparison-component-sha256-"

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_lane_neutral_product_comparison_v1_candidate.schema.json")

_A1_MEMBER = re.compile(r"^causal-a1/level-(000[1-4])$")
_FACTORIZED_SOLVER_MEMBER = re.compile(
    r"^factorized-braided-sibling/"
    r"(solver-proposal-sha256-[0-9a-f]{64})$")
_FACTORIZED_THEORY_MEMBER = re.compile(
    r"^factorized-braided/"
    r"(theory-candidate-sha256:[0-9a-f]{64})$")

_FALSE_AUTHORITY_FIELDS = (
    "clean_run_equality_authority",
    "current_scope_authority",
    "domain_coverage_authority",
    "census_authority",
    "release_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "genesis_authority",
    "scientific_authority",
)


class LaneNeutralProductComparisonRejected(ValueError):
    """The selected product could not be projected without changing meaning."""


def _observe(observer, phase):
    if observer is not None:
        if not callable(observer):
            raise TypeError("product-comparison observer must be callable")
        observer(phase)


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (UnicodeError, TypeError, ValueError) as exc:
        raise LaneNeutralProductComparisonRejected(
            "product comparison value is not exact JSON") from exc


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix, tag, body):
    return prefix + _sha256(CI.canonical_bytes([tag, body]))


def _rooted(prefix, tag, body):
    exact = _copy_exact(body)
    if "root" in exact:
        raise LaneNeutralProductComparisonRejected(
            "comparison subroot body already contains a root")
    return {"root": _content_id(prefix, tag, exact), **exact}


def _root_matches(row, prefix, tag, label):
    if not isinstance(row, dict) or "root" not in row:
        raise LaneNeutralProductComparisonRejected(label + " lacks its root")
    body = {key: value for key, value in row.items() if key != "root"}
    if row["root"] != _content_id(prefix, tag, body):
        raise LaneNeutralProductComparisonRejected(label + " root changed")


def _scope_identity_body(scope):
    return {
        field: _copy_exact(scope[field])
        for field in (
            "policy", "selection_profile", "selection_definition",
            "package_ids_excluded_from_scope_identity",
            "run_ids_excluded_from_scope_identity",
            "f_parent_closure_required", "output_counts_define_scope",
            "current_scope_authority", "domain_coverage_authority",
            "census_authority")}


def _scope_id_matches(scope):
    if not isinstance(scope, dict) or "scope_id" not in scope:
        raise LaneNeutralProductComparisonRejected(
            "comparison scope lacks its identity")
    body = _scope_identity_body(scope)
    if scope["scope_id"] != _content_id(SCOPE_PREFIX, SCOPE_TAG, body):
        raise LaneNeutralProductComparisonRejected(
            "comparison scope identity changed")


@lru_cache(maxsize=1)
def _schema_validator():
    try:
        with open(_SCHEMA_PATH, encoding="utf-8") as handle:
            schema = CI.loads_exact_json(handle.read())
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, ValueError, jsonschema.SchemaError) as exc:
        raise LaneNeutralProductComparisonRejected(
            "product comparison schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _schema_validate(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise LaneNeutralProductComparisonRejected(
            "product comparison schema rejected the document") from exc


def _reference(reference, schema, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralProductComparisonRejected(
            label + " is not an exact artifact reference") from exc
    if schema is not None and reference["artifact_schema"] != schema:
        raise LaneNeutralProductComparisonRejected(label + " changed schema")
    return reference


def _reference_matches_raw(reference, raw, label):
    _reference(reference, None, label)
    if not isinstance(raw, bytes):
        raise LaneNeutralProductComparisonRejected(label + " is not bytes")
    expected = CONTRACT.artifact_reference(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        raise LaneNeutralProductComparisonRejected(
            label + " differs from its exact bytes")


def _document_reference(document, identity_field, schema):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document[identity_field], schema, raw)


def comparison_reference(document):
    exact = validate_comparison(document)
    return _document_reference(exact, "comparison_id", SCHEMA)


def _load_json(artifacts, reference, label):
    try:
        raw = artifacts[reference["artifact_id"]]
    except (KeyError, TypeError) as exc:
        raise LaneNeutralProductComparisonRejected(
            label + " is absent from the authenticated current view") from exc
    _reference_matches_raw(reference, raw, label)
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeError, TypeError, ValueError) as exc:
        raise LaneNeutralProductComparisonRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise LaneNeutralProductComparisonRejected(
            label + " is not canonical JSON")
    return document


def _canonical_references(values, schema, label, *, allow_empty=False):
    if (
            not isinstance(values, list) or
            (not values and not allow_empty)):
        raise LaneNeutralProductComparisonRejected(
            label + " is empty or not a list")
    for reference in values:
        _reference(reference, schema, label)
    ordered = sorted(values, key=lambda row: row["artifact_id"])
    if values != ordered or len({
            row["artifact_id"] for row in values}) != len(values):
        raise LaneNeutralProductComparisonRejected(
            label + " is repeated or noncanonical")
    return values


def _canonical_rows(values, key, label, *, allow_empty=False):
    if (
            not isinstance(values, list) or
            (not values and not allow_empty) or
            values != sorted(values, key=key) or
            len({CI.canonical_json(row) for row in values}) != len(values)):
        raise LaneNeutralProductComparisonRejected(
            label + " is empty, repeated, or noncanonical")
    return values


def _factorized_selector(source_member_key):
    match = _FACTORIZED_SOLVER_MEMBER.fullmatch(source_member_key)
    if match is not None:
        return "solver_proposal", match.group(1)
    match = _FACTORIZED_THEORY_MEMBER.fullmatch(source_member_key)
    if match is not None:
        return "theory_candidate", match.group(1)
    return None


def _validate_scope(scope):
    _scope_id_matches(scope)
    members = scope["selected_r_members"]
    _canonical_rows(
        members,
        lambda row: (row["source_member_key"],
                     row["membership_claim"]["artifact_id"]),
        "selected scope members")
    if len(members) != 6 or len({
            row["membership_claim"]["artifact_id"]
            for row in members}) != 6:
        raise LaneNeutralProductComparisonRejected(
            "selected scope does not contain six distinct R memberships")
    definition = [{
        field: _copy_exact(row[field])
        for field in (
            "selection_kind", "selection_value", "source_lane",
            "source_member_key")}
        for row in members]
    if scope["selection_definition"] != definition:
        raise LaneNeutralProductComparisonRejected(
            "selected scope resolution differs from its semantic definition")
    a1_levels = set()
    factorized = []
    factorized_families = set()
    source_member_keys = set()
    for row in members:
        _reference(
            row["membership_claim"], RELEASE.MEMBERSHIP_SCHEMA,
            "selected R membership")
        _reference(
            row["logical_presentation"],
            RELEASE.R_ARTIFACT.LOGICAL_SCHEMA,
            "selected R logical presentation")
        match = _A1_MEMBER.fullmatch(row["source_member_key"])
        factorized_selector = _factorized_selector(row["source_member_key"])
        source_member_keys.add(row["source_member_key"])
        if row["selection_kind"] == "a1_level":
            if (
                    row["source_lane"] != "symmetry_coordinates" or
                    match is None or
                    row["selection_value"] != str(int(match.group(1)))):
                raise LaneNeutralProductComparisonRejected(
                    "selected A1 scope member changed semantics")
            a1_levels.add(int(match.group(1)))
        elif row["selection_kind"] == "factorized_sibling":
            if (
                    row["source_lane"] != "category_coordinates" or
                    factorized_selector is None or
                    row["selection_value"] != factorized_selector[1]):
                raise LaneNeutralProductComparisonRejected(
                    "selected factorized scope member changed semantics")
            factorized.append(row["selection_value"])
            factorized_families.add(factorized_selector[0])
        else:
            raise LaneNeutralProductComparisonRejected(
                "selected scope member changed kind")
    if (
            a1_levels != {1, 2, 3, 4} or
            len(factorized) != 2 or len(set(factorized)) != 2 or
            factorized_families != {"solver_proposal", "theory_candidate"} or
            len(source_member_keys) != 6):
        raise LaneNeutralProductComparisonRejected(
            "selected semantic scope is not A1 levels 1-4 plus two siblings")


def _validate_p0(p0):
    _root_matches(p0, P0_PREFIX, P0_TAG, "P0")
    objects = p0["category_objects"]
    _canonical_rows(
        objects,
        lambda row: (0 if row["category_level"] == "F" else 1,
                     row["mathematical_category_identity"]["id"]),
        "P0 category objects")
    keys = []
    for row in objects:
        RELEASE.validate_mathematical_identity(
            row["mathematical_category_identity"],
            expected_level=row["category_level"])
        keys.append((row["category_level"],
                     row["mathematical_category_identity"]["id"]))
    if (
            len(keys) != len(set(keys)) or
            p0["record_count"] != len(objects) or
            p0["fusion_category_count"] != sum(
                row["category_level"] == "F" for row in objects) or
            p0["braided_category_count"] != sum(
                row["category_level"] == "R" for row in objects) or
            (p0["record_count"], p0["fusion_category_count"],
             p0["braided_category_count"]) != (9, 4, 5)):
        raise LaneNeutralProductComparisonRejected(
            "P0 typed category accounting changed")


def _validate_p1(p1, scope, p0):
    _root_matches(p1, P1_PREFIX, P1_TAG, "P1")
    if p1["p0_root"] != p0["root"] or p1["scope_id"] != scope["scope_id"]:
        raise LaneNeutralProductComparisonRejected(
            "P1 changed its P0 or scope parent")
    members = p1["memberships"]
    _canonical_rows(
        members,
        lambda row: (0 if row["category_level"] == "F" else 1,
                     row["membership_claim"]["artifact_id"]),
        "P1 memberships")
    membership_ids = set()
    logical_ids = set()
    physical_ids = set()
    physical_occurrence_count = 0
    f_ids = set()
    r_ids = set()
    r_parent_ids = set()
    for row in members:
        level = row["category_level"]
        RELEASE.validate_mathematical_identity(
            row["mathematical_category_identity"], expected_level=level)
        _reference(
            row["membership_claim"], RELEASE.MEMBERSHIP_SCHEMA,
            "P1 membership")
        _reference(
            row["logical_presentation"],
            RELEASE.F_ARTIFACT.LOGICAL_SCHEMA if level == "F" else
            RELEASE.R_ARTIFACT.LOGICAL_SCHEMA,
            "P1 logical presentation")
        _canonical_references(
            row["physical_presentations"],
            "complete-exact-nf-presentation@v1" if level == "F" else
            "complete-exact-nfr-presentation@v1",
            "P1 physical presentations")
        membership_id = row["membership_claim"]["artifact_id"]
        membership_ids.add(membership_id)
        logical_ids.add(row["logical_presentation"]["artifact_id"])
        physical_ids.update(
            reference["artifact_id"]
            for reference in row["physical_presentations"])
        physical_occurrence_count += len(row["physical_presentations"])
        parent = row["fusion_parent_membership"]
        if level == "F":
            if parent is not None:
                raise LaneNeutralProductComparisonRejected(
                    "P1 F membership acquired a parent")
            f_ids.add(membership_id)
        else:
            _reference(parent, RELEASE.MEMBERSHIP_SCHEMA, "P1 R parent")
            r_ids.add(membership_id)
            r_parent_ids.add(parent["artifact_id"])
    p0_keys = {
        (row["category_level"], row["mathematical_category_identity"]["id"])
        for row in p0["category_objects"]}
    membership_category_keys = {
        (row["category_level"], row["mathematical_category_identity"]["id"])
        for row in members}
    if (
            len(membership_ids) != len(members) or
            len(logical_ids) != len(members) or
            len(physical_ids) != len(members) or
            physical_occurrence_count != len(members) or
            membership_category_keys != p0_keys or
            not r_parent_ids.issubset(f_ids) or
            (p1["membership_count"], p1["logical_presentation_count"],
             p1["physical_presentation_count"]) != (11, 11, 11) or
            p1["admitted_construction_edges"] or
            p1["admitted_relation_edges"]):
        raise LaneNeutralProductComparisonRejected(
            "P1 presentation, parent, or edge accounting changed")
    closure = p1["current_scope_closure"]
    selected = closure["selected_r_memberships"]
    parents = closure["derived_f_parent_memberships"]
    current = closure["all_current_memberships"]
    for values, label in (
            (selected, "selected R closure"),
            (parents, "derived F closure"),
            (current, "current membership closure")):
        _canonical_references(
            values, RELEASE.MEMBERSHIP_SCHEMA, label)
    selected_ids = {row["artifact_id"] for row in selected}
    parent_ids = {row["artifact_id"] for row in parents}
    current_ids = {row["artifact_id"] for row in current}
    scope_ids = {
        row["membership_claim"]["artifact_id"]
        for row in scope["selected_r_members"]}
    if (
            selected_ids != scope_ids or selected_ids != r_ids or
            parent_ids != r_parent_ids or parent_ids != f_ids or
            current_ids != membership_ids or
            selected_ids | parent_ids != current_ids or
            closure["derived_f_parent_count"] != len(parent_ids) or
            closure["all_current_membership_count"] != len(current_ids)):
        raise LaneNeutralProductComparisonRejected(
            "P1 selected current-scope closure changed")


def _validate_p2(p2, scope, p1):
    _root_matches(p2, P2_PREFIX, P2_TAG, "P2")
    if p2["p1_root"] != p1["root"] or p2["scope_id"] != scope["scope_id"]:
        raise LaneNeutralProductComparisonRejected(
            "P2 changed its P1 or scope parent")
    obligations = p2["evidence_obligations"]
    _canonical_rows(
        obligations,
        lambda row: (row["source_member_key"], row["category_level"],
                     row["membership_claim"]["artifact_id"]),
        "P2 evidence obligations")
    p1_members = {
        row["membership_claim"]["artifact_id"]: row
        for row in p1["memberships"]}
    selected_by_key = {
        row["source_member_key"]: row
        for row in scope["selected_r_members"]}
    coordinates = []
    for row in obligations:
        _reference(
            row["membership_claim"], RELEASE.MEMBERSHIP_SCHEMA,
            "P2 obligation membership")
        membership_id = row["membership_claim"]["artifact_id"]
        try:
            p1_member = p1_members[membership_id]
            selected = selected_by_key[row["source_member_key"]]
        except KeyError as exc:
            raise LaneNeutralProductComparisonRejected(
                "P2 evidence obligation is outside P1 or the selected scope") \
                from exc
        expected_classes = sorted([
            "fresh-qualified-canonical-verifier-replay@v1",
            "retained-primary-verifier-receipt@v1",
            row["assurance_profile"],
        ])
        identity_payload = p1_member[
            "mathematical_category_identity"]["payload"]
        if (
                row["required_evidence_classes"] != expected_classes or
                len(set(expected_classes)) != len(expected_classes) or
                row["category_level"] != p1_member["category_level"] or
                row["qualified_domain"] != {
                    "categorical_profile":
                        identity_payload["categorical_profile"],
                    "mathematical_ruleset":
                        identity_payload["mathematical_ruleset"],
                }):
            raise LaneNeutralProductComparisonRejected(
                "P2 evidence class or qualified domain changed")
        selected_r_id = selected["membership_claim"]["artifact_id"]
        selected_r = p1_members[selected_r_id]
        expected_id = (
            selected_r_id if row["category_level"] == "R" else
            selected_r["fusion_parent_membership"]["artifact_id"])
        if membership_id != expected_id:
            raise LaneNeutralProductComparisonRejected(
                "P2 evidence obligation changed its selected R/F pair")
        coordinates.append((row["source_member_key"], row["category_level"]))
    expected_coordinates = {
        (source_member_key, level)
        for source_member_key in selected_by_key for level in ("F", "R")}
    if (
            len(obligations) != 12 or len(coordinates) != len(set(coordinates)) or
            set(coordinates) != expected_coordinates or
            sum(row["category_level"] == "F" for row in obligations) != 6 or
            sum(row["category_level"] == "R" for row in obligations) != 6 or
            p2["evidence_obligation_count"] != len(obligations)):
        raise LaneNeutralProductComparisonRejected(
            "P2 evidence obligation accounting changed")
    origins = p2["semantic_origin_obligations"]
    _canonical_rows(
        origins, lambda row: CI.canonical_json(row),
        "P2 semantic origin obligations", allow_empty=False)
    for row in origins:
        _reference(
            row["membership_claim"], RELEASE.MEMBERSHIP_SCHEMA,
            "P2 origin membership")
        _canonical_references(
            row["input_artifacts"], None, "P2 origin inputs")
        _canonical_references(
            row["producer_artifacts"], None, "P2 origin producers")
        _reference(row["proposal_artifact"], None, "P2 origin proposal")
        membership_id = row["membership_claim"]["artifact_id"]
        try:
            p1_member = p1_members[membership_id]
            selected = selected_by_key[row["source_member_key"]]
        except KeyError as exc:
            raise LaneNeutralProductComparisonRejected(
                "P2 semantic origin is outside P1 or the selected scope") \
                from exc
        selected_r = p1_members[
            selected["membership_claim"]["artifact_id"]]
        allowed_memberships = {
            selected_r["membership_claim"]["artifact_id"],
            selected_r["fusion_parent_membership"]["artifact_id"],
        }
        if (
                membership_id not in allowed_memberships or
                p1_member["category_level"] not in {"F", "R"} or
                row["source_lane"] != selected["source_lane"]):
            raise LaneNeutralProductComparisonRejected(
                "P2 semantic origin changed its selected source ownership")
    if (
            p2["semantic_origin_obligation_count"] != len(origins) or
            p2["raw_origin_occurrence_count"] != sum(
                row["required_occurrence_count"] for row in origins)):
        raise LaneNeutralProductComparisonRejected(
            "P2 semantic origin occurrence accounting changed")


def _validate_p3(p3, scope, p1, p2):
    _root_matches(p3, P3_PREFIX, P3_TAG, "P3")
    if p3["p2_root"] != p2["root"] or p3["scope_id"] != scope["scope_id"]:
        raise LaneNeutralProductComparisonRejected(
            "P3 changed its P2 or scope parent")
    _reference(p3["active_head"], PRODUCT.HEAD_SCHEMA, "P3 active head")
    _reference(
        p3["current_snapshot"], PRODUCT.SNAPSHOT_SCHEMA,
        "P3 current snapshot")
    _canonical_references(
        p3["applied_release_packages"], PACKAGE.SCHEMA,
        "P3 applied packages")
    _canonical_references(
        p3["record_revisions"], PRODUCT.RECORD_SCHEMA,
        "P3 record revisions")
    _canonical_references(
        p3["transaction_receipts"], PRODUCT.RECEIPT_SCHEMA,
        "P3 transaction receipts", allow_empty=True)
    _canonical_references(
        p3["projector_components"], COMPONENT_SCHEMA,
        "P3 projector components")
    p1_members = {
        row["membership_claim"]["artifact_id"]: row
        for row in p1["memberships"]}
    selected_by_key = {
        row["source_member_key"]: row
        for row in scope["selected_r_members"]}
    obligation_coordinates = {
        (row["source_member_key"], row["membership_claim"]["artifact_id"])
        for row in p2["evidence_obligations"]}
    occurrences = p3["evidence_occurrences"]
    _canonical_rows(
        occurrences,
        lambda row: (row["source_member_key"],
                     row["membership_claim"]["artifact_id"],
                     row["assurance_claim"]["artifact_id"]),
        "P3 evidence occurrences")
    coordinates = []
    raw_origin_occurrence_count = 0
    for row in occurrences:
        for field, schema in (
                ("membership_claim", RELEASE.MEMBERSHIP_SCHEMA),
                ("assurance_claim", PACKAGE.ASSURANCE_SCHEMA),
                ("source_release_package", PACKAGE.SCHEMA),
                ("source_member", MEMBER.SCHEMA)):
            _reference(row[field], schema, "P3 " + field)
        membership_id = row["membership_claim"]["artifact_id"]
        try:
            p1_member = p1_members[membership_id]
            selected = selected_by_key[row["source_member_key"]]
        except KeyError as exc:
            raise LaneNeutralProductComparisonRejected(
                "P3 evidence occurrence is outside P1 or the selected scope") \
                from exc
        selected_r = p1_members[
            selected["membership_claim"]["artifact_id"]]
        allowed_memberships = {
            selected_r["membership_claim"]["artifact_id"],
            selected_r["fusion_parent_membership"]["artifact_id"],
        }
        _reference(
            row["physical_presentation"],
            "complete-exact-nf-presentation@v1"
            if p1_member["category_level"] == "F" else
            "complete-exact-nfr-presentation@v1",
            "P3 physical presentation")
        for field in (
                "source_basis_assurance", "retained_primary_receipt",
                "fresh_verifier_receipt"):
            _reference(row[field], None, "P3 " + field)
        if (
                membership_id not in allowed_memberships or
                row["source_lane"] != selected["source_lane"] or
                row["source_release_package"] !=
                    p3["applied_release_packages"][0] or
                row["source_modes"] != sorted(row["source_modes"]) or
                len(set(row["source_modes"])) != len(row["source_modes"])):
            raise LaneNeutralProductComparisonRejected(
                "P3 evidence occurrence changed its selected ownership")
        _canonical_references(
            row["origin_artifacts"], SOURCE_PROJECTION._ORIGIN_SCHEMA,
            "P3 origin artifacts")
        raw_coordinates = row["raw_origin_coordinates"]
        _canonical_rows(
            raw_coordinates,
            lambda value: value["origin_artifact"]["artifact_id"],
            "P3 raw origin coordinates")
        if [
                value["origin_artifact"] for value in raw_coordinates
        ] != row["origin_artifacts"]:
            raise LaneNeutralProductComparisonRejected(
                "P3 raw origin coordinates changed occurrence ownership")
        raw_origin_occurrence_count += len(raw_coordinates)
        coordinates.append((row["source_member_key"], membership_id))
    receipts = p3["transaction_receipts"]
    if (
            p3["generation"] != 1 or
            len(p3["applied_release_packages"]) != 1 or
            len(p3["record_revisions"]) != 9 or
            len(occurrences) != 12 or len(coordinates) != len(set(coordinates)) or
            set(coordinates) != obligation_coordinates or
            raw_origin_occurrence_count != p2["raw_origin_occurrence_count"] or
            len(receipts) > 1 or len(p3["projector_components"]) != 2 or
            p3["evidence_occurrence_count"] != len(occurrences) or
            p3["transaction_receipt_count"] != len(receipts) or
            p3["complete_transaction_receipt_accounting"] !=
                (len(receipts) == 1)):
        raise LaneNeutralProductComparisonRejected(
            "P3 execution or transaction accounting changed")


def validate_comparison(document):
    """Validate the standalone comparison envelope without source bytes."""
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise LaneNeutralProductComparisonRejected(
            "product comparison is not exact JSON") from exc
    _schema_validate(exact)
    body = exact["body"]
    if (
            exact["schema"] != SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            body["schema"] != BODY_SCHEMA or body["policy"] != POLICY or
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            any(body[field] is not False
                for field in _FALSE_AUTHORITY_FIELDS) or
            body["public_current_view_reopened"] is not True or
            body["category_algebra_recomputed"] is not False or
            body["equivalence_recomputed"] is not False or
            body["authority_free_candidate"] is not True):
        raise LaneNeutralProductComparisonRejected(
            "product comparison crossed its authority boundary")
    scope = body["scope"]
    p0, p1, p2, p3 = (body[name] for name in ("p0", "p1", "p2", "p3"))
    _validate_scope(scope)
    _validate_p0(p0)
    _validate_p1(p1, scope, p0)
    _validate_p2(p2, scope, p1)
    _validate_p3(p3, scope, p1, p2)
    if body["comparison_keys"] != {
            "scope_id": scope["scope_id"],
            "p0_root": p0["root"],
            "p1_root": p1["root"],
            "p2_root": p2["root"],
    }:
        raise LaneNeutralProductComparisonRejected(
            "product comparison keys changed")
    if exact["comparison_id"] != _content_id(
            COMPARISON_PREFIX, COMPARISON_TAG, body):
        raise LaneNeutralProductComparisonRejected(
            "product comparison address changed")
    return exact


def _component_assignments():
    assignments = {}
    references = []
    for path in (__file__, _SCHEMA_PATH):
        try:
            with open(path, "rb") as handle:
                raw = handle.read()
        except OSError as exc:
            raise LaneNeutralProductComparisonRejected(
                "product comparison component is unavailable") from exc
        reference = CONTRACT.artifact_reference(
            COMPONENT_PREFIX + _sha256(raw), COMPONENT_SCHEMA, raw,
            media_type="text/plain")
        assignments[reference["artifact_id"]] = raw
        references.append(reference)
    references.sort(key=lambda row: row["artifact_id"])
    return references, assignments


def _source_artifacts(resolved):
    return {
        artifact_id: resolved.artifact_bytes(artifact_id)
        for artifact_id in resolved.artifact_ids}


def _load_membership(artifacts, reference, label):
    document = _load_json(artifacts, reference, label)
    try:
        return RELEASE.validate_membership(document)
    except (KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralProductComparisonRejected(
            label + " is not a valid membership") from exc


def _load_member(artifacts, reference):
    document = _load_json(artifacts, reference, "comparison source member")
    try:
        MEMBER.validate_member_with_artifacts(document, artifacts)
    except (KeyError, TypeError, ValueError, RuntimeError) as exc:
        raise LaneNeutralProductComparisonRejected(
            "comparison source member failed exact replay") from exc
    return document


def _load_receipt(artifacts, reference, label):
    document = _load_json(artifacts, reference, label)
    try:
        CONTRACT.validate_verification_receipt(document)
    except (KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralProductComparisonRejected(
            label + " is not a valid verifier receipt") from exc
    if document["body"]["outcome"] != "PROVED":
        raise LaneNeutralProductComparisonRejected(label + " is not PROVED")
    return document


def _assurance_infos(records, package, artifacts):
    current_occurrences = {}
    current_members = {}
    for record in records.values():
        level = record["body"]["category_level"]
        for member in record["body"]["memberships"]:
            membership_id = member["membership_claim"]["artifact_id"]
            current_members[membership_id] = (level, member)
            for occurrence in member["assurance_occurrences"]:
                assurance_id = occurrence["assurance_claim"]["artifact_id"]
                if assurance_id in current_occurrences:
                    raise LaneNeutralProductComparisonRejected(
                        "current view repeats one assurance occurrence")
                current_occurrences[assurance_id] = (member, occurrence)
    infos = []
    for assurance_reference in package["body"]["assurances"]:
        assurance = PACKAGE.loads_assurance(
            artifacts[assurance_reference["artifact_id"]])
        body = assurance["body"]
        try:
            current_member, occurrence = current_occurrences[
                assurance_reference["artifact_id"]]
        except KeyError as exc:
            raise LaneNeutralProductComparisonRejected(
                "package assurance is absent from the current view") from exc
        if (
                current_member["membership_claim"] != body["membership_claim"] or
                occurrence["assurance_claim"] != assurance_reference or
                occurrence["physical_presentation"] !=
                    body["physical_presentation"] or
                occurrence["origin_artifacts"] != body["origin_artifacts"] or
                occurrence["source_lane"] != body["source_lane"]):
            raise LaneNeutralProductComparisonRejected(
                "current occurrence changed its package assurance")
        source_member = _load_member(artifacts, body["source_member"])
        member_body = source_member["body"]
        expected_membership = member_body[
            "fusion_membership" if body["category_level"] == "F" else
            "braided_membership"]
        if (
                expected_membership != body["membership_claim"] or
                member_body["source_member_key"] != body["source_member_key"] or
                member_body["source_lane"] != body["source_lane"]):
            raise LaneNeutralProductComparisonRejected(
                "package assurance changed its semantic source member")
        _load_receipt(
            artifacts, body["retained_primary_receipt"],
            "retained primary receipt")
        _load_receipt(
            artifacts, body["fresh_verifier_receipt"],
            "fresh verifier receipt")
        infos.append({
            "assurance_reference": assurance_reference,
            "assurance": assurance,
            "current_member": current_member,
            "occurrence": occurrence,
            "source_member": source_member,
        })
    if set(current_occurrences) != {
            row["artifact_id"] for row in package["body"]["assurances"]}:
        raise LaneNeutralProductComparisonRejected(
            "current view contains an assurance outside the selected package")
    return infos, current_members


def _scope_from_infos(infos):
    selected = []
    for info in infos:
        body = info["assurance"]["body"]
        if body["category_level"] != "R":
            continue
        key = body["source_member_key"]
        a1 = _A1_MEMBER.fullmatch(key)
        factorized = _factorized_selector(key)
        if a1 is not None and body["source_lane"] == "symmetry_coordinates":
            kind = "a1_level"
            value = str(int(a1.group(1)))
        elif (
                factorized is not None and
                body["source_lane"] == "category_coordinates"):
            kind = "factorized_sibling"
            value = factorized[1]
        else:
            raise LaneNeutralProductComparisonRejected(
                "R support is outside the predeclared semantic scope")
        selected.append({
            "selection_kind": kind,
            "selection_value": value,
            "source_lane": body["source_lane"],
            "source_member_key": key,
            "membership_claim": _copy_exact(body["membership_claim"]),
            "logical_presentation": _copy_exact(body["logical_presentation"]),
        })
    selected.sort(key=lambda row: (
        row["source_member_key"], row["membership_claim"]["artifact_id"]))
    scope_body = {
        "policy": POLICY,
        "selection_profile":
            "factorized-siblings-plus-a1-levels-1-through-4@v1",
        "selection_definition": [{
            field: _copy_exact(row[field])
            for field in (
                "selection_kind", "selection_value", "source_lane",
                "source_member_key")}
            for row in selected],
        "selected_r_members": selected,
        "selected_r_member_count": len(selected),
        "package_ids_excluded_from_scope_identity": True,
        "run_ids_excluded_from_scope_identity": True,
        "f_parent_closure_required": True,
        "output_counts_define_scope": False,
        "current_scope_authority": False,
        "domain_coverage_authority": False,
        "census_authority": False,
    }
    scope = {
        "scope_id": _content_id(
            SCOPE_PREFIX, SCOPE_TAG, _scope_identity_body(scope_body)),
        **scope_body,
    }
    _validate_scope(scope)
    return scope


def _p0(records):
    objects = [{
        "category_level": record["body"]["category_level"],
        "mathematical_category_identity": _copy_exact(
            record["body"]["mathematical_category_identity"]),
    } for record in records.values()]
    objects.sort(key=lambda row: (
        0 if row["category_level"] == "F" else 1,
        row["mathematical_category_identity"]["id"]))
    return _rooted(P0_PREFIX, P0_TAG, {
        "policy": POLICY,
        "category_objects": objects,
        "record_count": len(objects),
        "fusion_category_count": sum(
            row["category_level"] == "F" for row in objects),
        "braided_category_count": sum(
            row["category_level"] == "R" for row in objects),
        "construction_lineage_in_identity": False,
        "category_census_claimed": False,
        "scientific_authority": False,
    })


def _p1(records, artifacts, scope, p0, snapshot):
    rows = []
    f_memberships = {}
    r_parents = {}
    all_references = {}
    for record in records.values():
        body = record["body"]
        level = body["category_level"]
        for current in body["memberships"]:
            reference = current["membership_claim"]
            membership = _load_membership(
                artifacts, reference, "current product membership")
            payload = membership["canonical_identity"]["payload"]
            if (
                    payload["category_level"] != level or
                    payload["presentation"] != current["logical_presentation"] or
                    not CI.compare_identity_for_write(
                        payload["mathematical_category_identity"],
                        body["mathematical_category_identity"])):
                raise LaneNeutralProductComparisonRejected(
                    "current record changed its exact membership")
            parent = payload["fusion_parent_membership"]
            row = {
                "category_level": level,
                "mathematical_category_identity": _copy_exact(
                    body["mathematical_category_identity"]),
                "membership_claim": _copy_exact(reference),
                "logical_presentation": _copy_exact(
                    current["logical_presentation"]),
                "physical_presentations": _copy_exact(
                    current["physical_presentations"]),
                "fusion_parent_membership": _copy_exact(parent),
            }
            rows.append(row)
            all_references[reference["artifact_id"]] = reference
            if level == "F":
                f_memberships[reference["artifact_id"]] = membership
            else:
                r_parents[parent["artifact_id"]] = parent
    for row in rows:
        if row["category_level"] != "R":
            continue
        parent_ref = row["fusion_parent_membership"]
        try:
            parent = f_memberships[parent_ref["artifact_id"]]
        except KeyError as exc:
            raise LaneNeutralProductComparisonRejected(
                "selected R membership lacks its current F parent") from exc
        membership = _load_membership(
            artifacts, row["membership_claim"], "selected R membership")
        try:
            RELEASE.validate_membership_with_dependencies(
                membership, fusion_parent=parent)
        except (KeyError, TypeError, ValueError) as exc:
            raise LaneNeutralProductComparisonRejected(
                "selected R-to-F membership chain failed") from exc
    rows.sort(key=lambda row: (
        0 if row["category_level"] == "F" else 1,
        row["membership_claim"]["artifact_id"]))
    selected_r = sorted(
        (row["membership_claim"] for row in scope["selected_r_members"]),
        key=lambda row: row["artifact_id"])
    parent_references = [
        r_parents[key] for key in sorted(r_parents)]
    all_current = [all_references[key] for key in sorted(all_references)]
    if (
            snapshot["body"]["generation"] != 1 or
            snapshot["body"]["previous_snapshot"] is not None or
            len(snapshot["body"]["applied_release_packages"]) != 1 or
            {row["artifact_id"] for row in selected_r} |
                set(r_parents) != set(all_references)):
        raise LaneNeutralProductComparisonRejected(
            "selected scope does not close the generation-one current view")
    closure = {
        "selected_r_memberships": selected_r,
        "derived_f_parent_memberships": parent_references,
        "all_current_memberships": all_current,
        "selected_r_member_count": len(selected_r),
        "derived_f_parent_count": len(parent_references),
        "all_current_membership_count": len(all_current),
        "selected_plus_parent_equals_current": True,
        "single_selected_package_observed": True,
        "empty_state_generation_one_observed": True,
        "current_scope_authority": False,
        "domain_coverage_authority": False,
    }
    return _rooted(P1_PREFIX, P1_TAG, {
        "policy": POLICY,
        "p0_root": p0["root"],
        "scope_id": scope["scope_id"],
        "memberships": rows,
        "current_scope_closure": closure,
        "admitted_construction_edges": [],
        "admitted_relation_edges": [],
        "membership_count": len(rows),
        "logical_presentation_count": len({
            row["logical_presentation"]["artifact_id"] for row in rows}),
        "physical_presentation_count": len({
            reference["artifact_id"] for row in rows
            for reference in row["physical_presentations"]}),
        "admitted_edge_count": 0,
        "physical_encoding_profile":
            "canonical-complete-exact-nf-nfr-presentation@v1",
        "physical_encoding_changes_category_identity": False,
        "layer_a_origin_promoted_to_construction": False,
        "presentation_membership_closure_complete": True,
        "edge_accounting_complete": False,
        "released_edge_projection_established": False,
        "scientific_authority": False,
    })


def _origin_projection(info, artifacts):
    assurance_body = info["assurance"]["body"]
    member_body = info["source_member"]["body"]
    rows = []
    raw_rows = []
    for reference in assurance_body["origin_artifacts"]:
        origin = _load_json(artifacts, reference, "proposal origin")
        SOURCE_PROJECTION._validate_origin(
            origin, artifacts, assurance_body["source_lane"])
        body = origin["body"]
        rows.append({
            "membership_claim": _copy_exact(
                assurance_body["membership_claim"]),
            "source_member_key": member_body["source_member_key"],
            "source_lane": body["lane"],
            "route": body["route"],
            "source_mode": body["source_mode"],
            "input_artifacts": sorted(
                _copy_exact(body["input_artifacts"]),
                key=lambda row: row["artifact_id"]),
            "producer_artifacts": sorted(
                _copy_exact(body["producer_artifacts"]),
                key=lambda row: row["artifact_id"]),
            "proposal_artifact": _copy_exact(body["proposal_artifact"]),
        })
        raw_rows.append({
            "origin_artifact": _copy_exact(reference),
            "raw_origin_id": body["raw_origin_id"],
            "solver_index": body["solver_index"],
        })
    raw_rows.sort(key=lambda row: row["origin_artifact"]["artifact_id"])
    return rows, raw_rows


def _p2_and_occurrences(infos, artifacts, scope, p1):
    obligations = []
    origin_counts = {}
    origin_bodies = {}
    occurrences = []
    for info in infos:
        assurance_body = info["assurance"]["body"]
        member_body = info["source_member"]["body"]
        identity_payload = assurance_body[
            "mathematical_category_identity"]["payload"]
        obligations.append({
            "category_level": assurance_body["category_level"],
            "membership_claim": _copy_exact(
                assurance_body["membership_claim"]),
            "source_member_key": member_body["source_member_key"],
            "qualified_domain": {
                "categorical_profile": identity_payload[
                    "categorical_profile"],
                "mathematical_ruleset": identity_payload[
                    "mathematical_ruleset"],
            },
            "assurance_profile": member_body["assurance_profile"],
            "required_evidence_classes": sorted([
                "fresh-qualified-canonical-verifier-replay@v1",
                "retained-primary-verifier-receipt@v1",
                member_body["assurance_profile"],
            ]),
            "support_disposition": "QUALIFIED_CANDIDATE_SUPPORT_REPLAYED",
            "fresh_replay_claimed_as_algorithmically_independent": False,
        })
        semantic_origins, raw_origins = _origin_projection(info, artifacts)
        for row in semantic_origins:
            key = CI.canonical_json(row)
            origin_bodies[key] = row
            origin_counts[key] = origin_counts.get(key, 0) + 1
        occurrence = info["occurrence"]
        occurrences.append({
            "membership_claim": _copy_exact(
                assurance_body["membership_claim"]),
            "assurance_claim": _copy_exact(info["assurance_reference"]),
            "physical_presentation": _copy_exact(
                occurrence["physical_presentation"]),
            "origin_artifacts": _copy_exact(occurrence["origin_artifacts"]),
            "source_release_package": _copy_exact(
                occurrence["source_release_package"]),
            "source_lane": occurrence["source_lane"],
            "source_modes": _copy_exact(occurrence["source_modes"]),
            "source_member": _copy_exact(assurance_body["source_member"]),
            "source_member_key": member_body["source_member_key"],
            "source_basis_assurance": _copy_exact(
                assurance_body["source_basis_assurance"]),
            "retained_primary_receipt": _copy_exact(
                assurance_body["retained_primary_receipt"]),
            "fresh_verifier_receipt": _copy_exact(
                assurance_body["fresh_verifier_receipt"]),
            "raw_origin_coordinates": raw_origins,
        })
    obligations.sort(key=lambda row: (
        row["source_member_key"], row["category_level"],
        row["membership_claim"]["artifact_id"]))
    semantic = []
    for key in sorted(origin_bodies):
        semantic.append({
            **origin_bodies[key],
            "required_occurrence_count": origin_counts[key],
        })
    semantic.sort(key=lambda row: CI.canonical_json(row))
    occurrences.sort(key=lambda row: (
        row["source_member_key"], row["membership_claim"]["artifact_id"],
        row["assurance_claim"]["artifact_id"]))
    p2 = _rooted(P2_PREFIX, P2_TAG, {
        "policy": POLICY,
        "p1_root": p1["root"],
        "scope_id": scope["scope_id"],
        "evidence_obligations": obligations,
        "semantic_origin_obligations": semantic,
        "evidence_obligation_count": len(obligations),
        "semantic_origin_obligation_count": len(semantic),
        "raw_origin_occurrence_count": sum(origin_counts.values()),
        "run_specific_evidence_root_compared": False,
        "fresh_same_verifier_replay_is_independent": False,
        "candidate_evidence_accounting_complete": True,
        "projected_membership_evidence_obligations_satisfied": True,
        "edge_evidence_adequacy_established": False,
        "release_activation_adequacy_authority": False,
        "scientific_authority": False,
    })
    return p2, occurrences


def _transaction_receipts(
        receipts, snapshot, head, package_reference, assignments):
    if receipts is None:
        receipts = ()
    if not isinstance(receipts, (tuple, list)) or len(receipts) > 1:
        raise LaneNeutralProductComparisonRejected(
            "comparison accepts at most one generation-one transaction receipt")
    references = []
    for document in receipts:
        try:
            receipt = PRODUCT.validate_receipt(document)
        except (KeyError, TypeError, ValueError) as exc:
            raise LaneNeutralProductComparisonRejected(
                "comparison transaction receipt is invalid") from exc
        body = receipt["body"]
        if (
                body["outcome"] != "COMMITTED" or
                body["release_package"] != package_reference or
                body["active_head"] != PRODUCT.head_reference(head) or
                body["current_snapshot"] !=
                    PRODUCT.snapshot_reference(snapshot)):
            raise LaneNeutralProductComparisonRejected(
                "transaction receipt changed the selected commit")
        raw = CI.canonical_bytes(receipt)
        reference = CONTRACT.artifact_reference(
            receipt["receipt_id"], PRODUCT.RECEIPT_SCHEMA, raw)
        assignments[reference["artifact_id"]] = raw
        references.append(reference)
    references.sort(key=lambda row: row["artifact_id"])
    return references


def _resolved_inputs(resolved):
    if not isinstance(resolved, PRODUCT.ResolvedCausalProductCurrentView):
        raise LaneNeutralProductComparisonRejected(
            "comparison requires the public resolved current-view type")
    if not resolved.authenticated_artifact_closure:
        raise LaneNeutralProductComparisonRejected(
            "comparison requires an authenticated public current-view reopen")
    snapshot = resolved.snapshot
    head = resolved.head
    records = resolved.records
    if head is None or snapshot["body"]["generation"] != 1:
        raise LaneNeutralProductComparisonRejected(
            "comparison requires one nonempty generation-one current view")
    packages = snapshot["body"]["applied_release_packages"]
    if len(packages) != 1 or packages[0]["artifact_schema"] != PACKAGE.SCHEMA:
        raise LaneNeutralProductComparisonRejected(
            "comparison requires exactly one selected lane-neutral package")
    artifacts = _source_artifacts(resolved)
    package_reference = packages[0]
    package = PACKAGE.loads_package(
        artifacts[package_reference["artifact_id"]])
    infos, _current_members = _assurance_infos(records, package, artifacts)
    return (
        snapshot, head, records, packages, artifacts, package_reference,
        infos)


def resolve_scope_specification(resolved):
    """Resolve the accepted semantic selector before projecting P0-P3."""
    *_inputs, infos = _resolved_inputs(resolved)
    return _scope_from_infos(infos)


def project_current_view(
        resolved, scope_specification, *, transaction_receipts=(),
        progress_observer=None):
    """Project P0-P3 under one already resolved semantic scope."""
    _observe(progress_observer, "comparison_projection_started")
    (
        snapshot, head, records, packages, artifacts, package_reference,
        infos,
    ) = _resolved_inputs(resolved)
    _observe(progress_observer, "selected_package_loaded")
    _observe(progress_observer, "assurance_evidence_resolved")
    scope = _copy_exact(scope_specification)
    _validate_scope(scope)
    if scope != _scope_from_infos(infos):
        raise LaneNeutralProductComparisonRejected(
            "supplied semantic scope differs from the authenticated view")
    _observe(progress_observer, "semantic_scope_validated")
    p0 = _p0(records)
    _observe(progress_observer, "p0_projected")
    p1 = _p1(records, artifacts, scope, p0, snapshot)
    _observe(progress_observer, "p1_projected")
    p2, evidence_occurrences = _p2_and_occurrences(
        infos, artifacts, scope, p1)
    _observe(progress_observer, "p2_projected")
    components, component_assignments = _component_assignments()
    output_artifacts = dict(artifacts)
    output_artifacts[head["head_revision_id"]] = CI.canonical_bytes(head)
    output_artifacts[snapshot["snapshot_id"]] = CI.canonical_bytes(snapshot)
    output_artifacts.update(component_assignments)
    receipt_references = _transaction_receipts(
        transaction_receipts, snapshot, head, package_reference,
        output_artifacts)
    record_references = sorted(
        (row["record_revision"] for row in snapshot["body"]["records"]),
        key=lambda row: row["artifact_id"])
    p3 = _rooted(P3_PREFIX, P3_TAG, {
        "policy": POLICY,
        "p2_root": p2["root"],
        "scope_id": scope["scope_id"],
        "generation": snapshot["body"]["generation"],
        "active_head": PRODUCT.head_reference(head),
        "current_snapshot": PRODUCT.snapshot_reference(snapshot),
        "applied_release_packages": _copy_exact(packages),
        "record_revisions": _copy_exact(record_references),
        "evidence_occurrences": evidence_occurrences,
        "transaction_receipts": receipt_references,
        "projector_components": components,
        "evidence_occurrence_count": len(evidence_occurrences),
        "transaction_receipt_count": len(receipt_references),
        "complete_transaction_receipt_accounting":
            len(receipt_references) == 1,
        "exact_history_reopen_validated": True,
        "p3_cross_run_equality_required": False,
        "scientific_authority": False,
    })
    _observe(progress_observer, "p3_projected")
    body = {
        "schema": BODY_SCHEMA,
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "policy": POLICY,
        "scope": scope,
        "p0": p0,
        "p1": p1,
        "p2": p2,
        "p3": p3,
        "comparison_keys": {
            "scope_id": scope["scope_id"],
            "p0_root": p0["root"],
            "p1_root": p1["root"],
            "p2_root": p2["root"],
        },
        "public_current_view_reopened": True,
        "category_algebra_recomputed": False,
        "equivalence_recomputed": False,
        "authority_free_candidate": True,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    document = validate_comparison({
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "comparison_id": _content_id(
            COMPARISON_PREFIX, COMPARISON_TAG, body),
        "body": body,
    })
    raw = CI.canonical_bytes(document)
    output_artifacts[document["comparison_id"]] = raw
    resolved_comparison = ResolvedLaneNeutralProductComparison(
        document, output_artifacts)
    _observe(progress_observer, "comparison_projection_completed")
    return resolved_comparison


def project_product_directory(
        product_directory, *, scope_specification=None, transaction_receipts=(),
        progress_observer=None):
    """Reopen a product and project under a supplied or observed scope.

    Omitting ``scope_specification`` is an authority-free observation
    convenience.  Clean-run or activation comparisons supply the separately
    retained specification explicitly.
    """
    try:
        resolved = PRODUCT.open_current_view(
            product_directory,
            _reopen_observer=lambda phase: _observe(
                progress_observer, "current_view:" + phase))
    except (OSError, KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralProductComparisonRejected(
            "product directory failed public current-view reopen") from exc
    if scope_specification is None:
        scope_specification = resolve_scope_specification(resolved)
        _observe(progress_observer, "semantic_scope_resolved")
    return project_current_view(
        resolved, scope_specification,
        transaction_receipts=transaction_receipts,
        progress_observer=progress_observer)


def validate_comparison_with_artifacts(document, artifacts):
    """Replay every reference used directly by the comparison envelope."""
    exact = validate_comparison(document)
    if not isinstance(artifacts, dict) or any(
            not isinstance(key, str) or not isinstance(raw, bytes)
            for key, raw in artifacts.items()):
        raise LaneNeutralProductComparisonRejected(
            "comparison artifacts are not an exact byte map")
    comparison_raw = artifacts.get(exact["comparison_id"])
    if comparison_raw != CI.canonical_bytes(exact):
        raise LaneNeutralProductComparisonRejected(
            "comparison root bytes are absent or changed")
    p3 = exact["body"]["p3"]
    direct = [
        p3["active_head"], p3["current_snapshot"],
        *p3["applied_release_packages"], *p3["record_revisions"],
        *p3["transaction_receipts"], *p3["projector_components"],
    ]
    for occurrence in p3["evidence_occurrences"]:
        direct.extend([
            occurrence["membership_claim"],
            occurrence["assurance_claim"],
            occurrence["physical_presentation"],
            occurrence["source_release_package"],
            occurrence["source_member"],
            occurrence["source_basis_assurance"],
            occurrence["retained_primary_receipt"],
            occurrence["fresh_verifier_receipt"],
            *occurrence["origin_artifacts"],
        ])
    for reference in direct:
        try:
            raw = artifacts[reference["artifact_id"]]
        except KeyError as exc:
            raise LaneNeutralProductComparisonRejected(
                "comparison direct dependency is absent") from exc
        _reference_matches_raw(
            reference, raw, "comparison direct dependency")
    try:
        head = PRODUCT.validate_head(_load_json(
            artifacts, p3["active_head"], "P3 active head"))
        snapshot = PRODUCT.validate_snapshot(_load_json(
            artifacts, p3["current_snapshot"], "P3 current snapshot"))
    except (KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralProductComparisonRejected(
            "P3 head or snapshot failed exact replay") from exc
    if (
            head["body"]["active_snapshot"] != p3["current_snapshot"] or
            head["body"]["generation"] != p3["generation"] or
            snapshot["body"]["generation"] != p3["generation"] or
            snapshot["body"]["applied_release_packages"] !=
                p3["applied_release_packages"] or
            sorted(
                (row["record_revision"]
                 for row in snapshot["body"]["records"]),
                key=lambda row: row["artifact_id"]) !=
                    p3["record_revisions"]):
        raise LaneNeutralProductComparisonRejected(
            "P3 head, snapshot, package, or record lineage changed")

    records = {}
    for reference in p3["record_revisions"]:
        try:
            record = PRODUCT.validate_record(_load_json(
                artifacts, reference, "P3 current record"))
        except (KeyError, TypeError, ValueError) as exc:
            raise LaneNeutralProductComparisonRejected(
                "P3 current record failed exact replay") from exc
        key = record["body"]["record_key"]
        if key in records:
            raise LaneNeutralProductComparisonRejected(
                "P3 repeats one current record key")
        records[key] = record

    package_reference = p3["applied_release_packages"][0]
    _load_json(artifacts, package_reference, "P3 release package")
    package = PACKAGE.loads_package(
        artifacts[package_reference["artifact_id"]])
    for reference in package["body"]["artifact_index"]:
        try:
            raw = artifacts[reference["artifact_id"]]
        except KeyError as exc:
            raise LaneNeutralProductComparisonRejected(
                "P3 package closure is incomplete") from exc
        _reference_matches_raw(reference, raw, "P3 package closure artifact")

    infos, _current_members = _assurance_infos(records, package, artifacts)
    scope = _scope_from_infos(infos)
    expected_p0 = _p0(records)
    expected_p1 = _p1(records, artifacts, scope, expected_p0, snapshot)
    expected_p2, expected_occurrences = _p2_and_occurrences(
        infos, artifacts, scope, expected_p1)
    body = exact["body"]
    if (
            scope != body["scope"] or expected_p0 != body["p0"] or
            expected_p1 != body["p1"] or expected_p2 != body["p2"] or
            expected_occurrences != p3["evidence_occurrences"]):
        raise LaneNeutralProductComparisonRejected(
            "P0-P3 projection differs from the retained exact source closure")

    for reference in p3["transaction_receipts"]:
        try:
            receipt = PRODUCT.validate_receipt(_load_json(
                artifacts, reference, "P3 transaction receipt"))
        except (KeyError, TypeError, ValueError) as exc:
            raise LaneNeutralProductComparisonRejected(
                "P3 transaction receipt failed exact replay") from exc
        receipt_body = receipt["body"]
        if (
                receipt_body["outcome"] != "COMMITTED" or
                receipt_body["release_package"] != package_reference or
                receipt_body["active_head"] != p3["active_head"] or
                receipt_body["current_snapshot"] != p3["current_snapshot"]):
            raise LaneNeutralProductComparisonRejected(
                "P3 transaction receipt changed the selected commit")
    return exact


class ResolvedLaneNeutralProductComparison:
    """Immutable process-local comparison plus its authenticated byte map."""

    __slots__ = ("_document_raw", "_artifacts", "_sealed")

    def __init__(self, document, artifacts):
        validate_comparison_with_artifacts(document, artifacts)
        object.__setattr__(self, "_document_raw", CI.canonical_bytes(document))
        object.__setattr__(self, "_artifacts", dict(artifacts))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("product comparisons are immutable")

    def __reduce__(self):
        raise TypeError("product comparisons are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("product comparisons are process-local")

    @property
    def document(self):
        return validate_comparison(
            CI.loads_exact_json(self._document_raw.decode("utf-8")))

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifacts))

    def artifact_bytes(self, artifact_id):
        try:
            return bytes(self._artifacts[artifact_id])
        except KeyError as exc:
            raise LaneNeutralProductComparisonRejected(
                "comparison artifact is absent") from exc
