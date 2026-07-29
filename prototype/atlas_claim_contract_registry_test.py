"""Adversarial controls for the proposal-only MC-4 contract registry."""

import copy
import json
import os
import tempfile

import jsonschema

import atlas_claim_contract_registry as CONTRACTS
import atlas_profile_registry as ATLAS
import canonical_identity as CI


def rejects(action, label):
    try:
        action()
    except (ValueError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid claim contract accepted: " + label)


def _write(path, document):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=2)
        handle.write("\n")


def main():
    registry, _raw = CONTRACTS.load_registry()
    assert CONTRACTS.registry_semantic_sha256() == (
        CONTRACTS.PROPOSAL_REGISTRY_SEMANTIC_SHA256)
    assert registry["activation"] == "proposal-only"
    assert registry["product_authority"] is False
    assert registry["registry_version"] == (
        "autotqft-atlas-claim-contracts@proposal-14")
    assert (
        "demonstrated_full_scale_exact_claim_bundle_validation_feasibility"
        in registry["open_requirements"])
    assert not any(
        "streaming" in requirement
        for requirement in registry["open_requirements"])
    assert registry["identity_domain_registry"]["registry_version"] == (
        "autotqft-identity-domains@atlas-proposal-9")
    assert registry["subject_artifact_registry"]["registry_version"] == (
        "autotqft-atlas-subject-artifacts@proposal-10")
    assert len(registry["identity_profile_bindings"]) == 28
    assert len(CONTRACTS.registry_semantic_sha256()) == 64
    assert {row["id"] for row in registry["proposition_sections"]} == {
        "categorical_profiles", "core_data", "core_predicates",
        "edge_propositions"}
    rejects(
        lambda: CONTRACTS.load_registry(require_released=True),
        "proposal contract acquired release authority")

    profiles = {
        row["id"]: CONTRACTS.identity_profile(registry, row["id"])
        for row in registry["identity_profile_bindings"]}
    assert profiles["scientific_claim_key"]["namespace"] == "CK"
    assert profiles["scientific_claim_record"]["namespace"] == "CL"
    assert profiles["scientific_assessment_record"]["namespace"] == "AS"
    assert profiles["scientific_attempt_record"]["namespace"] == "AT"
    assert profiles["scientific_assurance_bundle"]["namespace"] == "AB"
    assert profiles[
        "scientific_evidence_replay_result"]["namespace"] == "ER"
    assert profiles["scientific_claim_admission_manifest"]["namespace"] == "AM"
    assert profiles["scientific_claim_admission_receipt"]["namespace"] == "AR"
    assert profiles[
        "scientific_claim_dependency_impact_proof"]["namespace"] == "DI"
    assert profiles["scientific_claim_lifecycle_event"]["namespace"] == "LE"
    assert profiles["scientific_claim_state_fold"]["namespace"] == "CS"
    assert profiles[
        "scientific_claim_validation_suite_manifest"]["namespace"] == "VS"
    assert profiles["scientific_claim_validity_event"]["namespace"] == "VE"
    assert profiles["scientific_claim_availability_event"]["namespace"] == "AV"
    assert profiles["scientific_claim_availability_fold"]["namespace"] == "AF"
    assert profiles[
        "scientific_claim_policy_coverage_event"]["namespace"] == "PE"
    assert profiles[
        "scientific_claim_policy_coverage_fold"]["namespace"] == "PF"
    assert profiles["scientific_current_policy_manifest"]["namespace"] == "PM"
    assert profiles[
        "scientific_evidence_availability_scope"]["namespace"] == "AQ"
    assert profiles["scientific_expected_run_manifest"]["namespace"] == "XM"
    assert profiles["scientific_expected_run_receipt"]["namespace"] == "XR"
    assert profiles["atlas_assembled_revision"]["namespace"] == "SA"
    assert profiles["atlas_edge_catalog_revision"]["namespace"] == "EC"
    assert profiles[
        "scientific_atlas_release_scope_manifest"]["namespace"] == "RS"
    assert profiles[
        "scientific_current_claim_conflict_report"]["namespace"] == "CF"
    assert profiles[
        "scientific_edge_catalog_scope_manifest"]["namespace"] == "ES"
    assert profiles[
        "scientific_edge_catalog_writer_proposal"]["namespace"] == "EG"
    assert profiles[
        "scientific_guarded_writer_proposal"]["namespace"] == "GW"
    evidence_profile = registry["evidence_reference_profile"]
    assert evidence_profile[
        "requires_declared_logical_locator_profile"] is True
    assert evidence_profile["released_locator_registry_validation"] is False
    assert evidence_profile[
        "separates_locator_parser_and_replay_validator"] is True
    assert evidence_profile[
        "replay_binds_complete_semantic_premise_projection"] is True
    assert evidence_profile[
        "replay_does_not_duplicate_premise_evidence_histories"] is True
    assert evidence_profile[
        "one_exact_assurance_bundle_reference_per_record"] is True
    assert evidence_profile[
        "assurance_bundle_complete_evidence_replay_bijection"] is True
    assert evidence_profile[
        "assurance_bundle_complete_support_item_accounting"] is True
    assert evidence_profile[
        "independent_proof_paths_remain_independent_records"] is True
    assert evidence_profile["released_assurance_bundle_validation"] is False
    requirement_policy = registry["profile_requirement_policy_profile"]
    assert requirement_policy[
        "non_conjunction_requires_all_registered_parents_proved_true"] is True
    assert requirement_policy[
        "proved_true_conjunction_requires_all_registered_conjuncts_proved_true"
    ] is True
    assert requirement_policy[
        "proved_false_conjunction_requires_nonempty_registered_subset_all_proved_false"
    ] is True
    assert requirement_policy[
        "missing_unresolved_or_operational_branch_refutes_conjunction"] is False
    artifact_policy = registry["primary_artifact_policy_profile"]
    assert artifact_policy["value_scoped_effective_role_coverage"] is True
    assert artifact_policy[
        "unbounded_distinct_instances_retained_and_validated"] is True
    assert artifact_policy[
        "connected_additional_artifact_validation"] is True
    assert artifact_policy["proposal_callback_validation"] is True
    assert artifact_policy["released_content_bound_validation"] is False
    state_policy = registry["claim_state_policy_profile"]
    assert state_policy[
        "admission_receipt_required_for_validity_baseline"] is True
    assert state_policy[
        "admission_manifest_closed_under_claim_dependencies"] is True
    assert state_policy["admission_manifest_lineage_is_monotone"] is True
    assert state_policy[
        "dependency_impact_recomputed_against_exact_admission_manifest"] is True
    assert state_policy[
        "no_event_without_admission_establishes_validity"] is False
    assert state_policy[
        "nominal_supersession_changes_scientific_validity"] is False
    assert state_policy[
        "lifecycle_retraction_changes_scientific_validity"] is False
    assert state_policy[
        "operational_outcome_alone_invalidates_claim"] is False
    gate_policy = registry["post_admission_gate_policy_profile"]
    assert gate_policy[
        "expected_run_compares_root_and_logical_closure"] is True
    assert gate_policy[
        "expected_run_requires_independent_manifest_replay"] is True
    assert gate_policy["missing_availability_event_state"] == "NOT_ESTABLISHED"
    assert gate_policy["availability_changes_scientific_validity"] is False
    assert gate_policy[
        "availability_positive_event_requires_complete_resource_closure"] is True
    assert gate_policy[
        "availability_fold_covers_all_admitted_claim_history"] is True
    assert gate_policy[
        "missing_policy_coverage_event_state"] == "NOT_ESTABLISHED"
    assert gate_policy[
        "policy_coverage_changes_scientific_validity"] is False
    assert gate_policy[
        "current_policy_manifest_partitions_complete_in_scope_claim_keys"] is True
    assert gate_policy[
        "all_active_effective_valid_records_require_policy_coverage_and_retention"] is True
    assert gate_policy[
        "missing_or_failed_gate_never_refutes_scientific_claim"] is True
    assert gate_policy[
        "only_exact_positive_current_events_pass_release"] is True
    assembly_policy = registry["assembly_policy_profile"]
    assert assembly_policy[
        "current_records_require_active_effective_validity"] is True
    assert assembly_policy[
        "current_records_are_exact_policy_fold_rows"] is True
    assert assembly_policy[
        "equal_current_values_retain_all_records"] is True
    assert assembly_policy[
        "unequal_current_values_form_typed_conflict_groups"] is True
    assert assembly_policy[
        "source_priority_or_last_writer_resolution"] is False
    assert assembly_policy["conflicted_spines_are_not_assembled"] is True
    assert assembly_policy[
        "assembled_revision_retains_complete_current_claim_records"] is True
    assert assembly_policy[
        "assembled_revision_retains_complete_primary_artifact_union"] is True
    assert assembly_policy[
        "expected_receipts_cover_all_in_scope_historical_claims"] is True
    assert assembly_policy[
        "all_admitted_and_operational_claim_keys_require_policy_scope_membership"
    ] is True
    assert assembly_policy[
        "policy_current_claims_equal_complete_active_effective_valid_state_set"
    ] is True
    assert assembly_policy["release_scope_is_independently_replayed"] is True
    assert assembly_policy[
        "guarded_writer_requires_exact_scope_bijection"] is True
    assert assembly_policy[
        "edge_claim_conflicts_fold_across_the_complete_selected_run"] is True
    assert assembly_policy[
        "edge_catalog_scope_closes_only_the_selected_run_not_the_relation_universe"
    ] is True
    assert assembly_policy[
        "edge_catalog_writer_requires_one_global_active_revision"] is True
    assert assembly_policy[
        "external_annex_edges_never_enter_the_product_projection"] is True
    assert assembly_policy["proposal_writer_mutates_product"] is False
    assert (
        "product_authoritative_artifact_locator_registry"
        in registry["open_requirements"])
    assert (
        "product_authoritative_evidence_parser_and_replay_validators"
        in registry["open_requirements"])
    assert (
        "released_content_bound_subject_artifact_policy_enforcement_in_claim_records"
        in registry["open_requirements"])
    assert (
        "released_evidence_availability_events_and_typed_state_fold"
        in registry["open_requirements"])
    assert (
        "released_policy_coverage_events_and_typed_state_fold"
        in registry["open_requirements"])
    assert (
        "released_claim_admission_receipt_state_events_and_folds"
        in registry["open_requirements"])
    assert (
        "released_expected_run_manifest_and_receipt_validator"
        in registry["open_requirements"])
    assert (
        "independent_cross_language_claim_bundle_codec_replay"
        in registry["open_requirements"])
    assert (
        "released_guarded_claim_writer"
        in registry["open_requirements"])
    assert (
        "released_global_edge_catalog_conflict_assembly_and_writer"
        in registry["open_requirements"])
    assert (
        "complete_lossless_operational_outcome_inventory_and_mapping"
        in registry["open_requirements"])
    assert (
        "released_content_bound_edge_profile_and_witness_validators"
        in registry["open_requirements"])

    atlas, _atlas_raw = ATLAS.load_registry()
    assert registry["atlas_profile_registry"]["semantic_sha256"] == (
        CONTRACTS.atlas_semantic_sha256(atlas))

    # Presentation whitespace is not a mathematical registry change.
    compact = CI.loads_exact_json(CI.canonical_json(registry))
    assert CONTRACTS.registry_semantic_sha256() == (
        __import__("hashlib").sha256(CI.canonical_bytes(compact)).hexdigest())

    with tempfile.TemporaryDirectory(
            prefix="autotqft-atlas-claim-contract-") as root:
        def mutated(name, mutate):
            document = copy.deepcopy(registry)
            mutate(document)
            path = os.path.join(root, name)
            _write(path, document)
            return path

        self_release = mutated(
            "self-release.json",
            lambda document: document.update(activation="released"))
        rejects(
            lambda: CONTRACTS.load_registry(self_release),
            "proposal self-release")

        atlas_drift = mutated(
            "atlas-drift.json",
            lambda document: document["atlas_profile_registry"].update(
                semantic_sha256="0" * 64))
        rejects(
            lambda: CONTRACTS.load_registry(atlas_drift),
            "different Atlas semantics")

        missing_attempt = mutated(
            "missing-attempt.json",
            lambda document: document["identity_profile_bindings"].pop(1))
        rejects(
            lambda: CONTRACTS.load_registry(missing_attempt),
            "missing attempt identity")

        wrong_identity_authority = mutated(
            "wrong-identity-authority.json",
            lambda document: document["identity_domain_registry"].update(
                semantic_sha256="0" * 64))
        rejects(
            lambda: CONTRACTS.load_registry(wrong_identity_authority),
            "claim contract detached from successor identity authority")

        wrong_subject_artifacts = mutated(
            "wrong-subject-artifacts.json",
            lambda document: document["subject_artifact_registry"].update(
                semantic_sha256="0" * 64))
        rejects(
            lambda: CONTRACTS.load_registry(wrong_subject_artifacts),
            "claim contract detached from subject/artifact semantics")

        merged_parser_replayer = mutated(
            "merged-parser-replayer.json",
            lambda document: document["evidence_reference_profile"].update(
                separates_artifact_parser_and_replay_validator=False))
        rejects(
            lambda: CONTRACTS.load_registry(merged_parser_replayer),
            "parser and replayer collapsed")

        ambiguous_proof_set = mutated(
            "ambiguous-proof-set.json",
            lambda document: document["evidence_reference_profile"].update(
                one_exact_assurance_bundle_reference_per_record=False))
        rejects(
            lambda: CONTRACTS.load_registry(ambiguous_proof_set),
            "record admitted an ambiguous evidence support set")

        bounded_artifacts = mutated(
            "bounded-artifacts.json",
            lambda document: document["primary_artifact_policy_profile"].update(
                unbounded_distinct_instances_retained_and_validated=False))
        rejects(
            lambda: CONTRACTS.load_registry(bounded_artifacts),
            "claim contract imposed an artifact-instance upper bound")

        absence_is_negative = mutated(
            "absence-is-negative.json",
            lambda document: document["primary_artifact_policy_profile"].update(
                absence_of_positive_witness_is_nonterminal=False))
        rejects(
            lambda: CONTRACTS.load_registry(absence_is_negative),
            "claim contract promoted a missing witness to a negative")

        missing_branch_refutes = mutated(
            "missing-branch-refutes.json",
            lambda document: document[
                "profile_requirement_policy_profile"].update(
                    missing_unresolved_or_operational_branch_refutes_conjunction=
                        True))
        rejects(
            lambda: CONTRACTS.load_registry(missing_branch_refutes),
            "claim contract made an absent conjunction branch a refutation")

        missing_availability_passes = mutated(
            "missing-availability-passes.json",
            lambda document: document[
                "post_admission_gate_policy_profile"].update(
                    missing_availability_event_state="AVAILABLE"))
        rejects(
            lambda: CONTRACTS.load_registry(missing_availability_passes),
            "absence of availability evidence passed a release gate")

        policy_failure_invalidates = mutated(
            "policy-failure-invalidates.json",
            lambda document: document[
                "post_admission_gate_policy_profile"].update(
                    policy_coverage_changes_scientific_validity=True))
        rejects(
            lambda: CONTRACTS.load_registry(policy_failure_invalidates),
            "policy coverage rewrote scientific validity")

        partial_availability_closure = mutated(
            "partial-availability-closure.json",
            lambda document: document[
                "post_admission_gate_policy_profile"].update(
                    availability_positive_event_requires_complete_resource_closure=
                        False))
        rejects(
            lambda: CONTRACTS.load_registry(partial_availability_closure),
            "availability passed with a partial resource closure")

        select_one_compatible_record = mutated(
            "select-one-compatible-record.json",
            lambda document: document[
                "post_admission_gate_policy_profile"].update(
                    all_active_effective_valid_records_require_policy_coverage_and_retention=
                        False))
        rejects(
            lambda: CONTRACTS.load_registry(select_one_compatible_record),
            "policy coverage selected one active valid record and hid another")

        priority_conflict_resolution = mutated(
            "priority-conflict-resolution.json",
            lambda document: document["assembly_policy_profile"].update(
                source_priority_or_last_writer_resolution=True))
        rejects(
            lambda: CONTRACTS.load_registry(priority_conflict_resolution),
            "assembly resolved scientific conflicts by source priority")

        false_conjunction_requires_all = mutated(
            "false-conjunction-requires-all.json",
            lambda document: document[
                "profile_requirement_policy_profile"].update(
                    proved_false_conjunction_requires_nonempty_registered_subset_all_proved_false=
                        False))
        rejects(
            lambda: CONTRACTS.load_registry(false_conjunction_requires_all),
            "claim contract lost exact false-conjunct semantics")

        conflict_downgrade = mutated(
            "conflict-downgrade.json",
            lambda document: document["value_relation_profiles"][0].update(
                unequal_values="prefer_latest"))
        rejects(
            lambda: CONTRACTS.load_registry(conflict_downgrade),
            "last-writer-wins conflict semantics")

        missing_blocker = mutated(
            "missing-blocker.json",
            lambda document: document["open_requirements"].pop())
        rejects(
            lambda: CONTRACTS.load_registry(missing_blocker),
            "proposal hid a release blocker")

    print(
        "atlas_claim_contract_registry_test: exact Atlas binding, "
        "CK/CL/AS/AT/ER/AB plus admission/state/post-admission identities, "
        "evidence and gate policies, conflicts, and non-release controls pass")


if __name__ == "__main__":
    main()
