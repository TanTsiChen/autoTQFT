#!/usr/bin/env python3
"""Cheap exact controls for the six-member fresh qualification successor."""

import copy
import hashlib
import sys
import tomllib

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import exact_runtime_attestation as RUNTIME
import solver_verifier_braided_child_executor as CHILD
import solver_verifier_contract as CONTRACT
import solver_verifier_lane_neutral_factorized_siblings_a1_release_basis \
    as BASIS
import solver_verifier_lane_neutral_factorized_siblings_a1_release_basis_test \
    as BASIS_TEST
import solver_verifier_lane_neutral_factorized_siblings_a1_release_qualification \
    as QUAL
import solver_verifier_local_verification_campaign as CAMPAIGN
import solver_verifier_object_executor as OBJECT


def rejects(action, label):
    try:
        action()
    except Exception:
        return
    raise AssertionError("fresh six-member qualification accepted " + label)


def progress(phase, state):
    print(
        "FACTORIZED_SIBLINGS_A1_RELEASE_QUALIFICATION_TEST phase=%s "
        "state=%s authority=false" % (phase, state),
        file=sys.stderr, flush=True)


def _guarded_replacement(owner, name):
    original = getattr(owner, name)
    entered = []

    def forged(*_arguments, **_keywords):
        entered.append(name)
        raise AssertionError("forged qualification dependency entered")

    setattr(owner, name, forged)
    try:
        rejects(QUAL._require_callpoints, "a replaced " + name)
        assert entered == []
    finally:
        setattr(owner, name, original)
    QUAL._require_callpoints()


def _guarded_code_mutation(owner, name):
    original = getattr(owner, name)
    code = original.__code__

    def forged(*_arguments, **_keywords):
        raise AssertionError("forged qualification dependency entered")

    original.__code__ = forged.__code__
    try:
        rejects(QUAL._require_callpoints, "mutated code for " + name)
    finally:
        original.__code__ = code
    QUAL._require_callpoints()


def _runtime(context):
    project_path, manifest_path = RUNTIME._pinned_files(RUNTIME.REPO)
    project_raw = open(project_path, "rb").read()
    manifest_raw = open(manifest_path, "rb").read()
    manifest = tomllib.loads(manifest_raw.decode("utf-8"))
    packages = {}
    for name in ("Hecke", "Nemo", "Singular"):
        version = RUNTIME._manifest_version(manifest, name)
        packages[name] = {"manifest": version, "runtime": version}
    oscar = RUNTIME._manifest_version(manifest, "Oscar")
    packages["Oscar"] = (
        {"manifest": oscar, "runtime": oscar} if oscar is not None else
        {"manifest": "NOT_IN_PINNED_MANIFEST",
         "runtime": "NOT_IN_PINNED_PROJECT"})
    body = {
        "python_runtime": {"implementation": "CPython", "version": "3.12.0"},
        "julia_runtime": {
            "implementation": "Julia", "version": manifest["julia_version"]},
        "oscar_environment": {
            "project_identity": RUNTIME.PROJECT_IDENTITY,
            "project_toml_sha256": hashlib.sha256(project_raw).hexdigest(),
            "manifest_toml_sha256": hashlib.sha256(manifest_raw).hexdigest(),
            "manifest_julia_version": manifest["julia_version"],
            "package_versions": packages,
        },
        "singular_runtime": {
            "julia_package_version": packages["Singular"]["runtime"],
            "singular_jll_manifest_version": RUNTIME._manifest_version(
                manifest, "Singular_jll"),
        },
        "platform": {
            "kernel": "focused", "architecture": "focused", "word_size_bits": 64},
        "thread_environment": {
            "julia_threads": 1,
            "variables": {name: "UNSET" for name in (
                "JULIA_NUM_THREADS", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS",
                "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS",
                "NUMEXPR_NUM_THREADS")},
        },
        "resource_controls": {
            "wall_time_seconds": "DISABLED",
            "memory_limit": "NOT_INSTALLED",
            "semantics": "operational_only_nonterminal_on_exhaustion",
        },
    }
    changed = {
        "schema": RUNTIME.SCHEMA,
        "attestation_id": RUNTIME._attestation_id(context, body),
        "observation_context": context,
        "body": body,
    }
    RUNTIME.validate_recorded(changed)
    raw = CI.canonical_bytes(changed)
    reference = CONTRACT.artifact_reference(
        changed["attestation_id"], RUNTIME.SCHEMA, raw)
    return changed, reference, raw


