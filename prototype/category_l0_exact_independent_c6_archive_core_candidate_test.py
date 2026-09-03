#!/usr/bin/env python3
"""Cheap F/R two-path controls for the shared independent-C6 core."""

from __future__ import annotations

import copy
from pathlib import Path

import canonical_identity as CI
import category_l0_exact_independent_c6_archive_core_candidate as CORE
import solver_verifier_contract as CONTRACT


_FIXTURE = (
    Path(__file__).resolve().parent.parent / "symmetry" /
    "a1_s1_category_crosspath_level_1_release_v1" / "evidence" /
    "category" / "R2_001")


def _reference(identity, schema, raw=b"fixture\n", media_type="application/json"):
    return CONTRACT.artifact_reference(
        identity, schema, raw, media_type=media_type)


def _load(name):
    return CI.loads_exact_json((_FIXTURE / name).read_text())


def _family():
    fusion = []
    for index, name in enumerate((
            "atlas_R2_001_1.json", "atlas_R2_001_2.json"), 1):
        spec = _load(name)
        raw = CI.canonical_bytes(spec)
        fusion.append({
            "presentation": _reference(
                "core-c6-fixture-f-%04d" % index,
                CORE.PAIR_SUBJECT_SCHEMAS["F"], raw),
            "spec": spec,
        })
    braided = []
    for index, (name, parent_index) in enumerate((
            ("solved_R2_001_1_R1.json", 0),
            ("solved_R2_001_1_R2.json", 0),
            ("solved_R2_001_2_R1.json", 1),
            ("solved_R2_001_2_R2.json", 1)), 1):
        spec = _load(name)
        raw = CI.canonical_bytes(spec)
        braided.append({
            "presentation": _reference(
                "core-c6-fixture-r-%04d" % index,
                CORE.PAIR_SUBJECT_SCHEMAS["R"], raw),
            "parent_fusion_presentation": copy.deepcopy(
                fusion[parent_index]["presentation"]),
            "spec": spec,
        })
    return fusion, braided


def _plan(level):
    plan = [{
        "predicate_id": "contract",
        "cost_class": "C0_contract_bytes",
        "depends_on": [],
        "proposition": "focused-exact-contract@v1",
    }, {
        "predicate_id": "fusion_coherence",
        "cost_class": "C4_global_coherence",
        "depends_on": ["contract"],
        "proposition": "focused-exact-fusion@v1",
    }]
    if level == "R":
        plan.append({
            "predicate_id": "braided_coherence",
            "cost_class": "C5_child_profile",
            "depends_on": ["fusion_coherence"],
            "proposition": "focused-exact-braiding@v1",
        })
    return plan


def _trace(plan, evidence):
    return [{
        "predicate_id": row["predicate_id"],
        "outcome": "PROVED",
        "evidence_artifacts": evidence,
    } for row in plan]


def _pair():
    fusion, braided = _family()
    fusion = fusion[0]
    braided = next(
        row for row in braided
        if row["parent_fusion_presentation"] == fusion["presentation"])
    f_raw = CI.canonical_bytes(fusion["spec"])
    r_raw = CI.canonical_bytes(braided["spec"])
    runtime = _reference("focused-primary-runtime", "focused-runtime@v1")
    implementation = _reference(
        "focused-primary-implementation", "focused-implementation@v1")
    component = _reference(
        "focused-primary-component", "python-source@v1", b"source\n",
        media_type="text/plain")
    f_plan = _plan("F")
    f_primary = CONTRACT.build_primary_object_receipt(
        subject=fusion["presentation"],
        proposition_profile=CORE.PAIR_PROPOSITION_PROFILES["F"],
        verification_route_profile="focused-primary-f@v1",
        runtime_contract=runtime, implementation=implementation,
        component_closure=[component], predicate_plan=f_plan,
        execution_trace=_trace(
            f_plan, [fusion["presentation"], component]), outcome="PROVED")
    f_reference = CONTRACT.document_reference(f_primary)
    r_plan = _plan("R")
    r_primary = CONTRACT.build_dependent_object_receipt(
        subject=braided["presentation"],
        proposition_profile=CORE.PAIR_PROPOSITION_PROFILES["R"],
        verification_route_profile="focused-primary-r@v1",
        runtime_contract=runtime, implementation=implementation,
        component_closure=[component],
        parent_receipt_ids=[f_primary["receipt_id"]],
        predicate_plan=r_plan,
        execution_trace=_trace(
            r_plan, [braided["presentation"], f_reference]),
        outcome="PROVED")
    r_reference = CONTRACT.document_reference(r_primary)
    return {
        "fusion_subject": fusion["presentation"],
        "fusion_subject_raw": f_raw,
        "fusion_receipt": f_primary,
        "fusion_receipt_raw": CI.canonical_bytes(f_primary),
        "fusion_receipt_reference": f_reference,
        "braided_subject": braided["presentation"],
        "braided_subject_raw": r_raw,
        "braided_receipt": r_primary,
        "braided_receipt_raw": CI.canonical_bytes(r_primary),
        "braided_receipt_reference": r_reference,
    }


