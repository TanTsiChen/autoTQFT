#!/usr/bin/env python3
"""Nontrivial causal full-atlas retention and C8 replay controls."""

import copy
import hashlib
import os
import tempfile

import canonical_identity as CI
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_braiding_domain_accounting as ACCOUNTING
import solver_verifier_contract as CONTRACT
import solver_verifier_frozen_family as FAMILY
import solver_verifier_postarchive_quotient_candidate as POST_QUOTIENT
import solver_verifier_scalar_braiding_coverage as R_COVERAGE
import solver_verifier_scalar_braiding_quotient as R_QUOTIENT
import solver_verifier_scalar_fusion_coverage as COVERAGE
import solver_verifier_scalar_fusion_quotient as F_QUOTIENT
import solver_verifier_solution_domain as DOMAIN


R2_001_RELEASE_SHA256 = (
    "903010a295ba12d58e0d06c051f9916f7e74389eae4998e71191012a2c22e1e9")
R2_001_PAIR_FILES = (
    "evidence/category/R2_001/solved_R2_001_1_R1.json",
    "evidence/category/R2_001/solved_R2_001_1_R2.json",
    "evidence/category/R2_001/solved_R2_001_2_R1.json",
    "evidence/category/R2_001/solved_R2_001_2_R2.json",
)


