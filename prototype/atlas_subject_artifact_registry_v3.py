"""Validate the ADR 0034 proposal-only F subject/artifact successor.

The N successor remains immutable.  This overlay adds the complete exact F
presentation and local validity contract while keeping semantic identity
resolution separate: scalar equivalence needs a content-bound component and
general matrix ``equivalence@v2`` remains unresolved.
"""

import hashlib
import json
import os

import jsonschema

import atlas_subject_artifact_registry_v2 as BASE
import canonical_identity as CI
import identity_domain_registry_artifact_v3 as IDENTITIES


SCHEMA = "atlas-subject-artifact-successor-registry@v3-candidate"
REGISTRY_VERSION = (
    "autotqft-atlas-subject-artifacts@proposal-12-candidate-2-f")
AUTHORITY = "subject_artifact_contract_only_no_verdict_no_writer"
BASE_SEMANTIC_SHA256 = BASE.PROPOSAL_REGISTRY_SEMANTIC_SHA256
PROPOSAL_REGISTRY_SEMANTIC_SHA256 = (
    "d805dcb7f107fd634a297ceb697e1c9a7a0732291189d61a0c1c0df1ed42febd")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_subject_artifact_registry_v3_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "atlas_subject_artifact_registry_v3_candidate.schema.json")

_OPEN_REQUIREMENTS = (
    "content_bound_component_registry",
    "content_bound_scalar_f_equivalence_component",
    "general_matrix_equivalence_v2",
    "item_accounted_legacy_f_artifact_disposition",
    "item_accounted_legacy_n_artifact_disposition",
    "released_manifest_and_runtime_attestation",
    "successor_r_and_refinement_bindings",
)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _profile(row):
    return {
        "object_kind": row["object_kind"],
        "identity_profile": row["identity_profile"],
        "equivalence_ruleset": row["equivalence_ruleset"],
    }


def _base_binding():
    document, _raw = BASE.load_registry(
        expected_semantic_sha256=BASE_SEMANTIC_SHA256)
    return {
        "schema": document["schema"],
        "registry_version": document["registry_version"],
        "semantic_sha256": BASE_SEMANTIC_SHA256,
    }


