"""Assurance-qualified pair/partition support records for ADR 0042.

The mathematical membership, pair, selected-scope, and partition identities
remain unchanged.  This module builds separate evidence-bearing support
records that cover every membership with at least one matching release-basis
assurance and every retained partition proof with its own pair qualification.
All records remain release candidates and grant no release, current-view,
writer, product, census, or genesis authority.

No function invokes a solver, ideal engine, category algebra, C6, C7, or an
equivalence search.  Dependency validation is exact-byte graph resolution and
deterministic claim/support matching only.
"""

import copy
import hashlib
import json
import os
from functools import lru_cache

import jsonschema

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import identity_domain_registry as IDR
import identity_domain_registry_current_candidate as IDENTITIES
import atlas_record_engine as RECORD_ENGINE
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_contract as CONTRACT


PAIR_QUALIFICATION_SCHEMA = (
    "scientific-category-release-pair-assurance-qualification@v1-candidate")
PARTITION_QUALIFICATION_SCHEMA = (
    "scientific-category-release-partition-assurance-qualification@"
    "v1-candidate")
QUALIFICATION_RUNTIME_SCHEMA = (
    "atlas-category-release-qualification-runtime@v1-candidate")

PAIR_QUALIFICATION_BODY_SCHEMA = (
    "scientific-category-release-pair-assurance-qualification-body@v1")
PARTITION_QUALIFICATION_BODY_SCHEMA = (
    "scientific-category-release-partition-assurance-qualification-body@v1")
MEMBERSHIP_SUPPORT_SCHEMA = (
    "scientific-category-release-membership-assurance-support@v1")
PAIR_SUPPORT_SCHEMA = (
    "scientific-category-release-partition-pair-support@v1")

_NO_AUTHORITY_FIELDS = tuple(sorted(set(
    RELEASE._FALSE_AUTHORITY_FIELDS + ("scientific_authority",))))

_PROFILE_DESCRIPTORS = {
    PAIR_QUALIFICATION_SCHEMA: {
        "object_kind": (
            "scientific_category_release_pair_assurance_qualification"),
        "identity_profile": (
            "scientific-category-release-pair-assurance-qualification-"
            "body@v1"),
        "equivalence_ruleset": (
            "exact-pair-membership-assurance-support-body-equality@v1"),
        "address_field": "pair_qualification_id",
        "body_schema": PAIR_QUALIFICATION_BODY_SCHEMA,
    },
    PARTITION_QUALIFICATION_SCHEMA: {
        "object_kind": (
            "scientific_category_release_partition_assurance_qualification"),
        "identity_profile": (
            "scientific-category-release-partition-assurance-"
            "qualification-body@v1"),
        "equivalence_ruleset": (
            "exact-partition-membership-pair-support-body-equality@v1"),
        "address_field": "partition_qualification_id",
        "body_schema": PARTITION_QUALIFICATION_BODY_SCHEMA,
    },
}
_IDENTITY_SELECTOR_FIELDS = (
    "object_kind", "identity_profile", "equivalence_ruleset")

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_category_v2_release_qualification_v1_candidate.schema.json")


class CategoryV2ReleaseQualificationRejected(ValueError):
    """The assurance-qualified release support boundary failed closed."""


def _copy_exact(value):
    CI.canonical_bytes(value)
    return copy.deepcopy(value)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=1)
def _schema_validator():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _schema_validate(document):
    try:
        CI.canonical_bytes(document)
        _schema_validator().validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise CategoryV2ReleaseQualificationRejected(
            "release qualification structural contract failed") from exc


def _profile_key(descriptor):
    return IDR.profile_key(
        descriptor["object_kind"], descriptor["identity_profile"],
        descriptor["equivalence_ruleset"], CI.CANONICALIZER)


def _identity_selector(descriptor):
    """Project local record metadata onto the exact registry key contract."""
    return {
        field: descriptor[field] for field in _IDENTITY_SELECTOR_FIELDS}


@lru_cache(maxsize=1)
def _profile_entries():
    registry = IDENTITIES.open_default_current_identity_registry()
    selectors = tuple(
        _identity_selector(descriptor)
        for descriptor in _PROFILE_DESCRIPTORS.values())
    return registry.resolve_profile_map(selectors)


def _profile(schema):
    descriptor = _PROFILE_DESCRIPTORS[schema]
    return _profile_entries()[_profile_key(descriptor)]


