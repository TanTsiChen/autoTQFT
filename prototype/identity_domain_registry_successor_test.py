"""Adversarial controls for the proposal-only successor identity authority."""

import copy
import json
import os
import tempfile

import jsonschema

import canonical_identity as CI
import identity_domain_registry as BASE
import identity_domain_registry_successor as SUCCESSOR


def rejects(action, label):
    try:
        action()
    except (ValueError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid successor identity registry accepted: " + label)


def _write(path, document):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(document, handle, indent=2)
        handle.write("\n")


def main():
    registry, _raw = SUCCESSOR.load_registry()
    digest = SUCCESSOR.registry_semantic_sha256()
    assert digest == SUCCESSOR.PROPOSAL_REGISTRY_SEMANTIC_SHA256
    assert len(digest) == 64
    assert registry["activation"] == "proposal-only"
    assert registry["product_authority"] is False
    assert registry["registry_version"] == (
        "autotqft-identity-domains@atlas-proposal-9")
    assert len(registry["additional_entries"]) == 50
    assert len(SUCCESSOR.effective_entries(registry)) == 69
    assert SUCCESSOR.base_registry_binding()["file_sha256"] == (
        SUCCESSOR.BASE_REGISTRY_SHA256)
    assert BASE.registry_sha256(BASE.load_registry(
        BASE.proposal_registry_path())) == SUCCESSOR.BASE_REGISTRY_SHA256
    rejects(
        lambda: SUCCESSOR.load_registry(require_released=True),
        "proposal registry acquired release authority")

    base_profile = {
        "object_kind": "based_ring",
        "identity_profile": "based-ring-canonical-key@v1",
        "equivalence_ruleset": "unit-duality-layout-lexmin@v1",
    }
    assert SUCCESSOR.resolve_profile(
        registry, **base_profile)["domain"] == (
            "autotqft.based-ring@isomorphism-v1")
    claim_profile = {
        "object_kind": "scientific_claim_record",
        "identity_profile": "scientific-claim-record-body@v1",
        "equivalence_ruleset": "exact-claim-record-body-equality@v1",
    }
    claim_entry = SUCCESSOR.resolve_profile(registry, **claim_profile)
    assert (claim_entry["domain"], claim_entry["namespace"]) == (
        "autotqft.atlas.scientific-claim@v1", "CL")
    identity = SUCCESSOR.mint_registered_identity(
        registry, claim_profile,
        {"schema": "scientific-claim-record-body@v1", "control": "exact"},
        expected_registry_semantic_sha256=digest)
    assert SUCCESSOR.validate_registered_identity(
        registry, claim_profile, identity,
        expected_registry_semantic_sha256=digest) is identity
    claim_profile_v2 = {
        "object_kind": "scientific_claim_record",
        "identity_profile": "scientific-claim-record-body@v2",
        "equivalence_ruleset": "exact-claim-record-body-equality@v2",
    }
    claim_entry_v2 = SUCCESSOR.resolve_profile(registry, **claim_profile_v2)
    assert (claim_entry_v2["domain"], claim_entry_v2["namespace"]) == (
        "autotqft.atlas.scientific-claim@v2", "CL")
    state_profiles = {
        "scientific_claim_admission_manifest": (
            "scientific-claim-admission-manifest-body@v1", "AM"),
        "scientific_claim_admission_receipt": (
            "scientific-claim-admission-receipt-body@v1", "AR"),
        "scientific_claim_availability_event": (
            "scientific-claim-availability-event-body@v1", "AV"),
        "scientific_claim_availability_fold": (
            "scientific-claim-availability-fold-body@v1", "AF"),
        "scientific_claim_dependency_impact_proof": (
            "scientific-claim-dependency-impact-proof-body@v1", "DI"),
        "scientific_claim_lifecycle_event": (
            "scientific-claim-lifecycle-event-body@v1", "LE"),
        "scientific_claim_policy_coverage_event": (
            "scientific-claim-policy-coverage-event-body@v1", "PE"),
        "scientific_claim_policy_coverage_fold": (
            "scientific-claim-policy-coverage-fold-body@v1", "PF"),
        "scientific_claim_state_fold": (
            "scientific-claim-state-fold-body@v1", "CS"),
        "scientific_claim_validation_suite_manifest": (
            "scientific-claim-validation-suite-body@v1", "VS"),
        "scientific_claim_validity_event": (
            "scientific-claim-validity-event-body@v1", "VE"),
        "scientific_current_policy_manifest": (
            "scientific-current-policy-manifest-body@v1", "PM"),
        "scientific_evidence_availability_scope": (
            "scientific-evidence-availability-scope-body@v1", "AQ"),
        "scientific_expected_run_manifest": (
            "scientific-expected-run-item-manifest-body@v1", "XM"),
        "scientific_expected_run_receipt": (
            "scientific-expected-run-completion-receipt-body@v1", "XR"),
        "atlas_assembled_revision": (
            "atlas-assembled-spine-revision-body@v1", "SA"),
        "atlas_edge_catalog_revision": (
            "atlas-edge-catalog-revision-body@v1", "EC"),
        "scientific_atlas_release_scope_manifest": (
            "scientific-atlas-release-scope-manifest-body@v1", "RS"),
        "scientific_current_claim_conflict_report": (
            "scientific-current-claim-conflict-report-body@v1", "CF"),
        "scientific_edge_catalog_scope_manifest": (
            "scientific-edge-catalog-scope-manifest-body@v1", "ES"),
        "scientific_edge_catalog_writer_proposal": (
            "scientific-edge-catalog-writer-proposal-body@v1", "EG"),
        "scientific_guarded_writer_proposal": (
            "scientific-guarded-writer-proposal-body@v1", "GW"),
    }
    for object_kind, (identity_profile, namespace) in state_profiles.items():
        entry = SUCCESSOR.resolve_profile(
            registry,
            object_kind=object_kind,
            identity_profile=identity_profile,
            equivalence_ruleset={
                "scientific_claim_admission_manifest":
                    "exact-closed-admission-manifest-body-equality@v1",
                "scientific_claim_admission_receipt":
                    "exact-claim-admission-receipt-body-equality@v1",
                "scientific_claim_availability_event":
                    "exact-claim-availability-event-body-equality@v1",
                "scientific_claim_availability_fold":
                    "exact-claim-availability-fold-body-equality@v1",
                "scientific_claim_dependency_impact_proof":
                    "exact-dependency-impact-proof-body-equality@v1",
                "scientific_claim_lifecycle_event":
                    "exact-claim-lifecycle-event-body-equality@v1",
                "scientific_claim_policy_coverage_event":
                    "exact-claim-policy-coverage-event-body-equality@v1",
                "scientific_claim_policy_coverage_fold":
                    "exact-claim-policy-coverage-fold-body-equality@v1",
                "scientific_claim_state_fold":
                    "exact-claim-state-fold-body-equality@v1",
                "scientific_claim_validation_suite_manifest":
                    "exact-validation-suite-manifest-body-equality@v1",
                "scientific_claim_validity_event":
                    "exact-claim-validity-event-body-equality@v1",
                "scientific_current_policy_manifest":
                    "exact-current-policy-manifest-body-equality@v1",
                "scientific_evidence_availability_scope":
                    "exact-evidence-availability-scope-body-equality@v1",
                "scientific_expected_run_manifest":
                    "exact-independently-replayed-expected-run-manifest-body-equality@v1",
                "scientific_expected_run_receipt":
                    "exact-expected-versus-produced-item-receipt-body-equality@v1",
                "atlas_assembled_revision":
                    "exact-closed-atlas-assembled-revision-body-equality@v1",
                "atlas_edge_catalog_revision":
                    "exact-closed-atlas-edge-catalog-revision-body-equality@v1",
                "scientific_atlas_release_scope_manifest":
                    "exact-atlas-release-scope-manifest-body-equality@v1",
                "scientific_current_claim_conflict_report":
                    "exact-current-claim-conflict-report-body-equality@v1",
                "scientific_edge_catalog_scope_manifest":
                    "exact-selected-run-edge-catalog-scope-body-equality@v1",
                "scientific_edge_catalog_writer_proposal":
                    "exact-nonmutating-edge-catalog-writer-proposal-body-equality@v1",
                "scientific_guarded_writer_proposal":
                    "exact-nonmutating-guarded-writer-proposal-body-equality@v1",
            }[object_kind])
        assert entry["namespace"] == namespace

    ribbon_profile = {
        "object_kind": "ribbon_refinement_child",
        "identity_profile": "ribbon-refinement-child-key@v2",
        "equivalence_ruleset":
            "restricted-balanced-and-induced-spherical-child-equivalence@v2",
    }
    ribbon_entry = SUCCESSOR.resolve_profile(registry, **ribbon_profile)
    assert ribbon_entry["domain"] == (
        "autotqft.atlas.subject.ribbon-child@"
        "balanced-induced-spherical-equivalence-v2")
    rejects(
        lambda: SUCCESSOR.resolve_profile(
            registry,
            object_kind="ribbon_refinement_child",
            identity_profile="ribbon-refinement-child-key@v1",
            equivalence_ruleset=
                "restricted-balanced-child-equivalence-with-lineage@v1"),
        "superseded unreleased ribbon v1 remained current")
    assert "ribbon_subject_identity_coordinate_decision" not in (
        registry["open_requirements"])

    edge_profiles = (
        ({
            "object_kind": "scientific_edge_key",
            "identity_profile": "scientific-edge-key-body@v1",
            "equivalence_ruleset":
                "exact-edge-profile-key-endpoints-and-context-equality@v1",
        }, "EK"),
        ({
            "object_kind": "atlas_edge_witness_artifact",
            "identity_profile": "scientific-edge-witness-body@v1",
            "equivalence_ruleset": "exact-edge-witness-body-equality@v1",
        }, "EW"),
        ({
            "object_kind": "external_source_record",
            "identity_profile": "external-source-record-key@v1",
            "equivalence_ruleset":
                "exact-source-and-captured-record-envelope-equality@v1",
        }, "EX"),
    )
    for profile, namespace in edge_profiles:
        assert SUCCESSOR.resolve_profile(
            registry, **profile)["namespace"] == namespace

    migration_query_profiles = (
        ({
            "object_kind": "migration_disposition_manifest",
            "identity_profile": "migration-disposition-manifest-body@v1",
            "equivalence_ruleset":
                "exact-all-occurrence-disposition-manifest-equality@v1",
        }, "MD"),
        ({
            "object_kind": "migration_occurrence_disposition",
            "identity_profile": "migration-occurrence-disposition-body@v1",
            "equivalence_ruleset":
                "exact-reviewed-occurrence-disposition-body-equality@v1",
        }, "MO"),
        ({
            "object_kind": "scientific_public_count_report",
            "identity_profile": "scientific-public-count-report-body@v1",
            "equivalence_ruleset":
                "exact-snapshot-domain-qualified-count-report-equality@v1",
        }, "QC"),
        ({
            "object_kind": "scientific_public_query_scope",
            "identity_profile": "scientific-public-query-scope-body@v1",
            "equivalence_ruleset":
                "exact-independent-public-record-scope-equality@v1",
        }, "QS"),
        ({
            "object_kind": "scientific_public_view_snapshot",
            "identity_profile": "scientific-public-view-snapshot-body@v1",
            "equivalence_ruleset":
                "exact-four-way-public-view-snapshot-equality@v1",
        }, "QV"),
    )
    for profile, namespace in migration_query_profiles:
        assert SUCCESSOR.resolve_profile(
            registry, **profile)["namespace"] == namespace

    with tempfile.TemporaryDirectory(
            prefix="autotqft-successor-identity-") as root:
        def mutated(name, mutate):
            document = copy.deepcopy(registry)
            mutate(document)
            path = os.path.join(root, name)
            _write(path, document)
            return path

        wrong_base = mutated(
            "wrong-base.json",
            lambda document: document["base_registry"].update(
                file_sha256="0" * 64))
        rejects(
            lambda: SUCCESSOR.load_registry(wrong_base),
            "successor detached from immutable base")

        duplicate_domain = mutated(
            "duplicate-domain.json",
            lambda document: document["additional_entries"][1].update(
                domain=document["additional_entries"][0]["domain"]))
        rejects(
            lambda: SUCCESSOR.load_registry(duplicate_domain),
            "one domain assigned to multiple profiles")

        reordered = mutated(
            "reordered.json",
            lambda document: document["additional_entries"].reverse())
        rejects(
            lambda: SUCCESSOR.load_registry(reordered),
            "noncanonical profile order")

        semantic_drift = mutated(
            "semantic-drift.json",
            lambda document: document["additional_entries"][0].update(
                domain=document["additional_entries"][0]["domain"] + "-drift"))
        # The proposal schema permits a future domain change, but a current
        # consumer must not silently reinterpret the same proposal version.
        SUCCESSOR.load_registry(semantic_drift)
        rejects(
            lambda: SUCCESSOR.load_registry(
                semantic_drift,
                expected_semantic_sha256=
                    SUCCESSOR.PROPOSAL_REGISTRY_SEMANTIC_SHA256),
            "consumer accepted unpinned domain/ruleset semantics")

        missing_blocker = mutated(
            "missing-blocker.json",
            lambda document: document["open_requirements"].pop())
        rejects(
            lambda: SUCCESSOR.load_registry(missing_blocker),
            "proposal hid a release blocker")

    changed = copy.deepcopy(registry)
    changed["additional_entries"][0]["namespace"] = "ZZ"
    rejects(
        lambda: SUCCESSOR.resolve_profile(
            changed, **claim_profile,
            expected_registry_semantic_sha256=digest),
        "post-load registry mutation")
    rejects(
        lambda: SUCCESSOR.resolve_profile(
            registry,
            object_kind="scientific_claim_record",
            identity_profile="caller-selected-profile@v1",
            equivalence_ruleset="exact-claim-record-body-equality@v1"),
        "caller-selected identity profile")

    CI.canonical_bytes(registry)
    print(
        "identity_domain_registry_successor_test: immutable-base binding, "
        "effective-union uniqueness, versioned MC-4 assurance/admission/state/"
        "post-admission profiles, registered minting, and proposal authority "
        "controls pass")


if __name__ == "__main__":
    main()
