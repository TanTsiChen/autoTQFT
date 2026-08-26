#!/usr/bin/env python3
"""Focused typed-closure controls for the A1 common-member source route."""

import contextlib
import copy
import io
import json
import os
import tempfile

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_causal_symmetry_a1_construction_membership as \
    CONSTRUCTION
import solver_verifier_causal_symmetry_a1_construction_membership_test as \
    CONSTRUCTION_FIXTURE
import solver_verifier_causal_symmetry_a1_evidence_profile as PROFILE
import solver_verifier_causal_symmetry_a1_independent_c7_test as C7_FIXTURE
import solver_verifier_causal_symmetry_a1_independent_c6_test as C6_FIXTURE
import solver_verifier_causal_symmetry_a1_attempt_test as ATTEMPT_FIXTURE
import solver_verifier_lane_neutral_category_profile_registry as BASE_REGISTRY
import solver_verifier_causal_symmetry_a1_primary_qualification_test as \
    PRIMARY_FIXTURE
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


def _primary_execution():
    captured = []
    execution_type = PROFILE.C6.PRIMARY.CausalA1PrimaryQualificationExecution
    original_init = execution_type.__init__

    def capture(execution, *args, **kwargs):
        original_init(execution, *args, **kwargs)
        captured.append(execution)

    execution_type.__init__ = capture
    try:
        with contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            PRIMARY_FIXTURE.main()
    finally:
        execution_type.__init__ = original_init
    assert len(captured) == 1
    return captured[0]


def _independent_execution(primary_execution):
    independent = PROFILE.C6.INDEPENDENT
    runner = independent.RUNNER
    runtime_v1 = None
    for artifact_id in primary_execution.artifact_ids:
        raw = primary_execution.artifact_bytes(artifact_id)
        try:
            document = CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeError, ValueError):
            continue
        if document.get("schema") == "exact-runtime-attestation@v1":
            runtime_v1 = document
            break
    assert runtime_v1 is not None
    runtime = {
        "schema": runner.RUNTIME.SCHEMA,
        "observation_context": runner.RUNTIME.OBSERVATION_CONTEXT,
        "body": copy.deepcopy(runtime_v1["body"]),
    }
    runtime["attestation_id"] = runner.RUNTIME._attestation_id(
        runtime["observation_context"], runtime["body"])

    original = (
        runner.scrubbed_environment, runner.observe_runtime,
        runner.run_kernel)
    runner.scrubbed_environment = lambda environment=None: {}
    runner.observe_runtime = lambda environment: copy.deepcopy(runtime)

    def run_kernel(input_document, runtime, environment, sources):
        del runtime, environment, sources
        output = C6_FIXTURE._positive_kernel(input_document)
        return output, CI.canonical_bytes(output)

    runner.run_kernel = run_kernel
    try:
        with contextlib.redirect_stdout(io.StringIO()), \
                contextlib.redirect_stderr(io.StringIO()):
            return independent.execute_independent_c6(
                primary_execution, environment={})
    finally:
        (runner.scrubbed_environment, runner.observe_runtime,
         runner.run_kernel) = original


def _assurance_execution(primary_execution, independent_execution):
    with contextlib.redirect_stdout(io.StringIO()), \
            contextlib.redirect_stderr(io.StringIO()):
        return PROFILE.C6.execute_c6_assurance(
            primary_execution, independent_execution)


def _attempt_artifacts():
    attempt = PROFILE.ATTEMPT
    adapter = attempt.ADAPTER
    original_generate = adapter.A1.generate_primary

    def generate(level, *, environment=None, launch_observer=None):
        del environment
        assert callable(launch_observer)
        launch_observer()
        return copy.deepcopy(ATTEMPT_FIXTURE._primary(level))

    adapter.A1.generate_primary = generate
    try:
        with tempfile.TemporaryDirectory() as temporary:
            completed = attempt.supervise_a1_member(
                1, base_directory=temporary,
                attempt_nonce="a1-evidence-profile", invocation_ordinal=1,
                environment={})
            state = attempt._open_completed_attempt_state(
                temporary, completed.attempt_id,
                completed.terminal_manifest_id)
            batch = state["batch_state"]
            selection = completed.qualify_many()[0]
            rows = [
                (attempt.INTENT_SCHEMA, state["intent"],
                 CI.canonical_bytes(state["intent"])),
                (attempt.TERMINAL_SCHEMA, state["terminal"],
                 state["terminal_raw"]),
                (PROFILE.BATCH_ARCHIVE.ROOT_SCHEMA, batch["root"],
                 CI.canonical_bytes(batch["root"])),
                (PROFILE.BATCH_ARCHIVE.SELECTION_SCHEMA,
                 selection, CI.canonical_bytes(selection)),
                (PROFILE.BUNDLE_V2.SCHEMA, batch["v2_bundle"],
                 CI.canonical_bytes(batch["v2_bundle"])),
                (PROFILE.NORMAL_RETURN_REPLAY.SCHEMA,
                 batch["replay_receipt"],
                 CI.canonical_bytes(batch["replay_receipt"])),
                (PROFILE.REAL_BATCH_BRIDGE.SCHEMA, batch["envelope"],
                 CI.canonical_bytes(batch["envelope"])),
            ]
            directory = attempt._attempt_directory(
                temporary, completed.attempt_id)
            session = attempt.ARCHIVE.open_archive_session(
                attempt._intent_registry())
            closure = session.load(
                os.path.join(directory, "intent"),
                state["terminal"]["body"]["intent_archive_manifest_id"])
            for component in state["intent"]["body"]["producer_components"]:
                reference = component["artifact"]
                rows.append((
                    attempt.COMPONENT_SCHEMA,
                    closure.artifact_bytes(reference["artifact_id"]),
                    closure.artifact_bytes(reference["artifact_id"])))
            return tuple(rows)
    finally:
        adapter.A1.generate_primary = original_generate


