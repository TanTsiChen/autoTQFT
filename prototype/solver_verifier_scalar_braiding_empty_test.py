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

from autotqft.evidence import exact_json as CI
import solver_verifier_braiding_domain_accounting as ACCOUNTING
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_contract as CONTRACT
from solver_verifier_contract_test import changed_kernel_evidence
import solver_verifier_solution_domain as DOMAIN
import solver_verifier_frozen_family as FAMILY
from autotqft.verification import closed_object as OBJECT
import solver_verifier_proposal_adapters as ADAPTER
import solver_verifier_scalar_braiding_coverage as COVERAGE
import solver_verifier_scalar_braiding_quotient as R_QUOTIENT
import solver_verifier_scalar_fusion_quotient as F_QUOTIENT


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
    COVERAGE.loads_exact_scalar_braiding_coverage_candidate(raw)
    return raw, {name: FILES.read_regular(root / name) for name in witnesses}


def _empty_inputs(parent_execution, parent_reference, coverage, witness_raw):
    parent_receipt = parent_execution.receipt
    parent_receipt_reference = CONTRACT.document_reference(parent_receipt)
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
    candidate = COVERAGE.build_scalar_braiding_coverage_candidate(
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
    parent_reference = CONTRACT.artifact_reference(
        "scalar-braiding-empty-vec-s3-f-parent",
        "complete-exact-nf-presentation@v1", parent_raw)
    parent_execution = OBJECT.execute_closed_presentation(
        parent_reference, parent_raw, "fusion_category")
    parent_receipt = parent_execution.receipt
    assert parent_receipt["body"]["outcome"] == "PROVED"
    parent_receipt_reference = CONTRACT.document_reference(parent_receipt)
    assert coverage["dim"] == -1
    assert coverage["vdim"] == 0
    assert coverage["extracted"] == 0
    assert coverage["witness"]["kind"] in {"empty", "vdim"}

    request, candidate, bundle, logical_name = _empty_inputs(
        parent_execution, parent_reference, coverage, witness_raw)
    assert candidate["body"]["proposal_bindings"] == []
    assert candidate["body"]["coverage_route"] == (
        "replayed_hexagon_empty_witness")
    execution = COVERAGE.execute_scalar_braiding_empty_locus(
        request, bundle, parent_execution, candidate,
        witness_bytes_by_logical_name={logical_name: witness_raw})
    receipt = execution.receipt
    CONTRACT.validate_verification_receipt(receipt)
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
    # bound through a distinct portable C8 input, never spliced back into the
    # producer history.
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
    enumeration_candidate = COVERAGE.build_scalar_braiding_coverage_candidate(
        enumeration_request, parent_reference, parent_receipt, [], coverage,
        {logical_name: witness_raw}, empty_locus=True)
    with tempfile.TemporaryDirectory(
            prefix="autotqft-vec-s3-postarchive-empty-") as temporary:
        frozen_candidate_raw, frozen_witnesses = _persist_candidate(
            temporary, enumeration_candidate, {logical_name: witness_raw})
        frozen_candidate = COVERAGE.loads_exact_scalar_braiding_coverage_candidate(
            frozen_candidate_raw)
        empty_input = DOMAIN.build_empty_solution_domain_input(
            enumeration_request, enumeration_bundle, parent_execution,
            coverage_candidate_bytes=frozen_candidate_raw,
            coverage_candidate_binding=DOMAIN.POST_ARCHIVE_CANDIDATE,
            coverage_candidate_reference=COVERAGE.candidate_reference(
                frozen_candidate))
        resolved_empty_input = DOMAIN.resolve_empty_solution_domain_input(
            empty_input,
            request_bytes=CI.canonical_bytes(enumeration_request),
            bundle_bytes=CI.canonical_bytes(enumeration_bundle),
            parent_execution=parent_execution,
            coverage_candidate_bytes=frozen_candidate_raw)
        assert resolved_empty_input.c8_replay_readiness == DOMAIN.EMPTY_READY
        for quotient in (F_QUOTIENT,R_QUOTIENT):
            rejects(lambda: quotient._input_reference(resolved_empty_input),
                    "an empty-domain envelope relabelled as a quotient family")
        rejects(lambda: DOMAIN.loads_exact_solution_domain_family_input(
            CI.canonical_bytes(empty_input)), "an empty-domain input as a nonempty family")
        rejects(lambda: COVERAGE.execute_scalar_braiding_solution_family_coverage(
            resolved_empty_input,
            witness_bytes_by_logical_name=frozen_witnesses),
            "an empty-domain capability as nonempty R coverage")
        postarchive_execution = COVERAGE.execute_scalar_braiding_empty_locus(
            resolved_empty_input,
            witness_bytes_by_logical_name=frozen_witnesses)
        object_path = os.path.join(temporary, "candidate.json")
        with open(object_path, "r+b") as handle:
            first = handle.read(1)
            handle.seek(0)
            handle.write(b"X" if first != b"X" else b"Y")
            handle.flush()
            os.fsync(handle.fileno())
        rejects(
            lambda: COVERAGE.loads_exact_scalar_braiding_coverage_candidate(
                FILES.read_regular(Path(object_path))),
            "corrupt retained post-archive empty candidate bytes")
    assert postarchive_execution.receipt["body"]["outcome"] == "PROVED"
    assert postarchive_execution.receipt["body"]["subject"][
        "artifact_schema"] == DOMAIN.EMPTY_SCHEMA
    assert execution.receipt["body"]["subject"]["artifact_schema"] == (
        CONTRACT.BUNDLE_SCHEMA)
    rejects(
        lambda: DOMAIN.build_empty_solution_domain_input(
            enumeration_request, enumeration_bundle, parent_execution,
            coverage_candidate_bytes=frozen_candidate_raw,
            coverage_candidate_binding=DOMAIN.EMBEDDED_CANDIDATE,
            coverage_candidate_reference=COVERAGE.candidate_reference(
                frozen_candidate)),
        "an enumeration candidate relabelled as embedded producer output")

    parent_receipt_raw = parent_execution.artifact_bytes(
        parent_receipt["receipt_id"])
    fusion_family = FAMILY.build_frozen_parent_family(
        "fusion-category-validity@v1", [{
            "subject_reference": parent_reference,
            "subject_bytes": parent_raw,
            "receipt": parent_receipt,
        }])
    resolved_fusion_family = FAMILY.resolve_frozen_parent_family(
        fusion_family,
        subject_bytes_by_id={parent_reference["artifact_id"]: parent_raw},
        receipt_bytes_by_id={
            parent_receipt["receipt_id"]: parent_receipt_raw})
    # Keep the compatibility path mechanically replayable, but close the
    # production terminal accounting from the post-archive C8 receipt.  The
    # latter's subject is the typed empty-domain input rather than the legacy
    # producer bundle, so this detects any break in the new causal handoff.
    legacy_accounting_input = (
        ACCOUNTING.build_braiding_domain_accounting_input(
            resolved_fusion_family, [], [execution]))
    legacy_accounting_execution = (
        ACCOUNTING.execute_braiding_domain_accounting(
            legacy_accounting_input, resolved_fusion_family, [], [execution]))
    assert legacy_accounting_execution.receipt["body"]["outcome"] == "PROVED"
    accounting_input = ACCOUNTING.build_braiding_domain_accounting_input(
        resolved_fusion_family, [], [postarchive_execution])
    accounting_execution = ACCOUNTING.execute_braiding_domain_accounting(
        accounting_input, resolved_fusion_family, [], [postarchive_execution])
    accounting_receipt = accounting_execution.receipt
    CONTRACT.validate_verification_receipt(accounting_receipt)
    assert accounting_receipt["body"]["outcome"] == "PROVED"
    assert accounting_receipt["body"]["verification_scope"] == (
        "family_materialization_accounting")
    assert accounting_input["body"]["terminal_domains"][0][
        "terminal_kind"] == "empty_locus"
    assert accounting_input["body"]["positive_braided_family"] is None
    assert accounting_input["body"]["global_joint_quotient_receipt"] is None
    for original in (execution, postarchive_execution):
        for mutation in (
                lambda value: value.update(outcome="UNRESOLVED"),
                lambda value: value.update(coverage_route="trivial"),
                lambda value: value.update(solution_family_coverage_replayed=False)):
            changed = changed_kernel_evidence(original, COVERAGE.KERNEL_SCHEMA, mutation)
            rejects(lambda: ACCOUNTING.build_braiding_domain_accounting_input(
                resolved_fusion_family, [], [changed]),
                "a reminted positive empty-locus receipt with a contradictory kernel")
    rejects(lambda: ACCOUNTING.build_braiding_domain_accounting_input(
        resolved_fusion_family, [], [accounting_execution]),
        "accounting evidence substituted for an emptiness proof")
    rejects(
        lambda: ACCOUNTING.build_braiding_domain_accounting_input(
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
    bad_execution = COVERAGE.execute_scalar_braiding_empty_locus(
        bad_request, bad_bundle, parent_execution, bad_candidate,
        witness_bytes_by_logical_name={bad_name: tampered_raw})
    assert bad_execution.receipt["body"]["outcome"] == "UNRESOLVED"

    rejects(lambda: pickle.dumps(execution), "a serializable execution")
    rejects(
        lambda: pickle.dumps(accounting_execution),
        "a serializable accounting execution")
    rejects(
        lambda: pickle.dumps(legacy_accounting_execution),
        "a serializable legacy accounting execution")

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
        n_reference = CONTRACT.artifact_reference(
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
        original_driver = ADAPTER._run_category_driver

        def strict_parent_proposer(
                mode, input_raw, _environment, *, launch_observer=None):
            assert mode == "fusion"
            assert input_raw == n_raw
            assert callable(launch_observer)
            launch_observer()
            return copy.deepcopy(producer_output)

        ADAPTER._run_category_driver = strict_parent_proposer
        try:
            causal_parent_attempt = ATTEMPT.supervise_scalar_fusion(
                n_reference, n_raw, base_directory=causal_directory,
                attempt_nonce="vec-s3-parent-0001", invocation_ordinal=1,
                source_mode="synthetic_regression")
        finally:
            ADAPTER._run_category_driver = original_driver
        assert len(causal_parent_attempt.proposal_ids) == 1
        causal_parent = causal_parent_attempt.verify_one(
            causal_parent_attempt.proposal_ids[0])
        assert causal_parent.receipt["body"]["outcome"] == "PROVED"

        causal_r_attempt = ATTEMPT.supervise_scalar_braiding_family(
            causal_parent, base_directory=causal_directory,
            attempt_nonce="vec-s3-r-family-0001", invocation_ordinal=2,
            source_mode="synthetic_regression")
        assert causal_r_attempt.proposal_ids == ()
        causal_r_state = ATTEMPT._open_completed_attempt_state(
            causal_directory, causal_r_attempt.attempt_id,
            causal_r_attempt.terminal_manifest_id)
        causal_r_bundle = causal_r_state["batch_state"]["v1_bundle"]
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
        rejects(lambda: DOMAIN.build_empty_solution_domain_input(
            causal_request, causal_r_bundle, parent_execution,
            coverage_candidate_bytes=causal_candidate_raw,
            coverage_candidate_binding=DOMAIN.POST_ARCHIVE_CANDIDATE,
            coverage_candidate_reference=COVERAGE.candidate_reference(causal_candidate)),
            "another positive F parent substituted at the post-archive C8 boundary")
        causal_empty_input = DOMAIN.build_empty_solution_domain_input(
            causal_request, causal_r_bundle, causal_parent.execution,
            coverage_candidate_bytes=causal_candidate_raw,
            coverage_candidate_binding=DOMAIN.POST_ARCHIVE_CANDIDATE,
            coverage_candidate_reference=COVERAGE.candidate_reference(causal_candidate))
        resolved_causal_empty = DOMAIN.resolve_empty_solution_domain_input(
            causal_empty_input, request_bytes=CI.canonical_bytes(causal_request),
            bundle_bytes=CI.canonical_bytes(causal_r_bundle),
            parent_execution=causal_parent.execution,
            coverage_candidate_bytes=causal_candidate_raw)
        causal_empty_execution = COVERAGE.execute_scalar_braiding_empty_locus(
            resolved_causal_empty,
            witness_bytes_by_logical_name=frozen_causal_witnesses)
        assert causal_empty_execution.receipt["body"]["outcome"] == "PROVED"
        assert causal_empty_execution.receipt["body"]["subject"][
            "artifact_schema"] == DOMAIN.EMPTY_SCHEMA
        assert CI.canonical_bytes(causal_r_bundle) == original_bundle_raw

        causal_parent_reference = causal_parent.receipt["body"]["subject"]
        causal_parent_raw = causal_parent.execution.artifact_bytes(
            causal_parent_reference["artifact_id"])
        causal_parent_receipt_raw = causal_parent.execution.artifact_bytes(
            causal_parent.receipt["receipt_id"])
        causal_family = FAMILY.build_frozen_parent_family(
            "fusion-category-validity@v1", [{
                "subject_reference": causal_parent_reference,
                "subject_bytes": causal_parent_raw,
                "receipt": causal_parent.receipt,
            }])
        resolved_causal_family = FAMILY.resolve_frozen_parent_family(
            causal_family,
            subject_bytes_by_id={
                causal_parent_reference["artifact_id"]: causal_parent_raw},
            receipt_bytes_by_id={
                causal_parent.receipt["receipt_id"]:
                    causal_parent_receipt_raw})
        causal_accounting_input = (
            ACCOUNTING.build_braiding_domain_accounting_input(
                resolved_causal_family, [], [causal_empty_execution]))
        causal_accounting = ACCOUNTING.execute_braiding_domain_accounting(
            causal_accounting_input, resolved_causal_family, [],
            [causal_empty_execution])
        assert causal_accounting.receipt["body"]["outcome"] == "PROVED"
    rejects(
        lambda: COVERAGE.build_scalar_braiding_coverage_candidate(
            request, parent_reference, parent_receipt, [], coverage,
            {logical_name: witness_raw}),
        "an empty locus through the positive-family builder")
    for selection in (None, 0, 1, "empty"):
        rejects(
            lambda: COVERAGE.build_scalar_braiding_coverage_candidate(
                request, parent_reference, parent_receipt, [], coverage,
                {logical_name: witness_raw}, empty_locus=selection),
            "a non-boolean empty profile")
    rejects(
        lambda: COVERAGE.build_scalar_braiding_coverage_candidate(
            request, parent_reference, parent_receipt, [parent_reference], coverage,
            {logical_name: witness_raw}, empty_locus=True),
        "a nonempty point set in the empty profile")
    rejects(
        lambda: COVERAGE.execute_scalar_braiding_empty_locus(
            request, bundle, parent_execution, candidate,
            witness_bytes_by_logical_name={}),
        "missing exact witness bytes")
    print(
        "solver_verifier_scalar_braiding_empty_test: proved Vec(S3) has no "
        "scalar R child by fresh complete-hexagon replay, rejected a tampered "
        "claim, distinguished legacy embedded and production post-archive "
        "empty-candidate provenance, closed a real causal zero-member R "
        "solver/archive/C8/accounting chain, rejected a corrupt candidate "
        "file, retained only the F-parent dependency, and invoked no child, "
        "quotient, identity, or writer authority; receipt-only terminal-domain "
        "accounting also closed")


if __name__ == "__main__":
    main()
