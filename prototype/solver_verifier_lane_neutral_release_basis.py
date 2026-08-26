"""Lane-neutral release-basis claims over one admitted category/A1 scope.

The category/A1 admission root already owns the complete transitive evidence
graph.  This module does not wrap or copy that graph.  It adds only the two
claim layers which are absent from admission: one F and one joint-F/R
release-basis assurance for every admitted common member, followed by the
exact selected-scope identity partition.

All outputs are content-addressed candidates.  They do not qualify a Runtime,
perform a fresh release replay, activate a release, select a current view, or
invoke a writer.  No solver, Julia process, category algebra, C6, or C7
entrypoint is imported or called here.
"""

import builtins
import hashlib
import os
from functools import lru_cache

import jsonschema

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_category_admission as ADMISSION
import solver_verifier_lane_neutral_verified_category as COMMON


ASSURANCE_SCHEMA = (
    "scientific-lane-neutral-category-release-basis-assurance@v1-candidate")
ROOT_SCHEMA = (
    "scientific-lane-neutral-category-release-basis-root@v1-candidate")
ASSURANCE_BODY_SCHEMA = (
    "scientific-lane-neutral-category-release-basis-assurance-body@v1")
ROOT_BODY_SCHEMA = (
    "scientific-lane-neutral-category-release-basis-root-body@v1")
SUPPORT_ROW_SCHEMA = (
    "scientific-lane-neutral-category-release-basis-support@v1")

ASSURANCE_PREFIX = "lane-neutral-release-basis-assurance-sha256-"
ROOT_PREFIX = "lane-neutral-release-basis-root-sha256-"
ASSURANCE_TAG = "autotqft-lane-neutral-release-basis-assurance@v1"
ROOT_TAG = "autotqft-lane-neutral-release-basis-root@v1"

ASSURANCE_AUTHORITY = (
    "exact_admitted_common_member_membership_release_basis_no_release")
ROOT_AUTHORITY = (
    "exact_five_member_category_a1_release_basis_partition_no_release")

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_lane_neutral_release_basis_v1_candidate.schema.json")

_TRUE_ASSURANCE_FIELDS = (
    "admission_membership_exactly_bound",
    "complete_member_evidence_transitively_bound",
    "membership_claim_matches_member",
    "mathematical_identity_matches_member",
    "category_algebra_not_recomputed",
)
_TRUE_ROOT_FIELDS = (
    "exact_admission_scope_consumed",
    "every_member_f_and_r_assured_once",
    "selected_braided_scope_exactly_frozen",
    "complete_identity_partition_retained",
    "complete_transitive_evidence_resolution_required",
    "category_algebra_not_recomputed",
)
_FALSE_AUTHORITY_FIELDS = (
    "standalone_durable_authority",
    "scientific_authority",
    "category_admission_authority",
    "fresh_release_assurance_established",
    "release_qualification_established",
    "release_authority",
    "own_canon_reference_authority",
    "three_database_comparison_authority",
    "novelty_authority",
    "current_scope_authority",
    "domain_coverage_authority",
    "census_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "genesis_authority",
)


class LaneNeutralReleaseBasisRejected(ValueError):
    """The admitted common-member release-basis claim failed closed."""


def _copy_exact(value):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (UnicodeError, TypeError, ValueError) as exc:
        raise LaneNeutralReleaseBasisRejected(
            "release-basis value is not exact JSON") from exc


def _sha256(value):
    raw = value if isinstance(value, bytes) else CI.canonical_bytes(value)
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix, tag, body):
    return prefix + _sha256([tag, body])


@lru_cache(maxsize=1)
def _schema_validator():
    try:
        with open(SCHEMA_PATH, encoding="utf-8") as handle:
            schema = CI.loads_exact_json(handle.read())
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, UnicodeError, TypeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise LaneNeutralReleaseBasisRejected(
            "release-basis schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _schema_validate(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise LaneNeutralReleaseBasisRejected(
            "release-basis schema rejected the document") from exc


