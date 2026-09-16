"""Rank-one parent-dependent R-family C8 integration and authority controls."""

from autotqft.completion import contract as COMPLETION
import copy
import os
import pickle
import tempfile
from unittest.mock import patch

from autotqft.evidence import exact_json as CI
from autotqft.identity import scalar_quotient as QUOTIENT
from closed_artifact_closure_test import archive_quotient_fixture
import closed_artifact_closure as CLOSURE
from autotqft.verification import local_batch as CHILD
from autotqft.verification import receipt as RECEIPT
from autotqft.evidence import reference as REFERENCE
from solver_verifier_contract_test import changed_kernel_evidence
from autotqft.verification import closed_object as OBJECT
import solver_verifier_proposal_adapters as ADAPTER
from autotqft.verification.scalar_coverage import BRAIDING as COVERAGE
import solver_verifier_solution_domain as DOMAIN


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("scalar braiding C8 accepted " + label)


def _remint(candidate, mutation):
    body = copy.deepcopy(candidate["body"])
    mutation(body)
    return {
        "schema": COVERAGE.CANDIDATE_SCHEMA,
        "canonicalizer": COVERAGE.CANDIDATE_CANONICALIZER,
        "digest_algorithm": COVERAGE.CANDIDATE_DIGEST_ALGORITHM,
        "candidate_id": COVERAGE._candidate_id(body),
        "body": body,
    }


