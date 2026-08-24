#!/usr/bin/env python3
"""Focused no-Julia test for category-coordinate C6 normalization."""

import copy
import os

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_category_c6_composite as COMPOSITE
import solver_verifier_cr1_independent_c6 as C6
import solver_verifier_cr1_independent_c6_records as C6_RECORDS
import solver_verifier_cr1_successor_adapter as ADAPTER
import solver_verifier_cr1_successor_adapter_test as FIX


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("category C6 composite accepted " + label)


def _positive_math(profile):
    return {
        "schema": C6.MATH_SCHEMA,
        "scope": C6.MATH_SCOPE,
        "categorical_profile": profile,
        "indexing": "multiplicity@v2",
        "contract": {"outcome": "PROVED", "detail": "contract proved"},
        "fusion": {"outcome": "PROVED", "detail": "fusion proved"},
        "braided": (
            None if profile == "fusion_category" else
            {"outcome": "PROVED", "detail": "braiding proved"}),
        "outcome": "PROVED",
        "detail": "focused independent C6 replay proved",
        "primary_verifier_imported": False,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "heuristic_pruning_used": False,
        "solution_family_exhaustion_computed": False,
        "equivalence_computed": False,
        "global_quotient_computed": False,
        "category_identity_computed": False,
        "admission_computed": False,
        "writer_invoked": False,
    }


def _recorded_runtime(observation_context):
    import causal_discovery_bounded_cr1_handoff_test as HANDOFF_FIX
    return HANDOFF_FIX._recorded_runtime(observation_context)


def _recorded_c6_runtime(_observation_context):
    base = _recorded_runtime(C6.RUNTIME.BASE_VALIDATION_CONTEXT)
    document = {
        "schema": C6.RUNTIME.SCHEMA,
        "attestation_id": C6.RUNTIME._attestation_id(
            C6.RUNTIME.OBSERVATION_CONTEXT, base["body"]),
        "observation_context": C6.RUNTIME.OBSERVATION_CONTEXT,
        "body": copy.deepcopy(base["body"]),
    }
    C6.RUNTIME.validate_recorded(document)
    return document


def _source_assignments(resolved):
    return tuple(
        (resolved.artifact_reference(artifact_id),
         resolved.artifact_bytes(artifact_id))
        for artifact_id in resolved.artifact_ids
        if resolved.artifact_reference(artifact_id)["artifact_schema"] !=
            CLOSURE.PROFILE_REGISTRY_SCHEMA)


def _reference(name, schema, raw=b"{}"):
    return CONTRACT.artifact_reference(name, schema, raw)


def _profile_runtime():
    body = {
        "activation": "release-candidate",
        "authority": C6_RECORDS.PROFILE_RUNTIME_AUTHORITY,
        "base_successor_runtime_contract": _reference(
            "focused-successor-runtime",
            C6_RECORDS.COMPACT.RUNTIME_SCHEMA),
        "effective_component_registry": _reference(
            "focused-effective-component-registry",
            "json-document-source@v1"),
        "profile_registry": {
            "schema": CLOSURE.PROFILE_REGISTRY_SCHEMA,
            "registry_id": C6_RECORDS.PROFILE_RUNTIME_REGISTRY_ID,
        },
        "profile_component_binding": CI.mint_identity(
            "autotqft.focused-category-c6-composite-runtime@v1", "VC", {
                "role": "focused_category_c6_composite_runtime",
                "scientific_authority": False,
                "product_authority": False,
            }),
        "components": [],
        "execution_runtime_schema": C6.RUNTIME.SCHEMA,
        "exact_source_bytes_required": True,
        "caller_selected_callbacks": False,
        "category_algebra_recomputed": False,
        "scientific_authority": False,
        "category_identity_authority": False,
        "equivalence_authority": False,
        "admission_authority": False,
        "current_view_authority": False,
        "released_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": C6_RECORDS.PROFILE_RUNTIME_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "runtime_id": C6_RECORDS._content_id(
            C6_RECORDS._PROFILE_RUNTIME_PREFIX,
            C6_RECORDS._PROFILE_RUNTIME_TAG, body),
        "body": body,
    }
    return C6_RECORDS.validate_profile_runtime(document)


def _fixture():
    original_source_observe = FIX.FIX.RUNTIME.observe
    FIX.FIX.RUNTIME.observe = (
        lambda _environment, *, observation_context, **_keywords:
        _recorded_runtime(observation_context))
    try:
        scalar, _symmetry = FIX._closed_routes()
    finally:
        FIX.FIX.RUNTIME.observe = original_source_observe
    source_resolved = scalar.fresh_resolve()
    session = ADAPTER.open_adapter_session()
    records = session.build_adapter_records(source_resolved)
    original_observe = C6.RUNTIME.observe
    original_run = C6._run_math
    C6.RUNTIME.observe = (
        lambda _environment, *, observation_context, **_keywords:
        _recorded_c6_runtime(observation_context))
    C6._run_math = (
        lambda _raw, profile, _runtime, **_keywords: _positive_math(profile))
    try:
        execution = C6.execute_route(records, source_resolved, environment={})
    finally:
        C6._run_math = original_run
        C6.RUNTIME.observe = original_observe

    runtime = _profile_runtime()
    runtime_ref = C6_RECORDS.profile_runtime_reference(runtime)
    wrappers = C6_RECORDS.build_route_wrappers(
        execution, closure_runtime_contract=runtime_ref)
    assignments = C6_RECORDS.merge_exact_assignments(
        _source_assignments(source_resolved),
        C6_RECORDS.execution_assignments(execution, wrappers),
        ((runtime_ref, CI.canonical_bytes(runtime)),))
    references = {
        reference["artifact_id"]: reference
        for reference, _raw in assignments}
    artifact_bytes = {
        reference["artifact_id"]: raw
        for reference, raw in assignments}
    resolved = CLOSURE.ResolvedArtifactClosure(
        b"{}", "focused-deep-validated-c6-wrapper-closure",
        references, artifact_bytes,
        (C6_RECORDS.wrapper_reference(wrappers[1])["artifact_id"],))
    for wrapper in wrappers:
        C6_RECORDS.validate_resolved_wrapper(wrapper, resolved)
    return wrappers, resolved


