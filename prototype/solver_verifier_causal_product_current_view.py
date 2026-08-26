"""Authority-free causal current view and guarded product writer candidate.

This module consumes either the established causal-family package or the
exact lane-neutral six-member package projection after their respective
solver, verifier, replay, quotient, and release-basis gates have completed.
It performs no category algebra and no equivalence search.  Its only
scientific operation is an exact join against the current product identity
keys while retaining every supplied presentation, membership, assurance,
origin, and source-package edge.

The physical transaction publishes immutable objects first, one immutable
head-revision root second, and atomically replaces the single active-head file
last.  A stopped transaction before the active-head replacement leaves the
old view selected; exact retry is idempotent.  Equal-address unequal-byte
input is quarantined by the common closed-artifact publisher.

All outputs remain release candidates.  This implementation mutates only a
caller-selected candidate product directory and grants no released rule,
current-view, writer, product, census, external-union, novelty, or genesis
authority.
"""

import fcntl
import hashlib
import os
import re
import stat
import tempfile

import canonical_identity as CI
import closed_artifact_archive as ARCHIVE
import solver_verifier_causal_family_release_package as RELEASE_PACKAGE
import solver_verifier_causal_family_release_qualification as QUALIFICATION
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_factorized_siblings_a1_product_projection \
    as LANE_NEUTRAL_PROJECTION
import solver_verifier_lane_neutral_factorized_siblings_a1_release_package \
    as LANE_NEUTRAL_PACKAGE


RECORD_SCHEMA = "scientific-causal-product-category-record@v1-candidate"
SNAPSHOT_SCHEMA = "scientific-causal-product-current-view@v1-candidate"
HEAD_SCHEMA = "scientific-causal-product-active-head@v1-candidate"
RECEIPT_SCHEMA = "scientific-causal-product-write-receipt@v1-candidate"

RECORD_PREFIX = "causal-product-category-record-sha256-"
SNAPSHOT_PREFIX = "causal-product-current-view-sha256-"
HEAD_PREFIX = "causal-product-active-head-sha256-"
RECEIPT_PREFIX = "causal-product-write-receipt-sha256-"

RECORD_TAG = "autotqft-causal-product-category-record@v1"
SNAPSHOT_TAG = "autotqft-causal-product-current-view@v1"
HEAD_TAG = "autotqft-causal-product-active-head@v1"
RECEIPT_TAG = "autotqft-causal-product-write-receipt@v1"
RECORD_KEY_TAG = "autotqft-causal-product-category-key@v1"

AUTHORITY = (
    "authority_free_causal_current_view_and_guarded_writer_candidate_"
    "no_rule_release_no_product_activation")

_OBJECT_DIRECTORY = "objects"
_ROOT_DIRECTORY = "head-revisions"
_ACTIVE_DIRECTORY = "active"
_LOCK_DIRECTORY = "locks"
_ACTIVE_HEAD_FILE = "HEAD.json"
_LOCK_FILE = "writer.lock"

_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_SOURCE_BLIND_MODES = frozenset({
    "source_blind_discovery", "source_blind_production"})
_LANES = frozenset({"category_coordinates", "symmetry_coordinates"})
_RELEASE_PACKAGE_SCHEMAS = frozenset({
    RELEASE_PACKAGE.SCHEMA, LANE_NEUTRAL_PACKAGE.SCHEMA})
_ASSURANCE_SCHEMAS = frozenset({
    QUALIFICATION.ASSURANCE_SCHEMA, LANE_NEUTRAL_PACKAGE.ASSURANCE_SCHEMA})
_EXPECTED_HEAD_UNSET = object()

_FALSE_AUTHORITY_FIELDS = (
    "released_authority",
    "released_current_view_authority",
    "released_writer_authority",
    "product_authority",
    "scientific_census_authority",
    "novelty_authority",
    "external_union_authority",
    "genesis_authority",
)


class CausalProductRejected(ValueError):
    """The candidate current view or transaction failed closed."""