def _mint(schema, body):
    entry = _profile(schema)
    return RECORD_ENGINE.mint_identity_streaming(
        entry["domain"], entry["namespace"], _copy_exact(body))


def _validate_registered_identity(schema, identity):
    entry = _profile(schema)
    descriptor = _PROFILE_DESCRIPTORS[schema]
    try:
        RECORD_ENGINE.validate_identity_streaming(
            identity, expected_domain=entry["domain"],
            expected_namespace=entry["namespace"])
    except (TypeError, ValueError) as exc:
        raise CategoryV2ReleaseQualificationRejected(
            "qualification identity differs from its registered profile") \
            from exc
    if (
            identity["canonicalizer"] != entry["canonicalizer"] or
            identity["digest_algorithm"] != entry["digest_algorithm"] or
            identity["payload"].get("schema") !=
                descriptor["body_schema"]):
        raise CategoryV2ReleaseQualificationRejected(
            "qualification identity profile or body schema changed")
    return identity


def _document(schema, identity):
    field = _PROFILE_DESCRIPTORS[schema]["address_field"]
    return {
        "schema": schema,
        field: identity["id"],
        "canonical_identity": identity,
    }


def _document_identity(document, schema):
    _schema_validate(document)
    field = _PROFILE_DESCRIPTORS[schema]["address_field"]
    if (
            document.get("schema") != schema or
            set(document) != {"schema", field, "canonical_identity"}):
        raise CategoryV2ReleaseQualificationRejected(
            "qualification record has the wrong typed envelope")
    identity = _validate_registered_identity(
        schema, document["canonical_identity"])
    if document[field] != identity["id"]:
        raise CategoryV2ReleaseQualificationRejected(
            "qualification address differs from its identity")
    return identity


def _loads(raw, validator):
    if not isinstance(raw, bytes):
        raise CategoryV2ReleaseQualificationRejected(
            "qualification record is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CategoryV2ReleaseQualificationRejected(
            "qualification record bytes are not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CategoryV2ReleaseQualificationRejected(
            "qualification record bytes are not canonical")
    return validator(document)


def _reference(document, schema, validator):
    validator(document)
    raw = CI.canonical_bytes(document)
    field = _PROFILE_DESCRIPTORS[schema]["address_field"]
    return CONTRACT.artifact_reference(document[field], schema, raw)


def _validate_reference(reference, label, schemas):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise CategoryV2ReleaseQualificationRejected(
            label + " is not an exact artifact reference") from exc
    if reference["artifact_schema"] not in set(schemas):
        raise CategoryV2ReleaseQualificationRejected(
            label + " has the wrong artifact schema")
    return reference


def _validate_no_authority(body):
    if any(body.get(field) is not False for field in _NO_AUTHORITY_FIELDS):
        raise CategoryV2ReleaseQualificationRejected(
            "qualification crossed a downstream authority boundary")


def _resolved_document(resolved, reference, loader, label):
    try:
        if resolved.artifact_reference(
                reference["artifact_id"]) != reference:
            raise CategoryV2ReleaseQualificationRejected(
                label + " reference differs from the exact closure")
        raw = resolved.artifact_bytes(reference["artifact_id"])
        document = loader(raw)
        if CI.canonical_bytes(document) != raw:
            raise CategoryV2ReleaseQualificationRejected(
                label + " changed after exact closure resolution")
        return document
    except CI.IdentityCollisionError:
        raise
    except CategoryV2ReleaseQualificationRejected:
        raise
    except (KeyError, TypeError, ValueError) as exc:
        raise CategoryV2ReleaseQualificationRejected(
            label + " does not resolve exactly once") from exc


def _validated_runtime_root(reference):
    return _validate_reference(
        reference, "qualification Runtime root",
        (QUALIFICATION_RUNTIME_SCHEMA,))


def _validate_membership_support_row(row):
    if (
            not isinstance(row, dict) or
            set(row) != {
                "schema", "subject_key", "membership", "assurance"} or
            row["schema"] != MEMBERSHIP_SUPPORT_SCHEMA or
            not isinstance(row["subject_key"], str) or
            not row["subject_key"]):
        raise CategoryV2ReleaseQualificationRejected(
            "membership-assurance support row changed")
    _validate_reference(
        row["membership"], "qualification membership",
        (RELEASE.MEMBERSHIP_SCHEMA,))
    _validate_reference(
        row["assurance"], "qualification assurance",
        (RELEASE.ASSURANCE_SCHEMA,))
    return row


