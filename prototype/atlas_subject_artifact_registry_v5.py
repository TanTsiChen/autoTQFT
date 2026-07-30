"""Proposal-only exact-R subject/artifact successor for ADR 0034.

The scalar-F subject candidate remains immutable.  This successor defines a
complete exact R physical/logical/local-validity contract bound to one exact
F parent.  Local braided validity is not joint F/R semantic identity; both
the scalar joint quotient and general matrix equivalence remain separate.
"""

import hashlib
import json
import os

import jsonschema

import atlas_subject_artifact_registry as ORIGINAL
import atlas_subject_artifact_registry_v4 as BASE
import canonical_identity as CI
import identity_domain_registry_artifact_v4 as IDENTITIES


SCHEMA = "atlas-subject-artifact-successor-registry@v5-candidate"
REGISTRY_VERSION = (
    "autotqft-atlas-subject-artifacts@proposal-14-candidate-4-r")
AUTHORITY = "subject_artifact_contract_only_no_verdict_no_writer"
BASE_SEMANTIC_SHA256 = BASE.PROPOSAL_REGISTRY_SEMANTIC_SHA256
IDENTITY_SEMANTIC_SHA256 = IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256
PROPOSAL_REGISTRY_SEMANTIC_SHA256 = (
    "7d5daea22d5d353f5dfbf5ed9fc7c00de8c171c65459da8c627f298158663880")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_subject_artifact_registry_v5_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "atlas_subject_artifact_registry_v5_candidate.schema.json")

_OPEN_REQUIREMENTS = (
    "content_bound_joint_fr_equivalence_component",
    "general_matrix_equivalence_v2",
    "independent_r_identity_release_replay",
    "item_accounted_legacy_f_artifact_disposition",
    "item_accounted_legacy_n_artifact_disposition",
    "item_accounted_legacy_r_artifact_disposition",
    "released_manifest_and_runtime_attestation",
    "successor_refinement_bindings",
)

_BINDING = {
    "id": "r_coordinates",
    "artifact_class": "coordinate",
    "subject_kind": "braided_parent",
    "data_layers": ["braiding_r"],
    "parent_artifact_roles": [{
        "role": "f_parent",
        "artifact_profile": "f_coordinates",
        "subject_relation_profile":
            "exact-logical-parent-and-proved-fusion-category-parent@v1",
    }],
    "physical_blob_identity_profile": {
        "object_kind": "atlas_physical_artifact_blob",
        "identity_profile": "r-coordinate-physical-blob-body@v1",
        "equivalence_ruleset":
            "exact-canonical-blob-bytes-and-encoding-equality@v1",
    },
    "logical_presentation_identity_profile": {
        "object_kind": "atlas_logical_coordinate_presentation",
        "identity_profile": "complete-r-logical-coordinate-presentation@v1",
        "equivalence_ruleset":
            "exact-f-parent-bound-ordered-braiding-presentation-equality@v1",
    },
    "validity_proposition_identity_profile": {
        "object_kind": "atlas_profile_validity_proposition",
        "identity_profile":
            "r-braided-fusion-category-validity-proposition-body@v1",
        "equivalence_ruleset": (
            "exact-f-parent-bound-r-presentation-validity-proof-body-"
            "equality@v1"),
    },
    "semantic_subject_resolution": [
        {
            "applicability": "multiplicity-free-scalar-presentation",
            "status": "pending_content_bound_joint_fr_equivalence_component",
            "identity_profile": {
                "object_kind": "categorical_spine",
                "identity_profile": "spine-canonical-key@v3",
                "equivalence_ruleset": "equivalence@v1-joint-fr-gauge@2",
            },
        },
        {
            "applicability": "genuine-multiplicity-matrix-presentation",
            "status": "unresolved_general_matrix_equivalence_v2",
            "identity_profile": None,
        },
    ],
    "encoding_profiles": [
        "complete-nonunit-plus-strict-unit-braiding-reconstruction@v1",
        "dense-all-admissible-braiding-entries@v1",
    ],
    "logical_universe_profile":
        "complete-parent-derived-braiding-matrix-entry-function@v1",
    "indexing_profile": "multiplicity@v2",
    "fusion_space_basis_profile":
        "positive-integer-indices-1-through-N_ab_c@v1",
    "source_basis_profile":
        "Hom(c,a_tensor_b)-positive-index-order@v1",
    "target_basis_profile":
        "Hom(c,b_tensor_a)-positive-index-order@v1",
    "braiding_direction":
        "c_ab:a_tensor_b-to-b_tensor_a-source-row-target-column@v1",
    "unit_reconstruction": "strict-skeletal-unit-braiding-identity@v1",
    "gauge_action": "R_target=U_ab*R_source*inverse(U_ba)@v1",
    "value_language": "spec@v3-indexed-exact-algebraic-number@v1",
    "coordinate_order": "a-b-c-source-row-target-column@v1",
    "artifact_subject_binding_profile":
        "local-braided-validity-precedes-claim-required-joint-equivalence@v1",
    "validity_profile":
        "ordinary-plus-separately-implemented-exact-matrix-hexagons@v1",
    "legacy_profile": {
        "object_kind": "atlas_primary_artifact",
        "identity_profile": "complete-r-primary-artifact-body@v1",
        "equivalence_ruleset": "exact-presentation-and-closure-equality@v1",
    },
    "legacy_status":
        "compatibility_only_pending_item_accounted_migration",
}


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _bound_document(module, digest, validated_document, label):
    if validated_document is not None:
        document = validated_document
    else:
        raw = open(module.DEFAULT_REGISTRY, "rb").read()
        try:
            document = CI.loads_exact_json(raw.decode("utf-8"))
        except UnicodeDecodeError as exc:
            raise ValueError(label + " registry is not UTF-8") from exc
    if (
            hashlib.sha256(CI.canonical_bytes(document)).hexdigest() != digest or
            document.get("schema") != module.SCHEMA or
            document.get("registry_version") != module.REGISTRY_VERSION):
        raise ValueError(label + " registry differs from its immutable binding")
    return document


