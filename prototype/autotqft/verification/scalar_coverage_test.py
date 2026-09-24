"""Complete scalar F/R coverage, quotient, archive and refusal controls."""

import copy
import os
from pathlib import Path
import pickle
import subprocess
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

from solver_verifier_contract_test import changed_kernel_evidence, _remint as remint_document
from autotqft.completion import contract as COMPLETION
from autotqft.evidence import exact_json as CI, reference as REFERENCE, files as FILES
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
    return dict(copy.deepcopy(candidate), **changes)


def _family(profile, reference, raw, receipt):
    return RECEIPT.SuppliedParents(profile, [{
        "subject_reference": reference, "subject_bytes": raw, "receipt": receipt}])


def _inputs(request, coverage, candidate, subjects, receipts, raw_by_id,
              domain_bytes, origin):
    """Use the real request/bundle/domain boundary for positives and mutations."""
    proposals = [{
        "proposal_artifact": ref, "origin_ids": [origin + str(index)],
    } for index, ref in enumerate(subjects, 1)]
    proposals.sort(key=lambda row: row["proposal_artifact"]["artifact_id"])
    bundle = COMPLETION.build_bundle(request=request, execution_outcome="COMPLETED",
        proposals=proposals, certificate_candidates=[{
            "certificate_kind": "solution_family_coverage",
            "artifact": coverage.candidate_reference(candidate)}],
        resume_frontiers=[], raw_engine_candidates_seen=len(subjects),
        complete_presentations_materialized=len(subjects), all_raw_candidate_dispositions_accounted=True)
    return dict(request=request, bundle=bundle, candidate=candidate,
                proposal_bytes_by_id=raw_by_id, disposition_receipts_by_proposal_id=receipts,
                request_domain_bytes_by_id=domain_bytes)


def _kernel(execution, prefix):
    ids = [key for key in execution.artifact_ids if key.startswith(prefix)]
    assert len(ids) == 1
    return CI.loads_exact_json(execution.artifact_bytes(ids[0]).decode("utf-8"))


