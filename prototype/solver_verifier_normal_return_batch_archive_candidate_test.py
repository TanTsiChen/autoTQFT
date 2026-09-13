#!/usr/bin/env python3
"""Adversarial controls for durable-before-selection batch retention."""

from autotqft.completion import contract as COMPLETION
import copy
import os
import pickle
import sys
import tempfile
import types

import canonical_identity as CI
import closed_artifact_archive as ARCHIVE
import solver_verifier_contract as CONTRACT
from solver_verifier_contract_test import mint_document_body
import solver_verifier_normal_return_batch_archive_candidate as BATCH_ARCHIVE
import solver_verifier_normal_return_replay_candidate as REPLAY
import solver_verifier_proposal_adapters as ADAPTER
import solver_verifier_proposal_bundle_v2 as BUNDLE_V2
import symmetry_a1_s1 as A1


class SimulatedCrash(RuntimeError):
    pass


def reject(action, label, expected=(TypeError, ValueError, KeyError)):
    try:
        action()
    except expected:
        return
    raise AssertionError("normal-return batch archive accepted " + label)


def parent_spec():
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "NORMAL_RETURN_BATCH_ARCHIVE_VEC_Z2",
        "cat": "normal-return-batch-archive-parent",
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


def fusion_child(parent, sign):
    child = copy.deepcopy(parent)
    child["F"] = {"x|x|x|x|1|1": {"rat": [sign, 1]}}
    return child


