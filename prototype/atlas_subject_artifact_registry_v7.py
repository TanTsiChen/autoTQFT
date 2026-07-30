"""Proposal-only pivotal subject/artifact successor for ADR 0034.

The scalar joint-F/R subject candidate remains immutable.  This successor
defines complete exact pivotal physical/logical/local-validity layers bound to
one exact F presentation.  Local pivotal validity and spherical classification
do not by themselves identify a pivotal or spherical child modulo the exact
fusion-parent stabilizer.
"""

import hashlib
import json
import os

import jsonschema

import atlas_subject_artifact_registry as ORIGINAL
import atlas_subject_artifact_registry_v6 as BASE
import canonical_identity as CI
import identity_domain_registry_artifact_v5 as IDENTITIES


SCHEMA = "atlas-subject-artifact-successor-registry@v7-candidate"
REGISTRY_VERSION = (
    "autotqft-atlas-subject-artifacts@proposal-16-candidate-6-pivotal")
AUTHORITY = "subject_artifact_contract_only_no_verdict_no_writer"
BASE_SEMANTIC_SHA256 = BASE.PROPOSAL_REGISTRY_SEMANTIC_SHA256
IDENTITY_SEMANTIC_SHA256 = IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256
PROPOSAL_REGISTRY_SEMANTIC_SHA256 = (
    "76263886513edd4edf4761466813c13a30fb73a57a86cff4f1bdb365750d2e57")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_subject_artifact_registry_v7_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "atlas_subject_artifact_registry_v7_candidate.schema.json")

_OPEN_REQUIREMENTS = (
    "content_bound_pivotal_parent_stabilizer_equivalence_component",
    "general_matrix_equivalence_v2",
    "global_braiding_enumeration_and_joint_quotient_completeness_evidence",
    "independent_pivotal_mathematical_replay",
    "item_accounted_legacy_f_artifact_disposition",
    "item_accounted_legacy_n_artifact_disposition",
    "item_accounted_legacy_pivotal_artifact_disposition",
    "item_accounted_legacy_r_artifact_disposition",
    "released_manifest_and_runtime_attestation",
    "successor_balanced_and_compatible_unitary_bindings",
)

