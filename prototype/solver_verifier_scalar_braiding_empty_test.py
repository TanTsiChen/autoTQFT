"""Exact Vec(S3) empty-braiding C8 integration and tamper controls."""

from autotqft.completion import contract as COMPLETION
from autotqft.evidence import files as FILES
import copy
import hashlib
import os
import pickle
from pathlib import Path
import subprocess
import tempfile
from unittest.mock import patch

from autotqft.evidence import exact_json as CI
from autotqft.identity import scalar_quotient as QUOTIENT
from autotqft.search import scalar_attempt as ATTEMPT
from autotqft.verification import receipt as RECEIPT
from autotqft.evidence import reference as REFERENCE
from solver_verifier_contract_test import changed_kernel_evidence, _remint
import solver_verifier_solution_domain as DOMAIN
from autotqft.verification import closed_object as OBJECT
from autotqft.completion import scalar as ADAPTER
from autotqft.verification.scalar_coverage import BRAIDING as COVERAGE


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("scalar braiding empty C8 accepted " + label)


def _persist_candidate(directory, candidate, witnesses):
    """Use ordinary files; the unchanged C8 consumer checks every binding."""
    root = Path(directory)
    root.mkdir(exist_ok=True)
    FILES.write_bytes_new(root / "candidate.json", CI.canonical_bytes(candidate))
    for name, raw in witnesses.items():
        FILES.write_bytes_new(root / name, raw)
    raw = FILES.read_regular(root / "candidate.json")
    COVERAGE.loads_candidate(raw)
    return raw, {name: FILES.read_regular(root / name) for name in witnesses}


def _empty_inputs(parent_execution, parent_reference, coverage, witness_raw):
    parent_receipt = parent_execution.receipt
    parent_receipt_reference = RECEIPT.document_reference(parent_receipt, primary_only=False)
    request = COMPLETION.build_request(
        query_kind="propose_empty_domain_certificate",
        target_profile="braided-fusion-category-validity@v1",
        presentation_profile="complete-exact-nfr-presentation@v1",
        input_artifacts=[parent_reference, parent_receipt_reference],
        exact_coordinate_domain=parent_reference,
        solver_route_profile="exact-scalar-hexagon-emptiness@v1",
        equivalence_profile="joint-fr-equivalence@v1",
        source_mode="synthetic_regression")
    logical_name = coverage["witness"]["file"]
    candidate = COVERAGE.build_candidate(
        request, parent_reference, parent_receipt, [], coverage,
        {logical_name: witness_raw}, empty_locus=True)
    bundle = COMPLETION.build_bundle(
        request=request,
        execution_outcome="COMPLETED",
        proposals=[],
        certificate_candidates=[{
            "certificate_kind": "empty_locus",
            "artifact": COVERAGE.candidate_reference(candidate),
            "scientific_authority": False,
        }],
        resume_frontiers=[],
        raw_engine_candidates_seen=0,
        complete_presentations_materialized=0,
        all_raw_candidate_dispositions_accounted=True)
    return request, candidate, bundle, logical_name


