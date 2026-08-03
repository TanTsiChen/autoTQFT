"""ADR 0038 typed, non-authoritative successor support records.

The two record families preserve the exact support needed to resolve a
based-ring subject and to relate the stronger equivalence context to its
allowed F/F-R consumers.  They do not create an Atlas predicate claim, admit
anything to state, call a writer, or grant product authority.
"""

import copy
import json
import os
from functools import lru_cache

import jsonschema

import atlas_n_primary_artifact as N_ARTIFACT
import atlas_runtime_contract_v1 as RUNTIME
import based_ring_canonical_release_candidate as BASED_RING
import canonical_identity as CI
import identity_domain_registry_artifact_v9 as IDENTITIES
import kb_identity_v2 as K2


SUBJECT_DOCUMENT_SCHEMA = (
    "scientific-subject-resolution-record@v1-candidate")
SUBJECT_BODY_SCHEMA = "scientific-subject-resolution-record-body@v1"
RELATION_DOCUMENT_SCHEMA = (
    "scientific-artifact-relation-record@v1-candidate")
RELATION_BODY_SCHEMA = "scientific-artifact-relation-record-body@v1"

SUBJECT_SUPPORT_PROFILE = (
    "based-ring-from-n-validity-and-canonical@candidate-v1")
RELATION_SUPPORT_PROFILE = (
    "based-ring-equivalence-context-to-f-or-fr@candidate-v1")
RELATION_CONSUMER_SCOPE = (
    "based_ring_equivalence_context_for_f_or_fr")

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "atlas_support_records_v1_candidate.schema.json")

_SUBJECT_PROFILE = {
    "object_kind": "scientific_subject_resolution_record",
    "identity_profile": "scientific-subject-resolution-record-body@v1",
    "equivalence_ruleset": (
        "exact-subject-artifact-proposition-evidence-component-"
        "support-body-equality@v1"),
}
_RELATION_PROFILE = {
    "object_kind": "scientific_artifact_relation_record",
    "identity_profile": "scientific-artifact-relation-record-body@v1",
    "equivalence_ruleset": (
        "exact-artifact-subject-endpoint-scope-support-body-equality@v1"),
}

_SUBJECT_COMPONENT_SCOPES = (
    ("artifact_locator", "based_ring_canonical_evidence_package"),
    ("artifact_parser", "based_ring_canonical_evidence_package"),
    ("evidence_replayer", "based_ring_canonicalization_e3"),
    ("proposition_validator", "based_ring_canonical_identity"),
    ("proposition_validator", "n_based_ring_validity_v2"),
    ("subject_and_parent_validator",
     "based_ring_subject_from_validity_and_canonical"),
)
_RELATION_COMPONENT_SCOPES = (
    ("additional_artifact_relation_validator", RELATION_CONSUMER_SCOPE),
    ("artifact_locator", "based_ring_canonical_evidence_package"),
    ("artifact_parser", "based_ring_canonical_evidence_package"),
    ("evidence_replayer", "based_ring_canonicalization_e3"),
    ("proposition_validator", "based_ring_canonical_identity"),
)


def _copy_exact(value):
    CI.canonical_bytes(value)
    return copy.deepcopy(value)


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


