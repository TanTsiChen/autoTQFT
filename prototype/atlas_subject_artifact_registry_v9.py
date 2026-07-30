"""Proposal-only balanced subject/artifact successor for ADR 0034.

The scalar-pivotal subject candidate remains immutable.  This successor
defines complete exact balanced physical/logical/local-validity layers bound
to one exact R presentation.  The local proposition derives and replays its
pivotal presentation, but it does not by itself identify either child modulo
the applicable exact parent stabilizer.
"""

import hashlib
import json
import os

import jsonschema

import atlas_subject_artifact_registry as ORIGINAL
import atlas_subject_artifact_registry_v8 as BASE
import canonical_identity as CI
import identity_domain_registry_artifact_v6 as IDENTITIES


SCHEMA = "atlas-subject-artifact-successor-registry@v9-candidate"
REGISTRY_VERSION = (
    "autotqft-atlas-subject-artifacts@proposal-18-candidate-8-balanced")
AUTHORITY = "subject_artifact_contract_only_no_verdict_no_writer"
BASE_SEMANTIC_SHA256 = BASE.PROPOSAL_REGISTRY_SEMANTIC_SHA256
IDENTITY_SEMANTIC_SHA256 = IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256
PROPOSAL_REGISTRY_SEMANTIC_SHA256 = (
    "80c347d0cd9a8165ec2faeeb894a19a4ae1f0985bcce931c4c1bea476be91df9")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_subject_artifact_registry_v9_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "atlas_subject_artifact_registry_v9_candidate.schema.json")

_OPEN_REQUIREMENTS = (
    "content_bound_balanced_and_induced_pivotal_subject_component",
    "general_matrix_equivalence_v2",
    "global_braiding_enumeration_and_joint_quotient_completeness_evidence",
    "global_refinement_child_enumeration_and_quotient_completeness_evidence",
    "independent_balanced_mathematical_replay",
    "independent_balanced_parent_stabilizer_identity_replay",
    "item_accounted_legacy_balanced_artifact_disposition",
    "item_accounted_legacy_f_artifact_disposition",
    "item_accounted_legacy_n_artifact_disposition",
    "item_accounted_legacy_pivotal_artifact_disposition",
    "item_accounted_legacy_r_artifact_disposition",
    "released_content_bound_balanced_parent_stabilizer_component",
    "released_manifest_and_runtime_attestation",
    "successor_compatible_unitary_bindings",
)