def _premise_controls(coverage, inputs):
    """Refuse altered/partial premises before any costly native operation."""
    pristine = copy.deepcopy(inputs)
    proposal_id = next(iter(inputs["proposal_bytes_by_id"]))
    domain_id = inputs["request"]["exact_coordinate_domain"]["artifact_id"]
    receipt = inputs["disposition_receipts_by_proposal_id"][proposal_id]
    cases = []
    for field in ("proposal_bytes_by_id", "disposition_receipts_by_proposal_id",
                  "request_domain_bytes_by_id"):
        cases.extend([
            (field + " missing", {**inputs, field: {}}),
            (field + " ambient", {**inputs, field: {**inputs[field], "ambient": b"ambient"}})])
    for field, key in (("proposal_bytes_by_id", proposal_id), ("request_domain_bytes_by_id", domain_id)):
        cases.append((field + " changed bytes", {
            **inputs, field: {**inputs[field], key: inputs[field][key] + b"x"}}))
    for outcome in ("DISPROVED", "INPUT_INVALID", "UNRESOLVED", "IMPLEMENTATION_FAILURE"):
        def change(body):
            body["outcome"] = outcome
            body["execution_trace"] = [dict(body["execution_trace"][0], outcome=outcome)]
        changed = remint_document(receipt, change)
        RECEIPT.validate_scoped(changed)
        cases.append((outcome + " counted point", {**inputs,
            "disposition_receipts_by_proposal_id": {proposal_id: changed}}))
    for label, mutate in (
            ("wrong object subject", lambda body: body["subject"].update(artifact_id="another-subject")),
            ("wrong object proposition", lambda body: body.update(proposition_profile=(
                "fusion-category-validity@v1" if coverage._kind == "braiding" else
                "braided-fusion-category-validity@v1")))):
        changed = remint_document(receipt, mutate)
        cases.append((label, {**inputs, "disposition_receipts_by_proposal_id": {proposal_id: changed}}))
    original = inputs["bundle"]
    post_archive = remint_document(original, lambda body: body.update(certificate_candidates=[]))
    # Both forms are legitimate; provenance comes from the unchanged producer bundle.
    coverage.validate_family_domain(**dict(inputs, bundle=post_archive))
    if original["certificate_candidates"]:
        renamed = copy.deepcopy(original)
        renamed["certificate_candidates"][0]["artifact"]["artifact_id"] = "renamed-coverage-artifact"
        bindings, _, _ = coverage.validate_family_domain(**dict(inputs, bundle=renamed))
        assert any(ref["artifact_id"] == "renamed-coverage-artifact" for ref in bindings)
    changed_candidate = _remint(coverage, inputs["candidate"],
        solver_route_profile="different-enumeration-route@v1")
    cases.append(("replacement of embedded candidate", dict(inputs, candidate=changed_candidate)))
    cases.append(("candidate/request route mismatch", dict(inputs, bundle=post_archive, candidate=changed_candidate)))
    for field, value in (("authority", "trusted_category_admission"),
                         ("scientific_verdict", "PROVED"),
                         ("global_quotient_authority", True),
                         ("coverage_domain_profile", "another-mathematical-domain@v1")):
        cases.append(("candidate protocol " + field, dict(inputs, bundle=post_archive,
            candidate=_remint(coverage, inputs["candidate"], **{field: value}))))
    cases.append(("wrong candidate schema", dict(inputs, bundle=post_archive,
        candidate=dict(inputs["candidate"], schema="another-coverage-protocol@v1"))))
    if inputs["candidate"]["witness_artifacts"]:
        for name in ("/outside.json", "../outside.json", "nested/../outside.json"):
            body = copy.deepcopy(inputs["candidate"])
            row = body["witness_artifacts"][0]
            original_name = row["logical_name"]
            def rename(value):
                if isinstance(value, dict):
                    if value.get("file") == original_name:
                        value["file"] = name
                    for child in value.values():
                        rename(child)
                elif isinstance(value, list):
                    for child in value:
                        rename(child)
            rename(body["coverage"])
            row["logical_name"] = name
            row["artifact"]["artifact_id"] = coverage.witness_artifact_id(name, row["artifact"]["sha256"])
            body["witness_artifacts"].sort(key=lambda item: item["logical_name"])
            cases.append(("internally consistent unsafe witness name", dict(inputs, bundle=post_archive,
                candidate=body)))
    for label, mutate in (
            ("incomplete materialization", lambda body: body["materialization_accounting"].update(
                all_raw_candidate_dispositions_accounted=False)),
            ("nonterminal producer", lambda body: body.update(execution_outcome="UNRESOLVED"))):
        changed = remint_document(original, mutate)
        cases.append((label, dict(inputs, bundle=changed)))
    if coverage._kind == "fusion":
        # A duplicate byte string with a second origin/identity is not a second root.
        reference = inputs["candidate"]["proposal_bindings"][0]["proposal_artifact"]
        alias = dict(reference, artifact_id="byte-identical-proposal")
        alias_receipt = remint_document(receipt, lambda body: body.update(subject=alias))
        aliased_candidate = _remint(coverage, inputs["candidate"], proposal_bindings=[
            {"solver_index": 1, "proposal_artifact": reference},
            {"solver_index": 2, "proposal_artifact": alias}])
        cases.append(("byte-identical root aliases", _inputs(
            inputs["request"], coverage, aliased_candidate, [reference, alias],
            {proposal_id: receipt, alias["artifact_id"]: alias_receipt},
            {proposal_id: inputs["proposal_bytes_by_id"][proposal_id],
             alias["artifact_id"]: inputs["proposal_bytes_by_id"][proposal_id]},
            inputs["request_domain_bytes_by_id"], "alias/")))
    if coverage._kind == "braiding":
        changed = remint_document(receipt, lambda body: body.update(
            parent_receipt_ids=["another-f-parent"]))
        cases.append(("detached R child", dict(inputs, disposition_receipts_by_proposal_id={proposal_id: changed})))
    with patch.object(coverage, "_execute_coverage", side_effect=AssertionError("invalid premise reached native staging")):
        for label, changed in cases:
            rejects(lambda: coverage.execute_family_coverage(
                **changed, witness_bytes_by_logical_name={}), label)
    assert inputs == pristine


