"""Complete finite F/R chains: atlas, main slice and an actual empty R return.

All cases use the same production archive/verification boundary. Distinct
mathematical routes keep their own exact checks; no fixture supplies authority.
"""

import copy
import hashlib
import os
from pathlib import Path
import pickle
import subprocess
import tempfile
from unittest.mock import patch

from autotqft.completion import contract as COMPLETION, scalar as ADAPTER
from autotqft.evidence import exact_json as CI, files as FILES, reference as REFERENCE
from autotqft.evidence import scalar_batch as ARCHIVE
from autotqft.identity import scalar_quotient as QUOTIENT
from autotqft.search import scalar_attempt as ATTEMPT
from autotqft.search.scalar_attempt_test import run_synthetic, scalar_output
from autotqft.verification import closed_object as OBJECT, local_batch as LOCAL
from autotqft.verification import receipt as RECEIPT, scalar_coverage as C8
from autotqft.verification.scalar_coverage_test import (
    _kernel, _premise_controls, _retained_controls, rejects)
from solver_verifier_contract_test import changed_kernel_evidence, _remint


def _family(verified):
    return RECEIPT.SuppliedParents(verified[0].receipt["body"]["proposition_profile"], [
        dict(subject_reference=row.receipt["body"]["subject"], receipt=row.receipt,
             subject_bytes=row.execution.artifact_bytes(row.proposal_id)) for row in verified])


def _covered(attempt, coverage, count, *, parent=None, environment=None):
    """One lossless normal return, all positive members, and one C8 execution."""
    with patch("subprocess.Popen", side_effect=AssertionError("archive read launched algebra")):
        batch = attempt.reopen_proposal_batch()
    assert batch.bundle["body"]["scientific_verdict"] == "NONE"
    assert len(batch.proposal_ids) == count
    if parent is None:
        candidates = batch.bundle["body"]["certificate_candidates"]
        assert len(candidates) == 1 and candidates[0]["scientific_authority"] is False
        candidate = coverage.loads_candidate(batch.artifact_bytes(candidates[0]["artifact"]["artifact_id"]))
        witnesses = {row["logical_name"]: batch.artifact_bytes(row["artifact"]["artifact_id"])
                     for row in candidate["body"]["witness_artifacts"]}
    else:
        assert batch.bundle["body"]["certificate_candidates"] == []
        candidate, witnesses = ATTEMPT.propose_archived_scalar_braiding_coverage_candidate(
            attempt, parent, environment=environment)
    assert candidate["body"]["scientific_verdict"] == "NONE"
    refs = [row["proposal_artifact"] for row in candidate["body"]["proposal_bindings"]]
    assert len(refs) == count
    inputs = dict(request=batch.request, bundle=batch.bundle, candidate=candidate,
        proposal_bytes_by_id={ref["artifact_id"]: batch.artifact_bytes(ref["artifact_id"]) for ref in refs},
        disposition_receipts_by_proposal_id={}, request_domain_bytes_by_id={
            ref["artifact_id"]: batch.artifact_bytes(ref["artifact_id"])
            for ref in batch.request["body"]["input_artifacts"]})
    with patch("subprocess.Popen", side_effect=AssertionError("unproved objects reached C8 algebra")):
        rejects(lambda: coverage.execute_family_coverage(**inputs, witness_bytes_by_logical_name=witnesses),
                "coverage before object verification")
    if parent is None:
        first = LOCAL.verify_one_proposal(batch, batch.proposal_ids[0], environment=environment)
        assert first.receipt["body"]["outcome"] == "PROVED"
        assert first.receipt["body"]["proposition_profile"] == "fusion-category-validity@v1"
        assert first.receipt["body"]["subject"] == batch.proposal(batch.proposal_ids[0])[0]
        with patch.object(LOCAL.OBJECT, "execute_closed_presentation",
                          side_effect=AssertionError("wrong-parent F reached verification")):
            rejects(lambda: LOCAL.verify_one_proposal(batch, batch.proposal_ids[0],
                parent_execution=first, environment=environment), "an F proposal carrying a parent")
    verified = attempt.verify_many(parent_verification=parent, environment=environment)
    assert all(row.receipt["body"]["outcome"] == "PROVED" for row in verified)
    if parent is not None:
        for row in verified:
            assert [item["cost_class"] for item in row.receipt["body"]["predicate_plan"]] == [
                "C0_contract_bytes", "C0_contract_bytes", "C5_child_profile"]
    inputs["disposition_receipts_by_proposal_id"] = {row.proposal_id: row.receipt for row in verified}
    _premise_controls(coverage, inputs)
    changed = dict(witnesses)
    if changed:
        changed[next(iter(changed))] += b"\n"
        with patch("subprocess.Popen", side_effect=AssertionError("changed witness reached algebra")):
            rejects(lambda: coverage.execute_family_coverage(**inputs, witness_bytes_by_logical_name=changed),
                    "changed witness bytes")
        if parent is None:
            rejects(lambda: coverage.build_candidate(batch.request, refs, candidate["body"]["coverage"], changed),
                    "noncanonical witness bytes")
    execution = coverage.execute_family_coverage(
        **inputs, witness_bytes_by_logical_name=witnesses, environment=environment)
    assert execution.receipt["body"]["outcome"] == "PROVED"
    RECEIPT.validate_scoped(execution.receipt)
    _retained_controls(coverage, execution, inputs)
    kernel = _kernel(execution, "scalar-" + coverage._kind + "-coverage-kernel-sha256-")
    assert kernel["coverage_route"] == candidate["body"]["coverage_route"]
    for field in (*coverage._validity_fields, "exact_equivalence_computed", "global_quotient_computed"):
        assert kernel[field] is False
    return batch, verified, execution, kernel