def _empty_contract_controls(request, bundle, parent, candidate, witnesses):
    """Refuse broken premises before algebra, for both actual empty routes."""
    original = CI.canonical_bytes(bundle)
    candidate_reference = COVERAGE.candidate_reference(candidate)

    def check(changed_request=request, changed_bundle=bundle, changed_candidate=candidate):
        COVERAGE.execute_empty_locus(changed_request, changed_bundle, parent, changed_candidate,
                                     witness_bytes_by_logical_name=witnesses)

    with patch.object(COVERAGE, "_execute_coverage", side_effect=AssertionError("bad premise reached algebra")):
        for field, value in (
                ("presentation_profile", "unrelated-matrix-profile@v1"),
                ("target_profile", "fusion-category-validity@v1"),
                ("equivalence_profile", "fusion-equivalence@v1"),
                ("solver_route_profile", "unrelated-route@v1"),
                ("query_kind", "find_one_presentation"),
                ("exact_coordinate_domain", dict(request["body"]["exact_coordinate_domain"], sha256="0" * 64)),
                ("input_artifacts", list(reversed(request["body"]["input_artifacts"]))),
                ("input_artifacts", [request["body"]["input_artifacts"][0]]),
                ("input_artifacts", [dict(request["body"]["input_artifacts"][0], sha256="0" * 64),
                                     request["body"]["input_artifacts"][1]])):
            changed_request = COMPLETION._mint(COMPLETION.REQUEST_SCHEMA, {**request["body"], field: value})
            changed_bundle = COMPLETION._mint(COMPLETION.BUNDLE_SCHEMA, {
                **bundle["body"], "request_reference": REFERENCE.build(
                    changed_request["request_id"], COMPLETION.REQUEST_SCHEMA, CI.canonical_bytes(changed_request))})
            rejects(lambda: check(changed_request, changed_bundle), "a changed empty-domain " + field)
        for key, value in (
                ("raw_engine_candidates_seen", 1),
                ("complete_presentations_materialized", 1),
                ("distinct_complete_presentations", 1),
                ("emitted_distinct_proposals", 1),
                ("all_raw_candidate_dispositions_accounted", False)):
            changed_bundle = COMPLETION._mint(COMPLETION.BUNDLE_SCHEMA, {
                **bundle["body"], "materialization_accounting": {
                    **bundle["body"]["materialization_accounting"], key: value}})
            rejects(lambda: check(changed_bundle=changed_bundle), "nonzero or unfinished accounting: " + key)
        for certificates in ([], [{"certificate_kind": "empty_locus",
                                  "artifact": candidate_reference, "scientific_authority": False}]):
            if certificates != bundle["body"]["certificate_candidates"]:
                changed_bundle = COMPLETION._mint(COMPLETION.BUNDLE_SCHEMA, {
                    **bundle["body"], "certificate_candidates": certificates})
                rejects(lambda: check(changed_bundle=changed_bundle), "changed empty-candidate provenance")
        changed_bundle = COMPLETION._mint(COMPLETION.BUNDLE_SCHEMA, {
            **bundle["body"], "execution_outcome": "RESOURCE_STOPPED"})
        rejects(lambda: check(changed_bundle=changed_bundle), "an unfinished empty solver return")
        rejects(lambda: check(changed_candidate={"untrusted": "not an emptiness proof"}),
                "arbitrary untrusted bytes instead of a full empty candidate")
    assert CI.canonical_bytes(bundle) == original


