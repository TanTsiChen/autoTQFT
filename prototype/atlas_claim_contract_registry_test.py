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
        "autotqft-atlas-claim-contracts@proposal-3")
    assert registry["identity_domain_registry"]["registry_version"] == (
        "autotqft-identity-domains@atlas-proposal-2")
    assert registry["subject_artifact_registry"]["registry_version"] == (
        "autotqft-atlas-subject-artifacts@proposal-2")
    assert len(registry["identity_profile_bindings"]) == 5
    assert len(CONTRACTS.registry_semantic_sha256()) == 64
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
    assert profiles[
        "scientific_evidence_replay_result"]["namespace"] == "ER"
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
        "one_intended_assurance_bundle_reference_per_record"] is True
    assert evidence_profile["released_assurance_bundle_validation"] is False
    assert (
        "product_authoritative_artifact_locator_registry"
        in registry["open_requirements"])
    assert (
        "product_authoritative_evidence_parser_and_replay_validators"
        in registry["open_requirements"])
    assert (
        "subject_artifact_policy_enforcement_in_claim_records"
        in registry["open_requirements"])
    assert (
        "evidence_availability_event_and_typed_state_fold"
        in registry["open_requirements"])
    assert (
        "policy_coverage_event_and_typed_state_fold"
        in registry["open_requirements"])
    assert (
        "claim_validity_dependency_and_lifecycle_events_and_folds"
        in registry["open_requirements"])
    assert (
        "expected_run_item_manifest_and_receipt_comparison"
        in registry["open_requirements"])
    assert (
        "independent_cross_language_claim_bundle_codec_replay"
        in registry["open_requirements"])
    assert (
        "claim_admission_receipt_and_guarded_writer"
        in registry["open_requirements"])
    assert (
        "complete_lossless_operational_outcome_inventory_and_mapping"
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
                one_intended_assurance_bundle_reference_per_record=False))
        rejects(
            lambda: CONTRACTS.load_registry(ambiguous_proof_set),
            "record admitted an ambiguous evidence support set")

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
        "atlas_claim_contract_registry_test: exact Atlas binding, CK/CL/AS/AT/ER "
        "separation, evidence roles, conflicts, and non-release controls pass")


if __name__ == "__main__":
    main()
