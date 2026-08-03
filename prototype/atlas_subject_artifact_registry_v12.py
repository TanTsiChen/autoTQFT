"""ADR 0037 release-candidate based-ring support-contract successor.

The earlier subject/artifact registries remain immutable.  This overlay
replaces only the N binding with separated N-validity-v2 and canonicalization
propositions, and adds the stronger equivalence context as a distinct
additional artifact.  The unchanged based-ring subject requires the first two
propositions but never the stronger context.  No function grants a verdict,
claim admission, writer access, migration, or product authority.
"""

import hashlib
import json
import os
from functools import lru_cache

import jsonschema

import atlas_subject_artifact_registry_v2 as N_BASE
import atlas_subject_artifact_registry_v11 as BASE
import canonical_identity as CI
import identity_domain_registry_artifact_v8 as IDENTITIES


SCHEMA = "atlas-subject-artifact-successor-registry@v12-candidate"
REGISTRY_VERSION = (
    "autotqft-atlas-subject-artifacts@proposal-21-candidate-11-"
    "based-ring-canonical-support")
AUTHORITY = "subject_artifact_contract_only_no_verdict_no_writer"
BASE_SEMANTIC_SHA256 = BASE.PROPOSAL_REGISTRY_SEMANTIC_SHA256
N_BASE_SEMANTIC_SHA256 = N_BASE.PROPOSAL_REGISTRY_SEMANTIC_SHA256
IDENTITY_SEMANTIC_SHA256 = IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256
PROPOSAL_REGISTRY_SEMANTIC_SHA256 = (
    "1e2835c504e0aaeee487f3fa8494d30a813665e63d974b0f130690fe8e6ea443")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_subject_artifact_registry_v12_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "atlas_subject_artifact_registry_v12_candidate.schema.json")

_OPEN_REQUIREMENTS = tuple(sorted(set(BASE._OPEN_REQUIREMENTS) | {
    "component_bound_assurance_level_3_replay",
    "content_bound_effective_subject_artifact_contract",
    "guarded_writer_admission",
    "human_immutable_rule_release_review",
    "released_successor_claim_runtime_adapter",
    "source_firewall_and_genesis_regression",
}))

