"""Proposal-only scalar compatible-unitarity artifact/subject successor.

This overlay binds one complete scalar Gram witness to one exact existing
ribbon child.  It does not mint a new categorical subject, search over all
metrics, decide general unitarizability, handle matrix child equivalence, or
grant release, admission, writer, or product authority.
"""

import hashlib
import json
import os

import jsonschema

import atlas_subject_artifact_registry as ROOT_CONTRACT
import atlas_subject_artifact_registry_v10 as BASE
import canonical_identity as CI
import identity_domain_registry_artifact_v7 as ARTIFACT_IDENTITIES
import identity_domain_registry_successor as ATLAS_IDENTITIES


SCHEMA = "atlas-subject-artifact-successor-registry@v11-candidate"
REGISTRY_VERSION = (
    "autotqft-atlas-subject-artifacts@proposal-20-candidate-10-"
    "compatible-unitary-scalar")
AUTHORITY = "subject_artifact_contract_only_no_verdict_no_writer"
BASE_SEMANTIC_SHA256 = BASE.PROPOSAL_REGISTRY_SEMANTIC_SHA256
ARTIFACT_IDENTITY_SEMANTIC_SHA256 = (
    ARTIFACT_IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
ATLAS_IDENTITY_SEMANTIC_SHA256 = (
    ATLAS_IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
PROPOSAL_REGISTRY_SEMANTIC_SHA256 = (
    "ebe5c4a776baaf8e03a4a5bbf8ec714e0ba9721deedbcf40f0fe6c3ad281ecd3")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_subject_artifact_registry_v11_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "atlas_subject_artifact_registry_v11_candidate.schema.json")

_OPEN_REQUIREMENTS = (
    "complete_compatible_metric_existence_decision",
    "general_matrix_equivalence_v2",
    "global_braiding_enumeration_and_joint_quotient_completeness_evidence",
    "global_refinement_child_and_metric_witness_census_completeness_evidence",
    "independent_compatible_unitary_mathematical_replay",
    "item_accounted_legacy_balanced_artifact_disposition",
    "item_accounted_legacy_f_artifact_disposition",
    "item_accounted_legacy_n_artifact_disposition",
    "item_accounted_legacy_pivotal_artifact_disposition",
    "item_accounted_legacy_r_artifact_disposition",
    "released_additional_artifact_relation_validator",
    "released_compatible_unitary_theorem_certificate",
    "released_content_bound_compatible_unitary_component",
    "released_manifest_and_runtime_attestation",
)

_BLOB_PROFILE = {
    "object_kind": "atlas_physical_artifact_blob",
    "identity_profile": "compatible-unitary-metric-physical-blob-body@v1",
    "equivalence_ruleset":
        "exact-canonical-blob-bytes-and-encoding-equality@v1",
}
_WITNESS_PROFILE = {
    "object_kind": "atlas_profile_witness_artifact",
    "identity_profile": "complete-positive-dagger-metric-witness-body@v1",
    "equivalence_ruleset": "exact-positive-dagger-metric-witness-equality@v1",
}
_PROPOSITION_PROFILE = {
    "object_kind": "atlas_profile_validity_proposition",
    "identity_profile": (
        "compatible-unitary-ribbon-category-validity-proposition-body@v1"),
    "equivalence_ruleset": (
        "exact-balanced-parent-metric-ribbon-child-theorem-proof-body-"
        "equality@v1"),
}
_RIBBON_PROFILE = {
    "object_kind": "ribbon_refinement_child",
    "identity_profile": "ribbon-refinement-child-key@v2",
    "equivalence_ruleset": (
        "restricted-balanced-and-induced-spherical-child-equivalence@v2"),
}

_SCALAR_WITNESS_PROFILE = {
    "applicability": "multiplicity-free-scalar-presentation",
    "status": "content_bound_candidate_available_not_released",
    "metric_model": "fusion_space_gram@v1",
    "encoding_profile": "dense-all-scalar-fusion-space-gram-values@v1",
    "coordinate_universe": (
        "every-nonzero-fusion-channel-in-bound-r-parent-label-order@v1"),
    "metric_convention": (
        "hermitian-gram-on-hom-c-to-a-tensor-b-source-basis@v1"),
    "gauge_action": "G-prime=U-inverse-dagger-G-U-inverse@v1",
    "conjugation_embedding": "qqbar_standard_complex_conjugation@v1",
    "parent_witness_semantics": (
        "supplied-complete-positive-gram-and-all-f-r-isometries@v1"),
    "same_child_semantics": (
        "galindo-v3-positive-dimension-identifies-exact-unitary-ribbon-child@v1"),
    "negative_semantics": (
        "nonpositive-or-nonreal-exact-ribbon-dimension-is-child-obstruction-"
        "other-candidate-witness-failure-is-unresolved@v1"),
    "metric_existence_search": "not-computed-by-supplied-witness-validator",
    "metric_orbit_quotient": "not-required-for-category-subject-identity",
    "semantic_subject_identity_profile": _RIBBON_PROFILE,
}


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _bound_document(
        module, expected_digest, validated_document, label,
        expected_version=None):
    if validated_document is None:
        document, _raw = module.load_registry(
            expected_semantic_sha256=expected_digest)
    else:
        document = validated_document
    if (
            hashlib.sha256(CI.canonical_bytes(document)).hexdigest() !=
                expected_digest or
            document.get("schema") != module.SCHEMA or
            document.get("registry_version") != (
                module.REGISTRY_VERSION
                if expected_version is None else expected_version)):
        raise ValueError(label + " registry differs from immutable binding")
    return document


def _base_document(validated_document=None):
    return _bound_document(
        BASE, BASE_SEMANTIC_SHA256, validated_document,
        "scalar-balanced base")


def _artifact_identity_document(validated_document=None):
    return _bound_document(
        ARTIFACT_IDENTITIES, ARTIFACT_IDENTITY_SEMANTIC_SHA256,
        validated_document, "compatible-unitarity artifact identity")


def _atlas_identity_document(validated_document=None):
    return _bound_document(
        ATLAS_IDENTITIES, ATLAS_IDENTITY_SEMANTIC_SHA256,
        validated_document, "Atlas subject/witness identity",
        expected_version="autotqft-identity-domains@atlas-proposal-9")


def _binding(document, digest):
    return {
        "schema": document["schema"],
        "registry_version": document["registry_version"],
        "semantic_sha256": digest,
    }


def _root_compatible_binding():
    root, _raw = ROOT_CONTRACT.load_registry(
        expected_semantic_sha256=
            ROOT_CONTRACT.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    matches = [
        row for row in root["artifact_bindings"]
        if row["id"] == "compatible_unitary_metric"]
    if len(matches) != 1:
        raise ValueError(
            "root compatible-unitarity artifact binding does not resolve once")
    return _copy_exact(matches[0])


def _replacement_binding():
    binding = _root_compatible_binding()
    if binding["identity_profile"] != _WITNESS_PROFILE:
        raise ValueError(
            "root compatible-unitarity witness identity profile changed")
    binding.update({
        "physical_blob_identity_profile": _copy_exact(_BLOB_PROFILE),
        "logical_witness_identity_profile": _copy_exact(_WITNESS_PROFILE),
        "validity_proposition_identity_profile":
            _copy_exact(_PROPOSITION_PROFILE),
        "semantic_subject_identity_profile": _copy_exact(_RIBBON_PROFILE),
        "scalar_witness_profile": _copy_exact(_SCALAR_WITNESS_PROFILE),
        "matrix_disposition": (
            "mathematical-checker-retained-content-bound-child-identity-"
            "blocked-by-general-matrix-equivalence-v2"),
        "artifact_subject_binding_profile": (
            "complete-metric-body-and-validity-proposition-bind-one-exact-"
            "existing-ribbon-child@v2"),
        "subject_remint_required": False,
    })
    return binding


def expected_document(
        *, base_document=None, artifact_identity_document=None,
        atlas_identity_document=None):
    base = _base_document(base_document)
    artifact_identities = _artifact_identity_document(
        artifact_identity_document)
    atlas_identities = _atlas_identity_document(atlas_identity_document)
    return {
        "schema": SCHEMA,
        "registry_version": REGISTRY_VERSION,
        "activation": "proposal-only",
        "authority": AUTHORITY,
        "product_authority": False,
        "base_registry": _binding(base, BASE_SEMANTIC_SHA256),
        "artifact_identity_domain_registry": _binding(
            artifact_identities, ARTIFACT_IDENTITY_SEMANTIC_SHA256),
        "atlas_identity_domain_registry": _binding(
            atlas_identities, ATLAS_IDENTITY_SEMANTIC_SHA256),
        "replacement_bindings": [_replacement_binding()],
        "open_requirements": list(_OPEN_REQUIREMENTS),
    }


def _profile_key(profile):
    return (
        profile["object_kind"], profile["identity_profile"],
        profile["equivalence_ruleset"])


def validate_registry(
        document, *, require_released=False, base_document=None,
        artifact_identity_document=None, atlas_identity_document=None):
    schema = _load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if require_released:
        raise ValueError(
            "compatible-unitarity subject successor has no released authority")
    base = _base_document(base_document)
    artifact_identities = _artifact_identity_document(
        artifact_identity_document)
    atlas_identities = _atlas_identity_document(atlas_identity_document)
    expected = expected_document(
        base_document=base,
        artifact_identity_document=artifact_identities,
        atlas_identity_document=atlas_identities)
    if document != expected:
        raise ValueError(
            "compatible-unitarity subject successor differs from fixed "
            "semantics")

    artifact_profiles = {
        _profile_key(row)
        for row in ARTIFACT_IDENTITIES._effective_entries_without_validation(
            artifact_identities)}
    for profile in (_BLOB_PROFILE, _PROPOSITION_PROFILE):
        if _profile_key(profile) not in artifact_profiles:
            raise ValueError(
                "compatible-unitarity artifact identity is not registered")
    atlas_profiles = {
        _profile_key(row) for row in atlas_identities["additional_entries"]}
    for profile in (_WITNESS_PROFILE, _RIBBON_PROFILE):
        if _profile_key(profile) not in atlas_profiles:
            raise ValueError(
                "compatible-unitarity witness/subject identity is not "
                "registered")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False, base_document=None,
        artifact_identity_document=None, atlas_identity_document=None):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError(
            "compatible-unitarity subject registry is not UTF-8") from exc
    validate_registry(
        document, require_released=require_released,
        base_document=base_document,
        artifact_identity_document=artifact_identity_document,
        atlas_identity_document=atlas_identity_document)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError(
            "compatible-unitarity subject registry differs from bound digest")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return hashlib.sha256(CI.canonical_bytes(document)).hexdigest()


def compatible_unitary_binding(document=None):
    if document is None:
        document, _raw = load_registry(
            expected_semantic_sha256=PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    else:
        validate_registry(document)
    return _copy_exact(document["replacement_bindings"][0])