def _retained_controls(coverage, execution, inputs):
    original = {key: execution.artifact_bytes(key) for key in execution.artifact_ids}
    with patch("subprocess.Popen", side_effect=AssertionError("C8 read launched algebra")):
        request, bundle, candidate, receipts = coverage.read_covered_family(execution)
        assert (request, bundle, candidate, receipts) == (
            inputs["request"], inputs["bundle"], inputs["candidate"],
            inputs["disposition_receipts_by_proposal_id"])
        # Exact raw bytes stored under a key do not replace a missing receipt binding.
        for reference in execution.receipt["body"]["execution_trace"][0]["evidence_artifacts"]:
            changed = remint_document(execution.receipt, lambda body: body["execution_trace"][0].update(
                evidence_artifacts=[ref for ref in body["execution_trace"][0]["evidence_artifacts"]
                                    if ref != reference]))
            missing = RECEIPT.ReceiptEvidence(changed, original.items())
            rejects(lambda: coverage.read_covered_family(missing), "an unbound original C8 premise")
        proposal_id = next(iter(inputs["proposal_bytes_by_id"]))
        corrupt = RECEIPT.ReceiptEvidence(execution.receipt,
            ((key, raw + b"x" if key == proposal_id else raw) for key, raw in original.items()))
        rejects(lambda: coverage.read_covered_family(corrupt), "altered recorded proposal bytes")
        if coverage._kind == "fusion":
            # Pure binding control, not a new scientific execution: an optional
            # request-input proof of the same object is not a second disposition.
            optional = remint_document(receipts[proposal_id], lambda body: body.update(
                verification_route_profile="optional-reference-proof@v1"))
            optional_ref = RECEIPT.document_reference(optional, primary_only=False)
            extended_request = remint_document(request, lambda body: body["input_artifacts"].append(optional_ref))
            extended_candidate = _remint(coverage, candidate,
                solver_request=COMPLETION.document_reference(extended_request))
            extended = _inputs(extended_request, coverage, extended_candidate,
                [row["proposal_artifact"] for row in candidate["proposal_bindings"]],
                receipts, inputs["proposal_bytes_by_id"],
                {**inputs["request_domain_bytes_by_id"], optional["receipt_id"]: CI.canonical_bytes(optional)},
                "extra-request-input/")
            bindings, artifacts, parents = coverage.validate_family_domain(**extended)
            def attach(body):
                body["subject"] = COMPLETION.bundle_reference(extended["bundle"], extended_request)
                body["parent_receipt_ids"] = parents
                body["execution_trace"][0]["evidence_artifacts"] = sorted(
                    bindings, key=lambda ref: ref["artifact_id"])
            extended_receipt = remint_document(execution.receipt, attach)
            extended_evidence = RECEIPT.ReceiptEvidence(extended_receipt, original.items(), artifacts.items())
            observed = coverage.read_covered_family(extended_evidence)
            assert observed == (extended_request, extended["bundle"], extended_candidate, receipts)
    assert original == {key: execution.artifact_bytes(key) for key in execution.artifact_ids}


def _archive_quotient(proposed, kind):
    with tempfile.TemporaryDirectory(prefix="autotqft-scalar-quotient-") as temporary:
        raw = CI.canonical_bytes(proposed)
        reference = QUOTIENT.candidate_reference(kind, proposed)
        path = Path(temporary, "candidate.json")
        FILES.write_bytes_new(path, raw)

        def read():
            recorded = FILES.read_regular(path)
            COMPLETION.validate_artifact_bytes(reference, recorded, "retained quotient candidate")
            return QUOTIENT.loads_candidate(kind, recorded)

        candidate = read()
        assert "exact_equivalence_authority" not in candidate and "candidate_id" not in candidate
        with path.open("r+b") as handle:
            first = handle.read(1)
            handle.seek(0)
            handle.write(b"X" if first != b"X" else b"Y")
            handle.flush()
            os.fsync(handle.fileno())
        rejects(read,
                "a corrupt joint-quotient candidate archive" if kind == "braiding" else
                "a corrupt fusion-quotient candidate archive")
    assert candidate == proposed
    assert candidate["quotient_claim"] == {
        "route": "trivial", "gauge_classes": [[1]], "orbits": [[1]],
        "automorphisms": [["1"]], "membership_witnesses": [{
            "source_class": 1, "source": 1, "automorphism": 1, "target_class": 1, "target": 1}]}
    return candidate


