"""Focused zero-algebra tests for the runtime-bound CR-1 adapter."""

import copy
import os
import subprocess
import tempfile

import jsonschema

import atlas_cr1_runtime_contract_current_candidate as RUNTIME
import canonical_identity as CI
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter as CR1
import solver_verifier_cr1_archive as CR1_ARCHIVE
import solver_verifier_cr1_fresh_replay as FRESH
import solver_verifier_cr1_adapter_test as FIX
import solver_verifier_cr1_runtime_adapter as BOUND
import solver_verifier_cr1_successor_adapter_test as SUCCESSOR_ADAPTER_TEST
import solver_verifier_object_executor as OBJECT
import solver_verifier_proposal_adapters as PROPOSAL


def rejects(action, label):
    try:
        action()
    except (ValueError, RuntimeError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid fresh-process replay accepted: " + label)


def main():
    n = FIX._spec("synthetic-runtime-chain")
    n_raw = CI.canonical_bytes(n)
    n_reference = FIX._reference(
        "cr1-runtime-n", "complete-exact-n-presentation@v1", n_raw)
    nf = copy.deepcopy(n)
    nf_raw = CI.canonical_bytes(nf)
    nf_reference = FIX._reference(
        "cr1-runtime-nf", PROPOSAL.FUSION_PRESENTATION_PROFILE, nf_raw)
    nfr = copy.deepcopy(n)
    nfr_raw = CI.canonical_bytes(nfr)
    nfr_reference = FIX._reference(
        "cr1-runtime-nfr", PROPOSAL.BRAIDED_PRESENTATION_PROFILE, nfr_raw)

    fusion_execution = FIX._fusion_execution(nf_reference, nf_raw)
    fusion_receipt_reference = CONTRACT.document_reference(
        fusion_execution.receipt)
    braided_execution = FIX._braided_execution(
        fusion_execution, nfr_reference, nfr_raw)
    fusion_batch = FIX._batch(
        "fusion", [n_reference], [n_raw], nf_reference, nf_raw, nf)
    braiding_batch = FIX._batch(
        "braiding", [nf_reference, fusion_receipt_reference],
        [nf_raw, fusion_execution.artifact_bytes(
            fusion_execution.receipt["receipt_id"])],
        nfr_reference, nfr_raw, nfr)

    def forbidden_algebra(*_args, **_kwargs):
        raise AssertionError("runtime-bound CR-1 invoked category algebra")

    original_primary = OBJECT.execute_closed_presentation
    try:
        OBJECT.execute_closed_presentation = forbidden_algebra
        closed = BOUND.close_scalar_category_receipt_chain(
            fusion_batch, fusion_execution, braiding_batch,
            braided_execution)
    finally:
        OBJECT.execute_closed_presentation = original_primary
    assert closed.fusion_receipt_raw == fusion_execution.artifact_bytes(
        fusion_execution.receipt["receipt_id"])
    assert closed.braided_receipt_raw == braided_execution.artifact_bytes(
        braided_execution.receipt["receipt_id"])
    assert closed.root["schema"] == CR1.RUNTIME_BOUND_CHAIN_SCHEMA
    assert closed.legacy_root["schema"] == CR1.CHAIN_SCHEMA
    assert closed.root["body"]["closure_runtime_contract"][
        "artifact_schema"] == RUNTIME.SCHEMA
    assert closed.manifest["body"]["roots"] == [
        closed.assembly["assembly_id"]]
    assert closed.manifest["body"]["profile_registry"]["artifact_id"] == (
        CR1.CURRENT_SCALAR_A1_PROFILE_REGISTRY_ID)
    assert closed.category_algebra_evaluations_during_closure == 0
    assert closed.scientific_authority is False
    assert closed.state["body"]["category_algebra_recomputed"] is False
    assert [row["role"] for row in closed.state["body"]["receipts"]] == [
        "fusion_parent", "braided_child"] or [
            row["role"] for row in closed.state["body"]["receipts"]] == [
                "braided_child", "fusion_parent"]
    assert len(closed.state["body"]["dependency_edges"]) == 1
    assert closed.assembly["body"]["receipt_count"] == 2
    assert closed.assembly["body"]["dependency_edge_count"] == 1
    assert closed.assembly["body"]["single_guarded_writer_invoked"] is False
    fresh = closed.fresh_resolve()
    assert fresh.root_ids == (closed.assembly["assembly_id"],)

    symmetry_batch = PROPOSAL.propose_a1_symmetry_category(
        1, source_mode="synthetic_regression")
    symmetry_reference, symmetry_raw = symmetry_batch.proposal(
        symmetry_batch.proposal_ids[0])
    symmetry_execution = FIX._symmetry_execution(
        symmetry_reference, symmetry_raw)
    symmetry_receipt_raw = symmetry_execution.artifact_bytes(
        symmetry_execution.receipt["receipt_id"])
    original_constructor = PROPOSAL.A1.generate_primary
    try:
        PROPOSAL.A1.generate_primary = forbidden_algebra
        closed_symmetry = BOUND.close_a1_symmetry_receipt(
            symmetry_batch, symmetry_execution)
    finally:
        PROPOSAL.A1.generate_primary = original_constructor
    assert closed_symmetry.receipt_raw == symmetry_receipt_raw
    assert closed_symmetry.root["schema"] == (
        CR1.RUNTIME_BOUND_SYMMETRY_SCHEMA)
    assert closed_symmetry.legacy_root["schema"] == CR1.SYMMETRY_ROOT_SCHEMA
    assert closed_symmetry.category_algebra_evaluations_during_closure == 0
    assert closed_symmetry.scientific_authority is False
    assert closed_symmetry.state["body"]["dependency_edges"] == []
    assert closed_symmetry.assembly["body"]["receipt_count"] == 1
    assert closed_symmetry.assembly["body"]["dependency_edge_count"] == 0
    assert closed_symmetry.assembly["body"][
        "single_guarded_writer_invoked"] is False
    fresh_symmetry = closed_symmetry.fresh_resolve()
    assert fresh_symmetry.root_ids == (
        closed_symmetry.assembly["assembly_id"],)

    # Reuse these already constructed immutable closures for the downstream
    # receipt-adapter controls.  Running the same expensive RuntimeContract
    # source-profile construction in a second process would add no distinct
    # scientific proposition.
    SUCCESSOR_ADAPTER_TEST.run_adapter_controls(
        closed, closed_symmetry, scalar_resolved=fresh,
        symmetry_resolved=fresh_symmetry)

    fresh_process = BOUND.replay_closures_in_fresh_process(
        closed, closed_symmetry)
    assert fresh_process["body"]["fresh_process"] is True
    assert fresh_process["body"]["independent_implementation"] is False
    assert fresh_process["body"]["independent_evidence"] is False
    assert fresh_process["body"]["category_algebra_evaluations"] == 0
    assert {case["route"] for case in fresh_process["body"]["cases"]} == {
        "scalar_category", "a1_symmetry"}

    request, _request_raw = FRESH.build_request([
        FRESH.case_from_resolved("scalar_category", closed._resolved),
        FRESH.case_from_resolved("a1_symmetry", closed_symmetry._resolved),
    ])
    changed = copy.deepcopy(request)
    changed["body"]["cases"][0]["assignments"].pop()
    changed["request_id"] = FRESH._request_id(changed["body"])
    rejects(lambda: FRESH.validate_request(changed), "missing assignment")
    changed = copy.deepcopy(fresh_process)
    changed["body"]["independent_implementation"] = True
    changed["replay_id"] = FRESH._replay_id(changed["body"])
    rejects(
        lambda: FRESH.validate_replay_receipt(changed),
        "independent implementation overclaim")
    changed = copy.deepcopy(fresh_process)
    changed["body"]["cases"][0]["snapshots"][0]["raw_base64"] = "eA=="
    changed["replay_id"] = FRESH._replay_id(changed["body"])
    rejects(
        lambda: FRESH.validate_replay_receipt(changed),
        "changed projected bytes")

    with tempfile.TemporaryDirectory() as temporary:
        archive_directory = os.path.join(temporary, "archive")
        quarantine_directory = os.path.join(temporary, "quarantine")
        archive_session = CR1_ARCHIVE.open_cr1_archive_session()
        assert archive_session.scientific_authority is False
        assert archive_session.product_writer_authority is False
        with FRESH._fatal_category_algebra_controls():
            category_archive = archive_session.archive(
                closed._resolved, archive_directory, quarantine_directory)
            symmetry_archive = archive_session.archive(
                closed_symmetry._resolved, archive_directory,
                quarantine_directory)
            loaded_category = archive_session.load(
                archive_directory, closed.manifest["manifest_id"])
            loaded_symmetry = archive_session.load(
                archive_directory, closed_symmetry.manifest["manifest_id"])
            repeated = archive_session.archive(
                closed._resolved, archive_directory, quarantine_directory)
        assert category_archive["root_publication"] == "PUBLISHED"
        assert symmetry_archive["root_publication"] == "PUBLISHED"
        assert repeated["root_publication"] == "IDEMPOTENT"
        assert repeated["objects_idempotent"] == repeated["artifact_count"]
        assert category_archive["category_algebra_recomputed"] is False
        assert symmetry_archive["product_writer_authority"] is False
        assert loaded_category.root_ids == (
            closed.assembly["assembly_id"],)
        assert loaded_symmetry.root_ids == (
            closed_symmetry.assembly["assembly_id"],)
        assert loaded_category.artifact_bytes(
            fusion_execution.receipt["receipt_id"]) == (
                closed.fusion_receipt_raw)
        assert loaded_category.artifact_bytes(
            braided_execution.receipt["receipt_id"]) == (
                closed.braided_receipt_raw)
        assert loaded_symmetry.artifact_bytes(
            symmetry_execution.receipt["receipt_id"]) == (
                closed_symmetry.receipt_raw)

        julia = os.environ.get("JULIA_BIN", "").strip()
        julia_project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
        if not julia or not julia_project:
            raise AssertionError(
                "current CR-1 independent replay requires JULIA_BIN and "
                "JULIA_VERIFY_PROJECT")
        driver = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "jl",
            "current_cr1_archive_independent_replay.jl")
        completed = subprocess.run([
            julia, "--project=" + julia_project,
            "--startup-file=no", "--history-file=no",
            "--compiled-modules=no", "--pkgimages=no", driver,
            archive_directory, closed.manifest["manifest_id"],
            closed_symmetry.manifest["manifest_id"],
        ], check=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True)
        if completed.returncode != 0:
            raise AssertionError(
                "independent Julia current CR-1 archive replay failed: " +
                completed.stderr)
        independent = CI.loads_exact_json(completed.stdout.strip())
        assert independent["archive_count"] == 2
        assert {
            row["manifest_id"] for row in independent["archives"]
        } == {
            closed.manifest["manifest_id"],
            closed_symmetry.manifest["manifest_id"],
        }
        assert all(
            row["profile_registry_id"] ==
            CR1.CURRENT_SCALAR_A1_PROFILE_REGISTRY_ID
            for row in independent["archives"])
        assert all(row["artifact_count"] > 0
                   for row in independent["archives"])
        assert all(row["root_count"] == 1
                   for row in independent["archives"])
        assert all(independent[field] is False for field in (
            "category_algebra_recomputed", "scientific_authority",
            "release_authority", "admission_authority", "writer_authority",
            "product_authority"))

    print(
        "solver_verifier_cr1_runtime_adapter_test: one flat-current "
        "profile component, exact RuntimeContract/source closure, unchanged "
        "scalar and A1 receipts, receipt-only state/assembly, same-process "
        "resolution plus fresh-process no-cache replay, root-last durable "
        "archive/idempotent reload, zero category algebra, explicit "
        "independent Julia replay of both physical current archives, "
        "no-independent-evidence semantics, and no-scientific/product-writer "
        "authority passed")


if __name__ == "__main__":
    main()
