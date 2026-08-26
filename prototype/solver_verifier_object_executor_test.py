"""Focused controls for typed one-closed-presentation receipt production."""

import copy
import hashlib
import os
import pickle

import canonical_identity as CI
import solver_verifier_contract as CONTRACT
import solver_verifier_frozen_family as FAMILY
import solver_verifier_object_executor as EXECUTOR


HERE = os.path.dirname(os.path.abspath(__file__))
BASE_CLOSED_OBJECT_KERNEL_SHA256 = (
    "97d476a55132b020b7690e05922a727ded2b8baed269a33f23f500492764198a")


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("closed-object executor accepted " + label)


def _positive_kernel():
    return {
        "schema": EXECUTOR.KERNEL_SCHEMA,
        "scope": EXECUTOR.KERNEL_SCOPE,
        "categorical_profile": "braided_fusion_category",
        "indexing": "scalar@v1",
        "contract": {"outcome": "PROVED", "detail": "contract proved"},
        "fusion": {"outcome": "PROVED", "detail": "fusion proved"},
        "braided": {"outcome": "PROVED", "detail": "braiding proved"},
        "outcome": "PROVED",
        "detail": "closed braided presentation proved",
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "heuristic_pruning_used": False,
        "solution_family_exhaustion_computed": False,
        "equivalence_computed": False,
        "global_quotient_computed": False,
        "category_identity_computed": False,
        "writer_invoked": False,
    }


def _exercise_progress_transport():
    observed = {}
    original_run = EXECUTOR.subprocess.run

    class Completed:
        returncode = 7

    def fake_run(argv, **kwargs):
        observed["argv"] = tuple(argv)
        observed["kwargs"] = dict(kwargs)
        return Completed()

    try:
        EXECUTOR.subprocess.run = fake_run
        kernel = EXECUTOR._run_kernel(
            b"{}", "fusion_category", {},
            implementation_snapshot={
                relative: b"source"
                for relative in EXECUTOR._JULIA_SNAPSHOT_FILES
            },
            environment={
                "JULIA_BIN": "/operational/fake-julia",
                "JULIA_VERIFY_PROJECT": "/operational/fake-project",
            })
    finally:
        EXECUTOR.subprocess.run = original_run

    assert kernel["outcome"] == "IMPLEMENTATION_FAILURE"
    assert observed["kwargs"]["stdout"] is EXECUTOR.subprocess.DEVNULL
    assert observed["kwargs"]["stderr"] is None
    assert observed["kwargs"]["check"] is False
    assert "prototype/jl/scientific_exact_verifier_progress.jl" in (
        EXECUTOR._JULIA_SNAPSHOT_FILES)
    assert "prototype/jl/src/CanonicalIdentity.jl" in (
        EXECUTOR._JULIA_SNAPSHOT_FILES)


def main():
    _exercise_progress_transport()
    fixture = os.path.join(
        HERE, "fixtures", "scalar_refinement_z3_parent.spec.json")
    document = CI.loads_exact_json(open(fixture, encoding="utf-8").read())
    document["cat"] = "typed-closed-object-z3-control"
    subject_raw = CI.canonical_bytes(document)
    subject = CONTRACT.artifact_reference(
        "typed-closed-object-z3", "complete-exact-nfr-presentation@v1",
        subject_raw)

    kernel = _positive_kernel()
    EXECUTOR.validate_closed_object_kernel(
        kernel, "braided_fusion_category")
    crossed = copy.deepcopy(kernel)
    crossed["solver_invoked"] = True
    rejects(
        lambda: EXECUTOR.validate_closed_object_kernel(
            crossed, "braided_fusion_category"),
        "solver authority")
    continued = copy.deepcopy(kernel)
    continued["fusion"]["outcome"] = "DISPROVED"
    continued["outcome"] = "PROVED"
    rejects(
        lambda: EXECUTOR.validate_closed_object_kernel(
            continued, "braided_fusion_category"),
        "continued execution after fusion refutation")
    rejects(
        lambda: EXECUTOR.execute_closed_presentation(
            subject, subject_raw + b"\n", "braided_fusion_category"),
        "subject bytes outside their artifact reference")
    if os.environ.get("JULIA_BIN") and os.environ.get(
            "JULIA_VERIFY_PROJECT"):
        execution = EXECUTOR.execute_closed_presentation(
            subject, subject_raw, "braided_fusion_category")
        receipt = execution.receipt
        CONTRACT.validate_verification_receipt(receipt)
        body = receipt["body"]
        assert body["verification_scope"] == "one_closed_presentation"
        assert body["verifier_role"] == "primary_exact"
        assert body["proposition_profile"] == (
            "braided-fusion-category-validity@v1")
        assert body["outcome"] == "PROVED"
        assert [
            row["cost_class"] for row in body["predicate_plan"]
        ] == [
            "C0_contract_bytes", "C4_global_coherence",
            "C5_child_profile"]
        assert body["parent_receipt_ids"] == []
        assert body["solver_invoked"] is False
        assert body["search_authority"] is False
        assert body["writer_authority"] is False
        kernel_reference = body["execution_trace"][-1][
            "evidence_artifacts"][0]
        kernel_raw = execution.artifact_bytes(
            kernel_reference["artifact_id"])
        assert hashlib.sha256(kernel_raw).hexdigest() == (
            BASE_CLOSED_OBJECT_KERNEL_SHA256)
        exact_kernel = CI.loads_exact_json(
            kernel_raw.decode("utf-8"))
        assert exact_kernel["outcome"] == "PROVED"
        assert exact_kernel["indexing"] == "scalar@v1"
        assert exact_kernel["solver_invoked"] is False

        family = FAMILY.build_frozen_parent_family(
            body["proposition_profile"], [{
                "subject_reference": subject,
                "subject_bytes": subject_raw,
                "receipt": receipt,
            }])
        resolved = FAMILY.resolve_frozen_parent_family(
            family,
            subject_bytes_by_id={subject["artifact_id"]: subject_raw},
            receipt_bytes_by_id={
                receipt["receipt_id"]:
                    execution.artifact_bytes(receipt["receipt_id"]),
            })
        assert resolved.parent_receipt(
            subject["artifact_id"])["receipt_id"] == receipt["receipt_id"]
        for reference in (
                [body["subject"], body["runtime_contract"],
                 body["implementation"]] +
                body["component_closure"] +
                [kernel_reference]):
            raw = execution.artifact_bytes(reference["artifact_id"])
            assert CONTRACT.artifact_reference(
                reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"]) == reference
        rejects(
            lambda: pickle.dumps(execution),
            "a serializable execution capability")
        rejects(
            lambda: copy.copy(execution),
            "a copyable execution capability")

        lower_execution = EXECUTOR.execute_closed_presentation(
            subject, subject_raw, "fusion_category")
        lower_receipt = lower_execution.receipt
        assert lower_receipt["body"]["outcome"] == "PROVED"
        assert lower_receipt["body"]["proposition_profile"] == (
            "fusion-category-validity@v1")
        assert [
            row["cost_class"]
            for row in lower_receipt["body"]["predicate_plan"]
        ] == ["C0_contract_bytes", "C4_global_coherence"]
        exact_status = "exact scalar fusion-plus-braiding kernel"
    else:
        exact_status = "structural-only runtime-unavailable control"

    print(
        "solver_verifier_object_executor_test: exact subject binding, "
        "single-object C0/C4/C5 plan, real typed parent receipt, no solver/"
        "set/equivalence/identity/writer authority, and " + exact_status +
        " passed")


if __name__ == "__main__":
    main()