def _validate_membership_support_rows(rows):
    if not isinstance(rows, list) or not rows:
        raise CategoryV2ReleaseQualificationRejected(
            "qualification has no membership assurance support")
    for row in rows:
        _validate_membership_support_row(row)
    expected_order = sorted(
        rows, key=lambda row: (
            row["subject_key"], row["assurance"]["artifact_id"]))
    if rows != expected_order:
        raise CategoryV2ReleaseQualificationRejected(
            "membership assurance support is not ordered")
    support_keys = [(
        row["subject_key"], row["membership"]["artifact_id"],
        row["assurance"]["artifact_id"]) for row in rows]
    if len(support_keys) != len(set(support_keys)):
        raise CategoryV2ReleaseQualificationRejected(
            "membership assurance support repeats")
    membership_by_subject = {}
    for row in rows:
        prior = membership_by_subject.setdefault(
            row["subject_key"], row["membership"])
        if prior != row["membership"]:
            if prior["artifact_id"] == row["membership"]["artifact_id"]:
                raise CI.IdentityCollisionError(
                    "qualification membership support address collided")
            raise CategoryV2ReleaseQualificationRejected(
                "one subject acquired crossed membership support")
    return rows


def _resolved_assurance(assurance, resolved):
    RELEASE.validate_assurance(assurance)
    assurance_reference = RELEASE.assurance_reference(assurance)
    exact = _resolved_document(
        resolved, assurance_reference, RELEASE.loads_assurance,
        "release assurance")
    if exact != assurance:
        raise CategoryV2ReleaseQualificationRejected(
            "release assurance differs from exact closure bytes")
    body = assurance["canonical_identity"]["payload"]
    membership = _resolved_document(
        resolved, body["membership_claim"], RELEASE.loads_membership,
        "assured membership")
    route = _resolved_document(
        resolved, body["route_manifest"], RELEASE.loads_route_manifest,
        "assurance route manifest")
    parent = None
    if body["fusion_parent_assurance"] is not None:
        parent = _resolved_document(
            resolved, body["fusion_parent_assurance"],
            RELEASE.loads_assurance, "assurance fusion parent")
    RELEASE.validate_assurance_with_dependencies(
        assurance, route, membership, fusion_parent=parent)
    return membership


def _target_memberships(subjects, resolved):
    targets = {}
    for subject in subjects:
        RELEASE._validate_pair_subject(subject)
        reference = subject["membership"]
        prior = targets.get(reference["artifact_id"])
        if prior is not None:
            if prior["reference"] != reference:
                raise CI.IdentityCollisionError(
                    "qualification target membership address collided")
            raise CategoryV2ReleaseQualificationRejected(
                "qualification target membership repeats")
        membership = _resolved_document(
            resolved, reference, RELEASE.loads_membership,
            "qualification target membership")
        if RELEASE.comparison_subject(membership) != subject:
            raise CategoryV2ReleaseQualificationRejected(
                "qualification subject differs from its membership")
        targets[reference["artifact_id"]] = {
            "reference": reference,
            "subject": subject,
            "membership": membership,
        }
    return targets


def _membership_support_rows(subjects, assurances, resolved):
    targets = _target_memberships(subjects, resolved)
    if not isinstance(assurances, (tuple, list)) or not assurances:
        raise CategoryV2ReleaseQualificationRejected(
            "qualification received no assurances")
    rows = []
    seen_assurances = {}
    covered = set()
    for assurance in assurances:
        membership = _resolved_assurance(assurance, resolved)
        assurance_reference = RELEASE.assurance_reference(assurance)
        prior = seen_assurances.get(assurance_reference["artifact_id"])
        if prior is not None:
            if prior != assurance_reference:
                raise CI.IdentityCollisionError(
                    "qualification assurance address collided")
            raise CategoryV2ReleaseQualificationRejected(
                "qualification assurance repeats")
        seen_assurances[assurance_reference["artifact_id"]] = (
            assurance_reference)
        membership_reference = RELEASE.membership_reference(membership)
        target = targets.get(membership_reference["artifact_id"])
        if target is None:
            raise CategoryV2ReleaseQualificationRejected(
                "qualification assurance supports an unrelated membership")
        if target["reference"] != membership_reference:
            raise CI.IdentityCollisionError(
                "qualification assured membership address collided")
        covered.add(membership_reference["artifact_id"])
        rows.append({
            "schema": MEMBERSHIP_SUPPORT_SCHEMA,
            "subject_key": target["subject"]["subject_key"],
            "membership": _copy_exact(membership_reference),
            "assurance": _copy_exact(assurance_reference),
        })
    if covered != set(targets):
        raise CategoryV2ReleaseQualificationRejected(
            "qualification does not cover every exact membership")
    rows.sort(key=lambda row: (
        row["subject_key"], row["assurance"]["artifact_id"]))
    return _validate_membership_support_rows(rows)