def _identity_binding():
    document, _raw = IDENTITIES.load_registry(
        expected_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    return {
        "schema": document["schema"],
        "registry_version": document["registry_version"],
        "semantic_sha256":
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256,
    }


def validate_registry(document, *, require_released=False):
    schema = _load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if (
            document["schema"] != SCHEMA or
            document["registry_version"] != REGISTRY_VERSION or
            document["activation"] != "proposal-only" or
            document["authority"] != AUTHORITY or
            document["product_authority"] is not False):
        raise ValueError("unsupported F subject/artifact successor")
    if require_released:
        raise ValueError("F subject/artifact successor has no released authority")
    if document["base_registry"] != _base_binding():
        raise ValueError("F subject/artifact successor does not bind the N successor")
    if document["identity_domain_registry"] != _identity_binding():
        raise ValueError("F subject/artifact identity binding changed")
    if tuple(document["open_requirements"]) != _OPEN_REQUIREMENTS:
        raise ValueError("F subject/artifact release blockers changed")
    if len(document["additional_replacement_bindings"]) != 1:
        raise ValueError("F replacement binding is not unique")
    binding = document["additional_replacement_bindings"][0]
    expected_binding_fields = {
        "id", "artifact_class", "subject_kind", "data_layers",
        "parent_artifact_roles", "physical_blob_identity_profile",
        "logical_presentation_identity_profile",
        "validity_proposition_identity_profile",
        "semantic_subject_resolution", "encoding_profiles",
        "logical_universe_profile", "indexing_profile",
        "fusion_space_basis_profile", "source_path_order",
        "target_path_order", "associator_direction", "unit_reconstruction",
        "duality_rigidity_convention", "gauge_action", "value_language",
        "coordinate_order", "artifact_subject_binding_profile",
        "validity_profile", "legacy_profile", "legacy_status",
    }
    if set(binding) != expected_binding_fields:
        raise ValueError("F successor binding field set changed")
    exact_fields = {
        "id": "f_coordinates",
        "artifact_class": "coordinate",
        "subject_kind": "fusion_parent",
        "data_layers": ["associator_f"],
        "encoding_profiles": [
            "complete-nonunit-plus-strict-unit-reconstruction@v1",
            "dense-all-admissible-associator-entries@v1"],
        "logical_universe_profile":
            "complete-parent-derived-associator-matrix-entry-function@v1",
        "indexing_profile": "multiplicity@v2",
        "fusion_space_basis_profile":
            "positive-integer-indices-1-through-N_ab_c@v1",
        "source_path_order": "e-label-then-alpha-then-beta@v1",
        "target_path_order": "f-label-then-gamma-then-delta@v1",
        "associator_direction":
            "alpha_abc_d:left-associated-to-right-associated@v1",
        "unit_reconstruction":
            "strict-skeletal-leftmost-unit-precedence-a-b-c@v1",
        "duality_rigidity_convention":
            "simple-unit-pairing-and-nonzero-F-bubble@v1",
        "gauge_action":
            "F_target=U_left*F_source*inverse(U_right)@v1",
        "value_language":
            "spec@v3-indexed-exact-algebraic-number@v1",
        "coordinate_order":
            "a-b-c-d-row-e-alpha-beta-column-f-gamma-delta@v1",
        "artifact_subject_binding_profile":
            "local-validity-precedes-claim-required-equivalence@v1",
        "validity_profile":
            "ordinary-plus-separately-implemented-exact-matrix-fusion-profile@v1",
        "legacy_status":
            "compatibility_only_pending_item_accounted_migration",
    }
    for field, expected in exact_fields.items():
        if binding.get(field) != expected:
            raise ValueError("F successor semantic field changed: " + field)
    if binding.get("parent_artifact_roles") != [{
            "role": "n_parent",
            "artifact_profile": "n_coordinates",
            "subject_relation_profile":
                "exact-logical-parent-and-proved-based-ring-parent@v1",
    }]:
        raise ValueError("F successor N-parent relation changed")
    expected_profiles = {
        "physical_blob_identity_profile": {
            "object_kind": "atlas_physical_artifact_blob",
            "identity_profile": "f-coordinate-physical-blob-body@v1",
            "equivalence_ruleset":
                "exact-canonical-blob-bytes-and-encoding-equality@v1",
        },
        "logical_presentation_identity_profile": {
            "object_kind": "atlas_logical_coordinate_presentation",
            "identity_profile": "complete-f-logical-coordinate-presentation@v1",
            "equivalence_ruleset":
                "exact-parent-bound-ordered-associator-presentation-equality@v1",
        },
        "validity_proposition_identity_profile": {
            "object_kind": "atlas_profile_validity_proposition",
            "identity_profile":
                "f-fusion-category-validity-proposition-body@v1",
            "equivalence_ruleset":
                "exact-parent-bound-f-presentation-validity-proof-body-equality@v1",
        },
    }
    for field, expected in expected_profiles.items():
        if binding.get(field) != expected:
            raise ValueError("F successor identity binding changed: " + field)
    expected_resolution = [
        {
            "applicability": "multiplicity-free-scalar-presentation",
            "status": "pending_content_bound_equivalence_component",
            "identity_profile": {
                "object_kind": "categorical_spine",
                "identity_profile": "spine-canonical-key@v3",
                "equivalence_ruleset": "equivalence@v1",
            },
        },
        {
            "applicability": "genuine-multiplicity-matrix-presentation",
            "status": "unresolved_general_equivalence_v2",
            "identity_profile": None,
        },
    ]
    if binding.get("semantic_subject_resolution") != expected_resolution:
        raise ValueError("F semantic-identity lane separation changed")
    expected_legacy = {
        "object_kind": "atlas_primary_artifact",
        "identity_profile": "complete-f-primary-artifact-body@v1",
        "equivalence_ruleset": "exact-presentation-and-closure-equality@v1",
    }
    if binding.get("legacy_profile") != expected_legacy:
        raise ValueError("legacy F compatibility profile changed")

    identities, _raw = IDENTITIES.load_registry(
        expected_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    effective_profiles = {
        (
            row["object_kind"], row["identity_profile"],
            row["equivalence_ruleset"])
        for row in IDENTITIES.effective_entries(identities)
    }
    for field in (
            "physical_blob_identity_profile",
            "logical_presentation_identity_profile",
            "validity_proposition_identity_profile"):
        profile = _profile(binding[field])
        if (
                profile["object_kind"], profile["identity_profile"],
                profile["equivalence_ruleset"]) not in effective_profiles:
            raise ValueError("F successor identity profile is not registered")
    scalar_profile = expected_resolution[0]["identity_profile"]
    if (
            scalar_profile["object_kind"],
            scalar_profile["identity_profile"],
            scalar_profile["equivalence_ruleset"]) not in effective_profiles:
        raise ValueError("scalar F semantic profile is not registered")

    original, _raw = BASE.BASE.load_registry(
        expected_semantic_sha256=BASE.BASE_SEMANTIC_SHA256)
    legacy_rows = [
        row for row in original["artifact_bindings"]
        if row["id"] == "f_coordinates"]
    if (
            len(legacy_rows) != 1 or
            legacy_rows[0]["identity_profile"] != expected_legacy):
        raise ValueError("legacy F disposition does not match proposal-10")
    disposition = identities["compatibility_dispositions"][0]
    if (
            disposition["legacy_profile"] != dict(
                expected_legacy, canonicalizer=CI.CANONICALIZER) or
            disposition["successor_profile"] != dict(
                binding["logical_presentation_identity_profile"],
                canonicalizer=CI.CANONICALIZER) or
            disposition["status"] != binding["legacy_status"]):
        raise ValueError("F registry succession/disposition link changed")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("F subject/artifact successor is not UTF-8") from exc
    validate_registry(document, require_released=require_released)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError("F subject/artifact successor differs from bound digest")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return hashlib.sha256(CI.canonical_bytes(document)).hexdigest()


def f_binding(document=None):
    if document is None:
        document, _raw = load_registry(
            expected_semantic_sha256=PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    else:
        validate_registry(document)
    return _copy_exact(document["additional_replacement_bindings"][0])