def _document(assignments, reference):
    rows = {
        item[0]["artifact_id"]: item[1]
        for item in assignments}
    return CI.loads_exact_json(rows[reference["artifact_id"]].decode("utf-8"))


def main():
    wrappers, resolved = _fixture()
    fusion, braided = wrappers
    result = COMPOSITE.compose_category_c6_assurance_receipts(
        fusion, braided, resolved)
    assert all(result[field] is False for field in (
        "scientific_authority", "identity_authority", "admission_authority",
        "writer_authority", "product_authority"))
    assignments = result["generated_assignments"]
    f_independent = _document(
        assignments, result["fusion_independent_receipt"])
    r_independent = _document(
        assignments, result["braided_independent_receipt"])
    f_composite = _document(assignments, result["fusion_assurance_receipt"])
    r_composite = _document(
        assignments, result["braided_assurance_receipt"])
    for receipt in (
            f_independent, r_independent, f_composite, r_composite):
        CONTRACT.validate_verification_receipt(receipt)
    assert f_independent == fusion["body"]["embedded_receipt"]
    assert r_independent == braided["body"]["embedded_receipt"]
    assert f_composite["body"]["verifier_role"] == (
        "assurance_composite_exact_replay")
    assert r_composite["body"]["verifier_role"] == (
        "assurance_composite_exact_replay")
    assert f_composite["body"]["parent_receipt_ids"] == sorted([
        result["fusion_primary_receipt"]["artifact_id"],
        result["fusion_independent_receipt"]["artifact_id"],
    ])
    assert r_composite["body"]["parent_receipt_ids"] == sorted([
        result["braided_primary_receipt"]["artifact_id"],
        result["braided_independent_receipt"]["artifact_id"],
    ])
    assert result == COMPOSITE.compose_category_c6_assurance_receipts(
        fusion, braided, resolved)

    changed = copy.deepcopy(braided)
    changed["body"]["fusion_independent_receipt"] = None
    changed["c6_receipt_id"] = C6_RECORDS._content_id(
        C6_RECORDS._WRAPPER_PREFIX, C6_RECORDS._WRAPPER_TAG,
        changed["body"])
    rejects(
        lambda: COMPOSITE.compose_category_c6_assurance_receipts(
            fusion, changed, resolved),
        "an R wrapper without its exact F wrapper")

    changed = copy.deepcopy(braided)
    changed["body"]["embedded_receipt"]["body"]["outcome"] = "DISPROVED"
    changed["body"]["embedded_receipt"]["body"]["execution_trace"][-1][
        "outcome"] = "DISPROVED"
    changed["body"]["embedded_receipt"]["body"]["reuse_key"] = (
        CONTRACT.verification_reuse_key(
            changed["body"]["embedded_receipt"]["body"]))
    changed["body"]["embedded_receipt"] = CONTRACT._mint_document(
        CONTRACT.RECEIPT_SCHEMA,
        changed["body"]["embedded_receipt"]["body"])
    changed["body"]["embedded_receipt_reference"] = (
        CONTRACT.document_reference(changed["body"]["embedded_receipt"]))
    changed["body"]["receipt_outcome"] = "DISPROVED"
    changed["c6_receipt_id"] = C6_RECORDS._content_id(
        C6_RECORDS._WRAPPER_PREFIX, C6_RECORDS._WRAPPER_TAG,
        changed["body"])
    rejects(
        lambda: COMPOSITE.compose_category_c6_assurance_receipts(
            fusion, changed, resolved),
        "a non-positive independent R path")

    assert "_build_public_api" not in vars(COMPOSITE)
    forged = {"entered": 0}
    originals = (
        (C6_RECORDS, "validate_resolved_wrapper",
         C6_RECORDS.validate_resolved_wrapper),
        (CONTRACT, "loads_exact_document", CONTRACT.loads_exact_document),
    )

    def forbidden(*_arguments, **_keywords):
        forged["entered"] += 1
        raise AssertionError("forged wrapper validator entered")

    try:
        for owner, name, _original in originals:
            setattr(owner, name, forbidden)
        rejects(lambda: COMPOSITE.compose_category_c6_assurance_receipts(
            fusion, braided, resolved), "replaced exact loaders")
    finally:
        for owner, name, original in originals:
            setattr(owner, name, original)
    assert forged == {"entered": 0}

    print(
        "solver_verifier_cr1_category_c6_composite_test: PASS; one real "
        "scalar F/R C6 wrapper path normalized embedded independent and "
        "composite receipts without Julia, category algebra, identity, "
        "admission, persistence, or authority")


if __name__ == "__main__":
    main()
