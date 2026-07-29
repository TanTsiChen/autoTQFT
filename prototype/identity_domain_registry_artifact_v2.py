"""Proposal-only ADR 0034 identity overlay for artifact-layer separation.

The existing Atlas proposal-9 registry is immutable because proposal records
bind its exact semantic digest.  This overlay adds distinct identities for an
N physical blob, its decoded logical coordinate presentation, and the exact
based-ring validity proposition.  It does not reinterpret the legacy
``complete-n-primary-artifact-body@v1`` profile and has no release, verdict,
migration, writer, or product authority.
"""

import hashlib
import json
import os

import jsonschema

import canonical_identity as CI
import identity_domain_registry as ROOT
import identity_domain_registry_successor as BASE


SCHEMA = "identity-domain-artifact-successor-registry@v1"
REGISTRY_VERSION = "autotqft-identity-domains@atlas-artifact-candidate-1"
AUTHORITY = "identity_resolution_only_no_verdict_no_writer"
PROFILE_SET = "autotqft-stage-i-atlas-artifact-layer-identities@v2-candidate"
BASE_SEMANTIC_SHA256 = BASE.PROPOSAL_REGISTRY_SEMANTIC_SHA256
PROPOSAL_REGISTRY_SEMANTIC_SHA256 = (
    "7e104d072ffd48c981378c52d25bd133c504b22ad19b6dd4b78288930af7a496")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "identity_domain_registry_artifact_v2_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "identity_domain_registry_artifact_v2_candidate.schema.json")

_OPEN_REQUIREMENTS = (
    "independent_cross_language_registry_replay",
    "item_accounted_legacy_n_artifact_disposition",
    "released_content_bound_registry_manifest",
    "successor_f_r_and_refinement_identity_profiles",
)

_LEGACY_N_PROFILE = {
    "object_kind": "atlas_primary_artifact",
    "identity_profile": "complete-n-primary-artifact-body@v1",
    "equivalence_ruleset": "exact-presentation-and-closure-equality@v1",
    "canonicalizer": CI.CANONICALIZER,
}
_LOGICAL_N_PROFILE = {
    "object_kind": "atlas_logical_coordinate_presentation",
    "identity_profile": "complete-n-logical-coordinate-presentation@v2",
    "equivalence_ruleset": "exact-ordered-coordinate-presentation-equality@v2",
    "canonicalizer": CI.CANONICALIZER,
}
_COMPATIBILITY_DISPOSITIONS = ({
    "legacy_profile": _LEGACY_N_PROFILE,
    "successor_profile": _LOGICAL_N_PROFILE,
    "status": "compatibility_only_pending_item_accounted_migration",
    "semantics": (
        "legacy_artifact_subject_binding_must_not_be_reinterpreted_as_"
        "validated_semantic_subject"),
},)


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
        for row in BASE.effective_entries(base) + document["additional_entries"]
    ]
    rows.sort(key=_profile_sort_key)
    return rows


def validate_registry(document, *, require_released=False):
    """Validate the overlay and the exact base-plus-overlay identity union."""
    schema = _load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if (
            document["schema"] != SCHEMA or
            document["registry_version"] != REGISTRY_VERSION or
            document["activation"] != "proposal-only" or
            document["authority"] != AUTHORITY or
            document["profile_set"] != PROFILE_SET or
            document["product_authority"] is not False):
        raise ValueError("unsupported artifact identity successor")
    if require_released:
        raise ValueError("artifact identity successor has no released authority")
    if document["base_registry"] != base_registry_binding():
        raise ValueError("artifact identity successor does not bind proposal-9")
    if tuple(document["compatibility_dispositions"]) != (
            _COMPATIBILITY_DISPOSITIONS):
        raise ValueError("legacy N identity disposition changed")
    if tuple(document["open_requirements"]) != _OPEN_REQUIREMENTS:
        raise ValueError("artifact identity release blockers changed")
    additional = document["additional_entries"]
    if additional != sorted(additional, key=_profile_sort_key):
        raise ValueError("artifact identity entries are not canonically ordered")
    ROOT.validate_registry({
        "schema": ROOT.SCHEMA,
        "registry_version": "autotqft-identity-domains@atlas-artifact-effective-1",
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
        raise ValueError("artifact identity registry is not UTF-8") from exc
    validate_registry(document, require_released=require_released)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError(
            "artifact identity registry differs from its bound digest")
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
        raise ValueError("in-memory artifact identity registry digest changed")
    key = ROOT.profile_key(
        object_kind, identity_profile, equivalence_ruleset, canonicalizer)
    matches = [row for row in effective_entries(registry)
               if _profile_sort_key(row) == key]
    if len(matches) != 1:
        raise ValueError("artifact-layer identity profile does not resolve once")
    return _copy_exact(matches[0])


def mint_registered_identity(
        registry, profile, payload, *,
        expected_registry_semantic_sha256=None):
    entry = resolve_profile(
        registry, **profile,
        expected_registry_semantic_sha256=expected_registry_semantic_sha256)
    return CI.mint_identity(entry["domain"], entry["namespace"], payload)


def validate_registered_identity(
        registry, profile, identity, *,
        expected_registry_semantic_sha256=None):
    entry = resolve_profile(
        registry, **profile,
        expected_registry_semantic_sha256=expected_registry_semantic_sha256)
    CI.validate_identity(
        identity, expected_domain=entry["domain"],
        expected_namespace=entry["namespace"])
    if (
            identity["canonicalizer"] != entry["canonicalizer"] or
            identity["digest_algorithm"] != entry["digest_algorithm"]):
        raise ValueError("artifact-layer identity envelope changed")
    return identity


def logical_n_profile():
    return _copy_exact(_LOGICAL_N_PROFILE)
