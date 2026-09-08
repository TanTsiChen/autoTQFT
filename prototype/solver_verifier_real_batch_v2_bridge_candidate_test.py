#!/usr/bin/env python3
"""Focused controls for the additive real-batch v1-to-v2 bridge."""

import copy
import pickle

import canonical_identity as CI
import solver_verifier_contract as CONTRACT
import solver_verifier_proposal_adapters as ADAPTER
import solver_verifier_proposal_bundle_v2 as BUNDLE_V2
import solver_verifier_real_batch_v2_bridge_candidate as BRIDGE
import symmetry_a1_s1 as A1


def reject(action, label):
    try:
        action()
    except (TypeError, ValueError, KeyError):
        return
    raise AssertionError("real-batch v2 bridge accepted " + label)


def unsupported(action, label):
    try:
        action()
    except BRIDGE.RealBatchV2BridgeUnsupported:
        return
    except (TypeError, ValueError, KeyError) as exc:
        raise AssertionError(
            "unsupported bridge shape was not typed: " + label) from exc
    raise AssertionError("unsupported bridge shape was accepted: " + label)


def no_normal_return(action, label):
    try:
        action()
    except BRIDGE.RealBatchV2BridgeNoNormalReturn:
        return
    except (TypeError, ValueError, KeyError) as exc:
        raise AssertionError(
            "non-normal producer outcome was not typed: " + label) from exc
    raise AssertionError("non-normal producer outcome was accepted: " + label)


def reference(name, schema, document):
    raw = document if isinstance(document, bytes) else CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(name, schema, raw), raw


def rank_one_spec(cat):
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "R1_REAL_BATCH_V2_BRIDGE",
        "cat": cat,
        "labels": ["1"],
        "unit": "1",
        "N": [["1", "1", "1", 1]],
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }


