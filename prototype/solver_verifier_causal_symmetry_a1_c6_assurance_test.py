#!/usr/bin/env python3
"""Focused exact-join and adversarial controls for A1 C6 assurance."""

import copy

import canonical_identity as CI
import solver_verifier_causal_symmetry_a1_c6_assurance as JOIN
import solver_verifier_contract as CONTRACT


def _reference(name, schema, raw=None, media_type="application/json"):
    if raw is None:
        raw = CI.canonical_bytes({"name": name})
    return CONTRACT.artifact_reference(
        name, schema, raw, media_type=media_type), raw


def _reject(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("A1 C6 assurance accepted " + label)


def _plan(level):
    final = "C4_global_coherence" if level == "F" else "C5_child_profile"
    return [
        {
            "predicate_id": "contract",
            "cost_class": "C0_contract_bytes",
            "depends_on": [],
            "proposition": "exact-test-contract@v1",
        },
        {
            "predicate_id": "coherence",
            "cost_class": final,
            "depends_on": ["contract"],
            "proposition": "exact-test-coherence@v1",
        },
    ]


def _trace(level, evidence, *, extra=None):
    first = sorted(
        list(evidence) + ([] if extra is None else [extra]),
        key=lambda reference: reference["artifact_id"])
    return [
        {
            "predicate_id": "contract",
            "outcome": "PROVED",
            "evidence_artifacts": first,
        },
        {
            "predicate_id": "coherence",
            "outcome": "PROVED",
            "evidence_artifacts": first,
        },
    ]


def _receipt_pair(
        level, subject, primary_runtime, independent_runtime,
        primary_implementation, independent_implementation,
        primary_component, independent_component, *, primary_f=None,
        independent_f=None):
    primary_evidence = [
        subject, primary_runtime, primary_implementation, primary_component]
    if level == "F":
        primary = CONTRACT.build_primary_object_receipt(
            subject=subject,
            proposition_profile=JOIN._PROPOSITION_PROFILE[level],
            verification_route_profile="test-primary-f@v1",
            runtime_contract=primary_runtime,
            implementation=primary_implementation,
            component_closure=[primary_component],
            predicate_plan=_plan(level),
            execution_trace=_trace(level, primary_evidence),
            outcome="PROVED")
    else:
        primary = CONTRACT.build_dependent_object_receipt(
            subject=subject,
            proposition_profile=JOIN._PROPOSITION_PROFILE[level],
            verification_route_profile="test-primary-r@v1",
            runtime_contract=primary_runtime,
            implementation=primary_implementation,
            component_closure=[primary_component],
            parent_receipt_ids=[primary_f["artifact_id"]],
            predicate_plan=_plan(level),
            execution_trace=_trace(level, primary_evidence, extra=primary_f),
            outcome="PROVED", fresh_process=True)
    primary_reference = CONTRACT.document_reference(primary)
    independent_evidence = [
        subject, independent_runtime, independent_implementation,
        independent_component, primary_reference]
    independent = CONTRACT.build_independent_object_receipt(
        subject=subject,
        proposition_profile=JOIN._PROPOSITION_PROFILE[level],
        verification_route_profile="test-independent-" + level.lower() +
            "@v1",
        runtime_contract=independent_runtime,
        implementation=independent_implementation,
        component_closure=[independent_component],
        primary_receipt_id=primary["receipt_id"],
        primary_implementation_id=primary_implementation["artifact_id"],
        predicate_plan=_plan(level),
        execution_trace=_trace(
            level, independent_evidence, extra=independent_f),
        outcome="PROVED")
    return primary, independent


class _TinyExecution:
    def __init__(self, artifacts):
        self._artifacts = dict(artifacts)

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifacts))

    def artifact_bytes(self, artifact_id):
        return self._artifacts[artifact_id]


