"""Complete scalar F/R coverage, quotient, archive and refusal controls."""

import copy
import os
from pathlib import Path
import pickle
import subprocess
import tempfile
from unittest.mock import patch

import closed_artifact_closure as CLOSURE
from closed_artifact_closure_test import archive_quotient_fixture
import solver_verifier_proposal_adapters as ADAPTER
from solver_verifier_contract_test import changed_kernel_evidence
import solver_verifier_solution_domain as DOMAIN
from autotqft.completion import contract as COMPLETION
from autotqft.evidence import exact_json as CI, reference as REFERENCE
from autotqft.identity import scalar_quotient as QUOTIENT
from autotqft.verification import closed_object as OBJECT, local_batch as CHILD
from autotqft.verification import receipt as RECEIPT, scalar_coverage as COVERAGE


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("scalar coverage accepted " + label)


def _remint(coverage, candidate, **changes):
    body = copy.deepcopy(candidate["body"])
    body.update(changes)
    return dict(schema=coverage.CANDIDATE_SCHEMA,
                canonicalizer=coverage.CANDIDATE_CANONICALIZER,
                digest_algorithm=coverage.CANDIDATE_DIGEST_ALGORITHM,
                candidate_id=coverage._candidate_id(body), body=body)


def _family(profile, reference, raw, receipt):
    manifest = DOMAIN.build_frozen_parent_family(profile, [{
        "subject_reference": reference, "subject_bytes": raw, "receipt": receipt}])
    return DOMAIN.resolve_frozen_parent_family(manifest,
        subject_bytes_by_id={reference["artifact_id"]: raw},
        receipt_bytes_by_id={receipt["receipt_id"]: CI.canonical_bytes(receipt)})


def _resolved(request, coverage, candidate, family, subjects, receipts, raw_by_id,
              domain_bytes, origin):
    """Use the real request/bundle/domain boundary for positives and mutations."""
    proposals = [{
        "proposal_artifact": ref, "origin_ids": [origin + str(index)],
        "coordinate_closure": "solver_asserted_complete_unverified",
        "verification_state": "NOT_YET_VERIFIED", "source_mode": "synthetic_regression",
    } for index, ref in enumerate(subjects, 1)]
    proposals.sort(key=lambda row: row["proposal_artifact"]["artifact_id"])
    bundle = COMPLETION.build_bundle(request=request, execution_outcome="COMPLETED",
        proposals=proposals, certificate_candidates=[{
            "certificate_kind": "solution_family_coverage",
            "artifact": coverage.candidate_reference(candidate), "scientific_authority": False}],
        resume_frontiers=[], raw_engine_candidates_seen=len(subjects),
        complete_presentations_materialized=len(subjects), all_raw_candidate_dispositions_accounted=True)
    raw = CI.canonical_bytes(candidate)
    declaration = DOMAIN.build_solution_domain_family_input(
        request, bundle, family, coverage_candidate_bytes=raw,
        disposition_receipts_by_proposal_id=receipts)
    return DOMAIN.resolve_solution_domain_family_input(declaration,
        request_bytes=CI.canonical_bytes(request), bundle_bytes=CI.canonical_bytes(bundle),
        resolved_positive_family=family, coverage_candidate_bytes=raw,
        proposal_bytes_by_id=raw_by_id,
        receipt_bytes_by_id={r["receipt_id"]: CI.canonical_bytes(r) for r in receipts.values()},
        request_domain_bytes_by_id=domain_bytes)


def _kernel(execution, prefix):
    ids = [key for key in execution.artifact_ids if key.startswith(prefix)]
    assert len(ids) == 1
    return CI.loads_exact_json(execution.artifact_bytes(ids[0]).decode("utf-8"))


def _archive_quotient(proposed, kind):
    with tempfile.TemporaryDirectory(prefix="autotqft-scalar-quotient-") as temporary:
        registry, manifest_id, reference = archive_quotient_fixture(proposed, temporary, kind=kind)
        loaded = CLOSURE.load_archive(temporary, manifest_id, registry)
        assert set(loaded.root_ids) == {reference["artifact_id"]}
        candidate = QUOTIENT.loads_candidate(kind, loaded.artifact_bytes(reference["artifact_id"]))
        assert candidate["body"]["exact_equivalence_authority"] is False
        directory = Path(temporary, "objects")
        path = sorted(p for p in directory.iterdir() if not p.name.startswith("."))[0]
        with path.open("r+b") as handle:
            first = handle.read(1)
            handle.seek(0)
            handle.write(b"X" if first != b"X" else b"Y")
            handle.flush()
            os.fsync(handle.fileno())
        rejects(lambda: CLOSURE.load_archive(temporary, manifest_id, registry),
                "a corrupt joint-quotient candidate archive" if kind == "braiding" else
                "a corrupt fusion-quotient candidate archive")
    assert candidate == proposed
    assert candidate["body"]["quotient_claim"] == {
        "route": "trivial", "gauge_classes": [[1]], "orbits": [[1]],
        "automorphisms": [["1"]], "membership_witnesses": [{
            "source_class": 1, "source": 1, "automorphism": 1, "target_class": 1, "target": 1}]}
    return candidate


