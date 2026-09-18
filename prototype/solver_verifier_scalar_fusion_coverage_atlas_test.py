"""Nontrivial scalar-F C8 and global-quotient integration on Vec(Z2)."""

from autotqft.completion import contract as COMPLETION
import copy
import os
import subprocess
import tempfile
from unittest.mock import patch

from autotqft.evidence import exact_json as CI
from autotqft.identity import scalar_quotient as QUOTIENT
from autotqft.verification import receipt as RECEIPT
from autotqft.evidence import reference as REFERENCE
import solver_verifier_causal_category_attempt as ATTEMPT
from autotqft.completion import scalar as ADAPTER
from autotqft.verification.scalar_coverage import BRAIDING as R_COVERAGE
from autotqft.verification.scalar_coverage import FUSION as COVERAGE
import solver_verifier_solution_domain as DOMAIN


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def _vec_z2():
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "VEC_Z2_SV_C8_ATLAS",
        "cat": "",
        "labels": ["1", "x"],
        "unit": "1",
        "N": [
            ["1", "1", "1", 1],
            ["1", "x", "x", 1],
            ["x", "1", "x", 1],
            ["x", "x", "1", 1],
        ],
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }


def main():
    if not (os.environ.get("JULIA_BIN") and os.environ.get(
            "JULIA_VERIFY_PROJECT")):
        print(
            "solver_verifier_scalar_fusion_coverage_atlas_test: runtime "
            "unavailable; no scientific verdict")
        return
    environment = dict(os.environ)
    environment.pop("AUTOTQFT_REPLAY_DEBUG", None)
    environment.update({
        "AUTOTQFT_GLOBAL_F_COVERAGE": "1",
        "AUTOTQFT_GLOBAL_F_COMPLETENESS": "0",
        "AUTOTQFT_F_COVERAGE_ROUTE": "full_ideal_atlas",
        "AUTOTQFT_GLOBAL_BRAIDED_COMPLETENESS": "1",
        "AUTOTQFT_NOCAT_AUDIT": "0",
        "AUTOTQFT_C4_UNBOUNDED_FALLBACK": "1",
    })
    domain_raw = CI.canonical_bytes(_vec_z2())
    domain_reference = REFERENCE.build(
        "scalar-c8-vec-z2-domain",
        "complete-exact-n-presentation@v1",
        domain_raw)
    observed_launches = set()
    drivers = {
        "scientific_scalar_category_proposal_driver.jl",
        "scientific_scalar_braiding_count_candidate_driver.jl",
        "scientific_scalar_coverage_driver.jl",
    }
    start_process = subprocess.Popen

    def observe_launch(command, *args, **kwargs):
        selected = drivers.intersection(os.path.basename(value) for value in command)
        if selected:
            assert kwargs["stderr"] is None, "ordinary native progress was discarded"
            observed_launches.update(selected)
        return start_process(command, *args, **kwargs)

    with patch("subprocess.Popen", side_effect=observe_launch), tempfile.TemporaryDirectory(
            prefix="autotqft-vec-z2-c8-atlas-") as run_directory:
        # The actual current consumer owns the full archive and every sibling;
        # no legacy ring result is manufactured as a test-only intermediate.
        f_attempt = ATTEMPT.supervise_scalar_fusion(
            domain_reference, domain_raw, base_directory=run_directory,
            attempt_nonce="vec-z2-full-atlas", invocation_ordinal=1,
            environment=environment, source_mode="synthetic_regression", full_domain=True)
        with patch("subprocess.Popen", side_effect=AssertionError("reopen launched algebra")):
            f_batch = f_attempt.reopen_proposal_batch()
        request, bundle = f_batch.request, f_batch.bundle
        assert bundle["body"]["scientific_verdict"] == "NONE"
        candidates = bundle["body"]["certificate_candidates"]
        assert len(candidates) == 1
        candidate_ref = candidates[0]["artifact"]
        candidate_raw = f_batch.artifact_bytes(candidate_ref["artifact_id"])
        candidate = COVERAGE.loads_candidate(candidate_raw)
        assert candidate["body"]["coverage_route"] == "full_ideal_child_chart_atlas"
        assert candidate["body"]["scientific_verdict"] == "NONE"
        proposal_refs_in_solver_order = [
            row["proposal_artifact"] for row in candidate["body"]["proposal_bindings"]]
        assert len(proposal_refs_in_solver_order) == len(f_batch.proposal_ids) == 2
        proposal_raw_by_id = {
            reference["artifact_id"]: f_batch.artifact_bytes(reference["artifact_id"])
            for reference in proposal_refs_in_solver_order}
        f_artifacts_by_k = {
            k: (reference, proposal_raw_by_id[reference["artifact_id"]])
            for k, reference in enumerate(proposal_refs_in_solver_order, 1)}
        witness_bytes = {
            row["logical_name"]: f_batch.artifact_bytes(row["artifact"]["artifact_id"])
            for row in candidate["body"]["witness_artifacts"]}
        f_verified = {row.proposal_id: row for row in f_attempt.verify_many(
            environment=environment)}

        object_executions = {}
        object_receipts = {}
        family_members = []
        for reference in proposal_refs_in_solver_order:
            artifact_id = reference["artifact_id"]
            raw = proposal_raw_by_id[artifact_id]
            execution = f_verified[artifact_id].execution
            receipt = execution.receipt
            assert receipt["body"]["outcome"] == "PROVED"
            object_executions[artifact_id] = execution
            object_receipts[artifact_id] = receipt
            family_members.append({
                "subject_reference": reference,
                "subject_bytes": raw,
                "receipt": receipt,
            })
        family = DOMAIN.build_frozen_parent_family(
            "fusion-category-validity@v1", family_members)
        resolved_family = DOMAIN.resolve_frozen_parent_family(
            family,
            subject_bytes_by_id=proposal_raw_by_id,
            receipt_bytes_by_id={
                receipt["receipt_id"]: CI.canonical_bytes(receipt)
                for receipt in object_receipts.values()
            })
        c8_input = DOMAIN.build_solution_domain_family_input(
            request, bundle, resolved_family,
            coverage_candidate_bytes=candidate_raw,
            disposition_receipts_by_proposal_id=object_receipts)
        receipt_bytes = {
            receipt["receipt_id"]: CI.canonical_bytes(receipt)
            for receipt in object_receipts.values()
        }
        resolved_input = DOMAIN.resolve_solution_domain_family_input(
            c8_input,
            request_bytes=CI.canonical_bytes(request),
            bundle_bytes=CI.canonical_bytes(bundle),
            resolved_positive_family=resolved_family,
            coverage_candidate_bytes=candidate_raw,
            proposal_bytes_by_id=proposal_raw_by_id,
            receipt_bytes_by_id=receipt_bytes,
            request_domain_bytes_by_id={
                domain_reference["artifact_id"]: domain_raw,
            })
        execution = (
            COVERAGE.execute_family_coverage(
                resolved_input,
                witness_bytes_by_logical_name=witness_bytes,
                environment=environment))
        receipt = execution.receipt
        RECEIPT.validate_scoped(receipt)
        kernel_ids = [
            artifact_id for artifact_id in execution.artifact_ids
            if artifact_id.startswith("scalar-fusion-coverage-kernel-sha256-")]
        assert len(kernel_ids) == 1
        kernel = CI.loads_exact_json(
            execution.artifact_bytes(kernel_ids[0]).decode("utf-8"))
        if receipt["body"]["outcome"] != "PROVED":
            raise AssertionError(
                "Vec(Z2) C8 replay did not prove coverage: " +
                CI.canonical_json(kernel))
        assert kernel["coverage_route"] == "full_ideal_child_chart_atlas"
        assert kernel["checks"]["full_atlas_replayed"] is True
        assert kernel["checks"][
            "every_proposal_has_one_replayed_chart"] is True
        assert kernel["checks"][
            "proposal_count_equals_every_leaf_count"] is True
        assert kernel["checks"][
            "solver_origin_manifest_recomputed"] is True
        assert kernel["object_validity_recomputed"] is False
        assert kernel["exact_equivalence_computed"] is False
        assert kernel["global_quotient_computed"] is False

        quotient_candidate = QUOTIENT.propose_scalar_fusion_quotient_candidate(
            resolved_input, execution, environment=environment)
        assert quotient_candidate["body"]["scientific_verdict"] == "NONE"
        assert quotient_candidate["body"]["global_quotient_authority"] is False
        quotient_execution = QUOTIENT.execute_scalar_fusion_global_quotient(
            resolved_input, execution, quotient_candidate,
            environment=environment)
        quotient_receipt = quotient_execution.receipt
        RECEIPT.validate_scoped(quotient_receipt)
        quotient_body = quotient_receipt["body"]
        assert quotient_body["outcome"] == "PROVED"
        assert quotient_body["verification_scope"] == (
            "global_presentation_quotient")
        assert [
            row["cost_class"] for row in quotient_body["predicate_plan"]
        ] == [
            "C0_contract_bytes", "C7_identity_equivalence", "C8_set_claims"]
        assert quotient_body["parent_receipt_ids"] == sorted({
            receipt["receipt_id"],
            *[item["receipt_id"] for item in object_receipts.values()],
        })
        quotient_kernel_ids = [
            artifact_id for artifact_id in quotient_execution.artifact_ids
            if artifact_id.startswith(
                "scalar-fusion-global-quotient-kernel-sha256-")]
        assert len(quotient_kernel_ids) == 1
        quotient_kernel = CI.loads_exact_json(
            quotient_execution.artifact_bytes(
                quotient_kernel_ids[0]).decode("utf-8"))
        assert quotient_kernel["outcome"] == "PROVED"
        assert quotient_kernel["quotient"] == quotient_candidate[
            "body"]["quotient_claim"]
        assert quotient_kernel["checks"][
            "complete_membership_relation_replayed"] is True
        assert quotient_kernel["object_validity_recomputed"] is False
        assert quotient_kernel[
            "solution_family_coverage_recomputed"] is False
        assert quotient_kernel[
            "pairwise_object_verification_invoked"] is False
        assert quotient_kernel["global_quotient_replayed"] is True
        assert quotient_kernel["category_identity_computed"] is False

        # Keep the partition shape self-consistent while changing one exact
        # Aut(N) membership. Structural validation must accept this as an
        # untrusted candidate, and mathematical replay must refuse to prove it.
        bad_quotient = copy.deepcopy(quotient_candidate)
        bad_claim = bad_quotient["body"]["quotient_claim"]
        assert len(bad_claim["gauge_classes"]) >= 2
        edge = bad_claim["membership_witnesses"][0]
        changed_target = 2 if edge["target_class"] == 1 else 1
        edge["target_class"] = changed_target
        edge["target"] = bad_claim["gauge_classes"][changed_target - 1][0]
        bad_quotient["candidate_id"] = QUOTIENT.candidate_id("fusion",
            bad_quotient["body"])
        QUOTIENT.validate_candidate("fusion", bad_quotient)
        bad_execution = QUOTIENT.execute_scalar_fusion_global_quotient(
            resolved_input, execution, bad_quotient,
            environment=environment)
        assert bad_execution.receipt["body"]["outcome"] == "UNRESOLVED"

        # The R lane consumes each already-proved F parent.  Each R child gets
        # a dependent C0/C5 receipt with no repeated pentagon, each fixed F
        # gets its own C8 count replay, and only then does a separate executor
        # replay the global joint F/R quotient.
        r_coverage_groups = []
        global_braided_members = []
        global_braided_raw_by_id = {}
        global_braided_receipt_bytes = {}
        for f_k in sorted(f_artifacts_by_k):
            parent_reference, parent_raw = f_artifacts_by_k[f_k]
            parent_execution = object_executions[
                parent_reference["artifact_id"]]
            parent_receipt = parent_execution.receipt
            r_attempt = ATTEMPT.supervise_scalar_braiding(
                f_verified[parent_reference["artifact_id"]], base_directory=run_directory,
                attempt_nonce="vec-z2-r-%d" % f_k, invocation_ordinal=f_k + 1,
                environment=environment, source_mode="synthetic_regression", full_domain=True)
            with patch("subprocess.Popen", side_effect=AssertionError("reopen launched algebra")):
                r_batch = r_attempt.reopen_proposal_batch()
            r_request, r_bundle = r_batch.request, r_batch.bundle
            r_candidate, r_witness_bytes = (
                ATTEMPT.propose_archived_scalar_braiding_coverage_candidate(
                    r_attempt, f_verified[parent_reference["artifact_id"]],
                    environment=environment))
            r_candidate_raw = CI.canonical_bytes(r_candidate)
            # This candidate is produced after the immutable R archive;
            # never edit the original bundle to invent embedded provenance.
            assert r_bundle["body"]["certificate_candidates"] == []
            r_verified = {row.proposal_id: row for row in r_attempt.verify_many(
                parent_verification=f_verified[parent_reference["artifact_id"]],
                environment=environment)}

            r_proposal_refs = []
            r_raw_by_id = {}
            r_receipts_by_id = {}
            r_family_members = []
            for row in r_candidate["body"]["proposal_bindings"]:
                reference = row["proposal_artifact"]
                raw = r_batch.artifact_bytes(reference["artifact_id"])
                r_proposal_refs.append(reference)
                r_raw_by_id[reference["artifact_id"]] = raw
                child_execution = r_verified[reference["artifact_id"]].execution
                child_receipt = child_execution.receipt
                assert child_receipt["body"]["outcome"] == "PROVED"
                assert [
                    item["cost_class"]
                    for item in child_receipt["body"]["predicate_plan"]
                ] == [
                    "C0_contract_bytes", "C0_contract_bytes",
                    "C5_child_profile"]
                assert all(
                    item["cost_class"] != "C4_global_coherence"
                    for item in child_receipt["body"]["predicate_plan"])
                r_receipts_by_id[reference["artifact_id"]] = child_receipt
                receipt_raw = child_execution.artifact_bytes(
                    child_receipt["receipt_id"])
                global_braided_receipt_bytes[
                    child_receipt["receipt_id"]] = receipt_raw
                member = {
                    "subject_reference": reference,
                    "subject_bytes": raw,
                    "receipt": child_receipt,
                }
                r_family_members.append(member)
                global_braided_members.append(member)
                global_braided_raw_by_id[
                    reference["artifact_id"]] = raw

            assert len(r_proposal_refs) == len(r_batch.proposal_ids) == 2
            r_family = DOMAIN.build_frozen_parent_family(
                "braided-fusion-category-validity@v1", r_family_members)
            r_family_receipt_bytes = {
                receipt["receipt_id"]: global_braided_receipt_bytes[
                    receipt["receipt_id"]]
                for receipt in r_receipts_by_id.values()}
            resolved_r_family = DOMAIN.resolve_frozen_parent_family(
                r_family,
                subject_bytes_by_id=r_raw_by_id,
                receipt_bytes_by_id=r_family_receipt_bytes)
            r_input = DOMAIN.build_solution_domain_family_input(
                r_request, r_bundle, resolved_r_family,
                coverage_candidate_bytes=r_candidate_raw,
                disposition_receipts_by_proposal_id=r_receipts_by_id,
                coverage_candidate_binding=DOMAIN.POST_ARCHIVE_CANDIDATE,
                coverage_candidate_reference=R_COVERAGE.candidate_reference(r_candidate))
            parent_receipt_raw = parent_execution.artifact_bytes(
                parent_receipt["receipt_id"])
            resolved_r_input = DOMAIN.resolve_solution_domain_family_input(
                r_input,
                request_bytes=CI.canonical_bytes(r_request),
                bundle_bytes=CI.canonical_bytes(r_bundle),
                resolved_positive_family=resolved_r_family,
                coverage_candidate_bytes=r_candidate_raw,
                proposal_bytes_by_id=r_raw_by_id,
                receipt_bytes_by_id=r_family_receipt_bytes,
                request_domain_bytes_by_id={
                    parent_reference["artifact_id"]: parent_raw,
                    parent_receipt["receipt_id"]: parent_receipt_raw,
                })
            r_coverage_execution = (
                R_COVERAGE.execute_family_coverage(
                    resolved_r_input,
                    witness_bytes_by_logical_name=r_witness_bytes,
                    environment=environment))
            r_coverage_receipt = r_coverage_execution.receipt
            assert r_coverage_receipt["body"]["outcome"] == "PROVED"
            r_kernel_ids = [
                artifact_id
                for artifact_id in r_coverage_execution.artifact_ids
                if artifact_id.startswith(
                    "scalar-braiding-coverage-kernel-sha256-")]
            assert len(r_kernel_ids) == 1
            r_kernel = CI.loads_exact_json(
                r_coverage_execution.artifact_bytes(
                    r_kernel_ids[0]).decode("utf-8"))
            assert r_kernel["checks"][
                "fresh_hexagon_witness_replayed"] is True
            assert r_kernel["checks"][
                "distinct_root_count_equals_supplied_r_points"] is True
            assert r_kernel["fusion_validity_recomputed"] is False
            assert r_kernel["braided_child_validity_recomputed"] is False
            r_coverage_groups.append({
                "resolved_input": resolved_r_input,
                "coverage_execution": r_coverage_execution,
            })

        global_braided_family = DOMAIN.build_frozen_parent_family(
            "braided-fusion-category-validity@v1",
            global_braided_members)
        resolved_global_braided_family = DOMAIN.resolve_frozen_parent_family(
            global_braided_family,
            subject_bytes_by_id=global_braided_raw_by_id,
            receipt_bytes_by_id=global_braided_receipt_bytes)
        joint_candidate = QUOTIENT.propose_scalar_braiding_quotient_candidate(
            resolved_global_braided_family, r_coverage_groups, environment=environment)
        joint_execution = (
            QUOTIENT.execute_scalar_braiding_global_quotient(
                resolved_global_braided_family,
                r_coverage_groups,
                joint_candidate,
                environment=environment))
        joint_receipt = joint_execution.receipt
        assert joint_receipt["body"]["outcome"] == "PROVED"
        assert [
            item["cost_class"]
            for item in joint_receipt["body"]["predicate_plan"]
        ] == [
            "C0_contract_bytes", "C7_identity_equivalence",
            "C8_set_claims"]
        joint_kernel_ids = [
            artifact_id for artifact_id in joint_execution.artifact_ids
            if artifact_id.startswith(
                "scalar-braiding-global-quotient-kernel-sha256-")]
        assert len(joint_kernel_ids) == 1
        joint_kernel = CI.loads_exact_json(
            joint_execution.artifact_bytes(
                joint_kernel_ids[0]).decode("utf-8"))
        assert joint_kernel["outcome"] == "PROVED"
        assert joint_kernel["checks"][
            "complete_joint_membership_relation_replayed"] is True
        assert joint_kernel["fusion_validity_recomputed"] is False
        assert joint_kernel["braided_child_validity_recomputed"] is False
        assert joint_kernel["per_parent_coverage_recomputed"] is False
        assert joint_kernel["pairwise_object_verification_invoked"] is False
        assert joint_kernel["category_identity_computed"] is False

        bad_joint = copy.deepcopy(joint_candidate)
        bad_joint_claim = bad_joint["body"]["quotient_claim"]
        assert len(bad_joint_claim["gauge_classes"]) >= 2
        bad_joint_edge = bad_joint_claim["membership_witnesses"][0]
        changed_joint_target = (
            2 if bad_joint_edge["target_class"] == 1 else 1)
        bad_joint_edge["target_class"] = changed_joint_target
        bad_joint_edge["target"] = bad_joint_claim["gauge_classes"][
            changed_joint_target - 1][0]
        bad_joint["candidate_id"] = QUOTIENT.candidate_id("braiding",
            bad_joint["body"])
        QUOTIENT.validate_candidate("braiding", bad_joint)
        bad_joint_execution = (
            QUOTIENT.execute_scalar_braiding_global_quotient(
                resolved_global_braided_family,
                r_coverage_groups,
                bad_joint,
                environment=environment))
        assert bad_joint_execution.receipt["body"]["outcome"] == (
            "UNRESOLVED")
    assert observed_launches == drivers
    print(
        "solver_verifier_scalar_fusion_coverage_atlas_test: Vec(Z2) "
        "full-ideal child atlas, all exact proposal parents, fresh C8 "
        "leaf/count/origin replay, separate exact F quotient, dependent "
        "C5-only R children, per-F exact R covers, separate global joint "
        "F/R quotient, false-membership rejection, and no repeated object/"
        "coverage computation passed")


if __name__ == "__main__":
    main()
