"""Validate the ADR 0034 proposal-only subject/artifact successor.

The accepted proposal-10 registry remains immutable.  This successor replaces
only the ambiguous N binding with explicit physical-blob, logical-
presentation, validity-proposition, and semantic-subject layers.  All F, R,
and refinement successors remain open, so this registry cannot be released.
"""

import hashlib
import json
import os

import jsonschema

import atlas_subject_artifact_registry as BASE
import canonical_identity as CI
import identity_domain_registry_artifact_v2 as IDENTITIES


SCHEMA = "atlas-subject-artifact-successor-registry@v2-candidate"
REGISTRY_VERSION = "autotqft-atlas-subject-artifacts@proposal-11-candidate-1"
AUTHORITY = "subject_artifact_contract_only_no_verdict_no_writer"
BASE_SEMANTIC_SHA256 = BASE.PROPOSAL_REGISTRY_SEMANTIC_SHA256
PROPOSAL_REGISTRY_SEMANTIC_SHA256 = (
    "6bd4085e823003397076e7c5192df40666227472125829601851176c77389346")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_subject_artifact_registry_v2_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "atlas_subject_artifact_registry_v2_candidate.schema.json")

_OPEN_REQUIREMENTS = (
    "content_bound_component_registry",
    "independent_cross_language_n_replay",
    "item_accounted_legacy_n_artifact_disposition",
    "released_manifest_and_runtime_attestation",
    "successor_f_r_and_refinement_bindings",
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
        raise ValueError("unsupported subject/artifact successor")
    if require_released:
        raise ValueError("subject/artifact successor has no released authority")
    base, _base_raw = BASE.load_registry(
        expected_semantic_sha256=BASE_SEMANTIC_SHA256)
    expected_base_binding = {
        "schema": base["schema"],
        "registry_version": base["registry_version"],
        "semantic_sha256": BASE_SEMANTIC_SHA256,
    }
    if document["base_registry"] != expected_base_binding:
        raise ValueError("subject/artifact successor does not bind proposal-10")
    identities, _identity_raw = IDENTITIES.load_registry(
        expected_semantic_sha256=
            IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    expected_identity_binding = {
        "schema": identities["schema"],
        "registry_version": identities["registry_version"],
        "semantic_sha256": IDENTITIES.PROPOSAL_REGISTRY_SEMANTIC_SHA256,
    }
    if document["identity_domain_registry"] != expected_identity_binding:
        raise ValueError("subject/artifact successor identity binding changed")
    if tuple(document["open_requirements"]) != _OPEN_REQUIREMENTS:
        raise ValueError("subject/artifact successor blockers changed")
    if len(document["replacement_bindings"]) != 1:
        raise ValueError("N replacement binding is not unique")
    binding = document["replacement_bindings"][0]
    if (
            binding["id"] != "n_coordinates" or
            binding["artifact_subject_binding_profile"] !=
                "semantic-subject-only-from-proved-validity@v2" or
            binding["logical_universe_profile"] !=
                "complete-all-ordered-triples-from-basis-order@v2" or
            binding["coordinate_order_profile"] !=
                "basis-label-order-a-major-b-middle-c-minor@v1" or
            binding["fusion_convention"] !=
                "N_ab^c=dim_Hom(c,a_tensor_b)@v1" or
            binding["value_language"] !=
                "nonnegative-arbitrary-precision-integers@v1" or
            binding["sparse_omission_semantics"] !=
                "all-unlisted-ordered-triples-have-coefficient-zero@v1" or
            binding["validity_profile"] !=
                "ordinary-plus-independent-exact-based-ring-profile@v1" or
            binding["encoding_profiles"] != [
                "dense-ordered-n-tensor@v1",
                "sparse-positive-n-tensor@v1"] or
            binding["legacy_status"] !=
                "compatibility_only_pending_item_accounted_migration"):
        raise ValueError("N successor semantics changed")
    effective_profiles = {
        (
            row["object_kind"], row["identity_profile"],
            row["equivalence_ruleset"])
        for row in IDENTITIES.effective_entries(identities)
    }
    for field in (
            "physical_blob_identity_profile",
            "logical_presentation_identity_profile",
            "validity_proposition_identity_profile",
            "semantic_subject_identity_profile"):
        profile = _profile(binding[field])
        key = (
            profile["object_kind"], profile["identity_profile"],
            profile["equivalence_ruleset"])
        if key not in effective_profiles:
            raise ValueError("N successor identity profile is not registered")
    legacy = binding["legacy_profile"]
    legacy_rows = [
        row for row in base["artifact_bindings"]
        if row["id"] == "n_coordinates"]
    if len(legacy_rows) != 1 or legacy_rows[0]["identity_profile"] != legacy:
        raise ValueError("legacy N profile disposition is not exact")
    disposition = identities["compatibility_dispositions"][0]
    expected_legacy = dict(legacy, canonicalizer=CI.CANONICALIZER)
    expected_successor = dict(
        binding["logical_presentation_identity_profile"],
        canonicalizer=CI.CANONICALIZER)
    if (
            disposition["legacy_profile"] != expected_legacy or
            disposition["successor_profile"] != expected_successor or
            disposition["status"] != binding["legacy_status"]):
        raise ValueError("N registry succession/disposition link changed")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("subject/artifact successor is not UTF-8") from exc
    validate_registry(document, require_released=require_released)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError("subject/artifact successor differs from bound digest")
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
