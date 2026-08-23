"""Exact differential controls for the flat-current 33--88 profile graph."""

import closed_artifact_closure as CLOSURE
import scalar_a1_release_current_profile_registry as CURRENT
import scalar_a1_release_profile_registry_snapshot as FROZEN_SNAPSHOT
import solver_verifier_category_v2_release_candidate as RELEASE
import solver_verifier_category_v2_release_origin_support_profile_registry \
    as FROZEN_SOURCE
import solver_verifier_cr1_adapter as CR1


def _rows(registry):
    return {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]
    }


def main():
    frozen = (
        FROZEN_SOURCE.
        compile_category_v2_release_origin_support_profile_registry_candidate())
    frozen_snapshot, _frozen_snapshot_raw = FROZEN_SNAPSHOT.load_registry()
    assert frozen.document == frozen_snapshot
    current = CURRENT.compile_current_origin_support_profile_registry_candidate()
    frozen_rows = _rows(frozen)
    current_rows = _rows(current)
    assert len(frozen_rows) == 85
    assert len(current_rows) == 88
    assert set(current_rows) - set(frozen_rows) == {
        "identity-domain-registry@v1",
        "atlas-subject-artifact-current-registry@v1-candidate",
        "atlas-validator-component-current-registry@v1-candidate",
    }
    assert {
        schema for schema in frozen_rows
        if frozen_rows[schema] != current_rows[schema]
    } == {
        CR1.CR1_RUNTIME_SCHEMA,
        CLOSURE.MANIFEST_SCHEMA,
        RELEASE.ROUTE_SCHEMA,
    }
    for schema, roles in CURRENT._CURRENT_RELEASE_EXPANDED_ROLES.items():
        old_rules = {
            row["role"]: set(row["target_artifact_schemas"])
            for row in frozen_rows[schema]["dependency_rules"]}
        new_rules = {
            row["role"]: set(row["target_artifact_schemas"])
            for row in current_rows[schema]["dependency_rules"]}
        assert set(old_rules) == set(new_rules)
        for role in old_rules:
            assert new_rules[role] == (
                old_rules[role] | CURRENT._CURRENT_PROVENANCE_SCHEMAS
                if role in roles else old_rules[role])

    compilers = (
        (CURRENT.compile_current_successor_profile_registry_candidate, 40),
        (CURRENT.compile_current_c6_profile_registry_candidate, 50),
        (CURRENT.compile_current_c6_assurance_profile_registry_candidate, 52),
        (CURRENT.compile_current_native_profile_registry_candidate, 61),
        (CURRENT.compile_current_admission_profile_registry_candidate, 65),
        (CURRENT.compile_current_membership_profile_registry_candidate, 69),
        (CURRENT.compile_current_independent_c7_profile_registry_candidate, 73),
        (CURRENT.compile_current_release_basis_profile_registry_candidate, 83),
        (CURRENT.compile_current_qualification_profile_registry_candidate, 86),
        (CURRENT.compile_current_origin_support_profile_registry_candidate, 88),
    )
    prior = None
    for compiler, expected_count in compilers:
        registry = compiler()
        rows = _rows(registry)
        assert len(rows) == expected_count
        if prior is not None:
            assert set(prior).issubset(rows)
            assert all(rows[schema] == row for schema, row in prior.items())
        prior = rows
    print(
        "scalar_a1_release_current_profile_registry_test: PASS "
        "(frozen 85 preserved except one typed Runtime occurrence and exact "
        "closure/route target retargeting; 3 provenance profiles added; "
        "current layers 40/50/52/61/65/69/73/83/86/88 are exact staged "
        "projections)")


if __name__ == "__main__":
    main()