def _fusion_kernel():
    kernel = {
        "schema": OBJECT.KERNEL_SCHEMA,
        "scope": OBJECT.KERNEL_SCOPE,
        "categorical_profile": "fusion_category",
        "indexing": "scalar@v1",
        "contract": {"outcome": "PROVED", "detail": "contract proved"},
        "fusion": {"outcome": "PROVED", "detail": "fusion proved"},
        "braided": None,
        "outcome": "PROVED",
        "detail": "closed fusion presentation proved",
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "heuristic_pruning_used": False,
        "solution_family_exhaustion_computed": False,
        "equivalence_computed": False,
        "global_quotient_computed": False,
        "category_identity_computed": False,
        "writer_invoked": False,
    }
    OBJECT.validate_closed_object_kernel(kernel, "fusion_category")
    return kernel


def _braided_kernel():
    kernel = {
        "schema": CHILD.KERNEL_SCHEMA,
        "scope": CHILD.KERNEL_SCOPE,
        "indexing": "scalar@v1",
        "contract": {"outcome": "PROVED", "detail": "contract proved"},
        "parent_binding": {
            "outcome": "PROVED", "detail": "parent binding proved"},
        "braided": {"outcome": "PROVED", "detail": "braiding proved"},
        "outcome": "PROVED",
        "detail": "closed braided child proved",
        "parent_fusion_receipt_consumed": True,
        "fusion_validity_recomputed": False,
        "braided_child_predicate_evaluated": True,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "heuristic_pruning_used": False,
        "solution_family_exhaustion_computed": False,
        "equivalence_computed": False,
        "global_quotient_computed": False,
        "category_identity_computed": False,
        "writer_invoked": False,
    }
    CHILD.validate_braided_child_kernel(kernel)
    return kernel


def _batch(mode, items, kernels, *, parent_raw=None, parent_receipt_raw=None):
    primary = mode == "primary"
    document = {
        "schema": CAMPAIGN.CAMPAIGN_BATCH_SCHEMA,
        "scope": CAMPAIGN.CAMPAIGN_BATCH_SCOPE,
        "mode": mode,
        "item_ids": [reference["artifact_id"] for reference, _raw in items],
        "item_count": len(items),
        "result_count": len(items),
        "results": [{
            "item_id": reference["artifact_id"],
            "subject_sha256": hashlib.sha256(raw).hexdigest(),
            "evaluation": {
                "based_ring_c1_evaluated": primary,
                "fusion_c4_evaluated": primary,
                "braided_c5_evaluated": not primary,
            },
            "kernel": copy.deepcopy(kernel),
        } for (reference, raw), kernel in zip(items, kernels)],
        "parent_sha256": (
            None if parent_raw is None else
            hashlib.sha256(parent_raw).hexdigest()),
        "parent_receipt_sha256": (
            None if parent_receipt_raw is None else
            hashlib.sha256(parent_receipt_raw).hexdigest()),
        "diagnostics": {
            "exact_n_domain_count": len(items) if primary else 0,
            "based_ring_evaluation_count": len(items) if primary else 0,
            "fusion_presentation_evaluation_count": (
                len(items) if primary else 0),
            "braided_presentation_evaluation_count": (
                0 if primary else len(items)),
            "parent_load_count": 0 if primary else 1,
            "worker_runtime_binding_consumed": True,
            "shared_process_campaign_worker": True,
            "fresh_process_per_batch": False,
            "independent_replay_shared": False,
            "validated_campaign_result_completed": True,
        },
        **{field: False for field in CAMPAIGN.LOCAL._FALSE_BATCH_FIELDS},
    }
    CAMPAIGN._validate_campaign_batch(
        document, mode, items, "fusion_category",
        parent_raw=parent_raw, parent_receipt_raw=parent_receipt_raw)
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        "local-verification-campaign-batch-sha256-" +
        hashlib.sha256(raw).hexdigest(),
        CAMPAIGN.CAMPAIGN_BATCH_SCHEMA, raw)
    return document, reference, raw