def category_output(rows):
    return {
        "schema": ADAPTER.CATEGORY_OUTPUT_SCHEMA,
        "authority": ADAPTER._OUTPUT_AUTHORITY,
        "mode": "fusion",
        "execution_outcome": "COMPLETED",
        "detail": "focused A(o1,o2 duplicate) plus B(o3) archive return",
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


def build_batch():
    parent = parent_spec()
    parent_raw = CI.canonical_bytes(parent)
    parent_reference = CONTRACT.artifact_reference(
        "normal-return-batch-archive-n-parent",
        "complete-exact-n-presentation@v1", parent_raw)
    request = COMPLETION.build_request(
        query_kind="find_one_presentation",
        target_profile="fusion-category-validity@v1",
        presentation_profile=ADAPTER.FUSION_PRESENTATION_PROFILE,
        input_artifacts=[parent_reference],
        exact_coordinate_domain=parent_reference,
        solver_route_profile=REPLAY.FUSION_ROUTE,
        equivalence_profile="no-equivalence-claim@v1",
        source_mode="synthetic_regression")
    rows = [
        {"origin_id": "archive/o1", "spec": fusion_child(parent, -1)},
        {"origin_id": "archive/o2", "spec": fusion_child(parent, -1)},
        {"origin_id": "archive/o3", "spec": fusion_child(parent, 1)},
    ]
    output = category_output(rows)
    ADAPTER._validate_category_output(output, "fusion", parent)
    output_raw = CI.canonical_bytes(output)
    output_reference = CONTRACT.artifact_reference(
        "category-producer-output-sha256-" + REPLAY._sha256(output_raw),
        ADAPTER.CATEGORY_OUTPUT_SCHEMA, output_raw)
    batch = COMPLETION.materialize_batch(
        request, rows, "COMPLETED", len(rows), output["detail"],
        lane="category_coordinates",
        route=REPLAY.FUSION_ROUTE,
        source_mode="synthetic_regression",
        presentation_profile=ADAPTER.FUSION_PRESENTATION_PROFILE,
        input_artifacts=[parent_reference],
        retained_input_bytes=[(parent_reference, parent_raw)],
        producer_artifacts=[output_reference],
        retained_producer_bytes=[(output_reference, output_raw)])
    return batch


def proposal_roles(batch):
    result = {}
    for row in batch.bundle["body"]["proposals"]:
        reference = row["proposal_artifact"]
        spec = CI.loads_exact_json(
            batch.artifact_bytes(reference["artifact_id"]).decode("utf-8"))
        sign = spec["F"]["x|x|x|x|1|1"]["rat"][0]
        result["A" if sign == -1 else "B"] = (
            reference["artifact_id"], tuple(row["origin_ids"]))
    assert set(result) == {"A", "B"}
    assert len(result["A"][1]) == 2
    assert len(result["B"][1]) == 1
    return result


def remint_invocation(invocation):
    invocation["invocation_id"] = BUNDLE_V2._invocation_id({
        key: value for key, value in invocation.items()
        if key != "invocation_id"})


def owner_swapped_v2(state):
    bundle = copy.deepcopy(state["v2_bundle"])
    first, second = bundle["body"]["proposals"]
    first_owner = first["origin_ids"][0]
    second_owner = second["origin_ids"][0]
    first["origin_ids"][0] = second_owner
    second["origin_ids"][0] = first_owner
    first["origin_ids"].sort()
    second["origin_ids"].sort()
    invocation = bundle["body"]["proposal_accounting"]["invocations"][0]
    invocation["observed_presentations"] = sorted(
        ({
            "origin_id": origin_id,
            "proposal_artifact": copy.deepcopy(row["proposal_artifact"]),
        } for row in bundle["body"]["proposals"]
         for origin_id in row["origin_ids"]),
        key=lambda row: (
            row["origin_id"], row["proposal_artifact"]["artifact_id"]))
    remint_invocation(invocation)
    bundle["bundle_id"] = BUNDLE_V2._bundle_id(bundle["body"])
    BUNDLE_V2.validate_solver_proposal_bundle(bundle, state["request"])
    return bundle


def owner_swapped_v1(batch):
    bundle = copy.deepcopy(batch.bundle)
    first, second = bundle["body"]["proposals"]
    first_owner = first["origin_ids"][0]
    second_owner = second["origin_ids"][0]
    first["origin_ids"][0] = second_owner
    second["origin_ids"][0] = first_owner
    first["origin_ids"].sort()
    second["origin_ids"].sort()
    bundle = mint_document_body(CONTRACT.BUNDLE_SCHEMA, bundle["body"])
    COMPLETION.validate_bundle(bundle, batch.request)
    return bundle


def roots(archive):
    directory = os.path.join(archive, "roots")
    if not os.path.isdir(directory):
        return []
    return [name for name in os.listdir(directory) if not name.startswith(".")]


def reject_archive(session, batch, label):
    with tempfile.TemporaryDirectory() as temporary:
        reject(
            lambda: session.archive_batch(
                batch, os.path.join(temporary, "archive")),
            label)


def in_memory_only_state(session, batch):
    """Reproduce the old private-token exploit without publishing a root."""
    return reopen_state(session, BATCH_ARCHIVE._state_from_batch(batch))


def reopen_state(session, state):
    """Assemble retained bytes without trusting an in-memory projection."""
    root = BATCH_ARCHIVE._build_archive_root(state)
    root_raw = CI.canonical_bytes(root)
    root_reference = BATCH_ARCHIVE.archive_root_reference(root)
    assignments = [
        (reference, state["resolver"][artifact_id])
        for artifact_id, reference in sorted(state["references"].items())]
    assignments.append((root_reference, root_raw))
    resolved, _canonical_assignments = (
        BATCH_ARCHIVE.CLOSURE.build_and_resolve_closure(
            [root_reference], assignments, session._registry))
    return BATCH_ARCHIVE._state_from_loaded_closure(resolved)


def unsupported(action, label):
    try:
        action()
    except BATCH_ARCHIVE.NormalReturnBatchArchiveUnsupported:
        return
    except (TypeError, ValueError, KeyError) as exc:
        raise AssertionError(
            "unsupported bridge shape was not typed: " + label) from exc
    raise AssertionError("unsupported bridge shape was accepted: " + label)


def no_normal_return(action, label):
    try:
        action()
    except BATCH_ARCHIVE.NormalReturnBatchNoNormalReturn:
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
    return COMPLETION.MaterializedProposalBatch(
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
    envelope = result["envelope"]
    body = envelope["body"]
    assert result["v1_bundle"]["bundle_id"] == source_batch.bundle["bundle_id"]
    assert body["v1_proposal_bundle_reference"]["artifact_id"] == (
        source_batch.bundle["bundle_id"])
    assert body["v2_proposal_bundle_reference"]["artifact_id"] == (
        result["v2_bundle"]["bundle_id"])
    assert body["normal_return_replay_receipt_reference"]["artifact_id"] == (
        result["replay_receipt"]["receipt_id"])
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
    for field, value in body.items():
        if field.endswith("_authority"):
            assert value is False, field
    receipt_body = result["replay_receipt"]["body"]
    assert receipt_body["arbitrary_interruption_losslessness_authority"] is False
    assert receipt_body["scientific_verdict"] == "NONE"
    assert result["v2_bundle"]["body"]["scientific_verdict"] == "NONE"
    assert result["v2_bundle"]["body"]["proposal_accounting"][
        "d5_lossless_accounting_authority"] is False


def projection_controls():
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
        fusion_state = BATCH_ARCHIVE._state_from_batch(fusion_batch)
        braiding_state = BATCH_ARCHIVE._state_from_batch(braiding_batch)
        a1_state = BATCH_ARCHIVE._state_from_batch(a1_batch)
        empty_completed_state = BATCH_ARCHIVE._state_from_batch(
            empty_completed_batch)
        no_normal_return(
            lambda: BATCH_ARCHIVE._state_from_batch(
                empty_unsupported_batch),
            "UNSUPPORTED diagnostic with process-success-shaped bytes")
        no_normal_return(
            lambda: BATCH_ARCHIVE._state_from_batch(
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
            (fusion_state, fusion_batch),
            (braiding_state, braiding_batch),
            (a1_state, a1_batch)):
        assert_authority_boundary(result, batch)
        assert all(
            isinstance(raw, bytes) for raw in result["resolver"].values())
        assert CI.canonical_bytes(batch.bundle) == source_bundle_bytes[id(batch)]

    fusion_accounting = fusion_state["v2_bundle"]["body"][
        "proposal_accounting"]
    assert fusion_accounting[
        "adapter_declared_normal_return_presentations_observed"] == 2
    assert fusion_accounting["distinct_complete_presentations"] == 1
    assert fusion_accounting["byte_duplicate_materializations"] == 1
    assert fusion_state["replay_receipt"]["body"][
        "byte_duplicate_materialization_count"] == 1
    assert fusion_accounting["raw_candidate_accounting"]["state"] == (
        BUNDLE_V2.RAW_NOT_EXPOSED)
    assert braiding_state["v2_bundle"]["body"]["proposal_accounting"][
        "raw_candidate_accounting"]["state"] == BUNDLE_V2.RAW_NOT_EXPOSED
    assert a1_state["v2_bundle"]["body"]["proposal_accounting"][
        "raw_candidate_accounting"]["state"] == (
            BUNDLE_V2.RAW_NOT_APPLICABLE_CONSTRUCTOR)

    for result, batch, outcome in (
            (empty_completed_state, empty_completed_batch, "COMPLETED"),):
        assert_authority_boundary(result, batch)
        body = result["v2_bundle"]["body"]
        accounting = body["proposal_accounting"]
        assert body["execution_outcome"] == outcome
        assert body["proposals"] == []
        assert body["certificate_candidates"] == []
        assert body["resume_frontiers"] == []
        assert accounting[
            "adapter_declared_normal_return_presentations_observed"] == 0
        assert accounting["distinct_complete_presentations"] == 0
        assert accounting["byte_duplicate_materializations"] == 0
        receipt = result["replay_receipt"]["body"]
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
        lambda: BATCH_ARCHIVE._state_from_batch(
            clone_batch(fusion_batch, artifacts=mutable)),
        "mutable retained v1 bundle bytes")

    request_id = CONTRACT.document_reference(
        fusion_batch.request)["artifact_id"]
    mutable = dict(artifacts)
    mutable[request_id] = bytearray(mutable[request_id])
    reject(
        lambda: BATCH_ARCHIVE._state_from_batch(
            clone_batch(fusion_batch, artifacts=mutable)),
        "mutable retained request bytes")

    producer = producer_id(fusion_batch)
    tampered = dict(artifacts)
    tampered[producer] += b" "
    reject(
        lambda: BATCH_ARCHIVE._state_from_batch(
            clone_batch(fusion_batch, artifacts=tampered)),
        "tampered producer-return bytes")

    proposal = fusion_batch.proposal_ids[0]
    tampered = dict(artifacts)
    tampered[proposal] += b" "
    reject(
        lambda: BATCH_ARCHIVE._state_from_batch(
            clone_batch(fusion_batch, artifacts=tampered)),
        "tampered proposal bytes")

    origin = fusion_batch.bundle["body"]["proposals"][0]["origin_ids"][0]
    tampered = dict(artifacts)
    tampered[origin] += b" "
    reject(
        lambda: BATCH_ARCHIVE._state_from_batch(
            clone_batch(fusion_batch, artifacts=tampered)),
        "tampered origin bytes")

    v1_raw = CI.canonical_bytes(fusion_batch.bundle)
    reject(
        lambda: BATCH_ARCHIVE._state_from_batch(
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
    changed_v1 = mint_document_body(
        CONTRACT.BUNDLE_SCHEMA, changed_v1["body"])
    COMPLETION.validate_bundle(
        changed_v1, fusion_batch.request)
    changed_v1_raw = CI.canonical_bytes(changed_v1)
    changed_v1_artifacts = dict(artifacts)
    del changed_v1_artifacts[fusion_batch.bundle["bundle_id"]]
    changed_v1_artifacts[changed_v1["bundle_id"]] = changed_v1_raw
    reject(
        lambda: BATCH_ARCHIVE._state_from_batch(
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
    cross = COMPLETION.MaterializedProposalBatch(
        CI.canonical_bytes(fusion_batch.request),
        CI.canonical_bytes(braiding_batch.bundle),
        cross_artifacts, "cross-route control")
    reject(
        lambda: BATCH_ARCHIVE._state_from_batch(cross),
        "a v1 bundle from another direct route")

    unsupported(
        lambda: BATCH_ARCHIVE._state_from_batch(
            (fusion_batch, braiding_batch)),
        "multiple real batches")

    original_replay = REPLAY.replay_normal_return

    def mutating_replay(request, bundle, resolver):
        receipt = original_replay(request, bundle, resolver)
        resolver[producer] = resolver[producer] + b" "
        return receipt

    REPLAY.replay_normal_return = mutating_replay
    try:
        reject(
            lambda: BATCH_ARCHIVE._state_from_batch(fusion_batch),
            "a replay that mutated the retained artifact closure")
    finally:
        REPLAY.replay_normal_return = original_replay

    print("normal-return projection: F/R/A1/empty, ownership, diagnostics and no algebra PASS")


def main():
    projection_controls()
    batch = build_batch()
    roles = proposal_roles(batch)
    a_id, a_origins = roles["A"]
    b_id, b_origins = roles["B"]
    assert set(a_origins).isdisjoint(b_origins)
    session = BATCH_ARCHIVE.open_normal_return_batch_archive_session()
    assert session.scientific_authority is False
    assert session.writer_authority is False
    reject(lambda: pickle.dumps(session), "a serialized archive session")

    # Archiving may reopen exact producer-return bytes, but must not invoke a
    # solver, category verifier, selection policy, or independent C7 replay.
    originals = (
        ADAPTER._run_category_driver,
        ADAPTER.verify_one_proposal,
        ADAPTER.A1.generate_primary,
        BATCH_ARCHIVE.qualify_archived_proposal,
    )

    def fatal(*_args, **_kwargs):
        raise AssertionError("forbidden heavy/downstream operation during archive")

    ADAPTER._run_category_driver = fatal
    ADAPTER.verify_one_proposal = fatal
    ADAPTER.A1.generate_primary = fatal
    BATCH_ARCHIVE.qualify_archived_proposal = fatal
    assert all(
        getattr(value, "__name__", "") !=
            "solver_verifier_cr1_independent_c7"
        for value in BATCH_ARCHIVE.__dict__.values())
    c7_module_name = "solver_verifier_cr1_independent_c7"
    prior_c7_module = sys.modules.get(c7_module_name)
    fake_c7 = types.ModuleType(c7_module_name)
    fake_c7.validate_replay = fatal
    sys.modules[c7_module_name] = fake_c7
    positive_temporary = tempfile.TemporaryDirectory()
    archive = os.path.join(positive_temporary.name, "archive")
    try:
        capability = session.archive_batch(batch, archive)
        assert capability.archive_persistence_authority is False
        assert capability.archive_observation_authority is False
        assert capability.arbitrary_interruption_losslessness_authority \
            is False
        assert capability.scientific_authority is False
        assert capability.release_authority is False
        assert capability.writer_authority is False
        assert set(capability.proposal_ids) == {a_id, b_id}
        manifest_id = capability.manifest_id
        reject(
            lambda: pickle.dumps(capability),
            "a serialized fresh-loaded handle")
        # The public load path creates another zero-authority handle only
        # after a physical root/object replay.
        reloaded = session.load(archive, manifest_id)
        assert reloaded.root_id == capability.root_id
    finally:
        if prior_c7_module is None:
            del sys.modules[c7_module_name]
        else:
            sys.modules[c7_module_name] = prior_c7_module
        (
            ADAPTER._run_category_driver,
            ADAPTER.verify_one_proposal,
            ADAPTER.A1.generate_primary,
            BATCH_ARCHIVE.qualify_archived_proposal,
        ) = originals

    qa = reloaded.qualify(a_id)
    qb = reloaded.qualify(b_id)
    for qualification in (qa, qb):
        BATCH_ARCHIVE.validate_selection_qualification_with_archive(
            qualification, reloaded)
        body = qualification["body"]
        assert body["archive_manifest_id"] == reloaded.manifest_id
        assert body["fresh_archive_reload_observed"] is True
        assert body["archive_session_load_path_exercised"] is True
        assert body["standalone_document_establishes_physical_archive"] \
            is False
        assert body["archive_aware_revalidation_required"] is True
        assert body["archive_persistence_authority"] is False
        assert body["archive_observation_authority"] is False
        assert body["producer_normal_return_causally_established"] is False
        assert body["arbitrary_interruption_losslessness_authority"] is False
        assert body["scientific_verdict"] == "NONE"
        for field, value in body.items():
            if field.endswith("_authority"):
                assert value is False, field
    assert {
        row["artifact_id"]
        for row in qa["body"]["selected_origin_artifacts"]} == set(a_origins)
    assert {
        row["artifact_id"]
        for row in qb["body"]["selected_origin_artifacts"]} == set(b_origins)
    assert qa["body"]["selected_origin_count"] == 2
    assert qb["body"]["selected_origin_count"] == 1

    # One transaction-scoped multi-selection performs one complete physical
    # load, retains the whole validated batch, and derives both owner sets.
    # Archive-aware multi-validation performs one further complete load; it
    # must not regress to one O(batch) load per proposal.
    physical_loads = {"count": 0}
    index_builds = {"count": 0}
    original_physical_load = ARCHIVE.DurableClosureArchiveSession.load
    original_selection_indexes = BATCH_ARCHIVE._selection_indexes

    def counted_physical_load(archive_session, *args, **kwargs):
        physical_loads["count"] += 1
        return original_physical_load(archive_session, *args, **kwargs)

    def counted_selection_indexes(*args, **kwargs):
        index_builds["count"] += 1
        return original_selection_indexes(*args, **kwargs)

    ARCHIVE.DurableClosureArchiveSession.load = counted_physical_load
    BATCH_ARCHIVE._selection_indexes = counted_selection_indexes
    try:
        qualified_many = reloaded.qualify_many()
        assert physical_loads["count"] == 1
        assert index_builds["count"] == 1
        assert tuple(
            row["body"]["selected_proposal"]["artifact_id"]
            for row in qualified_many) == tuple(sorted((a_id, b_id)))
        assert qualified_many == (
            qa if a_id < b_id else qb,
            qb if a_id < b_id else qa,
        )
        validated_many = (
            BATCH_ARCHIVE.validate_selection_qualifications_with_archive(
                tuple(reversed(qualified_many)), reloaded))
        assert validated_many == qualified_many
        assert physical_loads["count"] == 2
        assert index_builds["count"] == 2
    finally:
        ARCHIVE.DurableClosureArchiveSession.load = original_physical_load
        BATCH_ARCHIVE._selection_indexes = original_selection_indexes
    assert reloaded.qualify_many([a_id]) == (qa,)
    loaded_state = BATCH_ARCHIVE._capability_state(reloaded)
    indexed_root_id, proposals_by_id, origins_by_id = (
        BATCH_ARCHIVE._selection_indexes(loaded_state))
    assert indexed_root_id == loaded_state["root"]["root_id"]
    reject(
        lambda: BATCH_ARCHIVE._qualification_from_state(
            loaded_state, a_id, selection_indexes=(
                "another-archive-root", proposals_by_id, origins_by_id)),
        "selection indexes reused across archive roots")
    reject(
        lambda: reloaded.qualify_many([a_id, a_id]),
        "a repeated multi-selection proposal identity")
    reject(
        lambda: reloaded.qualify_many(["outside-archive"]),
        "an out-of-archive multi-selection proposal identity")
    reject(
        lambda: BATCH_ARCHIVE.
            validate_selection_qualifications_with_archive((qa, qa), reloaded),
        "repeated documents in archive-aware multi-validation")
    reject(
        lambda: BATCH_ARCHIVE.qualify_archived_proposal(
            reloaded, a_id, list(a_origins)),
        "a caller-supplied origin list")
    reject(
        lambda: BATCH_ARCHIVE.qualify_archived_proposal(batch, a_id),
        "selection before a durable archive root")

    # A content-addressed but owner-trimmed qualification remains powerless
    # and, more importantly, cannot validate against the archived capability.
    trimmed = copy.deepcopy(qa)
    trimmed["body"]["selected_origin_artifacts"] = trimmed["body"][
        "selected_origin_artifacts"][:1]
    trimmed["body"]["selected_origin_count"] = 1
    trimmed["body"]["selected_origin_accounting_sha256"] = (
        BATCH_ARCHIVE._reference_digest(
            "autotqft-archived-selected-proposal-origins@v1",
            trimmed["body"]["selected_origin_artifacts"]))
    trimmed["qualification_id"] = BATCH_ARCHIVE._document_id(
        BATCH_ARCHIVE._SELECTION_PREFIX, BATCH_ARCHIVE._SELECTION_TAG,
        BATCH_ARCHIVE.SELECTION_SCHEMA, trimmed["body"])
    BATCH_ARCHIVE.validate_selection_qualification(trimmed)
    reject(
        lambda: BATCH_ARCHIVE.validate_selection_qualification_with_archive(
            trimmed, reloaded),
        "a content-addressed but incomplete owner set")
    for field in (
            "archive_persistence_authority",
            "archive_observation_authority"):
        escalated = copy.deepcopy(qa)
        escalated["body"][field] = True
        escalated["qualification_id"] = BATCH_ARCHIVE._document_id(
            BATCH_ARCHIVE._SELECTION_PREFIX,
            BATCH_ARCHIVE._SELECTION_TAG,
            BATCH_ARCHIVE.SELECTION_SCHEMA, escalated["body"])
        reject(
            lambda escalated=escalated: (
                BATCH_ARCHIVE.validate_selection_qualification(escalated)),
            "a reminted " + field)
    positive_temporary.cleanup()

    # Regression for the private-token exploit: an attacker can assemble the
    # complete closure entirely in memory and call private constructors.  The
    # resulting handle still has zero authority, and qualification performs a
    # new physical path/manifest read, so no archive means no document.
    forged_state = in_memory_only_state(session, batch)
    with tempfile.TemporaryDirectory() as temporary:
        unpublished_path = os.path.join(temporary, "never-published")
        forged = BATCH_ARCHIVE.FreshLoadedNormalReturnBatch(
            session, unpublished_path, forged_state,
            _factory_token=BATCH_ARCHIVE._CAPABILITY_TOKEN)
        assert forged.archive_persistence_authority is False
        assert forged.archive_observation_authority is False
        assert forged.arbitrary_interruption_losslessness_authority is False
        assert forged.scientific_authority is False
        assert forged.release_authority is False
        assert forged.writer_authority is False
        reject(
            lambda: forged.qualify(a_id),
            "an in-memory private-token closure as a physical archive")
        assert not os.path.exists(unpublished_path)

    # The source batch is not trusted: missing proposals or owners and
    # schema-valid origin reassignment must fail before publication.
    artifacts = {
        artifact_id: batch.artifact_bytes(artifact_id)
        for artifact_id in batch.artifact_ids}
    for missing, label in ((b_id, "proposal B"), (b_origins[0], "B's o3 owner")):
        partial = dict(artifacts)
        del partial[missing]
        reject_archive(session, clone_batch(batch, artifacts=partial),
                       "a batch missing " + label)
    swapped_v1 = owner_swapped_v1(batch)
    swapped_raw = CI.canonical_bytes(swapped_v1)
    swapped_artifacts = dict(artifacts)
    del swapped_artifacts[batch.bundle["bundle_id"]]
    swapped_artifacts[swapped_v1["bundle_id"]] = swapped_raw
    reject_archive(session, clone_batch(
        batch, artifacts=swapped_artifacts, bundle_raw=swapped_raw),
        "a validly reminted v1 owner swap")

    # Historical projection bytes are still inputs to a full reader. Remint
    # the container around each contradiction; no current-source lock or
    # process-local factory token may substitute for byte reconstruction.
    state = BATCH_ARCHIVE._state_from_batch(batch)
    swapped_v2 = owner_swapped_v2(state)
    altered = copy.deepcopy(state)
    del altered["resolver"][state["v2_bundle"]["bundle_id"]]
    altered["v2_bundle"] = swapped_v2
    altered["resolver"][swapped_v2["bundle_id"]] = CI.canonical_bytes(swapped_v2)
    reject(lambda: reopen_state(session, altered), "a reminted v2 owner swap")
    altered = copy.deepcopy(state)
    body = altered["v1_bundle"]["body"]
    body["execution_outcome"] = "UNSUPPORTED"
    changed_v1 = mint_document_body(CONTRACT.BUNDLE_SCHEMA, body)
    COMPLETION.validate_bundle(changed_v1, state["request"])
    del altered["resolver"][state["v1_bundle"]["bundle_id"]]
    altered["v1_bundle"] = changed_v1
    altered["resolver"][changed_v1["bundle_id"]] = CI.canonical_bytes(changed_v1)
    reject(lambda: reopen_state(session, altered),
           "a schema-valid v1 diagnostic paired with a v2 NORMAL_RETURN")
    for field, id_field in (("replay_receipt", "receipt_id"), ("envelope", "bridge_id")):
        altered = copy.deepcopy(state)
        document = altered[field]
        document["body"]["scientific_verdict"] = "PROVED"
        altered["resolver"][document[id_field]] = CI.canonical_bytes(document)
        reject(lambda: reopen_state(session, altered), "a stale " + field)

    # Projection artifacts cannot be smuggled into the v1 producer closure,
    # even when their bytes happen to agree with the eventual reconstruction.
    extras = set(state["resolver"]) - set(artifacts)
    for artifact_id in extras:
        augmented = dict(artifacts)
        augmented[artifact_id] = state["resolver"][artifact_id]
        reject_archive(session, clone_batch(batch, artifacts=augmented),
                       "a derived artifact in the original v1 closure")

    # Physical corruption after root publication fails closed on fresh load.
    with tempfile.TemporaryDirectory() as temporary:
        archive = os.path.join(temporary, "archive")
        capability = session.archive_batch(batch, archive)
        object_path = ARCHIVE._object_path(
            os.path.join(archive, "objects"), b_id)
        with open(object_path, "ab") as handle:
            handle.write(b" ")
        reject(
            lambda: session.load(archive, capability.manifest_id),
            "corrupt archived proposal bytes")
        reject(
            lambda: capability.qualify(b_id),
            "a stale handle after archived proposal corruption")

    # A crash before generic root publication returns no selection capability
    # and leaves no published archive root.  Generic archive tests separately
    # cover every object/root/fsync fault boundary and retry path.
    with tempfile.TemporaryDirectory() as temporary:
        archive = os.path.join(temporary, "archive")
        original_publish_root = ARCHIVE._publish_root

        def crash_before_root(*_args, **_kwargs):
            raise SimulatedCrash("before normal-return archive root")

        ARCHIVE._publish_root = crash_before_root
        try:
            reject(
                lambda: session.archive_batch(batch, archive),
                "a pre-root crash as successful archive",
                expected=(SimulatedCrash,))
        finally:
            ARCHIVE._publish_root = original_publish_root
        assert roots(archive) == []
        reject(
            lambda: BATCH_ARCHIVE.qualify_archived_proposal(batch, a_id),
            "selection after a pre-root crash")

    print(
        "solver_verifier_normal_return_batch_archive_candidate_test: exact "
        "request/v1/v2/producer/replay/batch/proposal/origin inventory is "
        "published objects-first/root-last and freshly reloaded before "
        "selection; transaction-scoped qualify_many loads and indexes the "
        "complete root-bound batch once while A retains o1+o2 and B/o3 "
        "remains archived and later "
        "selectable; missing B/o3, owner swaps, v1/v2 mismatch, stale "
        "receipt, corruption, caller owner lists, in-memory private-token "
        "forgery, and pre-root selection fail closed; each qualification "
        "reopens the physical path and archive invokes no solver, verifier, "
        "selection policy, or C7; every archive/scientific/identity/release/"
        "writer/product authority remains false")


if __name__ == "__main__":
    main()
