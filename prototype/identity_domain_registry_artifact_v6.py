"""Proposal-only ADR 0034 identity overlay for the exact balanced slice.

The pivotal artifact registry remains immutable.  This successor adds
distinct identities for canonical twist-coordinate bytes, one complete exact
R-presentation-bound balanced presentation, and its local balanced/ribbon and
Drinfeld-lineage validity proposition.  It does not identify a balanced child
modulo the braided-parent stabilizer or mint the induced pivotal subject.
"""

import hashlib
import json
import os

import jsonschema

import canonical_identity as CI
import identity_domain_registry as ROOT
import identity_domain_registry_artifact_v5 as BASE


SCHEMA = "identity-domain-artifact-successor-registry@v5"
REGISTRY_VERSION = (
    "autotqft-identity-domains@atlas-artifact-candidate-5-balanced")
AUTHORITY = "identity_resolution_only_no_verdict_no_writer"
PROFILE_SET = (
    "autotqft-stage-i-atlas-artifact-layer-identities@v6-candidate")
BASE_SEMANTIC_SHA256 = BASE.PROPOSAL_REGISTRY_SEMANTIC_SHA256
PROPOSAL_REGISTRY_SEMANTIC_SHA256 = (
    "fbef1f5814e59c703eb3c93f791092eb179c80b72f34e1c704a62be049e15fa6")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "identity_domain_registry_artifact_v6_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "identity_domain_registry_artifact_v6_candidate.schema.json")

_OPEN_REQUIREMENTS = (
    "content_bound_balanced_and_induced_pivotal_subject_component",
    "content_bound_balanced_parent_stabilizer_equivalence_component",
    "general_matrix_equivalence_v2",
    "independent_balanced_mathematical_replay",
    "independent_cross_language_registry_replay",
    "item_accounted_legacy_balanced_artifact_disposition",
    "item_accounted_legacy_f_artifact_disposition",
    "item_accounted_legacy_n_artifact_disposition",
    "item_accounted_legacy_pivotal_artifact_disposition",
    "item_accounted_legacy_r_artifact_disposition",
    "released_content_bound_registry_manifest",
    "successor_compatible_unitary_identity_profiles",
)

