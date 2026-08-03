"""ADR 0037 release-candidate identity overlay.

The compatible-unitarity artifact registry remains immutable. This overlay
adds identities for the closed canonicalization evidence package, N validity
without a semantic subject, the exact canonicalization proposition, and the
stronger pullback plus complete ``Aut(N)`` context. It does not change the
existing based-ring subject identity or grant verdict, admission, writer, or
product authority.
"""

import hashlib
import json
import os

import jsonschema

import canonical_identity as CI
import identity_domain_registry as ROOT
import identity_domain_registry_artifact_v7 as BASE


SCHEMA = "identity-domain-artifact-successor-registry@v7"
REGISTRY_VERSION = (
    "autotqft-identity-domains@atlas-artifact-candidate-7-"
    "based-ring-canonical-evidence")
AUTHORITY = "identity_resolution_only_no_verdict_no_writer"
PROFILE_SET = (
    "autotqft-stage-i-atlas-artifact-layer-identities@v8-candidate")
BASE_SEMANTIC_SHA256 = BASE.PROPOSAL_REGISTRY_SEMANTIC_SHA256
PROPOSAL_REGISTRY_SEMANTIC_SHA256 = (
    "82b7eb25cfa517c79f6fe3add33abdae8c29b4f295eddd2899ad60e3a597fcd7")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "identity_domain_registry_artifact_v8_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "identity_domain_registry_artifact_v8_candidate.schema.json")

_OPEN_REQUIREMENTS = tuple(sorted(set(BASE._OPEN_REQUIREMENTS) | {
    "based_ring_canonical_claim_contract_adapter",
    "component_bound_assurance_level_3_replay",
    "guarded_writer_admission",
    "human_immutable_rule_release_review",
    "released_package_locator_and_component_overlay",
}))

_ADDITIONAL_ENTRIES = (
    {
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": "sha256",
        "domain": (
            "autotqft.atlas.canonicalization-proposition.based-ring@"
            "unit-duality-layout-lexmin-v1"),
        "equivalence_ruleset": (
            "exact-logical-n-canonical-payload-route-evidence-body-"
            "equality@v1"),
        "identity_profile": (
            "based-ring-canonical-identity-proposition-body@v1"),
        "namespace": "CP",
        "object_kind": "atlas_canonicalization_proposition",
        "value_language": "autotqft-exact-json-values@v1",
    },
    {
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": "sha256",
        "domain": (
            "autotqft.atlas.equivalence-context.based-ring@"
            "legacy-pullback-complete-aut-v1"),
        "equivalence_ruleset": (
            "exact-canonical-pullback-and-complete-automorphism-action-body-"
            "equality@v1"),
        "identity_profile": "based-ring-equivalence-context-body@v1",
        "namespace": "EC",
        "object_kind": "atlas_equivalence_context",
        "value_language": "autotqft-exact-json-values@v1",
    },
    {
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": "sha256",
        "domain": (
            "autotqft.evidence-package.based-ring-canonicalization@"
            "candidate-v1"),
        "equivalence_ruleset": (
            "exact-role-closed-content-addressed-package-body-equality@v1"),
        "identity_profile": (
            "based-ring-canonicalization-evidence-package-body@v1"),
        "namespace": "EP",
        "object_kind": "atlas_evidence_package_manifest",
        "value_language": "autotqft-exact-json-values@v1",
    },
    {
        "canonicalizer": CI.CANONICALIZER,
        "digest_algorithm": "sha256",
        "domain": (
            "autotqft.atlas.validity-proposition.n@"
            "based-ring-v2-no-subject"),
        "equivalence_ruleset": (
            "exact-n-presentation-validity-replay-body-equality@v2"),
        "identity_profile": "n-based-ring-validity-proposition-body@v2",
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
                "validated compatible-unitarity identity registry changed")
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
            "based-ring canonical identity overlay has no released authority")
    base = _load_base(base_document)
    if document != expected_document(base_document=base):
        raise ValueError(
            "based-ring canonical identity overlay differs from fixed "
            "semantics")
    if document["additional_entries"] != sorted(
            document["additional_entries"], key=_profile_sort_key):
        raise ValueError(
            "based-ring canonical identity entries are not ordered")
    ROOT.validate_registry({
        "schema": ROOT.SCHEMA,
        "registry_version": (
            "autotqft-identity-domains@atlas-artifact-effective-7-"
            "based-ring-canonical-evidence"),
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
            "based-ring canonical identity registry is not UTF-8") from exc
    validate_registry(
        document, require_released=require_released,
        base_document=base_document)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError(
            "based-ring canonical identity registry differs from its bound "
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
            "in-memory based-ring canonical identity registry changed")
    by_key = {_profile_sort_key(row): row for row in rows}
    resolved = {}
    for profile in profiles:
        key = ROOT.profile_key(
            profile["object_kind"], profile["identity_profile"],
            profile["equivalence_ruleset"],
            profile.get("canonicalizer", CI.CANONICALIZER))
        if key not in by_key:
            raise ValueError(
                "based-ring canonical identity profile does not resolve once")
        resolved[profile["identity_profile"]] = _copy_exact(by_key[key])
    if len(resolved) != len(profiles):
        raise ValueError(
            "based-ring canonical identity profile request repeats")
    return resolved
