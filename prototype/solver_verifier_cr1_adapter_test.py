"""Focused synthetic regression for the CR-1 scalar receipt-chain adapter."""

import copy
import hashlib
import os

import canonical_identity as CI
import exact_runtime_attestation as RUNTIME
import solver_verifier_braided_child_executor as CHILD
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter as CR1
import solver_verifier_object_executor as OBJECT
import solver_verifier_proposal_adapters as PROPOSAL


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("CR-1 category adapter accepted " + label)


def _reference(name, schema, raw, media_type="application/json"):
    return CONTRACT.artifact_reference(
        name, schema, raw, media_type=media_type)


def _spec(cat):
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "R1_CR1_FAST",
        "cat": cat,
        "labels": ["1"],
        "unit": "1",
        "N": [["1", "1", "1", 1]],
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }


def _output(mode, spec, origin_id):
    return {
        "schema": PROPOSAL.CATEGORY_OUTPUT_SCHEMA,
        "authority": PROPOSAL._OUTPUT_AUTHORITY,
        "mode": mode,
        "execution_outcome": "COMPLETED",
        "detail": "synthetic CR-1 fast-path proposal",
        "raw_engine_candidates_seen": 1,
        "complete_presentations": [{
            "origin_id": origin_id,
            "spec": copy.deepcopy(spec),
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


def _batch(mode, input_references, input_bytes, proposal_reference,
           proposal_raw, proposal_spec):
    if mode == "fusion":
        query_kind = "find_one_presentation"
        target_profile = "fusion-category-validity@v1"
        presentation_profile = PROPOSAL.FUSION_PRESENTATION_PROFILE
        route = "scalar-pentagon-normal-return-batch@v1"
        raw_origin_id = "synthetic/fusion-1"
    else:
        query_kind = "complete_partial_presentation"
        target_profile = "braided-fusion-category-validity@v1"
        presentation_profile = PROPOSAL.BRAIDED_PRESENTATION_PROFILE
        route = "scalar-hexagon-normal-return-batch@v1"
        raw_origin_id = "synthetic/braiding-1"
    request = CONTRACT.build_solver_request(
        query_kind=query_kind,
        target_profile=target_profile,
        presentation_profile=presentation_profile,
        input_artifacts=input_references,
        exact_coordinate_domain=input_references[0],
        solver_route_profile=route,
        equivalence_profile="no-equivalence-claim@v1",
        source_mode="synthetic_regression")
    output = _output(mode, proposal_spec, raw_origin_id)
    output_raw = CI.canonical_bytes(output)
    output_reference = _reference(
        "cr1-fast-%s-output" % mode,
        PROPOSAL.CATEGORY_OUTPUT_SCHEMA, output_raw)
    origin = PROPOSAL._origin_document(
        "category_coordinates", route, "synthetic_regression",
        input_references, [output_reference], raw_origin_id, 1,
        proposal_reference)
    origin_raw = CI.canonical_bytes(origin)
    origin_reference = _reference(
        origin["origin_id"], PROPOSAL.ORIGIN_SCHEMA, origin_raw)
    bundle = CONTRACT.build_solver_proposal_bundle(
        request=request,
        execution_outcome="COMPLETED",
        proposals=[{
            "proposal_artifact": proposal_reference,
            "origin_ids": [origin["origin_id"]],
            "coordinate_closure": "solver_asserted_complete_unverified",
            "verification_state": "NOT_YET_VERIFIED",
            "source_mode": "synthetic_regression",
        }],
        certificate_candidates=[],
        resume_frontiers=[],
        raw_engine_candidates_seen=1,
        complete_presentations_materialized=1,
        all_raw_candidate_dispositions_accounted=True)
    request_raw = CI.canonical_bytes(request)
    bundle_raw = CI.canonical_bytes(bundle)
    artifacts = {
        request["request_id"]: request_raw,
        bundle["bundle_id"]: bundle_raw,
        proposal_reference["artifact_id"]: proposal_raw,
        output_reference["artifact_id"]: output_raw,
        origin_reference["artifact_id"]: origin_raw,
    }
    for reference, raw in zip(input_references, input_bytes):
        prior = artifacts.get(reference["artifact_id"])
        if prior is not None and prior != raw:
            raise AssertionError("synthetic batch artifact collision")
        artifacts[reference["artifact_id"]] = raw
    return PROPOSAL.ResolvedProposalBatch(
        request_raw, bundle_raw, artifacts, "synthetic CR-1 batch")


def _two_proposal_fusion_batch(
        input_reference, input_raw, proposals, *, swap_origin_owners=False):
    request = CONTRACT.build_solver_request(
        query_kind="find_one_presentation",
        target_profile="fusion-category-validity@v1",
        presentation_profile=PROPOSAL.FUSION_PRESENTATION_PROFILE,
        input_artifacts=[input_reference],
        exact_coordinate_domain=input_reference,
        solver_route_profile="scalar-pentagon-normal-return-batch@v1",
        equivalence_profile="no-equivalence-claim@v1",
        source_mode="synthetic_regression")
    output = {
        "schema": PROPOSAL.CATEGORY_OUTPUT_SCHEMA,
        "authority": PROPOSAL._OUTPUT_AUTHORITY,
        "mode": "fusion",
        "execution_outcome": "COMPLETED",
        "detail": "synthetic two-proposal CR-1 provenance control",
        "raw_engine_candidates_seen": len(proposals),
        "complete_presentations": [
            {"origin_id": origin_id, "spec": copy.deepcopy(spec)}
            for origin_id, _reference_value, _raw, spec in proposals],
        "scientific_verdict": "NONE",
        "solution_family_exhaustion_authority": False,
        "empty_locus_authority": False,
        "exact_equivalence_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    output_raw = CI.canonical_bytes(output)
    output_reference = _reference(
        "cr1-fast-two-proposal-output",
        PROPOSAL.CATEGORY_OUTPUT_SCHEMA, output_raw)
    origins = []
    for index, (origin_id, proposal_reference, _raw, _spec) in enumerate(
            proposals, 1):
        origins.append(PROPOSAL._origin_document(
            "category_coordinates",
            "scalar-pentagon-normal-return-batch@v1",
            "synthetic_regression", [input_reference], [output_reference],
            origin_id, index, proposal_reference))
    proposal_rows = [{
        "proposal_artifact": proposal_reference,
        "origin_ids": [origin["origin_id"]],
        "coordinate_closure": "solver_asserted_complete_unverified",
        "verification_state": "NOT_YET_VERIFIED",
        "source_mode": "synthetic_regression",
    } for (_origin_id, proposal_reference, _raw, _spec), origin in zip(
        proposals, origins)]
    if swap_origin_owners:
        proposal_rows[0]["origin_ids"], proposal_rows[1]["origin_ids"] = (
            proposal_rows[1]["origin_ids"], proposal_rows[0]["origin_ids"])
    proposal_rows.sort(
        key=lambda row: row["proposal_artifact"]["artifact_id"])
    bundle = CONTRACT.build_solver_proposal_bundle(
        request=request,
        execution_outcome="COMPLETED",
        proposals=proposal_rows,
        certificate_candidates=[],
        resume_frontiers=[],
        raw_engine_candidates_seen=len(proposals),
        complete_presentations_materialized=len(proposals),
        all_raw_candidate_dispositions_accounted=True)
    request_raw = CI.canonical_bytes(request)
    bundle_raw = CI.canonical_bytes(bundle)
    artifacts = {
        request["request_id"]: request_raw,
        bundle["bundle_id"]: bundle_raw,
        input_reference["artifact_id"]: input_raw,
        output_reference["artifact_id"]: output_raw,
    }
    for (_origin_id, proposal_reference, proposal_raw, _spec), origin in zip(
            proposals, origins):
        artifacts[proposal_reference["artifact_id"]] = proposal_raw
        artifacts[origin["origin_id"]] = CI.canonical_bytes(origin)
    return PROPOSAL.ResolvedProposalBatch(
        request_raw, bundle_raw, artifacts,
        "synthetic two-proposal CR-1 batch")


def _evidence(prefix, *, braided=False):
    if prefix == "fusion":
        observation_context = "single_closed_presentation_primary_process"
        snapshot = OBJECT._implementation_snapshot()
    elif prefix == "braided":
        observation_context = "braided_child_from_fusion_parent_process"
        snapshot = CHILD._implementation_snapshot()
    else:
        raise AssertionError("unknown synthetic verifier evidence profile")
    runtime = RUNTIME.observe(
        dict(os.environ), observation_context=observation_context)
    runtime_raw = CI.canonical_bytes(runtime)
    runtime_reference = _reference(
        runtime["attestation_id"], RUNTIME.SCHEMA, runtime_raw)
    (implementation, implementation_raw, implementation_reference,
     component_closure, implementation_bytes) = snapshot
    components = []
    for row in implementation["body"]["components"]:
        reference = row["artifact"]
        components.append((
            reference, implementation_bytes[row["logical_name"]]))
    proved = {
        "outcome": "PROVED",
        "detail": "synthetic structural positive control",
    }
    if prefix == "fusion":
        kernel = {
            "schema": OBJECT.KERNEL_SCHEMA,
            "scope": OBJECT.KERNEL_SCOPE,
            "categorical_profile": (
                "braided_fusion_category" if braided else
                "fusion_category"),
            "indexing": "scalar@v1",
            "contract": copy.deepcopy(proved),
            "fusion": copy.deepcopy(proved),
            "braided": copy.deepcopy(proved) if braided else None,
            "outcome": "PROVED",
            "detail": "synthetic structural positive object control",
            "unknown_coordinates_selected": False,
            "solver_invoked": False,
            "heuristic_pruning_used": False,
            "solution_family_exhaustion_computed": False,
            "equivalence_computed": False,
            "global_quotient_computed": False,
            "category_identity_computed": False,
            "writer_invoked": False,
        }
        kernel_prefix = "closed-object-kernel-sha256-"
    else:
        kernel = {
            "schema": CHILD.KERNEL_SCHEMA,
            "scope": CHILD.KERNEL_SCOPE,
            "indexing": "scalar@v1",
            "contract": copy.deepcopy(proved),
            "parent_binding": copy.deepcopy(proved),
            "braided": copy.deepcopy(proved),
            "outcome": "PROVED",
            "detail": "synthetic structural positive child control",
            "parent_fusion_receipt_consumed": True,
            "fusion_validity_recomputed": False,
            "braided_child_predicate_evaluated": True,
            "unknown_coordinates_selected": False,
            "solver_invoked": False,
            "heuristic_pruning_used": False,
            "solution_family_exhaustion_computed": False,
            "equivalence_computed": False,
            "global_quotient_computed": False,
            "category_identity_computed": False,
            "writer_invoked": False,
        }
        kernel_prefix = "braided-child-kernel-sha256-"
    kernel_raw = CI.canonical_bytes(kernel)
    kernel_reference = _reference(
        kernel_prefix + hashlib.sha256(kernel_raw).hexdigest(),
        kernel["schema"], kernel_raw)
    return {
        "runtime": (runtime_reference, runtime_raw),
        "implementation": (implementation_reference, implementation_raw),
        "component_closure": component_closure,
        "components": components,
        "kernel": (kernel_reference, kernel_raw),
    }


def _primary_execution(subject_reference, subject_raw, *, braided):
    evidence = _evidence("fusion", braided=braided)
    runtime_reference, _ = evidence["runtime"]
    implementation_reference, _ = evidence["implementation"]
    kernel_reference, _ = evidence["kernel"]
    plan = [
        {
            "predicate_id": "contract",
            "cost_class": "C0_contract_bytes",
            "depends_on": [],
            "proposition": "exact-spec-v3-contract@v1",
        },
        {
            "predicate_id": "fusion_coherence",
            "cost_class": "C4_global_coherence",
            "depends_on": ["contract"],
            "proposition": "exact-fusion-category-validity@v1",
        },
    ]
    if braided:
        plan.append({
            "predicate_id": "braided_coherence",
            "cost_class": "C5_child_profile",
            "depends_on": ["fusion_coherence"],
            "proposition": "exact-braided-fusion-category-validity@v1",
        })
    trace = [
        {
            "predicate_id": row["predicate_id"],
            "outcome": "PROVED",
            "evidence_artifacts": [kernel_reference],
        }
        for row in plan]
    receipt = CONTRACT.build_primary_object_receipt(
        subject=subject_reference,
        proposition_profile=(
            "braided-fusion-category-validity@v1" if braided else
            "fusion-category-validity@v1"),
        verification_route_profile="exact-scalar-closed-object@v1",
        runtime_contract=runtime_reference,
        implementation=implementation_reference,
        component_closure=evidence["component_closure"],
        predicate_plan=plan,
        execution_trace=trace,
        outcome="PROVED")
    receipt_raw = CI.canonical_bytes(receipt)
    artifacts = {subject_reference["artifact_id"]: subject_raw}
    for reference, raw in (
            evidence["runtime"], evidence["implementation"],
            evidence["kernel"], *evidence["components"]):
        artifacts[reference["artifact_id"]] = raw
    artifacts[receipt["receipt_id"]] = receipt_raw
    return OBJECT.ClosedObjectExecution(receipt_raw, artifacts)


def _fusion_execution(subject_reference, subject_raw):
    return _primary_execution(
        subject_reference, subject_raw, braided=False)


def _symmetry_execution(subject_reference, subject_raw):
    return _primary_execution(
        subject_reference, subject_raw, braided=True)


def _braided_execution(parent_execution, subject_reference, subject_raw,
                       parent_receipt_id=None):
    parent_receipt = parent_execution.receipt
    parent_reference = parent_receipt["body"]["subject"]
    parent_receipt_reference = CONTRACT.document_reference(parent_receipt)
    evidence = _evidence("braided")
    runtime_reference, _ = evidence["runtime"]
    implementation_reference, _ = evidence["implementation"]
    kernel_reference, _ = evidence["kernel"]
    plan = [
        {
            "predicate_id": "parent_receipt_contract",
            "cost_class": "C0_contract_bytes",
            "depends_on": [],
            "proposition": "exact-positive-parent-receipt@v1",
        },
        {
            "predicate_id": "parent_nf_binding",
            "cost_class": "C0_contract_bytes",
            "depends_on": ["parent_receipt_contract"],
            "proposition": "exact-child-parent-binding@v1",
        },
        {
            "predicate_id": "braided_coherence",
            "cost_class": "C5_child_profile",
            "depends_on": ["parent_nf_binding"],
            "proposition": "exact-braided-child-validity@v1",
        },
    ]
    trace = [
        {
            "predicate_id": "parent_receipt_contract",
            "outcome": "PROVED",
            "evidence_artifacts": sorted(
                [subject_reference, parent_reference,
                 parent_receipt_reference, kernel_reference],
                key=lambda row: row["artifact_id"]),
        },
        {
            "predicate_id": "parent_nf_binding",
            "outcome": "PROVED",
            "evidence_artifacts": [kernel_reference],
        },
        {
            "predicate_id": "braided_coherence",
            "outcome": "PROVED",
            "evidence_artifacts": [kernel_reference],
        },
    ]
    receipt = CONTRACT.build_dependent_object_receipt(
        subject=subject_reference,
        proposition_profile="braided-fusion-category-validity@v1",
        verification_route_profile=CHILD.VERIFICATION_ROUTE_PROFILE,
        runtime_contract=runtime_reference,
        implementation=implementation_reference,
        component_closure=evidence["component_closure"],
        parent_receipt_ids=[
            parent_receipt["receipt_id"]
            if parent_receipt_id is None else parent_receipt_id],
        predicate_plan=plan,
        execution_trace=trace,
        outcome="PROVED",
        fresh_process=True)
    receipt_raw = CI.canonical_bytes(receipt)
    artifacts = {
        artifact_id: parent_execution.artifact_bytes(artifact_id)
        for artifact_id in parent_execution.artifact_ids}
    artifacts[subject_reference["artifact_id"]] = subject_raw
    for reference, raw in (
            evidence["runtime"], evidence["implementation"],
            evidence["kernel"], *evidence["components"]):
        artifacts[reference["artifact_id"]] = raw
    artifacts[receipt["receipt_id"]] = receipt_raw
    return CHILD.BraidedChildExecution(receipt_raw, artifacts)


def main():
    n = _spec("synthetic-chain")
    n_raw = CI.canonical_bytes(n)
    n_reference = _reference(
        "cr1-fast-n", "complete-exact-n-presentation@v1", n_raw)
    nf = copy.deepcopy(n)
    nf_raw = CI.canonical_bytes(nf)
    nf_reference = _reference(
        "cr1-fast-nf", PROPOSAL.FUSION_PRESENTATION_PROFILE, nf_raw)
    nfr = copy.deepcopy(n)
    nfr_raw = CI.canonical_bytes(nfr)
    nfr_reference = _reference(
        "cr1-fast-nfr", PROPOSAL.BRAIDED_PRESENTATION_PROFILE, nfr_raw)

    fixed_registry = CR1.compile_scalar_a1_profile_registry_candidate()
    assert tuple(
        row["artifact_schema"]
        for row in fixed_registry.document["body"]["profiles"]
    ) == CR1.FIXED_SCALAR_A1_PROFILE_SCHEMAS
    assert len(CR1.FIXED_SCALAR_A1_PROFILE_SCHEMAS) == 30
    assert {
        CR1.CR1_RUNTIME_SCHEMA,
        CR1.RUNTIME_BOUND_CHAIN_SCHEMA,
        CR1.RUNTIME_BOUND_SYMMETRY_SCHEMA,
        CR1.RECEIPT_STATE_SCHEMA,
        CR1.RECEIPT_ASSEMBLY_SCHEMA,
        CR1.ENVELOPE_BRIDGE.IDENTITY_NODE_SCHEMA,
        CR1.ENVELOPE_BRIDGE.ROOT_SCHEMA,
    } <= set(CR1.FIXED_SCALAR_A1_PROFILE_SCHEMAS)
    assert fixed_registry.document["registry_id"] == (
        CR1.FIXED_SCALAR_A1_PROFILE_REGISTRY_ID)

    # An input artifact cannot expand the fixed role/target universe.  This
    # origin is internally content-bound but deliberately presents an NF
    # object as a producer output, which only the old observed-rule compiler
    # could have taught itself to accept structurally.
    adaptive_origin = PROPOSAL._origin_document(
        "category_coordinates", "scalar-pentagon-normal-return-batch@v1",
        "synthetic_regression", [n_reference], [nf_reference],
        "synthetic/adaptive-role-target", 1, nf_reference)
    adaptive_origin_raw = CI.canonical_bytes(adaptive_origin)
    adaptive_origin_reference = _reference(
        adaptive_origin["origin_id"], PROPOSAL.ORIGIN_SCHEMA,
        adaptive_origin_raw)
    rejects(
        lambda: CR1.CLOSURE.build_closure_manifest(
            [adaptive_origin_reference], [
                (adaptive_origin_reference, adaptive_origin_raw),
                (n_reference, n_raw),
                (nf_reference, nf_raw),
            ], fixed_registry),
        "an input-derived producer-output target expansion")

    fusion_execution = _fusion_execution(nf_reference, nf_raw)
    fusion_receipt_reference = CONTRACT.document_reference(
        fusion_execution.receipt)
    braided_execution = _braided_execution(
        fusion_execution, nfr_reference, nfr_raw)
    fusion_batch = _batch(
        "fusion", [n_reference], [n_raw], nf_reference, nf_raw, nf)
    braiding_batch = _batch(
        "braiding", [nf_reference, fusion_receipt_reference],
        [nf_raw, fusion_execution.artifact_bytes(
            fusion_execution.receipt["receipt_id"])],
        nfr_reference, nfr_raw, nfr)

    closed = CR1.close_scalar_category_receipt_chain(
        fusion_batch, fusion_execution, braiding_batch, braided_execution)
    assert closed.fusion_receipt_raw == fusion_execution.artifact_bytes(
        fusion_execution.receipt["receipt_id"])
    assert closed.braided_receipt_raw == braided_execution.artifact_bytes(
        braided_execution.receipt["receipt_id"])
    assert closed.category_algebra_evaluations_during_closure == 0
    assert closed.scientific_authority is False
    assert closed.manifest["body"]["product_authority"] is False
    assert closed.manifest["body"]["profile_registry"] == (
        fixed_registry.reference)

    alternate_nf = copy.deepcopy(nf)
    alternate_nf["F"] = {
        "1|1|1|1|1|1": {"rat": [1, 1]},
    }
    alternate_nf_raw = CI.canonical_bytes(alternate_nf)
    alternate_nf_reference = _reference(
        "cr1-fast-nf-alternate", PROPOSAL.FUSION_PRESENTATION_PROFILE,
        alternate_nf_raw)
    proposal_rows = [
        ("synthetic/fusion-1", nf_reference, nf_raw, nf),
        ("synthetic/fusion-2", alternate_nf_reference, alternate_nf_raw,
         alternate_nf),
    ]
    two_proposal_batch = _two_proposal_fusion_batch(
        n_reference, n_raw, proposal_rows)
    closed_two = CR1.close_scalar_category_receipt_chain(
        two_proposal_batch, fusion_execution,
        braiding_batch, braided_execution)
    assert closed_two.fusion_receipt_raw == closed.fusion_receipt_raw

    swapped_origin_batch = _two_proposal_fusion_batch(
        n_reference, n_raw, proposal_rows, swap_origin_owners=True)
    rejects(
        lambda: CR1.close_scalar_category_receipt_chain(
            swapped_origin_batch, fusion_execution,
            braiding_batch, braided_execution),
        "a bundle with two exact proposal origins exchanged")

    wrong_parent = "verification-receipt-sha256-" + "0" * 64
    wrong_child = _braided_execution(
        fusion_execution, nfr_reference, nfr_raw,
        parent_receipt_id=wrong_parent)
    rejects(
        lambda: CR1.close_scalar_category_receipt_chain(
            fusion_batch, fusion_execution, braiding_batch, wrong_child),
        "a child receipt with the wrong exact parent")

    symmetry_batch = PROPOSAL.propose_a1_symmetry_category(
        1, source_mode="synthetic_regression")
    assert len(symmetry_batch.proposal_ids) == 1
    symmetry_reference, symmetry_raw = symmetry_batch.proposal(
        symmetry_batch.proposal_ids[0])
    symmetry_execution = _symmetry_execution(
        symmetry_reference, symmetry_raw)
    symmetry_receipt_raw = symmetry_execution.artifact_bytes(
        symmetry_execution.receipt["receipt_id"])

    def forbidden_algebra(*_args, **_kwargs):
        raise AssertionError("CR-1 closure invoked category algebra")

    original_constructor = PROPOSAL.A1.generate_primary
    original_verifier = OBJECT.execute_closed_presentation
    try:
        PROPOSAL.A1.generate_primary = forbidden_algebra
        OBJECT.execute_closed_presentation = forbidden_algebra
        closed_symmetry = CR1.close_a1_symmetry_receipt(
            symmetry_batch, symmetry_execution)
    finally:
        PROPOSAL.A1.generate_primary = original_constructor
        OBJECT.execute_closed_presentation = original_verifier
    assert closed_symmetry.receipt_raw == symmetry_receipt_raw
    assert closed_symmetry.category_algebra_evaluations_during_closure == 0
    assert closed_symmetry.scientific_authority is False
    assert closed_symmetry.manifest["body"]["profile_registry"] == (
        fixed_registry.reference)
    print(
        "solver/verifier CR-1 adapter tests: scalar provenance and A1 "
        "closure PASS")


if __name__ == "__main__":
    main()
