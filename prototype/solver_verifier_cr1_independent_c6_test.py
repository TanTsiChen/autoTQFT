"""Adversarial controls for the receipt-backed independent C6 executor."""

import copy
import pickle
import subprocess

import jsonschema

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_r_primary_artifact as R_ARTIFACT
import atlas_runtime_contract_v4 as PROFILE_RUNTIME
import atlas_validator_component_effective_v17 as EFFECTIVE_C6
import atlas_validator_component_registry_v17 as COMPONENT_C6
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_independent_c6 as C6
import solver_verifier_cr1_independent_c6_records as C6_RECORDS
import solver_verifier_cr1_successor_adapter as ADAPTER
import solver_verifier_cr1_successor_adapter_test as FIX
import solver_verifier_cr1_successor_compact as COMPACT
import solver_verifier_cr1_successor_compact_c6 as C6_COMPACT
import solver_verifier_object_executor as OBJECT


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError, jsonschema.ValidationError):
        return
    raise AssertionError("independent C6 accepted " + label)


def _identity(reference):
    return reference["canonical_identity"]


def _kernel(execution, receipt):
    reference = receipt["body"]["execution_trace"][-1][
        "evidence_artifacts"][0]
    return CI.loads_exact_json(
        execution.artifact_bytes(reference["artifact_id"]).decode("utf-8"))


def _assert_transport_differential(records):
    f_body = _identity(records[0])["payload"]
    r_body = _identity(records[1])["payload"]
    logical_f = _identity(
        f_body["logical_coordinates"]["f_logical_presentation"])
    logical_r = _identity(
        r_body["logical_coordinates"]["r_logical_presentation"])
    independent_f = C6._f_transport(logical_f)
    independent_r = C6._r_transport(logical_r, logical_f)
    primary_f = F_ARTIFACT._transport_spec(logical_f)
    primary_r = R_ARTIFACT._transport_spec(logical_r)
    scientific_fields = (
        "schema", "indexing", "labels", "unit", "N", "F", "R",
        "unrecognised", "multiplicity_free")
    assert {
        field: independent_f[field] for field in scientific_fields
    } == {field: primary_f[field] for field in scientific_fields}
    assert {
        field: independent_r[field] for field in scientific_fields
    } == {field: primary_r[field] for field in scientific_fields}


