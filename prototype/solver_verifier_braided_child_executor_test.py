"""Focused controls for parent-dependent one-R-child verification."""

import copy
import os
import pickle

from autotqft.evidence import exact_json as CI
from autotqft.verification import local_batch as CHILD
from autotqft.verification import receipt as RECEIPT
from autotqft.evidence import reference as REFERENCE
import solver_verifier_solution_domain as DOMAIN
from autotqft.verification import closed_object as OBJECT


HERE = os.path.dirname(os.path.abspath(__file__))


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("braided-child executor accepted " + label)


def _reference(name, raw):
    return REFERENCE.build(
        name, "complete-exact-nfr-presentation@v1", raw)


def _exercise_progress_transport():
    observed = {}
    original_run = CHILD.subprocess.run

    class Completed:
        returncode = 7

    def fake_run(argv, **kwargs):
        observed["argv"] = tuple(argv)
        observed["kwargs"] = dict(kwargs)
        return Completed()

    try:
        CHILD.subprocess.run = fake_run
        batch = CHILD._run_kernel(
            "braided_child", ((_reference("child-progress", b"{}"), b"{}"),),
            "fusion_category", {}, {
                relative: b"source"
                for relative in CHILD._JULIA_SNAPSHOT_FILES
            }, {
                "JULIA_BIN": "/operational/fake-julia",
                "JULIA_VERIFY_PROJECT": "/operational/fake-project",
            }, parent_raw=b"{}", parent_receipt_raw=b"{}")
    finally:
        CHILD.subprocess.run = original_run

    assert batch["results"][0]["kernel"]["outcome"] == "IMPLEMENTATION_FAILURE"
    assert observed["kwargs"]["stdout"] is CHILD.subprocess.DEVNULL
    assert observed["kwargs"]["stderr"] is None
    assert observed["kwargs"]["check"] is False
    assert observed["argv"][-4] == "batch"
    assert "prototype/jl/scientific_exact_verifier_progress.jl" in (
        CHILD._JULIA_SNAPSHOT_FILES)
    assert "prototype/jl/src/CanonicalIdentity.jl" in (
        CHILD._JULIA_SNAPSHOT_FILES)


def _assembly_roundtrip(parent, execution):
    """Whole dependent results reopen and assemble without another kernel."""
    body = execution.receipt["body"]
    raw = lambda ref: execution.artifact_bytes(ref["artifact_id"])
    implementation_raw = raw(body["implementation"])
    implementation = CI.loads_exact_json(implementation_raw.decode("utf-8"))
    kernel_ref = next(ref for row in body["execution_trace"]
                      for ref in row["evidence_artifacts"]
                      if ref["artifact_schema"] == CHILD.CHILD_KERNEL_SCHEMA)
    arguments = dict(
        runtime=(body["runtime_contract"], raw(body["runtime_contract"])),
        implementation=(implementation, implementation_raw,
                        body["implementation"], body["component_closure"],
                        {row["logical_name"]: raw(row["artifact"])
                         for row in implementation["body"]["components"]}),
        verification_route_profile=body["verification_route_profile"],
        fresh_process=body["fresh_process"])
    batch_refs = {ref["artifact_id"]: ref for row in body["execution_trace"]
                  for ref in row["evidence_artifacts"] if ref["artifact_schema"] == CHILD.BATCH_SCHEMA}
    if batch_refs:
        batch_ref, = batch_refs.values()
        arguments["batch_evidence"] = batch_ref, raw(batch_ref)
    parent_state = CHILD.validate_fusion_parent(parent)
    subject = body["subject"], raw(body["subject"])
    kernel = CI.loads_exact_json(raw(kernel_ref).decode("utf-8"))
    rebuild = lambda **changes: CHILD.BraidedChildExecution.from_validated_kernel(
        parent, parent_state, subject, kernel, **(arguments | changes))
    rebuilt = rebuild()
    assert rebuilt.artifact_ids == execution.artifact_ids
    assert all(rebuilt.artifact_bytes(key) == execution.artifact_bytes(key)
               for key in execution.artifact_ids)
    rejects(lambda: rebuild(runtime=(body["runtime_contract"], b"{}")),
            "changed runtime evidence in assembly")
    rejects(lambda: rebuild(batch_evidence=(kernel_ref, raw(kernel_ref))),
            "repeated batch evidence identity")
    rejects(lambda: rebuild(batch_evidence=(
        REFERENCE.build("assembly-batch", "test-batch@v1", b"{}"),
        b"changed")), "batch evidence bytes outside their reference")