def _fake_kernel_execution(source_id, source_schema, source_raw,
                           fusion, braided, _environment, *, positive=True):
    input_state = CORE.KERNEL.build_input(
        source_id, fusion, braided)
    (implementation, implementation_raw, implementation_reference,
     component_closure, sources) = CORE.KERNEL.implementation_snapshot()
    runtime_raw = CI.canonical_bytes({"focused": "runtime"})
    runtime_reference = _reference(
        "focused-independent-runtime", CORE.RUNTIME.SCHEMA, runtime_raw)
    f_stage = {
        "outcome": "PROVED" if positive else "DISPROVED",
        "detail": "focused fusion result",
    }
    r_stage = {
        "outcome": "PROVED", "detail": "focused braided result"}
    kernel = {
        "schema": CORE.KERNEL.KERNEL_SCHEMA,
        "source_id": input_state["document"]["source_id"],
        "fusion_results": [{
            "presentation_id": fusion[0]["presentation"]["artifact_id"],
            "fusion": f_stage,
        }],
        "braided_results": [{
            "presentation_id": braided[0]["presentation"]["artifact_id"],
            "parent_fusion_presentation_id": fusion[0]["presentation"][
                "artifact_id"],
            "fusion_parent": f_stage,
            "braided_kernel_executed": positive,
            "braided": r_stage if positive else None,
        }],
        "fusion_execution_count": 1,
        "braided_presentation_count": 1,
        "braided_attempt_count": 1 if positive else 0,
        "braided_kernel_execution_count": 1 if positive else 0,
        **{field: True for field in CORE.KERNEL.KERNEL_TRUE_FIELDS},
        **{field: False for field in CORE.KERNEL.KERNEL_FALSE_FIELDS},
    }
    kernel_raw = CI.canonical_bytes(kernel)
    kernel_reference = CONTRACT.artifact_reference(
        CORE.KERNEL.KERNEL_PREFIX + CORE.KERNEL.sha256(kernel_raw),
        CORE.KERNEL.KERNEL_SCHEMA, kernel_raw)
    source_reference = _reference(source_id, source_schema, source_raw)
    artifacts = {}
    for reference, raw in (
            (source_reference, source_raw),
            (implementation_reference, implementation_raw),
            (runtime_reference, runtime_raw),
            (input_state["reference"], input_state["raw"]),
            (kernel_reference, kernel_raw)):
        CORE._put(artifacts, reference, raw)
    for component_row in implementation["body"]["components"]:
        CORE._put(
            artifacts, component_row["artifact"],
            sources[component_row["logical_name"]])
    return {
        "source_reference": source_reference,
        "implementation": implementation,
        "implementation_reference": implementation_reference,
        "component_closure": component_closure,
        "runtime_reference": runtime_reference,
        "input_state": input_state,
        "kernel_reference": kernel_reference,
        "kernel": kernel,
        "artifacts": artifacts,
    }


def _must_reject(action, label):
    try:
        action()
    except CORE.ExactIndependentC6ArchiveCoreRejected:
        return
    raise AssertionError("independent C6 pair accepted " + label)


def main():
    pair = _pair()
    source_raw = CI.canonical_bytes({"schema": "focused-source@v1"})
    _must_reject(
        lambda: CORE._runtime_loader(CI.canonical_bytes({
            "schema": CORE.RUNTIME.SCHEMA,
        })),
        "a malformed independent runtime")
    original = CORE._kernel_execution
    CORE._kernel_execution = _fake_kernel_execution
    try:
        execution = CORE.execute_primary_pair(
            "focused-source", "focused-source@v1", source_raw, pair, {})
    finally:
        CORE._kernel_execution = original
    paths = execution["pair"]
    assert paths["fusion"]["outcome"] == "PROVED"
    assert paths["braided"]["outcome"] == "PROVED"
    receipts = {}
    for level in ("fusion", "braided"):
        for role in ("primary_receipt", "independent_receipt",
                     "assurance_receipt"):
            reference = paths[level][role]
            raw = execution["artifacts"][reference["artifact_id"]][1]
            receipt = CONTRACT.loads_exact_document(raw)
            assert CONTRACT.document_reference(receipt) == reference
            receipts[(level, role)] = receipt
    assert receipts[("fusion", "primary_receipt")]["body"][
        "verifier_role"] == "primary_exact"
    assert receipts[("braided", "primary_receipt")]["body"][
        "verifier_role"] == "dependent_exact"
    assert all(receipts[(level, "independent_receipt")]["body"][
        "verifier_role"] == "independent_exact_replay"
        for level in ("fusion", "braided"))
    assert all(receipts[(level, "assurance_receipt")]["body"][
        "verifier_role"] == "assurance_composite_exact_replay"
        for level in ("fusion", "braided"))
    assert receipts[("braided", "primary_receipt")]["body"][
        "parent_receipt_ids"] == [
            receipts[("fusion", "primary_receipt")]["receipt_id"]]
    for level in ("fusion", "braided"):
        assurance = receipts[(level, "assurance_receipt")]["body"]
        assert assurance["parent_receipt_ids"] == sorted([
            receipts[(level, "primary_receipt")]["receipt_id"],
            receipts[(level, "independent_receipt")]["receipt_id"],
        ])

    changed = copy.deepcopy(pair)
    changed["braided_receipt"]["body"]["parent_receipt_ids"] = []
    changed["braided_receipt_raw"] = CI.canonical_bytes(
        changed["braided_receipt"])
    _must_reject(lambda: CORE.execute_primary_pair(
        "focused-source", "focused-source@v1", source_raw, changed, {}),
        "a changed primary F-to-R receipt parent")

    CORE._kernel_execution = lambda *args, **kwargs: _fake_kernel_execution(
        *args, **kwargs, positive=False)
    try:
        _must_reject(lambda: CORE.execute_primary_pair(
            "focused-source", "focused-source@v1", source_raw, pair, {}),
            "a non-positive independent F replay")
    finally:
        CORE._kernel_execution = original
    print(
        "category_l0_exact_independent_c6_archive_core_candidate_test=PASS "
        "one_kernel=true F_primary_independent_composite=1-1-1 "
        "R_primary_independent_composite=1-1-1 nonpositive_rejected=true")


if __name__ == "__main__":
    main()
