"""Focused positive and swap-negative controls for subject-bound F -> R."""

import copy
import hashlib
import os
import pickle

import canonical_identity as CI
import exact_runtime_attestation as RUNTIME
import solver_verifier_causal_symmetry_primary_subject_bound_local_validity \
    as LOCAL
import solver_verifier_contract as CONTRACT
import symmetry_a1_s1 as A1


HERE = os.path.dirname(os.path.abspath(__file__))


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("subject-bound local validity accepted " + label)


def _reference(artifact_id, schema, raw):
    return CONTRACT.artifact_reference(artifact_id, schema, raw)


def _kernel_reference(kernel, schema, prefix):
    raw = CI.canonical_bytes(kernel)
    return (
        _reference(prefix + hashlib.sha256(raw).hexdigest(), schema, raw),
        raw,
    )


def _positive_f_kernel(subject_raw, runtime_raw, implementation_raw):
    return {
        "schema": LOCAL.F_KERNEL_SCHEMA,
        "scope": LOCAL.F_KERNEL_SCOPE,
        "subject_binding": LOCAL._byte_binding(subject_raw),
        "runtime_binding": LOCAL._byte_binding(runtime_raw),
        "implementation_binding": LOCAL._byte_binding(implementation_raw),
        "indexing": "scalar@v1",
        "contract": {"outcome": "PROVED", "detail": "contract proved"},
        "fusion": {"outcome": "PROVED", "detail": "fusion proved"},
        "outcome": "PROVED",
        "detail": "fusion proved",
        "fusion_predicate_evaluated": True,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "heuristic_pruning_used": False,
        "solution_family_exhaustion_computed": False,
        "equivalence_computed": False,
        "global_quotient_computed": False,
        "category_identity_computed": False,
        "writer_invoked": False,
    }