def _validate_reference(reference, schema, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralReleaseBasisRejected(
            label + " is not an exact artifact reference") from exc
    if reference["artifact_schema"] != schema:
        raise LaneNeutralReleaseBasisRejected(label + " changed profile")
    return reference


def _same_identity(left, right, label):
    try:
        same = (
            left["id"] == right["id"] and
            CI.compare_identity_for_write(left, right))
    except (KeyError, TypeError, ValueError) as exc:
        raise LaneNeutralReleaseBasisRejected(
            label + " is not a complete exact identity") from exc
    if not same:
        raise LaneNeutralReleaseBasisRejected(label + " identities differ")
    return left


def _reference(document, id_field, schema, validator):
    exact = validator(document)
    raw = CI.canonical_bytes(exact)
    return CONTRACT.artifact_reference(exact[id_field], schema, raw)


def _reference_matches_raw(reference, raw, label):
    if type(raw) is not bytes:
        raise LaneNeutralReleaseBasisRejected(label + " is not exact bytes")
    expected = CONTRACT.artifact_reference(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        raise LaneNeutralReleaseBasisRejected(
            label + " differs from its exact bytes")
    return raw


def _load_document(artifacts, reference, loader, label):
    try:
        raw = artifacts[reference["artifact_id"]]
        _reference_matches_raw(reference, raw, label)
        document = CI.loads_exact_json(raw.decode("utf-8"))
        if CI.canonical_bytes(document) != raw:
            raise LaneNeutralReleaseBasisRejected(
                label + " is not canonical exact JSON")
        return loader(document)
    except (KeyError, UnicodeError, TypeError, ValueError) as exc:
        if isinstance(exc, LaneNeutralReleaseBasisRejected):
            raise
        raise LaneNeutralReleaseBasisRejected(
            label + " is absent or invalid") from exc


def _member_level_fields(member, level):
    body = member["body"]
    if level == "F":
        return (
            body["fusion_membership"],
            body["fusion_mathematical_category_identity"])
    if level == "R":
        return (
            body["braided_membership"],
            body["braided_mathematical_category_identity"])
    raise LaneNeutralReleaseBasisRejected(
        "release-basis assurance has an unsupported category level")


def validate_assurance(document):
    exact = _copy_exact(document)
    _schema_validate(exact)
    body = exact["body"]
    if (
            exact["schema"] != ASSURANCE_SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            exact["assurance_id"] != _content_id(
                ASSURANCE_PREFIX, ASSURANCE_TAG, body) or
            body["schema"] != ASSURANCE_BODY_SCHEMA or
            body["activation"] != "release-candidate" or
            body["authority"] != ASSURANCE_AUTHORITY or
            body["category_level"] not in {"F", "R"} or
            body["source_lane"] not in {
                "category_coordinates", "symmetry_coordinates"} or
            type(body["simple_object_rank"]) is not int or
            body["simple_object_rank"] < 1 or
            any(body[field] is not True
                for field in _TRUE_ASSURANCE_FIELDS) or
            any(body[field] is not False
                for field in _FALSE_AUTHORITY_FIELDS)):
        raise LaneNeutralReleaseBasisRejected(
            "release-basis assurance crossed its candidate boundary")
    _validate_reference(
        body["source_member"], COMMON.SCHEMA,
        "release-basis source member")
    _validate_reference(
        body["source_admission"], ADMISSION.SCHEMA,
        "release-basis source admission")
    _validate_reference(
        body["membership_claim"], RELEASE.MEMBERSHIP_SCHEMA,
        "release-basis membership")
    RELEASE.validate_mathematical_identity(
        body["mathematical_category_identity"],
        expected_level=body["category_level"])
    if (
            not isinstance(body["subject_key"], str) or
            not body["subject_key"].startswith(
                "category-release-subject-sha256-") or
            len(body["subject_key"]) !=
                len("category-release-subject-sha256-") + 64 or
            any(character not in "0123456789abcdef"
                for character in body["subject_key"][-64:])):
        raise LaneNeutralReleaseBasisRejected(
            "release-basis assurance subject key changed")
    return exact


def assurance_reference(document):
    return _reference(
        document, "assurance_id", ASSURANCE_SCHEMA, validate_assurance)


def loads_assurance(raw):
    try:
        return validate_assurance(CI.loads_exact_json(raw.decode("utf-8")))
    except (UnicodeError, TypeError, ValueError) as exc:
        if isinstance(exc, LaneNeutralReleaseBasisRejected):
            raise
        raise LaneNeutralReleaseBasisRejected(
            "release-basis assurance bytes are invalid") from exc


def _validate_assurance_join(exact, member, admission, membership):
    body = exact["body"]
    member_reference = COMMON.member_reference(member)
    admission_members = {
        row["member"]["artifact_id"]: row
        for row in admission["body"]["source_members"]}
    row = admission_members.get(member_reference["artifact_id"])
    if (
            row is None or row["member"] != member_reference or
            row["source_lane"] != member["body"]["source_lane"] or
            row["source_member_key"] !=
                member["body"]["source_member_key"] or
            row["simple_object_rank"] !=
                member["body"]["simple_object_rank"]):
        raise LaneNeutralReleaseBasisRejected(
            "release-basis member is outside the exact admission")
    expected_membership, expected_identity = _member_level_fields(
        member, body["category_level"])
    if (
            body["source_lane"] != member["body"]["source_lane"] or
            body["source_member_key"] !=
                member["body"]["source_member_key"] or
            body["simple_object_rank"] !=
                member["body"]["simple_object_rank"] or
            body["membership_claim"] != expected_membership or
            RELEASE.membership_reference(membership) !=
                expected_membership):
        raise LaneNeutralReleaseBasisRejected(
            "release-basis assurance changed its exact member membership")
    _same_identity(
        body["mathematical_category_identity"], expected_identity,
        "release-basis member mathematical identity")
    subject = RELEASE.comparison_subject(membership)
    if subject["subject_key"] != body["subject_key"]:
        raise LaneNeutralReleaseBasisRejected(
            "release-basis assurance changed its exact subject")
    return exact


def validate_assurance_with_artifacts(document, artifacts):
    exact = validate_assurance(document)
    body = exact["body"]
    member = _load_document(
        artifacts, body["source_member"], COMMON.validate_member,
        "release-basis common member")
    admission = _load_document(
        artifacts, body["source_admission"], ADMISSION.validate_admission,
        "release-basis admission")
    membership = _load_document(
        artifacts, body["membership_claim"], RELEASE.validate_membership,
        "release-basis membership")
    COMMON.validate_member_with_artifacts(member, artifacts)
    ADMISSION.validate_admission_with_artifacts(admission, artifacts)
    return _validate_assurance_join(
        exact, member, admission, membership)


def _assurance_document(member, admission, membership, level):
    membership_reference, identity = _member_level_fields(member, level)
    subject = RELEASE.comparison_subject(membership)
    body = {
        "schema": ASSURANCE_BODY_SCHEMA,
        "activation": "release-candidate",
        "authority": ASSURANCE_AUTHORITY,
        "category_level": level,
        "source_lane": member["body"]["source_lane"],
        "source_member_key": member["body"]["source_member_key"],
        "simple_object_rank": member["body"]["simple_object_rank"],
        "source_member": COMMON.member_reference(member),
        "source_admission": ADMISSION.admission_reference(admission),
        "membership_claim": _copy_exact(membership_reference),
        "subject_key": subject["subject_key"],
        "mathematical_category_identity": _copy_exact(identity),
        **{field: True for field in _TRUE_ASSURANCE_FIELDS},
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    document = {
        "schema": ASSURANCE_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "assurance_id": _content_id(
            ASSURANCE_PREFIX, ASSURANCE_TAG, body),
        "body": body,
    }
    return validate_assurance(document)


def build_assurance_candidate(member, admission, artifacts, *, level):
    exact_member = COMMON.validate_member(member)
    exact_admission = ADMISSION.validate_admission(admission)
    COMMON.validate_member_with_artifacts(exact_member, artifacts)
    ADMISSION.validate_admission_with_artifacts(exact_admission, artifacts)
    membership_reference, _identity = _member_level_fields(
        exact_member, level)
    membership = _load_document(
        artifacts, membership_reference, RELEASE.validate_membership,
        "release-basis membership")
    document = _assurance_document(
        exact_member, exact_admission, membership, level)
    return _validate_assurance_join(
        document, exact_member, exact_admission, membership)


def build_assurance_exact_join_batch_candidate(admission, rows):
    """Build ordered assurance joins after one containing deep reopen.

    Every supplied document and exact join is still replayed.  Artifact bytes
    are intentionally not traversed here: the containing root validator must
    deep-validate the shared closure once before calling this deterministic
    batch primitive.
    """
    exact_admission = ADMISSION.validate_admission(admission)
    if not isinstance(rows, (tuple, list)) or not rows:
        raise LaneNeutralReleaseBasisRejected(
            "release-basis assurance batch is empty or invalid")
    result = []
    keys = set()
    for row in rows:
        if not isinstance(row, (tuple, list)) or len(row) != 3:
            raise LaneNeutralReleaseBasisRejected(
                "release-basis assurance batch row changed shape")
        member, membership, level = row
        exact_member = COMMON.validate_member(member)
        exact_membership = RELEASE.validate_membership(membership)
        key = (COMMON.member_reference(exact_member)["artifact_id"], level)
        if key in keys:
            raise LaneNeutralReleaseBasisRejected(
                "release-basis assurance batch repeated a member level")
        keys.add(key)
        document = _assurance_document(
            exact_member, exact_admission, exact_membership, level)
        result.append(_validate_assurance_join(
            document, exact_member, exact_admission, exact_membership))
    return tuple(result)


def validate_assurance_exact_join_batch_candidate(admission, rows):
    """Replay an ordered, duplicate-free assurance batch after deep reopen."""
    exact_admission = ADMISSION.validate_admission(admission)
    if not isinstance(rows, (tuple, list)) or not rows:
        raise LaneNeutralReleaseBasisRejected(
            "release-basis assurance validation batch is empty or invalid")
    result = []
    keys = set()
    for row in rows:
        if not isinstance(row, (tuple, list)) or len(row) != 3:
            raise LaneNeutralReleaseBasisRejected(
                "release-basis assurance validation row changed shape")
        document, member, membership = row
        exact = validate_assurance(document)
        exact_member = COMMON.validate_member(member)
        exact_membership = RELEASE.validate_membership(membership)
        key = (
            COMMON.member_reference(exact_member)["artifact_id"],
            exact["body"]["category_level"])
        if key in keys:
            raise LaneNeutralReleaseBasisRejected(
                "release-basis assurance validation repeated a member level")
        keys.add(key)
        result.append(_validate_assurance_join(
            exact, exact_member, exact_admission, exact_membership))
    return tuple(result)


def _validate_support_rows(rows):
    if not isinstance(rows, list) or not rows:
        raise LaneNeutralReleaseBasisRejected(
            "release-basis root has no support rows")
    expected = sorted(rows, key=lambda row: (
        row["source_member"]["artifact_id"], row["category_level"]))
    if rows != expected:
        raise LaneNeutralReleaseBasisRejected(
            "release-basis supports are not canonically ordered")
    keys = []
    for row in rows:
        if (
                not isinstance(row, dict) or
                set(row) != {
                    "schema", "source_member", "category_level",
                    "membership", "assurance"} or
                row["schema"] != SUPPORT_ROW_SCHEMA or
                row["category_level"] not in {"F", "R"}):
            raise LaneNeutralReleaseBasisRejected(
                "release-basis support row changed shape")
        _validate_reference(
            row["source_member"], COMMON.SCHEMA,
            "release-basis support member")
        _validate_reference(
            row["membership"], RELEASE.MEMBERSHIP_SCHEMA,
            "release-basis support membership")
        _validate_reference(
            row["assurance"], ASSURANCE_SCHEMA,
            "release-basis support assurance")
        keys.append((
            row["source_member"]["artifact_id"], row["category_level"]))
    if len(keys) != len(set(keys)):
        raise LaneNeutralReleaseBasisRejected(
            "release-basis support repeats a member level")
    return rows


def validate_root(document):
    exact = _copy_exact(document)
    _schema_validate(exact)
    body = exact["body"]
    if (
            exact["schema"] != ROOT_SCHEMA or
            exact["canonicalizer"] != CONTRACT.CANONICALIZER or
            exact["digest_algorithm"] != CONTRACT.DIGEST_ALGORITHM or
            exact["root_id"] != _content_id(ROOT_PREFIX, ROOT_TAG, body) or
            body["schema"] != ROOT_BODY_SCHEMA or
            body["activation"] != "release-candidate" or
            body["authority"] != ROOT_AUTHORITY or
            body["member_count"] != 5 or
            body["assurance_count"] != 10 or
            body["class_count"] != 4 or
            body["pair_proof_count"] != 7 or
            any(body[field] is not True for field in _TRUE_ROOT_FIELDS) or
            any(body[field] is not False
                for field in _FALSE_AUTHORITY_FIELDS)):
        raise LaneNeutralReleaseBasisRejected(
            "release-basis root crossed its finite candidate boundary")
    _validate_reference(
        body["source_admission"], ADMISSION.SCHEMA,
        "release-basis root admission")
    members = body["source_members"]
    if (
            members != sorted(members, key=lambda row: row["artifact_id"]) or
            len(members) != body["member_count"] or
            len({row["artifact_id"] for row in members}) != len(members)):
        raise LaneNeutralReleaseBasisRejected(
            "release-basis root member accounting changed")
    for reference in members:
        _validate_reference(
            reference, COMMON.SCHEMA, "release-basis root member")
    supports = _validate_support_rows(body["supports"])
    _validate_reference(
        body["selected_scope"], RELEASE.SCOPE_SCHEMA,
        "release-basis selected scope")
    _validate_reference(
        body["partition"], RELEASE.PARTITION_SCHEMA,
        "release-basis partition")
    pairs = body["pair_dispositions"]
    if (
            pairs != sorted(pairs, key=lambda row: row["artifact_id"]) or
            len(pairs) != body["pair_proof_count"] or
            len({row["artifact_id"] for row in pairs}) != len(pairs)):
        raise LaneNeutralReleaseBasisRejected(
            "release-basis pair accounting changed")
    for reference in pairs:
        _validate_reference(
            reference, RELEASE.PAIR_SCHEMA,
            "release-basis pair disposition")
    if (
            body["member_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(members)) or
            body["support_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(supports)) or
            body["pair_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(pairs))):
        raise LaneNeutralReleaseBasisRejected(
            "release-basis root accounting digest changed")
    return exact


def root_reference(document):
    return _reference(document, "root_id", ROOT_SCHEMA, validate_root)


def loads_root(raw):
    try:
        return validate_root(CI.loads_exact_json(raw.decode("utf-8")))
    except (UnicodeError, TypeError, ValueError) as exc:
        if isinstance(exc, LaneNeutralReleaseBasisRejected):
            raise
        raise LaneNeutralReleaseBasisRejected(
            "release-basis root bytes are invalid") from exc


def _member_scope(members):
    category = sorted(
        member["body"]["simple_object_rank"] for member in members
        if member["body"]["source_lane"] == "category_coordinates")
    symmetry = sorted(
        member["body"]["simple_object_rank"] for member in members
        if member["body"]["source_lane"] == "symmetry_coordinates")
    if category != [2] or symmetry != [2, 3, 4, 5]:
        raise LaneNeutralReleaseBasisRejected(
            "release-basis root changed the selected category/A1 scope")


def validate_root_with_artifacts(document, artifacts):
    exact = validate_root(document)
    body = exact["body"]
    admission = _load_document(
        artifacts, body["source_admission"], ADMISSION.validate_admission,
        "release-basis root admission")
    ADMISSION.validate_admission_with_artifacts(admission, artifacts)
    admitted_refs = sorted(
        (row["member"] for row in admission["body"]["source_members"]),
        key=lambda row: row["artifact_id"])
    if admitted_refs != body["source_members"]:
        raise LaneNeutralReleaseBasisRejected(
            "release-basis root changed the admitted member domain")
    members = [
        _load_document(
            artifacts, reference, COMMON.validate_member,
            "release-basis root member")
        for reference in body["source_members"]]
    for member in members:
        COMMON.validate_member_with_artifacts(member, artifacts)
    _member_scope(members)
    member_by_id = {
        COMMON.member_reference(member)["artifact_id"]: member
        for member in members}

    expected_supports = []
    for row in body["supports"]:
        assurance = _load_document(
            artifacts, row["assurance"], validate_assurance,
            "release-basis support assurance")
        member = member_by_id.get(row["source_member"]["artifact_id"])
        if member is None:
            raise LaneNeutralReleaseBasisRejected(
                "release-basis support names an unadmitted member")
        membership_claim = assurance["body"]["membership_claim"]
        membership_document = _load_document(
            artifacts, membership_claim, RELEASE.validate_membership,
            "release-basis support membership")
        _validate_assurance_join(
            assurance, member, admission, membership_document)
        membership, _identity = _member_level_fields(
            member, row["category_level"])
        if (
                row["source_member"] != COMMON.member_reference(member) or
                row["membership"] != membership or
                row["assurance"] != assurance_reference(assurance)):
            raise LaneNeutralReleaseBasisRejected(
                "release-basis support differs from its exact member")
        expected_supports.append(_copy_exact(row))
    _validate_support_rows(expected_supports)
    if len(expected_supports) != 2 * len(members):
        raise LaneNeutralReleaseBasisRejected(
            "release-basis root lacks F/R coverage for every member")

    scope = _load_document(
        artifacts, body["selected_scope"], RELEASE.validate_selected_scope,
        "release-basis selected scope")
    r_memberships = [
        _load_document(
            artifacts, member["body"]["braided_membership"],
            RELEASE.validate_membership, "release-basis R membership")
        for member in members]
    expected_scope = RELEASE.build_selected_scope(r_memberships)
    if scope != expected_scope:
        raise LaneNeutralReleaseBasisRejected(
            "release-basis selected scope changed the admitted R members")
    partition = _load_document(
        artifacts, body["partition"], RELEASE.validate_partition,
        "release-basis partition")
    pairs = tuple(_load_document(
        artifacts, reference, RELEASE.validate_pair_disposition,
        "release-basis pair disposition")
        for reference in body["pair_dispositions"])
    RELEASE.validate_partition_with_dependencies(partition, scope, pairs)
    partition_body = partition["canonical_identity"]["payload"]
    expected_pair_refs = sorted(
        (proof["pair_disposition"] for proof in partition_body["proofs"]),
        key=lambda row: row["artifact_id"])
    if (
            body["partition"] != RELEASE.partition_reference(partition) or
            body["selected_scope"] !=
                RELEASE.selected_scope_reference(scope) or
            body["pair_dispositions"] != expected_pair_refs or
            partition_body["class_count"] != body["class_count"] or
            len(partition_body["proofs"]) != body["pair_proof_count"]):
        raise LaneNeutralReleaseBasisRejected(
            "release-basis root changed the exact identity partition")
    return exact


def build_release_basis_candidate(admission, members, artifacts):
    exact_admission = ADMISSION.validate_admission(admission)
    ADMISSION.validate_admission_with_artifacts(exact_admission, artifacts)
    if not isinstance(members, (tuple, list)) or len(members) != 5:
        raise LaneNeutralReleaseBasisRejected(
            "release-basis builder requires exactly five admitted members")
    exact_members = [COMMON.validate_member(member) for member in members]
    for member in exact_members:
        COMMON.validate_member_with_artifacts(member, artifacts)
    exact_members.sort(key=lambda member: COMMON.member_reference(member)[
        "artifact_id"])
    _member_scope(exact_members)
    admitted_refs = sorted(
        (row["member"] for row in exact_admission["body"]["source_members"]),
        key=lambda row: row["artifact_id"])
    member_refs = [COMMON.member_reference(member) for member in exact_members]
    if admitted_refs != member_refs:
        raise LaneNeutralReleaseBasisRejected(
            "release-basis builder received a different member scope")

    generated_artifacts = dict(artifacts)
    assignments = []

    def record_generated(document, reference, label):
        raw = CI.canonical_bytes(document)
        prior = generated_artifacts.get(reference["artifact_id"])
        if prior is not None:
            _reference_matches_raw(reference, prior, label)
            if prior != raw:
                raise LaneNeutralReleaseBasisRejected(
                    label + " collided with different exact bytes")
            return
        generated_artifacts[reference["artifact_id"]] = raw
        assignments.append((_copy_exact(reference), raw))

    assurances = []
    supports = []
    for member in exact_members:
        for level in ("F", "R"):
            membership_reference, _identity = _member_level_fields(
                member, level)
            membership_document = _load_document(
                artifacts, membership_reference, RELEASE.validate_membership,
                "release-basis membership")
            assurance = _assurance_document(
                member, exact_admission, membership_document, level)
            _validate_assurance_join(
                assurance, member, exact_admission, membership_document)
            reference = assurance_reference(assurance)
            record_generated(
                assurance, reference, "release-basis assurance")
            assurances.append(assurance)
            supports.append({
                "schema": SUPPORT_ROW_SCHEMA,
                "source_member": COMMON.member_reference(member),
                "category_level": level,
                "membership": _copy_exact(membership_reference),
                "assurance": reference,
            })
    supports.sort(key=lambda row: (
        row["source_member"]["artifact_id"], row["category_level"]))
    _validate_support_rows(supports)

    r_memberships = [
        _load_document(
            artifacts, member["body"]["braided_membership"],
            RELEASE.validate_membership, "release-basis R membership")
        for member in exact_members]
    scope = RELEASE.build_selected_scope(r_memberships)
    partition_result = RELEASE.build_partition_candidate(scope)
    partition = partition_result["partition"]
    pairs = tuple(partition_result["pair_dispositions"])
    for document, reference in (
            (scope, RELEASE.selected_scope_reference(scope)),
            (partition, RELEASE.partition_reference(partition)),
            *((pair, RELEASE.pair_disposition_reference(pair))
              for pair in pairs)):
        record_generated(
            document, reference, "release-basis identity artifact")
    pair_refs = sorted(
        (RELEASE.pair_disposition_reference(pair) for pair in pairs),
        key=lambda row: row["artifact_id"])
    body = {
        "schema": ROOT_BODY_SCHEMA,
        "activation": "release-candidate",
        "authority": ROOT_AUTHORITY,
        "source_admission": ADMISSION.admission_reference(exact_admission),
        "source_members": member_refs,
        "supports": supports,
        "selected_scope": RELEASE.selected_scope_reference(scope),
        "partition": RELEASE.partition_reference(partition),
        "pair_dispositions": pair_refs,
        "member_count": len(member_refs),
        "assurance_count": len(supports),
        "class_count": partition["canonical_identity"]["payload"][
            "class_count"],
        "pair_proof_count": len(pair_refs),
        "member_accounting_sha256": _sha256(
            CI.canonical_bytes(member_refs)),
        "support_accounting_sha256": _sha256(
            CI.canonical_bytes(supports)),
        "pair_accounting_sha256": _sha256(CI.canonical_bytes(pair_refs)),
        **{field: True for field in _TRUE_ROOT_FIELDS},
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    root = {
        "schema": ROOT_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "root_id": _content_id(ROOT_PREFIX, ROOT_TAG, body),
        "body": body,
    }
    record_generated(root, root_reference(root), "release-basis root")
    validate_root_with_artifacts(root, generated_artifacts)
    assignments.sort(key=lambda row: row[0]["artifact_id"])
    return {
        "root": root,
        "assurances": tuple(assurances),
        "selected_scope": scope,
        "partition": partition,
        "pair_dispositions": pairs,
        "generated_assignments": tuple(assignments),
        "scientific_authority": False,
        "release_qualification_established": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def assurance_occurrences(document):
    body = validate_assurance(document)["body"]
    return tuple(CLOSURE.DependencyOccurrence(*row) for row in (
        ("source_member", "member", body["source_member"]),
        ("source_admission", "admission", body["source_admission"]),
        ("membership_claim", "membership", body["membership_claim"]),
    ))


def root_occurrences(document):
    body = validate_root(document)["body"]
    rows = [
        ("source_admission", "admission", body["source_admission"]),
        ("selected_scope", "selected-scope", body["selected_scope"]),
        ("identity_partition", "partition", body["partition"]),
    ]
    rows.extend(
        ("source_member", "member-%08d" % index, reference)
        for index, reference in enumerate(body["source_members"], start=1))
    rows.extend(
        ("release_basis_assurance", "assurance-%08d" % index,
         row["assurance"])
        for index, row in enumerate(body["supports"], start=1))
    rows.extend(
        ("pair_disposition", "pair-%08d" % index, reference)
        for index, reference in enumerate(
            body["pair_dispositions"], start=1))
    return tuple(CLOSURE.DependencyOccurrence(*row) for row in rows)


def artifact_profiles():
    return (
        CLOSURE.ArtifactProfile(
            artifact_schema=ASSURANCE_SCHEMA,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile=(
                "lane-neutral-release-basis-assurance-content-address@v1"),
            dependency_extraction_profile=(
                "lane-neutral-release-basis-assurance-occurrences@v1"),
            dependency_rules=(
                ("source_member", (COMMON.SCHEMA,)),
                ("source_admission", (ADMISSION.SCHEMA,)),
                ("membership_claim", (RELEASE.MEMBERSHIP_SCHEMA,)),
            ),
            validator=loads_assurance,
            dependency_extractor=assurance_occurrences),
        CLOSURE.ArtifactProfile(
            artifact_schema=ROOT_SCHEMA,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile=(
                "lane-neutral-release-basis-root-content-address@v1"),
            dependency_extraction_profile=(
                "lane-neutral-release-basis-root-occurrences@v1"),
            dependency_rules=(
                ("source_admission", (ADMISSION.SCHEMA,)),
                ("source_member", (COMMON.SCHEMA,)),
                ("release_basis_assurance", (ASSURANCE_SCHEMA,)),
                ("selected_scope", (RELEASE.SCOPE_SCHEMA,)),
                ("identity_partition", (RELEASE.PARTITION_SCHEMA,)),
                ("pair_disposition", (RELEASE.PAIR_SCHEMA,)),
            ),
            validator=loads_root,
            dependency_extractor=root_occurrences),
    )


def _seal_public_routes():
    rejected = LaneNeutralReleaseBasisRejected
    source_path = __file__
    schema_path = SCHEMA_PATH
    open_file = builtins.open
    sha256 = hashlib.sha256
    with open_file(source_path, "rb") as handle:
        source_raw = handle.read()
    with open_file(schema_path, "rb") as handle:
        schema_raw = handle.read()
    source_digest = sha256(source_raw).hexdigest()
    schema_digest = sha256(schema_raw).hexdigest()
    names = (
        "validate_assurance", "assurance_reference", "loads_assurance",
        "validate_assurance_with_artifacts", "build_assurance_candidate",
        "build_assurance_exact_join_batch_candidate",
        "validate_assurance_exact_join_batch_candidate",
        "validate_root", "root_reference", "loads_root",
        "validate_root_with_artifacts", "build_release_basis_candidate",
        "assurance_occurrences", "root_occurrences", "artifact_profiles",
    )
    internal_names = (
        "_copy_exact", "_sha256", "_content_id", "_schema_validator",
        "_schema_validate", "_validate_reference", "_same_identity",
        "_reference", "_reference_matches_raw", "_load_document",
        "_member_level_fields", "_validate_assurance_join",
        "_assurance_document", "_validate_support_rows", "_member_scope",
    )
    implementations = {name: globals()[name] for name in names}
    internal = {name: globals()[name] for name in internal_names}
    public = {}
    constant_names = (
        "ASSURANCE_SCHEMA", "ROOT_SCHEMA", "ASSURANCE_BODY_SCHEMA",
        "ROOT_BODY_SCHEMA", "SUPPORT_ROW_SCHEMA", "ASSURANCE_PREFIX",
        "ROOT_PREFIX", "ASSURANCE_TAG", "ROOT_TAG", "ASSURANCE_AUTHORITY",
        "ROOT_AUTHORITY", "SCHEMA_PATH", "_TRUE_ASSURANCE_FIELDS",
        "_TRUE_ROOT_FIELDS", "_FALSE_AUTHORITY_FIELDS",
    )
    constants = {name: globals()[name] for name in constant_names}

    def function_contract(function):
        target = getattr(function, "__wrapped__", function)
        return (
            function, target, getattr(target, "__code__", None),
            getattr(target, "__defaults__", None),
            dict(getattr(target, "__kwdefaults__", None) or {}),
        )

    implementation_contracts = {
        name: function_contract(function)
        for name, function in implementations.items()}
    internal_contracts = {
        name: function_contract(function)
        for name, function in internal.items()}
    guarded = (
        (CI, "canonical_bytes", CI.canonical_bytes),
        (CI, "loads_exact_json", CI.loads_exact_json),
        (CI, "compare_identity_for_write", CI.compare_identity_for_write),
        (CONTRACT, "artifact_reference", CONTRACT.artifact_reference),
        (CONTRACT, "_validate_artifact_reference",
         CONTRACT._validate_artifact_reference),
        (CONTRACT, "CANONICALIZER", CONTRACT.CANONICALIZER),
        (CONTRACT, "DIGEST_ALGORITHM", CONTRACT.DIGEST_ALGORITHM),
        (COMMON, "validate_member", COMMON.validate_member),
        (COMMON, "validate_member_with_artifacts",
         COMMON.validate_member_with_artifacts),
        (COMMON, "member_reference", COMMON.member_reference),
        (COMMON, "SCHEMA", COMMON.SCHEMA),
        (ADMISSION, "validate_admission", ADMISSION.validate_admission),
        (ADMISSION, "validate_admission_with_artifacts",
         ADMISSION.validate_admission_with_artifacts),
        (ADMISSION, "admission_reference", ADMISSION.admission_reference),
        (ADMISSION, "SCHEMA", ADMISSION.SCHEMA),
        (RELEASE, "validate_mathematical_identity",
         RELEASE.validate_mathematical_identity),
        (RELEASE, "validate_membership", RELEASE.validate_membership),
        (RELEASE, "membership_reference", RELEASE.membership_reference),
        (RELEASE, "comparison_subject", RELEASE.comparison_subject),
        (RELEASE, "build_selected_scope", RELEASE.build_selected_scope),
        (RELEASE, "validate_selected_scope",
         RELEASE.validate_selected_scope),
        (RELEASE, "selected_scope_reference",
         RELEASE.selected_scope_reference),
        (RELEASE, "build_partition_candidate",
         RELEASE.build_partition_candidate),
        (RELEASE, "validate_partition", RELEASE.validate_partition),
        (RELEASE, "partition_reference", RELEASE.partition_reference),
        (RELEASE, "validate_pair_disposition",
         RELEASE.validate_pair_disposition),
        (RELEASE, "pair_disposition_reference",
         RELEASE.pair_disposition_reference),
        (RELEASE, "validate_partition_with_dependencies",
         RELEASE.validate_partition_with_dependencies),
        (RELEASE, "MEMBERSHIP_SCHEMA", RELEASE.MEMBERSHIP_SCHEMA),
        (RELEASE, "SCOPE_SCHEMA", RELEASE.SCOPE_SCHEMA),
        (RELEASE, "PARTITION_SCHEMA", RELEASE.PARTITION_SCHEMA),
        (RELEASE, "PAIR_SCHEMA", RELEASE.PAIR_SCHEMA),
        (CLOSURE, "DependencyOccurrence", CLOSURE.DependencyOccurrence),
        (CLOSURE, "ArtifactProfile", CLOSURE.ArtifactProfile),
        (hashlib, "sha256", sha256),
        (builtins, "open", open_file),
        (jsonschema, "Draft202012Validator",
         jsonschema.Draft202012Validator),
    )

    def require_callpoints():
        if any(getattr(owner, name, None) is not expected
               for owner, name, expected in guarded):
            raise rejected("release-basis contract callpoints changed")
        if any(
                function_contract(globals().get(name)) != contract
                for name, contract in internal_contracts.items()):
            raise rejected("release-basis internal contract changed")
        if any(
                function_contract(function) !=
                    implementation_contracts[name]
                for name, function in implementations.items()):
            raise rejected("release-basis implementation changed")
        if any(
                type(globals().get(name)) is not type(expected) or
                globals().get(name) != expected
                for name, expected in constants.items()):
            raise rejected("release-basis protocol constants changed")
        if any(globals().get(name) is not public.get(name) for name in names):
            raise rejected("release-basis public route changed")
        try:
            with open_file(source_path, "rb") as handle:
                current_source = handle.read()
            with open_file(schema_path, "rb") as handle:
                current_schema = handle.read()
        except OSError as exc:
            raise rejected("release-basis contract source is unavailable") \
                from exc
        if (
                current_source != source_raw or
                current_schema != schema_raw or
                sha256(current_source).hexdigest() != source_digest or
                sha256(current_schema).hexdigest() != schema_digest):
            raise rejected("release-basis contract bytes changed after import")

    def wrapper(name):
        implementation = implementations[name]

        def route(*arguments, **keywords):
            require_callpoints()
            return implementation(*arguments, **keywords)

        route.__name__ = name
        route.__qualname__ = name
        route.__doc__ = implementation.__doc__
        return route

    public.update({name: wrapper(name) for name in names})
    return tuple(public[name] for name in names)


(
    validate_assurance, assurance_reference, loads_assurance,
    validate_assurance_with_artifacts, build_assurance_candidate,
    build_assurance_exact_join_batch_candidate,
    validate_assurance_exact_join_batch_candidate,
    validate_root, root_reference, loads_root, validate_root_with_artifacts,
    build_release_basis_candidate, assurance_occurrences, root_occurrences,
    artifact_profiles,
) = _seal_public_routes()
del _seal_public_routes
