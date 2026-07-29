"""Validate the proposal-only MC-4 claim-record contract registry.

The registry binds record identities and logical value-conflict semantics to
the exact MC-1--MC-3 Atlas vocabulary.  It deliberately has no proposition
verdict, guarded-writer, KB, assembled-view, or product authority.  Existing
identity-domain registries and historical rulesets are not modified by this
proposal.
"""

import hashlib
import json
import os

import jsonschema

import atlas_profile_registry as ATLAS
import atlas_subject_artifact_registry as SUBJECTS
import canonical_identity as CI
import identity_domain_registry_successor as IDENTITY


SCHEMA = "atlas-claim-contract-registry@v1"
AUTHORITY = "record_semantics_only_no_verdict_no_writer"
PROPOSAL_REGISTRY_SEMANTIC_SHA256 = (
    "443dc51d3deb6600f930f00be39367c5429fba8c7e7801ecab3eec82c72d8093")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_claim_contract_registry_proposal.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "atlas_claim_contract_registry_v1_proposal.schema.json")

_IDENTITY_PROFILE_BINDINGS = {
    "scientific_assessment_record": (
        "scientific_assessment_record",
        "scientific-assessment-record-body@v1",
        "exact-assessment-record-body-equality@v1"),
    "scientific_attempt_record": (
        "scientific_attempt_record",
        "scientific-attempt-record-body@v1",
        "exact-attempt-record-body-equality@v1"),
    "scientific_claim_key": (
        "scientific_claim_key",
        "scientific-claim-key-body@v1",
        "exact-claim-key-body-equality@v1"),
    "scientific_claim_record": (
        "scientific_claim_record",
        "scientific-claim-record-body@v1",
        "exact-claim-record-body-equality@v1"),
    "scientific_evidence_replay_result": (
        "scientific_evidence_replay_result",
        "scientific-evidence-replay-result-body@v1",
        "exact-evidence-replay-result-body-equality@v1"),
}

_PROPOSITION_SECTIONS = {
    "categorical_profiles": (
        "fixed_proved_boolean", "exclusive_exact_value@v1"),
    "core_data": (
        "atlas_entry", "exclusive_exact_value@v1"),
    "core_predicates": (
        "atlas_entry", "exclusive_exact_value@v1"),
}

_ASSESSMENT_OUTCOMES = (
    "NOT_APPLICABLE",
    "NOT_EVALUATED",
    "UNRESOLVED",
)

# This is the minimal ADR 0028 proposal vocabulary, not a released exhaustive
# mapping of the existing campaign status languages.  Release is blocked below
# on a lossless inventory/mapping for statuses such as MEM_BUDGET and
# RUNNER_ERROR; they must not be silently collapsed into these labels.
_ATTEMPT_OUTCOMES = (
    "IMPLEMENTATION_FAILURE",
    "INCOMPLETE_INPUT",
    "REJECTED_CANDIDATE_WITNESS",
    "TIMEOUT",
    "UNSUPPORTED_INPUT",
)

_OPEN_REQUIREMENTS = (
    "assembled_revision_identity_schema_and_integration",
    "claim_admission_receipt_and_guarded_writer",
    "claim_validity_dependency_and_lifecycle_events_and_folds",
    "complete_lossless_operational_outcome_inventory_and_mapping",
    "evidence_availability_event_and_typed_state_fold",
    "expected_run_item_manifest_and_receipt_comparison",
    "independent_cross_language_claim_bundle_codec_replay",
    "large_bundle_operational_streaming_validation_preserving_exact_bytes",
    "policy_coverage_event_and_typed_state_fold",
    "product_authoritative_artifact_locator_registry",
    "product_authoritative_evidence_parser_and_replay_validators",
    "product_authoritative_proposition_validators",
    "released_assurance_bundle_and_support_validator",
    "released_subject_artifact_registry_and_primary_artifact_validators",
    "released_successor_identity_domain_registry",
    "subject_artifact_policy_enforcement_in_claim_records",
)