# scientific-ref: EGNO_Drinfeld_isomorphism@tensor_categories_2015_eq_8_30
# scientific-ref: Bartlett_pivotal_indicator_and_operator_formula@arxiv_1502_02882v2
_BINDING = {
    "id": "balanced_coordinates",
    "artifact_class": "coordinate",
    "subject_kind": "balanced_child",
    "data_layers": ["twist_theta"],
    "parent_artifact_roles": [
        {
            "role": "r_parent",
            "artifact_profile": "r_coordinates",
            "subject_relation_profile":
                "exact-logical-parent-and-proved-braided-category-parent@v1",
        },
        {
            "role": "induced_pivotal",
            "artifact_profile": "pivotal_coordinates",
            "subject_relation_profile": (
                "verifier-derived-drinfeld-pivotal-of-exact-balanced-"
                "presentation@v1"),
        },
    ],
    "physical_blob_identity_profile": {
        "object_kind": "atlas_physical_artifact_blob",
        "identity_profile": "balanced-coordinate-physical-blob-body@v1",
        "equivalence_ruleset":
            "exact-canonical-blob-bytes-and-encoding-equality@v1",
    },
    "logical_presentation_identity_profile": {
        "object_kind": "atlas_logical_coordinate_presentation",
        "identity_profile":
            "complete-balanced-logical-coordinate-presentation@v1",
        "equivalence_ruleset": (
            "exact-r-parent-bound-ordered-twist-presentation-equality@v1"),
    },
    "validity_proposition_identity_profile": {
        "object_kind": "atlas_profile_validity_proposition",
        "identity_profile": (
            "balanced-braided-fusion-category-validity-proposition-body@v1"),
        "equivalence_ruleset": (
            "exact-r-parent-bound-balanced-drinfeld-lineage-validity-proof-"
            "body-equality@v1"),
    },
    "semantic_subject_resolution": [
        {
            "applicability": "multiplicity-free-scalar-presentation",
            "status": (
                "pending_content_bound_balanced_and_induced_pivotal_parent_"
                "stabilizer_component"),
            "identity_profile": {
                "object_kind": "categorical_refinement_child",
                "identity_profile": "balanced-refinement-child-key@v1",
                "equivalence_ruleset": (
                    "equivalence@v1-joint-fr-gauge@2-parent-stabilizer@v1"),
            },
        },
        {
            "applicability": "genuine-multiplicity-matrix-presentation",
            "status": "unresolved_general_matrix_equivalence_v2",
            "identity_profile": None,
        },
    ],
    "encoding_profiles": ["dense-all-simple-twist-scalars@v1"],
    "logical_universe_profile":
        "complete-r-parent-simple-object-twist-scalar-function@v1",
    "coordinate_convention":
        "theta_X:natural-automorphism-of-identity-on-braided-parent@v1",
    "gauge_action":
        "vertex-basis-gauge-invariant-simple-scalars-label-relabelled@v1",
    "value_language": "spec@v3-indexed-exact-algebraic-number@v1",
    "coordinate_order": "r-parent-basis-label-order@v1",
    "drinfeld_lineage_convention": (
        "egno-8.30__bartlett-pairing-fair__source-row-r@v1"),
    "induced_pivotal_binding_profile": (
        "verifier-derived-complete-pivotal-artifact-and-local-validity-"
        "proposition-no-producer-premise@v1"),
    "artifact_subject_binding_profile": (
        "local-balanced-lineage-validity-precedes-parent-stabilizer-"
        "equivalence@v1"),
    "validity_profile": (
        "complete-double-braiding-blocks-plus-drinfeld-induced-complete-"
        "pivotal-replay@v1"),
    "classification_semantics": {
        "balanced": "local_validity_outcome",
        "ribbon": (
            "exact-dual-twist-equality-crosschecked-with-induced-pivotal-"
            "sphericality@v1"),
    },
    "legacy_profile": {
        "object_kind": "atlas_primary_artifact",
        "identity_profile": "complete-balanced-primary-artifact-body@v1",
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
        digest = hashlib.sha256(
            CI.canonical_bytes(validated_document)).hexdigest()
        if digest != BASE_SEMANTIC_SHA256:
            raise ValueError("validated scalar-pivotal registry digest changed")
        return validated_document
    # The predecessor is immutable and already carries its own accepted
    # semantic digest.  A successor binds those complete canonical bytes; it
    # does not recursively re-execute the entire predecessor validation tree
    # merely to name the same static contract again.
    raw = open(BASE.DEFAULT_REGISTRY, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("scalar-pivotal base registry is not UTF-8") from exc
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if (
            digest != BASE_SEMANTIC_SHA256 or
            document.get("schema") != BASE.SCHEMA or
            document.get("registry_version") != BASE.REGISTRY_VERSION):
        raise ValueError(
            "scalar-pivotal base registry differs from its immutable binding")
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
        raise ValueError("validated balanced identity registry digest changed")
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
            "balanced subject/artifact successor has no released authority")
    base = _base_document(base_document)
    identities = _identity_document(identity_document)
    if document != expected_document(
            base_document=base, identity_document=identities):
        raise ValueError(
            "balanced subject/artifact successor differs from fixed semantics")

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
                "balanced successor identity profile is not registered")
    scalar_profile = binding["semantic_subject_resolution"][0][
        "identity_profile"]
    if _profile_key(scalar_profile) not in effective:
        raise ValueError(
            "balanced semantic-child identity profile is not registered")

    original, _raw = ORIGINAL.load_registry(
        expected_semantic_sha256=ORIGINAL.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    legacy_rows = [
        row for row in original["artifact_bindings"]
        if row["id"] == "balanced_coordinates"
    ]
    if (
            len(legacy_rows) != 1 or
            legacy_rows[0]["identity_profile"] != binding["legacy_profile"]):
        raise ValueError(
            "legacy balanced disposition does not match proposal-10")
    disposition = identities["compatibility_dispositions"][0]
    if (
            disposition["legacy_profile"] != dict(
                binding["legacy_profile"], canonicalizer=CI.CANONICALIZER) or
            disposition["successor_profile"] != dict(
                binding["logical_presentation_identity_profile"],
                canonicalizer=CI.CANONICALIZER) or
            disposition["status"] != binding["legacy_status"]):
        raise ValueError(
            "balanced registry succession/disposition link changed")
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
            "balanced subject/artifact successor is not UTF-8") from exc
    validate_registry(
        document, require_released=require_released,
        base_document=base_document,
        identity_document=identity_document)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError(
            "balanced subject/artifact successor differs from its bound digest")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return hashlib.sha256(CI.canonical_bytes(document)).hexdigest()


def balanced_binding(document=None):
    if document is None:
        document, _raw = load_registry(
            expected_semantic_sha256=PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    else:
        validate_registry(document)
    return _copy_exact(document["additional_replacement_bindings"][0])