def main():
    if not (os.environ.get("JULIA_BIN") and os.environ.get(
            "JULIA_VERIFY_PROJECT")):
        print(
            "solver_verifier_scalar_braiding_coverage_test: runtime "
            "unavailable; no scientific verdict")
        return
    parent_document = {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "R1_SCALAR_BRAIDING_C8",
        "cat": "fusion-parent",
        "labels": ["1"],
        "unit": "1",
        "N": [["1", "1", "1", 1]],
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }
    child_document = copy.deepcopy(parent_document)
    child_document["cat"] = "unique-trivial-braided-child"
    parent_raw = CI.canonical_bytes(parent_document)
    child_raw = CI.canonical_bytes(child_document)
    parent_reference = REFERENCE.build(
        "scalar-braiding-c8-rank-one-f-parent",
        "complete-exact-nf-presentation@v1", parent_raw)
    child_reference = REFERENCE.build(
        "scalar-braiding-c8-rank-one-r-child",
        "complete-exact-nfr-presentation@v1", child_raw)

    parent_execution = OBJECT.execute_closed_presentation(
        parent_reference, parent_raw, "fusion_category")
    parent_receipt = parent_execution.receipt
    assert parent_receipt["body"]["outcome"] == "PROVED"
    child_execution = CHILD.execute_braided_child_presentation(
        parent_execution, child_reference, child_raw)
    child_receipt = child_execution.receipt
    assert child_receipt["body"]["outcome"] == "PROVED"
    assert child_receipt["body"]["parent_receipt_ids"] == [
        parent_receipt["receipt_id"]]

    parent_receipt_reference = RECEIPT.document_reference(parent_receipt, primary_only=False)
    request = COMPLETION.build_request(
        query_kind="enumerate_declared_finite_solution_domain",
        target_profile="braided-fusion-category-validity@v1",
        presentation_profile="complete-exact-nfr-presentation@v1",
        input_artifacts=[parent_reference, parent_receipt_reference],
        exact_coordinate_domain=parent_reference,
        solver_route_profile="exact-scalar-hexagon-enumeration@v1",
        equivalence_profile="joint-fr-equivalence@v1",
        source_mode="synthetic_regression")
    hexagon_coverage = {
        "dim": 0,
        "vdim": 1,
        "extracted": 1,
        "certified": True,
        "trust": "theorem",
        "method": "trivial (no R-keys)",
    }
    candidate = COVERAGE.build_candidate(
        request, parent_reference, parent_receipt, [child_reference],
        hexagon_coverage, {})
    candidate_raw = CI.canonical_bytes(candidate)
    bundle = COMPLETION.build_bundle(
        request=request,
        execution_outcome="COMPLETED",
        proposals=[{
            "proposal_artifact": child_reference,
            "origin_ids": ["rank-one-hexagon-solver/1"],
            "coordinate_closure": "solver_asserted_complete_unverified",
            "verification_state": "NOT_YET_VERIFIED",
            "source_mode": "synthetic_regression",
        }],
        certificate_candidates=[{
            "certificate_kind": "solution_family_coverage",
            "artifact": COVERAGE.candidate_reference(candidate),
            "scientific_authority": False,
        }],
        resume_frontiers=[],
        raw_engine_candidates_seen=1,
        complete_presentations_materialized=1,
        all_raw_candidate_dispositions_accounted=True)
    family = DOMAIN.build_frozen_parent_family(
        "braided-fusion-category-validity@v1", [{
            "subject_reference": child_reference,
            "subject_bytes": child_raw,
            "receipt": child_receipt,
        }])
    child_receipt_raw = child_execution.artifact_bytes(
        child_receipt["receipt_id"])
    resolved_family = DOMAIN.resolve_frozen_parent_family(
        family,
        subject_bytes_by_id={child_reference["artifact_id"]: child_raw},
        receipt_bytes_by_id={
            child_receipt["receipt_id"]: child_receipt_raw})
    c8_input = DOMAIN.build_solution_domain_family_input(
        request, bundle, resolved_family,
        coverage_candidate_bytes=candidate_raw,
        disposition_receipts_by_proposal_id={
            child_reference["artifact_id"]: child_receipt,
        })
    parent_receipt_raw = parent_execution.artifact_bytes(
        parent_receipt["receipt_id"])
    resolved_input = DOMAIN.resolve_solution_domain_family_input(
        c8_input,
        request_bytes=CI.canonical_bytes(request),
        bundle_bytes=CI.canonical_bytes(bundle),
        resolved_positive_family=resolved_family,
        coverage_candidate_bytes=candidate_raw,
        proposal_bytes_by_id={child_reference["artifact_id"]: child_raw},
        receipt_bytes_by_id={
            child_receipt["receipt_id"]: child_receipt_raw},
        request_domain_bytes_by_id={
            parent_reference["artifact_id"]: parent_raw,
            parent_receipt["receipt_id"]: parent_receipt_raw,
        })
    execution = COVERAGE.execute_family_coverage(
        resolved_input, witness_bytes_by_logical_name={})
    # A new candidate identity does not repair a changed scientific route.
    # Exercise the real resolved-input boundary, not a mock validated token.
    changed = _remint(candidate, lambda body: body.update(
        solver_route_profile="another-exact-hexagon-route@v1"))
    changed_raw = CI.canonical_bytes(changed)
    changed_bundle = COMPLETION.build_bundle(
        request=request, execution_outcome="COMPLETED",
        proposals=bundle["body"]["proposals"], certificate_candidates=[{
            "certificate_kind": "solution_family_coverage",
            "artifact": COVERAGE.candidate_reference(changed), "scientific_authority": False}],
        resume_frontiers=[], raw_engine_candidates_seen=1,
        complete_presentations_materialized=1, all_raw_candidate_dispositions_accounted=True)
    changed_input = DOMAIN.build_solution_domain_family_input(
        request, changed_bundle, resolved_family, coverage_candidate_bytes=changed_raw,
        disposition_receipts_by_proposal_id={child_reference["artifact_id"]: child_receipt})
    changed_resolved = DOMAIN.resolve_solution_domain_family_input(
        changed_input, request_bytes=CI.canonical_bytes(request),
        bundle_bytes=CI.canonical_bytes(changed_bundle), resolved_positive_family=resolved_family,
        coverage_candidate_bytes=changed_raw,
        proposal_bytes_by_id={child_reference["artifact_id"]: child_raw},
        receipt_bytes_by_id={child_receipt["receipt_id"]: child_receipt_raw},
        request_domain_bytes_by_id={parent_reference["artifact_id"]: parent_raw,
                                    parent_receipt["receipt_id"]: parent_receipt_raw})
    with patch.object(COVERAGE, "_execute_coverage", side_effect=AssertionError(
            "changed route reached the expensive exact replay")):
        rejects(lambda: COVERAGE.execute_family_coverage(
            changed_resolved, witness_bytes_by_logical_name={}), "changed R solver route")
    receipt = execution.receipt
    RECEIPT.validate_scoped(receipt)
    body = receipt["body"]
    assert body["outcome"] == "PROVED"
    assert body["verification_scope"] == "declared_solution_family"
    assert body["parent_receipt_ids"] == sorted([
        parent_receipt["receipt_id"], child_receipt["receipt_id"]])
    assert [row["cost_class"] for row in body["predicate_plan"]] == [
        "C0_contract_bytes", "C8_set_claims"]
    kernel_ids = [
        artifact_id for artifact_id in execution.artifact_ids
        if artifact_id.startswith(
            "scalar-braiding-coverage-kernel-sha256-")]
    assert len(kernel_ids) == 1
    kernel = CI.loads_exact_json(
        execution.artifact_bytes(kernel_ids[0]).decode("utf-8"))
    assert kernel["coverage_route"] == "trivial"
    assert kernel["solution_family_coverage_replayed"] is True
    assert kernel["fusion_validity_recomputed"] is False
    assert kernel["braided_child_validity_recomputed"] is False
    assert kernel["exact_equivalence_computed"] is False
    assert kernel["global_quotient_computed"] is False

    coverage_groups = [{
        "resolved_input": resolved_input,
        "coverage_execution": execution,
    }]
    for mutation in (
            lambda value: value.update(outcome="UNRESOLVED"),
            lambda value: value.update(coverage_route="UNKNOWN"),
            lambda value: value.update(solution_family_coverage_replayed=False)):
        changed = changed_kernel_evidence(execution, COVERAGE.KERNEL_SCHEMA, mutation)
        rejects(lambda: QUOTIENT._validate_braiding_coverage_group({
            "resolved_input": resolved_input, "coverage_execution": changed}, 1),
            "a reminted positive R-family receipt with a contradictory kernel")
    proposed_quotient = (
        ADAPTER.propose_scalar_braiding_quotient_candidate(
            resolved_family, coverage_groups))
    with tempfile.TemporaryDirectory(
            prefix="autotqft-rank-one-fr-quotient-candidate-") as temporary:
        registry, manifest_id, reference = archive_quotient_fixture(
            proposed_quotient, temporary, kind="braiding")
        loaded = CLOSURE.load_archive(temporary, manifest_id, registry)
        assert set(loaded.root_ids) == {reference["artifact_id"]}
        quotient_candidate = QUOTIENT.loads_candidate("braiding",
            loaded.artifact_bytes(reference["artifact_id"]))
        assert quotient_candidate["body"]["exact_equivalence_authority"] is False
        object_directory = os.path.join(temporary, "objects")
        object_path = os.path.join(
            object_directory,
            sorted(
                name for name in os.listdir(object_directory)
                if not name.startswith("."))[0])
        with open(object_path, "r+b") as handle:
            first = handle.read(1)
            handle.seek(0)
            handle.write(b"X" if first != b"X" else b"Y")
            handle.flush()
            os.fsync(handle.fileno())
        rejects(
            lambda: CLOSURE.load_archive(temporary, manifest_id, registry),
            "a corrupt joint-quotient candidate archive")
    assert quotient_candidate == proposed_quotient
    assert quotient_candidate["body"]["quotient_claim"] == {
        "route": "trivial",
        "gauge_classes": [[1]],
        "orbits": [[1]],
        "automorphisms": [["1"]],
        "membership_witnesses": [{
            "source_class": 1,
            "source": 1,
            "automorphism": 1,
            "target_class": 1,
            "target": 1,
        }],
    }
    quotient_execution = QUOTIENT.execute_scalar_braiding_global_quotient(
        resolved_family, coverage_groups, quotient_candidate)
    quotient_receipt = quotient_execution.receipt
    RECEIPT.validate_scoped(quotient_receipt)
    assert quotient_receipt["body"]["outcome"] == "PROVED"
    assert [
        row["cost_class"]
        for row in quotient_receipt["body"]["predicate_plan"]
    ] == [
        "C0_contract_bytes", "C7_identity_equivalence", "C8_set_claims"]
    quotient_kernel_ids = [
        artifact_id for artifact_id in quotient_execution.artifact_ids
        if artifact_id.startswith(
            "scalar-braiding-global-quotient-kernel-sha256-")]
    assert len(quotient_kernel_ids) == 1
    quotient_kernel = CI.loads_exact_json(
        quotient_execution.artifact_bytes(
            quotient_kernel_ids[0]).decode("utf-8"))
    assert quotient_kernel["global_quotient_replayed"] is True
    assert quotient_kernel["fusion_validity_recomputed"] is False
    assert quotient_kernel["braided_child_validity_recomputed"] is False
    assert quotient_kernel["per_parent_coverage_recomputed"] is False
    assert quotient_kernel["pairwise_object_verification_invoked"] is False
    assert quotient_kernel["category_identity_computed"] is False

    fusion_family = DOMAIN.build_frozen_parent_family(
        "fusion-category-validity@v1", [{
            "subject_reference": parent_reference,
            "subject_bytes": parent_raw,
            "receipt": parent_receipt,
        }])
    resolved_fusion_family = DOMAIN.resolve_frozen_parent_family(
        fusion_family,
        subject_bytes_by_id={parent_reference["artifact_id"]: parent_raw},
        receipt_bytes_by_id={
            parent_receipt["receipt_id"]: parent_receipt_raw})
    for mutation in (
            lambda value: value.update(outcome="UNRESOLVED"),
            lambda value: value.update(global_quotient_replayed=False)):
        changed = changed_kernel_evidence(quotient_execution, QUOTIENT.KERNEL_SCHEMAS["braiding"], mutation)
        rejects(lambda: QUOTIENT.terminal_braiding_partition(
            resolved_fusion_family, coverage_groups, [], changed),
            "a reminted positive quotient receipt with a contradictory kernel")
    rejects(lambda: QUOTIENT.terminal_braiding_partition(
        resolved_fusion_family, coverage_groups, [], execution),
        "coverage evidence substituted for the global quotient")
    partition = QUOTIENT.terminal_braiding_partition(
        resolved_fusion_family, coverage_groups, [], quotient_execution)
    assert partition["scientific_verdict"] == "NONE"
    assert partition["terminal_domains"][0][
        "terminal_kind"] == "nonempty_solution_family"
    assert partition["positive_braided_family"] == (
        resolved_family.manifest_reference())
    assert partition["global_joint_quotient_receipt"] == (
        RECEIPT.document_reference(quotient_receipt, primary_only=False))
    rejects(lambda: QUOTIENT.terminal_braiding_partition(
        resolved_fusion_family, [], []), "a missing terminal R domain")
    rejects(lambda: QUOTIENT.terminal_braiding_partition(
        resolved_family, coverage_groups, [], quotient_execution),
        "a braided-child family substituted for the frozen F family")
    rejects(lambda: QUOTIENT.terminal_braiding_partition(
        resolved_fusion_family, coverage_groups, [], partition),
        "a checked partition substituted for a quotient proof")
    rejects(
        lambda: QUOTIENT.terminal_braiding_partition(
            resolved_fusion_family, coverage_groups + coverage_groups, [],
            quotient_execution),
        "two terminal R-family receipts for one F parent")
    rejects(
        lambda: QUOTIENT.terminal_braiding_partition(
            resolved_fusion_family, coverage_groups, [], None),
        "a positive R family without its global joint quotient")
    rejects(lambda: pickle.dumps(execution), "a serializable execution")
    rejects(
        lambda: pickle.dumps(quotient_execution),
        "a serializable quotient execution")
    rejects(
        lambda: COVERAGE.loads_candidate(
            candidate_raw + b"\n"),
        "noncanonical candidate bytes")
    rejects(
        lambda: COVERAGE.validate_candidate(
            _remint(
                candidate,
                lambda body: body.__setitem__(
                    "global_quotient_authority", True))),
        "joint quotient authority")
    rejects(
        lambda: COVERAGE.execute_family_coverage(
            resolved_input,
            witness_bytes_by_logical_name={"ambient.json": b"ambient"}),
        "ambient witness bytes")
    print(
        "solver_verifier_scalar_braiding_coverage_test: positive F parent, "
        "dependent trivial R child, exact request/bundle/family binding, fresh "
        "C0/C8 theorem replay, separate C7/C8 joint quotient, and no repeated "
        "fusion/child/coverage or identity authority, plus complete "
        "terminal-domain accounting without another receipt passed")


if __name__ == "__main__":
    main()
