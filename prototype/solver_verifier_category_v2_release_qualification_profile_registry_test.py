"""Controls for the ADR-0042 assurance-qualification profile universe."""

import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_category_v2_release_profile_registry as BASE
import solver_verifier_category_v2_release_qualification_candidate as QUAL
import solver_verifier_category_v2_release_qualification_profile_registry as PROFILES


def main():
    base, registry = PROFILES._compiled_registry_pair()
    assert base.document["registry_id"] == BASE.COMBINED_PROFILE_REGISTRY_ID
    assert registry.document["registry_id"] == (
        PROFILES.COMBINED_PROFILE_REGISTRY_ID)
    assert len(base._profiles) == PROFILES.BASE_PROFILE_COUNT == 80
    assert len(registry._profiles) == PROFILES.COMBINED_PROFILE_COUNT == 83
    assert set(registry._profiles) - set(base._profiles) == {
        QUAL.QUALIFICATION_RUNTIME_SCHEMA,
        QUAL.PAIR_QUALIFICATION_SCHEMA,
        QUAL.PARTITION_QUALIFICATION_SCHEMA,
    }
    pair_rules = dict(
        registry._profiles[
            QUAL.PAIR_QUALIFICATION_SCHEMA].dependency_rules)
    partition_rules = dict(
        registry._profiles[
            QUAL.PARTITION_QUALIFICATION_SCHEMA].dependency_rules)
    runtime_rules = dict(
        registry._profiles[
            QUAL.QUALIFICATION_RUNTIME_SCHEMA].dependency_rules)
    assert pair_rules["qualified_pair_claim"] == (RELEASE.PAIR_SCHEMA,)
    assert pair_rules["matching_release_assurance"] == (
        RELEASE.ASSURANCE_SCHEMA,)
    assert partition_rules["qualified_partition_claim"] == (
        RELEASE.PARTITION_SCHEMA,)
    assert partition_rules["pair_assurance_qualification"] == (
        QUAL.PAIR_QUALIFICATION_SCHEMA,)
    assert "qualification_profile_registry" not in runtime_rules
    assert runtime_rules["runtime_source_artifact"] == (
        "implementation-source@v1", "json-document-source@v1",
        "json-schema-source@v1", "julia-source@v1", "python-source@v1")
    assert registry.scientific_authority is False

    print(
        "solver_verifier_category_v2_release_qualification_profile_"
        "registry_test: exact 80-profile base plus typed Runtime and pair/"
        "partition support profiles, transitive assurance/source closure, "
        "and no scientific/"
        "released/product authority passed")


if __name__ == "__main__":
    main()