def _quotient(kind, execution, verified, groups, environment, expected_orbits=None):
    proof = (QUOTIENT.execute_scalar_fusion_global_quotient(execution, environment=environment)
             if kind == "fusion" else QUOTIENT.execute_scalar_braiding_global_quotient(
                 _family(verified), groups, environment=environment))
    RECEIPT.validate_scoped(proof.receipt)
    body = proof.receipt["body"]
    assert body["outcome"] == "PROVED" and body["verification_scope"] == "global_presentation_quotient"
    assert [row["cost_class"] for row in body["predicate_plan"]] == [
        "C0_contract_bytes", "C7_identity_equivalence", "C8_set_claims"]
    candidate_id, = [key for key in proof.artifact_ids
                    if key.startswith("scalar-" + kind + "-quotient-candidate-sha256-")]
    candidate = QUOTIENT.loads_candidate(kind, proof.artifact_bytes(candidate_id))
    assert candidate["body"]["scientific_verdict"] == "NONE"
    assert candidate["body"]["global_quotient_authority"] is False
    kernel = _kernel(proof, "scalar-" + kind + "-global-quotient-kernel-sha256-")
    assert kernel["outcome"] == "PROVED" and kernel["global_quotient_replayed"] is True
    assert kernel["quotient"] == candidate["body"]["quotient_claim"]
    check = "complete_membership_relation_replayed" if kind == "fusion" else "complete_joint_membership_relation_replayed"
    assert kernel["checks"][check] is True
    fields = ("object_validity_recomputed", "solution_family_coverage_recomputed") if kind == "fusion" else (
        "fusion_validity_recomputed", "braided_child_validity_recomputed", "per_parent_coverage_recomputed")
    assert all(kernel[field] is False for field in (*fields, "pairwise_object_verification_invoked", "category_identity_computed"))
    if kind == "fusion":
        assert body["parent_receipt_ids"] == sorted({execution.receipt["receipt_id"],
                                                    *[row.receipt["receipt_id"] for row in verified]})
    if expected_orbits is not None:
        assert len(kernel["quotient"]["orbits"]) == expected_orbits
    return proof