_LEGACY_BALANCED_PROFILE = {
    "object_kind": "atlas_primary_artifact",
    "identity_profile": "complete-balanced-primary-artifact-body@v1",
    "equivalence_ruleset": "exact-presentation-and-closure-equality@v1",
    "canonicalizer": CI.CANONICALIZER,
}
_LOGICAL_BALANCED_PROFILE = {
    "object_kind": "atlas_logical_coordinate_presentation",
    "identity_profile": "complete-balanced-logical-coordinate-presentation@v1",
    "equivalence_ruleset": (
        "exact-r-parent-bound-ordered-twist-presentation-equality@v1"),
    "canonicalizer": CI.CANONICALIZER,
}
_COMPATIBILITY_DISPOSITIONS = ({
    "legacy_profile": _LEGACY_BALANCED_PROFILE,
    "successor_profile": _LOGICAL_BALANCED_PROFILE,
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
            "autotqft.atlas.logical-presentation.balanced@"
            "complete-simple-twist-scalars-v1"),
        "equivalence_ruleset": (
            "exact-r-parent-bound-ordered-twist-presentation-equality@v1"),
        "identity_profile":
            "complete-balanced-logical-coordinate-presentation@v1",
        "namespace": "LP",
        "object_kind": "atlas_logical_coordinate_presentation",
        "value_language": "autotqft-exact-json-values@v1",
    },
    {
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": "sha256",
        "domain": (
            "autotqft.atlas.artifact-blob.balanced@"
            "canonical-encoding-bytes-v1"),
        "equivalence_ruleset":
            "exact-canonical-blob-bytes-and-encoding-equality@v1",
        "identity_profile": "balanced-coordinate-physical-blob-body@v1",
        "namespace": "PB",
        "object_kind": "atlas_physical_artifact_blob",
        "value_language": "autotqft-exact-json-values@v1",
    },
    {
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": "sha256",
        "domain": (
            "autotqft.atlas.validity-proposition.balanced@"
            "balanced-braided-fusion-category-v1"),
        "equivalence_ruleset": (
            "exact-r-parent-bound-balanced-drinfeld-lineage-validity-proof-"
            "body-equality@v1"),
        "identity_profile":
            "balanced-braided-fusion-category-validity-proposition-body@v1",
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


def _load_base(validated_document=None):
    if validated_document is not None:
        digest = hashlib.sha256(
            CI.canonical_bytes(validated_document)).hexdigest()
        if digest != BASE_SEMANTIC_SHA256:
            raise ValueError("validated pivotal identity registry digest changed")
        return validated_document
    document, _raw = BASE.load_registry(
        expected_semantic_sha256=BASE_SEMANTIC_SHA256)
    return document


def base_registry_binding(validated_document=None):
    document = _load_base(validated_document)
    return {
        "schema": document["schema"],
        "registry_version": document["registry_version"],
        "semantic_sha256": BASE_SEMANTIC_SHA256,
    }


def _profile_sort_key(entry):
    return ROOT.profile_key(
        entry["object_kind"], entry["identity_profile"],
        entry["equivalence_ruleset"], entry["canonicalizer"])


def _effective_entries_without_validation(document, *, base_document=None):
    base = _load_base(base_document)
    rows = [
        _copy_exact(row)
        for row in BASE._effective_entries_without_validation(base) +
        document["additional_entries"]
    ]
    rows.sort(key=_profile_sort_key)
    return rows


def expected_document(*, base_document=None):
    return {
        "schema": SCHEMA,
        "registry_version": REGISTRY_VERSION,
        "activation": "proposal-only",
        "authority": AUTHORITY,
        "product_authority": False,
        "profile_set": PROFILE_SET,
        "base_registry": base_registry_binding(base_document),
        "additional_entries": list(_ADDITIONAL_ENTRIES),
        "compatibility_dispositions": list(_COMPATIBILITY_DISPOSITIONS),
        "open_requirements": list(_OPEN_REQUIREMENTS),
    }


def validate_registry(
        document, *, require_released=False, base_document=None):
    schema = _load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if require_released:
        raise ValueError(
            "balanced artifact identity successor has no released authority")
    base = _load_base(base_document)
    if document != expected_document(base_document=base):
        raise ValueError(
            "balanced artifact identity successor differs from fixed semantics")
    if document["additional_entries"] != sorted(
            document["additional_entries"], key=_profile_sort_key):
        raise ValueError(
            "fixed balanced artifact identity entries are not ordered")
    ROOT.validate_registry({
        "schema": ROOT.SCHEMA,
        "registry_version": (
            "autotqft-identity-domains@atlas-artifact-effective-5-balanced"),
        "activation": "proposal-only",
        "file_encoding": ROOT.FILE_ENCODING,
        "profile_set": ROOT.PROFILE_SET,
        "entries": _effective_entries_without_validation(
            document, base_document=base),
    })
    CI.canonical_bytes(document)
    return document


def effective_entries(document):
    base = _load_base()
    validate_registry(document, base_document=base)
    return _effective_entries_without_validation(
        document, base_document=base)


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError(
            "balanced artifact identity registry is not UTF-8") from exc
    validate_registry(document, require_released=require_released)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError(
            "balanced artifact identity registry differs from its bound digest")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return hashlib.sha256(CI.canonical_bytes(document)).hexdigest()


def resolve_profile(
        registry, *, object_kind, identity_profile, equivalence_ruleset,
        canonicalizer=CI.CANONICALIZER,
        expected_registry_semantic_sha256=None):
    validate_registry(registry)
    digest = hashlib.sha256(CI.canonical_bytes(registry)).hexdigest()
    if (
            expected_registry_semantic_sha256 is not None and
            digest != expected_registry_semantic_sha256):
        raise ValueError(
            "in-memory balanced artifact identity registry digest changed")
    key = ROOT.profile_key(
        object_kind, identity_profile, equivalence_ruleset, canonicalizer)
    matches = [
        row for row in effective_entries(registry)
        if _profile_sort_key(row) == key
    ]
    if len(matches) != 1:
        raise ValueError(
            "balanced artifact-layer identity profile does not resolve once")
    return _copy_exact(matches[0])


def resolve_profiles(
        registry, profiles, *, expected_registry_semantic_sha256=None):
    """Resolve several profiles after one complete registry validation."""
    rows = effective_entries(registry)
    digest = hashlib.sha256(CI.canonical_bytes(registry)).hexdigest()
    if (
            expected_registry_semantic_sha256 is not None and
            digest != expected_registry_semantic_sha256):
        raise ValueError(
            "in-memory balanced artifact identity registry digest changed")
    by_key = {_profile_sort_key(row): row for row in rows}
    resolved = {}
    for profile in profiles:
        key = ROOT.profile_key(
            profile["object_kind"], profile["identity_profile"],
            profile["equivalence_ruleset"],
            profile.get("canonicalizer", CI.CANONICALIZER))
        if key not in by_key:
            raise ValueError(
                "balanced artifact-layer identity profile does not resolve once")
        resolved[profile["identity_profile"]] = _copy_exact(by_key[key])
    if len(resolved) != len(profiles):
        raise ValueError("balanced artifact identity profile request repeats")
    return resolved


def logical_balanced_profile():
    return _copy_exact(_LOGICAL_BALANCED_PROFILE)