_IDENTITY_REGISTRY_SEMANTIC_SHA256 = (
    IDENTITY.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
_IDENTITY_REGISTRY, _IDENTITY_REGISTRY_RAW = IDENTITY.load_registry(
    expected_semantic_sha256=
        _IDENTITY_REGISTRY_SEMANTIC_SHA256)
_RESOLVED_IDENTITY_PROFILES = {
    profile_id: IDENTITY.resolve_profile(
        _IDENTITY_REGISTRY,
        object_kind=spec[0],
        identity_profile=spec[1],
        equivalence_ruleset=spec[2],
        expected_registry_semantic_sha256=
            _IDENTITY_REGISTRY_SEMANTIC_SHA256)
    for profile_id, spec in _IDENTITY_PROFILE_BINDINGS.items()
}
_SUBJECT_ARTIFACT_REGISTRY_SEMANTIC_SHA256 = (
    SUBJECTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
_SUBJECT_ARTIFACT_REGISTRY, _SUBJECT_ARTIFACT_RAW = SUBJECTS.load_registry(
    expected_semantic_sha256=
        _SUBJECT_ARTIFACT_REGISTRY_SEMANTIC_SHA256)


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def atlas_semantic_sha256(document):
    """Hash canonical Atlas semantics rather than presentation whitespace."""
    ATLAS.validate_registry(document)
    return hashlib.sha256(CI.canonical_bytes(document)).hexdigest()


def _unique_index(rows, label):
    result = {}
    for row in rows:
        item_id = row["id"]
        if item_id in result:
            raise ValueError("duplicate %s %s" % (label, item_id))
        result[item_id] = row
    if list(result) != sorted(result):
        raise ValueError("%s rows are not ordered by id" % label)
    return result


def validate_registry(document, *, require_released=False):
    jsonschema.Draft202012Validator(_load_schema()).validate(document)
    if (
            document["schema"] != SCHEMA or
            document["authority"] != AUTHORITY or
            document["activation"] != "proposal-only" or
            document["product_authority"] is not False):
        raise ValueError("unsupported Atlas claim-contract authority")
    if require_released:
        raise ValueError("proposal claim-contract registry has no authority")

    atlas, _raw = ATLAS.load_registry()
    expected_atlas = {
        "schema": atlas["schema"],
        "registry_version": atlas["registry_version"],
        "semantic_sha256": atlas_semantic_sha256(atlas),
    }
    if document["atlas_profile_registry"] != expected_atlas:
        raise ValueError("claim contract does not bind exact Atlas semantics")

    expected_identity_registry = {
        "schema": _IDENTITY_REGISTRY["schema"],
        "registry_version": _IDENTITY_REGISTRY["registry_version"],
        "semantic_sha256": _IDENTITY_REGISTRY_SEMANTIC_SHA256,
    }
    if document["identity_domain_registry"] != expected_identity_registry:
        raise ValueError(
            "claim contract does not bind the successor identity authority")
    expected_subject_artifacts = {
        "schema": _SUBJECT_ARTIFACT_REGISTRY["schema"],
        "registry_version": _SUBJECT_ARTIFACT_REGISTRY["registry_version"],
        "semantic_sha256": _SUBJECT_ARTIFACT_REGISTRY_SEMANTIC_SHA256,
    }
    if document["subject_artifact_registry"] != expected_subject_artifacts:
        raise ValueError(
            "claim contract does not bind subject/artifact semantics")

    profiles = _unique_index(
        document["identity_profile_bindings"], "identity profile binding")
    actual_profiles = {
        item_id: (
            row["object_kind"], row["identity_profile"],
            row["equivalence_ruleset"])
        for item_id, row in profiles.items()
    }
    if actual_profiles != _IDENTITY_PROFILE_BINDINGS:
        raise ValueError("claim-record identity bindings are incomplete")

    sections = _unique_index(
        document["proposition_sections"], "proposition section")
    actual_sections = {
        item_id: (
            row["value_profile_resolution"], row["value_relation_profile"])
        for item_id, row in sections.items()
    }
    if actual_sections != _PROPOSITION_SECTIONS:
        raise ValueError("claim proposition-section semantics changed")

    relation = document["value_relation_profiles"]
    if relation != [{
            "id": "exclusive_exact_value@v1",
            "equal_values":
                "proposal_compatible_retain_all_records_until_admission",
            "unequal_values":
                "proposal_conflict_candidate_requires_admitted_current_records",
            }]:
        raise ValueError("claim value-conflict semantics changed")
    if tuple(document["assessment_outcomes"]) != _ASSESSMENT_OUTCOMES:
        raise ValueError("assessment outcomes changed")
    if tuple(document["attempt_outcomes"]) != _ATTEMPT_OUTCOMES:
        raise ValueError("attempt outcomes changed")
    if tuple(document["open_requirements"]) != _OPEN_REQUIREMENTS:
        raise ValueError("claim-contract release blockers changed")

    expected_evidence = {
        "schema": "atlas-evidence-reference@v2",
        "requires_byte_length_and_sha256": True,
        "requires_declared_logical_locator_profile": True,
        "released_locator_registry_validation": False,
        "separates_locator_parser_and_replay_validator": True,
        "separates_artifact_parser_and_replay_validator": True,
        "replay_asserts_full_claim_key_and_value": True,
        "replay_binds_complete_semantic_premise_projection": True,
        "replay_does_not_duplicate_premise_evidence_histories": True,
        "one_intended_assurance_bundle_reference_per_record": True,
        "released_assurance_bundle_validation": False,
    }
    if document["evidence_reference_profile"] != expected_evidence:
        raise ValueError("claim evidence-reference semantics changed")

    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, require_released=False,
        expected_semantic_sha256=None):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("claim-contract registry is not valid UTF-8") from exc
    validate_registry(document, require_released=require_released)
    digest = hashlib.sha256(CI.canonical_bytes(document)).hexdigest()
    if (
            expected_semantic_sha256 is not None and
            digest != expected_semantic_sha256):
        raise ValueError(
            "claim-contract registry semantics differ from the bound digest")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return hashlib.sha256(CI.canonical_bytes(document)).hexdigest()


def identity_profile_binding(registry, profile_id):
    validate_registry(registry)
    profiles = _unique_index(
        registry["identity_profile_bindings"], "identity profile binding")
    if profile_id not in profiles:
        raise ValueError("unknown claim-contract identity profile")
    return CI.loads_exact_json(CI.canonical_json(profiles[profile_id]))


def identity_profile(registry, profile_id):
    identity_profile_binding(registry, profile_id)
    return CI.loads_exact_json(CI.canonical_json(
        _RESOLVED_IDENTITY_PROFILES[profile_id]))