def check_finite(method, *, directory, environment, proposal_session=None):
    main_slice = method == "main_slice"
    label = "FIBONACCI_SV_C8_MAIN" if main_slice else "VEC_Z2_SV_C8_ATLAS"
    x = "t" if main_slice else "x"
    document = dict(schema="spec@v3", indexing="scalar@v1", ring=label, cat="", labels=["1", x], unit="1",
        N=[["1", "1", "1", 1], ["1", x, x, 1], [x, "1", x, 1], [x, x, "1", 1]],
        F={}, R={}, unrecognised=[], multiplicity_free=True)
    if main_slice:
        document["N"].append([x, x, x, 1])
    raw = CI.canonical_bytes(document)
    reference = REFERENCE.build("finite-f-domain", "complete-exact-n-presentation@v1", raw)
    attempt = ATTEMPT.supervise_scalar_fusion(reference, raw, base_directory=directory,
        attempt_nonce=method, invocation_ordinal=1, environment=environment,
        source_mode="synthetic_regression", full_domain=True, coverage_method=method,
        proposal_session=proposal_session)
    batch, verified, execution, kernel = _covered(attempt, C8.FUSION, 2, environment=environment)
    expected_route = "main_slice_plus_empty_pivot_strata" if main_slice else "full_ideal_child_chart_atlas"
    assert kernel["coverage_route"] == expected_route
    checks = ("main_slice_count_replayed", "every_proposal_is_in_replayed_main_slice",
              "strata_manifest_is_exact_pivot_cover", "every_pivot_zero_stratum_replayed_empty") if main_slice else (
        "full_atlas_replayed", "every_proposal_has_one_replayed_chart",
        "proposal_count_equals_every_leaf_count", "solver_origin_manifest_recomputed")
    assert all(kernel["checks"][name] is True for name in checks)
    _quotient("fusion", execution, verified, [], environment, expected_orbits=2)

    # A main-slice normal return may preserve points without a closed cover.
    # The full-atlas producer has a different, complete-cover return contract.
    original = {key: batch.artifact_bytes(key) for key in batch.artifact_ids}
    output_id, = [key for key in batch.artifact_ids if batch.artifact_reference(key)["artifact_schema"] in {
        ADAPTER.CATEGORY_COVERAGE_OUTPUT_SCHEMA, ADAPTER.CATEGORY_ATLAS_OUTPUT_SCHEMA}]
    output = copy.deepcopy(CI.loads_exact_json(batch.artifact_bytes(output_id).decode()))
    output["coverage_candidate_payload"] = None
    output["detail"] = "synthetic unclosed cover; every returned point remains"
    prepared = ADAPTER.prepare_scalar_fusion(reference, raw, full_domain=True, coverage_method=method,
        environment=environment, source_mode="synthetic_regression")
    with patch("subprocess.Popen", side_effect=AssertionError("archive control launched algebra")):
        if main_slice:
            unclosed = ADAPTER.complete_scalar_return(prepared, output, {})
            assert unclosed.proposal_ids == batch.proposal_ids
            assert unclosed.bundle["body"]["certificate_candidates"] == []
            root = Path(directory, "unclosed-control")
            record = ARCHIVE.archive_batch(unclosed, root)
            assert ARCHIVE.load_archive_state(root, record["manifest_id"])["batch"].bundle == unclosed.bundle
        else:
            rejects(lambda: ADAPTER.complete_scalar_return(prepared, output, {}), "atlas return missing its cover")
        fallback = ADAPTER.prepare_scalar_fusion(reference, raw, full_domain=True,
            environment=environment, source_mode="synthetic_regression")
        assert fallback["mode"] == "fusion_atlas"
        assert (fallback["request"]["request_id"] != prepared["request"]["request_id"]) == main_slice
        unchanged = attempt.reopen_proposal_batch()
        assert original == {key: unchanged.artifact_bytes(key) for key in original}

    if not main_slice:
        groups, children = [], []
        for ordinal, parent in enumerate(verified, 2):
            r_attempt = ATTEMPT.supervise_scalar_braiding(parent, base_directory=directory,
                attempt_nonce="vec-z2-r-" + str(ordinal), invocation_ordinal=ordinal,
                environment=environment, source_mode="synthetic_regression", full_domain=True,
                proposal_session=proposal_session)
            _, r_verified, r_execution, r_kernel = _covered(
                r_attempt, C8.BRAIDING, 2, parent=parent, environment=environment)
            assert r_kernel["checks"]["fresh_hexagon_witness_replayed"] is True
            assert r_kernel["checks"]["distinct_root_count_equals_supplied_r_points"] is True
            groups.append(r_execution)
            children.extend(r_verified)
        proof = _quotient("braiding", None, children, groups, environment)
        with patch("subprocess.Popen", side_effect=AssertionError("partition read launched algebra")):
            partition = QUOTIENT.terminal_braiding_partition(_family(verified), groups, [], proof)
        assert len(partition["terminal_domains"]) == 2
    print("FINITE_COVERAGE_CHAIN_PASS", label, expected_route, "NF=2 F_orbits=2", flush=True)