def _base_document(validated_document=None):
    return _bound_document(
        BASE, BASE_SEMANTIC_SHA256, validated_document, "scalar-F base")


def _base_binding(validated_document=None):
    document = _base_document(validated_document)
    return {
        "schema": document["schema"],
        "registry_version": document["registry_version"],
        "semantic_sha256": BASE_SEMANTIC_SHA256,
    }


def _identity_document(validated_document=None):
    if validated_document is None:
        document, _raw = IDENTITIES.load_registry(
            expected_semantic_sha256=IDENTITY_SEMANTIC_SHA256)
        return document
    return _bound_document(
        IDENTITIES, IDENTITY_SEMANTIC_SHA256, validated_document,
        "R identity")


def _identity_binding(validated_document=None):
    document = _identity_document(validated_document)
    return {
        "schema": document["schema"],
        "registry_version": document["registry_version"],
        "semantic_sha256": IDENTITY_SEMANTIC_SHA256,
    }


def expected_document(*, base_document=None, identity_document=None):
    return {
        "schema": SCHEMA,
        "registry_version": REGISTRY_VERSION,
        "activation": "proposal-only",
        "authority": AUTHORITY,
        "product_authority": False,
        "base_registry": _base_binding(base_document),
        "identity_domain_registry": _identity_binding(identity_document),
        "additional_replacement_bindings": [_copy_exact(_BINDING)],
        "open_requirements": list(_OPEN_REQUIREMENTS),
    }


def _profile_key(profile):
    return (
        profile["object_kind"], profile["identity_profile"],
        profile["equivalence_ruleset"])


def validate_registry(
        document, *, require_released=False, base_document=None,
        identity_document=None):
    schema = _load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if require_released:
        raise ValueError("R subject/artifact successor has no released authority")
    base = _base_document(base_document)
    identities = _identity_document(identity_document)
    if document != expected_document(
            base_document=base, identity_document=identities):
        raise ValueError("R subject/artifact successor differs from fixed semantics")

    effective = {
        (row["object_kind"], row["identity_profile"],
         row["equivalence_ruleset"])
        for row in IDENTITIES._effective_entries_without_validation(identities)
    }
    binding = document["additional_replacement_bindings"][0]
    for field in (
            "physical_blob_identity_profile",
            "logical_presentation_identity_profile",
            "validity_proposition_identity_profile"):
        if _profile_key(binding[field]) not in effective:
            raise ValueError("R successor identity profile is not registered")

    original, _raw = ORIGINAL.load_registry(
        expected_semantic_sha256=ORIGINAL.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    legacy_rows = [
        row for row in original["artifact_bindings"]
        if row["id"] == "r_coordinates"]
    if (
            len(legacy_rows) != 1 or
            legacy_rows[0]["identity_profile"] != binding["legacy_profile"]):
        raise ValueError("legacy R disposition does not match proposal-10")
    disposition = identities["compatibility_dispositions"][0]
    if (
            disposition["legacy_profile"] != dict(
                binding["legacy_profile"], canonicalizer=CI.CANONICALIZER) or
            disposition["successor_profile"] != dict(
                binding["logical_presentation_identity_profile"],
                canonicalizer=CI.CANONICALIZER) or
            disposition["status"] != binding["legacy_status"]):
        raise ValueError("R registry succession/disposition link changed")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False, base_document=None, identity_document=None):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("R subject/artifact successor is not UTF-8") from exc
    validate_registry(
        document, require_released=require_released,
        base_document=base_document, identity_document=identity_document)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError("R subject/artifact successor differs from bound digest")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return hashlib.sha256(CI.canonical_bytes(document)).hexdigest()


def r_binding(document=None):
    if document is None:
        document, _raw = load_registry(
            expected_semantic_sha256=PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    else:
        validate_registry(document)
    return _copy_exact(document["additional_replacement_bindings"][0])
