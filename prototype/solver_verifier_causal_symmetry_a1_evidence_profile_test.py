#!/usr/bin/env python3
"""Focused typed-closure controls for the A1 common-member source route."""

import contextlib
import io

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_causal_symmetry_a1_construction_membership as \
    CONSTRUCTION
import solver_verifier_causal_symmetry_a1_construction_membership_test as \
    CONSTRUCTION_FIXTURE
import solver_verifier_causal_symmetry_a1_evidence_profile as PROFILE
import solver_verifier_causal_symmetry_a1_verified_category_adapter_test as \
    SOURCE_FIXTURE
import solver_verifier_contract as CONTRACT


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


def _package_execution():
    captured = []
    execution_type = CONSTRUCTION.CausalA1ConstructionMembershipExecution
    original_init = execution_type.__init__

    def capture(execution, *args, **kwargs):
        original_init(execution, *args, **kwargs)
        captured.append(execution)

    execution_type.__init__ = capture
    try:
        with contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            CONSTRUCTION_FIXTURE.main()
    finally:
        execution_type.__init__ = original_init
    assert len(captured) == 1
    return captured[0]


def main():
    source, store = SOURCE_FIXTURE._source_fixture()
    source_raw = CI.canonical_bytes(source)
    store[source["result_id"]] = source_raw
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

    immediate = PROFILE.immediate_dependency_artifact_profiles()
    immediate_by_schema = {
        profile.artifact_schema: profile for profile in immediate}
    assert set(immediate_by_schema) == {
        CI.SCHEMA,
        PROFILE.CONSTRUCTION.PACKAGE.SCHEMA,
        PROFILE.C6.PRIMARY.QUALIFICATION_SCHEMA,
        PROFILE.C7.IMPLEMENTATION_SCHEMA,
    }

    execution = _package_execution()
    package_documents = []
    for artifact_id in execution.artifact_ids:
        raw = execution.artifact_bytes(artifact_id)
        try:
            document = CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeError, ValueError):
            continue
        if document.get("schema") == PROFILE.CONSTRUCTION.PACKAGE.SCHEMA:
            package_documents.append((document, raw))
    assert len(package_documents) == 1

    c7_implementation, _sources = PROFILE.C7._implementation_snapshot()
    c7_raw = CI.canonical_bytes(c7_implementation)
    immediate_documents = {
        PROFILE.CONSTRUCTION.PACKAGE.SCHEMA: package_documents,
        PROFILE.C6.PRIMARY.QUALIFICATION_SCHEMA: [],
        PROFILE.C7.IMPLEMENTATION_SCHEMA: [(c7_implementation, c7_raw)],
    }
    identity_documents = []
    for raw in store.values():
        try:
            document = CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeError, ValueError):
            continue
        schema = document.get("schema")
        if schema == CI.SCHEMA:
            identity_documents.append((document, raw))
        elif schema == PROFILE.C6.PRIMARY.QUALIFICATION_SCHEMA:
            immediate_documents[schema].append((document, raw))
    assert identity_documents
    assert len(immediate_documents[
        PROFILE.C6.PRIMARY.QUALIFICATION_SCHEMA]) == 4

    identity_profile = immediate_by_schema[CI.SCHEMA]
    for document, raw in identity_documents:
        assert identity_profile.validator(raw) == document
        assert identity_profile.dependency_extractor(document) == ()
    nested_reference_identity = CI.mint_identity(
        "autotqft.focused-reference-bearing-identity@v1", "FRI", {
            "dependency": next(_references(source)),
        })
    rejects(
        lambda: identity_profile.validator(
            CI.canonical_bytes(nested_reference_identity)),
        "a canonical identity hiding a compact dependency")

    immediate_targets = {}
    for schema, documents in immediate_documents.items():
        profile = immediate_by_schema[schema]
        observed = set()
        for document, raw in documents:
            assert profile.validator(raw) == document
            occurrences = profile.dependency_extractor(document)
            expected = tuple(_references(document))
            assert tuple(row.reference for row in occurrences) == expected
            observed.update(
                row.reference["artifact_schema"] for row in occurrences)
            rejects(
                lambda raw=raw, profile=profile:
                    profile.validator(raw + b" "),
                "noncanonical immediate bytes for " + schema)
        immediate_targets[schema] = observed
    assert immediate_targets == {
        PROFILE.CONSTRUCTION.PACKAGE.SCHEMA:
            set(PROFILE.FAMILY_PACKAGE_TARGETS),
        PROFILE.C6.PRIMARY.QUALIFICATION_SCHEMA:
            set(PROFILE.PRIMARY_QUALIFICATION_TARGETS),
        PROFILE.C7.IMPLEMENTATION_SCHEMA:
            set(PROFILE.C7_IMPLEMENTATION_TARGETS),
    }

    immediate_target_union = set().union(*immediate_targets.values())
    all_profiles = (*profiles, *immediate)
    all_schemas = {profile.artifact_schema for profile in all_profiles}
    immediate_stubs = tuple(
        _stub_profile(schema)
        for schema in sorted(
            (targets | immediate_target_union) - all_schemas))
    immediate_registry = CLOSURE.compile_candidate_profile_registry(
        (*all_profiles, *immediate_stubs))
    assert set(immediate_registry._profiles) == (
        all_schemas | targets | immediate_target_union)

    print(
        "solver_verifier_causal_symmetry_a1_evidence_profile_test: PASS; "
        "four existing A1 source validators retained every direct compact "
        "reference across four C6 members, four construction memberships, "
        "four C7 members, and one C7 result; four immediate dependency "
        "profiles covered reference-free identities, the finite package, "
        "primary qualifications, and the independent-C7 implementation "
        "without transitive or authority claims")


if __name__ == "__main__":
    main()