def check_atlas():
    environment = dict(os.environ)
    environment.pop("AUTOTQFT_REPLAY_DEBUG", None)
    environment.update(AUTOTQFT_GLOBAL_F_COVERAGE="1", AUTOTQFT_GLOBAL_F_COMPLETENESS="0",
        AUTOTQFT_F_COVERAGE_ROUTE="full_ideal_atlas", AUTOTQFT_GLOBAL_BRAIDED_COMPLETENESS="1",
        AUTOTQFT_NOCAT_AUDIT="0", AUTOTQFT_C4_UNBOUNDED_FALLBACK="1")
    drivers = {"scientific_scalar_category_proposal_driver.jl",
               "scientific_scalar_braiding_count_candidate_driver.jl",
               "scientific_scalar_coverage_driver.jl", "scientific_scalar_quotient_driver.jl"}
    observed, proposals, quotients = set(), [], []
    start = subprocess.Popen
    def launch(command, *args, **kwargs):
        selected = drivers.intersection(os.path.basename(value) for value in command)
        if selected:
            if "scientific_scalar_category_proposal_driver.jl" in selected:
                assert "--session" in command and kwargs["stderr"].name.endswith("worker.stderr.log")
                proposals.append(command)
            else:
                assert kwargs["stderr"] is None, "ordinary native progress was discarded"
            observed.update(selected)
            if "scientific_scalar_quotient_driver.jl" in selected:
                quotients.append(command)
        return start(command, *args, **kwargs)
    with patch("subprocess.Popen", side_effect=launch), tempfile.TemporaryDirectory(
            prefix="autotqft-atlas-chain-") as directory, ADAPTER.CausalProposalCampaignSession(
                session_nonce="vec-z2-full-atlas-and-r", environment=environment) as session:
        check_finite("full_atlas", directory=directory, environment=environment, proposal_session=session)
        assert session.telemetry["request_count"] == 3
        assert session.telemetry["fusion_atlas_request_count"] == 1
        assert session.telemetry["braiding_request_count"] == 2
        progress = list(Path(directory).glob("attempt-*/operational/producer-progress.jsonl"))
        assert len(progress) == 3
        for path in progress:
            events = [CI.loads_exact_json(line) for line in path.read_text().splitlines()]
            assert events[0]["event_kind"] == "REQUEST_DISPATCHED"
            assert events[-1]["event_kind"] == "REQUEST_RESPONSE_RECEIVED"
            assert any(row["event_kind"] == "WORKER_PROGRESS" for row in events)
    assert observed == drivers and len(proposals) == 1
    assert len(quotients) == 2 and all("propose" not in command for command in quotients)


def _vec_s3():
    # An untrusted strict pointed associator, subsequently checked by full C4.
    permutations = [(1, 2, 3), (2, 1, 3), (1, 3, 2), (3, 2, 1), (2, 3, 1), (3, 1, 2)]
    labels = ["g" + str(i) for i in range(1, 7)]
    named = dict(zip(permutations, labels))
    multiply = {(a, b): named[tuple(left[i - 1] for i in right)]
                for a, left in zip(labels, permutations) for b, right in zip(labels, permutations)}
    f_table = {"|".join((a, b, c, multiply[multiply[a, b], c], multiply[a, b], multiply[b, c])):
               {"rat": [1, 1]} for a in labels[1:] for b in labels[1:] for c in labels[1:]}
    return dict(schema="spec@v3", indexing="scalar@v1", ring="VEC_S3_NONBRAIDED_CONTROL",
        cat="trivial-associator", labels=labels, unit=labels[0], F=f_table, R={},
        N=[[a, b, multiply[a, b], 1] for a in labels for b in labels],
        unrecognised=[], multiplicity_free=True)