def main():
    _exercise_progress_transport()
    fixture = os.path.join(
        HERE, "fixtures", "scalar_refinement_z3_parent.spec.json")
    braided = CI.loads_exact_json(open(fixture, encoding="utf-8").read())
    braided["cat"] = "parent-dependent-z3-braided-child"
    fusion = copy.deepcopy(braided)
    fusion["cat"] = "parent-dependent-z3-fusion-parent"
    fusion["R"] = {}
    fusion_raw = CI.canonical_bytes(fusion)
    braided_raw = CI.canonical_bytes(braided)
    fusion_reference = REFERENCE.build(
        "parent-dependent-z3-fusion-parent",
        "complete-exact-nf-presentation@v1", fusion_raw)
    braided_reference = _reference(
        "parent-dependent-z3-braided-child", braided_raw)

    if not (os.environ.get("JULIA_BIN") and os.environ.get(
            "JULIA_VERIFY_PROJECT")):
        print(
            "solver_verifier_braided_child_executor_test: runtime "
            "unavailable; no scientific verdict")
        return

    parent = OBJECT.execute_closed_presentation(
        fusion_reference, fusion_raw, "fusion_category")
    parent_receipt = parent.receipt
    assert parent_receipt["body"]["outcome"] == "PROVED"
    assert parent_receipt["body"]["proposition_profile"] == (
        "fusion-category-validity@v1")

    parent_with_r = copy.deepcopy(fusion)
    parent_with_r["R"] = copy.deepcopy(braided["R"])
    parent_with_r_raw = CI.canonical_bytes(parent_with_r)
    parent_with_r_reference = REFERENCE.build(
        "parent-dependent-z3-fusion-parent-with-r",
        "complete-exact-nf-presentation@v1", parent_with_r_raw)
    parent_with_r_execution = OBJECT.execute_closed_presentation(
        parent_with_r_reference, parent_with_r_raw, "fusion_category")
    assert parent_with_r_execution.receipt["body"]["outcome"] == "PROVED"
    rejects(
        lambda: CHILD.execute_braided_child_presentation(
            parent_with_r_execution, braided_reference, braided_raw),
        "an NF parent carrying supplied R coordinates")

    execution = CHILD.execute_braided_child_presentation(
        parent, braided_reference, braided_raw)
    receipt = execution.receipt
    RECEIPT.validate_scoped(receipt)
    body = receipt["body"]
    assert body["outcome"] == "PROVED"
    assert body["verifier_role"] == "dependent_exact"
    assert body["verification_scope"] == "one_closed_presentation"
    assert body["proposition_profile"] == (
        "braided-fusion-category-validity@v1")
    assert body["parent_receipt_ids"] == [parent_receipt["receipt_id"]]
    assert [row["cost_class"] for row in body["predicate_plan"]] == [
        "C0_contract_bytes", "C0_contract_bytes", "C5_child_profile"]
    assert all(
        row["cost_class"] != "C4_global_coherence"
        for row in body["predicate_plan"])
    kernel_reference = body["execution_trace"][-1][
        "evidence_artifacts"][0]
    kernel_raw = execution.artifact_bytes(
        kernel_reference["artifact_id"])
    kernel = CI.loads_exact_json(
        kernel_raw.decode("utf-8"))
    assert kernel == {
        "schema": CHILD.CHILD_KERNEL_SCHEMA, "scope": CHILD.CHILD_KERNEL_SCOPE,
        "outcome": "PROVED", "indexing": "scalar@v1",
        "detail": "both hexagon equations hold",
        "contract": {"outcome": "PROVED", "detail":
            "exact parent receipt and complete parent/child spec@v3 bytes loaded"},
        "parent_binding": {"outcome": "PROVED", "detail":
            "child labels, unit, N, indexing, and complete F data exactly match the proved parent"},
        "braided": {"outcome": "PROVED", "detail": "both hexagon equations hold"},
        "parent_fusion_receipt_consumed": True,
        "braided_child_predicate_evaluated": True,
        **{field: False for field in (
            "fusion_validity_recomputed", "unknown_coordinates_selected", "solver_invoked",
            "heuristic_pruning_used", "solution_family_exhaustion_computed",
            "equivalence_computed", "global_quotient_computed",
            "category_identity_computed", "writer_invoked")},
    }

    family = DOMAIN.build_frozen_parent_family(
        "braided-fusion-category-validity@v1", [{
            "subject_reference": braided_reference,
            "subject_bytes": braided_raw,
            "receipt": receipt,
        }])
    resolved_family = DOMAIN.resolve_frozen_parent_family(
        family,
        subject_bytes_by_id={
            braided_reference["artifact_id"]: braided_raw},
        receipt_bytes_by_id={
            receipt["receipt_id"]:
                execution.artifact_bytes(receipt["receipt_id"]),
        })
    assert resolved_family.parent_receipt(
        braided_reference["artifact_id"])["receipt_id"] == (
            receipt["receipt_id"])

    changed_f = copy.deepcopy(braided)
    first_f = sorted(changed_f["F"])[0]
    changed_f["F"][first_f] = {"rat": [2, 1]}
    changed_f_raw = CI.canonical_bytes(changed_f)
    changed_f_execution = CHILD.execute_braided_child_presentation(
        parent,
        _reference("parent-dependent-z3-changed-f", changed_f_raw),
        changed_f_raw)
    changed_f_receipt = changed_f_execution.receipt
    assert changed_f_receipt["body"]["outcome"] == "INPUT_INVALID"
    assert [
        row["predicate_id"]
        for row in changed_f_receipt["body"]["execution_trace"]
    ] == ["parent_receipt_contract", "parent_nf_binding"]

    bad_r = copy.deepcopy(braided)
    first_r = sorted(bad_r["R"])[0]
    bad_r["R"][first_r] = {"rat": [0, 1]}
    bad_r_raw = CI.canonical_bytes(bad_r)
    bad_r_execution = CHILD.execute_braided_child_presentation(
        parent,
        _reference("parent-dependent-z3-bad-r", bad_r_raw),
        bad_r_raw)
    bad_r_receipt = bad_r_execution.receipt
    assert bad_r_receipt["body"]["outcome"] == "DISPROVED"
    assert [
        row["predicate_id"]
        for row in bad_r_receipt["body"]["execution_trace"]
    ] == [
        "parent_receipt_contract", "parent_nf_binding",
        "braided_coherence"]

    for result in (execution, changed_f_execution, bad_r_execution):
        _assembly_roundtrip(parent, result)

    rejects(
        lambda: CHILD.execute_braided_child_presentation(
            object(), braided_reference, braided_raw),
        "a non-capability parent")
    rejects(lambda: pickle.dumps(execution), "a serializable capability")
    rejects(
        lambda: CHILD.execute_braided_child_presentation(
            parent, braided_reference, braided_raw + b"\n"),
        "child bytes outside their reference")
    print(
        "solver_verifier_braided_child_executor_test: exact positive F "
        "parent consumption, C0 N/F binding, scalar C5-only child replay, "
        "changed-F rejection, bad-R refutation, and no repeated fusion/solver/"
        "set/quotient authority passed")


if __name__ == "__main__":
    main()