def _negative_f_member(request, coverage, claim, family, subject, raw, receipt):
    # Generic accounting can retain a negative disposition, but scalar-F C8
    # must refuse a counted nondegenerate point that is not a proved category.
    negative = CI.loads_exact_json(raw.decode("utf-8"))
    negative.update(cat="malformed-c8-control", unrecognised=["malformed-token"])
    negative_raw = CI.canonical_bytes(negative)
    negative_subject = REFERENCE.build("scalar-c8-rank-one-negative",
        subject["artifact_schema"], negative_raw)
    body = receipt["body"]
    negative_receipt = RECEIPT.build_primary(
        subject=negative_subject, proposition_profile=body["proposition_profile"],
        verification_route_profile=body["verification_route_profile"],
        runtime_contract=body["runtime_contract"], implementation=body["implementation"],
        component_closure=body["component_closure"], predicate_plan=body["predicate_plan"],
        execution_trace=[{"predicate_id": body["predicate_plan"][0]["predicate_id"],
                          "outcome": "DISPROVED", "evidence_artifacts": [negative_subject]}],
        outcome="DISPROVED")
    candidate = coverage.build_candidate(request, [subject, negative_subject], claim, {})
    resolved = _resolved(request, coverage, candidate, family, [subject, negative_subject],
        {subject["artifact_id"]: receipt, negative_subject["artifact_id"]: negative_receipt},
        {subject["artifact_id"]: raw, negative_subject["artifact_id"]: negative_raw},
        {subject["artifact_id"]: raw}, "rank-one-solver/")
    assert resolved.c8_replay_readiness == DOMAIN.READY
    rejects(lambda: coverage.execute_family_coverage(resolved, witness_bytes_by_logical_name={}),
            "a non-positive algebraic member in scalar-F family coverage")


def _terminal_r_domains(parent_family, child_family, groups, coverage_execution, quotient_execution):
    for mutation in (
            lambda value: value.update(outcome="UNRESOLVED"),
            lambda value: value.update(global_quotient_replayed=False)):
        changed = changed_kernel_evidence(quotient_execution, QUOTIENT.KERNEL_SCHEMAS["braiding"], mutation)
        rejects(lambda: QUOTIENT.terminal_braiding_partition(parent_family, groups, [], changed),
                "a reminted positive quotient receipt with a contradictory kernel")
    rejects(lambda: QUOTIENT.terminal_braiding_partition(parent_family, groups, [], coverage_execution),
            "coverage evidence substituted for the global quotient")
    partition = QUOTIENT.terminal_braiding_partition(parent_family, groups, [], quotient_execution)
    assert partition["scientific_verdict"] == "NONE"
    assert partition["terminal_domains"][0]["terminal_kind"] == "nonempty_solution_family"
    assert partition["positive_braided_family"] == child_family.manifest_reference()
    assert partition["global_joint_quotient_receipt"] == RECEIPT.document_reference(
        quotient_execution.receipt, primary_only=False)
    for action, label in (
            (lambda: QUOTIENT.terminal_braiding_partition(parent_family, [], []),
             "a missing terminal R domain"),
            (lambda: QUOTIENT.terminal_braiding_partition(child_family, groups, [], quotient_execution),
             "a braided-child family substituted for the frozen F family"),
            (lambda: QUOTIENT.terminal_braiding_partition(parent_family, groups, [], partition),
             "a checked partition substituted for a quotient proof"),
            (lambda: QUOTIENT.terminal_braiding_partition(parent_family, groups + groups, [], quotient_execution),
             "two terminal R-family receipts for one F parent"),
            (lambda: QUOTIENT.terminal_braiding_partition(parent_family, groups, [], None),
             "a positive R family without its global joint quotient")):
        rejects(action, label)


