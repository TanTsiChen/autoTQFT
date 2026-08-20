"""Explicit G4 differential for the complete flat current subject contract.

This test intentionally loads the complete historical v2--v12 predecessor
chain. It is not an ordinary current-loader or development-push dependency.
"""

import atlas_subject_artifact_current_candidate as CURRENT
import atlas_subject_artifact_effective_v12 as HISTORICAL
import canonical_identity as CI


PROJECTED_FIELDS = (
    "artifact_bindings", "artifact_record_identity_profiles",
    "subject_bindings", "subject_default_artifacts",
    "profile_artifact_policies", "legacy_compatibility_dispositions",
    "open_requirements",
)


def main():
    current = CURRENT.open_default_current_subject_artifact_registry()
    historical, _raw = HISTORICAL.load_registry(
        expected_semantic_sha256=
            HISTORICAL.PROPOSAL_REGISTRY_SEMANTIC_SHA256)

    for field in PROJECTED_FIELDS:
        assert CI.canonical_bytes(current.document[field]) == (
            CI.canonical_bytes(historical[field]))
    assert "source_registry_closure" not in current.document
    assert current.document[
        "historical_source_chain_required_at_runtime"] is False

    for artifact_id in current.artifact_binding_ids:
        historical_rows = {
            row["id"]: row for row in historical["artifact_bindings"]}
        assert CI.canonical_bytes(
            current.resolve_artifact_binding(artifact_id)) == (
                CI.canonical_bytes(historical_rows[artifact_id]))
        historical_profiles = {
            row["id"]: row["identity_profile"]
            for row in historical["artifact_record_identity_profiles"]}
        assert CI.canonical_bytes(
            current.resolve_artifact_record_identity_profile(artifact_id)) == (
                CI.canonical_bytes(historical_profiles[artifact_id]))

    assert current.scientific_authority is False
    assert current.admission_authority is False
    assert current.release_authority is False
    assert current.writer_authority is False
    assert current.product_authority is False
    assert current.migration_authority is False
    assert current.compatibility_authority is False
    assert historical["product_authority"] is False

    print(
        "atlas_subject_artifact_current_historical_differential_test: the "
        "flat current artifact exactly equals all seven effective-v12 "
        "semantic/nonclaim collections while the twelve-registry source "
        "chain remains G4-only; every downstream authority remains absent")


if __name__ == "__main__":
    main()