def _runtime_v3(execution):
    base = None
    for artifact_id in execution.artifact_ids:
        raw = execution.artifact_bytes(artifact_id)
        try:
            document = CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeError, ValueError):
            continue
        if document.get("schema") == "exact-runtime-attestation@v1":
            base = document
            break
    assert base is not None
    runtime = {
        "schema": PROFILE.C7.C7_RUNTIME.SCHEMA,
        "observation_context": PROFILE.C7.C7_RUNTIME.OBSERVATION_CONTEXT,
        "body": copy.deepcopy(base["body"]),
    }
    runtime["attestation_id"] = PROFILE.C7.C7_RUNTIME._attestation_id(
        runtime["observation_context"], runtime["body"])
    PROFILE.C7.C7_RUNTIME.validate_recorded(
        runtime, repo=PROFILE.C7._REPO)
    return runtime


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
    for schema in (
            PROFILE.CONSTRUCTION.MEMBERSHIP_SCHEMA,
            PROFILE.C6.MEMBER_SCHEMA,
            PROFILE.C7.MEMBER_SCHEMA):
        assert observed_targets[schema] == expected_targets[schema]
    assert observed_targets[PROFILE.C7.SCHEMA] == {
        "canonical-identity@v1",
        PROFILE.C7.C6_ASSURANCE.SCHEMA,
        PROFILE.C7.IMPLEMENTATION_SCHEMA,
        PROFILE.C7.MEMBER_SCHEMA,
    }
    assert observed_targets[PROFILE.C7.SCHEMA].issubset(
        expected_targets[PROFILE.C7.SCHEMA])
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

    package_leaf_profiles = (
        PROFILE.package_reference_free_artifact_profiles())
    leaf_by_schema = {
        profile.artifact_schema: profile
        for profile in package_leaf_profiles}
    assert len(leaf_by_schema) == len(package_leaf_profiles) == 13
    assert set(leaf_by_schema) == set(
        PROFILE.CANONICAL_PACKAGE_LEAF_SCHEMAS) | set(
            PROFILE.RAW_PACKAGE_LEAF_SCHEMAS)
    observed_leaf_counts = {schema: 0 for schema in leaf_by_schema}
    for artifact_id in execution.artifact_ids:
        raw = execution.artifact_bytes(artifact_id)
        try:
            candidate = json.loads(raw.decode("utf-8"))
        except (UnicodeError, TypeError, ValueError):
            continue
        schema = candidate.get("schema") \
            if isinstance(candidate, dict) else None
        profile = leaf_by_schema.get(schema)
        if profile is None:
            continue
        document = profile.validator(raw)
        assert document == candidate
        assert profile.dependency_extractor(document) == ()
        observed_leaf_counts[schema] += 1
        if schema in PROFILE.CANONICAL_PACKAGE_LEAF_SCHEMAS:
            rejects(
                lambda raw=raw, profile=profile:
                    profile.validator(raw + b" "),
                "noncanonical package leaf " + schema)
    assert observed_leaf_counts == {
        "braided-result-replay@v1": 1,
        "hexagon-toric-witness@v1": 2,
        "ring_pipeline_run@v1": 1,
        "ring_result@v2": 1,
        PROFILE.CONSTRUCTION.A1.ARTIFACT_SCHEMA: 4,
        "symmetry-a1-s1-campaign-replay@v1": 1,
        "symmetry-a1-s1-campaign-run@v1": 1,
        PROFILE.CONSTRUCTION.A1.INDEPENDENT_SCHEMA: 4,
        "symmetry-category-crosspath-promotion@v1": 1,
        "symmetry-category-crosspath-release@v1": 1,
        "symmetry-category-crosspath-replay@v1": 1,
        "symmetry-category-crosspath-run@v1": 1,
        "witness@v1": 1,
    }
    raw_profile = leaf_by_schema["ring_result@v2"]
    rejects(
        lambda: raw_profile.validator(
            b'{"schema":"ring_result@v2","schema":"ring_result@v2"}'),
        "duplicate-key raw package evidence")
    rejects(
        lambda: raw_profile.validator(
            b'{"schema":"ring_result@v2","value":1e999}'),
        "non-finite raw package evidence")
    hidden_reference = next(_references(source))
    for schema in (
            PROFILE.CANONICAL_PACKAGE_LEAF_SCHEMAS[0],
            PROFILE.RAW_PACKAGE_LEAF_SCHEMAS[0]):
        document = {"schema": schema, "hidden": hidden_reference}
        raw = (
            CI.canonical_bytes(document)
            if schema in PROFILE.CANONICAL_PACKAGE_LEAF_SCHEMAS else
            json.dumps(document, separators=(",", ":")).encode("utf-8"))
        rejects(
            lambda schema=schema, raw=raw:
                leaf_by_schema[schema].validator(raw),
            "a package leaf hiding a compact dependency")

    complete_profiles = (*all_profiles, *package_leaf_profiles)
    complete_schemas = {
        profile.artifact_schema for profile in complete_profiles}
    complete_stubs = tuple(
        _stub_profile(schema)
        for schema in sorted(
            (targets | immediate_target_union) - complete_schemas))
    package_registry = CLOSURE.compile_candidate_profile_registry(
        (*complete_profiles, *complete_stubs))
    assert set(package_registry._profiles) == (
        complete_schemas | targets | immediate_target_union)
    package_document, package_raw = package_documents[0]
    package_reference = CONTRACT.artifact_reference(
        package_document["package_id"],
        PROFILE.CONSTRUCTION.PACKAGE.SCHEMA, package_raw)
    package_assignments = [(package_reference, package_raw)]
    package_assignments.extend(
        (reference,
         execution.artifact_bytes(reference["artifact_id"]))
        for reference in package_document["body"]["artifact_index"])
    manifest, canonical_assignments = CLOSURE.build_closure_manifest(
        (package_reference,), package_assignments, package_registry)
    assert manifest["body"]["roots"] == [package_reference["artifact_id"]]
    assert manifest["body"]["artifact_count"] == (
        len(package_document["body"]["artifact_index"]) + 2)
    assert len(canonical_assignments) == manifest["body"]["artifact_count"]

    primary_profiles = PROFILE.primary_dependency_artifact_profiles()
    primary_by_schema = {
        profile.artifact_schema: profile for profile in primary_profiles}
    assert set(primary_by_schema) == {
        PROFILE.C6.PRIMARY.TRANSPORT_SCHEMA,
        PROFILE.C6.PRIMARY.IMPLEMENTATION_SCHEMA,
    }
    primary_execution = _primary_execution()
    primary_documents = {schema: [] for schema in primary_by_schema}
    for artifact_id in primary_execution.artifact_ids:
        raw = primary_execution.artifact_bytes(artifact_id)
        try:
            document = CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeError, ValueError):
            continue
        schema = document.get("schema") \
            if isinstance(document, dict) else None
        if schema in primary_documents:
            primary_documents[schema].append((document, raw))
    assert {
        schema: len(documents)
        for schema, documents in primary_documents.items()
    } == {
        PROFILE.C6.PRIMARY.TRANSPORT_SCHEMA: 4,
        PROFILE.C6.PRIMARY.IMPLEMENTATION_SCHEMA: 1,
    }
    observed_primary_targets = {}
    for schema, documents in primary_documents.items():
        profile = primary_by_schema[schema]
        observed = set()
        for document, raw in documents:
            assert profile.validator(raw) == document
            occurrences = profile.dependency_extractor(document)
            assert tuple(row.reference for row in occurrences) == tuple(
                _references(document))
            observed.update(
                row.reference["artifact_schema"] for row in occurrences)
        observed_primary_targets[schema] = observed
    assert observed_primary_targets == {
        PROFILE.C6.PRIMARY.TRANSPORT_SCHEMA:
            set(PROFILE.LOGICAL_TRANSPORT_TARGETS),
        PROFILE.C6.PRIMARY.IMPLEMENTATION_SCHEMA:
            set(PROFILE.PRIMARY_IMPLEMENTATION_TARGETS),
    }
    blob_profiles = PROFILE.coordinate_blob_artifact_profiles()
    blob_by_schema = {
        profile.artifact_schema: profile for profile in blob_profiles}
    assert set(blob_by_schema) == {
        PROFILE.C6.PRIMARY.N_ARTIFACT.BLOB_SCHEMA,
        PROFILE.C6.PRIMARY.F_ARTIFACT.BLOB_SCHEMA,
        PROFILE.C6.PRIMARY.R_ARTIFACT.BLOB_SCHEMA,
    }
    observed_blob_counts = {schema: 0 for schema in blob_by_schema}
    for artifact_id in primary_execution.artifact_ids:
        raw = primary_execution.artifact_bytes(artifact_id)
        try:
            document = CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeError, ValueError):
            continue
        schema = document.get("schema") \
            if isinstance(document, dict) else None
        profile = blob_by_schema.get(schema)
        if profile is None:
            continue
        assert profile.validator(raw) == document
        assert profile.dependency_extractor(document) == ()
        assert tuple(_references(document)) == ()
        observed_blob_counts[schema] += 1
        rejects(
            lambda raw=raw, profile=profile:
                profile.validator(raw + b" "),
            "noncanonical coordinate blob " + schema)
    assert observed_blob_counts == {
        PROFILE.C6.PRIMARY.N_ARTIFACT.BLOB_SCHEMA: 4,
        PROFILE.C6.PRIMARY.F_ARTIFACT.BLOB_SCHEMA: 4,
        PROFILE.C6.PRIMARY.R_ARTIFACT.BLOB_SCHEMA: 4,
    }
    implementation_profiles = (
        PROFILE.selected_implementation_artifact_profiles())
    implementation_by_schema = {
        profile.artifact_schema: profile
        for profile in implementation_profiles}
    assert set(implementation_by_schema) == {
        PROFILE.CONSTRUCTION.IMPLEMENTATION_SCHEMA,
        PROFILE.C6.PRIMARY.LOCAL.IMPLEMENTATION_SCHEMA,
        PROFILE.C6.INDEPENDENT.RUNNER.IMPLEMENTATION_SCHEMA,
    }
    implementation_documents = {}
    for execution_candidate in (execution, primary_execution):
        for artifact_id in execution_candidate.artifact_ids:
            raw = execution_candidate.artifact_bytes(artifact_id)
            try:
                document = CI.loads_exact_json(raw.decode("utf-8"))
            except (UnicodeError, ValueError):
                continue
            schema = document.get("schema") \
                if isinstance(document, dict) else None
            if schema in implementation_by_schema:
                implementation_documents[schema] = (document, raw)
    independent_document = (
        PROFILE.C6.INDEPENDENT.RUNNER.implementation_snapshot()[0])
    implementation_documents[
        PROFILE.C6.INDEPENDENT.RUNNER.IMPLEMENTATION_SCHEMA] = (
            independent_document, CI.canonical_bytes(independent_document))
    assert set(implementation_documents) == set(implementation_by_schema)
    observed_implementation_targets = {}
    for schema, (document, raw) in implementation_documents.items():
        profile = implementation_by_schema[schema]
        assert profile.validator(raw) == document
        occurrences = profile.dependency_extractor(document)
        assert tuple(row.reference for row in occurrences) == tuple(
            _references(document))
        observed_implementation_targets[schema] = {
            row.reference["artifact_schema"] for row in occurrences}
    assert observed_implementation_targets == {
        PROFILE.CONSTRUCTION.IMPLEMENTATION_SCHEMA: {
            "implementation-source@v1", "json-schema-source@v1",
            "julia-source@v1", "python-source@v1",
        },
        PROFILE.C6.PRIMARY.LOCAL.IMPLEMENTATION_SCHEMA:
            set(PROFILE.IMPLEMENTATION_SOURCE_TARGETS),
        PROFILE.C6.INDEPENDENT.RUNNER.IMPLEMENTATION_SCHEMA:
            set(PROFILE.IMPLEMENTATION_SOURCE_TARGETS),
    }
    level_one_documents = []
    for raw in store.values():
        try:
            document = CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeError, ValueError):
            continue
        if (
                document.get("schema") == PROFILE.C7.MEMBER_SCHEMA and
                document["body"]["level"] == 1):
            level_one_documents.append(document)
    assert len(level_one_documents) == 1
    level_one = level_one_documents[0]
    level_one_body = level_one["body"]
    logical_f = CI.loads_exact_json(store[
        level_one_body["logical_f"]["artifact_id"]].decode("utf-8"))
    logical_r = CI.loads_exact_json(store[
        level_one_body["logical_r"]["artifact_id"]].decode("utf-8"))
    runtime_v3 = _runtime_v3(primary_execution)
    f_math = C7_FIXTURE._math_fixture(
        logical_f, level_one_body["primary_f_sp2_identity"],
        level_one_body["primary_f_sp2_identity"], runtime_v3, level="F")
    r_math = C7_FIXTURE._math_fixture(
        logical_r, level_one_body["primary_r_sp2_identity"],
        level_one_body["primary_f_sp2_identity"], runtime_v3, level="R")
    math_profile = PROFILE.independent_c7_math_artifact_profile()
    assert math_profile.artifact_schema == PROFILE.C7.C7.MATH_SCHEMA
    for math in (f_math, r_math):
        raw = CI.canonical_bytes(math)
        assert math_profile.validator(raw) == math
        assert math_profile.dependency_extractor(math) == ()
        assert tuple(_references(math)) == ()
    changed_math = copy.deepcopy(f_math)
    changed_math["body"]["scalar_f_coordinate_count"] += 1
    rejects(
        lambda: math_profile.validator(CI.canonical_bytes(changed_math)),
        "independent C7 math detached from its logical coordinates")
    sp2_profiles = PROFILE.primary_sp2_artifact_profiles()
    sp2_by_schema = {
        profile.artifact_schema: profile for profile in sp2_profiles}
    assert set(sp2_by_schema) == {
        PROFILE.C6.PRIMARY.LOCAL.F_KERNEL_SCHEMA,
        PROFILE.C6.PRIMARY.LOCAL.R_KERNEL_SCHEMA,
        PROFILE.C6.PRIMARY.PRIMARY_SP2_SCHEMA,
    }
    observed_sp2_counts = {schema: 0 for schema in sp2_by_schema}
    observed_sp2_documents = {schema: [] for schema in sp2_by_schema}
    observed_sp2_targets = set()
    for artifact_id in primary_execution.artifact_ids:
        raw = primary_execution.artifact_bytes(artifact_id)
        try:
            document = CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeError, ValueError):
            continue
        schema = document.get("schema") \
            if isinstance(document, dict) else None
        profile = sp2_by_schema.get(schema)
        if profile is None:
            continue
        assert profile.validator(raw) == document
        occurrences = profile.dependency_extractor(document)
        assert tuple(row.reference for row in occurrences) == tuple(
            _references(document))
        observed_sp2_targets.update(
            row.reference["artifact_schema"] for row in occurrences)
        observed_sp2_counts[schema] += 1
        observed_sp2_documents[schema].append(document)
    assert observed_sp2_counts == {
        PROFILE.C6.PRIMARY.LOCAL.F_KERNEL_SCHEMA: 4,
        PROFILE.C6.PRIMARY.LOCAL.R_KERNEL_SCHEMA: 4,
        PROFILE.C6.PRIMARY.PRIMARY_SP2_SCHEMA: 4,
    }
    assert observed_sp2_targets == set(PROFILE.PRIMARY_SP2_TARGETS)
    changed_f_kernel = copy.deepcopy(observed_sp2_documents[
        PROFILE.C6.PRIMARY.LOCAL.F_KERNEL_SCHEMA][0])
    changed_f_kernel["fusion_predicate_evaluated"] = False
    rejects(
        lambda: sp2_by_schema[
            PROFILE.C6.PRIMARY.LOCAL.F_KERNEL_SCHEMA].validator(
                CI.canonical_bytes(changed_f_kernel)),
        "F kernel skipping its fusion predicate")
    changed_r_kernel = copy.deepcopy(observed_sp2_documents[
        PROFILE.C6.PRIMARY.LOCAL.R_KERNEL_SCHEMA][0])
    changed_r_kernel["pentagon_replayed"] = True
    rejects(
        lambda: sp2_by_schema[
            PROFILE.C6.PRIMARY.LOCAL.R_KERNEL_SCHEMA].validator(
                CI.canonical_bytes(changed_r_kernel)),
        "R kernel replaying pentagon")
    changed_sp2 = copy.deepcopy(observed_sp2_documents[
        PROFILE.C6.PRIMARY.PRIMARY_SP2_SCHEMA][0])
    changed_sp2["release_authority"] = True
    rejects(
        lambda: sp2_by_schema[
            PROFILE.C6.PRIMARY.PRIMARY_SP2_SCHEMA].validator(
                CI.canonical_bytes(changed_sp2)),
        "primary SP2 release authority")

    c6_profiles = PROFILE.c6_dependency_artifact_profiles()
    c6_by_schema = {
        profile.artifact_schema: profile for profile in c6_profiles}
    independent = PROFILE.C6.INDEPENDENT
    expected_c6_targets = {
        independent.N_REPLAY.SCHEMA: set(),
        independent.F_TRANSPORT_SCHEMA: set(),
        independent.R_TRANSPORT_SCHEMA: set(),
        independent.RUNNER.KERNEL_INPUT_SCHEMA: set(),
        independent.RUNNER.KERNEL_OUTPUT_SCHEMA: set(),
        independent.INPUT_SCHEMA: set(PROFILE.INDEPENDENT_INPUT_TARGETS),
        independent.MEMBER_SCHEMA: set(PROFILE.INDEPENDENT_MEMBER_TARGETS),
        independent.SCHEMA: set(PROFILE.INDEPENDENT_RESULT_TARGETS),
        PROFILE.C6.PRIMARY.SOURCE.SCHEMA:
            set(PROFILE.CONSTRUCTION_RESULT_TARGETS),
        PROFILE.C6.PRIMARY.SCHEMA: set(PROFILE.PRIMARY_RESULT_TARGETS),
        PROFILE.C6.SOURCE_CLOSURE_SCHEMA:
            set(PROFILE.C6_SOURCE_CLOSURE_TARGETS),
        PROFILE.C6.IMPLEMENTATION_SCHEMA:
            set(PROFILE.C6_JOIN_IMPLEMENTATION_TARGETS),
        PROFILE.C6.JOIN_CONTEXT_SCHEMA:
            set(PROFILE.C6_JOIN_CONTEXT_TARGETS),
        PROFILE.C6.SCHEMA: set(PROFILE.C6_ASSURANCE_RESULT_TARGETS),
    }
    assert set(c6_by_schema) == set(expected_c6_targets)
    independent_execution = _independent_execution(primary_execution)
    assurance_execution = _assurance_execution(
        primary_execution, independent_execution)
    c6_documents = {schema: [] for schema in c6_by_schema}
    observed_c6_ids = {schema: set() for schema in c6_by_schema}
    for execution_candidate in (
            primary_execution, independent_execution, assurance_execution):
        for artifact_id in execution_candidate.artifact_ids:
            raw = execution_candidate.artifact_bytes(artifact_id)
            try:
                document = CI.loads_exact_json(raw.decode("utf-8"))
            except (UnicodeError, ValueError):
                continue
            schema = document.get("schema") \
                if isinstance(document, dict) else None
            if artifact_id.startswith(independent.F_TRANSPORT_PREFIX):
                schema = independent.F_TRANSPORT_SCHEMA
            elif artifact_id.startswith(independent.R_TRANSPORT_PREFIX):
                schema = independent.R_TRANSPORT_SCHEMA
            if (
                    schema not in c6_by_schema or
                    artifact_id in observed_c6_ids[schema]):
                continue
            observed_c6_ids[schema].add(artifact_id)
            c6_documents[schema].append((document, raw))
    assert {
        schema: len(documents) for schema, documents in c6_documents.items()
    } == {
        independent.N_REPLAY.SCHEMA: 4,
        independent.F_TRANSPORT_SCHEMA: 4,
        independent.R_TRANSPORT_SCHEMA: 4,
        independent.RUNNER.KERNEL_INPUT_SCHEMA: 1,
        independent.RUNNER.KERNEL_OUTPUT_SCHEMA: 1,
        independent.INPUT_SCHEMA: 1,
        independent.MEMBER_SCHEMA: 4,
        independent.SCHEMA: 1,
        PROFILE.C6.PRIMARY.SOURCE.SCHEMA: 1,
        PROFILE.C6.PRIMARY.SCHEMA: 1,
        PROFILE.C6.SOURCE_CLOSURE_SCHEMA: 2,
        PROFILE.C6.IMPLEMENTATION_SCHEMA: 1,
        PROFILE.C6.JOIN_CONTEXT_SCHEMA: 1,
        PROFILE.C6.SCHEMA: 1,
    }
    observed_c6_targets = {}
    for schema, documents in c6_documents.items():
        profile = c6_by_schema[schema]
        observed = set()
        for document, raw in documents:
            assert profile.validator(raw) == document
            occurrences = profile.dependency_extractor(document)
            assert tuple(row.reference for row in occurrences) == tuple(
                _references(document))
            observed.update(
                row.reference["artifact_schema"] for row in occurrences)
            rejects(
                lambda raw=raw, profile=profile:
                    profile.validator(raw + b" "),
                "noncanonical C6 dependency " + schema)
        observed_c6_targets[schema] = observed
    assert observed_c6_targets == expected_c6_targets

    # The historical assurance closure binds every process-local artifact by
    # id/length/digest, but only its source result is a typed compact
    # reference.  Preserve that fact explicitly instead of pretending the
    # untyped inventory rows are traversable dependency occurrences.
    for closure, _raw in c6_documents[PROFILE.C6.SOURCE_CLOSURE_SCHEMA]:
        occurrences = c6_by_schema[
            PROFILE.C6.SOURCE_CLOSURE_SCHEMA].dependency_extractor(closure)
        assert len(occurrences) == 1
        assert closure["body"]["artifact_count"] > len(occurrences)
        assert all(set(row) == {"artifact_id", "byte_count", "sha256"}
                   for row in closure["body"]["artifacts"])

    changed_n = copy.deepcopy(c6_documents[
        independent.N_REPLAY.SCHEMA][0][0])
    changed_n["predicate"] = "left_unit"
    rejects(
        lambda: c6_by_schema[independent.N_REPLAY.SCHEMA].validator(
            CI.canonical_bytes(changed_n)),
        "proved N replay with a failure predicate")
    changed_f_transport = copy.deepcopy(c6_documents[
        independent.F_TRANSPORT_SCHEMA][0][0])
    changed_f_transport["R"] = copy.deepcopy(c6_documents[
        independent.R_TRANSPORT_SCHEMA][0][0]["R"])
    rejects(
        lambda: c6_by_schema[independent.F_TRANSPORT_SCHEMA].validator(
            CI.canonical_bytes(changed_f_transport)),
        "fusion transport carrying braided coordinates")
    changed_input = copy.deepcopy(c6_documents[
        independent.INPUT_SCHEMA][0][0])
    changed_input["body"]["old_release_evidence_consumed"] = True
    changed_input["input_id"] = independent._content_id(
        independent.INPUT_PREFIX, independent.INPUT_TAG,
        changed_input["body"])
    rejects(
        lambda: c6_by_schema[independent.INPUT_SCHEMA].validator(
            CI.canonical_bytes(changed_input)),
        "independent input consuming old release evidence")
    changed_kernel = copy.deepcopy(c6_documents[
        independent.RUNNER.KERNEL_OUTPUT_SCHEMA][0][0])
    changed_kernel["category_identity_computed"] = True
    rejects(
        lambda: c6_by_schema[
            independent.RUNNER.KERNEL_OUTPUT_SCHEMA].validator(
                CI.canonical_bytes(changed_kernel)),
        "independent kernel claiming category identity")

    archive_profiles = PROFILE.a1_archive_artifact_profiles()
    archive_by_schema = {
        profile.artifact_schema: profile for profile in archive_profiles}
    expected_archive_targets = {
        PROFILE.BATCH_ARCHIVE.SELECTION_SCHEMA:
            set(PROFILE.ARCHIVE_SELECTION_TARGETS),
        PROFILE.ATTEMPT.TERMINAL_SCHEMA:
            set(PROFILE.ATTEMPT_TERMINAL_TARGETS),
        PROFILE.ATTEMPT.INTENT_SCHEMA:
            set(PROFILE.ATTEMPT_INTENT_TARGETS),
        PROFILE.BATCH_ARCHIVE.ROOT_SCHEMA:
            set(PROFILE.ARCHIVE_ROOT_TARGETS),
        PROFILE.BUNDLE_V2.SCHEMA: set(PROFILE.V2_BUNDLE_TARGETS),
        PROFILE.NORMAL_RETURN_REPLAY.SCHEMA:
            set(PROFILE.NORMAL_RETURN_REPLAY_TARGETS),
        PROFILE.REAL_BATCH_BRIDGE.SCHEMA:
            set(PROFILE.REAL_BATCH_BRIDGE_TARGETS),
        PROFILE.ATTEMPT.COMPONENT_SCHEMA: set(),
    }
    assert set(archive_by_schema) == set(expected_archive_targets)
    archive_documents = {schema: [] for schema in archive_by_schema}
    for schema, document, raw in _attempt_artifacts():
        archive_documents[schema].append((document, raw))
    assert {
        schema: len(documents)
        for schema, documents in archive_documents.items()
    } == {
        PROFILE.BATCH_ARCHIVE.SELECTION_SCHEMA: 1,
        PROFILE.ATTEMPT.TERMINAL_SCHEMA: 1,
        PROFILE.ATTEMPT.INTENT_SCHEMA: 1,
        PROFILE.BATCH_ARCHIVE.ROOT_SCHEMA: 1,
        PROFILE.BUNDLE_V2.SCHEMA: 1,
        PROFILE.NORMAL_RETURN_REPLAY.SCHEMA: 1,
        PROFILE.REAL_BATCH_BRIDGE.SCHEMA: 1,
        PROFILE.ATTEMPT.COMPONENT_SCHEMA: 7,
    }
    observed_archive_targets = {}
    for schema, documents in archive_documents.items():
        profile = archive_by_schema[schema]
        observed = set()
        for document, raw in documents:
            assert profile.validator(raw) == document
            occurrences = profile.dependency_extractor(document)
            expected = tuple(_references(document)) \
                if isinstance(document, dict) else ()
            assert tuple(row.reference for row in occurrences) == expected
            observed.update(
                row.reference["artifact_schema"] for row in occurrences)
        observed_archive_targets[schema] = observed
    assert observed_archive_targets == expected_archive_targets

    changed_bundle = copy.deepcopy(archive_documents[
        PROFILE.BUNDLE_V2.SCHEMA][0][0])
    changed_bundle["body"]["admission_authority"] = True
    changed_bundle["bundle_id"] = PROFILE.BUNDLE_V2._bundle_id(
        changed_bundle["body"])
    rejects(
        lambda: archive_by_schema[PROFILE.BUNDLE_V2.SCHEMA].validator(
            CI.canonical_bytes(changed_bundle)),
        "v2 bundle with reminted admission authority")
    changed_replay = copy.deepcopy(archive_documents[
        PROFILE.NORMAL_RETURN_REPLAY.SCHEMA][0][0])
    changed_replay["body"][
        "adapter_normal_return_batch_authenticated"] = False
    changed_replay["receipt_id"] = (
        PROFILE.NORMAL_RETURN_REPLAY._receipt_id(changed_replay["body"]))
    rejects(
        lambda: archive_by_schema[
            PROFILE.NORMAL_RETURN_REPLAY.SCHEMA].validator(
                CI.canonical_bytes(changed_replay)),
        "replay receipt dropping normal-return authentication")
    changed_bridge = copy.deepcopy(archive_documents[
        PROFILE.REAL_BATCH_BRIDGE.SCHEMA][0][0])
    changed_bridge["body"]["category_verifier_replayed"] = True
    changed_bridge["bridge_id"] = PROFILE.REAL_BATCH_BRIDGE._bridge_id(
        changed_bridge["body"])
    rejects(
        lambda: archive_by_schema[
            PROFILE.REAL_BATCH_BRIDGE.SCHEMA].validator(
                CI.canonical_bytes(changed_bridge)),
        "bridge claiming category-verifier replay")
    rejects(
        lambda: archive_by_schema[
            PROFILE.ATTEMPT.COMPONENT_SCHEMA].validator(b""),
        "empty producer component")

    expanded_profiles = (
        *complete_profiles, *primary_profiles, *blob_profiles,
        *implementation_profiles, math_profile, *sp2_profiles, *c6_profiles,
        *archive_profiles)
    expanded_schemas = {
        profile.artifact_schema for profile in expanded_profiles}
    expanded_targets = targets | immediate_target_union | set().union(
        *observed_primary_targets.values(), *observed_c6_targets.values(),
        *observed_archive_targets.values())
    expanded_stubs = tuple(
        _stub_profile(schema)
        for schema in sorted(expanded_targets - expanded_schemas))
    expanded_registry = CLOSURE.compile_candidate_profile_registry(
        (*expanded_profiles, *expanded_stubs))
    assert set(expanded_registry._profiles) == (
        expanded_schemas | expanded_targets)
    base_registry = (
        BASE_REGISTRY.compile_lane_neutral_category_profile_registry_candidate())
    owned_schemas = set(base_registry._profiles) | expanded_schemas
    assert expanded_targets - owned_schemas == set()

    print(
        "solver_verifier_causal_symmetry_a1_evidence_profile_test: PASS; "
        "four existing A1 source validators retained every direct compact "
        "reference across four C6 members, four construction memberships, "
        "four C7 members, and one C7 result; four immediate dependency "
        "profiles covered reference-free identities, the finite package, "
        "primary qualifications, and the independent-C7 implementation "
        "plus logical transport and primary implementation dependencies; "
        "three decoded coordinate blobs and thirteen package-owned raw "
        "leaves were reference-free; three selected implementation "
        "snapshots retained their source closures; one self-contained C7 "
        "math transcript fully replayed; primary SP2 and both typed kernels "
        "retained local structure while their parent kept contextual byte "
        "joins; fourteen C6 dependency profiles covered the actual four-member "
        "independent execution and evidence-only assurance join while exposing "
        "the historical source closure's untyped inventory boundary; every "
        "profile remained without transitive or authority claims; eight A1 "
        "attempt/archive profiles closed the direct-schema frontier without "
        "turning archive persistence into scientific evidence")


if __name__ == "__main__":
    main()
