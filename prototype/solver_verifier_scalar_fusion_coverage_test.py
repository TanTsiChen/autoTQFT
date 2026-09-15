"""Real rank-one C0/C8 receipt and adversarial authority controls."""

from autotqft.completion import contract as COMPLETION
import copy
import os
import pickle
import subprocess
import tempfile

from autotqft.evidence import exact_json as CI
from closed_artifact_archive_test import archive_quotient_fixture
from autotqft.verification.receipt import ReceiptEvidence
import solver_verifier_contract as CONTRACT
from autotqft.verification import receipt as RECEIPT
from solver_verifier_contract_test import changed_kernel_evidence
import solver_verifier_frozen_family as FAMILY
from autotqft.verification import closed_object as OBJECT
import solver_verifier_proposal_adapters as ADAPTER
import solver_verifier_scalar_fusion_coverage as COVERAGE
import solver_verifier_scalar_fusion_quotient as QUOTIENT
import solver_verifier_solution_domain as DOMAIN


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("scalar fusion C8 accepted " + label)


def _remint_candidate(candidate, mutation):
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
            "solver_verifier_scalar_fusion_coverage_test: runtime "
            "unavailable; no scientific verdict")
        return
    # A shared process entry must never infer or fall back to another science
    # profile, including when no valid mathematical inputs were supplied.
    driver = os.path.join(
        os.path.dirname(__file__), "jl", "scientific_scalar_coverage_driver.jl")
    invalid_profile = subprocess.run(
        [os.environ["JULIA_BIN"], "--startup-file=no", "--history-file=no",
         driver, "joint", *["unused"] * 6],
        capture_output=True, check=False)
    assert invalid_profile.returncode != 0
    assert b"usage: scientific_scalar_coverage_driver.jl" in invalid_profile.stderr
    presentation_profile = "complete-exact-scalar-presentation@v1"
    rank_one = {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "R1_SV_C8",
        "cat": "1",
        "labels": ["1"],
        "unit": "1",
        "N": [["1", "1", "1", 1]],
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }
    subject_raw = CI.canonical_bytes(rank_one)
    subject = CONTRACT.artifact_reference(
        "scalar-c8-rank-one", presentation_profile, subject_raw)
    request = COMPLETION.build_request(
        query_kind="enumerate_declared_finite_solution_domain",
        target_profile="fusion-category-validity@v1",
        presentation_profile=presentation_profile,
        input_artifacts=[subject],
        exact_coordinate_domain=subject,
        solver_route_profile="exact-scalar-pentagon-enumeration@v1",
        equivalence_profile="fusion-equivalence@v1",
        source_mode="synthetic_regression")
    coverage_claim = {
        "scope": "all_nondegenerate_gauge_orbits",
        "certified": True,
        "route": "trivial",
        "reason": "the unique rank-one associator is the complete exact locus",
    }
    candidate = COVERAGE.build_scalar_fusion_coverage_candidate(
        request, [subject], coverage_claim, {})
    candidate_raw = CI.canonical_bytes(candidate)
    candidate_ref = COVERAGE.candidate_reference(candidate)
    bundle = COMPLETION.build_bundle(
        request=request,
        execution_outcome="COMPLETED",
        proposals=[{
            "proposal_artifact": subject,
            "origin_ids": ["rank-one-solver/1"],
            "coordinate_closure": "solver_asserted_complete_unverified",
            "verification_state": "NOT_YET_VERIFIED",
            "source_mode": "synthetic_regression",
        }],
        certificate_candidates=[{
            "certificate_kind": "solution_family_coverage",
            "artifact": candidate_ref,
            "scientific_authority": False,
        }],
        resume_frontiers=[],
        raw_engine_candidates_seen=1,
        complete_presentations_materialized=1,
        all_raw_candidate_dispositions_accounted=True)

    object_execution = OBJECT.execute_closed_presentation(
        subject, subject_raw, "fusion_category")
    object_receipt = object_execution.receipt
    assert object_receipt["body"]["outcome"] == "PROVED"
    family = FAMILY.build_frozen_parent_family(
        "fusion-category-validity@v1", [{
            "subject_reference": subject,
            "subject_bytes": subject_raw,
            "receipt": object_receipt,
        }])
    resolved_family = FAMILY.resolve_frozen_parent_family(
        family,
        subject_bytes_by_id={subject["artifact_id"]: subject_raw},
        receipt_bytes_by_id={
            object_receipt["receipt_id"]:
                CI.canonical_bytes(object_receipt),
        })
    c8_input = DOMAIN.build_solution_domain_family_input(
        request, bundle, resolved_family,
        coverage_candidate_bytes=candidate_raw,
        disposition_receipts_by_proposal_id={
            subject["artifact_id"]: object_receipt,
        })
    resolved_input = DOMAIN.resolve_solution_domain_family_input(
        c8_input,
        request_bytes=CI.canonical_bytes(request),
        bundle_bytes=CI.canonical_bytes(bundle),
        resolved_positive_family=resolved_family,
        coverage_candidate_bytes=candidate_raw,
        proposal_bytes_by_id={subject["artifact_id"]: subject_raw},
        receipt_bytes_by_id={
            object_receipt["receipt_id"]:
                CI.canonical_bytes(object_receipt),
        },
        request_domain_bytes_by_id={
            subject["artifact_id"]: subject_raw,
        })
    execution = (
        COVERAGE.execute_scalar_fusion_solution_family_coverage(
            resolved_input, witness_bytes_by_logical_name={}))
    receipt = execution.receipt
    CONTRACT.validate_verification_receipt(receipt)
    body = receipt["body"]
    assert body["outcome"] == "PROVED"
    assert body["verification_scope"] == "declared_solution_family"
    assert body["verifier_role"] == "set_certificate_exact_replay"
    assert body["parent_receipt_ids"] == [object_receipt["receipt_id"]]
    assert [row["cost_class"] for row in body["predicate_plan"]] == [
        "C0_contract_bytes", "C8_set_claims"]
    assert body["fresh_process"] is True
    assert body["solver_invoked"] is False
    assert body["search_authority"] is False
    assert body["admission_authority"] is False
    assert body["writer_authority"] is False
    assert body["product_authority"] is False
    kernel_reference = body["execution_trace"][-1][
        "evidence_artifacts"][0]
    kernel = CI.loads_exact_json(
        execution.artifact_bytes(
            kernel_reference["artifact_id"]).decode("utf-8"))
    assert kernel["outcome"] == "PROVED"
    assert kernel["coverage_route"] == "trivial"
    assert kernel["object_validity_recomputed"] is False
    assert kernel["solution_family_coverage_replayed"] is True
    assert kernel["exact_equivalence_computed"] is False
    assert kernel["global_quotient_computed"] is False
    assert kernel["category_identity_computed"] is False
    rejects(lambda: pickle.dumps(execution), "a serializable execution")
    rejects(lambda: copy.copy(execution), "a copyable execution")
    for mutation in (
            lambda value: value.update(outcome="UNRESOLVED"),
            lambda value: value.update(coverage_route="UNKNOWN"),
            lambda value: value.update(solution_family_coverage_replayed=False)):
        changed = changed_kernel_evidence(execution, COVERAGE.KERNEL_SCHEMA, mutation)
        rejects(lambda: QUOTIENT._validate_coverage_dependency(resolved_input, changed),
            "hash-consistent coverage evidence contradicting its kernel")
    primary_evidence = ReceiptEvidence(object_receipt,
        ((key, object_execution.artifact_bytes(key)) for key in object_execution.artifact_ids))
    rejects(lambda: QUOTIENT._validate_coverage_dependency(resolved_input, primary_evidence),
        "primary object evidence substituted for family coverage")

    proposed_quotient = (
        ADAPTER.propose_scalar_fusion_quotient_candidate(
            resolved_input, execution))
    with tempfile.TemporaryDirectory(
            prefix="autotqft-rank-one-f-quotient-candidate-") as temporary:
        archive, manifest_id, reference = archive_quotient_fixture(
            proposed_quotient, temporary, owner=QUOTIENT, kind="fusion")
        assert archive.scientific_authority is False
        loaded = archive.load(temporary, manifest_id)
        assert set(loaded.root_ids) == {reference["artifact_id"]}
        quotient_candidate = QUOTIENT.loads_exact_scalar_fusion_quotient_candidate(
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
            lambda: archive.load(temporary, manifest_id),
            "a corrupt fusion-quotient candidate archive")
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
    quotient_execution = QUOTIENT.execute_scalar_fusion_global_quotient(
        resolved_input, execution, quotient_candidate)
    quotient_receipt = quotient_execution.receipt
    assert quotient_receipt["body"]["outcome"] == "PROVED"
    assert [
        row["cost_class"]
        for row in quotient_receipt["body"]["predicate_plan"]
    ] == [
        "C0_contract_bytes", "C7_identity_equivalence", "C8_set_claims"]
    quotient_kernel_ids = [
        artifact_id for artifact_id in quotient_execution.artifact_ids
        if artifact_id.startswith(
            "scalar-fusion-global-quotient-kernel-sha256-")]
    assert len(quotient_kernel_ids) == 1
    quotient_kernel = CI.loads_exact_json(
        quotient_execution.artifact_bytes(
            quotient_kernel_ids[0]).decode("utf-8"))
    assert quotient_kernel["checks"][
        "route_matches_exact_coordinate_universe"] is True
    assert quotient_kernel["global_quotient_replayed"] is True
    assert quotient_kernel["solution_family_coverage_recomputed"] is False
    assert quotient_kernel["category_identity_computed"] is False

    rejects(
        lambda: COVERAGE.loads_exact_scalar_fusion_coverage_candidate(
            candidate_raw + b"\n"),
        "noncanonical candidate bytes")
    rejects(
        lambda: COVERAGE.validate_scalar_fusion_coverage_candidate(
            _remint_candidate(
                candidate,
                lambda body: body.__setitem__(
                    "global_quotient_authority", True))),
        "global quotient authority")
    rejects(
        lambda: COVERAGE.validate_scalar_fusion_coverage_candidate(
            _remint_candidate(
                candidate,
                lambda body: body.__setitem__(
                    "coverage_route",
                    "full_ideal_child_chart_atlas"))),
        "a route/certificate mismatch")
    rejects(
        lambda: COVERAGE.execute_scalar_fusion_solution_family_coverage(
            resolved_input,
            witness_bytes_by_logical_name={"ambient.json": b"ambient"}),
        "ambient witness bytes")

    # Generic declared-domain accounting may legitimately retain terminal
    # refutations for other profiles.  This scalar-F coverage profile is
    # stronger: every counted nondegenerate Pentagon point must be a proved
    # fusion-category presentation and a negative member must block C8.
    negative_document = copy.deepcopy(rank_one)
    negative_document["cat"] = "malformed-c8-control"
    negative_document["unrecognised"] = ["malformed-token"]
    negative_raw = CI.canonical_bytes(negative_document)
    negative_subject = CONTRACT.artifact_reference(
        "scalar-c8-rank-one-negative", presentation_profile, negative_raw)
    object_body = object_receipt["body"]
    negative_receipt = RECEIPT.build_primary(
        subject=negative_subject,
        proposition_profile=object_body["proposition_profile"],
        verification_route_profile=object_body["verification_route_profile"],
        runtime_contract=object_body["runtime_contract"],
        implementation=object_body["implementation"],
        component_closure=object_body["component_closure"],
        predicate_plan=object_body["predicate_plan"],
        execution_trace=[{
            "predicate_id": object_body["predicate_plan"][0]["predicate_id"],
            "outcome": "DISPROVED",
            "evidence_artifacts": [negative_subject],
        }],
        outcome="DISPROVED")
    mixed_candidate = COVERAGE.build_scalar_fusion_coverage_candidate(
        request, [subject, negative_subject], coverage_claim, {})
    mixed_candidate_raw = CI.canonical_bytes(mixed_candidate)
    mixed_proposals = [{
        "proposal_artifact": reference,
        "origin_ids": ["rank-one-solver/" + str(index)],
        "coordinate_closure": "solver_asserted_complete_unverified",
        "verification_state": "NOT_YET_VERIFIED",
        "source_mode": "synthetic_regression",
    } for index, reference in enumerate(
        [subject, negative_subject], 1)]
    mixed_proposals.sort(
        key=lambda row: row["proposal_artifact"]["artifact_id"])
    mixed_bundle = COMPLETION.build_bundle(
        request=request,
        execution_outcome="COMPLETED",
        proposals=mixed_proposals,
        certificate_candidates=[{
            "certificate_kind": "solution_family_coverage",
            "artifact": COVERAGE.candidate_reference(mixed_candidate),
            "scientific_authority": False,
        }],
        resume_frontiers=[],
        raw_engine_candidates_seen=2,
        complete_presentations_materialized=2,
        all_raw_candidate_dispositions_accounted=True)
    mixed_receipts = {
        subject["artifact_id"]: object_receipt,
        negative_subject["artifact_id"]: negative_receipt,
    }
    mixed_input = DOMAIN.build_solution_domain_family_input(
        request, mixed_bundle, resolved_family,
        coverage_candidate_bytes=mixed_candidate_raw,
        disposition_receipts_by_proposal_id=mixed_receipts)
    mixed_receipt_bytes = {
        receipt_document["receipt_id"]: CI.canonical_bytes(receipt_document)
        for receipt_document in mixed_receipts.values()
    }
    mixed_resolved = DOMAIN.resolve_solution_domain_family_input(
        mixed_input,
        request_bytes=CI.canonical_bytes(request),
        bundle_bytes=CI.canonical_bytes(mixed_bundle),
        resolved_positive_family=resolved_family,
        coverage_candidate_bytes=mixed_candidate_raw,
        proposal_bytes_by_id={
            subject["artifact_id"]: subject_raw,
            negative_subject["artifact_id"]: negative_raw,
        },
        receipt_bytes_by_id=mixed_receipt_bytes,
        request_domain_bytes_by_id={subject["artifact_id"]: subject_raw})
    assert mixed_resolved.c8_replay_readiness == DOMAIN.READY
    rejects(
        lambda: COVERAGE.execute_scalar_fusion_solution_family_coverage(
            mixed_resolved, witness_bytes_by_logical_name={}),
        "a non-positive algebraic member in scalar-F family coverage")
    print(
        "solver_verifier_scalar_fusion_coverage_test: real rank-one "
        "object receipt, exact request/domain/bundle/family binding, fresh "
        "C0/C8 coverage replay, separate trivial C7/C8 global quotient, and "
        "no identity/writer authority passed")


if __name__ == "__main__":
    main()
