"""Proposal-only scalar-balanced semantic-subject successor for ADR 0034.

The balanced local-validity registry remains immutable.  This successor
changes only the multiplicity-free semantic lane: it identifies one nominated
balanced child under its exact braided-parent stabilizer, identifies the
verifier-derived pivotal child under its fusion-parent stabilizer, binds the
Drinfeld lineage, and permits the existing spherical/ribbon wrappers only for
the same classified child.  It makes no all-child completeness claim.
"""

import hashlib
import json
import os

import jsonschema

import atlas_subject_artifact_registry_v9 as BASE
import canonical_identity as CI
import identity_domain_registry_artifact_v6 as IDENTITIES
import identity_domain_registry_successor as WRAPPER_IDENTITIES


SCHEMA = "atlas-subject-artifact-successor-registry@v10-candidate"
REGISTRY_VERSION = (
    "autotqft-atlas-subject-artifacts@proposal-19-candidate-9-"
    "balanced-scalar-subject")
AUTHORITY = "subject_artifact_contract_only_no_verdict_no_writer"
BASE_SEMANTIC_SHA256 = BASE.PROPOSAL_REGISTRY_SEMANTIC_SHA256
IDENTITY_SEMANTIC_SHA256 = IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256
WRAPPER_IDENTITY_SEMANTIC_SHA256 = (
    WRAPPER_IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
WRAPPER_IDENTITY_REGISTRY_VERSION = (
    "autotqft-identity-domains@atlas-proposal-9")
PROPOSAL_REGISTRY_SEMANTIC_SHA256 = (
    "30ba59c8e2ad44a1d0c94fecc07c9303a72a440cadfea81dd8eb7b2bc4ffb349")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_subject_artifact_registry_v10_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "atlas_subject_artifact_registry_v10_candidate.schema.json")

_OPEN_REQUIREMENTS = (
    "general_matrix_equivalence_v2",
    "global_braiding_enumeration_and_joint_quotient_completeness_evidence",
    "global_refinement_child_enumeration_and_quotient_completeness_evidence",
    "independent_balanced_mathematical_replay",
    "independent_balanced_parent_stabilizer_identity_replay",
    "independent_drinfeld_orbit_descent_replay",
    "item_accounted_legacy_balanced_artifact_disposition",
    "item_accounted_legacy_f_artifact_disposition",
    "item_accounted_legacy_n_artifact_disposition",
    "item_accounted_legacy_pivotal_artifact_disposition",
    "item_accounted_legacy_r_artifact_disposition",
    "released_additional_artifact_relation_validator",
    "released_content_bound_balanced_parent_stabilizer_component",
    "released_manifest_and_runtime_attestation",
    "successor_compatible_unitary_bindings",
)

_BALANCED_CHILD_PROFILE = {
    "object_kind": "categorical_refinement_child",
    "identity_profile": "balanced-refinement-child-key@v1",
    "equivalence_ruleset": (
        "equivalence@v1-joint-fr-gauge@2-parent-stabilizer@v1"),
}
_PIVOTAL_CHILD_PROFILE = {
    "object_kind": "categorical_refinement_child",
    "identity_profile": "pivotal-refinement-child-key@v1",
    "equivalence_ruleset": "equivalence@v1-parent-stabilizer@v1",
}
_LINEAGE_PROFILE = {
    "object_kind": "refinement_lineage_edge",
    "identity_profile": "balanced-induced-pivotal-lineage-edge-body@v1",
    "equivalence_ruleset": "exact-parent-child-bound-lineage@v1",
}
_SPHERICAL_PROFILE = {
    "object_kind": "spherical_refinement_child",
    "identity_profile": "spherical-refinement-child-key@v1",
    "equivalence_ruleset": "restricted-pivotal-child-equivalence@v1",
}
_RIBBON_PROFILE = {
    "object_kind": "ribbon_refinement_child",
    "identity_profile": "ribbon-refinement-child-key@v2",
    "equivalence_ruleset": (
        "restricted-balanced-and-induced-spherical-child-equivalence@v2"),
}