def _fixture():
    progress("basis-fixture", "STARTED")
    admission, members, artifacts, _source_assignments = BASIS_TEST._fixture()
    progress("basis-fixture", "RETURNED")
    progress("basis-build", "STARTED")
    basis_result = BASIS.build_factorized_siblings_a1_release_basis_candidate(
        admission, members, artifacts)
    exact_artifacts = dict(artifacts)
    for reference, raw in basis_result["generated_assignments"]:
        exact_artifacts[reference["artifact_id"]] = raw
    basis = (
        BASIS.
        validate_factorized_siblings_a1_release_basis_root_with_artifacts(
            basis_result["root"], exact_artifacts))
    progress("basis-build", "RETURNED")

    progress("fresh-receipt-fixture", "STARTED")
    _f_runtime, f_runtime_reference, f_runtime_raw = _runtime(
        CAMPAIGN.LOCAL.PRIMARY_CONTEXT)
    _r_runtime, r_runtime_reference, r_runtime_raw = _runtime(
        CAMPAIGN.LOCAL.CHILD_CONTEXT)
    implementation, implementation_raw, implementation_reference, \
        component_closure, sources = CAMPAIGN._implementation_snapshot()

    ordered = sorted(
        members, key=lambda member: QUAL.COMMON.member_reference(member)[
            "artifact_id"])
    f_items, braided_groups = QUAL._member_item_groups(
        ordered, exact_artifacts)
    f_kernels = tuple(_fusion_kernel() for _item in f_items)
    f_batch, f_batch_reference, f_batch_raw = _batch(
        "primary", f_items, f_kernels)
    state = {
        "implementation": implementation,
        "implementation_raw": implementation_raw,
        "implementation_reference": implementation_reference,
        "component_closure": component_closure,
        "sources": sources,
        "runtime_reference": f_runtime_reference,
        "runtime_raw": f_runtime_raw,
        "batch": f_batch,
        "batch_reference": f_batch_reference,
        "batch_raw": f_batch_raw,
    }
    f_executions = CAMPAIGN.LOCAL._primary_executions_from_state(
        f_items, "fusion_category", state)
    f_by_subject = {
        execution.receipt["body"]["subject"]["artifact_id"]: execution
        for execution in f_executions}
    assert len(f_by_subject) == 5

    r_executions = []
    for fusion_id, _parent_item, child_items in braided_groups:
        parent = f_by_subject[fusion_id]
        parent_state = CHILD._validate_parent_execution(parent)
        kernels = tuple(_braided_kernel() for _item in child_items)
        batch, batch_reference, batch_raw = _batch(
            "braided_child", child_items, kernels,
            parent_raw=parent_state[4], parent_receipt_raw=parent_state[2])
        child_state = {
            "implementation": implementation,
            "implementation_raw": implementation_raw,
            "implementation_reference": implementation_reference,
            "component_closure": component_closure,
            "sources": sources,
            "runtime_reference": r_runtime_reference,
            "runtime_raw": r_runtime_raw,
            "batch": batch,
            "batch_reference": batch_reference,
            "batch_raw": batch_raw,
        }
        r_executions.extend(
            CAMPAIGN.LOCAL._braided_child_executions_from_state(
                parent, child_items, child_state, parent_state))

    telemetry = {
        "runtime_observation_count": 2,
        "worker_process_started_count": 1,
        "worker_restart_count": 0,
        "batch_request_count": 6,
        "sealed_batch_count": 6,
        "item_request_count": 11,
        "primary_batch_count": 1,
        "braided_child_batch_count": 5,
        "result_outcome_counts": {
            outcome: 11 if outcome == "PROVED" else 0
            for outcome in sorted(CONTRACT.RECEIPT_OUTCOMES)},
    }
    qualification = QUAL._build_qualification(
        basis, exact_artifacts, f_executions, tuple(r_executions), telemetry)
    progress("fresh-receipt-fixture", "RETURNED")
    progress("qualification-validate", "STARTED")
    validation_artifacts = dict(exact_artifacts)
    execution_assignment_rows = []
    for execution in (*f_executions, *r_executions):
        receipt, rows = QUAL._execution_assignments(execution)
        execution_assignment_rows.append((receipt, rows))
        for reference, raw in rows:
            prior = validation_artifacts.get(reference["artifact_id"])
            if prior is not None and prior != raw:
                raise AssertionError(
                    "focused validation artifact collision")
            validation_artifacts[reference["artifact_id"]] = raw
    qualification_reference = QUAL.release_qualification_reference(
        qualification)
    qualification_raw = CI.canonical_bytes(qualification)
    validation_artifacts[qualification_reference["artifact_id"]] = (
        qualification_raw)
    registry = QUAL.compile_release_qualification_profile_registry_candidate()
    base_registry = (
        QUAL.BASIS_REGISTRY.
        compile_factorized_siblings_a1_release_basis_profile_registry_candidate())
    receipt_row = next(
        row for row in registry.document["body"]["profiles"]
        if row["artifact_schema"] == CONTRACT.RECEIPT_SCHEMA)
    base_receipt_row = next(
        row for row in base_registry.document["body"]["profiles"]
        if row["artifact_schema"] == CONTRACT.RECEIPT_SCHEMA)
    assert receipt_row == base_receipt_row
    QUAL.validate_release_qualification_with_artifacts(
        qualification, validation_artifacts)
    profile = registry._profiles[QUAL.SCHEMA]
    assert profile.validator(CI.canonical_bytes(qualification)) == qualification
    occurrences = profile.dependency_extractor(qualification)
    assert len(occurrences) == 93
    assert len({row.occurrence for row in occurrences}) == 93
    rules = dict(profile.dependency_rules)
    assert all(
        occurrence.reference["artifact_schema"] in rules[occurrence.role]
        for occurrence in occurrences)
    # The synthetic lane fixture intentionally contains several authority-free
    # placeholder documents that are not production-profile artifacts.  Keep
    # this focused closure gate on the exact fresh receipt and kernel leaves.
    # The real integration gate resolves the complete production qualification
    # root.
    resolved_probe = None
    probe_assignments = None
    resolved_kernel_ids = set()
    for receipt, assignments in execution_assignment_rows:
        reference = CONTRACT.document_reference(receipt)
        receipt_raw = next(
            raw for assignment_reference, raw in assignments
            if assignment_reference == reference)
        receipt_assignment = ((reference, receipt_raw),)
        resolved, _canonical = CLOSURE.build_and_resolve_closure(
            (reference,), receipt_assignment, registry)
        assert resolved.root_ids == (receipt["receipt_id"],)
        level = "F" if receipt["body"]["verifier_role"] == \
            "primary_exact" else "R"
        _kernel_batch_reference, kernel = QUAL._receipt_batch_reference(
            receipt,
            OBJECT.KERNEL_SCHEMA if level == "F" else CHILD.KERNEL_SCHEMA)
        kernel_raw = next(
            raw for assignment_reference, raw in assignments
            if assignment_reference == kernel)
        kernel_resolved, _kernel_canonical = (
            CLOSURE.build_and_resolve_closure(
                (kernel,), ((kernel, kernel_raw),), registry))
        assert kernel_resolved.root_ids == (kernel["artifact_id"],)
        resolved_kernel_ids.add(kernel["artifact_id"])
        if resolved_probe is None:
            resolved_probe = resolved
            probe_assignments = receipt_assignment
    assert resolved_probe is not None and probe_assignments is not None
    assert resolved_kernel_ids == {
        row["fresh_kernel"]["artifact_id"]
        for row in qualification["body"]["supports"]}
    progress("qualification-validate", "RETURNED")
    return (
        qualification, validation_artifacts, resolved_probe,
        probe_assignments,
        registry)