def reject(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("causal full-atlas path accepted " + label)


def _coordinate_projection(raw, *, include_r):
    document = CI.loads_exact_json(raw.decode("utf-8"))
    assert CI.canonical_bytes(document) == raw
    labels = document["labels"]
    positions = {label: index for index, label in enumerate(labels)}
    assert len(positions) == len(labels)
    assert document["schema"] == "spec@v3"
    assert document["indexing"] == "scalar@v1"
    assert document["multiplicity_free"] is True
    assert document["unrecognised"] == []

    def table(field):
        rows = []
        for key, value in document[field].items():
            coordinates = [positions[token] for token in key.split("|")]
            rows.append([coordinates, value])
        rows.sort(key=lambda row: row[0])
        return rows

    projection = {
        "rank": len(labels),
        "unit": positions[document["unit"]],
        "N": sorted([
            [positions[a], positions[b], positions[c], multiplicity]
            for a, b, c, multiplicity in document["N"]]),
        "F": table("F"),
    }
    if include_r:
        projection["R"] = table("R")
    return CI.canonical_bytes(projection)


def _frozen_r2_001_pair_bytes():
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    release_root = os.path.join(
        repo, "symmetry", "a1_s1_category_crosspath_level_1_release_v1")
    release_raw = open(os.path.join(release_root, "release.json"), "rb").read()
    assert hashlib.sha256(release_raw).hexdigest() == R2_001_RELEASE_SHA256
    release = CI.loads_exact_json(release_raw.decode("utf-8"))
    artifact_digests = {
        row["file"]: row["sha256"] for row in release["artifacts"]}
    values = []
    for relative_path in R2_001_PAIR_FILES:
        raw = open(os.path.join(release_root, relative_path), "rb").read()
        assert hashlib.sha256(raw).hexdigest() == artifact_digests[relative_path]
        values.append(raw)
    return values


def vec_z2():
    return {
        "schema": "spec@v3", "indexing": "scalar@v1",
        "ring": "VEC_Z2_CAUSAL_FULL_ATLAS", "cat": "n-only",
        "labels": ["1", "x"], "unit": "1",
        "N": [
            ["1", "1", "1", 1], ["1", "x", "x", 1],
            ["x", "1", "x", 1], ["x", "x", "1", 1],
        ],
        "F": {}, "R": {}, "unrecognised": [],
        "multiplicity_free": True,
    }


def main():
    if not (os.environ.get("JULIA_BIN") and os.environ.get(
            "JULIA_VERIFY_PROJECT")):
        print(
            "solver_verifier_causal_full_atlas_test: runtime unavailable; "
            "no scientific verdict")
        return
    n_raw = CI.canonical_bytes(vec_z2())
    n_reference = CONTRACT.artifact_reference(
        "causal-full-atlas-vec-z2-n",
        "complete-exact-n-presentation@v1", n_raw)
    with tempfile.TemporaryDirectory(
            prefix="autotqft-causal-full-atlas-") as temporary:
        attempt = ATTEMPT.supervise_scalar_fusion_atlas(
            n_reference, n_raw, base_directory=temporary,
            attempt_nonce="vec-z2-atlas-0001", invocation_ordinal=2,
            source_mode="synthetic_regression")
        assert attempt.terminal["body"]["mode"] == "fusion_atlas"
        assert len(attempt.proposal_ids) == 2

        state = ATTEMPT._open_completed_attempt_state(
            temporary, attempt.attempt_id, attempt.terminal_manifest_id)
        batch = state["batch_state"]
        request = batch["request"]
        bundle = batch["v1_bundle"]
        assert request["body"]["query_kind"] == (
            "enumerate_declared_finite_solution_domain")
        certificates = bundle["body"]["certificate_candidates"]
        assert len(certificates) == 1
        coverage_reference = certificates[0]["artifact"]
        coverage_raw = batch["resolver"][coverage_reference["artifact_id"]]
        coverage = COVERAGE.loads_exact_scalar_fusion_coverage_candidate(
            coverage_raw)
        witness_rows = coverage["body"]["witness_artifacts"]
        assert witness_rows
        assert all(
            row["artifact"]["artifact_id"] in batch["resolver"]
            for row in witness_rows)

        verifications = [
            attempt.verify_one(proposal_id)
            for proposal_id in attempt.proposal_ids]
        assert all(
            result.receipt["body"]["outcome"] == "PROVED"
            for result in verifications)
        proposals = {
            row["proposal_artifact"]["artifact_id"]:
                row["proposal_artifact"]
            for row in bundle["body"]["proposals"]}
        subject_bytes = {
            proposal_id: batch["resolver"][proposal_id]
            for proposal_id in proposals}
        receipts = {
            result.proposal_id: result.receipt for result in verifications}
        family = FAMILY.build_frozen_parent_family(
            "fusion-category-validity@v1", [{
                "subject_reference": proposals[proposal_id],
                "subject_bytes": subject_bytes[proposal_id],
                "receipt": receipts[proposal_id],
            } for proposal_id in sorted(proposals)])
        receipt_bytes = {
            receipt["receipt_id"]: CI.canonical_bytes(receipt)
            for receipt in receipts.values()}
        resolved_family = FAMILY.resolve_frozen_parent_family(
            family, subject_bytes_by_id=subject_bytes,
            receipt_bytes_by_id=receipt_bytes)
        c8_input = DOMAIN.build_solution_domain_family_input(
            request, bundle, resolved_family,
            coverage_candidate_bytes=coverage_raw,
            disposition_receipts_by_proposal_id=receipts)
        resolved_c8 = DOMAIN.resolve_solution_domain_family_input(
            c8_input,
            request_bytes=CI.canonical_bytes(request),
            bundle_bytes=CI.canonical_bytes(bundle),
            resolved_positive_family=resolved_family,
            coverage_candidate_bytes=coverage_raw,
            proposal_bytes_by_id=subject_bytes,
            receipt_bytes_by_id=receipt_bytes,
            request_domain_bytes_by_id={
                n_reference["artifact_id"]: n_raw})
        witness_bytes = {
            row["logical_name"]:
                batch["resolver"][row["artifact"]["artifact_id"]]
            for row in witness_rows}
        execution = COVERAGE.execute_scalar_fusion_solution_family_coverage(
            resolved_c8, witness_bytes_by_logical_name=witness_bytes)
        assert execution.receipt["body"]["outcome"] == "PROVED"
        assert execution.receipt["body"]["verification_scope"] == (
            "declared_solution_family")

        f_quotient_candidate = (
            POST_QUOTIENT.propose_scalar_fusion_quotient_candidate(
                resolved_c8, execution))
        archived_f_quotient = POST_QUOTIENT.archive_quotient_candidate(
            f_quotient_candidate,
            os.path.join(temporary, "f-quotient-candidate"))
        assert archived_f_quotient.scientific_authority is False
        assert archived_f_quotient.equivalence_authority is False
        frozen_f_quotient = archived_f_quotient.resolve()
        f_quotient_execution = F_QUOTIENT.execute_scalar_fusion_global_quotient(
            resolved_c8, execution, frozen_f_quotient)
        assert f_quotient_execution.receipt["body"]["outcome"] == "PROVED"
        assert frozen_f_quotient["body"]["quotient_claim"]["orbits"] == [
            [1], [2]]

        # Every proved atlas F parent owns one distinct causal R producer
        # attempt.  Its entire normal-return batch is archived before any
        # braided child is checked, and the child verifier consumes the exact
        # archived F terminal/qualification/presentation/receipt binding.  No
        # child repeats the parent's C4 pentagon proof.
        braided_attempts = []
        braided_verifications = []
        braided_coverage_executions = []
        braided_coverage_groups = []
        for index, parent in enumerate(verifications, 1):
            braided_attempt = ATTEMPT.supervise_scalar_braiding_family(
                parent, base_directory=temporary,
                attempt_nonce="vec-z2-r-family-%04d" % index,
                invocation_ordinal=10 + index,
                source_mode="synthetic_regression")
            assert len(braided_attempt.proposal_ids) == 2
            braided_state = ATTEMPT._open_completed_attempt_state(
                temporary, braided_attempt.attempt_id,
                braided_attempt.terminal_manifest_id)
            assert braided_state["request"]["body"]["query_kind"] == (
                "enumerate_declared_finite_solution_domain")
            assert braided_state["request"]["body"][
                "solver_route_profile"] == (
                    "scalar-hexagon-enumeration-normal-return-batch@v1")
            children = [
                braided_attempt.verify_one(
                    proposal_id, parent_verification=parent)
                for proposal_id in braided_attempt.proposal_ids]
            assert all(
                child.receipt["body"]["outcome"] == "PROVED"
                for child in children)
            assert all(
                [row["cost_class"] for row in child.receipt["body"][
                    "predicate_plan"]] == [
                        "C0_contract_bytes", "C0_contract_bytes",
                        "C5_child_profile"]
                for child in children)

            # The normal-return R batch is immutable history.  A separate
            # post-archive process rebuilds the exact hexagon system, proposes
            # only a count witness, and archives that untrusted candidate under
            # its own root.  C8 then binds both roots plus every positive child
            # receipt without mutating the producer bundle.
            candidate, candidate_witnesses = (
                ATTEMPT.propose_archived_scalar_braiding_coverage_candidate(
                    braided_attempt, parent))
            archived_candidate = (
                ATTEMPT.archive_scalar_braiding_coverage_candidate(
                    candidate, candidate_witnesses,
                    os.path.join(
                        temporary, "r-coverage-candidate-%04d" % index)))
            assert archived_candidate.scientific_authority is False
            assert archived_candidate.coverage_authority is False
            archived_coverage, archived_witnesses = (
                archived_candidate.resolve())
            assert archived_coverage == candidate
            assert archived_witnesses == candidate_witnesses

            r_batch = braided_state["batch_state"]
            r_request = braided_state["request"]
            r_bundle = r_batch["v1_bundle"]
            r_proposals = {
                row["proposal_artifact"]["artifact_id"]:
                    row["proposal_artifact"]
                for row in r_bundle["body"]["proposals"]}
            r_subject_bytes = {
                proposal_id: r_batch["resolver"][proposal_id]
                for proposal_id in r_proposals}
            r_receipts = {
                child.proposal_id: child.receipt for child in children}
            r_receipt_bytes = {
                receipt["receipt_id"]: CI.canonical_bytes(receipt)
                for receipt in r_receipts.values()}
            r_family = FAMILY.build_frozen_parent_family(
                "braided-fusion-category-validity@v1", [{
                    "subject_reference": r_proposals[proposal_id],
                    "subject_bytes": r_subject_bytes[proposal_id],
                    "receipt": r_receipts[proposal_id],
                } for proposal_id in sorted(r_proposals)])
            resolved_r_family = FAMILY.resolve_frozen_parent_family(
                r_family, subject_bytes_by_id=r_subject_bytes,
                receipt_bytes_by_id=r_receipt_bytes)
            r_candidate_raw = CI.canonical_bytes(archived_coverage)
            r_candidate_reference = R_COVERAGE.candidate_reference(
                archived_coverage)
            r_c8_input = DOMAIN.build_solution_domain_family_input(
                r_request, r_bundle, resolved_r_family,
                coverage_candidate_bytes=r_candidate_raw,
                coverage_candidate_binding=DOMAIN.POST_ARCHIVE_CANDIDATE,
                coverage_candidate_reference=r_candidate_reference,
                disposition_receipts_by_proposal_id=r_receipts)
            request_domain_references = {}
            for reference in [
                    *r_request["body"]["input_artifacts"],
                    r_request["body"]["exact_coordinate_domain"]]:
                request_domain_references[reference["artifact_id"]] = reference
            request_domain_bytes = {
                artifact_id: parent.execution.artifact_bytes(artifact_id)
                for artifact_id in request_domain_references}
            resolved_r_c8 = DOMAIN.resolve_solution_domain_family_input(
                r_c8_input,
                request_bytes=CI.canonical_bytes(r_request),
                bundle_bytes=CI.canonical_bytes(r_bundle),
                resolved_positive_family=resolved_r_family,
                coverage_candidate_bytes=r_candidate_raw,
                proposal_bytes_by_id=r_subject_bytes,
                receipt_bytes_by_id=r_receipt_bytes,
                request_domain_bytes_by_id=request_domain_bytes)
            r_c8_execution = (
                R_COVERAGE.execute_scalar_braiding_solution_family_coverage(
                    resolved_r_c8,
                    witness_bytes_by_logical_name=archived_witnesses))
            assert r_c8_execution.receipt["body"]["outcome"] == "PROVED"
            assert r_c8_execution.receipt["body"][
                "verification_scope"] == "declared_solution_family"
            assert archived_coverage["body"]["coverage"]["extracted"] == 2
            assert archived_coverage["body"]["coverage_route"] == (
                "replayed_hexagon_witness")
            braided_attempts.append(braided_attempt)
            braided_verifications.extend(children)
            braided_coverage_executions.append(r_c8_execution)
            braided_coverage_groups.append({
                "resolved_input": resolved_r_c8,
                "coverage_execution": r_c8_execution,
            })
        assert len(braided_attempts) == 2
        assert len(braided_verifications) == 4
        assert len(braided_coverage_executions) == 2

        global_r_subject_bytes = {}
        global_r_receipt_bytes = {}
        global_r_members = []
        for child in braided_verifications:
            reference = child.receipt["body"]["subject"]
            raw = child.execution.artifact_bytes(reference["artifact_id"])
            receipt = child.receipt
            global_r_subject_bytes[reference["artifact_id"]] = raw
            global_r_receipt_bytes[receipt["receipt_id"]] = (
                CI.canonical_bytes(receipt))
            global_r_members.append({
                "subject_reference": reference,
                "subject_bytes": raw,
                "receipt": receipt,
            })
        global_r_family = FAMILY.build_frozen_parent_family(
            "braided-fusion-category-validity@v1", global_r_members)
        resolved_global_r_family = FAMILY.resolve_frozen_parent_family(
            global_r_family,
            subject_bytes_by_id=global_r_subject_bytes,
            receipt_bytes_by_id=global_r_receipt_bytes)
        joint_quotient_candidate = (
            POST_QUOTIENT.propose_scalar_braiding_quotient_candidate(
                resolved_global_r_family, braided_coverage_groups))
        archived_joint_quotient = POST_QUOTIENT.archive_quotient_candidate(
            joint_quotient_candidate,
            os.path.join(temporary, "joint-fr-quotient-candidate"))
        assert archived_joint_quotient.scientific_authority is False
        assert archived_joint_quotient.equivalence_authority is False
        frozen_joint_quotient = archived_joint_quotient.resolve()
        joint_quotient_execution = (
            R_QUOTIENT.execute_scalar_braiding_global_quotient(
                resolved_global_r_family, braided_coverage_groups,
                frozen_joint_quotient))
        assert joint_quotient_execution.receipt["body"]["outcome"] == "PROVED"
        assert frozen_joint_quotient["body"]["quotient_claim"]["orbits"] == [
            [1], [2], [3], [4]]

        accounting_input = ACCOUNTING.build_braiding_domain_accounting_input(
            resolved_family, braided_coverage_groups, [],
            joint_quotient_execution)
        accounting_execution = ACCOUNTING.execute_braiding_domain_accounting(
            accounting_input, resolved_family, braided_coverage_groups, [],
            joint_quotient_execution)
        assert accounting_execution.receipt["body"]["outcome"] == "PROVED"
        assert len(accounting_input["body"]["terminal_domains"]) == 2
        assert all(
            row["terminal_kind"] == "nonempty_solution_family"
            for row in accounting_input["body"]["terminal_domains"])

        missing = dict(witness_bytes)
        missing.pop(next(iter(missing)))
        reject(
            lambda: COVERAGE.execute_scalar_fusion_solution_family_coverage(
                resolved_c8, witness_bytes_by_logical_name=missing),
            "one omitted atlas witness")
        changed = copy.deepcopy(witness_bytes)
        first = next(iter(changed))
        changed[first] = changed[first] + b"\n"
        reject(
            lambda: COVERAGE.execute_scalar_fusion_solution_family_coverage(
                resolved_c8, witness_bytes_by_logical_name=changed),
            "one changed atlas witness")

        # Only after the new source-blind chain and all of its exact quotients
        # are frozen do we read the earlier promoted R2_001 release.  Compare
        # complete scalar coordinate sets modulo display labels and metadata;
        # the baseline never supplies an input, expected root, or route hint to
        # the producer/verifier chain above.
        old_pair_bytes = _frozen_r2_001_pair_bytes()
        new_f = {
            _coordinate_projection(raw, include_r=False)
            for raw in subject_bytes.values()}
        old_f = {
            _coordinate_projection(raw, include_r=False)
            for raw in old_pair_bytes}
        new_fr = {
            _coordinate_projection(raw, include_r=True)
            for raw in global_r_subject_bytes.values()}
        old_fr = {
            _coordinate_projection(raw, include_r=True)
            for raw in old_pair_bytes}
        assert len(new_f) == len(old_f) == 2
        assert len(new_fr) == len(old_fr) == 4
        assert new_f == old_f
        assert new_fr == old_fr

    print(
        "solver_verifier_causal_full_atlas_test: Vec(Z2) returns two exact "
        "F presentations with unique semantic origins; the coverage "
        "candidate and every leaf witness are archived before either object "
        "verifier runs, a later fresh C8 process proves the declared family, "
        "each proved F owns one separately archived two-member R batch whose "
        "dependent child checks never repeat C4, each R batch obtains its own "
        "separately archived count witness and fresh C8 proof, and missing or "
        "changed witnesses fail closed; separately proposed and archived F "
        "and joint F/R partitions replay as two and four exact orbits, then "
        "receipt-only terminal-domain accounting closes every F parent; only "
        "after closure, the complete 2-F/4-FR coordinate sets reproduce the "
        "pinned prior R2_001 release exactly")


if __name__ == "__main__":
    main()