_SCALAR_EQUIVALENCE_PROFILE = {
    "ruleset": (
        "equivalence@v1-joint-fr-gauge@2-parent-stabilizer@v1"),
    "scope": (
        "multiplicity-free-balanced-structures-on-skeletal-complex-braided-"
        "fusion-categories@v1"),
    "input_requirement": (
        "proved-valid-complete-scalar-balanced-presentation-with-verifier-"
        "derived-pivotal-presentation@v1"),
    "braided_parent_identity_profile": {
        "object_kind": "categorical_spine",
        "identity_profile": "spine-canonical-key@v3",
        "equivalence_ruleset": "equivalence@v1-joint-fr-gauge@2",
    },
    "fusion_parent_identity_profile": {
        "object_kind": "categorical_spine",
        "identity_profile": "spine-canonical-key@v3",
        "equivalence_ruleset": "equivalence@v1",
    },
    "balanced_parent_stabilizer": (
        "all-based-ring-relabelings-returning-complete-joint-fr-to-the-same-"
        "exact-scalar-gauge-orbit@v1"),
    "pure_vertex_gauge_action_on_simple_coordinates": "trivial",
    "canonicalization": "canonical-parent-signature-minimizer-orbit@v1",
    "semantic_identity": _BALANCED_CHILD_PROFILE,
    "induced_pivotal_identity": _PIVOTAL_CHILD_PROFILE,
    "lineage_identity": _LINEAGE_PROFILE,
    "lineage_descent": (
        "every-exact-braided-parent-stabilizer-action-replayed-on-the-"
        "nominated-balanced-orbit-and-derived-pivotal-orbit@v1"),
    "spherical_wrapper_identity": _SPHERICAL_PROFILE,
    "ribbon_wrapper_identity": _RIBBON_PROFILE,
    "global_child_set_disposition": "not-computed-by-single-child-resolver",
    "matrix_disposition": "fail-closed-to-general-matrix-equivalence-v2",
}


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _bound_static_document(
        module, expected_digest, validated_document, label,
        expected_version=None):
    if validated_document is not None:
        document = validated_document
    else:
        raw = open(module.DEFAULT_REGISTRY, "rb").read()
        try:
            document = CI.loads_exact_json(raw.decode("utf-8"))
        except UnicodeDecodeError as exc:
            raise ValueError(label + " registry is not UTF-8") from exc
    if (
            hashlib.sha256(CI.canonical_bytes(document)).hexdigest() !=
                expected_digest or
            document.get("schema") != module.SCHEMA or
            document.get("registry_version") != (
                expected_version
                if expected_version is not None
                else module.REGISTRY_VERSION)):
        raise ValueError(label + " registry differs from immutable binding")
    return document


def _base_document(validated_document=None):
    return _bound_static_document(
        BASE, BASE_SEMANTIC_SHA256, validated_document,
        "balanced-local base")


def _identity_document(validated_document=None):
    if validated_document is None:
        document, _raw = IDENTITIES.load_registry(
            expected_semantic_sha256=IDENTITY_SEMANTIC_SHA256)
        return document
    return _bound_static_document(
        IDENTITIES, IDENTITY_SEMANTIC_SHA256, validated_document,
        "balanced artifact identity")


def _wrapper_identity_document(validated_document=None):
    if validated_document is None:
        document, _raw = WRAPPER_IDENTITIES.load_registry(
            expected_semantic_sha256=WRAPPER_IDENTITY_SEMANTIC_SHA256)
        return document
    return _bound_static_document(
        WRAPPER_IDENTITIES, WRAPPER_IDENTITY_SEMANTIC_SHA256,
        validated_document, "refinement wrapper identity",
        expected_version=WRAPPER_IDENTITY_REGISTRY_VERSION)


def _binding(document, digest):
    return {
        "schema": document["schema"],
        "registry_version": document["registry_version"],
        "semantic_sha256": digest,
    }


