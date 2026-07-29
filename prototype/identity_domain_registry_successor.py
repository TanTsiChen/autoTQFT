"""Proposal-only successor identity authority for the Stage-I Atlas.

The accepted ADR 0023 registry is immutable because existing proposal
artifacts bind its exact bytes.  This module therefore validates a
content-bound overlay and resolves the union of that immutable base with new
Atlas profiles.  It is the only proposal surface allowed to choose domains
and namespaces for those new profiles.  It has no release or product writer
authority.
"""

import hashlib
import json
import os

import jsonschema

import canonical_identity as CI
import identity_domain_registry as BASE


SCHEMA = "identity-domain-successor-registry@v1"
AUTHORITY = "identity_resolution_only_no_verdict_no_writer"
PROFILE_SET = "autotqft-stage-i-atlas-identity-surfaces@v1"
BASE_REGISTRY_SHA256 = (
    "59630fd7729056299c6cf48e0031178b"
    "5c5a1212344720b841e708db63d67439")
PROPOSAL_REGISTRY_SEMANTIC_SHA256 = (
    "4c6fe01eb1d875afbd168a8e93fa0b6461017f07148d7622ecaddbdea242a9b3")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "identity_domain_registry_successor_proposal.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "identity_domain_registry_successor_v1_proposal.schema.json")

_OPEN_REQUIREMENTS = (
    "complete_mc4_identity_profile_inventory",
    "independent_cross_language_registry_replay",
    "released_content_bound_registry_manifest",
    "released_subject_and_artifact_binding_registry",
)


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _load_base():
    return BASE.load_registry(
        BASE.proposal_registry_path(),
        expected_sha256=BASE_REGISTRY_SHA256,
        require_released=False)


def base_registry_binding():
    registry = _load_base()
    return {
        "schema": registry["schema"],
        "registry_version": registry["registry_version"],
        "file_sha256": BASE_REGISTRY_SHA256,
    }


def _profile_sort_key(entry):
    return BASE.profile_key(
        entry["object_kind"],
        entry["identity_profile"],
        entry["equivalence_ruleset"],
        entry["canonicalizer"])


def effective_entries(document):
    """Return the exact base-plus-successor profile set in canonical order."""
    validate_registry(document)
    base = _load_base()
    rows = [
        CI.loads_exact_json(CI.canonical_json(row))
        for row in base["entries"] + document["additional_entries"]
    ]
    rows.sort(key=_profile_sort_key)
    return rows


def validate_registry(document, *, require_released=False):
    schema = _load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if (
            document["schema"] != SCHEMA or
            document["activation"] != "proposal-only" or
            document["authority"] != AUTHORITY or
            document["profile_set"] != PROFILE_SET or
            document["product_authority"] is not False):
        raise ValueError("unsupported successor identity authority")
    if require_released:
        raise ValueError("proposal successor registry has no product authority")
    if document["base_registry"] != base_registry_binding():
        raise ValueError("successor registry does not bind the immutable base")
    if tuple(document["open_requirements"]) != _OPEN_REQUIREMENTS:
        raise ValueError("successor identity release blockers changed")

    additional = document["additional_entries"]
    if additional != sorted(additional, key=_profile_sort_key):
        raise ValueError("successor identity entries are not canonically ordered")

    base = _load_base()
    combined = [
        CI.loads_exact_json(CI.canonical_json(row))
        for row in base["entries"] + additional
    ]
    combined.sort(key=_profile_sort_key)
    # Reuse the accepted ADR 0023 entry validator and its complete
    # profile-key/domain uniqueness checks over the effective union.
    BASE.validate_registry({
        "schema": BASE.SCHEMA,
        "registry_version": "autotqft-identity-domains@atlas-effective-1",
        "activation": "proposal-only",
        "file_encoding": BASE.FILE_ENCODING,
        "profile_set": BASE.PROFILE_SET,
        "entries": combined,
    })
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError(
            "successor identity registry is not valid UTF-8") from exc
    validate_registry(document, require_released=require_released)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError(
            "successor identity registry semantics differ from the bound digest")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return hashlib.sha256(CI.canonical_bytes(document)).hexdigest()


def resolve_profile(
        registry, *, object_kind, identity_profile, equivalence_ruleset,
        canonicalizer=CI.CANONICALIZER,
        expected_registry_semantic_sha256=None):
    validate_registry(registry)
    if (
            expected_registry_semantic_sha256 is not None and
            hashlib.sha256(CI.canonical_bytes(registry)).hexdigest() !=
                expected_registry_semantic_sha256):
        raise ValueError(
            "in-memory successor registry differs from the bound digest")
    key = BASE.profile_key(
        object_kind, identity_profile, equivalence_ruleset, canonicalizer)
    matches = [
        row for row in effective_entries(registry)
        if _profile_sort_key(row) == key
    ]
    if len(matches) != 1:
        raise ValueError(
            "successor scientific identity profile does not resolve exactly once")
    return CI.loads_exact_json(CI.canonical_json(matches[0]))


def mint_registered_identity(
        registry, profile, payload, *,
        expected_registry_semantic_sha256=None):
    entry = resolve_profile(
        registry, **profile,
        expected_registry_semantic_sha256=
            expected_registry_semantic_sha256)
    return CI.mint_identity(entry["domain"], entry["namespace"], payload)


def validate_registered_identity(
        registry, profile, identity, *,
        expected_registry_semantic_sha256=None):
    entry = resolve_profile(
        registry, **profile,
        expected_registry_semantic_sha256=
            expected_registry_semantic_sha256)
    CI.validate_identity(
        identity,
        expected_domain=entry["domain"],
        expected_namespace=entry["namespace"])
    if (
            identity["canonicalizer"] != entry["canonicalizer"] or
            identity["digest_algorithm"] != entry["digest_algorithm"]):
        raise ValueError(
            "identity envelope differs from its successor profile")
    return identity
