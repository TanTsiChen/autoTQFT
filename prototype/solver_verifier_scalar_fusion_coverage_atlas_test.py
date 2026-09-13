"""Nontrivial scalar-F C8 and global-quotient integration on Vec(Z2)."""

from autotqft.completion import contract as COMPLETION
import copy
import json
import os
import subprocess
import tempfile

from autotqft.evidence import exact_json as CI
import db_schema
import solver_verifier_braided_child_executor as BRAIDED_CHILD
import solver_verifier_contract as CONTRACT
import solver_verifier_frozen_family as FAMILY
from autotqft.verification import closed_object as OBJECT
import solver_verifier_scalar_braiding_coverage as R_COVERAGE
import solver_verifier_scalar_braiding_quotient as R_QUOTIENT
import solver_verifier_scalar_fusion_coverage as COVERAGE
import solver_verifier_scalar_fusion_quotient as QUOTIENT
import solver_verifier_solution_domain as DOMAIN


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
RUNNER = os.path.join(HERE, "jl", "ring_runner.jl")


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


def _run_ring(domain_raw, run_directory, environment):
    domain_path = os.path.join(run_directory, "coordinate-domain.spec.json")
    with open(domain_path, "xb") as handle:
        handle.write(domain_raw)
    julia = environment["JULIA_BIN"]
    project = environment["JULIA_VERIFY_PROJECT"]
    completed = subprocess.run(
        [
            julia,
            "--startup-file=no",
            "--history-file=no",
            "--project=" + project,
            RUNNER,
            domain_path,
            run_directory,
        ],
        cwd=REPO,
        env=environment,
        check=False,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        raise AssertionError(
            "Vec(Z2) full-atlas producer failed: " +
            "stdout:\n" + completed.stdout.strip() +
            "\nstderr:\n" + completed.stderr.strip())
    result = json.load(open(
        os.path.join(run_directory, "ring_result.json"),
        encoding="utf-8"))
    return db_schema.validate_ring_result(result)


def main():
    if not (os.environ.get("JULIA_BIN") and os.environ.get(
            "JULIA_VERIFY_PROJECT")):
        print(
            "solver_verifier_scalar_fusion_coverage_atlas_test: runtime "
            "unavailable; no scientific verdict")
        return
    environment = dict(os.environ)
    environment.update({
        "AUTOTQFT_GLOBAL_F_COVERAGE": "1",
        "AUTOTQFT_GLOBAL_F_COMPLETENESS": "0",
        "AUTOTQFT_F_COVERAGE_ROUTE": "full_ideal_atlas",
        "AUTOTQFT_GLOBAL_BRAIDED_COMPLETENESS": "1",
        "AUTOTQFT_NOCAT_AUDIT": "0",
        "AUTOTQFT_C4_UNBOUNDED_FALLBACK": "1",
    })
    domain_raw = CI.canonical_bytes(_vec_z2())
    domain_reference = CONTRACT.artifact_reference(
        "scalar-c8-vec-z2-domain",
        "exact-scalar-n-only-coordinate-domain@v1",
        domain_raw)
    presentation_profile = "complete-exact-scalar-presentation@v1"
    request = COMPLETION.build_request(
        query_kind="enumerate_declared_finite_solution_domain",
        target_profile="fusion-category-validity@v1",
        presentation_profile=presentation_profile,
        input_artifacts=[domain_reference],
        exact_coordinate_domain=domain_reference,
        solver_route_profile="exact-scalar-pentagon-full-ideal-atlas@v1",
        equivalence_profile="fusion-equivalence@v1",
        source_mode="synthetic_regression")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-vec-z2-c8-atlas-") as run_directory:
        result = _run_ring(domain_raw, run_directory, environment)
        coverage_claim = result["f_completeness"]["coverage"]
        assert coverage_claim["certified"] is True
        assert coverage_claim["route"] == "full_ideal_child_chart_atlas"
        f_rows = sorted(result["f_classes"], key=lambda row: int(row["k"]))
        assert f_rows and all(row["verdict"] == "PROVED" for row in f_rows)

        proposal_rows = []
        proposal_raw_by_id = {}
        proposal_refs_in_solver_order = []
        f_artifacts_by_k = {}
        for row in f_rows:
            raw = open(os.path.join(run_directory, row["spec"]), "rb").read()
            document = CI.loads_exact_json(raw.decode("utf-8"))
            assert CI.canonical_bytes(document) == raw
            reference = CONTRACT.artifact_reference(
                "scalar-c8-vec-z2-f-sha256-" + COVERAGE._sha256(raw),
                presentation_profile,
                raw)
            proposal_refs_in_solver_order.append(reference)
            proposal_raw_by_id[reference["artifact_id"]] = raw
            f_artifacts_by_k[int(row["k"])] = (reference, raw)
            proposal_rows.append({
                "proposal_artifact": reference,
                "origin_ids": ["full-ideal-atlas/%d" % int(row["k"])],
                "coordinate_closure": "solver_asserted_complete_unverified",
                "verification_state": "NOT_YET_VERIFIED",
                "source_mode": "synthetic_regression",
            })

        witness_bytes = {}
        for logical_name, _kind, _digest in (
                COVERAGE._witness_reference_rows(coverage_claim)):
            witness_bytes[logical_name] = open(
                os.path.join(run_directory, *logical_name.split("/")),
                "rb").read()
        candidate = COVERAGE.build_scalar_fusion_coverage_candidate(
            request,
            proposal_refs_in_solver_order,
            coverage_claim,
            witness_bytes)
        candidate_raw = CI.canonical_bytes(candidate)
        candidate_ref = COVERAGE.candidate_reference(candidate)
        proposal_rows.sort(
            key=lambda row: row["proposal_artifact"]["artifact_id"])
        bundle = COMPLETION.build_bundle(
            request=request,
            execution_outcome="COMPLETED",
            proposals=proposal_rows,
            certificate_candidates=[{
                "certificate_kind": "solution_family_coverage",
                "artifact": candidate_ref,
                "scientific_authority": False,
            }],
            resume_frontiers=[],
            raw_engine_candidates_seen=len(proposal_rows),
            complete_presentations_materialized=len(proposal_rows),
            all_raw_candidate_dispositions_accounted=True)

        object_executions = {}
        object_receipts = {}
        family_members = []
        for reference in proposal_refs_in_solver_order:
            artifact_id = reference["artifact_id"]
            raw = proposal_raw_by_id[artifact_id]
            execution = OBJECT.execute_closed_presentation(
                reference, raw, "fusion_category")
            receipt = execution.receipt
            assert receipt["body"]["outcome"] == "PROVED"
            object_executions[artifact_id] = execution
            object_receipts[artifact_id] = receipt
            family_members.append({
                "subject_reference": reference,
                "subject_bytes": raw,
                "receipt": receipt,
            })
        family = FAMILY.build_frozen_parent_family(
            "fusion-category-validity@v1", family_members)
        resolved_family = FAMILY.resolve_frozen_parent_family(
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
            COVERAGE.execute_scalar_fusion_solution_family_coverage(
                resolved_input,
                witness_bytes_by_logical_name=witness_bytes,
                environment=environment))
        receipt = execution.receipt
        CONTRACT.validate_verification_receipt(receipt)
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

        quotient_claim = result["f_completeness"]["quotient"]
        assert quotient_claim["certified"] is True
        quotient_candidate = QUOTIENT.build_scalar_fusion_quotient_candidate(
            resolved_input, execution, quotient_claim)
        assert quotient_candidate["body"]["scientific_verdict"] == "NONE"
        assert quotient_candidate["body"]["global_quotient_authority"] is False
        quotient_execution = QUOTIENT.execute_scalar_fusion_global_quotient(
            resolved_input, execution, quotient_candidate,
            environment=environment)
        quotient_receipt = quotient_execution.receipt
        CONTRACT.validate_verification_receipt(quotient_receipt)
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
        bad_quotient["candidate_id"] = QUOTIENT._candidate_id(
            bad_quotient["body"])
        QUOTIENT.validate_scalar_fusion_quotient_candidate(bad_quotient)
        bad_execution = QUOTIENT.execute_scalar_fusion_global_quotient(
            resolved_input, execution, bad_quotient,
            environment=environment)
        assert bad_execution.receipt["body"]["outcome"] == "UNRESOLVED"

        # The R lane consumes each already-proved F parent.  Each R child gets
        # a dependent C0/C5 receipt with no repeated pentagon, each fixed F
        # gets its own C8 count replay, and only then does a separate executor
        # replay the global joint F/R quotient.
        braided_complete = result["braided_completeness"]
        assert braided_complete["certified"] is True
        assert braided_complete["solution_coverage"]["certified"] is True
        assert braided_complete["quotient"]["certified"] is True
        hex_by_f = {
            int(row["f_k"]): row
            for row in result["hex_completeness"]}
        r_rows_by_f = {}
        for row in result["braidings"]:
            if "k" in row and "spec" in row:
                r_rows_by_f.setdefault(int(row["f_k"]), []).append(row)
        assert set(r_rows_by_f) == set(f_artifacts_by_k)
        for rows in r_rows_by_f.values():
            rows.sort(key=lambda row: int(row["k"]))

        r_coverage_groups = []
        global_braided_members = []
        global_braided_raw_by_id = {}
        global_braided_receipt_bytes = {}
        for f_k in sorted(f_artifacts_by_k):
            parent_reference, parent_raw = f_artifacts_by_k[f_k]
            parent_execution = object_executions[
                parent_reference["artifact_id"]]
            parent_receipt = parent_execution.receipt
            parent_receipt_reference = CONTRACT.document_reference(
                parent_receipt)
            r_request = COMPLETION.build_request(
                query_kind="enumerate_declared_finite_solution_domain",
                target_profile="braided-fusion-category-validity@v1",
                presentation_profile="complete-exact-nfr-presentation@v1",
                input_artifacts=[
                    parent_reference, parent_receipt_reference],
                exact_coordinate_domain=parent_reference,
                solver_route_profile=(
                    "exact-scalar-hexagon-enumeration@v1"),
                equivalence_profile="joint-fr-equivalence@v1",
                source_mode="synthetic_regression")

            r_proposal_refs = []
            r_proposal_rows = []
            r_raw_by_id = {}
            r_receipts_by_id = {}
            r_family_members = []
            for row in r_rows_by_f[f_k]:
                raw = open(
                    os.path.join(run_directory, row["spec"]), "rb").read()
                document = CI.loads_exact_json(raw.decode("utf-8"))
                assert CI.canonical_bytes(document) == raw
                reference = CONTRACT.artifact_reference(
                    "scalar-c8-vec-z2-fr-sha256-" +
                    R_COVERAGE._sha256(raw),
                    "complete-exact-nfr-presentation@v1", raw)
                r_proposal_refs.append(reference)
                r_raw_by_id[reference["artifact_id"]] = raw
                r_proposal_rows.append({
                    "proposal_artifact": reference,
                    "origin_ids": [
                        "hexagon-solver/%d/%d" %
                        (f_k, int(row["k"]))],
                    "coordinate_closure":
                        "solver_asserted_complete_unverified",
                    "verification_state": "NOT_YET_VERIFIED",
                    "source_mode": "synthetic_regression",
                })
                child_execution = (
                    BRAIDED_CHILD.execute_braided_child_presentation(
                        parent_execution, reference, raw,
                        environment=environment))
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

            hex_claim = hex_by_f[f_k]
            assert hex_claim["certified"] is True
            assert hex_claim["extracted"] == len(r_proposal_refs)
            witness_ref = hex_claim.get("witness")
            r_witness_bytes = {}
            if witness_ref is not None:
                logical_name = witness_ref["file"]
                r_witness_bytes[logical_name] = open(
                    os.path.join(
                        run_directory, *logical_name.split("/")),
                    "rb").read()
            r_candidate = (
                R_COVERAGE.build_scalar_braiding_coverage_candidate(
                    r_request, parent_reference, parent_receipt,
                    r_proposal_refs, hex_claim, r_witness_bytes))
            r_candidate_raw = CI.canonical_bytes(r_candidate)
            r_proposal_rows.sort(
                key=lambda item: item["proposal_artifact"]["artifact_id"])
            r_bundle = COMPLETION.build_bundle(
                request=r_request,
                execution_outcome="COMPLETED",
                proposals=r_proposal_rows,
                certificate_candidates=[{
                    "certificate_kind": "solution_family_coverage",
                    "artifact": R_COVERAGE.candidate_reference(r_candidate),
                    "scientific_authority": False,
                }],
                resume_frontiers=[],
                raw_engine_candidates_seen=len(r_proposal_rows),
                complete_presentations_materialized=len(r_proposal_rows),
                all_raw_candidate_dispositions_accounted=True)
            r_family = FAMILY.build_frozen_parent_family(
                "braided-fusion-category-validity@v1", r_family_members)
            r_family_receipt_bytes = {
                receipt["receipt_id"]: global_braided_receipt_bytes[
                    receipt["receipt_id"]]
                for receipt in r_receipts_by_id.values()}
            resolved_r_family = FAMILY.resolve_frozen_parent_family(
                r_family,
                subject_bytes_by_id=r_raw_by_id,
                receipt_bytes_by_id=r_family_receipt_bytes)
            r_input = DOMAIN.build_solution_domain_family_input(
                r_request, r_bundle, resolved_r_family,
                coverage_candidate_bytes=r_candidate_raw,
                disposition_receipts_by_proposal_id=r_receipts_by_id)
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
                R_COVERAGE.execute_scalar_braiding_solution_family_coverage(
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

        global_braided_family = FAMILY.build_frozen_parent_family(
            "braided-fusion-category-validity@v1",
            global_braided_members)
        resolved_global_braided_family = FAMILY.resolve_frozen_parent_family(
            global_braided_family,
            subject_bytes_by_id=global_braided_raw_by_id,
            receipt_bytes_by_id=global_braided_receipt_bytes)
        joint_claim = braided_complete["quotient"]
        joint_candidate = (
            R_QUOTIENT.build_scalar_braiding_quotient_candidate(
                resolved_global_braided_family,
                r_coverage_groups,
                joint_claim))
        joint_execution = (
            R_QUOTIENT.execute_scalar_braiding_global_quotient(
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
        bad_joint["candidate_id"] = R_QUOTIENT._candidate_id(
            bad_joint["body"])
        R_QUOTIENT.validate_scalar_braiding_quotient_candidate(bad_joint)
        bad_joint_execution = (
            R_QUOTIENT.execute_scalar_braiding_global_quotient(
                resolved_global_braided_family,
                r_coverage_groups,
                bad_joint,
                environment=environment))
        assert bad_joint_execution.receipt["body"]["outcome"] == (
            "UNRESOLVED")
        print(
            "solver_verifier_scalar_fusion_coverage_atlas_test: Vec(Z2) "
            "full-ideal child atlas, all exact proposal parents, fresh C8 "
            "leaf/count/origin replay, separate exact F quotient, dependent "
            "C5-only R children, per-F exact R covers, separate global joint "
            "F/R quotient, false-membership rejection, and no repeated object/"
            "coverage computation passed")


if __name__ == "__main__":
    main()
