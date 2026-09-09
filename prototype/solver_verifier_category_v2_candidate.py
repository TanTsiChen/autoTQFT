"""Layered category-v2 release-candidate records from ADR 0041.

The five records in this module keep exact candidate evidence, one-presentation
membership, pair disposition, a finite selected scope, and a partition of that
scope as distinct propositions.  They are content-addressed through the flat
current identity capability and grant no released, census, current-view,
writer, or product authority.

A locally valid genuine-multiplicity presentation may be a pair subject without
acquiring a permanent category identity.  A pair-search miss is always
``INDETERMINATE``.  Terminal pair evidence is only assembled here after a fixed
route adapter validates the named assurance; the generic layer cannot turn an
arbitrary artifact reference into a mathematical theorem.
"""

import copy
import hashlib
import json
import os
import re
from functools import lru_cache

import jsonschema

import atlas_record_engine as RECORD_ENGINE
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import identity_domain_registry_current_candidate as IDENTITIES
import kb_identity_v2 as K2
import solver_verifier_contract as CONTRACT


EVIDENCE_SCHEMA = "scientific-candidate-evidence-manifest@v1-candidate"
MEMBERSHIP_SCHEMA = "scientific-category-membership@v2-candidate"
PAIR_SCHEMA = "scientific-category-pair-disposition@v2-candidate"
SCOPE_SCHEMA = "scientific-selected-category-scope@v2-candidate"
PARTITION_SCHEMA = (
    "scientific-selected-scope-category-partition@v2-candidate")

EVIDENCE_BODY_SCHEMA = "scientific-candidate-evidence-manifest-body@v1"
MEMBERSHIP_BODY_SCHEMA = "scientific-category-membership-body@v2"
PAIR_BODY_SCHEMA = "scientific-category-pair-disposition-body@v2"
SCOPE_BODY_SCHEMA = "scientific-selected-category-scope-body@v2"
PARTITION_BODY_SCHEMA = (
    "scientific-selected-scope-category-partition-body@v2")

COMPARISON_SUBJECT_SCHEMA = "scientific-category-comparison-subject@v2"
ROLE_BINDING_SCHEMA = "scientific-candidate-evidence-role-binding@v1"
PARTITION_CLASS_SCHEMA = "scientific-selected-scope-category-class@v2"
PARTITION_PROOF_SCHEMA = "scientific-selected-scope-pair-proof@v2"

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "scientific_category_v2_candidate.schema.json")

_PROFILES = {
    EVIDENCE_SCHEMA: {
        "object_kind": "scientific_candidate_evidence_manifest",
        "identity_profile": "scientific-candidate-evidence-manifest-body@v1",
        "equivalence_ruleset": (
            "exact-closure-root-role-accounting-body-equality@v1"),
        "address_field": "evidence_manifest_id",
        "body_schema": EVIDENCE_BODY_SCHEMA,
    },
    MEMBERSHIP_SCHEMA: {
        "object_kind": "scientific_category_membership",
        "identity_profile": "scientific-category-membership-body@v2",
        "equivalence_ruleset": (
            "exact-presentation-category-level-ruleset-evidence-"
            "body-equality@v2"),
        "address_field": "membership_id",
        "body_schema": MEMBERSHIP_BODY_SCHEMA,
    },
    PAIR_SCHEMA: {
        "object_kind": "scientific_category_pair_disposition",
        "identity_profile": (
            "scientific-category-pair-disposition-body@v2"),
        "equivalence_ruleset": (
            "exact-ordered-pair-profile-terminal-or-indeterminate-"
            "body-equality@v2"),
        "address_field": "pair_disposition_id",
        "body_schema": PAIR_BODY_SCHEMA,
    },
    SCOPE_SCHEMA: {
        "object_kind": "scientific_selected_category_scope",
        "identity_profile": "scientific-selected-category-scope-body@v2",
        "equivalence_ruleset": "exact-finite-member-scope-body-equality@v2",
        "address_field": "selected_scope_id",
        "body_schema": SCOPE_BODY_SCHEMA,
    },
    PARTITION_SCHEMA: {
        "object_kind": "scientific_selected_scope_category_partition",
        "identity_profile": (
            "scientific-selected-scope-category-partition-body@v2"),
        "equivalence_ruleset": (
            "exact-scope-membership-class-witness-accounting-"
            "body-equality@v2"),
        "address_field": "partition_id",
        "body_schema": PARTITION_BODY_SCHEMA,
    },
}
_IDENTITY_SELECTOR_FIELDS = (
    "object_kind", "identity_profile", "equivalence_ruleset")

_EVIDENCE_ROLES = (
    "candidate_category_membership",
    "category_presentation",
    "independent_category_identity_replay",
)

_FALSE_AUTHORITY_FIELDS = (
    "released_authority",
    "released_category_identity_authority",
    "released_pair_disposition_authority",
    "selected_scope_uniqueness_authority",
    "domain_coverage_authority",
    "census_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
)

_PROFILE_NAME = re.compile(r"^[a-z0-9][a-z0-9._@/:-]*$")
_SUBJECT_PREFIX = "category-comparison-subject-sha256-"
_SUBJECT_TAG = "autotqft-category-comparison-subject@v2"