def scalar_output(mode, rows):
    return {
        "schema": ADAPTER.CATEGORY_OUTPUT_SCHEMA,
        "authority": ADAPTER._OUTPUT_AUTHORITY,
        "mode": mode,
        "execution_outcome": "COMPLETED",
        "detail": "focused real-batch v2 bridge producer return",
        "raw_engine_candidates_seen": len(rows),
        "complete_presentations": copy.deepcopy(rows),
        "scientific_verdict": "NONE",
        "solution_family_exhaustion_authority": False,
        "empty_locus_authority": False,
        "exact_equivalence_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def a1_primary_level_one():
    spec = {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "A1-level-1-fusion-ring",
        "cat": "A1-level-1-positive-q6j-gauge",
        "labels": ["0", "1"],
        "unit": "0",
        "N": [
            ["0", "0", "0", 1],
            ["0", "1", "1", 1],
            ["1", "0", "1", 1],
            ["1", "1", "0", 1],
        ],
        "F": {"1|1|1|1|0|0": {"rat": [-1, 1]}},
        "R": {
            "1|1|0": {
                "coeffs": [1, 0, 1],
                "root_order": "real_imag_lex_exact@v1",
                "root_index": 2,
            },
        },
        "unrecognised": [],
        "multiplicity_free": True,
    }
    primary = {
        "schema": A1.PRIMARY_SCHEMA,
        "level": 1,
        "standard_zeta": {
            "coeffs": [1, 0, 0, 0, -1, 0, 0, 0, 1],
            "root_order": "real_imag_lex_exact@v1",
            "root_index": 8,
        },
        "qfactorial_index_max": 3,
        "spec": spec,
        "coverage": {
            "fusion_nonzero_row_count": 4,
            "required_all_nonunit_F_key_count": 1,
            "emitted_all_nonunit_F_key_count": 1,
            "required_all_nonunit_R_key_count": 1,
            "emitted_all_nonunit_R_key_count": 1,
        },
        "producer_checks": copy.deepcopy(A1.PRODUCER_CHECKS),
    }
    A1.validate_primary_output(primary, expected_level=1)
    return primary


def clone_batch(batch, *, artifacts=None, request_raw=None, bundle_raw=None):
    if artifacts is None:
        artifacts = {
            artifact_id: batch.artifact_bytes(artifact_id)
            for artifact_id in batch.artifact_ids
        }
    return ADAPTER.ResolvedProposalBatch(
        CI.canonical_bytes(batch.request) if request_raw is None else request_raw,
        CI.canonical_bytes(batch.bundle) if bundle_raw is None else bundle_raw,
        artifacts, batch.detail)


def producer_id(batch):
    for proposal in batch.bundle["body"]["proposals"]:
        origin_id = proposal["origin_ids"][0]
        origin = CI.loads_exact_json(
            batch.artifact_bytes(origin_id).decode("utf-8"))
        return origin["body"]["producer_artifacts"][0]["artifact_id"]
    raise AssertionError("positive control batch has no producer origin")


def assert_authority_boundary(result, source_batch):
    envelope = result.envelope
    body = envelope["body"]
    assert result.v1_bundle["bundle_id"] == source_batch.bundle["bundle_id"]
    assert body["v1_proposal_bundle_reference"]["artifact_id"] == (
        source_batch.bundle["bundle_id"])
    assert body["v2_proposal_bundle_reference"]["artifact_id"] == (
        result.v2_bundle["bundle_id"])
    assert body["normal_return_replay_receipt_reference"]["artifact_id"] == (
        result.normal_return_replay_receipt["receipt_id"])
    assert body["bridged_declared_invocation_count"] == 1
    assert body["v1_bundle_identity_preserved"] is True
    assert body["v2_bundle_identity_preserved"] is True
    assert body["normal_return_replay_completed"] is True
    assert body["producer_or_solver_reinvoked"] is False
    assert body["category_verifier_replayed"] is False
    assert body["source_adapter_factory_authenticated"] is False
    assert body["producer_normal_return_causally_established"] is False
    assert body["causal_invocation_provenance_authority"] is False
    assert body["process_local_only"] is True
    assert result.scientific_authority is False
    assert result.durable_handoff_authority is False
    assert result.arbitrary_interruption_losslessness_authority is False
    assert result.producer_invocations_during_bridge == 0
    assert result.category_verifier_evaluations_during_bridge == 0
    for field, value in body.items():
        if field.endswith("_authority"):
            assert value is False, field
    receipt_body = result.normal_return_replay_receipt["body"]
    assert receipt_body["arbitrary_interruption_losslessness_authority"] is False
    assert receipt_body["scientific_verdict"] == "NONE"
    assert result.v2_bundle["body"]["scientific_verdict"] == "NONE"
    assert result.v2_bundle["body"]["proposal_accounting"][
        "d5_lossless_accounting_authority"] is False


def main():
    calls = {"fusion": 0, "braiding": 0, "a1": 0, "verifier": 0}
    n_document = rank_one_spec("n-only")
    n_raw = CI.canonical_bytes(n_document)
    n_reference = CONTRACT.artifact_reference(
        "real-batch-v2-bridge-n", "complete-exact-n-presentation@v1", n_raw)
    # Rank one has no stored nonunit F coordinates; the exact request and
    # typed NF proposal reference, rather than dictionary nonemptiness,
    # distinguish the completed F parent from the N-only input.
    f_document = rank_one_spec("n-only")
    fusion_rows = [
        {"origin_id": "real/fusion-return-1", "spec": f_document},
        {"origin_id": "real/fusion-return-2", "spec": f_document},
    ]
    braiding_rows = [
        {"origin_id": "real/braiding-return-1", "spec": f_document},
    ]
    outputs = {
        "fusion": scalar_output("fusion", fusion_rows),
        "braiding": scalar_output("braiding", braiding_rows),
    }
    original_driver = ADAPTER._run_category_driver
    original_parent_validator = ADAPTER.CHILD._validate_parent_execution
    original_generate = ADAPTER.A1.generate_primary

    def counted_driver(mode, _raw, _environment):
        calls[mode] += 1
        return copy.deepcopy(outputs[mode])

    ADAPTER._run_category_driver = counted_driver
    try:
        fusion_batch = ADAPTER.propose_scalar_fusion_children(
            n_reference, n_raw, source_mode="synthetic_regression")
        f_reference, f_raw = fusion_batch.proposal(
            fusion_batch.proposal_ids[0])
        outputs["fusion"] = scalar_output("fusion", [])
        empty_completed_batch = ADAPTER.propose_scalar_fusion_children(
            n_reference, n_raw, source_mode="synthetic_regression")
        outputs["fusion"]["execution_outcome"] = "UNSUPPORTED"
        outputs["fusion"]["detail"] = (
            "focused unsupported empty producer-shaped return")
        empty_unsupported_batch = ADAPTER.propose_scalar_fusion_children(
            n_reference, n_raw, source_mode="synthetic_regression")
        outputs["fusion"]["execution_outcome"] = "IMPLEMENTATION_FAILURE"
        outputs["fusion"]["detail"] = (
            "focused implementation-failure producer diagnostic")
        empty_implementation_failure_batch = (
            ADAPTER.propose_scalar_fusion_children(
                n_reference, n_raw, source_mode="synthetic_regression"))
        parent_receipt_reference, parent_receipt_raw = reference(
            "real-batch-v2-bridge-parent-receipt",
            CONTRACT.RECEIPT_SCHEMA,
            {"fixture": "positive exact parent receipt"})

        def resolved_parent(_execution):
            return (
                {"fixture": "positive exact parent receipt"},
                parent_receipt_reference, parent_receipt_raw,
                f_reference, f_raw,
            )

        ADAPTER.CHILD._validate_parent_execution = resolved_parent
        braiding_batch = ADAPTER.propose_scalar_braiding_children(
            object(), source_mode="synthetic_regression")

        primary = a1_primary_level_one()

        def counted_generate(level, *, environment=None, launch_observer=None):
            assert level == 1
            assert isinstance(environment, dict)
            assert launch_observer is None
            calls["a1"] += 1
            return copy.deepcopy(primary)

        ADAPTER.A1.generate_primary = counted_generate
        a1_batch = ADAPTER.propose_a1_symmetry_category(
            1, source_mode="synthetic_regression")
    finally:
        ADAPTER._run_category_driver = original_driver
        ADAPTER.CHILD._validate_parent_execution = original_parent_validator
        ADAPTER.A1.generate_primary = original_generate

    assert calls == {"fusion": 4, "braiding": 1, "a1": 1, "verifier": 0}
    source_bundle_bytes = {
        id(batch): CI.canonical_bytes(batch.bundle)
        for batch in (fusion_batch, braiding_batch, a1_batch)
    }

    def forbidden(*_args, **_kwargs):
        calls["verifier"] += 1
        raise AssertionError("real-batch bridge replayed solver/verifier algebra")

    original_driver = ADAPTER._run_category_driver
    original_generate = ADAPTER.A1.generate_primary
    original_primary_verifier = ADAPTER.OBJECT.execute_closed_presentation
    original_child_verifier = ADAPTER.CHILD.execute_braided_child_presentation
    ADAPTER._run_category_driver = forbidden
    ADAPTER.A1.generate_primary = forbidden
    ADAPTER.OBJECT.execute_closed_presentation = forbidden
    ADAPTER.CHILD.execute_braided_child_presentation = forbidden
    try:
        fusion_bridge = BRIDGE.bridge_resolved_proposal_batch(fusion_batch)
        braiding_bridge = BRIDGE.bridge_resolved_proposal_batch(braiding_batch)
        a1_bridge = BRIDGE.bridge_resolved_proposal_batch(a1_batch)
        empty_completed_bridge = BRIDGE.bridge_resolved_proposal_batch(
            empty_completed_batch)
        no_normal_return(
            lambda: BRIDGE.bridge_resolved_proposal_batch(
                empty_unsupported_batch),
            "UNSUPPORTED diagnostic with process-success-shaped bytes")
        no_normal_return(
            lambda: BRIDGE.bridge_resolved_proposal_batch(
                empty_implementation_failure_batch),
            "IMPLEMENTATION_FAILURE diagnostic with process-success-shaped "
            "bytes")
    finally:
        ADAPTER._run_category_driver = original_driver
        ADAPTER.A1.generate_primary = original_generate
        ADAPTER.OBJECT.execute_closed_presentation = original_primary_verifier
        ADAPTER.CHILD.execute_braided_child_presentation = original_child_verifier
    assert calls == {"fusion": 4, "braiding": 1, "a1": 1, "verifier": 0}

    for result, batch in (
            (fusion_bridge, fusion_batch),
            (braiding_bridge, braiding_batch),
            (a1_bridge, a1_batch)):
        assert_authority_boundary(result, batch)
        assert all(
            isinstance(result.artifact_bytes(artifact_id), bytes)
            for artifact_id in result.artifact_ids)
        assert CI.canonical_bytes(batch.bundle) == source_bundle_bytes[id(batch)]
        reject(lambda result=result: copy.copy(result), "a copyable result")
        reject(lambda result=result: copy.deepcopy(result), "a deepcopy result")
        reject(lambda result=result: pickle.dumps(result), "a serializable result")

    fusion_accounting = fusion_bridge.v2_bundle["body"][
        "proposal_accounting"]
    assert fusion_accounting[
        "adapter_declared_normal_return_presentations_observed"] == 2
    assert fusion_accounting["distinct_complete_presentations"] == 1
    assert fusion_accounting["byte_duplicate_materializations"] == 1
    assert fusion_bridge.normal_return_replay_receipt["body"][
        "byte_duplicate_materialization_count"] == 1
    assert fusion_accounting["raw_candidate_accounting"]["state"] == (
        BUNDLE_V2.RAW_NOT_EXPOSED)
    assert braiding_bridge.v2_bundle["body"]["proposal_accounting"][
        "raw_candidate_accounting"]["state"] == BUNDLE_V2.RAW_NOT_EXPOSED
    assert a1_bridge.v2_bundle["body"]["proposal_accounting"][
        "raw_candidate_accounting"]["state"] == (
            BUNDLE_V2.RAW_NOT_APPLICABLE_CONSTRUCTOR)

    for result, batch, outcome in (
            (empty_completed_bridge, empty_completed_batch, "COMPLETED"),):
        assert_authority_boundary(result, batch)
        body = result.v2_bundle["body"]
        accounting = body["proposal_accounting"]
        assert body["execution_outcome"] == outcome
        assert body["proposals"] == []
        assert body["certificate_candidates"] == []
        assert body["resume_frontiers"] == []
        assert accounting[
            "adapter_declared_normal_return_presentations_observed"] == 0
        assert accounting["distinct_complete_presentations"] == 0
        assert accounting["byte_duplicate_materializations"] == 0
        receipt = result.normal_return_replay_receipt["body"]
        assert receipt["reconstructed_presentations"] == []
        assert receipt["proposal_artifacts"] == []
        assert receipt[
            "authenticated_normal_return_presentation_count"] == 0
        assert receipt["distinct_proposal_count"] == 0
        assert receipt["byte_duplicate_materialization_count"] == 0
        assert "empty_locus_authority" not in receipt
        assert receipt["scientific_verdict"] == "NONE"
        assert all(
            value is False for field, value in receipt.items()
            if field.endswith("_authority"))
        assert receipt["search_exhaustion_authority"] is False
        assert receipt["family_exhaustion_authority"] is False
        assert receipt["coverage_authority"] is False

    artifacts = {
        artifact_id: fusion_batch.artifact_bytes(artifact_id)
        for artifact_id in fusion_batch.artifact_ids
    }
    mutable = dict(artifacts)
    mutable[fusion_batch.bundle["bundle_id"]] = bytearray(
        mutable[fusion_batch.bundle["bundle_id"]])
    reject(
        lambda: BRIDGE.bridge_resolved_proposal_batch(
            clone_batch(fusion_batch, artifacts=mutable)),
        "mutable retained v1 bundle bytes")

    request_id = CONTRACT.document_reference(
        fusion_batch.request)["artifact_id"]
    mutable = dict(artifacts)
    mutable[request_id] = bytearray(mutable[request_id])
    reject(
        lambda: BRIDGE.bridge_resolved_proposal_batch(
            clone_batch(fusion_batch, artifacts=mutable)),
        "mutable retained request bytes")

    producer = producer_id(fusion_batch)
    tampered = dict(artifacts)
    tampered[producer] += b" "
    reject(
        lambda: BRIDGE.bridge_resolved_proposal_batch(
            clone_batch(fusion_batch, artifacts=tampered)),
        "tampered producer-return bytes")

    proposal = fusion_batch.proposal_ids[0]
    tampered = dict(artifacts)
    tampered[proposal] += b" "
    reject(
        lambda: BRIDGE.bridge_resolved_proposal_batch(
            clone_batch(fusion_batch, artifacts=tampered)),
        "tampered proposal bytes")

    origin = fusion_batch.bundle["body"]["proposals"][0]["origin_ids"][0]
    tampered = dict(artifacts)
    tampered[origin] += b" "
    reject(
        lambda: BRIDGE.bridge_resolved_proposal_batch(
            clone_batch(fusion_batch, artifacts=tampered)),
        "tampered origin bytes")

    v1_raw = CI.canonical_bytes(fusion_batch.bundle)
    reject(
        lambda: BRIDGE.bridge_resolved_proposal_batch(
            clone_batch(fusion_batch, bundle_raw=v1_raw + b" ")),
        "noncanonical v1 bundle bytes")

    # A structurally valid remint is still not allowed to rewrite an origin
    # assignment.  Retain the real artifacts, replace one origin with a new
    # identity, and bind the changed v1 bytes under their own exact bundle ID;
    # the bridge must reject the missing/reassigned exact origin rather than
    # treating v1 validation as producer authentication.
    changed_v1 = copy.deepcopy(fusion_batch.bundle)
    changed_origins = changed_v1["body"]["proposals"][0]["origin_ids"]
    changed_origins[0] = "proposal-origin-sha256-" + "0" * 64
    changed_origins.sort()
    changed_v1 = CONTRACT._mint_document(
        CONTRACT.BUNDLE_SCHEMA, changed_v1["body"])
    CONTRACT.validate_solver_proposal_bundle(
        changed_v1, fusion_batch.request)
    changed_v1_raw = CI.canonical_bytes(changed_v1)
    changed_v1_artifacts = dict(artifacts)
    del changed_v1_artifacts[fusion_batch.bundle["bundle_id"]]
    changed_v1_artifacts[changed_v1["bundle_id"]] = changed_v1_raw
    reject(
        lambda: BRIDGE.bridge_resolved_proposal_batch(
            clone_batch(
                fusion_batch, artifacts=changed_v1_artifacts,
                bundle_raw=changed_v1_raw)),
        "a validly reminted v1 origin reassignment")

    cross_artifacts = {
        artifact_id: fusion_batch.artifact_bytes(artifact_id)
        for artifact_id in fusion_batch.artifact_ids
    }
    cross_artifacts.update({
        artifact_id: braiding_batch.artifact_bytes(artifact_id)
        for artifact_id in braiding_batch.artifact_ids
    })
    cross = ADAPTER.ResolvedProposalBatch(
        CI.canonical_bytes(fusion_batch.request),
        CI.canonical_bytes(braiding_batch.bundle),
        cross_artifacts, "cross-route control")
    reject(
        lambda: BRIDGE.bridge_resolved_proposal_batch(cross),
        "a v1 bundle from another direct route")

    unsupported(
        lambda: BRIDGE.bridge_resolved_proposal_batch(
            (fusion_batch, braiding_batch)),
        "multiple real batches")

    original_replay = BRIDGE.REPLAY.replay_normal_return

    def mutating_replay(request, bundle, resolver):
        receipt = original_replay(request, bundle, resolver)
        resolver[producer] = resolver[producer] + b" "
        return receipt

    BRIDGE.REPLAY.replay_normal_return = mutating_replay
    try:
        reject(
            lambda: BRIDGE.bridge_resolved_proposal_batch(fusion_batch),
            "a replay that mutated the retained artifact closure")
    finally:
        BRIDGE.REPLAY.replay_normal_return = original_replay

    print(
        "solver_verifier_real_batch_v2_bridge_candidate_test: three synthetic "
        "producer-shaped direct-route closures bridge unchanged v1 bytes to "
        "one exact v2 invocation declaration and producer-specific replay; "
        "UNSUPPORTED and IMPLEMENTATION_FAILURE diagnostics cannot become "
        "NORMAL_RETURN invocations, duplicate materializations "
        "are retained, tampering/cross-route/multi-batch inputs fail closed, "
        "and no solver, constructor, category verifier, durability, arbitrary-"
        "interruption, verdict, identity, admission, release, writer, or "
        "product or causal-invocation provenance authority is introduced; "
        "real runtime integration remains a separate vertical")


if __name__ == "__main__":
    main()