@lru_cache(maxsize=1)
def _profile_entries():
    registry, _raw = IDENTITIES.load_registry(
        expected_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    return IDENTITIES.resolve_profiles(
        registry, (_SUBJECT_PROFILE, _RELATION_PROFILE),
        expected_registry_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)


def _profile(profile):
    return _profile_entries()[profile["identity_profile"]]


def _mint(profile, payload):
    entry = _profile(profile)
    return CI.mint_identity(entry["domain"], entry["namespace"], payload)


def _validate_profile_identity(profile, identity):
    entry = _profile(profile)
    CI.validate_identity(
        identity, expected_domain=entry["domain"],
        expected_namespace=entry["namespace"])
    if (
            identity["canonicalizer"] != entry["canonicalizer"] or
            identity["digest_algorithm"] != entry["digest_algorithm"]):
        raise ValueError("support identity differs from its bound profile")
    return identity


def _reference(identity):
    CI.validate_identity(identity)
    return {
        "schema": K2.IDENTITY_REFERENCE_SCHEMA,
        "id": identity["id"],
        "canonical_identity": _copy_exact(identity),
    }


def _validate_reference(reference, label):
    K2.validate_identity_reference(reference)
    identity = reference["canonical_identity"]
    if reference["id"] != identity["id"]:
        raise ValueError(label + " reference does not bind its identity")
    return identity


def _same_identity(left, right, label):
    CI.validate_identity(left)
    CI.validate_identity(right)
    if (
            left["id"] != right["id"] or
            not CI.compare_identity_for_write(left, right)):
        raise ValueError(label + " identities differ")


def _manifest_identity(manifest):
    if (
            not isinstance(manifest, dict) or
            "package_identity" not in manifest):
        raise ValueError("support record requires a closed package manifest")
    identity = manifest["package_identity"]
    CI.validate_identity(identity)
    return identity


def _runtime_components(runtime_identity):
    document = RUNTIME.validate_runtime_contract_identity(runtime_identity)
    rows = document["required_component_scopes"]
    result = {}
    for row in rows:
        key = (row["role"], row["scope"])
        if key in result:
            raise ValueError("runtime contract repeats a component scope")
        result[key] = row["component"]
    return result


def _component_rows(runtime_components, scopes):
    rows = []
    for role, scope in scopes:
        key = (role, scope)
        if key not in runtime_components:
            raise ValueError("runtime contract omits required support component")
        rows.append({
            "role": role,
            "scope": scope,
            "component": _reference(runtime_components[key]),
        })
    rows.sort(key=lambda row: (row["role"], row["scope"]))
    return rows


def _evidence_component(runtime_components):
    return runtime_components[
        ("evidence_replayer", "based_ring_canonicalization_e3")]


def _document(schema, identity):
    return {
        "schema": schema,
        "support_record_id": identity["id"],
        "canonical_identity": identity,
    }


def _document_identity(document, schema, profile):
    if (
            not isinstance(document, dict) or
            set(document) != {
                "schema", "support_record_id", "canonical_identity"} or
            document.get("schema") != schema):
        raise ValueError("invalid typed support-record document")
    identity = _validate_profile_identity(
        profile, document["canonical_identity"])
    if document["support_record_id"] != identity["id"]:
        raise ValueError("support-record address differs from its identity")
    return identity


def build_subject_resolution_record(
        runtime_identity, logical_identity, n_validity,
        canonical_proposition, subject_resolution, *, parsed, e3_result,
        manifest):
    """Build one complete based-ring subject support record."""
    runtime_components = _runtime_components(runtime_identity)
    evidence_component = _evidence_component(runtime_components)

    N_ARTIFACT.validate_logical_presentation_identity(logical_identity)
    BASED_RING.validate_n_validity_proposition(n_validity)
    BASED_RING.validate_canonical_proposition(
        canonical_proposition, parsed, e3_result, manifest,
        evidence_replayer_component_binding=evidence_component)
    BASED_RING.validate_e3_result(
        e3_result, parsed, manifest,
        evidence_replayer_component_binding=evidence_component)
    BASED_RING.validate_subject_resolution(
        subject_resolution, parsed=parsed, e3_result=e3_result,
        manifest=manifest,
        evidence_replayer_component_binding=evidence_component)

    _same_identity(
        logical_identity,
        n_validity["payload"]["logical_presentation"],
        "subject-support N validity")
    _same_identity(
        logical_identity,
        canonical_proposition["payload"]["logical_presentation"],
        "subject-support canonical proposition")
    _same_identity(
        n_validity,
        subject_resolution["n_validity_proposition"],
        "subject-support validity receipt")
    _same_identity(
        canonical_proposition,
        subject_resolution["canonical_proposition"],
        "subject-support canonical receipt")

    subject = subject_resolution["based_ring_subject"]
    K2.validate_based_ring_identity(subject)
    payload = {
        "schema": SUBJECT_BODY_SCHEMA,
        "runtime_contract": _reference(runtime_identity),
        "support_profile": SUBJECT_SUPPORT_PROFILE,
        "subject_kind": "based_ring",
        "subject": _reference(subject),
        "primary_artifacts": [{
            "role": "subject_coordinates",
            "artifact_profile": "n_coordinates",
            "artifact": _reference(logical_identity),
        }],
        "propositions": [
            {
                "role": "based_ring_canonical_identity",
                "proposition": _reference(canonical_proposition),
            },
            {
                "role": "n_based_ring_validity_v2",
                "proposition": _reference(n_validity),
            },
        ],
        "evidence_package": _reference(_manifest_identity(manifest)),
        "evidence_replay_results": [_reference(e3_result)],
        "component_bindings": _component_rows(
            runtime_components, _SUBJECT_COMPONENT_SCOPES),
        "support_dependencies": [],
        "outcome": "PROVED_RESOLVED",
        "equivalence_context_consumed": False,
        "complete_support_accounting": True,
        "released_authority": False,
        "product_authority": False,
    }
    identity = _mint(_SUBJECT_PROFILE, payload)
    document = _document(SUBJECT_DOCUMENT_SCHEMA, identity)
    jsonschema.validate(document, _load_schema())
    return document


def validate_subject_resolution_record(
        document, *, logical_identity, n_validity, canonical_proposition,
        subject_resolution, parsed, e3_result, manifest):
    jsonschema.validate(document, _load_schema())
    identity = _document_identity(
        document, SUBJECT_DOCUMENT_SCHEMA, _SUBJECT_PROFILE)
    payload = identity["payload"]
    runtime_identity = _validate_reference(
        payload["runtime_contract"], "subject-support runtime")
    expected = build_subject_resolution_record(
        runtime_identity, logical_identity, n_validity,
        canonical_proposition, subject_resolution, parsed=parsed,
        e3_result=e3_result, manifest=manifest)
    expected_identity = expected["canonical_identity"]
    _same_identity(identity, expected_identity, "subject-support record")
    if not CI.compare_identity_for_write(identity, expected_identity):
        raise ValueError("subject-support record does not replay exactly")
    return document


def build_artifact_relation_record(
        runtime_identity, subject_record, equivalence_context, *,
        logical_identity, n_validity, canonical_proposition,
        subject_resolution, parsed, e3_result, manifest):
    """Bind the stronger context only to its exact F/F-R consumer scope."""
    validate_subject_resolution_record(
        subject_record, logical_identity=logical_identity,
        n_validity=n_validity,
        canonical_proposition=canonical_proposition,
        subject_resolution=subject_resolution, parsed=parsed,
        e3_result=e3_result, manifest=manifest)
    subject_record_identity = subject_record["canonical_identity"]
    bound_runtime = _validate_reference(
        subject_record_identity["payload"]["runtime_contract"],
        "relation subject runtime")
    _same_identity(runtime_identity, bound_runtime, "support runtime")

    runtime_components = _runtime_components(runtime_identity)
    evidence_component = _evidence_component(runtime_components)
    BASED_RING.validate_additional_artifact_relation(
        equivalence_context, scope=RELATION_CONSUMER_SCOPE,
        canonical_proposition=canonical_proposition, parsed=parsed,
        e3_result=e3_result, manifest=manifest,
        evidence_replayer_component_binding=evidence_component)

    subject = subject_resolution["based_ring_subject"]
    _same_identity(
        subject,
        _validate_reference(
            subject_record_identity["payload"]["subject"],
            "relation subject support"),
        "artifact-relation subject")
    _same_identity(
        logical_identity,
        equivalence_context["payload"]["logical_presentation"],
        "artifact-relation logical N")
    _same_identity(
        canonical_proposition,
        equivalence_context["payload"]["canonical_proposition"],
        "artifact-relation canonical proposition")

    payload = {
        "schema": RELATION_BODY_SCHEMA,
        "runtime_contract": _reference(runtime_identity),
        "relation_profile": RELATION_SUPPORT_PROFILE,
        "artifact_class": "equivalence_context",
        "artifact": _reference(equivalence_context),
        "subject_kind": "based_ring",
        "subject": _reference(subject),
        "primary_artifact": _reference(logical_identity),
        "propositions": [{
            "role": "based_ring_canonical_identity",
            "proposition": _reference(canonical_proposition),
        }],
        "evidence_package": _reference(_manifest_identity(manifest)),
        "evidence_replay_results": [_reference(e3_result)],
        "component_bindings": _component_rows(
            runtime_components, _RELATION_COMPONENT_SCOPES),
        "support_dependencies": [_reference(subject_record_identity)],
        "endpoints": {
            "logical_presentation": _reference(logical_identity),
            "based_ring_subject": _reference(subject),
        },
        "allowed_consumer_scopes": [RELATION_CONSUMER_SCOPE],
        "outcome": "PROVED_RELATED",
        "required_for_n_subject": False,
        "context_is_category_identity": False,
        "complete_support_accounting": True,
        "released_authority": False,
        "product_authority": False,
    }
    identity = _mint(_RELATION_PROFILE, payload)
    document = _document(RELATION_DOCUMENT_SCHEMA, identity)
    jsonschema.validate(document, _load_schema())
    return document


def validate_artifact_relation_record(
        document, *, subject_record, logical_identity, n_validity,
        canonical_proposition, subject_resolution, equivalence_context,
        parsed, e3_result, manifest):
    jsonschema.validate(document, _load_schema())
    identity = _document_identity(
        document, RELATION_DOCUMENT_SCHEMA, _RELATION_PROFILE)
    runtime_identity = _validate_reference(
        identity["payload"]["runtime_contract"],
        "artifact-relation runtime")
    expected = build_artifact_relation_record(
        runtime_identity, subject_record, equivalence_context,
        logical_identity=logical_identity, n_validity=n_validity,
        canonical_proposition=canonical_proposition,
        subject_resolution=subject_resolution, parsed=parsed,
        e3_result=e3_result, manifest=manifest)
    expected_identity = expected["canonical_identity"]
    _same_identity(identity, expected_identity, "artifact-relation record")
    if not CI.compare_identity_for_write(identity, expected_identity):
        raise ValueError("artifact-relation record does not replay exactly")
    return document


def validate_support_record(document, **inputs):
    """Dispatch without accepting an unrecognized or cross-version record."""
    if not isinstance(document, dict):
        raise ValueError("support record must be an exact object")
    if document.get("schema") == SUBJECT_DOCUMENT_SCHEMA:
        return validate_subject_resolution_record(document, **inputs)
    if document.get("schema") == RELATION_DOCUMENT_SCHEMA:
        return validate_artifact_relation_record(document, **inputs)
    raise ValueError("unsupported support-record schema")
