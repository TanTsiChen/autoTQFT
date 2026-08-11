"""Proposal-only assurance-qualification identity overlay.

The v17 scalar/A1 release-basis registry remains unchanged.  This additive
overlay registers only the evidence-bearing pair- and partition-qualification
records required by ADR 0042.  It does not alter mathematical identity,
membership, pair, scope, or partition domains and grants no release authority.
"""

import hashlib
import json
import os
from functools import lru_cache

import jsonschema

import canonical_identity as CI
import identity_domain_registry as ROOT
import identity_domain_registry_artifact_v17 as BASE


SCHEMA = "identity-domain-artifact-successor-registry@v17"
REGISTRY_VERSION = (
    "autotqft-identity-domains@atlas-artifact-candidate-17-"
    "assurance-qualified-pair-partition")
AUTHORITY = "identity_resolution_only_no_verdict_no_writer"
PROFILE_SET = (
    "autotqft-stage-i-assurance-qualified-pair-partition-identities@"
    "v18-candidate")
BASE_SEMANTIC_SHA256 = BASE.PROPOSAL_REGISTRY_SEMANTIC_SHA256
PROPOSAL_REGISTRY_SEMANTIC_SHA256 = (
    "4acec59ca3b33c22dbb394c59fdf0e9db909625841e9eed3c49bb5ad21575d70")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "identity_domain_registry_artifact_v18_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "identity_domain_registry_artifact_v18_candidate.schema.json")

_OPEN_REQUIREMENTS = tuple(sorted(set(BASE._OPEN_REQUIREMENTS) | {
    "fresh_released_assurance_for_pair_partition_qualification",
    "immutable_assurance_qualification_identity_activation",
}))

_ADDITIONAL_ENTRIES = tuple(sorted((
    {
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": "sha256",
        "domain": (
            "autotqft.category.release-pair-assurance-qualification@"
            "candidate-v1"),
        "equivalence_ruleset": (
            "exact-pair-membership-assurance-support-body-equality@v1"),
        "identity_profile": (
            "scientific-category-release-pair-assurance-qualification-"
            "body@v1"),
        "namespace": "RPQ",
        "object_kind": (
            "scientific_category_release_pair_assurance_qualification"),
        "value_language": "autotqft-exact-json-values@v1",
    },
    {
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": "sha256",
        "domain": (
            "autotqft.category.release-partition-assurance-qualification@"
            "candidate-v1"),
        "equivalence_ruleset": (
            "exact-partition-membership-pair-support-body-equality@v1"),
        "identity_profile": (
            "scientific-category-release-partition-assurance-"
            "qualification-body@v1"),
        "namespace": "RSQ",
        "object_kind": (
            "scientific_category_release_partition_assurance_qualification"),
        "value_language": "autotqft-exact-json-values@v1",
    },
), key=lambda row: ROOT.profile_key(
    row["object_kind"], row["identity_profile"],
    row["equivalence_ruleset"], row["canonicalizer"])))


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


@lru_cache(maxsize=1)
def _validated_default_base():
    document, _raw = BASE.load_registry(
        expected_semantic_sha256=BASE_SEMANTIC_SHA256)
    return _copy_exact(document)


def _load_base(validated_document=None):
    validated = _validated_default_base()
    if validated_document is not None:
        digest = hashlib.sha256(
            CI.canonical_bytes(validated_document)).hexdigest()
        if digest != BASE_SEMANTIC_SHA256 or validated_document != validated:
            raise ValueError("assurance-qualification identity base changed")
        return validated_document
    return validated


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


@lru_cache(maxsize=1)
def _validated_base_entries():
    base = _validated_default_base()
    rows = BASE._effective_entries_without_validation(
        base, base_document=BASE._load_base())
    return tuple(_copy_exact(row) for row in rows)


def _effective_entries_without_validation(document, *, base_document=None):
    _load_base(base_document)
    rows = [
        _copy_exact(row)
        for row in _validated_base_entries() +
        tuple(document["additional_entries"])
    ]
    rows.sort(key=_profile_sort_key)
    return rows


def expected_document(*, base_document=None):
    return {
        "schema": SCHEMA,
        "registry_version": REGISTRY_VERSION,
        "activation": "release-candidate",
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
            "assurance-qualification identities have no released authority")
    base = _load_base(base_document)
    if document != expected_document(base_document=base):
        raise ValueError(
            "assurance-qualification identity overlay differs from semantics")
    if document["additional_entries"] != sorted(
            document["additional_entries"], key=_profile_sort_key):
        raise ValueError(
            "assurance-qualification identity entries are not ordered")
    ROOT.validate_registry({
        "schema": ROOT.SCHEMA,
        "registry_version": (
            "autotqft-identity-domains@atlas-artifact-effective-18-"
            "assurance-qualified-pair-partition"),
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
            "assurance-qualification identity registry is not UTF-8") \
            from exc
    validate_registry(
        document, require_released=require_released,
        base_document=base_document)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if (expected_semantic_sha256 is not None and
            digest != expected_semantic_sha256):
        raise ValueError(
            "assurance-qualification identity registry differs from binding")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return hashlib.sha256(CI.canonical_bytes(document)).hexdigest()


def resolve_profiles(
        registry, profiles, *, expected_registry_semantic_sha256=None):
    rows = effective_entries(registry)
    digest = hashlib.sha256(CI.canonical_bytes(registry)).hexdigest()
    if (expected_registry_semantic_sha256 is not None and
            digest != expected_registry_semantic_sha256):
        raise ValueError(
            "in-memory assurance-qualification registry changed")
    by_key = {_profile_sort_key(row): row for row in rows}
    resolved = {}
    for profile in profiles:
        key = ROOT.profile_key(
            profile["object_kind"], profile["identity_profile"],
            profile["equivalence_ruleset"],
            profile.get("canonicalizer", CI.CANONICALIZER))
        if key not in by_key:
            raise ValueError(
                "assurance-qualification identity profile does not resolve")
        resolved[key] = _copy_exact(by_key[key])
    if len(resolved) != len(profiles):
        raise ValueError(
            "assurance-qualification identity profile request repeats")
    return resolved