class CategoryV2CandidateRejected(ValueError):
    """A layered category-v2 release-candidate contract failed closed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    CI.canonical_bytes(value)
    return copy.deepcopy(value)


def _collision_checked_identity_equal(left, right, label):
    """Decide equality without turning an address collision into inequality."""
    if left["id"] != right["id"]:
        return False
    RECORD_ENGINE.same_identity(
        left, right, label, streaming=True)
    return True


def _canonical_sorted(values):
    return sorted(values, key=CI.canonical_json)


def _require_canonical_unique(values, label, key=CI.canonical_json):
    if values != sorted(values, key=key):
        raise CategoryV2CandidateRejected(label + " is not canonically ordered")
    keys = [key(value) for value in values]
    if len(keys) != len(set(keys)):
        raise CategoryV2CandidateRejected(label + " repeats an exact value")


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
    except (ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise CategoryV2CandidateRejected(
            "category-v2 structural contract rejected the document") from exc


@lru_cache(maxsize=1)
def _profile_entries():
    registry = IDENTITIES.open_default_current_identity_registry()
    profiles = tuple(_PROFILES.values())
    selectors = tuple({
        field: profile[field] for field in _IDENTITY_SELECTOR_FIELDS}
        for profile in profiles)
    return {
        profile["identity_profile"]: entry
        for profile, entry in zip(
            profiles, registry.resolve_profiles(selectors))
    }


def _profile(document_schema):
    descriptor = _PROFILES[document_schema]
    return _profile_entries()[descriptor["identity_profile"]]


def _mint(document_schema, body):
    entry = _profile(document_schema)
    return RECORD_ENGINE.mint_identity_streaming(
        entry["domain"], entry["namespace"], _copy_exact(body))


def _validate_profile_identity(document_schema, identity):
    entry = _profile(document_schema)
    try:
        RECORD_ENGINE.validate_identity_streaming(
            identity, expected_domain=entry["domain"],
            expected_namespace=entry["namespace"])
    except ValueError as exc:
        raise CategoryV2CandidateRejected(
            "category-v2 identity differs from its registered profile") from exc
    if (
            identity["canonicalizer"] != entry["canonicalizer"] or
            identity["digest_algorithm"] != entry["digest_algorithm"] or
            identity["payload"].get("schema") !=
                _PROFILES[document_schema]["body_schema"]):
        raise CategoryV2CandidateRejected(
            "category-v2 identity profile or body schema changed")
    return identity


def _document(document_schema, identity):
    field = _PROFILES[document_schema]["address_field"]
    return {
        "schema": document_schema,
        field: identity["id"],
        "canonical_identity": identity,
    }


def _document_identity(document, expected_schema):
    _schema_validate(document)
    field = _PROFILES[expected_schema]["address_field"]
    if (
            document.get("schema") != expected_schema or
            set(document) != {"schema", field, "canonical_identity"}):
        raise CategoryV2CandidateRejected(
            "category-v2 document has the wrong typed envelope")
    identity = _validate_profile_identity(
        expected_schema, document["canonical_identity"])
    if document[field] != identity["id"]:
        raise CategoryV2CandidateRejected(
            "category-v2 document address differs from its identity")
    return identity


def _loads(raw, validator):
    if not isinstance(raw, bytes):
        raise CategoryV2CandidateRejected(
            "category-v2 record is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CategoryV2CandidateRejected(
            "category-v2 record bytes are not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CategoryV2CandidateRejected(
            "category-v2 record bytes are not canonical")
    return validator(document)


def _validate_artifact_reference(reference, label, expected_schema=None):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (TypeError, ValueError, KeyError) as exc:
        raise CategoryV2CandidateRejected(
            label + " is not a compact exact-byte reference") from exc
    if (
            expected_schema is not None and
            reference["artifact_schema"] != expected_schema):
        raise CategoryV2CandidateRejected(label + " has the wrong schema")
    return reference


def _document_reference(document, expected_schema):
    validators = {
        EVIDENCE_SCHEMA: validate_evidence_manifest,
        MEMBERSHIP_SCHEMA: validate_membership,
        PAIR_SCHEMA: validate_pair_disposition,
        SCOPE_SCHEMA: validate_selected_scope,
        PARTITION_SCHEMA: validate_partition,
    }
    validators[expected_schema](document)
    raw = CI.canonical_bytes(document)
    field = _PROFILES[expected_schema]["address_field"]
    return CONTRACT.artifact_reference(
        document[field], expected_schema, raw)


def evidence_manifest_reference(document):
    return _document_reference(document, EVIDENCE_SCHEMA)


def membership_reference(document):
    return _document_reference(document, MEMBERSHIP_SCHEMA)


def pair_disposition_reference(document):
    return _document_reference(document, PAIR_SCHEMA)


def selected_scope_reference(document):
    return _document_reference(document, SCOPE_SCHEMA)


def partition_reference(document):
    return _document_reference(document, PARTITION_SCHEMA)


def _validate_no_authority(body):
    if any(body.get(field) is not False for field in _FALSE_AUTHORITY_FIELDS):
        raise CategoryV2CandidateRejected(
            "category-v2 candidate crossed a downstream authority boundary")


def _manifest_index(body):
    return {
        reference["artifact_id"]: reference
        for reference in body["source_artifact_index"]
    }


def _role_index(body):
    return {row["role"]: row for row in body["role_bindings"]}


def _require_manifest_artifact(body, reference, role):
    _validate_artifact_reference(reference, "category-v2 evidence artifact")
    indexed = _manifest_index(body).get(reference["artifact_id"])
    if indexed != reference:
        raise CategoryV2CandidateRejected(
            "category-v2 evidence artifact is outside the exact source closure")
    binding = _role_index(body).get(role)
    if binding is None or binding["artifact"] != reference:
        raise CategoryV2CandidateRejected(
            "category-v2 evidence artifact changed its fixed semantic role")


def validate_evidence_manifest(document):
    identity = _document_identity(document, EVIDENCE_SCHEMA)
    body = identity["payload"]
    _validate_no_authority(body)
    if (
            body["activation"] != "release-candidate" or
            body["authority"] !=
                "exact_candidate_evidence_closure_no_release_no_writer" or
            body["candidate_evidence_closure_established"] is not True or
            body["route_role_inventory_complete"] is not False or
            body["selection_completeness_claimed"] is not False):
        raise CategoryV2CandidateRejected(
            "candidate-evidence manifest crossed its quantified boundary")

    _validate_artifact_reference(
        body["source_closure_manifest"], "source closure manifest",
        CLOSURE.MANIFEST_SCHEMA)
    _validate_artifact_reference(
        body["source_profile_registry"], "source profile registry",
        CLOSURE.PROFILE_REGISTRY_SCHEMA)
    roots = body["source_roots"]
    index = body["source_artifact_index"]
    dependencies = body["source_dependency_occurrences"]
    roles = body["role_bindings"]
    _require_canonical_unique(
        roots, "candidate-evidence roots",
        key=lambda row: row["artifact_id"])
    _require_canonical_unique(
        index, "candidate-evidence artifact index",
        key=lambda row: row["artifact_id"])
    _require_canonical_unique(
        roles, "candidate-evidence role bindings",
        key=lambda row: (row["role"], row["occurrence"],
                         row["artifact"]["artifact_id"]))
    if tuple(row["role"] for row in roles) != _EVIDENCE_ROLES:
        raise CategoryV2CandidateRejected(
            "candidate-evidence manifest changed the common semantic roles")
    dependency_key = lambda row: (
        row["dependent_artifact_id"], row["occurrence"], row["role"],
        row["dependency_artifact_id"])
    _require_canonical_unique(
        dependencies, "candidate-evidence dependency occurrences",
        key=dependency_key)
    artifact_ids = {row["artifact_id"] for row in index}
    if (
            body["source_profile_registry"] not in index or
            any(root not in index for root in roots) or
            any(
                row["dependent_artifact_id"] not in artifact_ids or
                row["dependency_artifact_id"] not in artifact_ids
                for row in dependencies) or
            any(
                row["artifact"]["artifact_id"] not in artifact_ids or
                _manifest_index(body).get(
                    row["artifact"]["artifact_id"]) != row["artifact"]
                for row in roles)):
        raise CategoryV2CandidateRejected(
            "candidate-evidence manifest is not closed over its exact index")
    if (
            body["source_artifact_count"] != len(index) or
            body["source_dependency_occurrence_count"] != len(dependencies) or
            body["role_binding_count"] != len(roles) or
            body["source_root_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(roots)) or
            body["source_artifact_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(index)) or
            body["source_dependency_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(dependencies)) or
            body["role_binding_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(roles))):
        raise CategoryV2CandidateRejected(
            "candidate-evidence manifest accounting changed")
    return document


def validate_evidence_against_resolved(document, resolved):
    """Replay an evidence manifest against the same exact resolved closure."""
    validate_evidence_manifest(document)
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        raise CategoryV2CandidateRejected(
            "candidate evidence requires a resolved exact-byte closure")
    body = document["canonical_identity"]["payload"]
    source = resolved.manifest["body"]
    expected_roots = [
        resolved.artifact_reference(artifact_id)
        for artifact_id in resolved.root_ids]
    expected_roots.sort(key=lambda row: row["artifact_id"])
    if (
            body["source_closure_manifest"] !=
                CLOSURE.manifest_reference(resolved.manifest) or
            body["source_profile_registry"] != source["profile_registry"] or
            body["source_roots"] != expected_roots or
            body["source_artifact_index"] != source["artifact_index"] or
            body["source_dependency_occurrences"] !=
                source["dependency_occurrences"] or
            body["source_artifact_count"] != source["artifact_count"] or
            body["source_dependency_occurrence_count"] !=
                source["dependency_occurrence_count"]):
        raise CategoryV2CandidateRejected(
            "candidate evidence differs from the resolved source closure")
    for reference in body["source_artifact_index"]:
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            raise CategoryV2CandidateRejected(
                "candidate evidence changed an exact source artifact")
    return document


def build_candidate_evidence_manifest(
        resolved, *, presentation, candidate_membership,
        independent_identity_replay):
    """Bind the complete source closure and the three common semantic roles."""
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        raise CategoryV2CandidateRejected(
            "candidate evidence requires a resolved exact-byte closure")
    role_values = {
        "candidate_category_membership": candidate_membership,
        "category_presentation": presentation,
        "independent_category_identity_replay": independent_identity_replay,
    }
    for role, reference in role_values.items():
        _validate_artifact_reference(reference, role)
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            raise CategoryV2CandidateRejected(
                "candidate evidence role is outside the resolved closure")
    source = resolved.manifest["body"]
    roots = [
        resolved.artifact_reference(artifact_id)
        for artifact_id in resolved.root_ids]
    roots.sort(key=lambda row: row["artifact_id"])
    roles = [
        {
            "schema": ROLE_BINDING_SCHEMA,
            "role": role,
            "occurrence": role.replace("_", "-"),
            "artifact": _copy_exact(role_values[role]),
        }
        for role in _EVIDENCE_ROLES]
    body = {
        "schema": EVIDENCE_BODY_SCHEMA,
        "activation": "release-candidate",
        "authority": (
            "exact_candidate_evidence_closure_no_release_no_writer"),
        "source_closure_manifest": CLOSURE.manifest_reference(
            resolved.manifest),
        "source_profile_registry": _copy_exact(source["profile_registry"]),
        "source_roots": roots,
        "source_artifact_index": _copy_exact(source["artifact_index"]),
        "source_dependency_occurrences": _copy_exact(
            source["dependency_occurrences"]),
        "role_bindings": roles,
        "source_artifact_count": source["artifact_count"],
        "source_dependency_occurrence_count":
            source["dependency_occurrence_count"],
        "role_binding_count": len(roles),
        "source_root_accounting_sha256": _sha256(CI.canonical_bytes(roots)),
        "source_artifact_accounting_sha256": _sha256(
            CI.canonical_bytes(source["artifact_index"])),
        "source_dependency_accounting_sha256": _sha256(
            CI.canonical_bytes(source["dependency_occurrences"])),
        "role_binding_accounting_sha256": _sha256(
            CI.canonical_bytes(roles)),
        "candidate_evidence_closure_established": True,
        "route_role_inventory_complete": False,
        "selection_completeness_claimed": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    document = _document(EVIDENCE_SCHEMA, _mint(EVIDENCE_SCHEMA, body))
    validate_evidence_against_resolved(document, resolved)
    return document


def loads_evidence_manifest(raw):
    return _loads(raw, validate_evidence_manifest)


def validate_membership(document):
    identity = _document_identity(document, MEMBERSHIP_SCHEMA)
    body = identity["payload"]
    _validate_no_authority(body)
    level = body["category_level"]
    if (
            body["activation"] != "release-candidate" or
            body["authority"] !=
                "candidate_membership_no_release_no_scope_no_writer" or
            body["candidate_membership_supported"] is not True or
            body["independent_identity_replay_consumed"] is not True or
            body["fresh_release_assurance"] is not None or
            body["fresh_release_assurance_established"] is not False):
        raise CategoryV2CandidateRejected(
            "category membership crossed its candidate boundary")
    if (
            level not in {"F", "R"} or
            not _PROFILE_NAME.fullmatch(body["categorical_profile"]) or
            not _PROFILE_NAME.fullmatch(body["mathematical_ruleset"])):
        raise CategoryV2CandidateRejected(
            "category membership has an invalid level or profile")
    _validate_artifact_reference(body["presentation"], "membership presentation")
    _validate_artifact_reference(
        body["candidate_evidence_manifest"], "membership evidence manifest",
        EVIDENCE_SCHEMA)
    _validate_artifact_reference(
        body["candidate_membership_evidence"],
        "candidate membership evidence")
    _validate_artifact_reference(
        body["independent_identity_replay"],
        "independent category-identity replay")
    try:
        K2.validate_spine_identity(
            body["category_identity"], expected_level=level)
    except ValueError as exc:
        raise CategoryV2CandidateRejected(
            "membership category identity is invalid") from exc
    parent = body["fusion_parent_membership"]
    parent_presentation = body["fusion_parent_presentation"]
    if level == "F":
        if parent is not None or parent_presentation is not None:
            raise CategoryV2CandidateRejected(
                "F membership acquired an F parent")
    else:
        _validate_artifact_reference(
            parent, "R membership F parent", MEMBERSHIP_SCHEMA)
        _validate_artifact_reference(
            parent_presentation, "R membership F presentation")
    return document


def validate_membership_with_dependencies(
        document, evidence_manifest, fusion_parent=None):
    validate_membership(document)
    validate_evidence_manifest(evidence_manifest)
    body = document["canonical_identity"]["payload"]
    evidence_body = evidence_manifest["canonical_identity"]["payload"]
    if body["candidate_evidence_manifest"] != evidence_manifest_reference(
            evidence_manifest):
        raise CategoryV2CandidateRejected(
            "membership names another candidate-evidence manifest")
    _require_manifest_artifact(
        evidence_body, body["presentation"], "category_presentation")
    _require_manifest_artifact(
        evidence_body, body["candidate_membership_evidence"],
        "candidate_category_membership")
    _require_manifest_artifact(
        evidence_body, body["independent_identity_replay"],
        "independent_category_identity_replay")
    if body["category_level"] == "F":
        if fusion_parent is not None:
            raise CategoryV2CandidateRejected(
                "F membership validation received an F parent")
    else:
        if fusion_parent is None:
            raise CategoryV2CandidateRejected(
                "R membership validation lacks its F parent")
        validate_membership(fusion_parent)
        parent_body = fusion_parent["canonical_identity"]["payload"]
        if (
                parent_body["category_level"] != "F" or
                body["fusion_parent_membership"] !=
                    membership_reference(fusion_parent) or
                body["fusion_parent_presentation"] !=
                    parent_body["presentation"]):
            raise CategoryV2CandidateRejected(
                "R membership changed its exact F parent")
        if not _collision_checked_identity_equal(
                K2.expected_f_parent_identity(body["category_identity"]),
                parent_body["category_identity"],
                "R membership category projection"):
            raise CategoryV2CandidateRejected(
                "R membership projected a different F category")
    return document


def _assemble_membership_candidate(
        *, category_level, categorical_profile, mathematical_ruleset,
        presentation, category_identity, evidence_manifest,
        candidate_membership_evidence, independent_identity_replay,
        fusion_parent=None):
    validate_evidence_manifest(evidence_manifest)
    try:
        K2.validate_spine_identity(
            category_identity, expected_level=category_level)
    except ValueError as exc:
        raise CategoryV2CandidateRejected(
            "membership cannot consume an invalid category identity") from exc
    parent_ref = None
    parent_presentation = None
    if fusion_parent is not None:
        validate_membership(fusion_parent)
        parent_ref = membership_reference(fusion_parent)
        parent_presentation = _copy_exact(
            fusion_parent["canonical_identity"]["payload"]["presentation"])
    body = {
        "schema": MEMBERSHIP_BODY_SCHEMA,
        "activation": "release-candidate",
        "authority": "candidate_membership_no_release_no_scope_no_writer",
        "category_level": category_level,
        "categorical_profile": categorical_profile,
        "mathematical_ruleset": mathematical_ruleset,
        "presentation": _copy_exact(presentation),
        "category_identity": _copy_exact(category_identity),
        "candidate_evidence_manifest": evidence_manifest_reference(
            evidence_manifest),
        "candidate_membership_evidence": _copy_exact(
            candidate_membership_evidence),
        "independent_identity_replay": _copy_exact(
            independent_identity_replay),
        "fusion_parent_membership": parent_ref,
        "fusion_parent_presentation": parent_presentation,
        "fresh_release_assurance": None,
        "candidate_membership_supported": True,
        "independent_identity_replay_consumed": True,
        "fresh_release_assurance_established": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    document = _document(MEMBERSHIP_SCHEMA, _mint(MEMBERSHIP_SCHEMA, body))
    validate_membership_with_dependencies(
        document, evidence_manifest, fusion_parent=fusion_parent)
    return document


def loads_membership(raw):
    return _loads(raw, validate_membership)


def _subject_key(subject_without_key):
    return _SUBJECT_PREFIX + _sha256(CI.canonical_bytes([
        _SUBJECT_TAG, subject_without_key]))


def _validate_comparison_subject(subject):
    required = {
        "schema", "subject_kind", "subject_key", "category_level",
        "categorical_profile", "mathematical_ruleset", "presentation",
        "membership", "category_identity", "local_validity_evidence",
        "stable_category_identity_available_candidate",
        "subject_address_has_category_identity_authority",
    }
    if (
            not isinstance(subject, dict) or set(subject) != required or
            subject["schema"] != COMPARISON_SUBJECT_SCHEMA or
            subject["category_level"] not in {"F", "R"} or
            not _PROFILE_NAME.fullmatch(subject["categorical_profile"]) or
            not _PROFILE_NAME.fullmatch(subject["mathematical_ruleset"]) or
            subject["subject_address_has_category_identity_authority"] is not
                False):
        raise CategoryV2CandidateRejected(
            "category comparison subject has an invalid shape")
    _validate_artifact_reference(subject["presentation"], "pair presentation")
    kind = subject["subject_kind"]
    if kind == "stable_category_membership_candidate":
        _validate_artifact_reference(
            subject["membership"], "comparison membership", MEMBERSHIP_SCHEMA)
        try:
            K2.validate_spine_identity(
                subject["category_identity"],
                expected_level=subject["category_level"])
        except ValueError as exc:
            raise CategoryV2CandidateRejected(
                "comparison membership category identity is invalid") from exc
        if (
                subject["local_validity_evidence"] is not None or
                subject["stable_category_identity_available_candidate"] is
                    not True):
            raise CategoryV2CandidateRejected(
                "stable membership subject changed its evidence boundary")
    elif kind == "locally_valid_unclassified_presentation":
        if (
                subject["membership"] is not None or
                subject["category_identity"] is not None or
                subject["stable_category_identity_available_candidate"] is
                    not False):
            raise CategoryV2CandidateRejected(
                "unclassified presentation acquired a category identity")
        _validate_artifact_reference(
            subject["local_validity_evidence"],
            "unclassified presentation local-validity evidence")
    else:
        raise CategoryV2CandidateRejected(
            "unknown category comparison subject kind")
    keyless = _copy_exact(subject)
    key = keyless.pop("subject_key")
    if key != _subject_key(keyless):
        raise CategoryV2CandidateRejected(
            "category comparison subject address changed")
    return subject


def comparison_subject_from_membership(document):
    validate_membership(document)
    body = document["canonical_identity"]["payload"]
    keyless = {
        "schema": COMPARISON_SUBJECT_SCHEMA,
        "subject_kind": "stable_category_membership_candidate",
        "category_level": body["category_level"],
        "categorical_profile": body["categorical_profile"],
        "mathematical_ruleset": body["mathematical_ruleset"],
        "presentation": _copy_exact(body["presentation"]),
        "membership": membership_reference(document),
        "category_identity": _copy_exact(body["category_identity"]),
        "local_validity_evidence": None,
        "stable_category_identity_available_candidate": True,
        "subject_address_has_category_identity_authority": False,
    }
    subject = {**keyless, "subject_key": _subject_key(keyless)}
    return _validate_comparison_subject(subject)


def unclassified_comparison_subject(
        *, category_level, categorical_profile, mathematical_ruleset,
        presentation, local_validity_evidence):
    keyless = {
        "schema": COMPARISON_SUBJECT_SCHEMA,
        "subject_kind": "locally_valid_unclassified_presentation",
        "category_level": category_level,
        "categorical_profile": categorical_profile,
        "mathematical_ruleset": mathematical_ruleset,
        "presentation": _copy_exact(presentation),
        "membership": None,
        "category_identity": None,
        "local_validity_evidence": _copy_exact(local_validity_evidence),
        "stable_category_identity_available_candidate": False,
        "subject_address_has_category_identity_authority": False,
    }
    subject = {**keyless, "subject_key": _subject_key(keyless)}
    return _validate_comparison_subject(subject)


def _subject_profile(subject):
    return (
        subject["category_level"], subject["categorical_profile"],
        subject["mathematical_ruleset"])


def _same_category_identity(left, right):
    left_identity = left["category_identity"]
    right_identity = right["category_identity"]
    if left_identity is None or right_identity is None:
        return False
    return _collision_checked_identity_equal(
        left_identity, right_identity, "pair category identity")


def validate_pair_disposition(document):
    identity = _document_identity(document, PAIR_SCHEMA)
    body = identity["payload"]
    _validate_no_authority(body)
    subjects = body["subjects"]
    for subject in subjects:
        _validate_comparison_subject(subject)
    _require_canonical_unique(
        subjects, "category pair subjects", key=lambda row: row["subject_key"])
    if (
            len(subjects) != 2 or
            len({_subject_profile(subject) for subject in subjects}) != 1 or
            len({subject["presentation"]["artifact_id"]
                 for subject in subjects}) != 2):
        raise CategoryV2CandidateRejected(
            "category pair does not contain two distinct compatible subjects")
    if (
            body["category_level"] != subjects[0]["category_level"] or
            body["categorical_profile"] !=
                subjects[0]["categorical_profile"] or
            body["mathematical_ruleset"] !=
                subjects[0]["mathematical_ruleset"]):
        raise CategoryV2CandidateRejected(
            "category pair changed its subject profile")
    terminal = body["terminal_evidence"]
    support = body["nonterminal_support"]
    _require_canonical_unique(
        terminal, "terminal pair evidence",
        key=lambda row: row["artifact_id"])
    _require_canonical_unique(
        support, "nonterminal pair support",
        key=lambda row: row["artifact_id"])
    for reference in terminal + support:
        _validate_artifact_reference(reference, "category pair evidence")
    disposition = body["disposition"]
    basis = body["decision_basis"]
    same_identity = _same_category_identity(*subjects)
    if disposition == "EQUIVALENT":
        if (
                basis not in {
                    "complete_candidate_identity_invariant",
                    "exact_equivalence_witness"} or
                not terminal or support or
                body["nonterminal_reason"] is not None or
                body["terminal_disposition_established_candidate"] is not
                    True or
                body["indeterminate_blocks_required_terminal_use"] is not
                    False):
            raise CategoryV2CandidateRejected(
                "equivalent pair lacks exact terminal accounting")
        if (
                basis == "complete_candidate_identity_invariant" and
                (not same_identity or any(
                    subject["membership"] is None for subject in subjects))):
            raise CategoryV2CandidateRejected(
                "identity-invariant equivalence lacks equal memberships")
        if (
                basis == "exact_equivalence_witness" and
                all(subject["category_identity"] is not None
                    for subject in subjects) and not same_identity):
            raise CategoryV2CandidateRejected(
                "equivalence witness contradicts stable membership identities")
    elif disposition == "DISTINCT":
        if (
                basis != "exact_distinctness_obstruction" or
                not terminal or support or
                body["nonterminal_reason"] is not None or
                body["terminal_disposition_established_candidate"] is not
                    True or
                body["indeterminate_blocks_required_terminal_use"] is not
                    False or same_identity):
            raise CategoryV2CandidateRejected(
                "distinct pair lacks a consistent exact obstruction")
    elif disposition == "INDETERMINATE":
        if (
                basis != "incomplete_pair_search" or terminal or not support or
                not isinstance(body["nonterminal_reason"], str) or
                not body["nonterminal_reason"] or
                body["terminal_disposition_established_candidate"] is not
                    False or
                body["indeterminate_blocks_required_terminal_use"] is not
                    True):
            raise CategoryV2CandidateRejected(
                "indeterminate pair was weakened into a terminal outcome")
    else:
        raise CategoryV2CandidateRejected("unknown category pair disposition")
    if (
            body["activation"] != "release-candidate" or
            body["authority"] !=
                "adapter_bound_pair_candidate_no_release_no_merge_no_writer" or
            body["fixed_route_assurance_adapter_required"] is not True or
            body["pair_subject_count"] != 2 or
            body["terminal_evidence_count"] != len(terminal) or
            body["nonterminal_support_count"] != len(support) or
            body["pair_subject_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(subjects)) or
            body["terminal_evidence_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(terminal)) or
            body["nonterminal_support_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(support))):
        raise CategoryV2CandidateRejected(
            "category pair accounting changed")
    return document


def _assemble_pair_disposition_candidate(
        left, right, *, disposition, decision_basis, assurance_profile,
        terminal_evidence=(), nonterminal_support=(), nonterminal_reason=None):
    """Mechanically assemble a pair after a fixed route adapter validates it.

    The returned record is still non-authoritative.  Its assurance profile and
    evidence must be replayed by every downstream authority-bearing consumer.
    """
    subjects = [_copy_exact(left), _copy_exact(right)]
    for subject in subjects:
        _validate_comparison_subject(subject)
    subjects.sort(key=lambda row: row["subject_key"])
    if not isinstance(assurance_profile, str) or not _PROFILE_NAME.fullmatch(
            assurance_profile):
        raise CategoryV2CandidateRejected("invalid pair assurance profile")
    terminal = _canonical_sorted([_copy_exact(row) for row in terminal_evidence])
    support = _canonical_sorted([_copy_exact(row) for row in nonterminal_support])
    body = {
        "schema": PAIR_BODY_SCHEMA,
        "activation": "release-candidate",
        "authority": (
            "adapter_bound_pair_candidate_no_release_no_merge_no_writer"),
        "category_level": subjects[0]["category_level"],
        "categorical_profile": subjects[0]["categorical_profile"],
        "mathematical_ruleset": subjects[0]["mathematical_ruleset"],
        "subjects": subjects,
        "disposition": disposition,
        "decision_basis": decision_basis,
        "assurance_profile": assurance_profile,
        "terminal_evidence": terminal,
        "nonterminal_support": support,
        "nonterminal_reason": nonterminal_reason,
        "pair_subject_count": len(subjects),
        "terminal_evidence_count": len(terminal),
        "nonterminal_support_count": len(support),
        "pair_subject_accounting_sha256": _sha256(
            CI.canonical_bytes(subjects)),
        "terminal_evidence_accounting_sha256": _sha256(
            CI.canonical_bytes(terminal)),
        "nonterminal_support_accounting_sha256": _sha256(
            CI.canonical_bytes(support)),
        "terminal_disposition_established_candidate":
            disposition != "INDETERMINATE",
        "indeterminate_blocks_required_terminal_use":
            disposition == "INDETERMINATE",
        "fixed_route_assurance_adapter_required": True,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    document = _document(PAIR_SCHEMA, _mint(PAIR_SCHEMA, body))
    return validate_pair_disposition(document)


def assemble_indeterminate_pair_candidate(
        left, right, *, assurance_profile, nonterminal_support,
        nonterminal_reason):
    """Record a fail-closed pair miss without granting terminal authority."""
    return _assemble_pair_disposition_candidate(
        left, right,
        disposition="INDETERMINATE",
        decision_basis="incomplete_pair_search",
        assurance_profile=assurance_profile,
        nonterminal_support=nonterminal_support,
        nonterminal_reason=nonterminal_reason)


def loads_pair_disposition(raw):
    return _loads(raw, validate_pair_disposition)


def validate_selected_scope(document):
    identity = _document_identity(document, SCOPE_SCHEMA)
    body = identity["payload"]
    _validate_no_authority(body)
    members = body["members"]
    for member in members:
        _validate_comparison_subject(member)
    _require_canonical_unique(
        members, "selected-scope members", key=lambda row: row["subject_key"])
    if (
            not members or
            len({_subject_profile(member) for member in members}) != 1 or
            len({member["presentation"]["artifact_id"] for member in members})
                != len(members) or
            body["category_level"] != members[0]["category_level"] or
            body["categorical_profile"] != members[0]["categorical_profile"] or
            body["mathematical_ruleset"] != members[0]["mathematical_ruleset"] or
            body["member_count"] != len(members) or
            body["member_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(members)) or
            body["activation"] != "release-candidate" or
            body["authority"] !=
                "exact_finite_selected_scope_no_partition_no_census" or
            body["finite_selected_scope_bound"] is not True or
            body["partition_established"] is not False or
            body["domain_cover_established"] is not False or
            body["solution_family_exhaustion_established"] is not False):
        raise CategoryV2CandidateRejected(
            "selected category scope changed its finite quantifier")
    return document


def build_selected_scope(subjects):
    members = [_copy_exact(subject) for subject in subjects]
    for member in members:
        _validate_comparison_subject(member)
    members.sort(key=lambda row: row["subject_key"])
    if not members:
        raise CategoryV2CandidateRejected("selected scope cannot be empty")
    body = {
        "schema": SCOPE_BODY_SCHEMA,
        "activation": "release-candidate",
        "authority": "exact_finite_selected_scope_no_partition_no_census",
        "category_level": members[0]["category_level"],
        "categorical_profile": members[0]["categorical_profile"],
        "mathematical_ruleset": members[0]["mathematical_ruleset"],
        "members": members,
        "member_count": len(members),
        "member_accounting_sha256": _sha256(CI.canonical_bytes(members)),
        "finite_selected_scope_bound": True,
        "partition_established": False,
        "domain_cover_established": False,
        "solution_family_exhaustion_established": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    document = _document(SCOPE_SCHEMA, _mint(SCOPE_SCHEMA, body))
    return validate_selected_scope(document)


def loads_selected_scope(raw):
    return _loads(raw, validate_selected_scope)


def plan_selected_partition(subjects, pair_dispositions):
    """Request one missing exact pair, or build a finite selected partition.

    Process canonical subject order, joining through the first available
    equivalence edge; otherwise require distinctness from every class anchor.
    The caller owns the complete selected denominator and qualified pair
    evidence. This planner runs no kernel and grants no additional authority.
    """
    scope = build_selected_scope(tuple(subjects))
    members = scope["canonical_identity"]["payload"]["members"]
    by_key = {member["subject_key"]: member for member in members}
    pairs, equivalent = {}, set()
    for pair in pair_dispositions:
        validate_pair_disposition(pair)
        key = _pair_endpoints(pair)
        disposition = pair["canonical_identity"]["payload"]["disposition"]
        if disposition not in ("EQUIVALENT", "DISTINCT"):
            raise CategoryV2CandidateRejected("partition plan needs terminal pairs")
        if key in pairs:
            raise CategoryV2CandidateRejected("partition plan repeats a pair")
        pairs[key] = pair
        if disposition == "EQUIVALENT":
            equivalent.add(key)
    _validate_pair_subject_scope_binding(scope, pairs.values())

    # Check the entire supplied graph, including edges beyond the next request.
    parent = {key: key for key in by_key}

    def find(key):
        while parent[key] != key:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    for left, right in equivalent:
        left, right = find(left), find(right)
        parent[max(left, right)] = min(left, right)
    for left, right in pairs.keys() - equivalent:
        if find(left) == find(right):
            raise CategoryV2CandidateRejected(
                "terminal distinctness contradicts the equivalence closure")

    classes, required = [], []

    def result(processed, next_pair=None):
        class_keys = tuple(tuple(group) for group in classes)
        required_pairs = tuple(pairs[key] for key in required)
        return {
            "status": "COMPLETE" if next_pair is None else "PAIR_REQUIRED",
            "selected_scope": scope,
            "selected_member_count": len(members),
            "processed_member_count": processed,
            "classes": class_keys,
            "required_pair_keys": tuple(required),
            "required_pair_dispositions": required_pairs,
            "terminal_input_pair_count": len(pairs),
            "next_pair": next_pair,
            "partition": (build_partition(scope, class_keys, required_pairs)
                          if next_pair is None else None),
            "scientific_authority": False,
            "execution_authority": False,
            "resume_authority": False,
            "category_identity_authority": False,
            "global_quotient_authority": False,
            "census_authority": False,
            "release_authority": False,
            "writer_authority": False,
            "product_authority": False,
        }

    # Classes remain equivalence-connected; distinct anchor edges separate
    # every two classes. The full-graph check above therefore also excludes
    # contradictions within/across assigned classes, without rescanning them.
    for ordinal, key in enumerate(by_key):
        edges = [((prior, key), index)
                 for index, group in enumerate(classes) for prior in group
                 if (prior, key) in equivalent]
        if edges:
            edge, index = min(edges)
            classes[index].append(key)
            required.append(edge)
            continue
        anchor_edges = [(group[0], key) for group in classes]
        for edge in anchor_edges:
            if edge not in pairs:
                # Do not retain tentative distinct edges for an unassigned member.
                return result(ordinal, tuple(by_key[value] for value in edge))
        required.extend(anchor_edges)
        classes.append([key])
    return result(len(members))


def _pair_endpoints(pair):
    subjects = pair["canonical_identity"]["payload"]["subjects"]
    return tuple(subject["subject_key"] for subject in subjects)


def _proof_row(pair):
    body = pair["canonical_identity"]["payload"]
    left, right = _pair_endpoints(pair)
    return {
        "schema": PARTITION_PROOF_SCHEMA,
        "left_subject_key": left,
        "right_subject_key": right,
        "disposition": body["disposition"],
        "decision_basis": body["decision_basis"],
        "pair_disposition": pair_disposition_reference(pair),
    }


def _connected(members, edges):
    if len(members) <= 1:
        return True
    adjacency = {member: set() for member in members}
    for left, right in edges:
        if left in adjacency and right in adjacency:
            adjacency[left].add(right)
            adjacency[right].add(left)
    seen = set()
    stack = [next(iter(members))]
    while stack:
        current = stack.pop()
        if current in seen:
            continue
        seen.add(current)
        stack.extend(adjacency[current] - seen)
    return seen == set(members)


def _validate_partition_semantics(scope, classes, proofs):
    scope_body = scope["canonical_identity"]["payload"]
    scope_members = {
        member["subject_key"]: member for member in scope_body["members"]}
    stable_identities = {}
    for member in scope_members.values():
        category_identity = member["category_identity"]
        if category_identity is None:
            continue
        prior = stable_identities.get(category_identity["id"])
        if prior is not None:
            _collision_checked_identity_equal(
                prior, category_identity,
                "partition stable category identity")
        else:
            stable_identities[category_identity["id"]] = category_identity
    flattened = [key for row in classes for key in row["member_subject_keys"]]
    if (
            len(flattened) != len(set(flattened)) or
            set(flattened) != set(scope_members)):
        raise CategoryV2CandidateRejected(
            "partition does not cover each selected-scope member exactly once")
    class_by_member = {}
    for index, row in enumerate(classes):
        members = row["member_subject_keys"]
        if not members or row["anchor_subject_key"] != members[0]:
            raise CategoryV2CandidateRejected(
                "partition class lacks its canonical member anchor")
        for key in members:
            class_by_member[key] = index

    equivalent_edges = []
    distinct_edges = set()
    for proof in proofs:
        left = proof["left_subject_key"]
        right = proof["right_subject_key"]
        if left not in scope_members or right not in scope_members:
            raise CategoryV2CandidateRejected(
                "partition proof names a subject outside the selected scope")
        if proof["disposition"] == "INDETERMINATE":
            raise CategoryV2CandidateRejected(
                "partition retained an indeterminate pair")
        if proof["disposition"] == "EQUIVALENT":
            if class_by_member[left] != class_by_member[right]:
                raise CategoryV2CandidateRejected(
                    "equivalence proof crosses partition classes")
            equivalent_edges.append((left, right))
        elif proof["disposition"] == "DISTINCT":
            if class_by_member[left] == class_by_member[right]:
                raise CategoryV2CandidateRejected(
                    "distinctness proof lies inside one partition class")
            distinct_edges.add(tuple(sorted((left, right))))

    for row in classes:
        members = set(row["member_subject_keys"])
        if not _connected(members, equivalent_edges):
            raise CategoryV2CandidateRejected(
                "partition class lacks a spanning equivalence proof")
        stable_ids = {
            scope_members[key]["category_identity"]["id"]
            for key in members
            if scope_members[key]["category_identity"] is not None}
        if len(stable_ids) > 1:
            raise CategoryV2CandidateRejected(
                "partition class contradicts stable candidate identities")

    for left_index, left_class in enumerate(classes):
        for right_class in classes[left_index + 1:]:
            anchors = tuple(sorted((
                left_class["anchor_subject_key"],
                right_class["anchor_subject_key"])))
            if anchors not in distinct_edges:
                raise CategoryV2CandidateRejected(
                    "partition lacks exact distinctness between class anchors")
    stable_class = {}
    for index, row in enumerate(classes):
        for key in row["member_subject_keys"]:
            category_identity = scope_members[key]["category_identity"]
            if category_identity is None:
                continue
            prior = stable_class.setdefault(category_identity["id"], index)
            if prior != index:
                raise CategoryV2CandidateRejected(
                    "equal stable candidate identities were split across classes")


def _validate_pair_subject_scope_binding(scope, pairs):
    """Bind pair endpoints to the complete selected-scope subject bytes."""
    scope_members = {
        member["subject_key"]: member
        for member in scope["canonical_identity"]["payload"]["members"]}
    for pair in pairs:
        subjects = pair["canonical_identity"]["payload"]["subjects"]
        for subject in subjects:
            key = subject["subject_key"]
            scoped = scope_members.get(key)
            if scoped is None:
                raise CategoryV2CandidateRejected(
                    "partition pair names a subject outside its scope")
            CI.check_equal_id_content(
                key, CI.canonical_bytes(scoped),
                key, CI.canonical_bytes(subject))


def validate_partition(document):
    identity = _document_identity(document, PARTITION_SCHEMA)
    body = identity["payload"]
    _validate_no_authority(body)
    _validate_artifact_reference(
        body["selected_scope"], "partition selected scope", SCOPE_SCHEMA)
    classes = body["classes"]
    proofs = body["pair_proofs"]
    _require_canonical_unique(
        classes, "partition classes",
        key=lambda row: row["anchor_subject_key"])
    _require_canonical_unique(
        proofs, "partition pair proofs",
        key=lambda row: (
            row["left_subject_key"], row["right_subject_key"]))
    flattened = [key for row in classes for key in row["member_subject_keys"]]
    for row in classes:
        if (
                row["schema"] != PARTITION_CLASS_SCHEMA or
                not row["member_subject_keys"] or
                row["member_subject_keys"] !=
                    sorted(set(row["member_subject_keys"])) or
                row["anchor_subject_key"] != row["member_subject_keys"][0]):
            raise CategoryV2CandidateRejected(
                "partition class accounting changed")
    for row in proofs:
        _validate_artifact_reference(
            row["pair_disposition"], "partition pair proof", PAIR_SCHEMA)
        if (
                row["schema"] != PARTITION_PROOF_SCHEMA or
                row["left_subject_key"] >= row["right_subject_key"] or
                row["disposition"] == "INDETERMINATE"):
            raise CategoryV2CandidateRejected(
                "partition contains a nonterminal or noncanonical proof")
    if (
            not classes or not flattened or
            len(flattened) != len(set(flattened)) or
            body["scope_member_keys"] != sorted(flattened) or
            body["scope_member_count"] != len(flattened) or
            body["class_count"] != len(classes) or
            body["pair_proof_count"] != len(proofs) or
            body["class_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(classes)) or
            body["pair_proof_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(proofs)) or
            body["activation"] != "release-candidate" or
            body["authority"] !=
                "selected_scope_partition_candidate_no_census_no_writer" or
            body["selected_scope_partition_supported_candidate"] is not True or
            body["all_scope_members_exactly_once"] is not True or
            body["intra_class_equivalence_connected"] is not True or
            body["inter_class_anchor_distinct"] is not True or
            body["indeterminate_residual_count"] != 0 or
            body["domain_cover_established"] is not False or
            body["census_established"] is not False):
        raise CategoryV2CandidateRejected(
            "selected-scope partition accounting changed")
    return document


def validate_partition_with_dependencies(document, scope, pair_dispositions):
    validate_partition(document)
    validate_selected_scope(scope)
    pairs = list(pair_dispositions)
    for pair in pairs:
        validate_pair_disposition(pair)
    _validate_pair_subject_scope_binding(scope, pairs)
    body = document["canonical_identity"]["payload"]
    if body["selected_scope"] != selected_scope_reference(scope):
        raise CategoryV2CandidateRejected(
            "partition names another selected scope")
    expected = [_proof_row(pair) for pair in pairs]
    expected.sort(key=lambda row: (
        row["left_subject_key"], row["right_subject_key"],
        row["pair_disposition"]["artifact_id"]))
    if body["pair_proofs"] != expected:
        raise CategoryV2CandidateRejected(
            "partition pair-proof projection differs from exact dependencies")
    _validate_partition_semantics(scope, body["classes"], expected)
    return document


def build_partition(scope, classes, pair_dispositions):
    validate_selected_scope(scope)
    scope_body = scope["canonical_identity"]["payload"]
    canonical_classes = []
    for members in classes:
        values = sorted(set(members))
        if not values:
            raise CategoryV2CandidateRejected("partition class cannot be empty")
        canonical_classes.append({
            "schema": PARTITION_CLASS_SCHEMA,
            "anchor_subject_key": values[0],
            "member_subject_keys": values,
        })
    canonical_classes.sort(key=lambda row: row["anchor_subject_key"])
    pairs = list(pair_dispositions)
    for pair in pairs:
        validate_pair_disposition(pair)
    _validate_pair_subject_scope_binding(scope, pairs)
    proofs = [_proof_row(pair) for pair in pairs]
    proofs.sort(key=lambda row: (
        row["left_subject_key"], row["right_subject_key"],
        row["pair_disposition"]["artifact_id"]))
    _validate_partition_semantics(scope, canonical_classes, proofs)
    member_keys = sorted(
        key for row in canonical_classes for key in row["member_subject_keys"])
    body = {
        "schema": PARTITION_BODY_SCHEMA,
        "activation": "release-candidate",
        "authority": (
            "selected_scope_partition_candidate_no_census_no_writer"),
        "selected_scope": selected_scope_reference(scope),
        "category_level": scope_body["category_level"],
        "categorical_profile": scope_body["categorical_profile"],
        "mathematical_ruleset": scope_body["mathematical_ruleset"],
        "scope_member_keys": member_keys,
        "classes": canonical_classes,
        "pair_proofs": proofs,
        "scope_member_count": len(member_keys),
        "class_count": len(canonical_classes),
        "pair_proof_count": len(proofs),
        "class_accounting_sha256": _sha256(
            CI.canonical_bytes(canonical_classes)),
        "pair_proof_accounting_sha256": _sha256(
            CI.canonical_bytes(proofs)),
        "selected_scope_partition_supported_candidate": True,
        "all_scope_members_exactly_once": True,
        "intra_class_equivalence_connected": True,
        "inter_class_anchor_distinct": True,
        "indeterminate_residual_count": 0,
        "domain_cover_established": False,
        "census_established": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    document = _document(PARTITION_SCHEMA, _mint(PARTITION_SCHEMA, body))
    validate_partition_with_dependencies(document, scope, pairs)
    return document


def loads_partition(raw):
    return _loads(raw, validate_partition)


def artifact_occurrences(document):
    """Return compact dependencies for a future fixed closure profile."""
    schema = document.get("schema") if isinstance(document, dict) else None
    if schema == EVIDENCE_SCHEMA:
        validate_evidence_manifest(document)
        body = document["canonical_identity"]["payload"]
        rows = [
            ("source_closure_manifest", "source-closure-manifest",
             body["source_closure_manifest"]),
        ]
        rows.extend(
            ("source_closure_artifact", "artifact-%08d" % index, reference)
            for index, reference in enumerate(body["source_artifact_index"]))
    elif schema == MEMBERSHIP_SCHEMA:
        validate_membership(document)
        body = document["canonical_identity"]["payload"]
        rows = [
            ("candidate_evidence_manifest", "candidate-evidence-manifest",
             body["candidate_evidence_manifest"]),
            ("presentation", "presentation", body["presentation"]),
            ("candidate_membership_evidence", "candidate-membership-evidence",
             body["candidate_membership_evidence"]),
            ("independent_identity_replay", "independent-identity-replay",
             body["independent_identity_replay"]),
        ]
        if body["fusion_parent_membership"] is not None:
            rows.append((
                "fusion_parent_membership", "fusion-parent-membership",
                body["fusion_parent_membership"]))
    elif schema == PAIR_SCHEMA:
        validate_pair_disposition(document)
        body = document["canonical_identity"]["payload"]
        rows = []
        for index, subject in enumerate(body["subjects"]):
            rows.append((
                "pair_subject_presentation", "subject-%08d-presentation" % index,
                subject["presentation"]))
            if subject["membership"] is not None:
                rows.append((
                    "pair_subject_membership", "subject-%08d-membership" % index,
                    subject["membership"]))
            if subject["local_validity_evidence"] is not None:
                rows.append((
                    "pair_subject_local_validity",
                    "subject-%08d-local-validity" % index,
                    subject["local_validity_evidence"]))
        rows.extend(
            ("pair_terminal_evidence", "terminal-%08d" % index, reference)
            for index, reference in enumerate(body["terminal_evidence"]))
        rows.extend(
            ("pair_nonterminal_support", "nonterminal-%08d" % index, reference)
            for index, reference in enumerate(body["nonterminal_support"]))
    elif schema == SCOPE_SCHEMA:
        validate_selected_scope(document)
        body = document["canonical_identity"]["payload"]
        rows = []
        for index, subject in enumerate(body["members"]):
            rows.append((
                "scope_member_presentation", "member-%08d-presentation" % index,
                subject["presentation"]))
            if subject["membership"] is not None:
                rows.append((
                    "scope_member_membership", "member-%08d-membership" % index,
                    subject["membership"]))
            if subject["local_validity_evidence"] is not None:
                rows.append((
                    "scope_member_local_validity",
                    "member-%08d-local-validity" % index,
                    subject["local_validity_evidence"]))
    elif schema == PARTITION_SCHEMA:
        validate_partition(document)
        body = document["canonical_identity"]["payload"]
        rows = [
            ("selected_scope", "selected-scope", body["selected_scope"]),
        ]
        rows.extend(
            ("pair_disposition", "pair-%08d" % index,
             row["pair_disposition"])
            for index, row in enumerate(body["pair_proofs"]))
    else:
        raise CategoryV2CandidateRejected(
            "unknown category-v2 artifact occurrence profile")
    return tuple(
        CLOSURE.DependencyOccurrence(
            role=role, occurrence=occurrence, reference=reference)
        for role, occurrence, reference in rows)