def _replacement_binding(base_document=None):
    base = _base_document(base_document)
    binding = _copy_exact(base["additional_replacement_bindings"][0])
    scalar, matrix = binding["semantic_subject_resolution"]
    if (
            scalar != {
                "applicability": "multiplicity-free-scalar-presentation",
                "status": (
                    "pending_content_bound_balanced_and_induced_pivotal_"
                    "parent_stabilizer_component"),
                "identity_profile": _BALANCED_CHILD_PROFILE,
            } or
            matrix != {
                "applicability": "genuine-multiplicity-matrix-presentation",
                "status": "unresolved_general_matrix_equivalence_v2",
                "identity_profile": None,
            }):
        raise ValueError("base balanced semantic-resolution lanes changed")
    scalar["status"] = "content_bound_candidate_available_not_released"
    binding["semantic_subject_resolution"] = [scalar, matrix]
    binding["artifact_subject_binding_profile"] = (
        "local-validity-plus-scalar-parent-stabilizers-derived-pivotal-"
        "lineage-and-ribbon-v2-join@v2")
    binding["scalar_equivalence_profile"] = _copy_exact(
        _SCALAR_EQUIVALENCE_PROFILE)
    return binding


def expected_document(
        *, base_document=None, identity_document=None,
        wrapper_identity_document=None):
    base = _base_document(base_document)
    identities = _identity_document(identity_document)
    wrappers = _wrapper_identity_document(wrapper_identity_document)
    return {
        "schema": SCHEMA,
        "registry_version": REGISTRY_VERSION,
        "activation": "proposal-only",
        "authority": AUTHORITY,
        "product_authority": False,
        "base_registry": _binding(base, BASE_SEMANTIC_SHA256),
        "identity_domain_registry": _binding(
            identities, IDENTITY_SEMANTIC_SHA256),
        "refinement_wrapper_identity_registry": _binding(
            wrappers, WRAPPER_IDENTITY_SEMANTIC_SHA256),
        "replacement_bindings": [_replacement_binding(base)],
        "open_requirements": list(_OPEN_REQUIREMENTS),
    }


def _profile_key(profile):
    return (
        profile["object_kind"], profile["identity_profile"],
        profile["equivalence_ruleset"])


def validate_registry(
        document, *, require_released=False, base_document=None,
        identity_document=None, wrapper_identity_document=None):
    schema = _load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if require_released:
        raise ValueError(
            "scalar balanced subject successor has no released authority")
    base = _base_document(base_document)
    identities = _identity_document(identity_document)
    wrappers = _wrapper_identity_document(wrapper_identity_document)
    expected = expected_document(
        base_document=base,
        identity_document=identities,
        wrapper_identity_document=wrappers)
    if document != expected:
        raise ValueError(
            "scalar balanced subject successor differs from fixed semantics")

    effective_artifact = {
        (row["object_kind"], row["identity_profile"],
         row["equivalence_ruleset"])
        for row in IDENTITIES._effective_entries_without_validation(identities)
    }
    for profile in (
            _BALANCED_CHILD_PROFILE, _PIVOTAL_CHILD_PROFILE,
            _LINEAGE_PROFILE):
        if _profile_key(profile) not in effective_artifact:
            raise ValueError(
                "scalar balanced identity profile is not registered")
    # Both wrapper profiles are the exact successor entry set.  The wrapper
    # document was fully validated above; selecting those fixed rows avoids a
    # second recursive validation of its immutable base registry.
    effective_wrappers = {
        (row["object_kind"], row["identity_profile"],
         row["equivalence_ruleset"])
        for row in wrappers["additional_entries"]
    }
    for profile in (_SPHERICAL_PROFILE, _RIBBON_PROFILE):
        if _profile_key(profile) not in effective_wrappers:
            raise ValueError(
                "scalar balanced wrapper identity profile is not registered")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False, base_document=None, identity_document=None,
        wrapper_identity_document=None):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError(
            "scalar balanced subject successor is not UTF-8") from exc
    validate_registry(
        document, require_released=require_released,
        base_document=base_document, identity_document=identity_document,
        wrapper_identity_document=wrapper_identity_document)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError(
            "scalar balanced subject successor differs from bound digest")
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
    return _copy_exact(document["replacement_bindings"][0])