def main():
    julia = os.environ.get("JULIA_BIN", "").strip()
    project = os.environ.get("JULIA_VERIFY_PROJECT", "").strip()
    if not (julia and project):
        print(
            "solver_verifier_scalar_braiding_empty_test: runtime "
            "unavailable; no scientific verdict")
        return
    with tempfile.TemporaryDirectory(
            prefix="autotqft-vec-s3-empty-r-") as temporary:
        subprocess.run(
            [
                julia,
                "--startup-file=no",
                "--history-file=no",
                "--project=" + project,
                os.path.join(
                    HERE, "jl", "scientific_scalar_braiding_empty_fixture.jl"),
                temporary,
            ],
            cwd=REPO,
            check=True,
            stdout=subprocess.DEVNULL)
        parent_raw = open(os.path.join(
            temporary, "vec-s3-parent.spec.json"), "rb").read()
        coverage_raw = open(os.path.join(
            temporary, "vec-s3-hexagon-empty-coverage.json"), "rb").read()
        witness_raw = open(os.path.join(
            temporary, "vec-s3-hexagon-empty-witness.json"), "rb").read()

    parent_document = CI.loads_exact_json(parent_raw.decode("utf-8"))
    coverage = CI.loads_exact_json(coverage_raw.decode("utf-8"))
    assert CI.canonical_bytes(parent_document) == parent_raw
    parent_reference = REFERENCE.build(
        "scalar-braiding-empty-vec-s3-f-parent",
        "complete-exact-nf-presentation@v1", parent_raw)
    parent_execution = OBJECT.execute_closed_presentation(
        parent_reference, parent_raw, "fusion_category")
    parent_receipt = parent_execution.receipt
    assert parent_receipt["body"]["outcome"] == "PROVED"
    parent_receipt_reference = RECEIPT.document_reference(parent_receipt, primary_only=False)
    assert coverage["dim"] == -1
    assert coverage["vdim"] == 0
    assert coverage["extracted"] == 0
    assert coverage["witness"]["kind"] in {"empty", "vdim"}

    request, candidate, bundle, logical_name = _empty_inputs(
        parent_execution, parent_reference, coverage, witness_raw)
    assert candidate["body"]["proposal_bindings"] == []
    assert candidate["body"]["coverage_route"] == (
        "replayed_hexagon_empty_witness")
    execution = COVERAGE.execute_empty_locus(
        request, bundle, parent_execution, candidate,
        witness_bytes_by_logical_name={logical_name: witness_raw})
    receipt = execution.receipt
    RECEIPT.validate_scoped(receipt)
    body = receipt["body"]
    assert body["outcome"] == "PROVED"
    assert body["verification_scope"] == "declared_empty_locus"
    assert body["parent_receipt_ids"] == [parent_receipt["receipt_id"]]
    assert [row["cost_class"] for row in body["predicate_plan"]] == [
        "C0_contract_bytes", "C8_set_claims"]
    kernel_ids = [
        artifact_id for artifact_id in execution.artifact_ids
        if artifact_id.startswith(
            "scalar-braiding-coverage-kernel-sha256-")]
    assert len(kernel_ids) == 1
    kernel = CI.loads_exact_json(
        execution.artifact_bytes(kernel_ids[0]).decode("utf-8"))
    assert kernel["coverage_route"] == "replayed_hexagon_empty_witness"
    assert kernel["solution_family_coverage_replayed"] is True
    assert kernel["fusion_validity_recomputed"] is False
    assert kernel["braided_child_validity_recomputed"] is False
    assert kernel["exact_equivalence_computed"] is False
    assert kernel["global_quotient_computed"] is False

    # Production enumeration keeps the solver's zero-member normal-return
    # bundle immutable.  Its independent post-archive emptiness candidate is
    # bound directly by the C8 receipt, never spliced into producer history.
    enumeration_request = COMPLETION.build_request(
        query_kind="enumerate_declared_finite_solution_domain",
        target_profile="braided-fusion-category-validity@v1",
        presentation_profile="complete-exact-nfr-presentation@v1",
        input_artifacts=[parent_reference, parent_receipt_reference],
        exact_coordinate_domain=parent_reference,
        solver_route_profile=(
            "scalar-hexagon-enumeration-normal-return-batch@v1"),
        equivalence_profile="joint-fr-equivalence@v1",
        source_mode="synthetic_regression")
    enumeration_bundle = COMPLETION.build_bundle(
        request=enumeration_request,
        execution_outcome="COMPLETED",
        proposals=[], certificate_candidates=[], resume_frontiers=[],
        raw_engine_candidates_seen=0,
        complete_presentations_materialized=0,
        all_raw_candidate_dispositions_accounted=True)
    enumeration_candidate = COVERAGE.build_candidate(
        enumeration_request, parent_reference, parent_receipt, [], coverage,
        {logical_name: witness_raw}, empty_locus=True)
    with tempfile.TemporaryDirectory(
            prefix="autotqft-vec-s3-postarchive-empty-") as temporary:
        frozen_candidate_raw, frozen_witnesses = _persist_candidate(
            temporary, enumeration_candidate, {logical_name: witness_raw})
        frozen_candidate = COVERAGE.loads_candidate(
            frozen_candidate_raw)
        rejects(lambda: COVERAGE.execute_family_coverage(
            enumeration_bundle, witness_bytes_by_logical_name=frozen_witnesses),
            "an empty bundle as nonempty R coverage")
        postarchive_execution = COVERAGE.execute_empty_locus(
            enumeration_request, enumeration_bundle, parent_execution, frozen_candidate,
            witness_bytes_by_logical_name=frozen_witnesses)
        _empty_contract_controls(
            enumeration_request, enumeration_bundle, parent_execution, frozen_candidate, frozen_witnesses)
        changed_request = COMPLETION._mint(COMPLETION.REQUEST_SCHEMA, {
            **enumeration_request["body"], "presentation_profile": "unrelated-matrix-profile@v1"})
        rejects(lambda: COVERAGE.build_candidate(changed_request, parent_reference, parent_receipt,
            [], coverage, {logical_name: witness_raw}, empty_locus=True),
            "an empty scalar candidate claiming another presentation profile")
        object_path = os.path.join(temporary, "candidate.json")
        with open(object_path, "r+b") as handle:
            first = handle.read(1)
            handle.seek(0)
            handle.write(b"X" if first != b"X" else b"Y")
            handle.flush()
            os.fsync(handle.fileno())
        rejects(
            lambda: COVERAGE.loads_candidate(
                FILES.read_regular(Path(object_path))),
            "corrupt retained post-archive empty candidate bytes")
    assert postarchive_execution.receipt["body"]["outcome"] == "PROVED"
    assert postarchive_execution.receipt["body"]["subject"][
        "artifact_schema"] == COMPLETION.BUNDLE_SCHEMA
    assert execution.receipt["body"]["subject"]["artifact_schema"] == (
        COMPLETION.BUNDLE_SCHEMA)
    _empty_contract_controls(request, bundle, parent_execution, candidate,
                             {logical_name: witness_raw})

    parent_receipt_raw = parent_execution.artifact_bytes(
        parent_receipt["receipt_id"])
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
    # Both query forms retain their original bundle and exact parent join;
    # neither needs another proof or runtime observation for set accounting.
    legacy_partition = QUOTIENT.terminal_braiding_partition(
        resolved_fusion_family, [], [execution])
    assert legacy_partition["terminal_domains"][0]["terminal_kind"] == "empty_locus"
    partition = QUOTIENT.terminal_braiding_partition(
        resolved_fusion_family, [], [postarchive_execution])
    assert partition["scientific_verdict"] == "NONE"
    assert partition["terminal_domains"][0][
        "terminal_kind"] == "empty_locus"
    assert partition["positive_braided_family"] is None
    assert partition["global_joint_quotient_receipt"] is None
    rejects(lambda: QUOTIENT.terminal_braiding_partition(
        resolved_fusion_family, [], [execution, postarchive_execution]),
        "distinct terminal receipts both assigned to the same F parent")
    rejects(lambda: QUOTIENT.terminal_braiding_partition(
        resolved_fusion_family, [], [postarchive_execution], execution),
        "an all-empty family carrying a positive quotient")
    for original in (execution, postarchive_execution):
        with patch("subprocess.Popen", side_effect=AssertionError("terminal accounting launched algebra")):
            QUOTIENT.terminal_braiding_partition(resolved_fusion_family, [], [original])
        bound = original.receipt["body"]["execution_trace"][0]["evidence_artifacts"]
        for reference in bound:
            def remove_binding(body):
                body["execution_trace"][0]["evidence_artifacts"] = [
                    row for row in bound if row != reference]
            altered = RECEIPT.ReceiptEvidence(
                _remint(original.receipt, remove_binding, refresh_reuse_key=True),
                ((key, original.artifact_bytes(key)) for key in original.artifact_ids))
            # The bundle remains independently bound as the receipt subject.
            if reference == original.receipt["body"]["subject"]:
                continue
            rejects(lambda: QUOTIENT.terminal_braiding_partition(resolved_fusion_family, [], [altered]),
                    "an empty terminal missing one exact original premise binding")
        for mutation in (
                lambda value: value.update(outcome="UNRESOLVED"),
                lambda value: value.update(coverage_route="trivial"),
                lambda value: value.update(solution_family_coverage_replayed=False)):
            changed = changed_kernel_evidence(original, COVERAGE.KERNEL_SCHEMA, mutation)
            rejects(lambda: QUOTIENT.terminal_braiding_partition(
                resolved_fusion_family, [], [changed]),
                "a reminted positive empty-locus receipt with a contradictory kernel")
    rejects(lambda: QUOTIENT.terminal_braiding_partition(
        resolved_fusion_family, [], [partition]),
        "a checked partition substituted for an emptiness proof")
    rejects(
        lambda: QUOTIENT.terminal_braiding_partition(
            resolved_fusion_family, [], [
                postarchive_execution, postarchive_execution]),
        "two terminal empty-locus receipts for one F parent")

    tampered_witness = CI.loads_exact_json(witness_raw.decode("utf-8"))
    tampered_witness["claim"]["vdim"] = 1
    tampered_raw = CI.canonical_bytes(tampered_witness)
    tampered_coverage = copy.deepcopy(coverage)
    tampered_coverage["witness"]["sha256"] = hashlib.sha256(
        tampered_raw).hexdigest()
    bad_request, bad_candidate, bad_bundle, bad_name = _empty_inputs(
        parent_execution, parent_reference, tampered_coverage, tampered_raw)
    bad_execution = COVERAGE.execute_empty_locus(
        bad_request, bad_bundle, parent_execution, bad_candidate,
        witness_bytes_by_logical_name={bad_name: tampered_raw})
    assert bad_execution.receipt["body"]["outcome"] == "UNRESOLVED"

    rejects(lambda: pickle.dumps(execution), "a serializable execution")

    # Exercise the actual production boundary from a causal, archived F
    # parent through a real zero-member R solver return.  The known strict
    # associator is injected only as an authority-free producer candidate;
    # C4 still verifies it independently before the real R producer launches.
    with tempfile.TemporaryDirectory(
            prefix="autotqft-vec-s3-causal-empty-") as causal_directory:
        n_only = copy.deepcopy(parent_document)
        n_only["F"] = {}
        n_only["R"] = {}
        n_raw = CI.canonical_bytes(n_only)
        n_reference = REFERENCE.build(
            "causal-empty-vec-s3-n",
            "complete-exact-n-presentation@v1", n_raw)
        producer_output = {
            "schema": ADAPTER.CATEGORY_OUTPUT_SCHEMA,
            "authority": ADAPTER._OUTPUT_AUTHORITY,
            "mode": "fusion",
            "execution_outcome": "COMPLETED",
            "detail": (
                "authority-free strict Vec(S3) associator candidate for the "
                "causal empty-R integration control"),
            "raw_engine_candidates_seen": 1,
            "complete_presentations": [{
                "origin_id": "vec-s3-control/strict-associator",
                "spec": copy.deepcopy(parent_document),
            }],
            "scientific_verdict": "NONE",
            "solution_family_exhaustion_authority": False,
            "empty_locus_authority": False,
            "exact_equivalence_authority": False,
            "category_identity_authority": False,
            "admission_authority": False,
            "writer_authority": False,
            "product_authority": False,
        }
        original_driver = ADAPTER.run_category_driver

        def strict_parent_proposer(
                mode, input_raw, _environment, *, launch_observer=None):
            assert mode == "fusion"
            assert input_raw == n_raw
            assert callable(launch_observer)
            launch_observer()
            return copy.deepcopy(producer_output)

        ADAPTER.run_category_driver = strict_parent_proposer
        try:
            causal_parent_attempt = ATTEMPT.supervise_scalar_fusion(
                n_reference, n_raw, base_directory=causal_directory,
                attempt_nonce="vec-s3-parent-0001", invocation_ordinal=1,
                source_mode="synthetic_regression")
        finally:
            ADAPTER.run_category_driver = original_driver
        assert len(causal_parent_attempt.proposal_ids) == 1
        causal_parent = causal_parent_attempt.verify_one(
            causal_parent_attempt.proposal_ids[0])
        assert causal_parent.receipt["body"]["outcome"] == "PROVED"

        causal_r_attempt = ATTEMPT.supervise_scalar_braiding(
            causal_parent, base_directory=causal_directory,
            attempt_nonce="vec-s3-r-family-0001", invocation_ordinal=2,
            source_mode="synthetic_regression", full_domain=True)
        assert causal_r_attempt.proposal_ids == ()
        causal_r_state = ATTEMPT._open_completed_attempt_state(
            causal_directory, causal_r_attempt.attempt_id,
            causal_r_attempt.batch_manifest_id)
        causal_r_bundle = causal_r_state["batch_state"]["batch"].bundle
        assert causal_r_bundle["body"]["proposals"] == []
        assert causal_r_bundle["body"]["certificate_candidates"] == []
        zero_accounting = causal_r_bundle["body"][
            "materialization_accounting"]
        assert zero_accounting == {
            "raw_engine_candidates_seen": 0,
            "complete_presentations_materialized": 0,
            "distinct_complete_presentations": 0,
            "byte_duplicate_materializations": 0,
            "emitted_distinct_proposals": 0,
            "all_materialized_complete_presentations_accounted": True,
            "all_raw_candidate_dispositions_accounted": True,
        }

        causal_candidate, causal_witnesses = (
            ATTEMPT.propose_archived_scalar_braiding_coverage_candidate(
                causal_r_attempt, causal_parent))
        candidate_directory = os.path.join(
            causal_directory, "empty-candidate")
        causal_candidate_raw, frozen_causal_witnesses = _persist_candidate(
            candidate_directory, causal_candidate, causal_witnesses)
        causal_request = causal_r_state["request"]
        original_bundle_raw = CI.canonical_bytes(causal_r_bundle)
        rejects(lambda: COVERAGE.execute_empty_locus(
            causal_request, causal_r_bundle, parent_execution, causal_candidate,
            witness_bytes_by_logical_name=frozen_causal_witnesses),
            "another positive F parent substituted at the post-archive C8 boundary")
        causal_empty_execution = COVERAGE.execute_empty_locus(
            causal_request, causal_r_bundle, causal_parent.execution,
            COVERAGE.loads_candidate(causal_candidate_raw),
            witness_bytes_by_logical_name=frozen_causal_witnesses)
        assert causal_empty_execution.receipt["body"]["outcome"] == "PROVED"
        assert causal_empty_execution.receipt["body"]["subject"][
            "artifact_schema"] == COMPLETION.BUNDLE_SCHEMA
        assert CI.canonical_bytes(causal_r_bundle) == original_bundle_raw

        causal_parent_reference = causal_parent.receipt["body"]["subject"]
        causal_parent_raw = causal_parent.execution.artifact_bytes(
            causal_parent_reference["artifact_id"])
        causal_parent_receipt_raw = causal_parent.execution.artifact_bytes(
            causal_parent.receipt["receipt_id"])
        causal_family = DOMAIN.build_frozen_parent_family(
            "fusion-category-validity@v1", [{
                "subject_reference": causal_parent_reference,
                "subject_bytes": causal_parent_raw,
                "receipt": causal_parent.receipt,
            }])
        resolved_causal_family = DOMAIN.resolve_frozen_parent_family(
            causal_family,
            subject_bytes_by_id={
                causal_parent_reference["artifact_id"]: causal_parent_raw},
            receipt_bytes_by_id={
                causal_parent.receipt["receipt_id"]:
                    causal_parent_receipt_raw})
        causal_partition = QUOTIENT.terminal_braiding_partition(
            resolved_causal_family, [], [causal_empty_execution])
        assert causal_partition["terminal_domains"][0]["terminal_kind"] == "empty_locus"
    rejects(
        lambda: COVERAGE.build_candidate(
            request, parent_reference, parent_receipt, [], coverage,
            {logical_name: witness_raw}),
        "an empty locus through the positive-family builder")
    for selection in (None, 0, 1, "empty"):
        rejects(
            lambda: COVERAGE.build_candidate(
                request, parent_reference, parent_receipt, [], coverage,
                {logical_name: witness_raw}, empty_locus=selection),
            "a non-boolean empty profile")
    rejects(
        lambda: COVERAGE.build_candidate(
            request, parent_reference, parent_receipt, [parent_reference], coverage,
            {logical_name: witness_raw}, empty_locus=True),
        "a nonempty point set in the empty profile")
    rejects(
        lambda: COVERAGE.execute_empty_locus(
            request, bundle, parent_execution, candidate,
            witness_bytes_by_logical_name={}),
        "missing exact witness bytes")
    print(
        "solver_verifier_scalar_braiding_empty_test: proved Vec(S3) has no "
        "scalar R child by fresh complete-hexagon replay, rejected a tampered "
        "claim, distinguished direct embedded and production post-archive "
        "empty-candidate provenance, closed a real causal zero-member R "
        "solver/archive/C8/accounting chain, rejected a corrupt candidate "
        "file, retained only the F-parent dependency, and invoked no child, "
        "quotient, identity, or writer authority; complete terminal-domain "
        "accounting also closed without another receipt")


if __name__ == "__main__":
    main()
