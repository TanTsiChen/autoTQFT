"""Controls for the scalar/A1-only ADR-0042 closure profile universe."""

import closed_artifact_closure as CLOSURE
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_category_v2_release_profile_registry as PROFILES
import solver_verifier_cr1_independent_c7 as INDEPENDENT_C7


def main():
    base, registry = PROFILES._compiled_registry_pair()
    assert base.document["registry_id"] == (
        INDEPENDENT_C7.COMBINED_PROFILE_REGISTRY_ID)
    assert registry.document["registry_id"] == (
        PROFILES.COMBINED_PROFILE_REGISTRY_ID)
    assert len(base._profiles) == PROFILES.BASE_PROFILE_COUNT == 70
    assert len(registry._profiles) == PROFILES.COMBINED_PROFILE_COUNT == 80

    added = set(registry._profiles) - set(base._profiles)
    assert added == {
        CLOSURE.PROFILE_REGISTRY_SCHEMA,
        CLOSURE.MANIFEST_SCHEMA,
        "spec@v3",
        "exact-runtime-attestation@v3",
        RELEASE.ROUTE_SCHEMA,
        RELEASE.ASSURANCE_SCHEMA,
        RELEASE.MEMBERSHIP_SCHEMA,
        RELEASE.PAIR_SCHEMA,
        RELEASE.SCOPE_SCHEMA,
        RELEASE.PARTITION_SCHEMA,
    }
    assert not any(
        schema in registry._profiles for schema in (
            "spec@v2",
            "matrix-equivalence-pair-result@v1-candidate",
            "matrix-equivalence-persisted-replay@v1-candidate"))
    assurance_rules = dict(
        registry._profiles[RELEASE.ASSURANCE_SCHEMA].dependency_rules)
    membership_rules = dict(
        registry._profiles[RELEASE.MEMBERSHIP_SCHEMA].dependency_rules)
    assert assurance_rules["membership_claim"] == (RELEASE.MEMBERSHIP_SCHEMA,)
    assert "release_assurance" not in membership_rules
    assert registry.scientific_authority is False

    print(
        "solver_verifier_category_v2_release_profile_registry_test: exact "
        "70-profile independent-C7 base plus ten scalar/A1 release profiles, "
        "no matrix inventory, and no scientific/released/product authority "
        "passed")


if __name__ == "__main__":
    main()