def _positive_r_kernel(
        parent_raw, child_raw, parent_receipt_raw, parent_kernel_raw,
        runtime_raw, implementation_raw):
    return {
        "schema": LOCAL.R_KERNEL_SCHEMA,
        "scope": LOCAL.R_KERNEL_SCOPE,
        "parent_nf_binding": LOCAL._byte_binding(parent_raw),
        "child_nfr_binding": LOCAL._byte_binding(child_raw),
        "parent_receipt_binding": LOCAL._byte_binding(parent_receipt_raw),
        "parent_f_kernel_binding": LOCAL._byte_binding(parent_kernel_raw),
        "runtime_binding": LOCAL._byte_binding(runtime_raw),
        "implementation_binding": LOCAL._byte_binding(implementation_raw),
        "indexing": "scalar@v1",
        "contract": {"outcome": "PROVED", "detail": "contract proved"},
        "parent_binding": {
            "outcome": "PROVED", "detail": "parent binding proved"},
        "braided": {"outcome": "PROVED", "detail": "braiding proved"},
        "outcome": "PROVED",
        "detail": "braiding proved",
        "parent_fusion_receipt_consumed": True,
        "parent_fusion_kernel_consumed": True,
        "fusion_validity_recomputed": False,
        "pentagon_replayed": False,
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


def _component_reference(tag):
    raw = ("component-" + tag).encode("utf-8")
    return _reference("test-component-" + tag, "python-source@v1", raw)


def _f_receipt(
        subject_reference, runtime_reference, implementation_reference,
        kernel_reference, *, extra_contract_evidence=(),
        fusion_evidence=None, component_tag="f"):
    contract_evidence = sorted(
        [
            subject_reference, runtime_reference,
            implementation_reference, kernel_reference,
            *extra_contract_evidence,
        ],
        key=lambda item: item["artifact_id"])
    return CONTRACT.build_primary_object_receipt(
        subject=subject_reference,
        proposition_profile=LOCAL.F_PROPOSITION_PROFILE,
        verification_route_profile=LOCAL.F_VERIFICATION_ROUTE_PROFILE,
        runtime_contract=runtime_reference,
        implementation=implementation_reference,
        component_closure=[_component_reference(component_tag)],
        predicate_plan=[copy.deepcopy(row) for row in LOCAL._F_PLAN],
        execution_trace=[
            {
                "predicate_id": "contract",
                "outcome": "PROVED",
                "evidence_artifacts": contract_evidence,
            },
            {
                "predicate_id": "fusion_coherence",
                "outcome": "PROVED",
                "evidence_artifacts": (
                    [kernel_reference]
                    if fusion_evidence is None else fusion_evidence),
            },
        ],
        outcome="PROVED")


def _r_receipt(
        child_reference, parent_receipt, parent_reference,
        parent_receipt_reference, parent_kernel_reference,
        runtime_reference, implementation_reference, kernel_reference,
        *, extra_contract_evidence=(), parent_evidence=None,
        component_tag="r"):
    contract_evidence = sorted(
        [
            parent_reference, child_reference,
            parent_receipt_reference, parent_kernel_reference,
            runtime_reference, implementation_reference, kernel_reference,
            *extra_contract_evidence,
        ],
        key=lambda item: item["artifact_id"])
    return CONTRACT.build_dependent_object_receipt(
        subject=child_reference,
        proposition_profile=LOCAL.R_PROPOSITION_PROFILE,
        verification_route_profile=LOCAL.R_VERIFICATION_ROUTE_PROFILE,
        runtime_contract=runtime_reference,
        implementation=implementation_reference,
        component_closure=[_component_reference(component_tag)],
        parent_receipt_ids=[parent_receipt["receipt_id"]],
        predicate_plan=[copy.deepcopy(row) for row in LOCAL._R_PLAN],
        execution_trace=[
            {
                "predicate_id": "parent_receipt_contract",
                "outcome": "PROVED",
                "evidence_artifacts": contract_evidence,
            },
            {
                "predicate_id": "parent_nf_binding",
                "outcome": "PROVED",
                "evidence_artifacts": (
                    [kernel_reference]
                    if parent_evidence is None else parent_evidence),
            },
            {
                "predicate_id": "braided_coherence",
                "outcome": "PROVED",
                "evidence_artifacts": [kernel_reference],
            },
        ],
        outcome="PROVED",
        fresh_process=True)


def _level_specs():
    if os.environ.get("JULIA_BIN") and os.environ.get(
            "JULIA_VERIFY_PROJECT"):
        return [A1.generate_primary(level)["spec"] for level in range(1, 5)]
    base = CI.loads_exact_json(open(
        os.path.join(HERE, "fixtures", "scalar_refinement_z3_parent.spec.json"),
        encoding="utf-8").read())
    return [
        {**copy.deepcopy(base), "cat": "binding-only-a1-level-%d" % level}
        for level in range(1, 5)
    ]


def _contract_controls():
    specs = _level_specs()
    runtime_raw = b'{"test":"f-runtime"}'
    implementation_raw = b'{"test":"implementation"}'
    r_runtime_raw = b'{"test":"r-runtime"}'
    runtime_reference = _reference(
        "test-f-runtime", RUNTIME.SCHEMA, runtime_raw)
    r_runtime_reference = _reference(
        "test-r-runtime", RUNTIME.SCHEMA, r_runtime_raw)
    implementation_reference = _reference(
        "test-subject-bound-implementation", LOCAL.IMPLEMENTATION_SCHEMA,
        implementation_raw)

    rows = []
    for level, spec in enumerate(specs, start=1):
        child_raw = CI.canonical_bytes(spec)
        parent = copy.deepcopy(spec)
        parent["R"] = {}
        parent_raw = CI.canonical_bytes(parent)
        parent_reference = _reference(
            "test-a1-level-%d-nf" % level,
            "complete-exact-nf-presentation@v1", parent_raw)
        child_reference = _reference(
            "test-a1-level-%d-nfr" % level,
            "complete-exact-nfr-presentation@v1", child_raw)
        f_kernel = _positive_f_kernel(
            parent_raw, runtime_raw, implementation_raw)
        LOCAL.validate_fusion_kernel(
            f_kernel,
            subject_reference=parent_reference,
            subject_raw=parent_raw,
            runtime_reference=runtime_reference,
            runtime_raw=runtime_raw,
            implementation_reference=implementation_reference,
            implementation_raw=implementation_raw)
        f_kernel_reference, f_kernel_raw = _kernel_reference(
            f_kernel, LOCAL.F_KERNEL_SCHEMA,
            "test-subject-bound-f-kernel-")
        f_receipt = _f_receipt(
            parent_reference, runtime_reference,
            implementation_reference, f_kernel_reference,
            component_tag="f-%d" % level)
        CONTRACT.validate_verification_receipt(f_receipt)
        LOCAL.validate_fusion_receipt_evidence(
            f_receipt,
            subject_reference=parent_reference,
            runtime_reference=runtime_reference,
            implementation_reference=implementation_reference,
            kernel_reference=f_kernel_reference)
        f_receipt_raw = CI.canonical_bytes(f_receipt)
        f_receipt_reference = CONTRACT.document_reference(f_receipt)
        r_kernel = _positive_r_kernel(
            parent_raw, child_raw, f_receipt_raw, f_kernel_raw,
            r_runtime_raw, implementation_raw)
        r_kernel_reference, r_kernel_raw = _kernel_reference(
            r_kernel, LOCAL.R_KERNEL_SCHEMA,
            "test-subject-bound-r-kernel-")
        LOCAL.validate_braided_kernel(
            r_kernel,
            parent_reference=parent_reference,
            parent_raw=parent_raw,
            child_reference=child_reference,
            child_raw=child_raw,
            parent_receipt_reference=f_receipt_reference,
            parent_receipt_raw=f_receipt_raw,
            parent_kernel_reference=f_kernel_reference,
            parent_kernel_raw=f_kernel_raw,
            runtime_reference=r_runtime_reference,
            runtime_raw=r_runtime_raw,
            implementation_reference=implementation_reference,
            implementation_raw=implementation_raw)
        r_receipt = _r_receipt(
            child_reference, f_receipt, parent_reference,
            f_receipt_reference, f_kernel_reference,
            r_runtime_reference, implementation_reference,
            r_kernel_reference, component_tag="r-%d" % level)
        CONTRACT.validate_verification_receipt(r_receipt)
        LOCAL.validate_braided_receipt_evidence(
            r_receipt,
            child_reference=child_reference,
            parent_receipt_id=f_receipt["receipt_id"],
            parent_reference=parent_reference,
            parent_receipt_reference=f_receipt_reference,
            parent_kernel_reference=f_kernel_reference,
            runtime_reference=r_runtime_reference,
            implementation_reference=implementation_reference,
            kernel_reference=r_kernel_reference)
        rows.append({
            "level": level,
            "parent_raw": parent_raw,
            "parent_reference": parent_reference,
            "child_raw": child_raw,
            "child_reference": child_reference,
            "f_kernel": f_kernel,
            "f_kernel_raw": f_kernel_raw,
            "f_kernel_reference": f_kernel_reference,
            "f_receipt": f_receipt,
            "f_receipt_raw": f_receipt_raw,
            "f_receipt_reference": f_receipt_reference,
            "r_kernel": r_kernel,
            "r_kernel_raw": r_kernel_raw,
            "r_kernel_reference": r_kernel_reference,
            "r_receipt": r_receipt,
        })

    assert len({row["f_kernel_reference"]["artifact_id"]
                for row in rows}) == 4
    assert len({row["r_kernel_reference"]["artifact_id"]
                for row in rows}) == 4
    first, second = rows[:2]

    # A generic remint remains structurally valid after a cross-level kernel
    # substitution.  The new typed validator must supply the missing rejection.
    swapped_f_receipt = _f_receipt(
        second["parent_reference"], runtime_reference,
        implementation_reference, first["f_kernel_reference"],
        component_tag="swapped-f")
    CONTRACT.validate_verification_receipt(swapped_f_receipt)
    rejects(
        lambda: LOCAL.validate_fusion_kernel(
            first["f_kernel"],
            subject_reference=second["parent_reference"],
            subject_raw=second["parent_raw"],
            runtime_reference=runtime_reference,
            runtime_raw=runtime_raw,
            implementation_reference=implementation_reference,
            implementation_raw=implementation_raw),
        "a level-1 F kernel for level-2 NF bytes")

    common_r_arguments = {
        "runtime_reference": r_runtime_reference,
        "runtime_raw": r_runtime_raw,
        "implementation_reference": implementation_reference,
        "implementation_raw": implementation_raw,
    }
    rejects(
        lambda: LOCAL.validate_braided_kernel(
            first["r_kernel"],
            parent_reference=second["parent_reference"],
            parent_raw=second["parent_raw"],
            child_reference=first["child_reference"],
            child_raw=first["child_raw"],
            parent_receipt_reference=first["f_receipt_reference"],
            parent_receipt_raw=first["f_receipt_raw"],
            parent_kernel_reference=first["f_kernel_reference"],
            parent_kernel_raw=first["f_kernel_raw"],
            **common_r_arguments),
        "a cross-level parent NF swap")
    rejects(
        lambda: LOCAL.validate_braided_kernel(
            first["r_kernel"],
            parent_reference=first["parent_reference"],
            parent_raw=first["parent_raw"],
            child_reference=second["child_reference"],
            child_raw=second["child_raw"],
            parent_receipt_reference=first["f_receipt_reference"],
            parent_receipt_raw=first["f_receipt_raw"],
            parent_kernel_reference=first["f_kernel_reference"],
            parent_kernel_raw=first["f_kernel_raw"],
            **common_r_arguments),
        "a cross-level child NFR swap")
    rejects(
        lambda: LOCAL.validate_braided_kernel(
            first["r_kernel"],
            parent_reference=first["parent_reference"],
            parent_raw=first["parent_raw"],
            child_reference=first["child_reference"],
            child_raw=first["child_raw"],
            parent_receipt_reference=second["f_receipt_reference"],
            parent_receipt_raw=second["f_receipt_raw"],
            parent_kernel_reference=first["f_kernel_reference"],
            parent_kernel_raw=first["f_kernel_raw"],
            **common_r_arguments),
        "a cross-level parent receipt swap")
    rejects(
        lambda: LOCAL.validate_braided_kernel(
            first["r_kernel"],
            parent_reference=first["parent_reference"],
            parent_raw=first["parent_raw"],
            child_reference=first["child_reference"],
            child_raw=first["child_raw"],
            parent_receipt_reference=first["f_receipt_reference"],
            parent_receipt_raw=first["f_receipt_raw"],
            parent_kernel_reference=second["f_kernel_reference"],
            parent_kernel_raw=second["f_kernel_raw"],
            **common_r_arguments),
        "a cross-level F-parent kernel swap")

    alt_runtime_raw = b'{"test":"same-nf-alternate-runtime"}'
    alt_runtime_reference = _reference(
        "test-f-runtime-alternate", RUNTIME.SCHEMA, alt_runtime_raw)
    alt_f_receipt = _f_receipt(
        first["parent_reference"], alt_runtime_reference,
        implementation_reference, first["f_kernel_reference"],
        component_tag="same-nf-alternate-receipt")
    CONTRACT.validate_verification_receipt(alt_f_receipt)
    alt_f_receipt_raw = CI.canonical_bytes(alt_f_receipt)
    rejects(
        lambda: LOCAL.validate_braided_kernel(
            first["r_kernel"],
            parent_reference=first["parent_reference"],
            parent_raw=first["parent_raw"],
            child_reference=first["child_reference"],
            child_raw=first["child_raw"],
            parent_receipt_reference=CONTRACT.document_reference(
                alt_f_receipt),
            parent_receipt_raw=alt_f_receipt_raw,
            parent_kernel_reference=first["f_kernel_reference"],
            parent_kernel_raw=first["f_kernel_raw"],
            **common_r_arguments),
        "the same NF with a different positive F receipt")

    old_kernel_raw = b'{"outcome":"PROVED"}'
    old_kernel_reference = _reference(
        "test-old-generic-f-kernel",
        "scientific-closed-object-kernel@v1-candidate",
        old_kernel_raw)
    old_only = _f_receipt(
        first["parent_reference"], runtime_reference,
        implementation_reference, old_kernel_reference,
        component_tag="old-only")
    CONTRACT.validate_verification_receipt(old_only)
    rejects(
        lambda: LOCAL.validate_fusion_receipt_evidence(
            old_only,
            subject_reference=first["parent_reference"],
            runtime_reference=runtime_reference,
            implementation_reference=implementation_reference,
            kernel_reference=old_kernel_reference),
        "an old status-only generic F kernel")

    extra_reference = _reference(
        "test-unexpected-evidence", "test-extra-evidence@v1", b"extra")
    extra = _f_receipt(
        first["parent_reference"], runtime_reference,
        implementation_reference, first["f_kernel_reference"],
        extra_contract_evidence=[extra_reference], component_tag="extra")
    CONTRACT.validate_verification_receipt(extra)
    rejects(
        lambda: LOCAL.validate_fusion_receipt_evidence(
            extra,
            subject_reference=first["parent_reference"],
            runtime_reference=runtime_reference,
            implementation_reference=implementation_reference,
            kernel_reference=first["f_kernel_reference"]),
        "extra F predicate evidence")
    missing = _f_receipt(
        first["parent_reference"], runtime_reference,
        implementation_reference, first["f_kernel_reference"],
        fusion_evidence=[extra_reference], component_tag="missing")
    CONTRACT.validate_verification_receipt(missing)
    rejects(
        lambda: LOCAL.validate_fusion_receipt_evidence(
            missing,
            subject_reference=first["parent_reference"],
            runtime_reference=runtime_reference,
            implementation_reference=implementation_reference,
            kernel_reference=first["f_kernel_reference"]),
        "missing typed kernel evidence")
    foreign = _f_receipt(
        first["parent_reference"], runtime_reference,
        implementation_reference, first["f_kernel_reference"],
        extra_contract_evidence=[old_kernel_reference],
        component_tag="foreign")
    CONTRACT.validate_verification_receipt(foreign)
    rejects(
        lambda: LOCAL.validate_fusion_receipt_evidence(
            foreign,
            subject_reference=first["parent_reference"],
            runtime_reference=runtime_reference,
            implementation_reference=implementation_reference,
            kernel_reference=first["f_kernel_reference"]),
        "mixed new and foreign F kernels")
    alternate_kernel = copy.deepcopy(first["f_kernel"])
    alternate_kernel["detail"] = "another positive kernel"
    alternate_kernel_reference, _ = _kernel_reference(
        alternate_kernel, LOCAL.F_KERNEL_SCHEMA,
        "test-subject-bound-f-kernel-")
    duplicate = _f_receipt(
        first["parent_reference"], runtime_reference,
        implementation_reference, first["f_kernel_reference"],
        extra_contract_evidence=[alternate_kernel_reference],
        component_tag="duplicate")
    CONTRACT.validate_verification_receipt(duplicate)
    rejects(
        lambda: LOCAL.validate_fusion_receipt_evidence(
            duplicate,
            subject_reference=first["parent_reference"],
            runtime_reference=runtime_reference,
            implementation_reference=implementation_reference,
            kernel_reference=first["f_kernel_reference"]),
        "two typed F kernels")

    swapped_r_receipt = _r_receipt(
        second["child_reference"], second["f_receipt"],
        second["parent_reference"], second["f_receipt_reference"],
        second["f_kernel_reference"], r_runtime_reference,
        implementation_reference, first["r_kernel_reference"],
        component_tag="swapped-r")
    CONTRACT.validate_verification_receipt(swapped_r_receipt)
    rejects(
        lambda: LOCAL.validate_braided_kernel(
            first["r_kernel"],
            parent_reference=second["parent_reference"],
            parent_raw=second["parent_raw"],
            child_reference=second["child_reference"],
            child_raw=second["child_raw"],
            parent_receipt_reference=second["f_receipt_reference"],
            parent_receipt_raw=second["f_receipt_raw"],
            parent_kernel_reference=second["f_kernel_reference"],
            parent_kernel_raw=second["f_kernel_raw"],
            **common_r_arguments),
        "a level-1 R kernel reminted into a level-2 generic receipt")

    rejects(
        lambda: LOCAL.validate_braided_kernel(
            first["f_kernel"],
            parent_reference=first["parent_reference"],
            parent_raw=first["parent_raw"],
            child_reference=first["child_reference"],
            child_raw=first["child_raw"],
            parent_receipt_reference=first["f_receipt_reference"],
            parent_receipt_raw=first["f_receipt_raw"],
            parent_kernel_reference=first["f_kernel_reference"],
            parent_kernel_raw=first["f_kernel_raw"],
            **common_r_arguments),
        "an F kernel at the R boundary")


def _runtime_controls():
    if not (os.environ.get("JULIA_BIN") and os.environ.get(
            "JULIA_VERIFY_PROJECT")):
        return "runtime unavailable; structural controls only"
    fixture = os.path.join(
        HERE, "fixtures", "scalar_refinement_z3_parent.spec.json")
    child = CI.loads_exact_json(open(fixture, encoding="utf-8").read())
    child["cat"] = "subject-bound-runtime-control"
    parent = copy.deepcopy(child)
    parent["R"] = {}
    parent_raw = CI.canonical_bytes(parent)
    child_raw = CI.canonical_bytes(child)
    parent_reference = _reference(
        "subject-bound-runtime-control-nf",
        "complete-exact-nf-presentation@v1", parent_raw)
    child_reference = _reference(
        "subject-bound-runtime-control-nfr",
        "complete-exact-nfr-presentation@v1", child_raw)
    f_execution = LOCAL.execute_fusion_parent(
        parent_reference, parent_raw)
    r_execution = LOCAL.execute_braided_child(
        f_execution, child_reference, child_raw)
    f_evidence = LOCAL.validate_execution(f_execution)
    r_evidence = LOCAL.validate_execution(r_execution)
    assert f_evidence["kernel"]["outcome"] == "PROVED"
    assert r_evidence["kernel"]["outcome"] == "PROVED"
    assert r_evidence["kernel"]["fusion_validity_recomputed"] is False
    assert r_evidence["kernel"]["pentagon_replayed"] is False
    assert [row["cost_class"] for row in r_execution.receipt[
        "body"]["predicate_plan"]] == [
            "C0_contract_bytes", "C0_contract_bytes", "C5_child_profile"]

    f_body = f_execution.receipt["body"]
    r_body = r_execution.receipt["body"]
    r_runtime_reference = r_body["runtime_contract"]
    wrong_context_parent = CONTRACT.build_primary_object_receipt(
        subject=f_body["subject"],
        proposition_profile=LOCAL.F_PROPOSITION_PROFILE,
        verification_route_profile=LOCAL.F_VERIFICATION_ROUTE_PROFILE,
        runtime_contract=r_runtime_reference,
        implementation=f_body["implementation"],
        component_closure=f_body["component_closure"],
        predicate_plan=[copy.deepcopy(row) for row in LOCAL._F_PLAN],
        execution_trace=[
            {
                "predicate_id": "contract",
                "outcome": "PROVED",
                "evidence_artifacts": sorted(
                    [
                        f_body["subject"], r_runtime_reference,
                        f_body["implementation"],
                        f_evidence["kernel_reference"],
                    ],
                    key=lambda item: item["artifact_id"]),
            },
            {
                "predicate_id": "fusion_coherence",
                "outcome": "PROVED",
                "evidence_artifacts": [f_evidence["kernel_reference"]],
            },
        ],
        outcome="PROVED")
    CONTRACT.validate_verification_receipt(wrong_context_parent)
    rejects(
        lambda: LOCAL._validate_environment_evidence(
            wrong_context_parent, r_execution),
        "an R observation context reminted into an F receipt")

    extra_parent_raw = b"unexpected-parent-trace-evidence"
    extra_parent_reference = _reference(
        "runtime-unexpected-parent-trace-evidence",
        "test-extra-evidence@v1", extra_parent_raw)
    tampered_parent = CONTRACT.build_primary_object_receipt(
        subject=f_body["subject"],
        proposition_profile=LOCAL.F_PROPOSITION_PROFILE,
        verification_route_profile=LOCAL.F_VERIFICATION_ROUTE_PROFILE,
        runtime_contract=f_body["runtime_contract"],
        implementation=f_body["implementation"],
        component_closure=f_body["component_closure"],
        predicate_plan=[copy.deepcopy(row) for row in LOCAL._F_PLAN],
        execution_trace=[
            {
                "predicate_id": "contract",
                "outcome": "PROVED",
                "evidence_artifacts": sorted(
                    [
                        f_body["subject"], f_body["runtime_contract"],
                        f_body["implementation"],
                        f_evidence["kernel_reference"],
                        extra_parent_reference,
                    ],
                    key=lambda item: item["artifact_id"]),
            },
            {
                "predicate_id": "fusion_coherence",
                "outcome": "PROVED",
                "evidence_artifacts": [f_evidence["kernel_reference"]],
            },
        ],
        outcome="PROVED")
    CONTRACT.validate_verification_receipt(tampered_parent)
    tampered_parent_raw = CI.canonical_bytes(tampered_parent)
    tampered_parent_reference = CONTRACT.document_reference(tampered_parent)
    reminted_r_kernel = copy.deepcopy(r_evidence["kernel"])
    reminted_r_kernel["parent_receipt_binding"] = LOCAL._byte_binding(
        tampered_parent_raw)
    reminted_r_kernel_reference, reminted_r_kernel_raw = _kernel_reference(
        reminted_r_kernel, LOCAL.R_KERNEL_SCHEMA,
        "test-runtime-reminted-r-kernel-")
    reminted_r_receipt = CONTRACT.build_dependent_object_receipt(
        subject=r_body["subject"],
        proposition_profile=LOCAL.R_PROPOSITION_PROFILE,
        verification_route_profile=LOCAL.R_VERIFICATION_ROUTE_PROFILE,
        runtime_contract=r_body["runtime_contract"],
        implementation=r_body["implementation"],
        component_closure=r_body["component_closure"],
        parent_receipt_ids=[tampered_parent["receipt_id"]],
        predicate_plan=[copy.deepcopy(row) for row in LOCAL._R_PLAN],
        execution_trace=[
            {
                "predicate_id": "parent_receipt_contract",
                "outcome": "PROVED",
                "evidence_artifacts": sorted(
                    [
                        f_body["subject"], r_body["subject"],
                        tampered_parent_reference,
                        f_evidence["kernel_reference"],
                        r_body["runtime_contract"],
                        r_body["implementation"],
                        reminted_r_kernel_reference,
                    ],
                    key=lambda item: item["artifact_id"]),
            },
            {
                "predicate_id": "parent_nf_binding",
                "outcome": "PROVED",
                "evidence_artifacts": [reminted_r_kernel_reference],
            },
            {
                "predicate_id": "braided_coherence",
                "outcome": "PROVED",
                "evidence_artifacts": [reminted_r_kernel_reference],
            },
        ],
        outcome="PROVED",
        fresh_process=True)
    CONTRACT.validate_verification_receipt(reminted_r_receipt)
    reminted_artifacts = {
        artifact_id: r_execution.artifact_bytes(artifact_id)
        for artifact_id in r_execution.artifact_ids
    }
    reminted_artifacts[extra_parent_reference["artifact_id"]] = (
        extra_parent_raw)
    reminted_artifacts[tampered_parent["receipt_id"]] = tampered_parent_raw
    reminted_artifacts[reminted_r_kernel_reference["artifact_id"]] = (
        reminted_r_kernel_raw)
    reminted_r_receipt_raw = CI.canonical_bytes(reminted_r_receipt)
    reminted_artifacts[reminted_r_receipt["receipt_id"]] = (
        reminted_r_receipt_raw)
    reminted_execution = LOCAL.SymmetryPrimaryLocalValidityExecution(
        "R", reminted_r_receipt_raw, reminted_artifacts,
        _token=LOCAL._CAPABILITY_TOKEN)
    rejects(
        lambda: LOCAL.validate_execution(reminted_execution),
        "an R closure whose reminted parent F receipt has extra evidence")

    mismatched = copy.deepcopy(child)
    first_f = sorted(mismatched["F"])[0]
    mismatched["F"][first_f] = {"rat": [2, 1]}
    mismatched_raw = CI.canonical_bytes(mismatched)
    mismatched_reference = _reference(
        "subject-bound-runtime-mismatched-f",
        "complete-exact-nfr-presentation@v1", mismatched_raw)
    mismatch_execution = LOCAL.execute_braided_child(
        f_execution, mismatched_reference, mismatched_raw)
    mismatch = LOCAL.typed_kernel(mismatch_execution)
    assert mismatch_execution.receipt["body"]["outcome"] == "INPUT_INVALID"
    assert mismatch["parent_binding"]["outcome"] == "INPUT_INVALID"
    assert mismatch["braided"] is None
    assert mismatch["braided_child_predicate_evaluated"] is False
    assert [row["predicate_id"] for row in mismatch_execution.receipt[
        "body"]["execution_trace"]] == [
            "parent_receipt_contract", "parent_nf_binding"]
    LOCAL.validate_execution(mismatch_execution)

    bad_r = copy.deepcopy(child)
    first_r = sorted(bad_r["R"])[0]
    bad_r["R"][first_r] = {"rat": [0, 1]}
    bad_r_raw = CI.canonical_bytes(bad_r)
    bad_r_execution = LOCAL.execute_braided_child(
        f_execution,
        _reference(
            "subject-bound-runtime-bad-r",
            "complete-exact-nfr-presentation@v1", bad_r_raw),
        bad_r_raw)
    assert bad_r_execution.receipt["body"]["outcome"] == "DISPROVED"
    LOCAL.validate_execution(bad_r_execution)

    missing_r = copy.deepcopy(child)
    missing_r["R"].pop(sorted(missing_r["R"])[0])
    missing_r_raw = CI.canonical_bytes(missing_r)
    missing_r_execution = LOCAL.execute_braided_child(
        f_execution,
        _reference(
            "subject-bound-runtime-missing-r",
            "complete-exact-nfr-presentation@v1", missing_r_raw),
        missing_r_raw)
    assert missing_r_execution.receipt["body"]["outcome"] == (
        "INPUT_INCOMPLETE")
    LOCAL.validate_execution(missing_r_execution)

    disproved_parent = copy.deepcopy(parent)
    first_parent_f = sorted(disproved_parent["F"])[0]
    disproved_parent["F"][first_parent_f] = {"rat": [2, 1]}
    disproved_parent_raw = CI.canonical_bytes(disproved_parent)
    disproved_f_execution = LOCAL.execute_fusion_parent(
        _reference(
            "subject-bound-runtime-disproved-nf",
            "complete-exact-nf-presentation@v1", disproved_parent_raw),
        disproved_parent_raw)
    assert disproved_f_execution.receipt["body"]["outcome"] != "PROVED"
    disproved_f_evidence = LOCAL.validate_execution(disproved_f_execution)
    assert disproved_f_evidence["kernel"]["outcome"] == (
        disproved_f_execution.receipt["body"]["outcome"])

    rejects(lambda: pickle.dumps(f_execution), "a serializable F capability")
    rejects(lambda: pickle.dumps(r_execution), "a serializable R capability")

    driver = open(
        os.path.join(
            HERE, "jl",
            "scientific_symmetry_primary_subject_bound_local_validity_"
            "driver.jl"),
        encoding="utf-8").read()
    r_body = driver.split("function verify_r_child(", 1)[1].split(
        "function _write(", 1)[0]
    assert "Verify._verify_fusion_category_" not in r_body
    assert "Verify._verify_braided_after_fusion_loaded" in r_body
    assert "Verify._verify_braided_after_fusion_v2_loaded" in r_body
    return "exact runtime positive/refutation/incomplete controls"


def main():
    _contract_controls()
    runtime_status = _runtime_controls()
    print(
        "solver_verifier_causal_symmetry_primary_subject_bound_local_"
        "validity_test: exact F/R subject bindings, four-level distinct "
        "kernel identities, reminted cross-level F/R swap rejection, "
        "parent NF/child NFR/parent receipt/F-kernel swap rejection, exact "
        "generic-receipt evidence sets, old/extra/missing/foreign/duplicate "
        "kernel rejection, no-pentagon R child, and " + runtime_status +
        " passed")


if __name__ == "__main__":
    main()
