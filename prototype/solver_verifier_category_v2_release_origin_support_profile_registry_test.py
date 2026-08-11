"""Controls for the additive selected-proposal origin-support profiles."""

import closed_artifact_closure as CLOSURE
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_category_v2_release_origin_support_candidate as SUPPORT
import solver_verifier_category_v2_release_origin_support_profile_registry as PROFILES
import solver_verifier_category_v2_release_qualification_candidate as QUAL
import solver_verifier_category_v2_release_qualification_profile_registry as BASE


def main():
    base, registry = PROFILES._compiled_registry_pair()
    assert base.document["registry_id"] == BASE.COMBINED_PROFILE_REGISTRY_ID
    assert registry.document["registry_id"] == (
        PROFILES.COMBINED_PROFILE_REGISTRY_ID)
    assert len(base._profiles) == PROFILES.BASE_PROFILE_COUNT == 83
    assert len(registry._profiles) == PROFILES.COMBINED_PROFILE_COUNT == 85
    assert set(registry._profiles) - set(base._profiles) == {
        SUPPORT.ORIGIN_SUPPORT_SCHEMA,
        SUPPORT.PARTITION_ORIGIN_SUPPORT_SCHEMA,
    }

    support_rules = dict(
        registry._profiles[SUPPORT.ORIGIN_SUPPORT_SCHEMA].dependency_rules)
    assert support_rules["origin_supported_membership"] == (
        RELEASE.MEMBERSHIP_SCHEMA,)
    assert support_rules["matching_release_assurance"] == (
        RELEASE.ASSURANCE_SCHEMA,)
    assert support_rules["origin_support_source_manifest"] == (
        CLOSURE.MANIFEST_SCHEMA,)
    assert frozenset(support_rules["proposal_route_root"]) == frozenset((
        "scientific-scalar-category-receipt-chain-root@v1-candidate",
        "scientific-a1-symmetry-receipt-root@v1-candidate",
    ))
    assert support_rules["selected_proposal_origin"] == (
        "scientific-proposal-origin@v1-candidate",)

    partition_rules = dict(
        registry._profiles[
            SUPPORT.PARTITION_ORIGIN_SUPPORT_SCHEMA].dependency_rules)
    assert partition_rules["partition_assurance_qualification"] == (
        QUAL.PARTITION_QUALIFICATION_SCHEMA,)
    assert partition_rules["membership_origin_support"] == (
        SUPPORT.ORIGIN_SUPPORT_SCHEMA,)
    assert registry.scientific_authority is False

    print(
        "solver_verifier_category_v2_release_origin_support_profile_"
        "registry_test: immutable 83-profile predecessor plus two typed "
        "origin-support profiles, exact cross-layer dependencies, and no "
        "scientific/released/product authority passed")


if __name__ == "__main__":
    main()
