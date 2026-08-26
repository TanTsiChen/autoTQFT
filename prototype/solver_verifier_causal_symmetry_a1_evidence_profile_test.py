#!/usr/bin/env python3
"""Focused direct-closure controls for the A1 common-member source route."""

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_causal_symmetry_a1_evidence_profile as PROFILE
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_category_admission_test as FIXTURE


def rejects(action, label):
    try:
        action()
    except Exception:
        return
    raise AssertionError("A1 evidence profile accepted " + label)


def _references(value):
    if isinstance(value, dict):
        if (
                value.get("schema") == CONTRACT.ARTIFACT_REFERENCE_SCHEMA and
                frozenset(value) == PROFILE._REFERENCE_KEYS):
            yield value
            return
        for key in sorted(value):
            yield from _references(value[key])
    elif isinstance(value, list):
        for item in value:
            yield from _references(item)


def _stub_profile(schema):
    return CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type="application/json",
        byte_validation_profile="focused-exact-bytes@v1",
        identity_validation_profile="focused-content-address@v1",
        dependency_extraction_profile="no-dependencies@v1",
        dependency_rules=(),
        validator=lambda raw: raw,
        dependency_extractor=lambda _raw: ())


def main():
    _members, _joins, store = FIXTURE.fixture()
    profiles = PROFILE.common_source_artifact_profiles()
    by_schema = {profile.artifact_schema: profile for profile in profiles}
    assert len(profiles) == len(by_schema) == 4

    observed_targets = {schema: set() for schema in by_schema}
    observed_documents = {schema: 0 for schema in by_schema}
    for raw in store.values():
        try:
            document = CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeError, ValueError):
            continue
        profile = by_schema.get(document.get("schema"))
        if profile is None or CI.canonical_bytes(document) != raw:
            continue
        exact = profile.validator(raw)
        occurrences = profile.dependency_extractor(exact)
        expected = tuple(_references(exact))
        assert tuple(row.reference for row in occurrences) == expected
        assert len({row.occurrence for row in occurrences}) == len(
            occurrences)
        assert all(row.role == "embedded_artifact" for row in occurrences)
        assert all(isinstance(row, CLOSURE.DependencyOccurrence)
                   for row in occurrences)
        observed_targets[profile.artifact_schema].update(
            row.reference["artifact_schema"] for row in occurrences)
        observed_documents[profile.artifact_schema] += 1
        rejects(
            lambda raw=raw, profile=profile: profile.validator(raw + b" "),
            "noncanonical bytes for " + profile.artifact_schema)

    expected_targets = {
        PROFILE.CONSTRUCTION.MEMBERSHIP_SCHEMA:
            set(PROFILE.CONSTRUCTION_MEMBERSHIP_TARGETS),
        PROFILE.C6.MEMBER_SCHEMA: set(PROFILE.C6_MEMBER_TARGETS),
        PROFILE.C7.MEMBER_SCHEMA: set(PROFILE.C7_MEMBER_TARGETS),
        PROFILE.C7.SCHEMA: set(PROFILE.C7_RESULT_TARGETS),
    }
    assert observed_targets == expected_targets
    assert observed_documents == {
        PROFILE.CONSTRUCTION.MEMBERSHIP_SCHEMA: 4,
        PROFILE.C6.MEMBER_SCHEMA: 4,
        PROFILE.C7.MEMBER_SCHEMA: 4,
        PROFILE.C7.SCHEMA: 1,
    }

    targets = set().union(*expected_targets.values())
    actual_schemas = set(by_schema)
    stubs = tuple(
        _stub_profile(schema) for schema in sorted(targets - actual_schemas))
    registry = CLOSURE.compile_candidate_profile_registry((*profiles, *stubs))
    assert set(registry._profiles) == actual_schemas | targets
    for schema, profile in by_schema.items():
        descriptor = registry._descriptors[schema]
        rules = tuple((
            row["role"], tuple(row["target_artifact_schemas"]))
            for row in descriptor["dependency_rules"])
        assert rules == profile.dependency_rules

    print(
        "solver_verifier_causal_symmetry_a1_evidence_profile_test: PASS; "
        "four existing A1 source validators retained every direct compact "
        "reference across four C6 members, four construction memberships, "
        "four C7 members, and one C7 result without transitive or authority "
        "claims")


if __name__ == "__main__":
    main()