def main():
    progress("fixture", "STARTED")
    qualification, artifacts, resolved_probe, probe_assignments, registry = (
        _fixture())
    progress("fixture", "RETURNED")
    progress("reopen", "STARTED")
    exact = QUAL.validate_release_qualification_with_artifacts(
        qualification, artifacts)
    assert exact == qualification
    causal_validate = (
        QUAL.validate_causal_factorized_siblings_a1_release_qualification)
    execution_type = (
        QUAL.CausalFactorizedSiblingsA1ReleaseQualificationExecution)
    rejects(
        lambda: causal_validate(resolved_probe),
        "a structurally valid synthetic closure as a fresh execution")
    rejects(
        lambda: execution_type(resolved_probe, probe_assignments),
        "a caller-minted fresh execution")
    unissued = object.__new__(execution_type)
    rejects(
        lambda: causal_validate(unissued),
        "an unissued exact-type fresh execution")
    assert not any("TOKEN" in name for name in vars(QUAL))
    for field in (
            "scientific_authority", "release_qualification_authority",
            "release_authority", "writer_authority", "product_authority"):
        assert getattr(execution_type, field).fget is not None
    body = exact["body"]
    assert len(body["supports"]) == 12
    assert len(body["pair_dispositions"]) == 11
    assert len(body["braided_batches"]) == 5
    assert body["distinct_fusion_presentation_count"] == 5
    assert body["distinct_braided_presentation_count"] == 6
    fresh_f_ids = {
        row["fresh_receipt"]["artifact_id"] for row in body["supports"]
        if row["category_level"] == "F"}
    fresh_r_ids = {
        row["fresh_receipt"]["artifact_id"] for row in body["supports"]
        if row["category_level"] == "R"}
    assert len(fresh_f_ids) == 5
    assert len(fresh_r_ids) == 6
    fusion_batch = QUAL._loads_json(
        artifacts[body["fusion_batch"]["artifact_id"]])
    braided_batch_sizes = sorted(
        QUAL._loads_json(artifacts[reference["artifact_id"]])["item_count"]
        for reference in body["braided_batches"])
    assert fusion_batch["item_count"] == 5
    assert braided_batch_sizes == [1, 1, 1, 1, 2]
    assert all(body[field] is False for field in QUAL._FALSE_FIELDS)
    assert all(body[field] is True for field in QUAL._TRUE_FIELDS)
    assert len(registry._profiles) == 162
    assert QUAL.SCHEMA in registry._profiles
    assert CAMPAIGN.CAMPAIGN_BATCH_SCHEMA in registry._profiles
    assert CAMPAIGN.IMPLEMENTATION_SCHEMA in registry._profiles
    progress("reopen", "RETURNED")

    progress("adversarial", "STARTED")
    changed = copy.deepcopy(qualification)
    changed["body"]["support_count"] = True
    rejects(
        lambda: QUAL.validate_release_qualification(changed),
        "bool as support count")
    changed = copy.deepcopy(qualification)
    changed["body"]["supports"][0]["fresh_receipt"] = changed["body"][
        "supports"][1]["fresh_receipt"]
    rejects(
        lambda: QUAL.validate_release_qualification_with_artifacts(
            changed, artifacts),
        "a fresh receipt attached to another subject")
    changed_artifacts = dict(artifacts)
    fresh_id = body["supports"][0]["fresh_receipt"]["artifact_id"]
    changed_artifacts[fresh_id] += b" "
    rejects(
        lambda: QUAL.validate_release_qualification_with_artifacts(
            qualification, changed_artifacts), "tampered fresh receipt bytes")
    changed = copy.deepcopy(qualification)
    changed["body"]["supports"][0]["fresh_kernel"] = changed["body"][
        "supports"][1]["fresh_kernel"]
    rejects(
        lambda: QUAL.validate_release_qualification_with_artifacts(
            changed, artifacts), "a fresh kernel attached to another receipt")
    _guarded_replacement(CAMPAIGN, "_validate_campaign_batch")
    _guarded_replacement(
        CAMPAIGN.LocalVerificationCampaignSession,
        "execute_primary_batch")
    _guarded_replacement(
        CAMPAIGN.LocalVerificationCampaignSession, "_state")
    _guarded_code_mutation(
        CAMPAIGN.LocalVerificationCampaignSession, "_state")
    _guarded_replacement(CAMPAIGN, "_launch_worker")
    _guarded_replacement(
        QUAL, "compile_release_qualification_profile_registry_candidate")
    authority_property = execution_type.scientific_authority
    execution_type.scientific_authority = property(lambda _self: True)
    try:
        rejects(
            lambda: QUAL.qualify_causal_factorized_siblings_a1_release_basis(
                object()),
            "a replaced execution authority property")
    finally:
        execution_type.scientific_authority = authority_property
    QUAL._require_callpoints()
    schema_validator = QUAL._SCHEMA_VALIDATOR
    QUAL._SCHEMA_VALIDATOR = object()
    try:
        rejects(QUAL._require_callpoints, "a replaced schema validator")
    finally:
        QUAL._SCHEMA_VALIDATOR = schema_validator
    QUAL._require_callpoints()
    public = QUAL.qualify_causal_factorized_siblings_a1_release_basis
    defaults = dict(public.__kwdefaults__)
    public.__kwdefaults__["environment"] = {"forged": "value"}
    try:
        rejects(QUAL._require_callpoints, "a changed public default")
    finally:
        public.__kwdefaults__.clear()
        public.__kwdefaults__.update(defaults)
    QUAL._require_callpoints()
    original_guard = QUAL._require_callpoints
    original_execute = (
        CAMPAIGN.LocalVerificationCampaignSession.execute_primary_batch)
    entered = []

    def forged_execute(*_arguments, **_keywords):
        entered.append("execute_primary_batch")
        raise AssertionError("forged session entered")

    QUAL._require_callpoints = lambda: None
    CAMPAIGN.LocalVerificationCampaignSession.execute_primary_batch = (
        forged_execute)
    try:
        rejects(
            lambda: QUAL.qualify_causal_factorized_siblings_a1_release_basis(
                object()),
            "a coordinated public-guard/session replacement")
        assert entered == []
    finally:
        CAMPAIGN.LocalVerificationCampaignSession.execute_primary_batch = (
            original_execute)
        QUAL._require_callpoints = original_guard
    QUAL._require_callpoints()
    progress("adversarial", "RETURNED")

    print(
        "solver_verifier_lane_neutral_factorized_siblings_a1_release_"
        "qualification_test=PASS members=6 fresh_receipts=11 batches=6 "
        "worker=1 pair_proofs=11 profiles=162 authority=false")


if __name__ == "__main__":
    main()