_BLOB_PROFILE = {
    "object_kind": "atlas_physical_artifact_blob",
    "identity_profile": "n-coordinate-physical-blob-body@v1",
    "equivalence_ruleset":
        "exact-canonical-blob-bytes-and-encoding-equality@v1",
}
_LOGICAL_PROFILE = {
    "object_kind": "atlas_logical_coordinate_presentation",
    "identity_profile": "complete-n-logical-coordinate-presentation@v2",
    "equivalence_ruleset":
        "exact-ordered-coordinate-presentation-equality@v2",
}
_N_VALIDITY_PROFILE = {
    "object_kind": "atlas_profile_validity_proposition",
    "identity_profile": "n-based-ring-validity-proposition-body@v2",
    "equivalence_ruleset":
        "exact-n-presentation-validity-replay-body-equality@v2",
}
_CANONICAL_PROFILE = {
    "object_kind": "atlas_canonicalization_proposition",
    "identity_profile":
        "based-ring-canonical-identity-proposition-body@v1",
    "equivalence_ruleset":
        "exact-logical-n-canonical-payload-route-evidence-body-equality@v1",
}
_SUBJECT_PROFILE = {
    "object_kind": "based_ring",
    "identity_profile": "based-ring-canonical-key@v1",
    "equivalence_ruleset": "unit-duality-layout-lexmin@v1",
}
_CONTEXT_PROFILE = {
    "object_kind": "atlas_equivalence_context",
    "identity_profile": "based-ring-equivalence-context-body@v1",
    "equivalence_ruleset": (
        "exact-canonical-pullback-and-complete-automorphism-action-body-"
        "equality@v1"),
}


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _read_bound_bytes(module, digest, label):
    raw = open(module.DEFAULT_REGISTRY, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError(label + " registry is not UTF-8") from exc
    if hashlib.sha256(CI.canonical_bytes(document)).hexdigest() != digest:
        raise ValueError(label + " registry differs from immutable binding")
    return document


@lru_cache(maxsize=1)
def _validated_default_sources():
    # Complete each predecessor's own validator exactly once.  Later calls
    # still reread and rehash every bound source file, so replacement is
    # detected without recursively reproving identical static schema chains.
    base, _base_raw = BASE.load_registry(
        expected_semantic_sha256=BASE_SEMANTIC_SHA256)
    n_base, _n_raw = N_BASE.load_registry(
        expected_semantic_sha256=N_BASE_SEMANTIC_SHA256)
    identities, _identity_raw = IDENTITIES.load_registry(
        expected_semantic_sha256=IDENTITY_SEMANTIC_SHA256)
    return (
        _copy_exact(base), _copy_exact(n_base), _copy_exact(identities))


def _bound_document(module, digest, supplied, label, default_index):
    if supplied is None:
        validated = _validated_default_sources()[default_index]
        document = _read_bound_bytes(module, digest, label)
        if document != validated:
            raise ValueError(label + " registry changed after validation")
        return document
    document = supplied
    if hashlib.sha256(CI.canonical_bytes(document)).hexdigest() != digest:
        raise ValueError(label + " registry differs from immutable binding")
    module.validate_registry(document)
    return document


def _binding(document, digest):
    return {
        "schema": document["schema"],
        "registry_version": document["registry_version"],
        "semantic_sha256": digest,
    }


def _base_document(supplied=None):
    return _bound_document(
        BASE, BASE_SEMANTIC_SHA256, supplied,
        "compatible-unitarity subject/artifact base", 0)


def _n_base_document(supplied=None):
    return _bound_document(
        N_BASE, N_BASE_SEMANTIC_SHA256, supplied,
        "N subject/artifact base", 1)


def _identity_document(supplied=None):
    return _bound_document(
        IDENTITIES, IDENTITY_SEMANTIC_SHA256, supplied,
        "based-ring canonical identity", 2)


def _n_replacement(n_base):
    # ``n_base`` has already passed its exact registry validator.  Reusing its
    # one immutable replacement row avoids recursively revalidating the full
    # static registry chain while preserving the same checked bytes.
    if len(n_base["replacement_bindings"]) != 1:
        raise ValueError("N predecessor binding is not unique")
    binding = _copy_exact(n_base["replacement_bindings"][0])
    if (
            binding["physical_blob_identity_profile"] != _BLOB_PROFILE or
            binding["logical_presentation_identity_profile"] !=
                _LOGICAL_PROFILE or
            binding["semantic_subject_identity_profile"] !=
                _SUBJECT_PROFILE):
        raise ValueError("immutable N coordinate or subject profile changed")
    binding.update({
        "validity_proposition_identity_profile":
            _copy_exact(_N_VALIDITY_PROFILE),
        "canonicalization_proposition_identity_profile":
            _copy_exact(_CANONICAL_PROFILE),
        "artifact_subject_binding_profile": (
            "matching-positive-n-validity-v2-and-complete-canonicalization-"
            "resolve-unchanged-based-ring@v3"),
        "validity_profile":
            "ordinary-plus-independent-exact-based-ring-no-subject@v2",
        "canonicalization_profile": (
            "unit-duality-layout-lexmin-plus-complete-minimizer-evidence@v1"),
        "subject_resolution_profile": (
            "matching-positive-n-validity-and-canonical-proposition@v1"),
        "equivalence_context_required_for_subject": False,
        "subject_remint_required": True,
    })
    return binding


def _context_binding():
    return {
        "id": "based_ring_equivalence_context",
        "artifact_class": "equivalence_context",
        "subject_kind": "based_ring",
        "data_layers": [
            "legacy_primary_pullback",
            "complete_canonical_automorphism_action",
        ],
        "parent_artifact_roles": [{
            "role": "n_parent",
            "artifact_profile": "n_coordinates",
            "subject_relation_profile": (
                "same-complete-logical-n-and-canonical-subject@v1"),
        }],
        "identity_profile": _copy_exact(_CONTEXT_PROFILE),
        "canonicalization_proposition_identity_profile":
            _copy_exact(_CANONICAL_PROFILE),
        "semantic_subject_identity_profile": _copy_exact(_SUBJECT_PROFILE),
        "artifact_subject_binding_profile": (
            "context-canonical-proposition-and-subject-exact-join@v1"),
        "completeness_profile": (
            "legacy-primary-pullback-plus-complete-canonical-aut-action@v1"),
        "required_consumer_scopes": [
            "based_ring_equivalence_context_for_f_or_fr"],
        "required_for_n_subject": False,
        "context_is_category_identity": False,
        "additional_artifact_only": True,
    }


def _expected_from_validated(base, n_base, identities):
    return {
        "schema": SCHEMA,
        "registry_version": REGISTRY_VERSION,
        "activation": "release-candidate",
        "authority": AUTHORITY,
        "product_authority": False,
        "base_registry": _binding(base, BASE_SEMANTIC_SHA256),
        "n_predecessor_registry": _binding(
            n_base, N_BASE_SEMANTIC_SHA256),
        "identity_domain_registry": _binding(
            identities, IDENTITY_SEMANTIC_SHA256),
        "replacement_bindings": [_n_replacement(n_base)],
        "additional_artifact_bindings": [_context_binding()],
        "open_requirements": list(_OPEN_REQUIREMENTS),
    }


def expected_document(
        *, base_document=None, n_base_document=None,
        identity_document=None):
    base = _base_document(base_document)
    n_base = _n_base_document(n_base_document)
    identities = _identity_document(identity_document)
    return _expected_from_validated(base, n_base, identities)


def _profile_key(profile):
    return (
        profile["object_kind"], profile["identity_profile"],
        profile["equivalence_ruleset"])


@lru_cache(maxsize=1)
def _validated_effective_profile_keys():
    identities = _validated_default_sources()[2]
    return frozenset(
        _profile_key(row)
        for row in IDENTITIES._effective_entries_without_validation(
            identities))


def validate_registry(
        document, *, require_released=False, base_document=None,
        n_base_document=None, identity_document=None):
    schema = _load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if require_released:
        raise ValueError(
            "based-ring support contract has no released authority")
    base = _base_document(base_document)
    n_base = _n_base_document(n_base_document)
    identities = _identity_document(identity_document)
    expected = _expected_from_validated(base, n_base, identities)
    if document != expected:
        raise ValueError(
            "based-ring support contract differs from fixed semantics")

    effective_profiles = _validated_effective_profile_keys()
    for profile in (
            _BLOB_PROFILE, _LOGICAL_PROFILE, _N_VALIDITY_PROFILE,
            _CANONICAL_PROFILE, _SUBJECT_PROFILE, _CONTEXT_PROFILE):
        if _profile_key(profile) not in effective_profiles:
            raise ValueError(
                "based-ring support identity profile is not registered")
    if document["replacement_bindings"][0]["id"] == (
            document["additional_artifact_bindings"][0]["id"]):
        raise ValueError("replacement and additional artifact ids collide")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False, base_document=None, n_base_document=None,
        identity_document=None):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError(
            "based-ring support contract is not UTF-8") from exc
    validate_registry(
        document, require_released=require_released,
        base_document=base_document, n_base_document=n_base_document,
        identity_document=identity_document)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError(
            "based-ring support contract differs from bound digest")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return hashlib.sha256(CI.canonical_bytes(document)).hexdigest()


def n_binding(document=None):
    if document is None:
        document, _raw = load_registry(
            expected_semantic_sha256=PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    else:
        validate_registry(document)
    return _copy_exact(document["replacement_bindings"][0])


def equivalence_context_binding(document=None):
    if document is None:
        document, _raw = load_registry(
            expected_semantic_sha256=PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    else:
        validate_registry(document)
    return _copy_exact(document["additional_artifact_bindings"][0])