def main():
    implementation, implementation_raw, implementation_ref, sources = (
        JOIN._implementation_snapshot())
    JOIN.validate_implementation(implementation)
    component_closure = sorted(
        [row["artifact"] for row in implementation["body"]["components"]],
        key=lambda reference: reference["artifact_id"])
    assert set(sources) == set(JOIN._COMPONENT_FILES)
    assert implementation["body"]["category_algebra_recomputed"] is False
    forged_implementation = copy.deepcopy(implementation)
    forged_implementation["body"]["c7_computed"] = True
    forged_implementation["implementation_id"] = JOIN._content_id(
        JOIN.IMPLEMENTATION_PREFIX, JOIN.IMPLEMENTATION_TAG,
        forged_implementation["body"])
    _reject(
        lambda: JOIN.validate_implementation(forged_implementation),
        "a join implementation claiming C7")

    primary_result_ref, primary_result_raw = _reference(
        "test-primary-result", JOIN.PRIMARY.SCHEMA)
    independent_result_ref, independent_result_raw = _reference(
        "test-independent-result", JOIN.INDEPENDENT.SCHEMA)
    tiny_primary = _TinyExecution({
        primary_result_ref["artifact_id"]: primary_result_raw})
    tiny_independent = _TinyExecution({
        independent_result_ref["artifact_id"]: independent_result_raw})
    primary_closure = JOIN._source_closure(
        "primary_qualification", primary_result_ref, tiny_primary)
    independent_closure = JOIN._source_closure(
        "independent_c6", independent_result_ref, tiny_independent)
    primary_closure_ref = JOIN._source_closure_reference(primary_closure)
    independent_closure_ref = JOIN._source_closure_reference(
        independent_closure)
    JOIN._validate_inventory_bytes(
        primary_closure, tiny_primary.artifact_ids,
        {primary_result_ref["artifact_id"]: primary_result_raw}, "test")
    _reject(
        lambda: JOIN._validate_inventory_bytes(
            primary_closure, (),
            {primary_result_ref["artifact_id"]: primary_result_raw},
            "partial"),
        "a partial source inventory")

    primary_runtime, primary_runtime_raw = _reference(
        "test-primary-runtime", JOIN.PRIMARY.RUNTIME.SCHEMA)
    independent_runtime, independent_runtime_raw = _reference(
        "test-independent-runtime", JOIN.RUNNER.RUNTIME.SCHEMA)
    changed_independent_runtime, changed_independent_runtime_raw = _reference(
        "test-changed-independent-runtime", JOIN.RUNNER.RUNTIME.SCHEMA)
    primary_implementation, primary_implementation_raw = _reference(
        "test-primary-implementation",
        JOIN.PRIMARY.LOCAL.IMPLEMENTATION_SCHEMA)
    independent_implementation, independent_implementation_raw = _reference(
        "test-independent-implementation", JOIN.RUNNER.IMPLEMENTATION_SCHEMA)
    primary_component, primary_component_raw = _reference(
        "test-primary-component", "python-source@v1", b"primary",
        media_type="text/plain")
    independent_component, independent_component_raw = _reference(
        "test-independent-component", "julia-source@v1", b"independent",
        media_type="text/plain")
    primary_qualification, _ = _reference(
        "test-primary-qualification", JOIN.PRIMARY.QUALIFICATION_SCHEMA)
    independent_qualification, _ = _reference(
        "test-independent-qualification", JOIN.INDEPENDENT.MEMBER_SCHEMA)
    join_context = JOIN._join_context(
        primary_runtime, independent_runtime, primary_closure_ref,
        independent_closure_ref, implementation_ref, component_closure)
    join_context_raw = CI.canonical_bytes(join_context)
    join_context_ref = JOIN._join_context_reference(join_context)

    f_subject, f_subject_raw = _reference(
        "test-f-subject", "complete-exact-nf-presentation@v1")
    other_f_subject, other_f_subject_raw = _reference(
        "test-other-f-subject", "complete-exact-nf-presentation@v1")
    r_subject, r_subject_raw = _reference(
        "test-r-subject", "complete-exact-nfr-presentation@v1")
    primary_f, independent_f = _receipt_pair(
        "F", f_subject, primary_runtime, independent_runtime,
        primary_implementation, independent_implementation,
        primary_component, independent_component)
    primary_f_ref = CONTRACT.document_reference(primary_f)
    independent_f_ref = CONTRACT.document_reference(independent_f)
    f_assurance = JOIN._assurance_document(
        "F", f_subject, primary_f_ref, independent_f_ref,
        primary_implementation, independent_implementation,
        primary_runtime, independent_runtime, primary_qualification,
        independent_qualification, primary_closure_ref,
        independent_closure_ref, implementation_ref, join_context_ref,
        component_closure)
    f_assurance_ref = CONTRACT.document_reference(f_assurance)
    primary_r, independent_r = _receipt_pair(
        "R", r_subject, primary_runtime, independent_runtime,
        primary_implementation, independent_implementation,
        primary_component, independent_component,
        primary_f=primary_f_ref, independent_f=independent_f_ref)
    primary_r_ref = CONTRACT.document_reference(primary_r)
    independent_r_ref = CONTRACT.document_reference(independent_r)
    r_assurance = JOIN._assurance_document(
        "R", r_subject, primary_r_ref, independent_r_ref,
        primary_implementation, independent_implementation,
        primary_runtime, independent_runtime, primary_qualification,
        independent_qualification, primary_closure_ref,
        independent_closure_ref, implementation_ref, join_context_ref,
        component_closure, fusion_assurance=f_assurance_ref)
    r_assurance_ref = CONTRACT.document_reference(r_assurance)
    for receipt in (f_assurance, r_assurance):
        CONTRACT.validate_verification_receipt(receipt)
        assert receipt["body"]["verifier_role"] == (
            "assurance_composite_exact_replay")
        assert receipt["body"]["verification_scope"] == (
            "one_closed_presentation_assurance")
        assert receipt["body"]["outcome"] == "PROVED"
        assert receipt["body"]["fresh_process"] is False
        assert all(item["cost_class"] in {
            "C0_contract_bytes", "C6_independent_replay"}
            for item in receipt["body"]["predicate_plan"])

    store = {
        primary_runtime["artifact_id"]: primary_runtime_raw,
        independent_runtime["artifact_id"]: independent_runtime_raw,
        changed_independent_runtime["artifact_id"]:
            changed_independent_runtime_raw,
        primary_implementation["artifact_id"]: primary_implementation_raw,
        independent_implementation["artifact_id"]:
            independent_implementation_raw,
        primary_component["artifact_id"]: primary_component_raw,
        independent_component["artifact_id"]: independent_component_raw,
        f_subject["artifact_id"]: f_subject_raw,
        other_f_subject["artifact_id"]: other_f_subject_raw,
        r_subject["artifact_id"]: r_subject_raw,
        primary_f_ref["artifact_id"]: CI.canonical_bytes(primary_f),
        independent_f_ref["artifact_id"]: CI.canonical_bytes(independent_f),
        primary_r_ref["artifact_id"]: CI.canonical_bytes(primary_r),
        independent_r_ref["artifact_id"]: CI.canonical_bytes(independent_r),
        f_assurance_ref["artifact_id"]: CI.canonical_bytes(f_assurance),
        r_assurance_ref["artifact_id"]: CI.canonical_bytes(r_assurance),
        implementation_ref["artifact_id"]: implementation_raw,
        join_context_ref["artifact_id"]: join_context_raw,
    }
    for row in implementation["body"]["components"]:
        store[row["artifact"]["artifact_id"]] = sources[row["logical_name"]]
    f_path = {
        "category_level": "F",
        "subject": f_subject,
        "primary_receipt": primary_f_ref,
        "independent_receipt": independent_f_ref,
        "primary_implementation": primary_implementation,
        "independent_implementation": independent_implementation,
        "primary_runtime": primary_runtime,
        "independent_runtime": independent_runtime,
        "assurance_receipt": f_assurance_ref,
        "fusion_parent_assurance": None,
    }
    r_path = {
        "category_level": "R",
        "subject": r_subject,
        "primary_receipt": primary_r_ref,
        "independent_receipt": independent_r_ref,
        "primary_implementation": primary_implementation,
        "independent_implementation": independent_implementation,
        "primary_runtime": primary_runtime,
        "independent_runtime": independent_runtime,
        "assurance_receipt": r_assurance_ref,
        "fusion_parent_assurance": f_assurance_ref,
    }
    JOIN._validate_receipt_path(
        store, f_path, "F", primary_qualification,
        independent_qualification, primary_closure_ref,
        independent_closure_ref, implementation_ref, join_context_ref,
        component_closure, [independent_component])
    JOIN._validate_receipt_path(
        store, r_path, "R", primary_qualification,
        independent_qualification, primary_closure_ref,
        independent_closure_ref, implementation_ref, join_context_ref,
        component_closure, [independent_component],
        primary_fusion_receipt=primary_f_ref,
        independent_fusion_receipt=independent_f_ref,
        fusion_assurance=f_assurance_ref)

    crossed = copy.deepcopy(f_path)
    crossed["subject"] = other_f_subject
    _reject(
        lambda: JOIN._validate_receipt_path(
            store, crossed, "F", primary_qualification,
            independent_qualification, primary_closure_ref,
            independent_closure_ref, implementation_ref, join_context_ref,
            component_closure, [independent_component]),
        "a cross-subject assurance")
    changed_runtime = copy.deepcopy(f_path)
    changed_runtime["independent_runtime"] = changed_independent_runtime
    _reject(
        lambda: JOIN._validate_receipt_path(
            store, changed_runtime, "F", primary_qualification,
            independent_qualification, primary_closure_ref,
            independent_closure_ref, implementation_ref, join_context_ref,
            component_closure, [independent_component]),
        "a changed independent runtime")
    partial_r = copy.deepcopy(r_path)
    partial_r["fusion_parent_assurance"] = None
    _reject(
        lambda: JOIN._validate_path_shape(partial_r, "R"),
        "an R assurance without its same-member F assurance")

    changed_receipt_store = dict(store)
    changed_receipt_store[independent_f_ref["artifact_id"]] = (
        CI.canonical_bytes({"changed": True}))
    _reject(
        lambda: JOIN._validate_receipt_path(
            changed_receipt_store, f_path, "F", primary_qualification,
            independent_qualification, primary_closure_ref,
            independent_closure_ref, implementation_ref, join_context_ref,
            component_closure, [independent_component]),
        "changed bytes under an independent receipt address")

    _reject(
        lambda: JOIN.CausalA1C6AssuranceExecution({}, {}, (), ()),
        "a caller-forged execution capability")
    print(
        "solver_verifier_causal_symmetry_a1_c6_assurance_test: exact F/R "
        "two-path composite receipts passed; cross-subject binding, changed "
        "runtime, missing same-member F assurance, changed receipt bytes, "
        "partial source inventory, forged C7 authority, and caller-forged "
        "capability failed closed; no category algebra or higher authority "
        "was introduced")


if __name__ == "__main__":
    main()