def _negative_f_member(request, coverage, claim, subject, raw, receipt):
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
    inputs = _inputs(request, coverage, candidate, [subject, negative_subject],
        {subject["artifact_id"]: receipt, negative_subject["artifact_id"]: negative_receipt},
        {subject["artifact_id"]: raw, negative_subject["artifact_id"]: negative_raw},
        {subject["artifact_id"]: raw}, "rank-one-solver/")
    rejects(lambda: coverage.execute_family_coverage(**inputs, witness_bytes_by_logical_name={}),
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
    assert "scientific_verdict" not in partition and "authority" not in partition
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
    def inputs_for(value):
        return _inputs(request, coverage, value, [subject],
            {subject["artifact_id"]: object_receipt}, {subject["artifact_id"]: raw}, domain_bytes, origin)
    inputs = inputs_for(candidate)
    _premise_controls(coverage, inputs)
    with patch.object(COVERAGE.RUNTIME, "observe", wraps=COVERAGE.RUNTIME.observe) as observed:
        execution = coverage.execute_family_coverage(**inputs, witness_bytes_by_logical_name={})
    assert observed.call_count == 1 and "native_observation" in observed.call_args.kwargs
    _retained_controls(coverage, execution, inputs)
    if braided:
        changed = inputs_for(_remint(coverage, candidate, solver_route_profile="another-exact-hexagon-route@v1"))
        with patch.object(coverage, "_execute_coverage", side_effect=AssertionError("changed route reached exact replay")):
            rejects(lambda: coverage.execute_family_coverage(**changed, witness_bytes_by_logical_name={}),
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
    groups = [execution]
    for mutation in (
            lambda value: value.update(outcome="UNRESOLVED"),
            lambda value: value.update(coverage_route="UNKNOWN"),
            lambda value: value.update(solution_family_coverage_replayed=False)):
        changed = changed_kernel_evidence(execution, coverage.KERNEL_SCHEMA, mutation)
        rejects(lambda: coverage.read_covered_family(changed),
            "a reminted positive R-family receipt with a contradictory kernel" if braided else
            "hash-consistent coverage evidence contradicting its kernel")
    if not braided:
        primary = RECEIPT.ReceiptEvidence(object_receipt,
            ((key, object_execution.artifact_bytes(key)) for key in object_execution.artifact_ids))
        rejects(lambda: coverage.read_covered_family(primary),
                "primary object evidence substituted for family coverage")
    with patch.object(QUOTIENT.RUNTIME, "observe", wraps=QUOTIENT.RUNTIME.observe) as observed:
        proof = (QUOTIENT.execute_scalar_braiding_global_quotient(family, groups) if braided else
                 QUOTIENT.execute_scalar_fusion_global_quotient(execution))
    assert observed.call_count == 1 and "native_observation" in observed.call_args.kwargs
    candidate_id, = [key for key in proof.artifact_ids
                    if key.startswith("scalar-" + kind + "-quotient-candidate-sha256-")]
    _archive_quotient(QUOTIENT.loads_candidate(kind, proof.artifact_bytes(candidate_id)), kind)
    RECEIPT.validate_scoped(proof.receipt)
    assert proof.receipt["body"]["outcome"] == "PROVED"
    assert [row["cost_class"] for row in proof.receipt["body"]["predicate_plan"]] == [
        "C0_contract_bytes", "C7_identity_equivalence", "C8_set_claims"]
    kernel = _kernel(proof, "scalar-" + kind + "-global-quotient-kernel-sha256-")
    assert kernel["global_quotient_replayed"] is True and kernel["category_identity_computed"] is False
    originals = {key: execution.artifact_bytes(key) for key in execution.artifact_ids}
    runtime = CI.loads_exact_json(proof.artifact_bytes(
        proof.receipt["body"]["runtime_contract"]["artifact_id"]).decode())
    for outcome in ("UNRESOLVED", "IMPLEMENTATION_FAILURE"):
        incomplete = dict(kernel, outcome=outcome, quotient=None,
            checks={"complete_membership_relation_replayed": False},
            exact_equivalence_relation_replayed=False, global_quotient_replayed=False)
        with patch.object(QUOTIENT, "_run_kernel", return_value=(incomplete, runtime)), \
                patch("subprocess.Popen", side_effect=AssertionError("failure control launched algebra")):
            try:
                if braided:
                    QUOTIENT.execute_scalar_braiding_global_quotient(family, groups)
                else:
                    QUOTIENT.execute_scalar_fusion_global_quotient(execution)
            except QUOTIENT.ScalarQuotientUnavailable as exc:
                assert outcome in str(exc)
            else:
                raise AssertionError("unclosed quotient manufactured a proof")
    # A successful process/positive kernel cannot replace its own missing or
    # malformed runtime observation. No preliminary probe may mask this failure.
    configured = SimpleNamespace(command=lambda *arguments: list(arguments))
    for observation in (None, b'{', b'{}'):
        def fake_process(arguments, **kwargs):
            if observation is not None:
                Path(arguments[-2]).write_bytes(observation)
            Path(arguments[-1]).write_bytes(CI.canonical_bytes(kernel))
            return SimpleNamespace(returncode=0)
        with patch.object(COVERAGE.BACKEND.JuliaProcessRuntime, "from_environment", return_value=configured), \
                patch.object(QUOTIENT.PROCESS, "resolve_configured_julia_process", return_value=configured), \
                patch("subprocess.run", side_effect=fake_process), \
                patch.object(COVERAGE.RUNTIME.PROCESS, "capture_process", side_effect=AssertionError("probe launched")):
            for action, error in (
                    (lambda: coverage._run_kernel(parent_raw, CI.canonical_bytes(candidate), [], {},
                        implementation_snapshot=coverage._implementation_snapshot()[-1], environment=dict(os.environ)),
                     COVERAGE.ScalarCoverageUnavailable),
                    (lambda: QUOTIENT._run_kernel(kind, [], domain_raw=parent_raw,
                        implementation_snapshot=QUOTIENT.snapshot_implementation(kind)[-1], environment=dict(os.environ)),
                     QUOTIENT.ScalarQuotientUnavailable)):
                try:
                    action()
                except error:
                    pass
                else:
                    raise AssertionError("set claim retained a proof without the executing runtime")
    assert originals == {key: execution.artifact_bytes(key) for key in execution.artifact_ids}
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
        _negative_f_member(request, coverage, claim, subject, raw, object_receipt)
    rejects(lambda: pickle.dumps(execution), "a serializable execution")
    rejects(lambda: coverage.loads_candidate(CI.canonical_bytes(candidate) + b"\n"), "noncanonical candidate bytes")
    rejects(lambda: coverage.execute_family_coverage(**inputs, witness_bytes_by_logical_name={"ambient.json": b"ambient"}),
            "ambient witness bytes")
    print("SCALAR_COVERAGE_QUALIFICATION_PASS", kind, flush=True)


def main():
    # All active C8/quotient producers keep one actual source record, not a
    # separately hashed component graph. Scientific checks are unchanged.
    for snapshot in (COVERAGE.FUSION._implementation_snapshot, COVERAGE.BRAIDING._implementation_snapshot,
                     lambda: QUOTIENT.snapshot_implementation("fusion"),
                     lambda: QUOTIENT.snapshot_implementation("braiding")):
        document, raw, reference, closure, sources = snapshot()
        assert document["body"]["components"] == closure == []
        assert document["body"]["sources"] == {name: data.decode("utf-8") for name, data in sources.items()}
        assert reference == REFERENCE.build(document["implementation_id"], document["schema"], raw)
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