def _empty_controls(request, bundle, parent, candidate, witnesses):
    original = CI.canonical_bytes(bundle)
    def check(changed_request=request, changed_bundle=bundle, changed_candidate=candidate):
        C8.BRAIDING.execute_empty_locus(changed_request, changed_bundle, parent, changed_candidate,
                                       witness_bytes_by_logical_name=witnesses)
    with patch.object(C8.BRAIDING, "_execute_coverage", side_effect=AssertionError("bad premise reached algebra")):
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
            rejects(lambda: check(changed_request, changed_bundle), "changed empty-domain " + field)
        for field, value in (("raw_engine_candidates_seen", 1), ("complete_presentations_materialized", 1),
                ("distinct_complete_presentations", 1), ("emitted_distinct_proposals", 1),
                ("all_raw_candidate_dispositions_accounted", False)):
            changed = COMPLETION._mint(COMPLETION.BUNDLE_SCHEMA, {**bundle["body"],
                "materialization_accounting": {**bundle["body"]["materialization_accounting"], field: value}})
            rejects(lambda: check(changed_bundle=changed), "nonzero or unfinished empty accounting")
        for certificates in ([], [dict(certificate_kind="empty_locus",
                artifact=C8.BRAIDING.candidate_reference(candidate), scientific_authority=False)]):
            if certificates != bundle["body"]["certificate_candidates"]:
                changed = COMPLETION._mint(COMPLETION.BUNDLE_SCHEMA, {
                    **bundle["body"], "certificate_candidates": certificates})
                rejects(lambda: check(changed_bundle=changed), "changed empty-candidate provenance")
        changed = COMPLETION._mint(COMPLETION.BUNDLE_SCHEMA, {**bundle["body"], "execution_outcome": "RESOURCE_STOPPED"})
        rejects(lambda: check(changed_bundle=changed), "unfinished empty return")
        rejects(lambda: check(changed_candidate={"untrusted": "not a proof"}), "arbitrary empty candidate")
    assert CI.canonical_bytes(bundle) == original