def validate_pair_qualification(document):
    identity = _document_identity(document, PAIR_QUALIFICATION_SCHEMA)
    body = identity["payload"]
    required = {
        "schema", "activation", "authority", "pair_claim",
        "category_level", "categorical_profile", "mathematical_ruleset",
        "runtime_contract_root", "membership_assurance_supports",
        "membership_count", "assurance_count", "support_accounting_sha256",
        "every_pair_membership_assurance_covered_candidate",
        "complete_membership_claim_matching_enforced", "exact_runtime_bound",
        "fresh_release_assurance_consumed",
        "released_pair_qualification_established", *_NO_AUTHORITY_FIELDS,
    }
    level = body.get("category_level")
    if (
            set(body) != required or
            body["schema"] != PAIR_QUALIFICATION_BODY_SCHEMA or
            body["activation"] != "release-candidate" or
            body["authority"] !=
                "exact_candidate_pair_assurance_coverage_no_release" or
            level not in {"F", "R"} or
            body["categorical_profile"] !=
                RELEASE._CATEGORICAL_PROFILES[level] or
            body["mathematical_ruleset"] !=
                RELEASE._MATHEMATICAL_RULESETS[level] or
            any(body[field] is not True for field in (
                "every_pair_membership_assurance_covered_candidate",
                "complete_membership_claim_matching_enforced",
                "exact_runtime_bound")) or
            any(body[field] is not False for field in (
                "fresh_release_assurance_consumed",
                "released_pair_qualification_established"))):
        raise CategoryV2ReleaseQualificationRejected(
            "pair qualification crossed its candidate boundary")
    _validate_no_authority(body)
    _validate_reference(
        body["pair_claim"], "qualified pair claim", (RELEASE.PAIR_SCHEMA,))
    _validated_runtime_root(body["runtime_contract_root"])
    supports = _validate_membership_support_rows(
        body["membership_assurance_supports"])
    membership_keys = {
        (row["subject_key"], row["membership"]["artifact_id"])
        for row in supports}
    if (
            body["membership_count"] != len(membership_keys) or
            body["membership_count"] != 2 or
            body["assurance_count"] != len(supports) or
            body["support_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(supports))):
        raise CategoryV2ReleaseQualificationRejected(
            "pair qualification support accounting changed")
    return document


def pair_qualification_reference(document):
    return _reference(
        document, PAIR_QUALIFICATION_SCHEMA, validate_pair_qualification)


def loads_pair_qualification(raw):
    return _loads(raw, validate_pair_qualification)


def validate_pair_qualification_with_dependencies(
        document, pair, assurances, resolved, runtime_contract_root):
    validate_pair_qualification(document)
    RELEASE.validate_pair_disposition(pair)
    body = document["canonical_identity"]["payload"]
    pair_body = pair["canonical_identity"]["payload"]
    exact_pair = _resolved_document(
        resolved, RELEASE.pair_disposition_reference(pair),
        RELEASE.loads_pair_disposition, "qualified pair")
    if exact_pair != pair:
        raise CategoryV2ReleaseQualificationRejected(
            "qualified pair differs from exact closure bytes")
    expected_supports = _membership_support_rows(
        pair_body["subjects"], assurances, resolved)
    if (
            body["pair_claim"] !=
                RELEASE.pair_disposition_reference(pair) or
            body["category_level"] != pair_body["category_level"] or
            body["categorical_profile"] !=
                pair_body["categorical_profile"] or
            body["mathematical_ruleset"] !=
                pair_body["mathematical_ruleset"] or
            body["runtime_contract_root"] != runtime_contract_root or
            body["membership_assurance_supports"] != expected_supports):
        raise CategoryV2ReleaseQualificationRejected(
            "pair qualification differs from exact claim/support inputs")
    return document


def build_pair_qualification_candidate(
        pair, assurances, *, resolved, runtime_contract_root):
    RELEASE.validate_pair_disposition(pair)
    _validated_runtime_root(runtime_contract_root)
    pair_body = pair["canonical_identity"]["payload"]
    supports = _membership_support_rows(
        pair_body["subjects"], assurances, resolved)
    body = {
        "schema": PAIR_QUALIFICATION_BODY_SCHEMA,
        "activation": "release-candidate",
        "authority": "exact_candidate_pair_assurance_coverage_no_release",
        "pair_claim": RELEASE.pair_disposition_reference(pair),
        "category_level": pair_body["category_level"],
        "categorical_profile": pair_body["categorical_profile"],
        "mathematical_ruleset": pair_body["mathematical_ruleset"],
        "runtime_contract_root": _copy_exact(runtime_contract_root),
        "membership_assurance_supports": supports,
        "membership_count": len({
            row["membership"]["artifact_id"] for row in supports}),
        "assurance_count": len(supports),
        "support_accounting_sha256": _sha256(CI.canonical_bytes(supports)),
        "every_pair_membership_assurance_covered_candidate": True,
        "complete_membership_claim_matching_enforced": True,
        "exact_runtime_bound": True,
        "fresh_release_assurance_consumed": False,
        "released_pair_qualification_established": False,
        **{field: False for field in _NO_AUTHORITY_FIELDS},
    }
    document = _document(
        PAIR_QUALIFICATION_SCHEMA,
        _mint(PAIR_QUALIFICATION_SCHEMA, body))
    return validate_pair_qualification_with_dependencies(
        document, pair, assurances, resolved, runtime_contract_root)


def _validate_pair_support_row(row):
    if (
            not isinstance(row, dict) or
            set(row) != {
                "schema", "left_subject_key", "right_subject_key",
                "pair_disposition", "pair_qualification"} or
            row["schema"] != PAIR_SUPPORT_SCHEMA or
            not isinstance(row["left_subject_key"], str) or
            not isinstance(row["right_subject_key"], str) or
            row["left_subject_key"] >= row["right_subject_key"]):
        raise CategoryV2ReleaseQualificationRejected(
            "partition pair-support row changed")
    _validate_reference(
        row["pair_disposition"], "partition pair disposition",
        (RELEASE.PAIR_SCHEMA,))
    _validate_reference(
        row["pair_qualification"], "partition pair qualification",
        (PAIR_QUALIFICATION_SCHEMA,))
    return row


def _validate_pair_support_rows(rows):
    if not isinstance(rows, list):
        raise CategoryV2ReleaseQualificationRejected(
            "partition pair support is not a list")
    for row in rows:
        _validate_pair_support_row(row)
    expected = sorted(rows, key=lambda row: (
        row["left_subject_key"], row["right_subject_key"]))
    keys = [(
        row["left_subject_key"], row["right_subject_key"])
        for row in rows]
    if rows != expected or len(keys) != len(set(keys)):
        raise CategoryV2ReleaseQualificationRejected(
            "partition pair support repeats or is not ordered")
    return rows


def validate_partition_qualification(document):
    identity = _document_identity(document, PARTITION_QUALIFICATION_SCHEMA)
    body = identity["payload"]
    required = {
        "schema", "activation", "authority", "partition_claim",
        "selected_scope", "runtime_contract_root",
        "membership_assurance_supports", "pair_qualification_supports",
        "scope_member_count", "assurance_count", "pair_proof_count",
        "membership_support_accounting_sha256",
        "pair_support_accounting_sha256",
        "every_scope_membership_assurance_covered_candidate",
        "every_partition_pair_proof_qualified_candidate",
        "complete_membership_claim_matching_enforced", "exact_runtime_bound",
        "fresh_release_assurance_consumed",
        "released_partition_qualification_established",
        "current_scope_established", "domain_cover_established",
        "census_established", *_NO_AUTHORITY_FIELDS,
    }
    if (
            set(body) != required or
            body["schema"] != PARTITION_QUALIFICATION_BODY_SCHEMA or
            body["activation"] != "release-candidate" or
            body["authority"] !=
                "exact_candidate_partition_assurance_coverage_no_release" or
            any(body[field] is not True for field in (
                "every_scope_membership_assurance_covered_candidate",
                "every_partition_pair_proof_qualified_candidate",
                "complete_membership_claim_matching_enforced",
                "exact_runtime_bound")) or
            any(body[field] is not False for field in (
                "fresh_release_assurance_consumed",
                "released_partition_qualification_established",
                "current_scope_established", "domain_cover_established",
                "census_established"))):
        raise CategoryV2ReleaseQualificationRejected(
            "partition qualification crossed its candidate boundary")
    _validate_no_authority(body)
    _validate_reference(
        body["partition_claim"], "qualified partition claim",
        (RELEASE.PARTITION_SCHEMA,))
    _validate_reference(
        body["selected_scope"], "qualified selected scope",
        (RELEASE.SCOPE_SCHEMA,))
    _validated_runtime_root(body["runtime_contract_root"])
    membership_supports = _validate_membership_support_rows(
        body["membership_assurance_supports"])
    pair_supports = _validate_pair_support_rows(
        body["pair_qualification_supports"])
    membership_keys = {
        (row["subject_key"], row["membership"]["artifact_id"])
        for row in membership_supports}
    if (
            body["scope_member_count"] != len(membership_keys) or
            body["assurance_count"] != len(membership_supports) or
            body["pair_proof_count"] != len(pair_supports) or
            body["membership_support_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(membership_supports)) or
            body["pair_support_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(pair_supports))):
        raise CategoryV2ReleaseQualificationRejected(
            "partition qualification support accounting changed")
    return document


def partition_qualification_reference(document):
    return _reference(
        document, PARTITION_QUALIFICATION_SCHEMA,
        validate_partition_qualification)


def loads_partition_qualification(raw):
    return _loads(raw, validate_partition_qualification)


def _pair_qualification_assurances(document, resolved):
    validate_pair_qualification(document)
    rows = document["canonical_identity"]["payload"][
        "membership_assurance_supports"]
    return tuple(_resolved_document(
        resolved, row["assurance"], RELEASE.loads_assurance,
        "pair qualification assurance") for row in rows)


def _partition_pair_supports(
        partition, pair_qualifications, resolved, runtime_contract_root,
        partition_membership_supports):
    proofs = partition["canonical_identity"]["payload"]["proofs"]
    required = {
        row["pair_disposition"]["artifact_id"]: row for row in proofs}
    if len(required) != len(proofs):
        raise CategoryV2ReleaseQualificationRejected(
            "partition proof address repeats")
    if not isinstance(pair_qualifications, (tuple, list)):
        raise CategoryV2ReleaseQualificationRejected(
            "partition pair qualifications are not a sequence")
    rows = []
    seen = {}
    partition_support_keys = {(
        row["subject_key"], row["membership"]["artifact_id"],
        row["assurance"]["artifact_id"])
        for row in partition_membership_supports}
    for qualification in pair_qualifications:
        validate_pair_qualification(qualification)
        q_body = qualification["canonical_identity"]["payload"]
        pair_reference = q_body["pair_claim"]
        proof = required.get(pair_reference["artifact_id"])
        if proof is None:
            raise CategoryV2ReleaseQualificationRejected(
                "partition received an unrelated pair qualification")
        if proof["pair_disposition"] != pair_reference:
            raise CI.IdentityCollisionError(
                "partition pair-proof address collided")
        prior = seen.get(pair_reference["artifact_id"])
        if prior is not None:
            raise CategoryV2ReleaseQualificationRejected(
                "partition pair qualification repeats")
        seen[pair_reference["artifact_id"]] = qualification
        pair = _resolved_document(
            resolved, pair_reference, RELEASE.loads_pair_disposition,
            "partition qualified pair")
        pair_assurances = _pair_qualification_assurances(
            qualification, resolved)
        validate_pair_qualification_with_dependencies(
            qualification, pair, pair_assurances, resolved,
            runtime_contract_root)
        q_support_keys = {(
            row["subject_key"], row["membership"]["artifact_id"],
            row["assurance"]["artifact_id"])
            for row in q_body["membership_assurance_supports"]}
        if not q_support_keys.issubset(partition_support_keys):
            raise CategoryV2ReleaseQualificationRejected(
                "pair qualification support is absent from partition support")
        keys = sorted((
            proof["left_subject_key"], proof["right_subject_key"]))
        rows.append({
            "schema": PAIR_SUPPORT_SCHEMA,
            "left_subject_key": keys[0],
            "right_subject_key": keys[1],
            "pair_disposition": _copy_exact(pair_reference),
            "pair_qualification": pair_qualification_reference(
                qualification),
        })
    if set(seen) != set(required):
        raise CategoryV2ReleaseQualificationRejected(
            "partition does not qualify every retained pair proof")
    rows.sort(key=lambda row: (
        row["left_subject_key"], row["right_subject_key"]))
    return _validate_pair_support_rows(rows)


def validate_partition_qualification_with_dependencies(
        document, partition, selected_scope, assurances,
        pair_qualifications, resolved, runtime_contract_root):
    validate_partition_qualification(document)
    RELEASE.validate_partition(partition)
    RELEASE.validate_selected_scope(selected_scope)
    exact_partition = _resolved_document(
        resolved, RELEASE.partition_reference(partition),
        RELEASE.loads_partition, "qualified partition")
    exact_scope = _resolved_document(
        resolved, RELEASE.selected_scope_reference(selected_scope),
        RELEASE.loads_selected_scope, "qualified selected scope")
    if exact_partition != partition or exact_scope != selected_scope:
        raise CategoryV2ReleaseQualificationRejected(
            "partition qualification inputs differ from closure bytes")
    partition_body = partition["canonical_identity"]["payload"]
    pair_dispositions = tuple(_resolved_document(
        resolved, proof["pair_disposition"],
        RELEASE.loads_pair_disposition, "partition pair proof")
        for proof in partition_body["proofs"])
    RELEASE.validate_partition_with_dependencies(
        partition, selected_scope, pair_dispositions)
    scope_subjects = selected_scope["canonical_identity"]["payload"][
        "members"]
    membership_supports = _membership_support_rows(
        scope_subjects, assurances, resolved)
    pair_supports = _partition_pair_supports(
        partition, pair_qualifications, resolved, runtime_contract_root,
        membership_supports)
    body = document["canonical_identity"]["payload"]
    if (
            body["partition_claim"] !=
                RELEASE.partition_reference(partition) or
            body["selected_scope"] !=
                RELEASE.selected_scope_reference(selected_scope) or
            body["runtime_contract_root"] != runtime_contract_root or
            body["membership_assurance_supports"] != membership_supports or
            body["pair_qualification_supports"] != pair_supports or
            body["scope_member_count"] != len(scope_subjects) or
            body["pair_proof_count"] != len(partition_body["proofs"])):
        raise CategoryV2ReleaseQualificationRejected(
            "partition qualification differs from exact claim/support inputs")
    return document


def build_partition_qualification_candidate(
        partition, selected_scope, assurances, pair_qualifications, *,
        resolved, runtime_contract_root):
    RELEASE.validate_partition(partition)
    RELEASE.validate_selected_scope(selected_scope)
    _validated_runtime_root(runtime_contract_root)
    scope_subjects = selected_scope["canonical_identity"]["payload"][
        "members"]
    membership_supports = _membership_support_rows(
        scope_subjects, assurances, resolved)
    pair_supports = _partition_pair_supports(
        partition, pair_qualifications, resolved, runtime_contract_root,
        membership_supports)
    body = {
        "schema": PARTITION_QUALIFICATION_BODY_SCHEMA,
        "activation": "release-candidate",
        "authority": (
            "exact_candidate_partition_assurance_coverage_no_release"),
        "partition_claim": RELEASE.partition_reference(partition),
        "selected_scope": RELEASE.selected_scope_reference(selected_scope),
        "runtime_contract_root": _copy_exact(runtime_contract_root),
        "membership_assurance_supports": membership_supports,
        "pair_qualification_supports": pair_supports,
        "scope_member_count": len(scope_subjects),
        "assurance_count": len(membership_supports),
        "pair_proof_count": len(pair_supports),
        "membership_support_accounting_sha256": _sha256(
            CI.canonical_bytes(membership_supports)),
        "pair_support_accounting_sha256": _sha256(
            CI.canonical_bytes(pair_supports)),
        "every_scope_membership_assurance_covered_candidate": True,
        "every_partition_pair_proof_qualified_candidate": True,
        "complete_membership_claim_matching_enforced": True,
        "exact_runtime_bound": True,
        "fresh_release_assurance_consumed": False,
        "released_partition_qualification_established": False,
        "current_scope_established": False,
        "domain_cover_established": False,
        "census_established": False,
        **{field: False for field in _NO_AUTHORITY_FIELDS},
    }
    document = _document(
        PARTITION_QUALIFICATION_SCHEMA,
        _mint(PARTITION_QUALIFICATION_SCHEMA, body))
    return validate_partition_qualification_with_dependencies(
        document, partition, selected_scope, assurances,
        pair_qualifications, resolved, runtime_contract_root)


def validate_qualification_closure(
        partition_qualification, resolved, runtime_contract_root):
    """Freshly replay every typed support join from one final closure root."""
    validate_partition_qualification(partition_qualification)
    exact = _resolved_document(
        resolved, partition_qualification_reference(partition_qualification),
        loads_partition_qualification, "partition qualification root")
    if exact != partition_qualification:
        raise CategoryV2ReleaseQualificationRejected(
            "partition qualification root differs from closure bytes")
    body = partition_qualification["canonical_identity"]["payload"]
    if body["runtime_contract_root"] != runtime_contract_root:
        raise CategoryV2ReleaseQualificationRejected(
            "partition qualification used another Runtime root")
    _resolved_document(
        resolved, runtime_contract_root, CLOSURE.parse_canonical_exact_json,
        "qualification Runtime root")
    partition = _resolved_document(
        resolved, body["partition_claim"], RELEASE.loads_partition,
        "qualification partition claim")
    selected_scope = _resolved_document(
        resolved, body["selected_scope"], RELEASE.loads_selected_scope,
        "qualification selected scope")
    assurances = tuple(_resolved_document(
        resolved, row["assurance"], RELEASE.loads_assurance,
        "qualification membership assurance")
        for row in body["membership_assurance_supports"])
    pair_qualifications = tuple(_resolved_document(
        resolved, row["pair_qualification"], loads_pair_qualification,
        "qualification pair support")
        for row in body["pair_qualification_supports"])
    return validate_partition_qualification_with_dependencies(
        partition_qualification, partition, selected_scope, assurances,
        pair_qualifications, resolved, runtime_contract_root)


def artifact_occurrences(document):
    """Return exact occurrences for the selected qualification closure."""
    schema = document.get("schema") if isinstance(document, dict) else None
    if schema == PAIR_QUALIFICATION_SCHEMA:
        validate_pair_qualification(document)
        body = document["canonical_identity"]["payload"]
        rows = [
            ("qualified_pair_claim", "pair-claim", body["pair_claim"]),
            ("qualification_runtime_root", "runtime-contract-root",
             body["runtime_contract_root"]),
        ]
        for index, support in enumerate(
                body["membership_assurance_supports"]):
            rows.extend((
                ("qualified_membership", "membership-%08d" % index,
                 support["membership"]),
                ("matching_release_assurance", "assurance-%08d" % index,
                 support["assurance"]),
            ))
    elif schema == PARTITION_QUALIFICATION_SCHEMA:
        validate_partition_qualification(document)
        body = document["canonical_identity"]["payload"]
        rows = [
            ("qualified_partition_claim", "partition-claim",
             body["partition_claim"]),
            ("qualified_selected_scope", "selected-scope",
             body["selected_scope"]),
            ("qualification_runtime_root", "runtime-contract-root",
             body["runtime_contract_root"]),
        ]
        for index, support in enumerate(
                body["membership_assurance_supports"]):
            rows.extend((
                ("qualified_membership", "membership-%08d" % index,
                 support["membership"]),
                ("matching_release_assurance", "assurance-%08d" % index,
                 support["assurance"]),
            ))
        for index, support in enumerate(
                body["pair_qualification_supports"]):
            rows.extend((
                ("qualified_pair_disposition", "pair-%08d" % index,
                 support["pair_disposition"]),
                ("pair_assurance_qualification",
                 "pair-qualification-%08d" % index,
                 support["pair_qualification"]),
            ))
    else:
        raise CategoryV2ReleaseQualificationRejected(
            "unknown assurance-qualification occurrence profile")
    return tuple(CLOSURE.DependencyOccurrence(
        role=role, occurrence=occurrence, reference=_copy_exact(reference))
        for role, occurrence, reference in rows)
