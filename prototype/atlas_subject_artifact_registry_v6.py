"""Proposal-only scalar joint-F/R semantic-subject successor for ADR 0034."""

import hashlib
import json
import os

import jsonschema

import atlas_subject_artifact_registry_v5 as BASE
import canonical_identity as CI
import identity_domain_registry_artifact_v4 as IDENTITIES


SCHEMA = "atlas-subject-artifact-successor-registry@v6-candidate"
REGISTRY_VERSION = (
    "autotqft-atlas-subject-artifacts@proposal-15-candidate-5-scalar-joint-fr")
AUTHORITY = "subject_artifact_contract_only_no_verdict_no_writer"
BASE_SEMANTIC_SHA256 = BASE.PROPOSAL_REGISTRY_SEMANTIC_SHA256
IDENTITY_SEMANTIC_SHA256 = IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256
PROPOSAL_REGISTRY_SEMANTIC_SHA256 = (
    "25c210263a5b0e8ce10b0fed99b0ca963153046a369792309d41681fc5495a0b")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_subject_artifact_registry_v6_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "atlas_subject_artifact_registry_v6_candidate.schema.json")

_OPEN_REQUIREMENTS = (
    "general_matrix_equivalence_v2",
    "global_braiding_enumeration_and_joint_quotient_completeness_evidence",
    "independent_r_identity_release_replay",
    "item_accounted_legacy_f_artifact_disposition",
    "item_accounted_legacy_n_artifact_disposition",
    "item_accounted_legacy_r_artifact_disposition",
    "released_content_bound_joint_fr_equivalence_component",
    "released_manifest_and_runtime_attestation",
    "successor_refinement_bindings",
)

_SCALAR_JOINT_EQUIVALENCE_PROFILE = {
    "ruleset": "equivalence@v1-joint-fr-gauge@2",
    "fusion_parent_ruleset": "equivalence@v1",
    "scope": (
        "multiplicity-free-skeletal-complex-braided-fusion-categories@v1"),
    "input_requirement": (
        "proved-valid-complete-scalar-r-logical-presentation-with-proved-f-"
        "parent@v1"),
    "canonicalization": (
        "canonical-based-ring-aut-n-saturated-joint-character-lattice@v1"),
    "gauge_signature": "scalar-gauge-orbit-signature@v2",
    "semantic_identity": "spine-canonical-key@v3",
    "claim_scope": (
        "one-valid-presentation-orbit-identity-no-solution-set-partition-or-"
        "exhaustion@v1"),
    "matrix_disposition": "fail-closed-to-general-equivalence-v2",
}


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _base_binding(document=None):
    if document is None:
        document, _raw = BASE.load_registry(
            expected_semantic_sha256=BASE_SEMANTIC_SHA256)
    return {
        "schema": document["schema"],
        "registry_version": document["registry_version"],
        "semantic_sha256": BASE_SEMANTIC_SHA256,
    }


def _identity_binding():
    document, _raw = IDENTITIES.load_registry(
        expected_semantic_sha256=IDENTITY_SEMANTIC_SHA256)
    return {
        "schema": document["schema"],
        "registry_version": document["registry_version"],
        "semantic_sha256": IDENTITY_SEMANTIC_SHA256,
    }


def _replacement_binding(base=None):
    if base is None:
        base, _raw = BASE.load_registry(
            expected_semantic_sha256=BASE_SEMANTIC_SHA256)
    binding = _copy_exact(base["additional_replacement_bindings"][0])
    scalar, matrix = binding["semantic_subject_resolution"]
    if (
            scalar["applicability"] !=
                "multiplicity-free-scalar-presentation" or
            scalar["status"] !=
                "pending_content_bound_joint_fr_equivalence_component" or
            matrix != {
                "applicability":
                    "genuine-multiplicity-matrix-presentation",
                "status": "unresolved_general_matrix_equivalence_v2",
                "identity_profile": None,
            }):
        raise ValueError("base R semantic-resolution lanes changed")
    scalar["status"] = "content_bound_candidate_available_not_released"
    binding["semantic_subject_resolution"] = [scalar, matrix]
    binding["artifact_subject_binding_profile"] = (
        "local-validity-plus-claim-required-scalar-joint-fr-equivalence@v2")
    binding["scalar_joint_equivalence_profile"] = _copy_exact(
        _SCALAR_JOINT_EQUIVALENCE_PROFILE)
    return binding


def expected_document():
    base, _raw = BASE.load_registry(
        expected_semantic_sha256=BASE_SEMANTIC_SHA256)
    return {
        "schema": SCHEMA,
        "registry_version": REGISTRY_VERSION,
        "activation": "proposal-only",
        "authority": AUTHORITY,
        "product_authority": False,
        "base_registry": _base_binding(base),
        "identity_domain_registry": _identity_binding(),
        "replacement_bindings": [_replacement_binding(base)],
        "open_requirements": list(_OPEN_REQUIREMENTS),
    }


def validate_registry(document, *, require_released=False):
    schema = _load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if require_released:
        raise ValueError(
            "scalar joint F/R subject/artifact successor has no released "
            "authority")
    if document != expected_document():
        raise ValueError(
            "scalar joint F/R subject/artifact successor differs from fixed "
            "semantics")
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
            "scalar joint F/R subject/artifact successor is not UTF-8") from exc
    validate_registry(document, require_released=require_released)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError(
            "scalar joint F/R subject/artifact successor differs from its "
            "bound digest")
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
    return _copy_exact(document["replacement_bindings"][0])