def check_empty():
    coverage = C8.BRAIDING
    with tempfile.TemporaryDirectory(prefix="autotqft-empty-chain-") as directory:
        document = _vec_s3()
        n_only = dict(document, F={}, R={})
        output = scalar_output(duplicate=False)
        output["complete_presentations"][0]["spec"] = document
        attempt = run_synthetic(directory, "vec-s3-parent", output, input_spec=n_only)
        parent = attempt.verify_one(attempt.proposal_ids[0])
        assert parent.receipt["body"]["outcome"] == "PROVED"
        parent_ref = parent.receipt["body"]["subject"]
        parent_raw = parent.execution.artifact_bytes(parent.proposal_id)
        parent_receipt_ref = RECEIPT.document_reference(parent.receipt, primary_only=False)
        r_attempt = ATTEMPT.supervise_scalar_braiding(parent, base_directory=directory,
            attempt_nonce="vec-s3-r", invocation_ordinal=2, source_mode="synthetic_regression", full_domain=True)
        with patch("subprocess.Popen", side_effect=AssertionError("empty archive read launched algebra")):
            batch = r_attempt.reopen_proposal_batch()
        request, bundle = batch.request, batch.bundle
        assert batch.proposal_ids == () and bundle["body"]["proposals"] == []
        assert bundle["body"]["certificate_candidates"] == []
        assert bundle["body"]["materialization_accounting"] == dict(raw_engine_candidates_seen=0,
            complete_presentations_materialized=0, distinct_complete_presentations=0,
            byte_duplicate_materializations=0, emitted_distinct_proposals=0,
            all_materialized_complete_presentations_accounted=True, all_raw_candidate_dispositions_accounted=True)
        candidate, witnesses = ATTEMPT.propose_archived_scalar_braiding_coverage_candidate(r_attempt, parent)
        claim = candidate["body"]["coverage"]
        assert (claim["dim"], claim["vdim"], claim["extracted"]) == (-1, 0, 0)
        assert claim["witness"]["kind"] in {"empty", "vdim"}
        name, = witnesses
        candidate_path = Path(directory, "empty-candidate.json")
        FILES.write_bytes_new(candidate_path, CI.canonical_bytes(candidate))
        for key, raw in witnesses.items():
            FILES.write_bytes_new(Path(directory, key), raw)
        candidate = coverage.loads_candidate(FILES.read_regular(candidate_path))
        witnesses = {key: FILES.read_regular(Path(directory, key)) for key in witnesses}
        rejects(lambda: coverage.execute_family_coverage(request, bundle, candidate,
            proposal_bytes_by_id={}, disposition_receipts_by_proposal_id={},
            request_domain_bytes_by_id={parent_ref["artifact_id"]: parent_raw,
                parent.receipt["receipt_id"]: CI.canonical_bytes(parent.receipt)},
            witness_bytes_by_logical_name=witnesses), "empty return as a nonempty family")
        changed_request = COMPLETION._mint(COMPLETION.REQUEST_SCHEMA, {
            **request["body"], "presentation_profile": "unrelated-matrix-profile@v1"})
        rejects(lambda: coverage.build_candidate(changed_request, parent_ref, parent.receipt, [], claim,
            witnesses, empty_locus=True), "scalar emptiness claiming another presentation profile")
        other_ref = REFERENCE.build("different-positive-parent", parent_ref["artifact_schema"], parent_raw)
        other = OBJECT.execute_closed_presentation(other_ref, parent_raw, "fusion_category")
        assert other.receipt["body"]["outcome"] == "PROVED"
        rejects(lambda: coverage.execute_empty_locus(request, bundle, other, candidate,
            witness_bytes_by_logical_name=witnesses), "another proved parent at the exact C8 join")

        # Retain both existing original-result protocols, using one real solver
        # witness. Embedded-candidate compatibility needs no separate producer.
        direct_request = COMPLETION.build_request(
            **COMPLETION.DIRECT_REQUEST_FIELDS["exact-scalar-hexagon-emptiness@v1"],
            input_artifacts=[parent_ref, parent_receipt_ref], exact_coordinate_domain=parent_ref,
            solver_route_profile="exact-scalar-hexagon-emptiness@v1", source_mode="synthetic_regression")
        direct_candidate = coverage.build_candidate(direct_request, parent_ref, parent.receipt, [], claim,
                                                    witnesses, empty_locus=True)
        direct_bundle = COMPLETION.build_bundle(request=direct_request, execution_outcome="COMPLETED",
            proposals=[], certificate_candidates=[dict(certificate_kind="empty_locus",
                artifact=coverage.candidate_reference(direct_candidate), scientific_authority=False)],
            resume_frontiers=[], raw_engine_candidates_seen=0, complete_presentations_materialized=0,
            all_raw_candidate_dispositions_accounted=True)
        executions = []
        for query, returned, proposed in ((request, bundle, candidate), (direct_request, direct_bundle, direct_candidate)):
            original = CI.canonical_bytes(returned)
            execution = coverage.execute_empty_locus(query, returned, parent.execution, proposed,
                                                     witness_bytes_by_logical_name=witnesses)
            _empty_controls(query, returned, parent.execution, proposed, witnesses)
            body = execution.receipt["body"]
            RECEIPT.validate_scoped(execution.receipt)
            assert body["outcome"] == "PROVED" and body["verification_scope"] == "declared_empty_locus"
            assert body["subject"]["artifact_schema"] == COMPLETION.BUNDLE_SCHEMA
            assert body["parent_receipt_ids"] == [parent.receipt["receipt_id"]]
            assert [row["cost_class"] for row in body["predicate_plan"]] == ["C0_contract_bytes", "C8_set_claims"]
            kernel = _kernel(execution, "scalar-braiding-coverage-kernel-sha256-")
            assert kernel["coverage_route"] == "replayed_hexagon_empty_witness"
            assert kernel["solution_family_coverage_replayed"] is True
            assert all(kernel[field] is False for field in ("fusion_validity_recomputed",
                "braided_child_validity_recomputed", "exact_equivalence_computed", "global_quotient_computed"))
            family = _family([parent])
            with patch("subprocess.Popen", side_effect=AssertionError("terminal accounting launched algebra")):
                partition = QUOTIENT.terminal_braiding_partition(family, [], [execution])
                assert partition["scientific_verdict"] == "NONE"
                assert partition["terminal_domains"][0]["terminal_kind"] == "empty_locus"
                assert partition["positive_braided_family"] is None and partition["global_joint_quotient_receipt"] is None
                bound = body["execution_trace"][0]["evidence_artifacts"]
                for reference in bound:
                    if reference == body["subject"]:
                        continue
                    changed = _remint(execution.receipt, lambda value: value["execution_trace"][0].update(
                        evidence_artifacts=[ref for ref in bound if ref != reference]), refresh_reuse_key=True)
                    altered = RECEIPT.ReceiptEvidence(changed,
                        ((key, execution.artifact_bytes(key)) for key in execution.artifact_ids))
                    rejects(lambda: QUOTIENT.terminal_braiding_partition(family, [], [altered]),
                            "empty terminal missing one original premise")
                for mutation in (lambda value: value.update(outcome="UNRESOLVED"),
                        lambda value: value.update(coverage_route="trivial"),
                        lambda value: value.update(solution_family_coverage_replayed=False)):
                    changed = changed_kernel_evidence(execution, coverage.KERNEL_SCHEMA, mutation)
                    rejects(lambda: QUOTIENT.terminal_braiding_partition(family, [], [changed]),
                            "positive empty receipt contradicting its kernel")
            assert CI.canonical_bytes(returned) == original
            executions.append(execution)
        for empty, quotient in ((executions, None), ([executions[0], executions[0]], None),
                                ([partition], None), ([executions[0]], executions[1])):
            rejects(lambda: QUOTIENT.terminal_braiding_partition(family, [], empty, quotient),
                    "duplicated empty domain, partition-as-proof or all-empty positive quotient")

        witness = CI.loads_exact_json(witnesses[name].decode())
        witness["claim"]["vdim"] = 1
        bad_raw = CI.canonical_bytes(witness)
        bad_claim = copy.deepcopy(claim)
        bad_claim["witness"]["sha256"] = hashlib.sha256(bad_raw).hexdigest()
        bad_candidate = coverage.build_candidate(request, parent_ref, parent.receipt, [], bad_claim,
                                                 {name: bad_raw}, empty_locus=True)
        bad = coverage.execute_empty_locus(request, bundle, parent.execution, bad_candidate,
                                           witness_bytes_by_logical_name={name: bad_raw})
        assert bad.receipt["body"]["outcome"] == "UNRESOLVED"
        with candidate_path.open("r+b") as handle:
            handle.write(b"X")
            handle.flush()
            os.fsync(handle.fileno())
        rejects(lambda: coverage.loads_candidate(FILES.read_regular(candidate_path)), "corrupt retained candidate")
        rejects(lambda: pickle.dumps(executions[0]), "serializable execution")
        for selection in (False, None, 0, 1, "empty"):
            rejects(lambda: coverage.build_candidate(request, parent_ref, parent.receipt, [], claim,
                witnesses, empty_locus=selection), "empty locus through a nonempty or non-Boolean profile")
        rejects(lambda: coverage.build_candidate(request, parent_ref, parent.receipt, [parent_ref], claim,
            witnesses, empty_locus=True), "nonempty points in the empty profile")
        rejects(lambda: coverage.execute_empty_locus(request, bundle, parent.execution, candidate,
            witness_bytes_by_logical_name={}), "missing empty witness bytes")
    print("EMPTY_COVERAGE_CHAIN_PASS Vec(S3) causal zero return, both retained protocols and all refusal controls", flush=True)


def main():
    if not (os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT")):
        print("scalar coverage integration: runtime unavailable; no scientific verdict")
        return
    check_atlas()
    with tempfile.TemporaryDirectory(prefix="autotqft-main-slice-chain-") as directory:
        check_finite("main_slice", directory=directory, environment=dict(os.environ))
    check_empty()
    print("scalar_coverage_integration_test: PASS complete atlas, main-slice and empty chains", flush=True)


if __name__ == "__main__":
    main()
