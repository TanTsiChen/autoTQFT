"""Proposal-only ADR 0034 identity overlay for the exact pivotal slice.

The R artifact registry remains immutable.  This successor adds distinct
identities for canonical pivotal-coordinate bytes, one complete exact
F-presentation-bound pivotal presentation, and its local pivotal/spherical
validity proposition.  It does not identify the child modulo the exact parent
stabilizer; that claim remains assigned to a separate equivalence component.
"""

import hashlib
import json
import os

import jsonschema

import canonical_identity as CI
import identity_domain_registry as ROOT
import identity_domain_registry_artifact_v4 as BASE


SCHEMA = "identity-domain-artifact-successor-registry@v4"
REGISTRY_VERSION = (
    "autotqft-identity-domains@atlas-artifact-candidate-4-pivotal")
AUTHORITY = "identity_resolution_only_no_verdict_no_writer"
PROFILE_SET = (
    "autotqft-stage-i-atlas-artifact-layer-identities@v5-candidate")
BASE_SEMANTIC_SHA256 = BASE.PROPOSAL_REGISTRY_SEMANTIC_SHA256
PROPOSAL_REGISTRY_SEMANTIC_SHA256 = (
    "5dac05d938fa879cd57294576251874e20ddb6ae2946068a50dc5a9dececfddb")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "identity_domain_registry_artifact_v5_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "identity_domain_registry_artifact_v5_candidate.schema.json")

_OPEN_REQUIREMENTS = (
    "content_bound_pivotal_parent_stabilizer_equivalence_component",
    "general_matrix_equivalence_v2",
    "independent_cross_language_registry_replay",
    "independent_pivotal_mathematical_replay",
    "item_accounted_legacy_f_artifact_disposition",
    "item_accounted_legacy_n_artifact_disposition",
    "item_accounted_legacy_pivotal_artifact_disposition",
    "item_accounted_legacy_r_artifact_disposition",
    "released_content_bound_registry_manifest",
    "successor_balanced_and_compatible_unitary_identity_profiles",
)

_LEGACY_PIVOTAL_PROFILE = {
    "object_kind": "atlas_primary_artifact",
    "identity_profile": "complete-pivotal-primary-artifact-body@v1",
    "equivalence_ruleset": "exact-presentation-and-closure-equality@v1",
    "canonicalizer": CI.CANONICALIZER,
}
_LOGICAL_PIVOTAL_PROFILE = {
    "object_kind": "atlas_logical_coordinate_presentation",
    "identity_profile": "complete-pivotal-logical-coordinate-presentation@v1",
    "equivalence_ruleset": (
        "exact-f-parent-bound-ordered-pivotal-presentation-equality@v1"),
    "canonicalizer": CI.CANONICALIZER,
}
_COMPATIBILITY_DISPOSITIONS = ({
    "legacy_profile": _LEGACY_PIVOTAL_PROFILE,
    "successor_profile": _LOGICAL_PIVOTAL_PROFILE,
    "status": "compatibility_only_pending_item_accounted_migration",
    "semantics": (
        "legacy_artifact_subject_binding_must_not_be_reinterpreted_as_"
        "validated_semantic_subject"),
},)
_ADDITIONAL_ENTRIES = (
    {
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": "sha256",
        "domain": (
            "autotqft.atlas.logical-presentation.pivotal@"
            "complete-simple-scalars-v1"),
        "equivalence_ruleset": (
            "exact-f-parent-bound-ordered-pivotal-presentation-equality@v1"),
        "identity_profile":
            "complete-pivotal-logical-coordinate-presentation@v1",
        "namespace": "LP",
        "object_kind": "atlas_logical_coordinate_presentation",
        "value_language": "autotqft-exact-json-values@v1",
    },
    {
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": "sha256",
        "domain": (
            "autotqft.atlas.artifact-blob.pivotal@"
            "canonical-encoding-bytes-v1"),
        "equivalence_ruleset":
            "exact-canonical-blob-bytes-and-encoding-equality@v1",
        "identity_profile": "pivotal-coordinate-physical-blob-body@v1",
        "namespace": "PB",
        "object_kind": "atlas_physical_artifact_blob",
        "value_language": "autotqft-exact-json-values@v1",
    },
    {
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": "sha256",
        "domain": (
            "autotqft.atlas.validity-proposition.pivotal@"
            "pivotal-fusion-category-v1"),
        "equivalence_ruleset": (
            "exact-f-parent-bound-pivotal-presentation-validity-proof-body-"
            "equality@v1"),
        "identity_profile":
            "pivotal-fusion-category-validity-proposition-body@v1",
        "namespace": "VP",
        "object_kind": "atlas_profile_validity_proposition",
        "value_language": "autotqft-exact-json-values@v1",
    },
)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _load_base():
    document, _raw = BASE.load_registry(
        expected_semantic_sha256=BASE_SEMANTIC_SHA256)
    return document