class CausalProductIdentityConflict(CausalProductRejected):
    """Two exact current claims assign one presentation incompatibly."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    if not isinstance(raw, bytes):
        raw = CI.canonical_bytes(raw)
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix, tag, body):
    return prefix + _sha256(CI.canonical_bytes([tag, body]))


def _validate_prefixed_digest(value, prefix, label):
    if (
            not isinstance(value, str) or not value.startswith(prefix) or
            not _HEX64.fullmatch(value[len(prefix):])):
        raise CausalProductRejected(label + " is not a typed digest")
    return value


def _validate_reference(reference, schema, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalProductRejected(
            label + " is not an exact artifact reference") from exc
    if reference["artifact_schema"] != schema:
        raise CausalProductRejected(label + " changed artifact profile")
    return reference


def _reference_matches_raw(reference, raw, label):
    _validate_reference(reference, reference.get("artifact_schema"), label)
    if not isinstance(raw, bytes):
        raise CausalProductRejected(label + " is not exact bytes")
    expected = CONTRACT.artifact_reference(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        raise CausalProductRejected(
            label + " bytes differ from their exact reference")
    return raw


def _document_reference(document, identity_field, schema, validator):
    exact = validator(document)
    raw = CI.canonical_bytes(exact)
    return CONTRACT.artifact_reference(
        exact[identity_field], schema, raw)


def _same_identity(left, right, label):
    try:
        same = (
            left["id"] == right["id"] and
            CI.compare_identity_for_write(left, right))
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalProductRejected(
            label + " is not one complete exact identity") from exc
    if not same:
        raise CausalProductRejected(label + " changed exact identity")
    return left


def _canonical_references(values, schema, label, *, allow_empty=False):
    if not isinstance(values, list) or (not values and not allow_empty):
        raise CausalProductRejected(label + " is not a nonempty list")
    for reference in values:
        _validate_reference(reference, schema, label)
    if values != sorted(values, key=lambda row: row["artifact_id"]):
        raise CausalProductRejected(label + " is not canonically ordered")
    identities = [row["artifact_id"] for row in values]
    if len(identities) != len(set(identities)):
        raise CausalProductRejected(label + " repeats an exact address")
    return values


def _merge_references(left, right, schema, label):
    by_id = {}
    for reference in list(left) + list(right):
        _validate_reference(reference, schema, label)
        artifact_id = reference["artifact_id"]
        prior = by_id.get(artifact_id)
        if prior is not None and prior != reference:
            raise CI.IdentityCollisionError(
                label + " has unequal references at one address")
        by_id[artifact_id] = _copy_exact(reference)
    return [by_id[key] for key in sorted(by_id)]


def _validate_release_package_reference(reference, label):
    if (
            not isinstance(reference, dict) or
            reference.get("artifact_schema") not in
                _RELEASE_PACKAGE_SCHEMAS):
        raise CausalProductRejected(label + " changed package profile")
    return _validate_reference(
        reference, reference["artifact_schema"], label)


def _validate_assurance_reference(reference, label):
    if (
            not isinstance(reference, dict) or
            reference.get("artifact_schema") not in _ASSURANCE_SCHEMAS):
        raise CausalProductRejected(label + " changed assurance profile")
    return _validate_reference(
        reference, reference["artifact_schema"], label)


def _canonical_release_package_references(
        values, label, *, allow_empty=False):
    if not isinstance(values, list) or (not values and not allow_empty):
        raise CausalProductRejected(label + " is not a nonempty list")
    for reference in values:
        _validate_release_package_reference(reference, label)
    if values != sorted(values, key=lambda row: row["artifact_id"]):
        raise CausalProductRejected(label + " is not canonically ordered")
    identities = [row["artifact_id"] for row in values]
    if len(identities) != len(set(identities)):
        raise CausalProductRejected(label + " repeats an exact address")
    return values


def _merge_release_package_references(left, right, label):
    by_id = {}
    for reference in list(left) + list(right):
        _validate_release_package_reference(reference, label)
        artifact_id = reference["artifact_id"]
        prior = by_id.get(artifact_id)
        if prior is not None and prior != reference:
            raise CI.IdentityCollisionError(
                label + " has unequal references at one address")
        by_id[artifact_id] = _copy_exact(reference)
    return [by_id[key] for key in sorted(by_id)]


def _exact_reference_map(values, label):
    by_id = {}
    for reference in values:
        artifact_id = reference["artifact_id"]
        prior = by_id.get(artifact_id)
        if prior is not None and prior != reference:
            raise CI.IdentityCollisionError(
                label + " has unequal references at one address")
        by_id[artifact_id] = reference
    return by_id


def _record_key(level, mathematical_identity):
    QUALIFICATION.RELEASE.validate_mathematical_identity(
        mathematical_identity, expected_level=level)
    return "causal-product-category-key-sha256-" + _sha256(
        CI.canonical_bytes([
            RECORD_KEY_TAG, level, mathematical_identity]))


def _record_reference(document):
    return _document_reference(
        document, "record_id", RECORD_SCHEMA, validate_record)


def snapshot_reference(document):
    return _document_reference(
        document, "snapshot_id", SNAPSHOT_SCHEMA, validate_snapshot)


def head_reference(document):
    return _document_reference(
        document, "head_revision_id", HEAD_SCHEMA, validate_head)


def _release_package_reference(document):
    exact = RELEASE_PACKAGE.validate_package(document)
    raw = CI.canonical_bytes(exact)
    return CONTRACT.artifact_reference(
        exact["package_id"], RELEASE_PACKAGE.SCHEMA, raw)


def _validate_member(member, level):
    fields = {
        "membership_claim", "logical_presentation",
        "physical_presentations", "assurance_occurrences",
    }
    if not isinstance(member, dict) or set(member) != fields:
        raise CausalProductRejected("product membership member changed")
    _validate_reference(
        member["membership_claim"],
        QUALIFICATION.RELEASE.MEMBERSHIP_SCHEMA,
        "product membership")
    logical_schema = (
        QUALIFICATION.C7.F_ARTIFACT.LOGICAL_SCHEMA if level == "F" else
        QUALIFICATION.C7.R_ARTIFACT.LOGICAL_SCHEMA)
    _validate_reference(
        member["logical_presentation"], logical_schema,
        "product logical presentation")
    presentation_schema = (
        "complete-exact-nf-presentation@v1" if level == "F" else
        "complete-exact-nfr-presentation@v1")
    _canonical_references(
        member["physical_presentations"], presentation_schema,
        "product physical presentations")
    occurrences = member["assurance_occurrences"]
    if (
            not isinstance(occurrences, list) or not occurrences or
            occurrences != sorted(
                occurrences,
                key=lambda row: (
                    row["assurance_claim"]["artifact_id"],
                    row["source_release_package"]["artifact_id"]))):
        raise CausalProductRejected(
            "product assurance occurrences are not canonical")
    occurrence_keys = []
    for occurrence in occurrences:
        if not isinstance(occurrence, dict) or set(occurrence) != {
                "assurance_claim", "physical_presentation",
                "origin_artifacts", "source_release_package",
                "source_lane", "source_modes"}:
            raise CausalProductRejected(
                "product assurance occurrence changed")
        _validate_assurance_reference(
            occurrence["assurance_claim"], "product assurance")
        _validate_reference(
            occurrence["physical_presentation"], presentation_schema,
            "product assurance physical presentation")
        _canonical_references(
            occurrence["origin_artifacts"],
            "scientific-proposal-origin@v1-candidate",
            "product assurance origins")
        _validate_release_package_reference(
            occurrence["source_release_package"],
            "product assurance source release package")
        if occurrence["source_lane"] not in _LANES:
            raise CausalProductRejected(
                "product assurance source lane changed")
        modes = occurrence["source_modes"]
        if (
                not isinstance(modes, list) or not modes or
                modes != sorted(modes) or len(modes) != len(set(modes)) or
                any(mode not in _SOURCE_BLIND_MODES for mode in modes)):
            raise CausalProductRejected(
                "product assurance source modes changed")
        occurrence_keys.append((
            occurrence["assurance_claim"]["artifact_id"],
            occurrence["source_release_package"]["artifact_id"]))
    if len(occurrence_keys) != len(set(occurrence_keys)):
        raise CausalProductRejected(
            "product repeats one assurance/package occurrence")
    physical = _exact_reference_map(
        member["physical_presentations"],
        "product physical presentation set")
    occurrence_physical = _exact_reference_map(
        [row["physical_presentation"] for row in occurrences],
        "product physical presentation occurrences")
    if physical != occurrence_physical:
        raise CausalProductRejected(
            "product physical presentation occurrence accounting changed")
    return member


def validate_record(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalProductRejected(
            "product category record is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {"schema", "record_id", "body"} or
            exact["schema"] != RECORD_SCHEMA or
            not isinstance(exact["body"], dict)):
        raise CausalProductRejected("product category envelope changed")
    body = exact["body"]
    fields = {
        "activation", "authority", "record_key", "category_level",
        "mathematical_category_identity", "memberships",
        "source_release_packages", "source_lanes",
        "physical_presentation_count", "logical_presentation_count",
        "membership_count", "assurance_occurrence_count",
        "assurance_artifact_count", "origin_occurrence_count",
        "origin_artifact_count",
        "one_record_per_complete_mathematical_identity",
        "all_physical_presentations_retained",
        "all_logical_presentations_retained", "all_memberships_retained",
        "all_assurances_retained", "all_origin_occurrences_retained",
        "category_algebra_recomputed", "equivalence_recomputed",
        *_FALSE_AUTHORITY_FIELDS,
    }
    level = body.get("category_level")
    if (
            set(body) != fields or
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or level not in {"F", "R"} or
            any(body[field] is not True for field in (
                "one_record_per_complete_mathematical_identity",
                "all_physical_presentations_retained",
                "all_logical_presentations_retained",
                "all_memberships_retained",
                "all_assurances_retained",
                "all_origin_occurrences_retained")) or
            body["category_algebra_recomputed"] is not False or
            body["equivalence_recomputed"] is not False or
            any(body[field] is not False
                for field in _FALSE_AUTHORITY_FIELDS)):
        raise CausalProductRejected(
            "product category record crossed its claim boundary")
    QUALIFICATION.RELEASE.validate_mathematical_identity(
        body["mathematical_category_identity"], expected_level=level)
    if body["record_key"] != _record_key(
            level, body["mathematical_category_identity"]):
        raise CausalProductRejected("product category key changed")
    memberships = body["memberships"]
    if (
            not isinstance(memberships, list) or not memberships or
            memberships != sorted(
                memberships,
                key=lambda row: row["membership_claim"]["artifact_id"])):
        raise CausalProductRejected(
            "product memberships are not canonical")
    for member in memberships:
        _validate_member(member, level)
    membership_ids = [
        row["membership_claim"]["artifact_id"] for row in memberships]
    if len(membership_ids) != len(set(membership_ids)):
        raise CausalProductRejected("product repeats one membership")
    packages = _canonical_release_package_references(
        body["source_release_packages"], "record release packages")
    lanes = body["source_lanes"]
    if (
            not isinstance(lanes, list) or not lanes or
            lanes != sorted(lanes) or len(lanes) != len(set(lanes)) or
            any(lane not in _LANES for lane in lanes)):
        raise CausalProductRejected("record source lanes changed")
    member_packages = _exact_reference_map([
        occurrence["source_release_package"]
        for row in memberships
        for occurrence in row["assurance_occurrences"]],
        "product source release package occurrences")
    member_lanes = {
        occurrence["source_lane"] for row in memberships
        for occurrence in row["assurance_occurrences"]}
    if (
            member_packages != _exact_reference_map(
                packages, "record source release packages") or
            member_lanes != set(lanes) or
            body["physical_presentation_count"] != sum(
                len(row["physical_presentations"])
                for row in memberships) or
            body["logical_presentation_count"] != len(memberships) or
            body["membership_count"] != len(memberships) or
            body["assurance_occurrence_count"] != sum(
                len(row["assurance_occurrences"])
                for row in memberships) or
            body["assurance_artifact_count"] != len({
                occurrence["assurance_claim"]["artifact_id"]
                for row in memberships
                for occurrence in row["assurance_occurrences"]}) or
            body["origin_occurrence_count"] != sum(
                len(occurrence["origin_artifacts"])
                for row in memberships
                for occurrence in row["assurance_occurrences"]) or
            body["origin_artifact_count"] != len({
                reference["artifact_id"]
                for row in memberships
                for occurrence in row["assurance_occurrences"]
                for reference in occurrence["origin_artifacts"]})):
        raise CausalProductRejected("product record accounting changed")
    if exact["record_id"] != _content_id(
            RECORD_PREFIX, RECORD_TAG, body):
        raise CausalProductRejected("product record address changed")
    return exact


def _snapshot_record_sort(row):
    return (0 if row["category_level"] == "F" else 1,
            row["record_key"])


def validate_snapshot(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalProductRejected(
            "causal current view is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {"schema", "snapshot_id", "body"} or
            exact["schema"] != SNAPSHOT_SCHEMA or
            not isinstance(exact["body"], dict)):
        raise CausalProductRejected("causal current-view envelope changed")
    body = exact["body"]
    fields = {
        "activation", "authority", "generation", "previous_snapshot",
        "applied_release_packages", "records", "source_lanes",
        "record_count", "fusion_category_count", "braided_category_count",
        "physical_presentation_count", "logical_presentation_count",
        "membership_count", "assurance_occurrence_count",
        "assurance_artifact_count", "origin_occurrence_count",
        "origin_artifact_count", "release_package_count",
        "genesis_empty_state", "exact_snapshot_authentication_established",
        "one_current_record_per_complete_mathematical_identity",
        "one_current_membership_per_logical_presentation",
        "one_current_membership_per_physical_presentation",
        "complete_applied_package_accounting",
        "declared_source_modes_source_blind",
        "category_algebra_recomputed", "equivalence_recomputed",
        "external_source_influence_closure_established",
        *_FALSE_AUTHORITY_FIELDS,
    }
    if (
            set(body) != fields or
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            not isinstance(body["generation"], int) or
            isinstance(body["generation"], bool) or
            body["generation"] < 0 or
            any(body[field] is not True for field in (
                "exact_snapshot_authentication_established",
                "one_current_record_per_complete_mathematical_identity",
                "one_current_membership_per_logical_presentation",
                "one_current_membership_per_physical_presentation",
                "complete_applied_package_accounting",
                "declared_source_modes_source_blind")) or
            any(body[field] is not False for field in (
                "category_algebra_recomputed", "equivalence_recomputed",
                "external_source_influence_closure_established")) or
            any(body[field] is not False
                for field in _FALSE_AUTHORITY_FIELDS)):
        raise CausalProductRejected(
            "causal current view crossed its claim boundary")
    previous = body["previous_snapshot"]
    if body["generation"] == 0:
        if previous is not None or body["genesis_empty_state"] is not True:
            raise CausalProductRejected("empty current view changed lineage")
    else:
        if (
                body["genesis_empty_state"] is not False or
                (body["generation"] == 1 and previous is not None) or
                (body["generation"] > 1 and previous is None)):
            raise CausalProductRejected(
                "nonempty current view changed lineage")
        if previous is not None:
            _validate_reference(
                previous, SNAPSHOT_SCHEMA, "previous current-view snapshot")
    packages = _canonical_release_package_references(
        body["applied_release_packages"],
        "current-view release packages", allow_empty=True)
    records = body["records"]
    if (
            not isinstance(records, list) or
            records != sorted(records, key=_snapshot_record_sort)):
        raise CausalProductRejected(
            "current-view record index is not canonical")
    record_keys = []
    record_ids = []
    for row in records:
        if not isinstance(row, dict) or set(row) != {
                "record_key", "category_level",
                "mathematical_category_identity", "record_revision"}:
            raise CausalProductRejected("current-view record row changed")
        level = row["category_level"]
        if level not in {"F", "R"}:
            raise CausalProductRejected("current-view category level changed")
        QUALIFICATION.RELEASE.validate_mathematical_identity(
            row["mathematical_category_identity"], expected_level=level)
        if row["record_key"] != _record_key(
                level, row["mathematical_category_identity"]):
            raise CausalProductRejected("current-view record key changed")
        _validate_reference(
            row["record_revision"], RECORD_SCHEMA,
            "current-view record revision")
        record_keys.append(row["record_key"])
        record_ids.append(row["record_revision"]["artifact_id"])
    if (
            len(record_keys) != len(set(record_keys)) or
            len(record_ids) != len(set(record_ids))):
        raise CausalProductRejected(
            "current view repeats a category record")
    lanes = body["source_lanes"]
    if (
            not isinstance(lanes, list) or lanes != sorted(lanes) or
            len(lanes) != len(set(lanes)) or
            any(lane not in _LANES for lane in lanes)):
        raise CausalProductRejected("current-view source lanes changed")
    integer_fields = (
        "record_count", "fusion_category_count",
        "braided_category_count", "physical_presentation_count",
        "logical_presentation_count", "membership_count",
        "assurance_occurrence_count", "assurance_artifact_count",
        "origin_occurrence_count", "origin_artifact_count",
        "release_package_count")
    if any(
            not isinstance(body[field], int) or
            isinstance(body[field], bool) or body[field] < 0
            for field in integer_fields):
        raise CausalProductRejected("current-view count is invalid")
    if (
            body["record_count"] != len(records) or
            body["fusion_category_count"] != sum(
                row["category_level"] == "F" for row in records) or
            body["braided_category_count"] != sum(
                row["category_level"] == "R" for row in records) or
            body["release_package_count"] != len(packages) or
            bool(records) != bool(packages) or
            bool(records) != bool(lanes) or
            (body["generation"] == 0) != (not records)):
        raise CausalProductRejected("current-view top-level accounting changed")
    if exact["snapshot_id"] != _content_id(
            SNAPSHOT_PREFIX, SNAPSHOT_TAG, body):
        raise CausalProductRejected("current-view address changed")
    return exact


def validate_head(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalProductRejected("active head is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {"schema", "head_revision_id", "body"} or
            exact["schema"] != HEAD_SCHEMA or
            not isinstance(exact["body"], dict)):
        raise CausalProductRejected("active-head envelope changed")
    body = exact["body"]
    fields = {
        "activation", "authority", "generation", "active_snapshot",
        "previous_head_revision_id", "single_active_head_required",
        "objects_first_head_root_last_required",
        "atomic_active_head_replacement_required",
        *_FALSE_AUTHORITY_FIELDS,
    }
    previous = body.get("previous_head_revision_id")
    if (
            set(body) != fields or
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            not isinstance(body["generation"], int) or
            isinstance(body["generation"], bool) or
            body["generation"] < 1 or
            (previous is not None and (
                not isinstance(previous, str) or
                not previous.startswith(HEAD_PREFIX) or
                not _HEX64.fullmatch(previous[len(HEAD_PREFIX):]))) or
            any(body[field] is not True for field in (
                "single_active_head_required",
                "objects_first_head_root_last_required",
                "atomic_active_head_replacement_required")) or
            any(body[field] is not False
                for field in _FALSE_AUTHORITY_FIELDS)):
        raise CausalProductRejected("active head crossed its claim boundary")
    _validate_reference(
        body["active_snapshot"], SNAPSHOT_SCHEMA,
        "active current-view snapshot")
    if exact["head_revision_id"] != _content_id(
            HEAD_PREFIX, HEAD_TAG, body):
        raise CausalProductRejected("active-head address changed")
    return exact


def validate_receipt(document):
    try:
        exact = _copy_exact(document)
    except (TypeError, ValueError) as exc:
        raise CausalProductRejected("write receipt is not exact JSON") from exc
    if (
            not isinstance(exact, dict) or
            set(exact) != {"schema", "receipt_id", "body"} or
            exact["schema"] != RECEIPT_SCHEMA or
            not isinstance(exact["body"], dict)):
        raise CausalProductRejected("write receipt envelope changed")
    body = exact["body"]
    fields = {
        "activation", "authority", "outcome", "release_package",
        "expected_previous_head_revision_id", "active_head",
        "current_snapshot", "prewrite_current_view_load_count",
        "postwrite_fresh_reload_count",
        "input_release_package_load_count", "objects_published",
        "objects_idempotent", "head_root_publication",
        "active_head_replacement", "product_mutation_performed",
        "commit_response_loss_recovered",
        "category_algebra_recomputed", "equivalence_recomputed",
        "declared_source_modes_source_blind",
        "external_source_influence_closure_established",
        *_FALSE_AUTHORITY_FIELDS,
    }
    expected = body.get("expected_previous_head_revision_id")
    if expected is not None:
        _validate_prefixed_digest(expected, HEAD_PREFIX, "expected old head")
    if (
            set(body) != fields or
            body["activation"] != "scientific-milestone-candidate" or
            body["authority"] != AUTHORITY or
            body["outcome"] not in {
                "COMMITTED", "IDEMPOTENT", "RECOVERED_COMMIT"} or
            body["prewrite_current_view_load_count"] != 1 or
            body["postwrite_fresh_reload_count"] !=
                (1 if body["outcome"] == "COMMITTED" else 0) or
            body["input_release_package_load_count"] != 1 or
            any(not isinstance(body[field], int) or
                isinstance(body[field], bool) or body[field] < 0
                for field in ("objects_published", "objects_idempotent")) or
            body["head_root_publication"] not in {
                "PUBLISHED", "IDEMPOTENT", "UNCHANGED"} or
            body["active_head_replacement"] not in {
                "REPLACED", "UNCHANGED"} or
            body["product_mutation_performed"] !=
                (body["outcome"] == "COMMITTED") or
            body["commit_response_loss_recovered"] !=
                (body["outcome"] == "RECOVERED_COMMIT") or
            body["category_algebra_recomputed"] is not False or
            body["equivalence_recomputed"] is not False or
            body["declared_source_modes_source_blind"] is not True or
            body["external_source_influence_closure_established"] is not
                False or
            any(body[field] is not False
                for field in _FALSE_AUTHORITY_FIELDS)):
        raise CausalProductRejected("write receipt crossed its claim boundary")
    _validate_release_package_reference(
        body["release_package"], "write receipt release package")
    _validate_reference(
        body["active_head"], HEAD_SCHEMA, "write receipt active head")
    _validate_reference(
        body["current_snapshot"], SNAPSHOT_SCHEMA,
        "write receipt current snapshot")
    if body["outcome"] == "COMMITTED":
        if (
                body["head_root_publication"] not in {
                    "PUBLISHED", "IDEMPOTENT"} or
                body["active_head_replacement"] != "REPLACED"):
            raise CausalProductRejected("committed receipt changed write state")
    elif (
            body["head_root_publication"] != "UNCHANGED" or
            body["active_head_replacement"] != "UNCHANGED" or
            body["objects_published"] != 0 or
            body["objects_idempotent"] != 0):
        raise CausalProductRejected(
            "nonmutating receipt changed write state")
    if exact["receipt_id"] != _content_id(
            RECEIPT_PREFIX, RECEIPT_TAG, body):
        raise CausalProductRejected("write receipt address changed")
    return exact


def _empty_snapshot():
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "generation": 0,
        "previous_snapshot": None,
        "applied_release_packages": [],
        "records": [],
        "source_lanes": [],
        "record_count": 0,
        "fusion_category_count": 0,
        "braided_category_count": 0,
        "physical_presentation_count": 0,
        "logical_presentation_count": 0,
        "membership_count": 0,
        "assurance_occurrence_count": 0,
        "assurance_artifact_count": 0,
        "origin_occurrence_count": 0,
        "origin_artifact_count": 0,
        "release_package_count": 0,
        "genesis_empty_state": True,
        "exact_snapshot_authentication_established": True,
        "one_current_record_per_complete_mathematical_identity": True,
        "one_current_membership_per_logical_presentation": True,
        "one_current_membership_per_physical_presentation": True,
        "complete_applied_package_accounting": True,
        "declared_source_modes_source_blind": True,
        "category_algebra_recomputed": False,
        "equivalence_recomputed": False,
        "external_source_influence_closure_established": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    return validate_snapshot({
        "schema": SNAPSHOT_SCHEMA,
        "snapshot_id": _content_id(SNAPSHOT_PREFIX, SNAPSHOT_TAG, body),
        "body": body,
    })


def _ensure_directory(path):
    path = os.path.abspath(path)
    if os.path.lexists(path):
        if os.path.islink(path) or not os.path.isdir(path):
            raise CausalProductRejected(
                "candidate product path is not a real directory")
        return path
    parent = os.path.dirname(path)
    if not parent or parent == path:
        raise CausalProductRejected("candidate product path has no parent")
    os.makedirs(parent, exist_ok=True)
    try:
        os.mkdir(path)
    except FileExistsError:
        if os.path.islink(path) or not os.path.isdir(path):
            raise CausalProductRejected(
                "candidate product path appeared as a non-directory")
    ARCHIVE._fsync_directory(path)
    ARCHIVE._fsync_directory(parent)
    return path


def _layout(product_directory, *, create):
    product = os.path.abspath(product_directory)
    if not create and not os.path.exists(product):
        return product, None, None, None, None
    if create:
        product = _ensure_directory(product)
        directories = [
            _ensure_directory(os.path.join(product, name))
            for name in (
                _OBJECT_DIRECTORY, _ROOT_DIRECTORY, _ACTIVE_DIRECTORY,
                _LOCK_DIRECTORY)]
    else:
        if os.path.islink(product) or not os.path.isdir(product):
            raise CausalProductRejected(
                "candidate product layout is unavailable")
        directories = []
        for name in (
                _OBJECT_DIRECTORY, _ROOT_DIRECTORY, _ACTIVE_DIRECTORY,
                _LOCK_DIRECTORY):
            path = os.path.join(product, name)
            if os.path.islink(path) or not os.path.isdir(path):
                raise CausalProductRejected(
                    "candidate product subdirectory is unavailable")
            directories.append(path)
    return (product, *directories)


def _read_regular(path, label):
    try:
        metadata = os.lstat(path)
    except FileNotFoundError:
        raise
    if not stat.S_ISREG(metadata.st_mode):
        raise CausalProductRejected(label + " is not a regular file")
    with open(path, "rb") as handle:
        return handle.read()


def _object_path(objects_directory, artifact_id):
    return os.path.join(
        objects_directory,
        ARCHIVE._layout_name(
            "causal-product-object", artifact_id, ".bin"))


def _root_path(roots_directory, head_revision_id):
    return os.path.join(
        roots_directory,
        ARCHIVE._layout_name(
            "causal-product-head", head_revision_id, ".json"))


def _active_path(active_directory):
    return os.path.join(active_directory, _ACTIVE_HEAD_FILE)


def _read_object(reference, objects_directory, cache):
    artifact_id = reference["artifact_id"]
    raw = cache.get(artifact_id)
    if raw is None:
        try:
            raw = _read_regular(
                _object_path(objects_directory, artifact_id),
                "candidate product object")
        except FileNotFoundError as exc:
            raise CausalProductRejected(
                "candidate product references an absent object") from exc
        cache[artifact_id] = raw
    _reference_matches_raw(reference, raw, "candidate product object")
    return raw


def _loads_exact(raw, validator, label):
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise CausalProductRejected(label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CausalProductRejected(label + " is not canonical JSON")
    try:
        return validator(document)
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, CausalProductRejected):
            raise
        raise CausalProductRejected(label + " failed validation") from exc


_AUTHENTICATED_PUBLIC_REOPEN = object()


class ResolvedCausalProductCurrentView:
    """Immutable process-local authenticated view of one active candidate."""

    __slots__ = (
        "_snapshot_raw", "_head_raw", "_record_raw", "_artifact_raw",
        "_authenticated_artifact_closure", "_sealed")

    def __init__(
            self, snapshot, head, records, artifacts=None,
            _reopen_token=None):
        object.__setattr__(self, "_snapshot_raw", CI.canonical_bytes(snapshot))
        object.__setattr__(
            self, "_head_raw", None if head is None else
            CI.canonical_bytes(head))
        object.__setattr__(
            self, "_record_raw", {
                key: CI.canonical_bytes(value)
                for key, value in records.items()})
        if artifacts is None:
            artifacts = {}
        if (
                not isinstance(artifacts, dict) or
                any(not isinstance(key, str) or not isinstance(raw, bytes)
                    for key, raw in artifacts.items())):
            raise CausalProductRejected(
                "resolved current-view artifacts are not exact bytes")
        object.__setattr__(self, "_artifact_raw", dict(artifacts))
        object.__setattr__(
            self, "_authenticated_artifact_closure",
            _reopen_token is _AUTHENTICATED_PUBLIC_REOPEN)
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        raise AttributeError("causal product current views are immutable")

    def __reduce__(self):
        raise TypeError("causal product current views are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("causal product current views are process-local")

    @property
    def snapshot(self):
        return _loads_exact(
            self._snapshot_raw, validate_snapshot, "cached current snapshot")

    @property
    def head(self):
        if self._head_raw is None:
            return None
        return _loads_exact(self._head_raw, validate_head, "cached active head")

    @property
    def head_revision_id(self):
        return None if self.head is None else self.head["head_revision_id"]

    @property
    def records(self):
        return {
            key: _loads_exact(raw, validate_record, "cached product record")
            for key, raw in self._record_raw.items()}

    @property
    def artifact_ids(self):
        """Return the authenticated object IDs resolved during public reopen."""
        return tuple(sorted(self._artifact_raw))

    @property
    def authenticated_artifact_closure(self):
        """Report whether public reopen authenticated the cached closure."""
        return self._authenticated_artifact_closure

    def artifact_bytes(self, artifact_id):
        """Return one authenticated exact object without exposing mutable state."""
        if not isinstance(artifact_id, str):
            raise CausalProductRejected(
                "resolved current-view artifact ID is not text")
        try:
            return bytes(self._artifact_raw[artifact_id])
        except KeyError as exc:
            raise CausalProductRejected(
                "resolved current-view artifact is absent") from exc


def _observe_current_view(observer, phase):
    if observer is not None:
        if not callable(observer):
            raise TypeError("current-view observer must be callable")
        observer(phase)


def open_current_view(
        product_directory, *, expected_head_revision_id=_EXPECTED_HEAD_UNSET,
        _reopen_observer=None):
    """Load and authenticate the active candidate snapshot exactly once."""
    _observe_current_view(_reopen_observer, "reopen_started")
    if (
            expected_head_revision_id is not _EXPECTED_HEAD_UNSET and
            expected_head_revision_id is not None):
        _validate_prefixed_digest(
            expected_head_revision_id, HEAD_PREFIX, "expected active head")
    product, objects, roots, active, _locks = _layout(
        product_directory, create=False)
    if objects is None:
        if expected_head_revision_id not in {_EXPECTED_HEAD_UNSET, None}:
            raise CausalProductRejected(
                "expected an active head in an absent candidate product")
        resolved = ResolvedCausalProductCurrentView(
            _empty_snapshot(), None, {}, {}, _AUTHENTICATED_PUBLIC_REOPEN)
        _observe_current_view(_reopen_observer, "empty_view_returned")
        return resolved
    active_entries = sorted(os.listdir(active))
    if active_entries not in ([], [_ACTIVE_HEAD_FILE]):
        raise CausalProductRejected(
            "candidate product has more than one active-head surface")
    if not active_entries:
        if expected_head_revision_id not in {_EXPECTED_HEAD_UNSET, None}:
            raise CausalProductRejected("expected active head is absent")
        resolved = ResolvedCausalProductCurrentView(
            _empty_snapshot(), None, {}, {}, _AUTHENTICATED_PUBLIC_REOPEN)
        _observe_current_view(_reopen_observer, "empty_view_returned")
        return resolved

    head_raw = _read_regular(_active_path(active), "active candidate head")
    head = _loads_exact(head_raw, validate_head, "active candidate head")
    if (
            expected_head_revision_id is not _EXPECTED_HEAD_UNSET and
            head["head_revision_id"] != expected_head_revision_id):
        raise CausalProductRejected("active head differs from expected old head")
    root_raw = _read_regular(
        _root_path(roots, head["head_revision_id"]),
        "archived active-head revision")
    if root_raw != head_raw:
        raise CausalProductRejected(
            "active head differs from its immutable root revision")
    _observe_current_view(_reopen_observer, "active_head_validated")

    cache = {}
    snapshot_ref = head["body"]["active_snapshot"]
    snapshot_raw = _read_object(snapshot_ref, objects, cache)
    snapshot = _loads_exact(
        snapshot_raw, validate_snapshot, "active current snapshot")
    if (
            snapshot["snapshot_id"] != snapshot_ref["artifact_id"] or
            snapshot["body"]["generation"] != head["body"]["generation"]):
        raise CausalProductRejected("active head changed its snapshot")
    _observe_current_view(_reopen_observer, "active_snapshot_validated")

    # The mutable selector has one active value, while every prior immutable
    # head revision remains an exact lineage edge.  Bind the head chain to the
    # snapshot chain so neither history can be spliced independently.
    prior_head_id = head["body"]["previous_head_revision_id"]
    prior_snapshot_reference = snapshot["body"]["previous_snapshot"]
    expected_head_generation = head["body"]["generation"] - 1
    seen_heads = {head["head_revision_id"]}
    while prior_head_id is not None:
        if prior_head_id in seen_heads:
            raise CausalProductRejected("active-head lineage contains a cycle")
        seen_heads.add(prior_head_id)
        try:
            prior_head_raw = _read_regular(
                _root_path(roots, prior_head_id),
                "previous active-head revision")
        except FileNotFoundError as exc:
            raise CausalProductRejected(
                "active-head lineage references an absent revision") from exc
        prior_head = _loads_exact(
            prior_head_raw, validate_head, "previous active-head revision")
        if (
                prior_head["head_revision_id"] != prior_head_id or
                prior_head["body"]["generation"] !=
                    expected_head_generation or
                prior_snapshot_reference is None or
                prior_head["body"]["active_snapshot"] !=
                    prior_snapshot_reference):
            raise CausalProductRejected(
                "active-head and current-snapshot lineages differ")
        prior_snapshot_raw = _read_object(
            prior_snapshot_reference, objects, cache)
        prior_snapshot = _loads_exact(
            prior_snapshot_raw, validate_snapshot,
            "head-linked previous snapshot")
        prior_snapshot_reference = prior_snapshot["body"][
            "previous_snapshot"]
        expected_head_generation -= 1
        prior_head_id = prior_head["body"]["previous_head_revision_id"]
    if expected_head_generation != 0 or prior_snapshot_reference is not None:
        raise CausalProductRejected(
            "active-head lineage does not terminate at genesis")

    # Preserve exact immutable lineage without recomputing any mathematics.
    previous = snapshot["body"]["previous_snapshot"]
    seen = {snapshot["snapshot_id"]}
    expected_generation = snapshot["body"]["generation"] - 1
    while previous is not None:
        if previous["artifact_id"] in seen:
            raise CausalProductRejected("current-view lineage contains a cycle")
        seen.add(previous["artifact_id"])
        prior_raw = _read_object(previous, objects, cache)
        prior = _loads_exact(
            prior_raw, validate_snapshot, "previous current snapshot")
        if prior["body"]["generation"] != expected_generation:
            raise CausalProductRejected(
                "current-view lineage skipped a generation")
        expected_generation -= 1
        previous = prior["body"]["previous_snapshot"]
    if expected_generation != 0:
        raise CausalProductRejected(
            "current-view lineage does not terminate at genesis")
    _observe_current_view(_reopen_observer, "lineage_validated")

    records = {}
    totals = {
        "physical_presentation_count": 0,
        "logical_presentation_count": 0,
        "membership_count": 0,
        "assurance_occurrence_count": 0,
        "origin_occurrence_count": 0,
    }
    assurance_artifact_ids = set()
    origin_artifact_ids = set()
    record_package_ids = set()
    record_lanes = set()
    for row in snapshot["body"]["records"]:
        raw = _read_object(row["record_revision"], objects, cache)
        record = _loads_exact(raw, validate_record, "current product record")
        record_body = record["body"]
        if (
                record["record_id"] !=
                    row["record_revision"]["artifact_id"] or
                record_body["record_key"] != row["record_key"] or
                record_body["category_level"] != row["category_level"] or
                not CI.compare_identity_for_write(
                    record_body["mathematical_category_identity"],
                    row["mathematical_category_identity"])):
            raise CausalProductRejected(
                "current-view record index changed its record")
        records[row["record_key"]] = record
        for field in totals:
            totals[field] += record_body[field]
        record_package_ids.update(
            reference["artifact_id"] for reference in
            record_body["source_release_packages"])
        record_lanes.update(record_body["source_lanes"])
        for member in record_body["memberships"]:
            for occurrence in member["assurance_occurrences"]:
                assurance_artifact_ids.add(
                    occurrence["assurance_claim"]["artifact_id"])
                origin_artifact_ids.update(
                    reference["artifact_id"]
                    for reference in occurrence["origin_artifacts"])
    for field, value in totals.items():
        if snapshot["body"][field] != value:
            raise CausalProductRejected(
                "current-view aggregate record accounting changed")
    if (
            snapshot["body"]["assurance_artifact_count"] !=
                len(assurance_artifact_ids) or
            snapshot["body"]["origin_artifact_count"] !=
                len(origin_artifact_ids)):
        raise CausalProductRejected(
            "current-view unique evidence accounting changed")
    ownership_counts = _validate_snapshot_wide_ownership(records)
    if (
            ownership_counts["membership_count"] !=
                snapshot["body"]["membership_count"] or
            ownership_counts["logical_presentation_count"] !=
                snapshot["body"]["logical_presentation_count"] or
            ownership_counts["physical_presentation_count"] !=
                snapshot["body"]["physical_presentation_count"]):
        raise CausalProductRejected(
            "current-view global ownership accounting changed")
    _observe_current_view(_reopen_observer, "records_validated")

    package_ids = set()
    expected_records = {}
    for reference in snapshot["body"]["applied_release_packages"]:
        _observe_current_view(
            _reopen_observer, "release_package_replay_started")
        package_raw = _read_object(reference, objects, cache)
        source = _stored_transaction_source(
            reference, package_raw, objects, cache)
        _observe_current_view(
            _reopen_observer, "release_package_replay_completed")
        incoming = source["incoming"]
        for key, record in incoming.items():
            if key in expected_records:
                expected_records[key] = _merge_records(
                    expected_records[key], record)
            else:
                expected_records[key] = record
        package_ids.add(reference["artifact_id"])
    if (
            package_ids != record_package_ids or
            set(snapshot["body"]["source_lanes"]) != record_lanes or
            expected_records != records):
        raise CausalProductRejected(
            "current-view package/lane/content accounting differs from its "
            "records")
    resolved = ResolvedCausalProductCurrentView(
        snapshot, head, records, cache, _AUTHENTICATED_PUBLIC_REOPEN)
    _observe_current_view(_reopen_observer, "reopen_completed")
    return resolved


def _validate_source_blind_origins(resolved_package, qualification):
    lane = qualification["body"]["source_lane"]
    if lane not in _LANES:
        raise CausalProductRejected("release package has an unknown lane")
    modes_by_assurance = {}
    for assurance in qualification["body"]["assurances"]:
        body = assurance["body"]
        assurance_modes = set()
        for reference in body["origin_artifacts"]:
            _validate_reference(
                reference, "scientific-proposal-origin@v1-candidate",
                "qualified proposal origin")
            raw = resolved_package.artifact_bytes(reference["artifact_id"])
            _reference_matches_raw(reference, raw, "qualified proposal origin")
            try:
                origin = CI.loads_exact_json(raw.decode("utf-8"))
            except (UnicodeDecodeError, ValueError) as exc:
                raise CausalProductRejected(
                    "qualified proposal origin is not exact JSON") from exc
            if CI.canonical_bytes(origin) != raw:
                raise CausalProductRejected(
                    "qualified proposal origin is not canonical")
            origin_body = origin.get("body")
            fields = {
                "authority", "lane", "route", "source_mode",
                "input_artifacts", "producer_artifacts", "raw_origin_id",
                "solver_index", "proposal_artifact", "scientific_verdict",
                "coverage_authority", "equivalence_authority",
                "category_identity_authority", "admission_authority",
                "writer_authority", "product_authority",
            }
            if (
                    not isinstance(origin, dict) or set(origin) != {
                        "schema", "canonicalizer", "digest_algorithm",
                        "origin_id", "body"} or
                    origin["schema"] !=
                        "scientific-proposal-origin@v1-candidate" or
                    origin["canonicalizer"] != CONTRACT.CANONICALIZER or
                    origin["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
                    not isinstance(origin_body, dict) or
                    set(origin_body) != fields or
                    origin_body["authority"] != (
                        "untrusted_proposal_origin_no_verdict_no_identity_"
                        "no_writer") or
                    origin_body["lane"] != lane or
                    origin_body["source_mode"] not in _SOURCE_BLIND_MODES or
                    origin_body["proposal_artifact"] != body["presentation"] or
                    origin_body["scientific_verdict"] != "NONE" or
                    any(origin_body[field] is not False for field in (
                        "coverage_authority", "equivalence_authority",
                        "category_identity_authority", "admission_authority",
                        "writer_authority", "product_authority"))):
                raise CausalProductRejected(
                    "qualified origin is not a source-blind causal origin")
            expected_id = "proposal-origin-sha256-" + _sha256(
                CI.canonical_bytes([
                    "autotqft-scientific-proposal-origin@v1", origin_body]))
            if origin["origin_id"] != expected_id:
                raise CausalProductRejected(
                    "qualified proposal origin address changed")
            assurance_modes.add(origin_body["source_mode"])
        if not assurance_modes:
            raise CausalProductRejected(
                "qualified assurance contains no source-blind origin")
        assurance_id = QUALIFICATION._assurance_reference(
            assurance)["artifact_id"]
        modes_by_assurance[assurance_id] = sorted(assurance_modes)
    if not modes_by_assurance:
        raise CausalProductRejected(
            "release package contains no source-blind origin")
    return lane, modes_by_assurance


def _incoming_record_rows(resolved_package, package_reference):
    qualification = resolved_package.qualification
    lane, modes_by_assurance = _validate_source_blind_origins(
        resolved_package, qualification)
    assurances = {}
    for assurance in qualification["body"]["assurances"]:
        reference = QUALIFICATION._assurance_reference(assurance)
        raw = resolved_package.artifact_bytes(reference["artifact_id"])
        _reference_matches_raw(reference, raw, "qualified assurance")
        if CI.canonical_bytes(assurance) != raw:
            raise CausalProductRejected(
                "embedded assurance differs from its package object")
        assurances[reference["artifact_id"]] = assurance
    incoming = {}
    for category in qualification["body"]["category_classes"]:
        level = category["level"]
        identity = category["mathematical_category_identity"]
        key = _record_key(level, identity)
        if key in incoming:
            raise CausalProductRejected(
                "release package repeats one mathematical category")
        presentations = []
        for qualified in category["qualified_members"]:
            assurance_ref = qualified["assurance_claim"]
            assurance = assurances.get(assurance_ref["artifact_id"])
            if assurance is None:
                raise CausalProductRejected(
                    "category class references an absent assurance")
            body = assurance["body"]
            membership_reference = (
                QUALIFICATION.RELEASE.membership_reference(
                    body["membership_claim"]))
            if (
                    qualified["membership_claim"] !=
                        membership_reference or
                    not CI.compare_identity_for_write(
                        identity, body["mathematical_category_identity"])):
                raise CausalProductRejected(
                    "category class changed its qualified member")
            presentations.append({
                "membership_claim": _copy_exact(membership_reference),
                "logical_presentation": _copy_exact(
                    body["logical_presentation"]),
                "physical_presentations": [
                    _copy_exact(body["presentation"])],
                "assurance_occurrences": [{
                    "assurance_claim": _copy_exact(assurance_ref),
                    "physical_presentation": _copy_exact(
                        body["presentation"]),
                    "origin_artifacts": _copy_exact(
                        body["origin_artifacts"]),
                    "source_release_package": _copy_exact(
                        package_reference),
                    "source_lane": lane,
                    "source_modes": _copy_exact(
                        modes_by_assurance[assurance_ref["artifact_id"]]),
                }],
            })
        incoming[key] = _build_record(
            level, identity, presentations)
    return incoming, lane


def _revalidate_lane_neutral_projection(projection):
    projection_type = (
        LANE_NEUTRAL_PROJECTION.
        LaneNeutralFactorizedSiblingsA1ProductProjection)
    if type(projection) is not projection_type:
        raise CausalProductRejected(
            "lane-neutral input is not an exact product projection")
    try:
        package = projection.source_release_package_document
        reference = projection.source_release_package
        artifacts = {
            artifact_id: projection.artifact_bytes(artifact_id)
            for artifact_id in projection.artifact_ids}
        resolved = (
            LANE_NEUTRAL_PACKAGE.
            ResolvedLaneNeutralFactorizedSiblingsA1ReleasePackage(
                package, artifacts))
        fresh = LANE_NEUTRAL_PROJECTION.project_release_package(resolved)
    except Exception as exc:
        raise CausalProductRejected(
            "lane-neutral product projection failed exact replay") from exc
    if (
            fresh.source_release_package_document != package or
            fresh.source_release_package != reference or
            fresh.category_classes != projection.category_classes or
            fresh.artifact_ids != projection.artifact_ids or
            any(fresh.artifact_bytes(artifact_id) != artifacts[artifact_id]
                for artifact_id in fresh.artifact_ids) or
            any(getattr(fresh, field) is not False for field in (
                "scientific_authority", "current_view_authority",
                "writer_authority", "product_authority"))):
        raise CausalProductRejected(
            "lane-neutral product projection changed during replay")
    return fresh


def _incoming_projected_record_rows(projection, package_reference):
    _validate_reference(
        package_reference, LANE_NEUTRAL_PACKAGE.SCHEMA,
        "lane-neutral source release package")
    incoming = {}
    for category in projection.category_classes:
        if not isinstance(category, dict) or set(category) != {
                "category_level", "mathematical_category_identity",
                "qualified_presentations"}:
            raise CausalProductRejected(
                "lane-neutral product category projection changed")
        level = category["category_level"]
        identity = category["mathematical_category_identity"]
        key = _record_key(level, identity)
        if key in incoming:
            raise CausalProductRejected(
                "lane-neutral package repeats one mathematical category")
        presentations = _copy_exact(category["qualified_presentations"])
        for member in presentations:
            for occurrence in member["assurance_occurrences"]:
                if occurrence["source_release_package"] != package_reference:
                    raise CausalProductRejected(
                        "lane-neutral projection changed its source package")
        incoming[key] = _build_projected_category_record(
            level, identity, presentations)
    if not incoming:
        raise CausalProductRejected(
            "lane-neutral product projection contains no category")
    return incoming


def _build_projected_category_record(level, identity, presentations):
    if not isinstance(presentations, list) or not presentations:
        raise CausalProductRejected(
            "projected category contains no qualified presentation")
    record = None
    for presentation in presentations:
        part = _build_record(level, identity, [presentation])
        record = part if record is None else _merge_records(record, part)
    return record


def _legacy_transaction_source(resolved_package):
    package = resolved_package.document
    package_reference = _release_package_reference(package)
    incoming, _lane = _incoming_record_rows(
        resolved_package, package_reference)
    return {
        "document": package,
        "reference": package_reference,
        "incoming": incoming,
        "artifact_ids": resolved_package.artifact_ids,
        "artifact_bytes": resolved_package.artifact_bytes,
    }


def _lane_neutral_transaction_source_from_fresh(fresh):
    package = fresh.source_release_package_document
    package_reference = fresh.source_release_package
    incoming = _incoming_projected_record_rows(fresh, package_reference)
    return {
        "document": package,
        "reference": package_reference,
        "incoming": incoming,
        "artifact_ids": fresh.artifact_ids,
        "artifact_bytes": fresh.artifact_bytes,
    }


def _lane_neutral_transaction_source(projection):
    return _lane_neutral_transaction_source_from_fresh(
        _revalidate_lane_neutral_projection(projection))


def _stored_transaction_source(
        reference, package_raw, objects_directory, cache):
    schema = reference["artifact_schema"]
    if schema == RELEASE_PACKAGE.SCHEMA:
        package = _loads_exact(
            package_raw, RELEASE_PACKAGE.validate_package,
            "applied family release package")
        if package["package_id"] != reference["artifact_id"]:
            raise CausalProductRejected(
                "applied family release package changed identity")
        assignments = []
        for artifact_reference in package["body"]["artifact_index"]:
            assignments.append((
                artifact_reference,
                _read_object(artifact_reference, objects_directory, cache)))
        _validated, resolver = RELEASE_PACKAGE._validated_assignments(
            package, assignments)
        resolved = RELEASE_PACKAGE.ResolvedCausalFamilyReleasePackage(
            package, resolver)
        source = _legacy_transaction_source(resolved)
    elif schema == LANE_NEUTRAL_PACKAGE.SCHEMA:
        package = _loads_exact(
            package_raw, LANE_NEUTRAL_PACKAGE.validate_package,
            "applied lane-neutral release package")
        if package["package_id"] != reference["artifact_id"]:
            raise CausalProductRejected(
                "applied lane-neutral release package changed identity")
        artifacts = {
            artifact_reference["artifact_id"]:
                _read_object(artifact_reference, objects_directory, cache)
            for artifact_reference in package["body"]["artifact_index"]}
        try:
            resolved = (
                LANE_NEUTRAL_PACKAGE.
                ResolvedLaneNeutralFactorizedSiblingsA1ReleasePackage(
                    package, artifacts))
            projection = LANE_NEUTRAL_PROJECTION.project_release_package(
                resolved)
            source = _lane_neutral_transaction_source_from_fresh(projection)
        except Exception as exc:
            raise CausalProductRejected(
                "applied lane-neutral package failed exact replay") from exc
    else:
        raise CausalProductRejected(
            "applied release package changed package profile")
    if source["reference"] != reference:
        raise CausalProductRejected(
            "applied release package reference changed during replay")
    return source


def _build_record(level, identity, memberships):
    memberships = sorted(
        _copy_exact(memberships),
        key=lambda row: row["membership_claim"]["artifact_id"])
    packages = _merge_release_package_references(
        [], [occurrence["source_release_package"]
             for row in memberships
             for occurrence in row["assurance_occurrences"]],
        "record source packages")
    lanes = sorted({
        occurrence["source_lane"]
        for row in memberships
        for occurrence in row["assurance_occurrences"]})
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "record_key": _record_key(level, identity),
        "category_level": level,
        "mathematical_category_identity": _copy_exact(identity),
        "memberships": memberships,
        "source_release_packages": packages,
        "source_lanes": lanes,
        "physical_presentation_count": sum(
            len(row["physical_presentations"]) for row in memberships),
        "logical_presentation_count": len(memberships),
        "membership_count": len(memberships),
        "assurance_occurrence_count": sum(
            len(row["assurance_occurrences"]) for row in memberships),
        "assurance_artifact_count": len({
            occurrence["assurance_claim"]["artifact_id"]
            for row in memberships
            for occurrence in row["assurance_occurrences"]}),
        "origin_occurrence_count": sum(
            len(occurrence["origin_artifacts"])
            for row in memberships
            for occurrence in row["assurance_occurrences"]),
        "origin_artifact_count": len({
            reference["artifact_id"]
            for row in memberships
            for occurrence in row["assurance_occurrences"]
            for reference in occurrence["origin_artifacts"]}),
        "one_record_per_complete_mathematical_identity": True,
        "all_physical_presentations_retained": True,
        "all_logical_presentations_retained": True,
        "all_memberships_retained": True,
        "all_assurances_retained": True,
        "all_origin_occurrences_retained": True,
        "category_algebra_recomputed": False,
        "equivalence_recomputed": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    return validate_record({
        "schema": RECORD_SCHEMA,
        "record_id": _content_id(RECORD_PREFIX, RECORD_TAG, body),
        "body": body,
    })


def _merge_records(current, incoming):
    left = validate_record(current)
    right = validate_record(incoming)
    left_body = left["body"]
    right_body = right["body"]
    if (
            left_body["record_key"] != right_body["record_key"] or
            left_body["category_level"] != right_body["category_level"]):
        raise CausalProductRejected("record merge changed category key")
    _same_identity(
        left_body["mathematical_category_identity"],
        right_body["mathematical_category_identity"],
        "record merge mathematical identity")
    by_membership = {
        row["membership_claim"]["artifact_id"]: _copy_exact(row)
        for row in left_body["memberships"]}
    for row in right_body["memberships"]:
        membership_id = row["membership_claim"]["artifact_id"]
        prior = by_membership.get(membership_id)
        if prior is None:
            by_membership[membership_id] = _copy_exact(row)
            continue
        if prior["membership_claim"] != row["membership_claim"]:
            raise CI.IdentityCollisionError(
                "one membership address has unequal references")
        if prior["logical_presentation"] != row["logical_presentation"]:
            raise CausalProductRejected(
                "one membership acquired incompatible logical presentations")
        prior["physical_presentations"] = _merge_references(
            prior["physical_presentations"], row["physical_presentations"],
            ("complete-exact-nf-presentation@v1" if
             left_body["category_level"] == "F" else
             "complete-exact-nfr-presentation@v1"),
            "merged physical presentations")
        by_occurrence = {
            (occurrence["assurance_claim"]["artifact_id"],
             occurrence["source_release_package"]["artifact_id"]):
                _copy_exact(occurrence)
            for occurrence in prior["assurance_occurrences"]}
        for occurrence in row["assurance_occurrences"]:
            occurrence_key = (
                occurrence["assurance_claim"]["artifact_id"],
                occurrence["source_release_package"]["artifact_id"])
            existing = by_occurrence.get(occurrence_key)
            if existing is not None and existing != occurrence:
                raise CI.IdentityCollisionError(
                    "one assurance/package occurrence has unequal content")
            by_occurrence[occurrence_key] = _copy_exact(occurrence)
        prior["assurance_occurrences"] = [
            by_occurrence[key] for key in sorted(by_occurrence)]
    return _build_record(
        left_body["category_level"],
        left_body["mathematical_category_identity"],
        [by_membership[key] for key in sorted(by_membership)])


def _validate_snapshot_wide_ownership(records):
    """Prove one global owner for every membership and presentation.

    This is a deterministic exact fold over already qualified references.  It
    does not infer identity from a hash, select a first-seen owner, or rerun
    category equivalence.  Any disagreement blocks the whole transaction.
    """
    membership_owners = {}
    logical_owners = {}
    physical_owners = {}
    for record_key in sorted(records):
        record = validate_record(records[record_key])
        body = record["body"]
        if body["record_key"] != record_key:
            raise CausalProductRejected(
                "snapshot record map changed its exact record key")
        for member in body["memberships"]:
            membership = member["membership_claim"]
            logical = member["logical_presentation"]
            membership_id = membership["artifact_id"]
            logical_id = logical["artifact_id"]
            owner = {
                "record_key": record_key,
                "category_level": body["category_level"],
                "mathematical_category_identity": _copy_exact(
                    body["mathematical_category_identity"]),
                "membership_claim": _copy_exact(membership),
                "logical_presentation": _copy_exact(logical),
            }
            prior = membership_owners.get(membership_id)
            if prior is not None and prior != owner:
                raise CausalProductIdentityConflict(
                    "one membership is assigned to unequal category owners")
            membership_owners[membership_id] = owner

            logical_owner = {
                **owner,
                "membership_id": membership_id,
            }
            prior = logical_owners.get(logical_id)
            if prior is not None and prior != logical_owner:
                raise CausalProductIdentityConflict(
                    "one logical presentation is assigned to unequal "
                    "memberships or categories")
            logical_owners[logical_id] = logical_owner

            for presentation in member["physical_presentations"]:
                presentation_id = presentation["artifact_id"]
                physical_owner = {
                    **logical_owner,
                    "physical_presentation": _copy_exact(presentation),
                }
                prior = physical_owners.get(presentation_id)
                if prior is not None and prior != physical_owner:
                    raise CausalProductIdentityConflict(
                        "one physical presentation is assigned to unequal "
                        "memberships, logical presentations, or categories")
                physical_owners[presentation_id] = physical_owner
    return {
        "membership_count": len(membership_owners),
        "logical_presentation_count": len(logical_owners),
        "physical_presentation_count": len(physical_owners),
    }


def _build_snapshot(current_view, records, package_references):
    _validate_snapshot_wide_ownership(records)
    current = current_view.snapshot
    rows = []
    for key in sorted(records, key=lambda value: (
            0 if records[value]["body"]["category_level"] == "F" else 1,
            value)):
        record = records[key]
        rows.append({
            "record_key": key,
            "category_level": record["body"]["category_level"],
            "mathematical_category_identity": _copy_exact(
                record["body"]["mathematical_category_identity"]),
            "record_revision": _record_reference(record),
        })
    packages = _merge_release_package_references(
        current["body"]["applied_release_packages"], package_references,
        "snapshot release packages")
    lanes = sorted({
        lane for record in records.values()
        for lane in record["body"]["source_lanes"]})
    previous = None if current_view.head is None else snapshot_reference(current)
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "generation": current["body"]["generation"] + 1,
        "previous_snapshot": previous,
        "applied_release_packages": packages,
        "records": rows,
        "source_lanes": lanes,
        "record_count": len(rows),
        "fusion_category_count": sum(
            row["category_level"] == "F" for row in rows),
        "braided_category_count": sum(
            row["category_level"] == "R" for row in rows),
        "physical_presentation_count": sum(
            record["body"]["physical_presentation_count"]
            for record in records.values()),
        "logical_presentation_count": sum(
            record["body"]["logical_presentation_count"]
            for record in records.values()),
        "membership_count": sum(
            record["body"]["membership_count"]
            for record in records.values()),
        "assurance_occurrence_count": sum(
            record["body"]["assurance_occurrence_count"]
            for record in records.values()),
        "assurance_artifact_count": len({
            occurrence["assurance_claim"]["artifact_id"]
            for record in records.values()
            for member in record["body"]["memberships"]
            for occurrence in member["assurance_occurrences"]}),
        "origin_occurrence_count": sum(
            record["body"]["origin_occurrence_count"]
            for record in records.values()),
        "origin_artifact_count": len({
            reference["artifact_id"]
            for record in records.values()
            for member in record["body"]["memberships"]
            for occurrence in member["assurance_occurrences"]
            for reference in occurrence["origin_artifacts"]}),
        "release_package_count": len(packages),
        "genesis_empty_state": False,
        "exact_snapshot_authentication_established": True,
        "one_current_record_per_complete_mathematical_identity": True,
        "one_current_membership_per_logical_presentation": True,
        "one_current_membership_per_physical_presentation": True,
        "complete_applied_package_accounting": True,
        "declared_source_modes_source_blind": True,
        "category_algebra_recomputed": False,
        "equivalence_recomputed": False,
        "external_source_influence_closure_established": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    return validate_snapshot({
        "schema": SNAPSHOT_SCHEMA,
        "snapshot_id": _content_id(SNAPSHOT_PREFIX, SNAPSHOT_TAG, body),
        "body": body,
    })


def _build_head(snapshot, previous_head_revision_id):
    snapshot = validate_snapshot(snapshot)
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "generation": snapshot["body"]["generation"],
        "active_snapshot": snapshot_reference(snapshot),
        "previous_head_revision_id": previous_head_revision_id,
        "single_active_head_required": True,
        "objects_first_head_root_last_required": True,
        "atomic_active_head_replacement_required": True,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    return validate_head({
        "schema": HEAD_SCHEMA,
        "head_revision_id": _content_id(HEAD_PREFIX, HEAD_TAG, body),
        "body": body,
    })


def _put_assignment(assignments, reference, raw):
    _reference_matches_raw(reference, raw, "candidate product assignment")
    artifact_id = reference["artifact_id"]
    prior = assignments.get(artifact_id)
    if prior is not None and prior != raw:
        raise CI.IdentityCollisionError(
            "candidate product assignment has unequal bytes at one address")
    assignments[artifact_id] = raw


def _prepare_transaction(current_view, source):
    if not isinstance(source, dict) or set(source) != {
            "document", "reference", "incoming", "artifact_ids",
            "artifact_bytes"}:
        raise CausalProductRejected("transaction source shape changed")
    package = source["document"]
    package_ref = source["reference"]
    incoming = source["incoming"]
    _validate_release_package_reference(
        package_ref, "transaction source release package")
    _reference_matches_raw(
        package_ref, CI.canonical_bytes(package),
        "transaction source release package")
    current_records = current_view.records
    if package_ref in current_view.snapshot["body"][
            "applied_release_packages"]:
        for key, record in incoming.items():
            if key not in current_records:
                raise CausalProductRejected(
                    "applied release package is absent from current records")
            if _merge_records(current_records[key], record) != current_records[key]:
                raise CausalProductRejected(
                    "idempotent release package would change current records")
        return None, current_records, package_ref, {}

    records = dict(current_records)
    for key, record in incoming.items():
        if key in records:
            records[key] = _merge_records(records[key], record)
        else:
            records[key] = record
    snapshot = _build_snapshot(current_view, records, [package_ref])
    assignments = {}
    package_index = {
        row["artifact_id"]: row
        for row in package["body"]["artifact_index"]}
    if set(source["artifact_ids"]) != set(package_index):
        raise CausalProductRejected(
            "transaction source differs from its complete artifact index")
    for artifact_id in source["artifact_ids"]:
        raw = source["artifact_bytes"](artifact_id)
        reference = package_index[artifact_id]
        _put_assignment(assignments, reference, raw)
    _put_assignment(
        assignments, package_ref, CI.canonical_bytes(package))
    # The authenticated current view already proved every unchanged record
    # and prior snapshot object present at its exact address.  Publish only
    # new record revisions; re-touching the complete current record set on
    # every candidate would add linear I/O without strengthening the claim.
    for key, record in records.items():
        if current_records.get(key) == record:
            continue
        _put_assignment(
            assignments, _record_reference(record), CI.canonical_bytes(record))
    _put_assignment(
        assignments, snapshot_reference(snapshot), CI.canonical_bytes(snapshot))
    return snapshot, records, package_ref, assignments


def _observe_publication(observer, phase):
    if observer is not None:
        if not callable(observer):
            raise TypeError("publication observer must be callable")
        observer(phase)


def _atomic_replace_head(
        active_path, raw, staging_directory, active_directory,
        publication_observer):
    descriptor, staged = tempfile.mkstemp(
        prefix=".causal-product-head-stage-", dir=staging_directory)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        _observe_publication(publication_observer, "active_head_staged")
        os.replace(staged, active_path)
        ARCHIVE._fsync_directory(active_directory)
    finally:
        try:
            os.unlink(staged)
        except FileNotFoundError:
            pass


def _receipt(
        *, outcome, package_reference, expected_head_revision_id, head,
        snapshot, objects_published, objects_idempotent,
        head_root_publication, active_head_replacement):
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": AUTHORITY,
        "outcome": outcome,
        "release_package": _copy_exact(package_reference),
        "expected_previous_head_revision_id": expected_head_revision_id,
        "active_head": head_reference(head),
        "current_snapshot": snapshot_reference(snapshot),
        "prewrite_current_view_load_count": 1,
        "postwrite_fresh_reload_count": 1 if outcome == "COMMITTED" else 0,
        "input_release_package_load_count": 1,
        "objects_published": objects_published,
        "objects_idempotent": objects_idempotent,
        "head_root_publication": head_root_publication,
        "active_head_replacement": active_head_replacement,
        "product_mutation_performed": outcome == "COMMITTED",
        "commit_response_loss_recovered": outcome == "RECOVERED_COMMIT",
        "category_algebra_recomputed": False,
        "equivalence_recomputed": False,
        "declared_source_modes_source_blind": True,
        "external_source_influence_closure_established": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    return validate_receipt({
        "schema": RECEIPT_SCHEMA,
        "receipt_id": _content_id(RECEIPT_PREFIX, RECEIPT_TAG, body),
        "body": body,
    })


def _exact_package_transition_exists(
        current_view, expected_head_revision_id, package_reference,
        objects_directory, roots_directory):
    """Recognize a previously committed exact request in immutable lineage."""
    head = current_view.head
    cache = {}
    while head is not None:
        if head["body"]["previous_head_revision_id"] == (
                expected_head_revision_id):
            successor_snapshot = _loads_exact(
                _read_object(
                    head["body"]["active_snapshot"], objects_directory,
                    cache),
                validate_snapshot, "recovered successor snapshot")
            previous_reference = successor_snapshot["body"][
                "previous_snapshot"]
            if previous_reference is None:
                previous_packages = []
            else:
                previous_snapshot = _loads_exact(
                    _read_object(
                        previous_reference, objects_directory, cache),
                    validate_snapshot, "recovered predecessor snapshot")
                previous_packages = previous_snapshot["body"][
                    "applied_release_packages"]
            previous_by_id = {
                row["artifact_id"]: row for row in previous_packages}
            successor_by_id = {
                row["artifact_id"]: row for row in successor_snapshot[
                    "body"]["applied_release_packages"]}
            package_id = package_reference["artifact_id"]
            if (
                    package_id not in previous_by_id and
                    successor_by_id.get(package_id) == package_reference and
                    set(successor_by_id) ==
                        set(previous_by_id) | {package_id} and
                    all(successor_by_id[key] == value
                        for key, value in previous_by_id.items())):
                return True
        previous_head_id = head["body"]["previous_head_revision_id"]
        if previous_head_id is None:
            break
        head = _loads_exact(
            _read_regular(
                _root_path(roots_directory, previous_head_id),
                "recovered predecessor head"),
            validate_head, "recovered predecessor head")
    return False


def _apply_transaction_source(
        product_directory, source,
        *, expected_head_revision_id, _publication_observer=None):
    """Apply one already replayed package through the shared transaction."""
    if expected_head_revision_id is not None:
        _validate_prefixed_digest(
            expected_head_revision_id, HEAD_PREFIX, "expected active head")
    product, objects, roots, active, locks = _layout(
        product_directory, create=True)
    quarantine = os.path.join(
        os.path.dirname(product), os.path.basename(product) + "-quarantine")
    lock_path = os.path.join(locks, _LOCK_FILE)
    with open(lock_path, "a+b") as lock:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        current_view = open_current_view(product)
        package_ref = source["reference"]
        if current_view.head_revision_id != expected_head_revision_id:
            if _exact_package_transition_exists(
                    current_view, expected_head_revision_id, package_ref,
                    objects, roots):
                return _receipt(
                    outcome="RECOVERED_COMMIT",
                    package_reference=package_ref,
                    expected_head_revision_id=expected_head_revision_id,
                    head=current_view.head, snapshot=current_view.snapshot,
                    objects_published=0, objects_idempotent=0,
                    head_root_publication="UNCHANGED",
                    active_head_replacement="UNCHANGED")
            raise CausalProductRejected(
                "active head differs from expected old head")
        snapshot, records, package_ref, assignments = _prepare_transaction(
            current_view, source)
        if snapshot is None:
            head = current_view.head
            return _receipt(
                outcome="IDEMPOTENT", package_reference=package_ref,
                expected_head_revision_id=expected_head_revision_id,
                head=head, snapshot=current_view.snapshot,
                objects_published=0, objects_idempotent=0,
                head_root_publication="UNCHANGED",
                active_head_replacement="UNCHANGED")

        head = _build_head(snapshot, current_view.head_revision_id)
        published = 0
        idempotent = 0
        for artifact_id in sorted(assignments):
            created = ARCHIVE._publish_exact(
                _object_path(objects, artifact_id), assignments[artifact_id],
                kind="artifact", address=artifact_id,
                quarantine_directory=quarantine)
            if created:
                published += 1
            else:
                idempotent += 1
            _observe_publication(
                _publication_observer,
                ("snapshot_object_published" if
                 artifact_id == snapshot["snapshot_id"] else
                 "object_published"))
        ARCHIVE._fsync_directory(objects)
        _observe_publication(_publication_observer, "objects_published")
        head_raw = CI.canonical_bytes(head)
        root_created = ARCHIVE._publish_exact(
            _root_path(roots, head["head_revision_id"]), head_raw,
            kind="manifest", address=head["head_revision_id"],
            quarantine_directory=quarantine)
        ARCHIVE._fsync_directory(roots)
        _observe_publication(_publication_observer, "head_root_published")

        active_path = _active_path(active)
        if current_view.head is None:
            if os.path.lexists(active_path):
                raise CausalProductRejected(
                    "active head appeared after exact current-view load")
        else:
            existing = _read_regular(active_path, "active candidate head")
            if existing != CI.canonical_bytes(current_view.head):
                raise CausalProductRejected(
                    "active head changed during the serialized transaction")
        _atomic_replace_head(
            active_path, head_raw, locks, active, _publication_observer)
        _observe_publication(_publication_observer, "active_head_replaced")
        reopened = open_current_view(
            product, expected_head_revision_id=head["head_revision_id"])
        if (
                reopened.snapshot != snapshot or
                reopened.records != records):
            raise CausalProductRejected(
                "fresh current-view reload changed the committed transaction")
        return _receipt(
            outcome="COMMITTED", package_reference=package_ref,
            expected_head_revision_id=expected_head_revision_id,
            head=head, snapshot=snapshot,
            objects_published=published, objects_idempotent=idempotent,
            head_root_publication=(
                "PUBLISHED" if root_created else "IDEMPOTENT"),
            active_head_replacement="REPLACED")


def apply_release_package(
        product_directory, release_archive_directory, release_package_id,
        *, expected_head_revision_id, _publication_observer=None):
    """Apply one legacy causal-family package under one serialized write."""
    _validate_prefixed_digest(
        release_package_id, RELEASE_PACKAGE.PACKAGE_PREFIX,
        "release package identity")
    # Resolve and validate the complete immutable input before creating any
    # candidate-product directories or lock files.  An unavailable, malformed,
    # or boundary-invalid release package must fail without leaving a
    # product-shaped filesystem trace that could be mistaken for an initialized
    # current view.
    try:
        resolved_package = RELEASE_PACKAGE.load_package(
            release_archive_directory, release_package_id)
        source = _legacy_transaction_source(resolved_package)
    except (KeyError, TypeError, ValueError) as exc:
        raise CausalProductRejected(
            "release package failed exact physical replay") from exc
    return _apply_transaction_source(
        product_directory, source,
        expected_head_revision_id=expected_head_revision_id,
        _publication_observer=_publication_observer)


def apply_lane_neutral_release_package_projection(
        product_directory, projection, *, expected_head_revision_id,
        _publication_observer=None):
    """Apply one exact lane-neutral projection through the same transaction."""
    # Reconstruct, revalidate, and reproject the complete source package before
    # creating any product path.  The process-local projection is an adapter,
    # never a durable authority or a caller-supplied substitute for package
    # bytes.
    source = _lane_neutral_transaction_source(projection)
    return _apply_transaction_source(
        product_directory, source,
        expected_head_revision_id=expected_head_revision_id,
        _publication_observer=_publication_observer)