def check(kind):
    braided = kind == "braiding"
    coverage = COVERAGE.BRAIDING if braided else COVERAGE.FUSION
    parent = dict(schema="spec@v3", indexing="scalar@v1", labels=["1"], unit="1",
        N=[["1", "1", "1", 1]], F={}, R={}, unrecognised=[], multiplicity_free=True,
        ring="R1_SCALAR_BRAIDING_C8" if braided else "R1_SV_C8",
        cat="fusion-parent" if braided else "1")
    parent_raw = CI.canonical_bytes(parent)
    parent_ref = REFERENCE.build(
        "scalar-braiding-c8-rank-one-f-parent" if braided else "scalar-c8-rank-one",
        "complete-exact-nf-presentation@v1" if braided else "complete-exact-scalar-presentation@v1",
        parent_raw)
    parent_execution = OBJECT.execute_closed_presentation(parent_ref, parent_raw, "fusion_category")
    parent_receipt = parent_execution.receipt
    assert parent_receipt["body"]["outcome"] == "PROVED"
    domain_bytes = {parent_ref["artifact_id"]: parent_raw}
    if braided:
        child_raw = CI.canonical_bytes(dict(parent, cat="unique-trivial-braided-child"))
        subject = REFERENCE.build("scalar-braiding-c8-rank-one-r-child",
                                  "complete-exact-nfr-presentation@v1", child_raw)
        object_execution = CHILD.execute_braided_child_presentation(parent_execution, subject, child_raw)
        raw = child_raw
        domain_bytes[parent_receipt["receipt_id"]] = CI.canonical_bytes(parent_receipt)
    else:
        subject, raw, object_execution = parent_ref, parent_raw, parent_execution
    object_receipt = object_execution.receipt
    assert object_receipt["body"]["outcome"] == "PROVED"
    if braided:
        assert object_receipt["body"]["parent_receipt_ids"] == [parent_receipt["receipt_id"]]
    profile = "braided-fusion-category-validity@v1" if braided else "fusion-category-validity@v1"
    request = COMPLETION.build_request(
        query_kind="enumerate_declared_finite_solution_domain", target_profile=profile,
        presentation_profile=subject["artifact_schema"],
        input_artifacts=[parent_ref, RECEIPT.document_reference(parent_receipt, primary_only=False)]
            if braided else [subject],
        exact_coordinate_domain=parent_ref,
        solver_route_profile="exact-scalar-hexagon-enumeration@v1" if braided else
            "exact-scalar-pentagon-enumeration@v1",
        equivalence_profile="joint-fr-equivalence@v1" if braided else "fusion-equivalence@v1",
        source_mode="synthetic_regression")
    if braided:
        claim = dict(dim=0, vdim=1, extracted=1, certified=True, trust="theorem", method="trivial (no R-keys)")
        candidate = coverage.build_candidate(request, parent_ref, parent_receipt, [subject], claim, {})
    else:
        claim = dict(scope="all_nondegenerate_gauge_orbits", certified=True, route="trivial",
                     reason="the unique rank-one associator is the complete exact locus")
        candidate = coverage.build_candidate(request, [subject], claim, {})
    family = _family(profile, subject, raw, object_receipt)
    origin = "rank-one-hexagon-solver/" if braided else "rank-one-solver/"
    def resolve(value):
        return _resolved(request, coverage, value, family, [subject],
            {subject["artifact_id"]: object_receipt}, {subject["artifact_id"]: raw}, domain_bytes, origin)
    resolved = resolve(candidate)
    execution = coverage.execute_family_coverage(resolved, witness_bytes_by_logical_name={})
    if braided:
        changed = resolve(_remint(coverage, candidate, solver_route_profile="another-exact-hexagon-route@v1"))
        with patch.object(coverage, "_execute_coverage", side_effect=AssertionError("changed route reached exact replay")):
            rejects(lambda: coverage.execute_family_coverage(changed, witness_bytes_by_logical_name={}),
                    "changed R solver route")
    body = execution.receipt["body"]
    RECEIPT.validate_scoped(execution.receipt)
    assert body["outcome"] == "PROVED" and body["verification_scope"] == "declared_solution_family"
    expected_parents = {object_receipt["receipt_id"], parent_receipt["receipt_id"]}
    assert body["parent_receipt_ids"] == sorted(expected_parents)
    assert [row["cost_class"] for row in body["predicate_plan"]] == ["C0_contract_bytes", "C8_set_claims"]
    if not braided:
        assert body["verifier_role"] == "set_certificate_exact_replay" and body["fresh_process"] is True
        assert all(body[key] is False for key in (
            "solver_invoked", "search_authority", "admission_authority", "writer_authority", "product_authority"))
    kernel = _kernel(execution, "scalar-" + kind + "-coverage-kernel-sha256-")
    assert kernel["outcome"] == "PROVED" and kernel["coverage_route"] == "trivial"
    assert kernel["solution_family_coverage_replayed"] is True
    unchanged = ("fusion_validity_recomputed", "braided_child_validity_recomputed") if braided else (
        "object_validity_recomputed", "category_identity_computed")
    assert all(kernel[key] is False for key in (*unchanged, "exact_equivalence_computed", "global_quotient_computed"))
    groups = [{"resolved_input": resolved, "coverage_execution": execution}]
    for mutation in (
            lambda value: value.update(outcome="UNRESOLVED"),
            lambda value: value.update(coverage_route="UNKNOWN"),
            lambda value: value.update(solution_family_coverage_replayed=False)):
        changed = changed_kernel_evidence(execution, coverage.KERNEL_SCHEMA, mutation)
        rejects(lambda: QUOTIENT._validate_braiding_coverage_group(
            {"resolved_input": resolved, "coverage_execution": changed}, 1) if braided else
            QUOTIENT.validate_fusion_coverage_dependency(resolved, changed),
            "a reminted positive R-family receipt with a contradictory kernel" if braided else
            "hash-consistent coverage evidence contradicting its kernel")
    if not braided:
        primary = RECEIPT.ReceiptEvidence(object_receipt,
            ((key, object_execution.artifact_bytes(key)) for key in object_execution.artifact_ids))
        rejects(lambda: QUOTIENT.validate_fusion_coverage_dependency(resolved, primary),
                "primary object evidence substituted for family coverage")
    proposed = (ADAPTER.propose_scalar_braiding_quotient_candidate(family, groups) if braided else
                ADAPTER.propose_scalar_fusion_quotient_candidate(resolved, execution))
    quotient = _archive_quotient(proposed, kind)
    proof = (QUOTIENT.execute_scalar_braiding_global_quotient(family, groups, quotient) if braided else
             QUOTIENT.execute_scalar_fusion_global_quotient(resolved, execution, quotient))
    RECEIPT.validate_scoped(proof.receipt)
    assert proof.receipt["body"]["outcome"] == "PROVED"
    assert [row["cost_class"] for row in proof.receipt["body"]["predicate_plan"]] == [
        "C0_contract_bytes", "C7_identity_equivalence", "C8_set_claims"]
    kernel = _kernel(proof, "scalar-" + kind + "-global-quotient-kernel-sha256-")
    assert kernel["global_quotient_replayed"] is True and kernel["category_identity_computed"] is False
    if braided:
        assert all(kernel[key] is False for key in (
            "fusion_validity_recomputed", "braided_child_validity_recomputed",
            "per_parent_coverage_recomputed", "pairwise_object_verification_invoked"))
        parent_family = _family("fusion-category-validity@v1", parent_ref, parent_raw, parent_receipt)
        _terminal_r_domains(parent_family, family, groups, execution, proof)
        rejects(lambda: pickle.dumps(proof), "a serializable quotient execution")
    else:
        assert kernel["checks"]["route_matches_exact_coordinate_universe"] is True
        assert kernel["solution_family_coverage_recomputed"] is False
        rejects(lambda: copy.copy(execution), "a copyable execution")
        rejects(lambda: coverage.validate_candidate(_remint(
            coverage, candidate, coverage_route="full_ideal_child_chart_atlas")), "a route/certificate mismatch")
        _negative_f_member(request, coverage, claim, family, subject, raw, object_receipt)
    rejects(lambda: pickle.dumps(execution), "a serializable execution")
    rejects(lambda: coverage.loads_candidate(CI.canonical_bytes(candidate) + b"\n"), "noncanonical candidate bytes")
    rejects(lambda: coverage.validate_candidate(_remint(coverage, candidate, global_quotient_authority=True)),
            "joint quotient authority" if braided else "global quotient authority")
    rejects(lambda: coverage.execute_family_coverage(resolved, witness_bytes_by_logical_name={"ambient.json": b"ambient"}),
            "ambient witness bytes")
    print("SCALAR_COVERAGE_QUALIFICATION_PASS", kind, flush=True)


def main():
    if not (os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT")):
        print("scalar_coverage_test: runtime unavailable; no scientific verdict")
        return
    driver = Path(COVERAGE.__file__).resolve().parents[2] / "jl/scientific_scalar_coverage_driver.jl"
    invalid = subprocess.run([os.environ["JULIA_BIN"], "--startup-file=no", "--history-file=no",
                              os.fspath(driver), "joint", *["unused"] * 6], capture_output=True, check=False)
    assert invalid.returncode != 0 and b"usage: scientific_scalar_coverage_driver.jl" in invalid.stderr
    for kind in ("fusion", "braiding"):
        check(kind)
    print("scalar_coverage_test: PASS complete F/R coverage, separate quotient and all refusal obligations")


if __name__ == "__main__":
    main()