def base_registry_binding():
    document = _load_base()
    return {
        "schema": document["schema"],
        "registry_version": document["registry_version"],
        "semantic_sha256": BASE_SEMANTIC_SHA256,
    }


def _profile_sort_key(entry):
    return ROOT.profile_key(
        entry["object_kind"], entry["identity_profile"],
        entry["equivalence_ruleset"], entry["canonicalizer"])


def _effective_entries_without_validation(document):
    base = _load_base()
    rows = [
        _copy_exact(row)
        for row in BASE.effective_entries(base) +
        document["additional_entries"]
    ]
    rows.sort(key=_profile_sort_key)
    return rows


def expected_document():
    return {
        "schema": SCHEMA,
        "registry_version": REGISTRY_VERSION,
        "activation": "proposal-only",
        "authority": AUTHORITY,
        "product_authority": False,
        "profile_set": PROFILE_SET,
        "base_registry": base_registry_binding(),
        "additional_entries": list(_ADDITIONAL_ENTRIES),
        "compatibility_dispositions": list(_COMPATIBILITY_DISPOSITIONS),
        "open_requirements": list(_OPEN_REQUIREMENTS),
    }


def validate_registry(document, *, require_released=False):
    schema = _load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if require_released:
        raise ValueError(
            "pivotal artifact identity successor has no released authority")
    if document != expected_document():
        raise ValueError(
            "pivotal artifact identity successor differs from fixed semantics")
    if document["additional_entries"] != sorted(
            document["additional_entries"], key=_profile_sort_key):
        raise ValueError("fixed pivotal artifact identity entries are not ordered")
    ROOT.validate_registry({
        "schema": ROOT.SCHEMA,
        "registry_version": (
            "autotqft-identity-domains@atlas-artifact-effective-4-pivotal"),
        "activation": "proposal-only",
        "file_encoding": ROOT.FILE_ENCODING,
        "profile_set": ROOT.PROFILE_SET,
        "entries": _effective_entries_without_validation(document),
    })
    CI.canonical_bytes(document)
    return document


def effective_entries(document):
    validate_registry(document)
    return _effective_entries_without_validation(document)


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError(
            "pivotal artifact identity registry is not UTF-8") from exc
    validate_registry(document, require_released=require_released)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError(
            "pivotal artifact identity registry differs from its bound digest")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return hashlib.sha256(CI.canonical_bytes(document)).hexdigest()


def resolve_profile(
        registry, *, object_kind, identity_profile, equivalence_ruleset,
        canonicalizer=CI.CANONICALIZER,
        expected_registry_semantic_sha256=None):
    digest = hashlib.sha256(CI.canonical_bytes(registry)).hexdigest()
    if expected_registry_semantic_sha256 is None:
        validate_registry(registry)
    elif expected_registry_semantic_sha256 != PROPOSAL_REGISTRY_SEMANTIC_SHA256:
        raise ValueError(
            "pivotal profile resolution requires the fixed registry digest")
    elif digest != expected_registry_semantic_sha256:
        raise ValueError(
            "in-memory pivotal artifact identity registry digest changed")
    # Equality with the fixed semantic SHA identifies the exact document that
    # load_registry already validated.  Replaying its predecessor chain once
    # per requested profile would prove the same proposition repeatedly.
    key = ROOT.profile_key(
        object_kind, identity_profile, equivalence_ruleset, canonicalizer)
    rows = (
        _effective_entries_without_validation(registry)
        if expected_registry_semantic_sha256 ==
            PROPOSAL_REGISTRY_SEMANTIC_SHA256
        else effective_entries(registry))
    matches = [row for row in rows
               if _profile_sort_key(row) == key]
    if len(matches) != 1:
        raise ValueError(
            "pivotal artifact-layer identity profile does not resolve once")
    return _copy_exact(matches[0])


def logical_pivotal_profile():
    return _copy_exact(_LOGICAL_PIVOTAL_PROFILE)
