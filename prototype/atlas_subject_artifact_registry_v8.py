"""Proposal-only scalar-pivotal semantic-subject successor for ADR 0034.

The pivotal local-validity registry remains immutable.  This successor changes
only the multiplicity-free semantic-resolution lane: one proved-valid complete
pivotal presentation may be identified under the exact stabilizer of its
fusion-category parent.  It neither enumerates all pivotal children nor closes
general matrix equivalence.
"""

import hashlib
import json
import os

import jsonschema

import atlas_subject_artifact_registry_v7 as BASE
import canonical_identity as CI
import identity_domain_registry_artifact_v5 as IDENTITIES


SCHEMA = "atlas-subject-artifact-successor-registry@v8-candidate"
REGISTRY_VERSION = (
    "autotqft-atlas-subject-artifacts@proposal-17-candidate-7-"
    "pivotal-scalar-subject")
AUTHORITY = "subject_artifact_contract_only_no_verdict_no_writer"
BASE_SEMANTIC_SHA256 = BASE.PROPOSAL_REGISTRY_SEMANTIC_SHA256
IDENTITY_SEMANTIC_SHA256 = IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256
PROPOSAL_REGISTRY_SEMANTIC_SHA256 = (
    "53083d470bb4753b4c9f8520066c03335f6f7c15bd608bdc2aafaf937c0cff46")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_subject_artifact_registry_v8_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "atlas_subject_artifact_registry_v8_candidate.schema.json")

_OPEN_REQUIREMENTS = (
    "general_matrix_equivalence_v2",
    "global_braiding_enumeration_and_joint_quotient_completeness_evidence",
    "global_refinement_child_enumeration_and_quotient_completeness_evidence",
    "independent_pivotal_mathematical_replay",
    "independent_pivotal_parent_stabilizer_identity_replay",
    "item_accounted_legacy_f_artifact_disposition",
    "item_accounted_legacy_n_artifact_disposition",
    "item_accounted_legacy_pivotal_artifact_disposition",
    "item_accounted_legacy_r_artifact_disposition",
    "released_content_bound_pivotal_parent_stabilizer_component",
    "released_manifest_and_runtime_attestation",
    "successor_balanced_and_compatible_unitary_bindings",
)

_SCALAR_EQUIVALENCE_PROFILE = {
    "ruleset": "equivalence@v1-parent-stabilizer@v1",
    "scope": (
        "multiplicity-free-pivotal-structures-on-skeletal-complex-fusion-"
        "categories@v1"),
    "input_requirement": (
        "proved-valid-complete-scalar-pivotal-presentation-with-exact-f-"
        "parent@v1"),
    "parent_identity_profile": {
        "object_kind": "categorical_spine",
        "identity_profile": "spine-canonical-key@v3",
        "equivalence_ruleset": "equivalence@v1",
    },
    "parent_stabilizer": (
        "all-based-ring-relabelings-returning-complete-f-to-the-same-exact-"
        "scalar-gauge-orbit@v1"),
    "canonicalization": "canonical-parent-signature-minimizer-orbit@v1",
    "semantic_identity": "pivotal-refinement-child-key@v1",
    "global_child_set_disposition": "not-computed-by-single-child-resolver",
    "matrix_disposition": "fail-closed-to-general-matrix-equivalence-v2",
}


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _bound_document(
        validated_document, *, expected_semantic_sha256, loader, label):
    if validated_document is None:
        document, _raw = loader(
            expected_semantic_sha256=expected_semantic_sha256)
        return document
    digest = hashlib.sha256(
        CI.canonical_bytes(validated_document)).hexdigest()
    if digest != expected_semantic_sha256:
        raise ValueError(label + " validated registry digest changed")
    return validated_document


def _base_document(validated_document=None):
    return _bound_document(
        validated_document,
        expected_semantic_sha256=BASE_SEMANTIC_SHA256,
        loader=BASE.load_registry,
        label="base pivotal subject")


def _identity_document(validated_document=None):
    return _bound_document(
        validated_document,
        expected_semantic_sha256=IDENTITY_SEMANTIC_SHA256,
        loader=IDENTITIES.load_registry,
        label="pivotal identity")


def _base_binding(validated_document=None):
    document = _base_document(validated_document)
    return {
        "schema": document["schema"],
        "registry_version": document["registry_version"],
        "semantic_sha256": BASE_SEMANTIC_SHA256,
    }


def _identity_binding(validated_document=None):
    document = _identity_document(validated_document)
    return {
        "schema": document["schema"],
        "registry_version": document["registry_version"],
        "semantic_sha256": IDENTITY_SEMANTIC_SHA256,
    }


def _replacement_binding(base_document=None):
    base = _base_document(base_document)
    # load_registry has already performed the complete v7 validation.  Calling
    # pivotal_binding(base) would replay that identical predecessor chain a
    # second time without adding an independent check.
    binding = _copy_exact(base["additional_replacement_bindings"][0])
    scalar, matrix = binding["semantic_subject_resolution"]
    if (
            scalar != {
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
            } or
            matrix != {
                "applicability": "genuine-multiplicity-matrix-presentation",
                "status": "unresolved_general_matrix_equivalence_v2",
                "identity_profile": None,
            }):
        raise ValueError("base pivotal semantic-resolution lanes changed")
    scalar["status"] = "content_bound_candidate_available_not_released"
    binding["semantic_subject_resolution"] = [scalar, matrix]
    binding["artifact_subject_binding_profile"] = (
        "local-validity-plus-claim-required-scalar-parent-stabilizer-"
        "equivalence@v2")
    binding["scalar_equivalence_profile"] = _copy_exact(
        _SCALAR_EQUIVALENCE_PROFILE)
    return binding


def expected_document(*, base_document=None, identity_document=None):
    base = _base_document(base_document)
    identities = _identity_document(identity_document)
    return {
        "schema": SCHEMA,
        "registry_version": REGISTRY_VERSION,
        "activation": "proposal-only",
        "authority": AUTHORITY,
        "product_authority": False,
        "base_registry": _base_binding(base),
        "identity_domain_registry": _identity_binding(identities),
        "replacement_bindings": [_replacement_binding(base)],
        "open_requirements": list(_OPEN_REQUIREMENTS),
    }


def validate_registry(
        document, *, require_released=False, base_document=None,
        identity_document=None):
    schema = _load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if require_released:
        raise ValueError(
            "scalar pivotal subject successor has no released authority")
    expected = expected_document(
        base_document=base_document,
        identity_document=identity_document)
    if document != expected:
        raise ValueError(
            "scalar pivotal subject successor differs from fixed semantics")
    binding = document["replacement_bindings"][0]
    if binding != expected["replacement_bindings"][0]:
        raise ValueError("pivotal scalar subject replacement changed")

    # v7 already proved that the unchanged scalar child profile resolves in
    # this exact identity registry.  Equality with ``expected`` above binds
    # both that profile and the same registry digest; replaying the full
    # predecessor chain again would establish no new proposition.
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
            "scalar pivotal subject successor is not UTF-8") from exc
    validate_registry(
        document, require_released=require_released,
        base_document=base_document,
        identity_document=identity_document)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError(
            "scalar pivotal subject successor differs from its bound digest")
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
    return _copy_exact(document["replacement_bindings"][0])