def _assert_execution(execution, records, route, run_count):
    assert execution.route == route
    assert len(execution.kernel_ids) == 2
    assert run_count == (2 if route == ADAPTER.SCALAR_ROUTE else 1)
    for level, record in zip(("F", "R"), records):
        receipt = execution.receipt(level)
        CONTRACT.validate_verification_receipt(receipt)
        body = receipt["body"]
        assert body["verifier_role"] == "independent_exact_replay"
        assert body["verification_scope"] == "one_closed_presentation"
        assert body["proposition_profile"] == C6._PROPOSITION_PROFILE[level]
        assert body["outcome"] == "PROVED"
        assert body["fresh_process"] is True
        assert body["independent_from_parent"] is True
        assert body["subject"] == _identity(record)["payload"][
            "source_presentation"]
        assert body["parent_receipt_ids"] == [
            _identity(record)["payload"]["source_receipt"]["receipt_id"]]
        primary_implementation = _identity(record)["payload"][
            "source_receipt"]["body"]["implementation"]
        assert body["parent_implementation_ids"] == [
            primary_implementation["artifact_id"]]
        assert body["implementation"]["artifact_id"] != (
            primary_implementation["artifact_id"])
        assert [
            row["cost_class"] for row in body["predicate_plan"]
        ] == ([
            "C0_contract_bytes", "C4_global_coherence"] if level == "F"
              else [
                  "C0_contract_bytes", "C4_global_coherence",
                  "C5_child_profile"])
        assert body["solver_invoked"] is False
        assert body["search_authority"] is False
        assert body["admission_authority"] is False
        assert body["writer_authority"] is False
        assert body["product_authority"] is False
        adapter_body = _identity(record)["payload"]
        for reference in (
                adapter_body["closure_root"],
                adapter_body["receipt_state"],
                adapter_body["receipt_root"],
                adapter_body["runtime_contract"]):
            raw = execution.artifact_bytes(reference["artifact_id"])
            assert CONTRACT.artifact_reference(
                reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"]) == reference

        kernel = _kernel(execution, receipt)
        kernel_body = kernel["body"]
        assert kernel_body["route"] == route
        assert kernel_body["requested_level"] == level
        assert kernel_body["fresh_process"] is True
        assert kernel_body["primary_verifier_imported"] is False
        assert kernel_body["unknown_coordinates_selected"] is False
        assert kernel_body["solver_invoked"] is False
        assert kernel_body["equivalence_computed"] is False
        assert kernel_body["admission_authority"] is False
        assert kernel_body["writer_authority"] is False
        assert kernel_body["product_authority"] is False
        assert kernel_body["shared_route_execution"] is (
            route == ADAPTER.A1_ROUTE)
        for primary_row in kernel_body["primary_evidence"]:
            for reference in (
                    primary_row["receipt"],
                    primary_row["source_presentation"],
                    primary_row["implementation"]):
                raw = execution.artifact_bytes(reference["artifact_id"])
                assert CONTRACT.artifact_reference(
                    reference["artifact_id"], reference["artifact_schema"],
                    raw, media_type=reference["media_type"]) == reference

        implementation_reference = body["implementation"]
        implementation = CI.loads_exact_json(
            execution.artifact_bytes(
                implementation_reference["artifact_id"]).decode("utf-8"))
        component_names = [
            row["logical_name"] for row in implementation["body"][
                "components"]]
        assert "prototype/jl/src/AtlasFIndependent.jl" in component_names
        assert "prototype/jl/src/AtlasRIndependent.jl" in component_names
        assert "prototype/jl/src/CanonicalIdentity.jl" in component_names
        assert "prototype/jl/scientific_exact_verifier_progress.jl" in (
            component_names)
        assert not any(name.endswith("/Verify.jl") for name in component_names)
        assert implementation["body"]["primary_verify_jl_imported"] is False

        for reference in (
                [body["subject"], body["runtime_contract"],
                 body["implementation"]] + body["component_closure"] +
                [row
                 for trace in body["execution_trace"]
                 for row in trace["evidence_artifacts"]]):
            raw = execution.artifact_bytes(reference["artifact_id"])
            assert CONTRACT.artifact_reference(
                reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"]) == reference

    assert execution.scientific_authority is False
    assert execution.admission_authority is False
    assert execution.writer_authority is False
    rejects(lambda: copy.copy(execution), "a copied execution")
    rejects(lambda: copy.deepcopy(execution), "a deep-copied execution")
    rejects(lambda: pickle.dumps(execution), "a serialized execution")


def _math_mutation_controls(execution):
    receipt = execution.receipt("R")
    runtime_reference = receipt["body"]["runtime_contract"]
    runtime = CI.loads_exact_json(
        execution.artifact_bytes(
            runtime_reference["artifact_id"]).decode("utf-8"))
    (_implementation, _implementation_raw, _implementation_reference,
     _component_closure, snapshot) = C6._implementation_snapshot()
    environment = C6._scrubbed_environment(None, snapshot)

    f_receipt = execution.receipt("F")
    f_kernel = _kernel(execution, f_receipt)
    f_transport_reference = next(
        row["transport"] for row in f_kernel["body"]["transports"]
        if row["level"] == "F")
    f_raw = execution.artifact_bytes(f_transport_reference["artifact_id"])
    f_document = CI.loads_exact_json(f_raw.decode("utf-8"))
    missing_f = copy.deepcopy(f_document)
    missing_f["F"].pop(next(iter(missing_f["F"])))
    missing_result = C6._run_math(
        CI.canonical_bytes(missing_f), "fusion_category", runtime,
        implementation_snapshot=snapshot, environment=environment)
    C6.validate_math_result(missing_result, "fusion_category")
    assert missing_result["outcome"] != "PROVED"

    r_kernel = _kernel(execution, receipt)
    r_transport_reference = next(
        row["transport"] for row in r_kernel["body"]["transports"]
        if row["level"] == "R")
    r_raw = execution.artifact_bytes(r_transport_reference["artifact_id"])
    r_document = CI.loads_exact_json(r_raw.decode("utf-8"))
    singular_r = copy.deepcopy(r_document)
    singular_r["R"][next(iter(singular_r["R"]))] = {"rat": [0, 1]}
    singular_result = C6._run_math(
        CI.canonical_bytes(singular_r), "braided_fusion_category", runtime,
        implementation_snapshot=snapshot, environment=environment)
    C6.validate_math_result(singular_result, "braided_fusion_category")
    assert singular_result["outcome"] != "PROVED"


def _assert_operational_transport():
    (_implementation, _implementation_raw, _implementation_reference,
     _component_closure, snapshot) = C6._implementation_snapshot()
    observed = {}
    original_run = C6.subprocess.run

    def fake_run(command, **kwargs):
        observed["command"] = tuple(command)
        observed["stdout"] = kwargs.get("stdout")
        observed["stderr"] = kwargs.get("stderr")
        result = C6._implementation_failure(
            "fusion_category", "fake transport result")
        with open(command[-1], "wb") as handle:
            handle.write(CI.canonical_bytes(result))
        return subprocess.CompletedProcess(command, 0)

    try:
        C6.subprocess.run = fake_run
        result = C6._run_math(
            b"{}", "fusion_category", {},
            implementation_snapshot=snapshot,
            environment={
                "JULIA_BIN": "/fake/julia",
                "JULIA_VERIFY_PROJECT": "/fake/project",
            })
    finally:
        C6.subprocess.run = original_run

    C6.validate_math_result(result, "fusion_category")
    assert result["outcome"] == "IMPLEMENTATION_FAILURE"
    assert observed["stdout"] == subprocess.DEVNULL
    assert observed["stderr"] is None
    assert observed["command"][-1].endswith(
        "independent-c6-result.json")


def _resolved_assignments_without_registry(resolved):
    return tuple(
        (resolved.artifact_reference(artifact_id),
         resolved.artifact_bytes(artifact_id))
        for artifact_id in resolved.artifact_ids
        if resolved.artifact_reference(artifact_id)["artifact_schema"] !=
            CLOSURE.PROFILE_REGISTRY_SCHEMA)


def _remint_wrapper(document, change):
    changed = copy.deepcopy(document)
    change(changed["body"])
    changed["c6_receipt_id"] = C6_RECORDS._content_id(
        C6_RECORDS._WRAPPER_PREFIX, C6_RECORDS._WRAPPER_TAG,
        changed["body"])
    return changed


def _assert_registered_closure(
        execution, source_resolved, registry, route,
        profile_runtime_reference, profile_runtime_assignments):
    wrappers = C6_RECORDS.build_route_wrappers(
        execution, closure_runtime_contract=profile_runtime_reference)
    fusion, braided = wrappers
    source_assignments = _resolved_assignments_without_registry(
        source_resolved)
    c6_assignments = C6_RECORDS.execution_assignments(
        execution, wrappers)
    assignments = C6_RECORDS.merge_exact_assignments(
        source_assignments, c6_assignments, profile_runtime_assignments)

    def forbidden_algebra(*_args, **_kwargs):
        raise AssertionError(
            "registered C6 closure reran category mathematics")

    controls = (
        (C6, "_run_math"),
        (F_ARTIFACT, "build_validity_proposition"),
        (R_ARTIFACT, "build_validity_proposition"),
        (OBJECT, "execute_closed_presentation"),
    )
    originals = [(owner, name, getattr(owner, name))
                 for owner, name in controls]
    try:
        for owner, name, _original in originals:
            setattr(owner, name, forbidden_algebra)
        resolved, canonical_assignments = CLOSURE.build_and_resolve_closure(
            [C6_RECORDS.wrapper_reference(braided)], assignments, registry)
        C6_RECORDS.validate_resolved_wrapper(fusion, resolved)
        C6_RECORDS.validate_resolved_wrapper(braided, resolved)
        fresh = CLOSURE.resolve_closure(
            CI.canonical_bytes(resolved.manifest), canonical_assignments,
            registry)
        C6_RECORDS.validate_resolved_wrapper(fusion, fresh)
        C6_RECORDS.validate_resolved_wrapper(braided, fresh)
    finally:
        for owner, name, original in originals:
            setattr(owner, name, original)

    assert fresh.root_ids == (braided["c6_receipt_id"],)
    assert fresh.artifact_ids == resolved.artifact_ids
    assert fresh.scientific_authority is False
    assert fresh.independent_evidence is False
    assert fusion["body"]["fusion_independent_receipt"] is None
    assert braided["body"]["fusion_independent_receipt"] == (
        C6_RECORDS.wrapper_reference(fusion))
    assert [
        fusion["body"]["route"], braided["body"]["route"]
    ] == [route, route]
    embedded_receipt_ids = {
        wrapper["body"]["embedded_receipt_reference"]["artifact_id"]
        for wrapper in wrappers}
    assert embedded_receipt_ids.isdisjoint(fresh.artifact_ids)

    manifest = fresh.manifest
    edge_pairs = {
        (row["dependent_artifact_id"], row["role"])
        for row in manifest["body"]["dependency_occurrences"]}
    for wrapper in wrappers:
        wrapper_id = wrapper["c6_receipt_id"]
        for role in (
                "adapter_record", "c6_component", "c6_implementation",
                "c6_kernel", "c6_runtime", "logical_coordinate",
                "c6_profile_runtime", "matrix_transport",
                "primary_implementation",
                "primary_receipt", "primary_source_presentation"):
            assert (wrapper_id, role) in edge_pairs
    assert (braided["c6_receipt_id"], "fusion_c6_wrapper") in edge_pairs

    # The old generic receipt profile remains fail-closed.  The new kernel,
    # runtime, and implementation are legal only through the C6 wrapper.
    independent_receipt = execution.receipt("R")
    independent_reference = CONTRACT.document_reference(independent_receipt)
    raw_independent = execution.artifact_bytes(
        independent_reference["artifact_id"])
    generic_assignments = C6_RECORDS.merge_exact_assignments(
        source_assignments, execution.artifact_assignments)
    rejects(
        lambda: CLOSURE.build_and_resolve_closure(
            [independent_reference], generic_assignments, registry),
        "an independent C6 receipt disguised as the old generic profile")
    assert raw_independent == CI.canonical_bytes(independent_receipt)

    # Structural closure can carry a well-typed substituted reference; the
    # resolved exact join must still reject disagreement with the bound kernel.
    changed_braided = _remint_wrapper(
        braided,
        lambda body: body["adapter_records"][0].__setitem__(
            "record", body["adapter_records"][-1]["record"]))
    C6_RECORDS.validate_wrapper(changed_braided)
    changed_assignments = C6_RECORDS.merge_exact_assignments(
        source_assignments,
        profile_runtime_assignments,
        C6_RECORDS.execution_assignments(execution, (fusion,)),
        ((C6_RECORDS.wrapper_reference(changed_braided),
          CI.canonical_bytes(changed_braided)),))
    changed_resolved, _changed_canonical = (
        CLOSURE.build_and_resolve_closure(
            [C6_RECORDS.wrapper_reference(changed_braided)],
            changed_assignments, registry))
    rejects(
        lambda: C6_RECORDS.validate_resolved_wrapper(
            changed_braided, changed_resolved),
        "a wrapper-to-kernel adapter substitution")

    logical_id = braided["body"]["logical_coordinates"][0][
        "presentation"]["artifact_id"]
    incomplete = tuple(
        assignment for assignment in assignments
        if assignment[0]["artifact_id"] != logical_id)
    rejects(
        lambda: CLOSURE.build_and_resolve_closure(
            [C6_RECORDS.wrapper_reference(braided)], incomplete, registry),
        "a missing logical-coordinate dependency")

    runtime_id = profile_runtime_reference["artifact_id"]
    without_profile_runtime = tuple(
        assignment for assignment in assignments
        if assignment[0]["artifact_id"] != runtime_id)
    rejects(
        lambda: CLOSURE.build_and_resolve_closure(
            [C6_RECORDS.wrapper_reference(braided)],
            without_profile_runtime, registry),
        "a missing source-bound profile RuntimeContract")

    return wrappers


def _assert_source_bound_control_plane(registry):
    component, _component_source_raw = COMPONENT_C6.load_registry(
        expected_semantic_sha256=COMPONENT_C6.REGISTRY_SEMANTIC_SHA256)
    effective, _effective_source_raw = EFFECTIVE_C6.load_registry(
        expected_semantic_sha256=EFFECTIVE_C6.REGISTRY_SEMANTIC_SHA256)
    runtime, _runtime_source_raw = PROFILE_RUNTIME.load_registry(
        expected_semantic_sha256=PROFILE_RUNTIME.REGISTRY_SEMANTIC_SHA256)

    compiler = EFFECTIVE_C6.resolve_component(
        COMPONENT_C6.ROLE, scope=COMPONENT_C6.SCOPE,
        registry=effective)
    assert compiler is C6_COMPACT.compile_successor_c6_profile_registry_candidate
    assert compiler().document == registry.document
    binding = EFFECTIVE_C6.component_binding(
        COMPONENT_C6.ROLE, scope=COMPONENT_C6.SCOPE,
        registry=effective)
    EFFECTIVE_C6.validate_component_binding(
        binding, COMPONENT_C6.ROLE, scope=COMPONENT_C6.SCOPE,
        registry=effective)
    assert runtime["body"]["profile_component_binding"] == binding
    assert runtime["body"]["profile_registry"] == {
        "schema": CLOSURE.PROFILE_REGISTRY_SCHEMA,
        "registry_id": registry.document["registry_id"],
    }

    dependency_paths = set(
        component["supplemental_components"][0]["dependency_paths"])
    for required in (
            "prototype/solver_verifier_cr1_independent_c6.py",
            "prototype/solver_verifier_cr1_independent_c6_records.py",
            "prototype/solver_verifier_cr1_successor_compact_c6.py",
            "prototype/jl/scientific_cr1_independent_c6_driver.jl",
            "prototype/jl/scientific_exact_verifier_progress.jl",
            "prototype/jl/src/CanonicalIdentity.jl",
            "prototype/jl/src/AtlasFIndependent.jl",
            "prototype/jl/src/AtlasRIndependent.jl"):
        assert required in dependency_paths
    assert "independent_receipt_backed_c6_mathematical_executor" not in (
        effective["open_requirements"])
    for requirement in (
            "independent_c6_assurance_and_admission",
            "native_compact_atlas_n_context_profiles",
            "released_c6_profile_and_environment_authority"):
        assert requirement in effective["open_requirements"]

    rejects(
        lambda: COMPONENT_C6.validate_registry(
            component, require_released=True),
        "released authority from the C6 source overlay")
    rejects(
        lambda: EFFECTIVE_C6.validate_registry(
            effective, require_released=True),
        "released authority from the effective C6 overlay")
    rejects(
        lambda: PROFILE_RUNTIME.validate_registry(
            runtime, require_released=True),
        "released authority from the C6 profile RuntimeContract")

    changed_runtime = copy.deepcopy(runtime)
    changed_runtime["body"]["profile_registry"]["registry_id"] = (
        "closed-artifact-profile-registry-sha256-" + "0" * 64)
    rejects(
        lambda: PROFILE_RUNTIME.validate_registry(changed_runtime),
        "a substituted C6 profile registry binding")

    assignments = PROFILE_RUNTIME.artifact_assignments(runtime)
    reference = PROFILE_RUNTIME.runtime_reference(runtime)
    assert any(row[0] == reference for row in assignments)
    return reference, assignments


def main():
    _assert_operational_transport()
    print(
        "solver_verifier_cr1_independent_c6_test: phase 1/4 exact route "
        "fixtures and adapters", flush=True)
    scalar, symmetry = FIX._closed_routes()
    scalar_resolved = scalar.fresh_resolve()
    symmetry_resolved = symmetry.fresh_resolve()
    adapter_session = ADAPTER.open_adapter_session()
    scalar_records = adapter_session.build_adapter_records(scalar_resolved)
    symmetry_records = adapter_session.build_adapter_records(symmetry_resolved)
    _assert_transport_differential(scalar_records)
    _assert_transport_differential(symmetry_records)

    def forbidden_primary(*_args, **_kwargs):
        raise AssertionError(
            "independent C6 invoked a primary category-math entrypoint")

    controls = (
        (OBJECT, "execute_closed_presentation"),
        (F_ARTIFACT, "build_validity_proposition"),
        (R_ARTIFACT, "build_validity_proposition"),
    )
    originals = [(owner, name, getattr(owner, name)) for owner, name in controls]
    original_run = C6._run_math
    counts = {ADAPTER.SCALAR_ROUTE: 0, ADAPTER.A1_ROUTE: 0}
    active_route = [None]

    def counted_run(*args, **kwargs):
        counts[active_route[0]] += 1
        return original_run(*args, **kwargs)

    print(
        "solver_verifier_cr1_independent_c6_test: phase 2/4 fresh "
        "independent F/R mathematics", flush=True)
    try:
        for owner, name, _original in originals:
            setattr(owner, name, forbidden_primary)
        C6._run_math = counted_run
        active_route[0] = ADAPTER.SCALAR_ROUTE
        scalar_execution = C6.execute_route(
            scalar_records, scalar_resolved)
        active_route[0] = ADAPTER.A1_ROUTE
        symmetry_execution = C6.execute_route(
            symmetry_records, symmetry_resolved)
    finally:
        C6._run_math = original_run
        for owner, name, original in originals:
            setattr(owner, name, original)

    _assert_execution(
        scalar_execution, scalar_records, ADAPTER.SCALAR_ROUTE,
        counts[ADAPTER.SCALAR_ROUTE])
    _assert_execution(
        symmetry_execution, symmetry_records, ADAPTER.A1_ROUTE,
        counts[ADAPTER.A1_ROUTE])

    registry = C6_COMPACT.compile_successor_c6_profile_registry_candidate()
    assert len(registry.document["body"]["profiles"]) == (
        C6_COMPACT.COMBINED_PROFILE_COUNT)
    base = COMPACT.compile_successor_profile_registry_candidate()
    base_rows = {
        row["artifact_schema"]: row
        for row in base.document["body"]["profiles"]}
    combined_rows = {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]}
    assert all(combined_rows[schema] == row
               for schema, row in base_rows.items())
    print(
        "solver_verifier_cr1_independent_c6_test: phase 3/4 source-bound "
        "47-profile control plane", flush=True)
    profile_runtime_reference, profile_runtime_assignments = (
        _assert_source_bound_control_plane(registry))
    print(
        "solver_verifier_cr1_independent_c6_test: phase 4/4 registered "
        "fresh no-algebra closure and adversarial controls", flush=True)
    _assert_registered_closure(
        scalar_execution, scalar_resolved, registry, ADAPTER.SCALAR_ROUTE,
        profile_runtime_reference, profile_runtime_assignments)
    _assert_registered_closure(
        symmetry_execution, symmetry_resolved, registry, ADAPTER.A1_ROUTE,
        profile_runtime_reference, profile_runtime_assignments)

    rejects(
        lambda: C6.execute_route(
            (scalar_records[1], scalar_records[0]), scalar_resolved),
        "reversed F/R adapters")
    changed = FIX._remint(
        scalar_records[0],
        lambda body: body.__setitem__("independent_evidence_claimed", True))
    rejects(
        lambda: C6.execute_route(
            (changed, scalar_records[1]), scalar_resolved),
        "an adapter that preclaimed independent evidence")
    rejects(
        lambda: C6.execute_route(scalar_records, symmetry_resolved),
        "adapters against another exact closure")

    collision_store = {}
    first_raw = b"{}"
    second_raw = b"[]"
    first_reference = CONTRACT.artifact_reference(
        "independent-c6-collision", "exact-test-artifact@v1", first_raw)
    second_reference = CONTRACT.artifact_reference(
        "independent-c6-collision", "exact-test-artifact@v1", second_raw)
    C6._add_artifact(collision_store, first_reference, first_raw)
    rejects(
        lambda: C6._add_artifact(
            collision_store, second_reference, second_raw),
        "an equal artifact address with unequal exact bytes")

    _math_mutation_controls(symmetry_execution)

    print(
        "solver_verifier_cr1_independent_c6_test: scalar two-process and "
        "A1 one-process independent F/R replay, exact adapter/receipt/"
        "logical-transport joins, distinct source-bound implementation, "
        "F/R mathematical mutations, collision controls, immutable 37-plus-10 "
        "source-bound registered wrapper closure with fresh no-algebra "
        "resolution, no "
        "primary solver/equivalence/admission/writer authority, and "
        "process-local evidence passed")


if __name__ == "__main__":
    main()