_BINDING = {
    "id": "pivotal_coordinates",
    "artifact_class": "coordinate",
    "subject_kind": "pivotal_child",
    "data_layers": ["pivotal_j"],
    "parent_artifact_roles": [{
        "role": "f_parent",
        "artifact_profile": "f_coordinates",
        "subject_relation_profile":
            "exact-logical-parent-and-proved-fusion-category-parent@v1",
    }],
    "physical_blob_identity_profile": {
        "object_kind": "atlas_physical_artifact_blob",
        "identity_profile": "pivotal-coordinate-physical-blob-body@v1",
        "equivalence_ruleset":
            "exact-canonical-blob-bytes-and-encoding-equality@v1",
    },
    "logical_presentation_identity_profile": {
        "object_kind": "atlas_logical_coordinate_presentation",
        "identity_profile":
            "complete-pivotal-logical-coordinate-presentation@v1",
        "equivalence_ruleset": (
            "exact-f-parent-bound-ordered-pivotal-presentation-equality@v1"),
    },
    "validity_proposition_identity_profile": {
        "object_kind": "atlas_profile_validity_proposition",
        "identity_profile":
            "pivotal-fusion-category-validity-proposition-body@v1",
        "equivalence_ruleset": (
            "exact-f-parent-bound-pivotal-presentation-validity-proof-body-"
            "equality@v1"),
    },
    "semantic_subject_resolution": [
        {
            "applicability": "multiplicity-free-scalar-presentation",
            "status": (
                "pending_content_bound_pivotal_parent_stabilizer_"
                "equivalence_component"),
            "identity_profile": {
                "object_kind": "categorical_refinement_child",
                "identity_profile": "pivotal-refinement-child-key@v1",
                "equivalence_ruleset":
                    "equivalence@v1-parent-stabilizer@v1",
            },
        },
        {
            "applicability": "genuine-multiplicity-matrix-presentation",
            "status": "unresolved_general_matrix_equivalence_v2",
            "identity_profile": None,
        },
    ],
    "encoding_profiles": ["dense-all-simple-pivotal-scalars@v1"],
    "logical_universe_profile":
        "complete-f-parent-simple-object-pivotal-scalar-function@v1",
    # scientific-ref: Bartlett_pivotal_indicator_and_operator_formula@arxiv_1502_02882v2
    "coordinate_convention":
        "j_X:X-to-X_double_dual-in-parent-duality-convention@v1",
    "gauge_action":
        "vertex-basis-gauge-invariant-simple-scalars-label-relabelled@v1",
    "value_language": "spec@v3-indexed-exact-algebraic-number@v1",
    "coordinate_order": "f-parent-basis-label-order@v1",
    "artifact_subject_binding_profile": (
        "local-pivotal-validity-precedes-parent-stabilizer-equivalence@v1"),
    "validity_profile":
        "complete-exact-matrix-pivotal-operator-and-spherical-trace@v1",
    "classification_semantics": {
        "pivotal": "local_validity_outcome",
        "spherical":
            "separate_exact_trace-equality-classification-on-valid-pivotal@v1",
    },
    "legacy_profile": {
        "object_kind": "atlas_primary_artifact",
        "identity_profile": "complete-pivotal-primary-artifact-body@v1",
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


def _base_document(validated_document=None):
    if validated_document is not None:
        document = validated_document
    else:
        raw = open(BASE.DEFAULT_REGISTRY, "rb").read()
        try:
            document = CI.loads_exact_json(raw.decode("utf-8"))
        except UnicodeDecodeError as exc:
            raise ValueError("scalar joint-F/R base registry is not UTF-8") from exc
    if (
            hashlib.sha256(CI.canonical_bytes(document)).hexdigest() !=
                BASE_SEMANTIC_SHA256 or
            document.get("schema") != BASE.SCHEMA or
            document.get("registry_version") != BASE.REGISTRY_VERSION):
        raise ValueError(
            "scalar joint-F/R base differs from its immutable binding")
    return document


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
    digest = hashlib.sha256(
        CI.canonical_bytes(validated_document)).hexdigest()
    if digest != IDENTITY_SEMANTIC_SHA256:
        raise ValueError("validated pivotal identity registry digest changed")
    return validated_document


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
        raise ValueError(
            "pivotal subject/artifact successor has no released authority")
    base = _base_document(base_document)
    identities = _identity_document(identity_document)
    if document != expected_document(
            base_document=base, identity_document=identities):
        raise ValueError(
            "pivotal subject/artifact successor differs from fixed semantics")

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
            raise ValueError(
                "pivotal successor identity profile is not registered")
    scalar_profile = binding["semantic_subject_resolution"][0][
        "identity_profile"]
    if _profile_key(scalar_profile) not in effective:
        raise ValueError(
            "pivotal semantic-child identity profile is not registered")

    original, _raw = ORIGINAL.load_registry(
        expected_semantic_sha256=ORIGINAL.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    legacy_rows = [
        row for row in original["artifact_bindings"]
        if row["id"] == "pivotal_coordinates"]
    if (
            len(legacy_rows) != 1 or
            legacy_rows[0]["identity_profile"] != binding["legacy_profile"]):
        raise ValueError("legacy pivotal disposition does not match proposal-10")
    disposition = identities["compatibility_dispositions"][0]
    if (
            disposition["legacy_profile"] != dict(
                binding["legacy_profile"], canonicalizer=CI.CANONICALIZER) or
            disposition["successor_profile"] != dict(
                binding["logical_presentation_identity_profile"],
                canonicalizer=CI.CANONICALIZER) or
            disposition["status"] != binding["legacy_status"]):
        raise ValueError("pivotal registry succession/disposition link changed")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False, base_document=None, identity_document=None):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError(
            "pivotal subject/artifact successor is not UTF-8") from exc
    validate_registry(
        document, require_released=require_released,
        base_document=base_document,
        identity_document=identity_document)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError(
            "pivotal subject/artifact successor differs from its bound digest")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return hashlib.sha256(CI.canonical_bytes(document)).hexdigest()


def pivotal_binding(document=None):
    if document is None:
        document, _raw = load_registry(
            expected_semantic_sha256=PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    else:
        validate_registry(document)
    return _copy_exact(document["additional_replacement_bindings"][0])
