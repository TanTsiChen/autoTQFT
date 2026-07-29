"""Validate the proposal-only MC-4 claim-record contract registry.

The registry binds record identities and logical value-conflict semantics to
the exact MC-1--MC-3 Atlas vocabulary.  It deliberately has no proposition
verdict, guarded-writer, KB, assembled-view, or product authority.  Existing
identity-domain registries and historical rulesets are not modified by this
proposal.  It also freezes proposal assembly, conflict, blind-scope, and
nonmutating writer semantics without granting product authority.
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
    "1457a3b5b08be1e2bbd9aab31e1f5ba8477fcfd052e0761c3dcd023c6a7560fb")

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_claim_contract_registry_proposal.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "atlas_claim_contract_registry_v1_proposal.schema.json")

_IDENTITY_PROFILE_BINDINGS = {
    "atlas_assembled_revision": (
        "atlas_assembled_revision",
        "atlas-assembled-spine-revision-body@v1",
        "exact-closed-atlas-assembled-revision-body-equality@v1"),
    "atlas_edge_catalog_revision": (
        "atlas_edge_catalog_revision",
        "atlas-edge-catalog-revision-body@v1",
        "exact-closed-atlas-edge-catalog-revision-body-equality@v1"),
    "scientific_assessment_record": (
        "scientific_assessment_record",
        "scientific-assessment-record-body@v2",
        "exact-assessment-record-body-equality@v2"),
    "scientific_assurance_bundle": (
        "atlas_assurance_bundle",
        "scientific-assurance-proof-bundle-body@v1",
        "exact-complete-accounted-proof-bundle-equality@v1"),
    "scientific_atlas_release_scope_manifest": (
        "scientific_atlas_release_scope_manifest",
        "scientific-atlas-release-scope-manifest-body@v1",
        "exact-atlas-release-scope-manifest-body-equality@v1"),
    "scientific_attempt_record": (
        "scientific_attempt_record",
        "scientific-attempt-record-body@v2",
        "exact-attempt-record-body-equality@v2"),
    "scientific_claim_admission_manifest": (
        "scientific_claim_admission_manifest",
        "scientific-claim-admission-manifest-body@v1",
        "exact-closed-admission-manifest-body-equality@v1"),
    "scientific_claim_admission_receipt": (
        "scientific_claim_admission_receipt",
        "scientific-claim-admission-receipt-body@v1",
        "exact-claim-admission-receipt-body-equality@v1"),
    "scientific_claim_availability_event": (
        "scientific_claim_availability_event",
        "scientific-claim-availability-event-body@v1",
        "exact-claim-availability-event-body-equality@v1"),
    "scientific_claim_availability_fold": (
        "scientific_claim_availability_fold",
        "scientific-claim-availability-fold-body@v1",
        "exact-claim-availability-fold-body-equality@v1"),
    "scientific_claim_dependency_impact_proof": (
        "scientific_claim_dependency_impact_proof",
        "scientific-claim-dependency-impact-proof-body@v1",
        "exact-dependency-impact-proof-body-equality@v1"),
    "scientific_claim_key": (
        "scientific_claim_key",
        "scientific-claim-key-body@v1",
        "exact-claim-key-body-equality@v1"),
    "scientific_claim_record": (
        "scientific_claim_record",
        "scientific-claim-record-body@v2",
        "exact-claim-record-body-equality@v2"),
    "scientific_claim_lifecycle_event": (
        "scientific_claim_lifecycle_event",
        "scientific-claim-lifecycle-event-body@v1",
        "exact-claim-lifecycle-event-body-equality@v1"),
    "scientific_claim_policy_coverage_event": (
        "scientific_claim_policy_coverage_event",
        "scientific-claim-policy-coverage-event-body@v1",
        "exact-claim-policy-coverage-event-body-equality@v1"),
    "scientific_claim_policy_coverage_fold": (
        "scientific_claim_policy_coverage_fold",
        "scientific-claim-policy-coverage-fold-body@v1",
        "exact-claim-policy-coverage-fold-body-equality@v1"),
    "scientific_claim_state_fold": (
        "scientific_claim_state_fold",
        "scientific-claim-state-fold-body@v1",
        "exact-claim-state-fold-body-equality@v1"),
    "scientific_claim_validation_suite_manifest": (
        "scientific_claim_validation_suite_manifest",
        "scientific-claim-validation-suite-body@v1",
        "exact-validation-suite-manifest-body-equality@v1"),
    "scientific_claim_validity_event": (
        "scientific_claim_validity_event",
        "scientific-claim-validity-event-body@v1",
        "exact-claim-validity-event-body-equality@v1"),
    "scientific_current_claim_conflict_report": (
        "scientific_current_claim_conflict_report",
        "scientific-current-claim-conflict-report-body@v1",
        "exact-current-claim-conflict-report-body-equality@v1"),
    "scientific_current_policy_manifest": (
        "scientific_current_policy_manifest",
        "scientific-current-policy-manifest-body@v1",
        "exact-current-policy-manifest-body-equality@v1"),
    "scientific_edge_catalog_scope_manifest": (
        "scientific_edge_catalog_scope_manifest",
        "scientific-edge-catalog-scope-manifest-body@v1",
        "exact-selected-run-edge-catalog-scope-body-equality@v1"),
    "scientific_edge_catalog_writer_proposal": (
        "scientific_edge_catalog_writer_proposal",
        "scientific-edge-catalog-writer-proposal-body@v1",
        "exact-nonmutating-edge-catalog-writer-proposal-body-equality@v1"),
    "scientific_evidence_availability_scope": (
        "scientific_evidence_availability_scope",
        "scientific-evidence-availability-scope-body@v1",
        "exact-evidence-availability-scope-body-equality@v1"),
    "scientific_evidence_replay_result": (
        "scientific_evidence_replay_result",
        "scientific-evidence-replay-result-body@v1",
        "exact-evidence-replay-result-body-equality@v1"),
    "scientific_expected_run_manifest": (
        "scientific_expected_run_manifest",
        "scientific-expected-run-item-manifest-body@v1",
        "exact-independently-replayed-expected-run-manifest-body-equality@v1"),
    "scientific_expected_run_receipt": (
        "scientific_expected_run_receipt",
        "scientific-expected-run-completion-receipt-body@v1",
        "exact-expected-versus-produced-item-receipt-body-equality@v1"),
    "scientific_guarded_writer_proposal": (
        "scientific_guarded_writer_proposal",
        "scientific-guarded-writer-proposal-body@v1",
        "exact-nonmutating-guarded-writer-proposal-body-equality@v1"),
}

_PROPOSITION_SECTIONS = {
    "categorical_profiles": (
        "fixed_proved_boolean", "exclusive_exact_value@v1"),
    "core_data": (
        "atlas_entry", "exclusive_exact_value@v1"),
    "core_predicates": (
        "atlas_entry", "exclusive_exact_value@v1"),
    "edge_propositions": (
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
    "complete_lossless_operational_outcome_inventory_and_mapping",
    "independent_cross_language_claim_bundle_codec_replay",
    "demonstrated_full_scale_exact_claim_bundle_validation_feasibility",
    "product_authoritative_artifact_locator_registry",
    "product_authoritative_evidence_parser_and_replay_validators",
    "product_authoritative_proposition_validators",
    "released_assurance_bundle_and_support_validator",
    "released_atlas_assembly_and_conflict_validator",
    "released_independent_atlas_release_scope_validator",
    "released_subject_artifact_registry_and_primary_artifact_validators",
    "released_successor_identity_domain_registry",
    "released_content_bound_subject_artifact_policy_enforcement_in_claim_records",
    "released_content_bound_edge_profile_and_witness_validators",
    "released_claim_admission_receipt_state_events_and_folds",
    "released_evidence_availability_events_and_typed_state_fold",
    "released_expected_run_manifest_and_receipt_validator",
    "released_global_edge_catalog_conflict_assembly_and_writer",
    "released_guarded_claim_writer",
    "released_policy_coverage_events_and_typed_state_fold",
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

    expected_profile_requirements = {
        "schema": "atlas-claim-profile-requirement-policy@v1",
        "non_conjunction_requires_all_registered_parents_proved_true": True,
        "proved_true_conjunction_requires_all_registered_conjuncts_proved_true":
            True,
        "proved_false_conjunction_requires_nonempty_registered_subset_all_proved_false":
            True,
        "missing_unresolved_or_operational_branch_refutes_conjunction": False,
        "proposal_callback_validation": True,
        "released_content_bound_validation": False,
    }
    if (
            document["profile_requirement_policy_profile"] !=
            expected_profile_requirements):
        raise ValueError("claim profile-requirement semantics changed")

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
    expected_artifact_policy = {
        "schema": "atlas-claim-primary-artifact-policy@v1",
        "value_scoped_effective_role_coverage": True,
        "minimum_one_validated_instance_per_applicable_role": True,
        "unbounded_distinct_instances_retained_and_validated": True,
        "exact_duplicate_reference_rejection": True,
        "same_subject_or_direct_parent_binding": True,
        "connected_additional_artifact_validation": True,
        "absence_of_positive_witness_is_nonterminal": True,
        "proposal_callback_validation": True,
        "released_content_bound_validation": False,
    }
    if document["primary_artifact_policy_profile"] != expected_artifact_policy:
        raise ValueError("claim primary-artifact policy semantics changed")
    expected_state_policy = {
        "schema": "atlas-claim-state-policy@v1",
        "admission_receipt_required_for_validity_baseline": True,
        "admission_manifest_closed_under_claim_dependencies": True,
        "admission_manifest_lineage_is_monotone": True,
        "dependency_impact_recomputed_against_exact_admission_manifest": True,
        "direct_validity_states": [
            "INVALIDATED", "UNDER_REVIEW", "VALID"],
        "lifecycle_states": ["ACTIVE", "RETRACTED"],
        "lifecycle_retraction_changes_scientific_validity": False,
        "no_event_without_admission_establishes_validity": False,
        "nominal_supersession_changes_scientific_validity": False,
        "operational_outcome_alone_invalidates_claim": False,
        "proposal_callback_validation": True,
        "released_content_bound_validation": False,
        "sibling_heads_and_noop_transitions_rejected": True,
    }
    if document["claim_state_policy_profile"] != expected_state_policy:
        raise ValueError("claim state/admission semantics changed")
    expected_post_admission_gates = {
        "schema": "atlas-post-admission-gate-policy@v1",
        "expected_run_compares_root_and_logical_closure": True,
        "expected_run_requires_independent_manifest_replay": True,
        "missing_availability_event_state": "NOT_ESTABLISHED",
        "availability_states": [
            "AVAILABLE", "UNDER_REVIEW", "UNAVAILABLE"],
        "availability_changes_scientific_validity": False,
        "availability_positive_event_requires_complete_resource_closure": True,
        "availability_fold_covers_all_admitted_claim_history": True,
        "missing_policy_coverage_event_state": "NOT_ESTABLISHED",
        "policy_coverage_states": [
            "COVERED", "NOT_COVERED", "UNDER_REVIEW"],
        "policy_coverage_changes_scientific_validity": False,
        "current_policy_manifest_partitions_complete_in_scope_claim_keys": True,
        "all_active_effective_valid_records_require_policy_coverage_and_retention":
            True,
        "missing_or_failed_gate_never_refutes_scientific_claim": True,
        "only_exact_positive_current_events_pass_release": True,
        "sibling_heads_and_noop_transitions_rejected": True,
        "proposal_callback_validation": True,
        "released_content_bound_validation": False,
    }
    if (
            document["post_admission_gate_policy_profile"] !=
            expected_post_admission_gates):
        raise ValueError("post-admission gate semantics changed")
    expected_assembly_policy = {
        "schema": "atlas-assembly-policy@v1",
        "current_records_require_active_effective_validity": True,
        "current_records_are_exact_policy_fold_rows": True,
        "equal_current_values_retain_all_records": True,
        "unequal_current_values_form_typed_conflict_groups": True,
        "source_priority_or_last_writer_resolution": False,
        "conflicted_spines_are_not_assembled": True,
        "assembled_revision_binds_exact_spine": True,
        "assembled_revision_binds_normalized_edge_history_head": True,
        "assembled_revision_binds_state_availability_and_policy_folds": True,
        "assembled_revision_retains_complete_current_claim_records": True,
        "assembled_revision_retains_complete_primary_artifact_union": True,
        "assembled_revision_retains_complete_in_scope_assessments_and_attempts":
            True,
        "assembled_revision_retains_exact_supersedes_revisions": True,
        "expected_receipts_cover_all_in_scope_historical_claims": True,
        "all_admitted_and_operational_claim_keys_require_policy_scope_membership":
            True,
        "policy_current_claims_equal_complete_active_effective_valid_state_set":
            True,
        "release_scope_is_independently_replayed": True,
        "guarded_writer_requires_exact_scope_bijection": True,
        "guarded_writer_requires_one_active_revision_per_spine": True,
        "edge_claim_conflicts_fold_across_the_complete_selected_run": True,
        "edge_catalog_scope_closes_only_the_selected_run_not_the_relation_universe":
            True,
        "edge_catalog_writer_requires_one_global_active_revision": True,
        "external_annex_edges_never_enter_the_product_projection": True,
        "proposal_writer_mutates_product": False,
        "proposal_callback_validation": True,
        "released_content_bound_validation": False,
    }
    if document["assembly_policy_profile"] != expected_assembly_policy:
        raise ValueError("Atlas assembly semantics changed")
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
        "one_exact_assurance_bundle_reference_per_record": True,
        "assurance_bundle_binds_exact_record_assertion_target": True,
        "one_complete_proof_artifact_reference_per_assurance_bundle": True,
        "assurance_bundle_complete_evidence_replay_bijection": True,
        "assurance_bundle_complete_support_item_accounting": True,
        "independent_proof_paths_remain_independent_records": True,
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
