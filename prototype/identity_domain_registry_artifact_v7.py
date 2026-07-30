"""Proposal-only compatible-unitarity artifact identity successor.

The exact balanced artifact registry remains immutable.  This overlay adds
identities only for canonical scalar metric bytes and for the complete
same-ribbon-child compatible-unitarity proposition.  The logical metric
witness profile and ribbon-child profile already exist in the immutable Atlas
successor identity registry and are reused rather than duplicated.
"""

import hashlib
import json
import os

import jsonschema

import canonical_identity as CI
import identity_domain_registry as ROOT
import identity_domain_registry_artifact_v6 as BASE


SCHEMA = "identity-domain-artifact-successor-registry@v6"
REGISTRY_VERSION = (
    "autotqft-identity-domains@atlas-artifact-candidate-6-compatible-unitary")
AUTHORITY = "identity_resolution_only_no_verdict_no_writer"
PROFILE_SET = (
    "autotqft-stage-i-atlas-artifact-layer-identities@v7-candidate")
BASE_SEMANTIC_SHA256 = BASE.PROPOSAL_REGISTRY_SEMANTIC_SHA256
PROPOSAL_REGISTRY_SEMANTIC_SHA256 = (
    "e80a1cf91690db5133a8d217785c3a26425db0e8d3844c7951bed0107430b93d")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "identity_domain_registry_artifact_v7_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "identity_domain_registry_artifact_v7_candidate.schema.json")

_OPEN_REQUIREMENTS = (
    "complete_compatible_metric_existence_decision",
    "general_matrix_equivalence_v2",
    "independent_compatible_unitary_mathematical_replay",
    "independent_cross_language_registry_replay",
    "item_accounted_legacy_balanced_artifact_disposition",
    "item_accounted_legacy_f_artifact_disposition",
    "item_accounted_legacy_n_artifact_disposition",
    "item_accounted_legacy_pivotal_artifact_disposition",
    "item_accounted_legacy_r_artifact_disposition",
    "released_content_bound_registry_manifest",
    "successor_matrix_compatible_unitary_artifact_profiles",
)

_ADDITIONAL_ENTRIES = (
    {
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": "sha256",
        "domain": (
            "autotqft.atlas.artifact-blob.compatible-unitary-metric@"
            "canonical-scalar-gram-v1"),
        "equivalence_ruleset":
            "exact-canonical-blob-bytes-and-encoding-equality@v1",
        "identity_profile":
            "compatible-unitary-metric-physical-blob-body@v1",
        "namespace": "PB",
        "object_kind": "atlas_physical_artifact_blob",
        "value_language": "autotqft-exact-json-values@v1",
    },
    {
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": "sha256",
        "domain": (
            "autotqft.atlas.validity-proposition.compatible-unitary@"
            "same-exact-ribbon-child-scalar-v1"),
        "equivalence_ruleset": (
            "exact-balanced-parent-metric-ribbon-child-theorem-proof-body-"
            "equality@v1"),
        "identity_profile": (
            "compatible-unitary-ribbon-category-validity-proposition-body@v1"),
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
            raise ValueError(
                "validated balanced identity registry digest changed")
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
        "open_requirements": list(_OPEN_REQUIREMENTS),
    }


def validate_registry(
        document, *, require_released=False, base_document=None):
    schema = _load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if require_released:
        raise ValueError(
            "compatible-unitarity identity successor has no released authority")
    base = _load_base(base_document)
    if document != expected_document(base_document=base):
        raise ValueError(
            "compatible-unitarity identity successor differs from fixed "
            "semantics")
    if document["additional_entries"] != sorted(
            document["additional_entries"], key=_profile_sort_key):
        raise ValueError(
            "fixed compatible-unitarity identity entries are not ordered")
    ROOT.validate_registry({
        "schema": ROOT.SCHEMA,
        "registry_version": (
            "autotqft-identity-domains@atlas-artifact-effective-6-"
            "compatible-unitary"),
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
        require_released=False, base_document=None):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError(
            "compatible-unitarity identity registry is not UTF-8") from exc
    validate_registry(
        document, require_released=require_released,
        base_document=base_document)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError(
            "compatible-unitarity identity registry differs from its bound "
            "digest")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return hashlib.sha256(CI.canonical_bytes(document)).hexdigest()


def resolve_profiles(
        registry, profiles, *, expected_registry_semantic_sha256=None):
    rows = effective_entries(registry)
    digest = hashlib.sha256(CI.canonical_bytes(registry)).hexdigest()
    if (
            expected_registry_semantic_sha256 is not None and
            digest != expected_registry_semantic_sha256):
        raise ValueError(
            "in-memory compatible-unitarity identity registry digest changed")
    by_key = {_profile_sort_key(row): row for row in rows}
    resolved = {}
    for profile in profiles:
        key = ROOT.profile_key(
            profile["object_kind"], profile["identity_profile"],
            profile["equivalence_ruleset"],
            profile.get("canonicalizer", CI.CANONICALIZER))
        if key not in by_key:
            raise ValueError(
                "compatible-unitarity artifact identity profile does not "
                "resolve once")
        resolved[profile["identity_profile"]] = _copy_exact(by_key[key])
    if len(resolved) != len(profiles):
        raise ValueError(
            "compatible-unitarity artifact identity profile request repeats")
    return resolved
