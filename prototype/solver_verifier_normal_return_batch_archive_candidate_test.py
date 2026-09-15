#!/usr/bin/env python3
"""Complete direct-return replay, projection and archive controls."""

from autotqft.completion import contract as COMPLETION
import copy
import os
import sys
import tempfile
import types

from autotqft.evidence import exact_json as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT
from solver_verifier_contract_test import mint_document_body
import solver_verifier_normal_return_batch_archive_candidate as BATCH_ARCHIVE
import solver_verifier_normal_return_batch_archive_candidate as REPLAY
import solver_verifier_proposal_adapters as ADAPTER
from autotqft.completion import quantum_group as A1


class SimulatedCrash(RuntimeError):
    pass


def reject(action, label="invalid replay", expected=(TypeError, ValueError, KeyError)):
    try:
        action()
    except expected:
        return
    raise AssertionError("normal-return batch archive accepted " + label)


def parent_spec(ring="NORMAL_RETURN_BATCH_ARCHIVE_VEC_Z2",
                cat="normal-return-batch-archive-parent"):
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": ring,
        "cat": cat,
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


def category_output(mode, rows, detail="focused direct return"):
    return {
        "schema": REPLAY.CATEGORY_OUTPUT_SCHEMA,
        "authority": REPLAY.CATEGORY_OUTPUT_AUTHORITY,
        "mode": mode,
        "execution_outcome": "COMPLETED",
        "detail": detail,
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
    output = category_output(
        "fusion", rows, "focused A(o1,o2 duplicate) plus B(o3) archive return")
    ADAPTER.validate_category_output(output, "fusion", parent)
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
    invocation["invocation_id"] = COMPLETION._invocation_id({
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
    bundle["bundle_id"] = COMPLETION._mint(COMPLETION.BUNDLE_V2_SCHEMA, bundle["body"])["bundle_id"]
    COMPLETION.validate_bundle_v2(bundle, state["request"])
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


def reject_archive(batch, label):
    with tempfile.TemporaryDirectory() as temporary:
        reject(
            lambda: BATCH_ARCHIVE.archive_batch(
                batch, os.path.join(temporary, "archive")),
            label)


def in_memory_only_state(batch):
    """Assemble data without publishing a physical archive root."""
    return reopen_state(BATCH_ARCHIVE._state_from_batch(batch))


def reopen_state(state):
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
            [root_reference], assignments,
            BATCH_ARCHIVE.compile_normal_return_batch_archive_profile_registry_candidate()))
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
    assert BATCH_ARCHIVE.source_artifact_bytes(result) == {
        key: source_batch.artifact_bytes(key) for key in source_batch.artifact_ids}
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
        "fusion": category_output("fusion", fusion_rows, "focused real-batch v2 bridge producer return"),
        "braiding": category_output("braiding", braiding_rows, "focused real-batch v2 bridge producer return"),
    }
    original_driver = ADAPTER._run_category_driver
    original_parent_validator = ADAPTER.CHILD.validate_fusion_parent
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
        outputs["fusion"] = category_output("fusion", [], "focused real-batch v2 bridge producer return")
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

        ADAPTER.CHILD.validate_fusion_parent = resolved_parent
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
        ADAPTER.CHILD.validate_fusion_parent = original_parent_validator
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
        COMPLETION.RAW_NOT_EXPOSED)
    assert braiding_state["v2_bundle"]["body"]["proposal_accounting"][
        "raw_candidate_accounting"]["state"] == COMPLETION.RAW_NOT_EXPOSED
    assert a1_state["v2_bundle"]["body"]["proposal_accounting"][
        "raw_candidate_accounting"]["state"] == (
            COMPLETION.RAW_NOT_APPLICABLE_CONSTRUCTOR)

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


def archive_controls():
    projection_controls()
    batch = build_batch()
    roles = proposal_roles(batch)
    a_id, a_origins = roles["A"]
    b_id, b_origins = roles["B"]
    assert set(a_origins).isdisjoint(b_origins)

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
        capability = BATCH_ARCHIVE.archive_batch(batch, archive)
        assert capability.archive_persistence_authority is False
        assert capability.archive_observation_authority is False
        assert capability.arbitrary_interruption_losslessness_authority \
            is False
        assert capability.scientific_authority is False
        assert capability.release_authority is False
        assert capability.writer_authority is False
        assert set(capability.proposal_ids) == {a_id, b_id}
        manifest_id = capability.manifest_id
        # The public load path creates another zero-authority handle only
        # after a physical root/object replay.
        reloaded = BATCH_ARCHIVE.load_archive(archive, manifest_id)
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
    assert copy.copy(reloaded).qualify(a_id) == qa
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
    original_physical_load = CLOSURE.DurableClosureArchiveSession.load
    original_selection_indexes = BATCH_ARCHIVE._selection_indexes

    def counted_physical_load(archive_session, *args, **kwargs):
        physical_loads["count"] += 1
        return original_physical_load(archive_session, *args, **kwargs)

    def counted_selection_indexes(*args, **kwargs):
        index_builds["count"] += 1
        return original_selection_indexes(*args, **kwargs)

    CLOSURE.DurableClosureArchiveSession.load = counted_physical_load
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
        CLOSURE.DurableClosureArchiveSession.load = original_physical_load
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

    # A locator is ordinary data. An in-memory closure with a plausible root
    # still cannot substitute for the complete physical path/manifest read.
    forged_state = in_memory_only_state(batch)
    with tempfile.TemporaryDirectory() as temporary:
        unpublished_path = os.path.join(temporary, "never-published")
        forged = BATCH_ARCHIVE.FreshLoadedNormalReturnBatch(
            unpublished_path, forged_state["root"]["root_id"],
            forged_state["manifest_id"], (a_id, b_id))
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
        reject_archive(clone_batch(batch, artifacts=partial),
                       "a batch missing " + label)
    swapped_v1 = owner_swapped_v1(batch)
    swapped_raw = CI.canonical_bytes(swapped_v1)
    swapped_artifacts = dict(artifacts)
    del swapped_artifacts[batch.bundle["bundle_id"]]
    swapped_artifacts[swapped_v1["bundle_id"]] = swapped_raw
    reject_archive(clone_batch(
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
    reject(lambda: reopen_state(altered), "a reminted v2 owner swap")
    altered = copy.deepcopy(state)
    body = altered["v1_bundle"]["body"]
    body["execution_outcome"] = "UNSUPPORTED"
    changed_v1 = mint_document_body(CONTRACT.BUNDLE_SCHEMA, body)
    COMPLETION.validate_bundle(changed_v1, state["request"])
    del altered["resolver"][state["v1_bundle"]["bundle_id"]]
    altered["v1_bundle"] = changed_v1
    altered["resolver"][changed_v1["bundle_id"]] = CI.canonical_bytes(changed_v1)
    reject(lambda: reopen_state(altered),
           "a schema-valid v1 diagnostic paired with a v2 NORMAL_RETURN")
    for field, id_field in (("replay_receipt", "receipt_id"), ("envelope", "bridge_id")):
        altered = copy.deepcopy(state)
        document = altered[field]
        document["body"]["scientific_verdict"] = "PROVED"
        altered["resolver"][document[id_field]] = CI.canonical_bytes(document)
        reject(lambda: reopen_state(altered), "a stale " + field)

    # Projection artifacts cannot be smuggled into the v1 producer closure,
    # even when their bytes happen to agree with the eventual reconstruction.
    extras = set(state["resolver"]) - set(artifacts)
    for artifact_id in extras:
        augmented = dict(artifacts)
        augmented[artifact_id] = state["resolver"][artifact_id]
        reject_archive(clone_batch(batch, artifacts=augmented),
                       "a derived artifact in the original v1 closure")

    # Physical corruption after root publication fails closed on fresh load.
    with tempfile.TemporaryDirectory() as temporary:
        archive = os.path.join(temporary, "archive")
        capability = BATCH_ARCHIVE.archive_batch(batch, archive)
        object_path = CLOSURE._object_path(
            os.path.join(archive, "objects"), b_id)
        with open(object_path, "ab") as handle:
            handle.write(b" ")
        reject(
            lambda: BATCH_ARCHIVE.load_archive(archive, capability.manifest_id),
            "corrupt archived proposal bytes")
        reject(
            lambda: capability.qualify(b_id),
            "a stale handle after archived proposal corruption")

    # A crash before generic root publication returns no selection capability
    # and leaves no published archive root.  Generic archive tests separately
    # cover every object/root/fsync fault boundary and retry path.
    with tempfile.TemporaryDirectory() as temporary:
        archive = os.path.join(temporary, "archive")
        original_publish_root = CLOSURE._publish_root

        def crash_before_root(*_args, **_kwargs):
            raise SimulatedCrash("before normal-return archive root")

        CLOSURE._publish_root = crash_before_root
        try:
            reject(
                lambda: BATCH_ARCHIVE.archive_batch(batch, archive),
                "a pre-root crash as successful archive",
                expected=(SimulatedCrash,))
        finally:
            CLOSURE._publish_root = original_publish_root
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
        "receipt, corruption, caller owner lists, in-memory locator "
        "forgery, and pre-root selection fail closed; each qualification "
        "reopens the physical path and archive invokes no solver, verifier, "
        "selection policy, or C7; every archive/scientific/identity/release/"
        "writer/product authority remains false")


def replay_unsupported(action):
    try:
        action()
    except REPLAY.NormalReturnReplayUnsupported:
        return
    except (TypeError, ValueError, KeyError) as exc:
        raise AssertionError(
            "replay_unsupported invocation was not classified explicitly") from exc
    raise AssertionError("replay_unsupported invocation was accepted")



def braided_child(parent, sign=1):
    child = copy.deepcopy(parent)
    child["R"] = {"x|x|1": {"rat": [sign, 1]}}
    return child



def observed_assignments(proposals):
    return [
        {
            "origin_id": origin_id,
            "proposal_artifact": copy.deepcopy(
                proposal["proposal_artifact"]),
        }
        for proposal in proposals
        for origin_id in proposal["origin_ids"]
    ]



def make_case(
        request, rows, output, output_reference, output_raw, *, lane,
        retained_input_bytes, raw_candidate_accounting):
    resolved = COMPLETION.materialize_batch(
        request,
        rows,
        output["execution_outcome"] if output is not None else "COMPLETED",
        len(rows),
        "focused direct normal-return case",
        lane=lane,
        route=request["body"]["solver_route_profile"],
        source_mode=request["body"]["source_mode"],
        presentation_profile=request["body"]["presentation_profile"],
        input_artifacts=request["body"]["input_artifacts"],
        retained_input_bytes=retained_input_bytes,
        producer_artifacts=[output_reference],
        retained_producer_bytes=[(output_reference, output_raw)])
    proposals = resolved.bundle["body"]["proposals"]
    invocation = COMPLETION.build_invocation(
        request, 1, COMPLETION.NORMAL_RETURN,
        observed_assignments(proposals), [output_reference])
    bundle = COMPLETION.build_bundle_v2(
        request,
        output["execution_outcome"] if output is not None else "COMPLETED",
        proposals, [], [], [invocation], raw_candidate_accounting)
    artifacts = {
        artifact_id: resolved.artifact_bytes(artifact_id)
        for artifact_id in resolved.artifact_ids
    }
    artifacts[request["request_id"]] = CI.canonical_bytes(request)
    artifacts[bundle["bundle_id"]] = CI.canonical_bytes(bundle)
    return {
        "request": request,
        "bundle": bundle,
        "artifacts": artifacts,
        "return_reference": output_reference,
        "return_raw": output_raw,
    }



def current_artifacts(case, request=None, bundle=None):
    request = case["request"] if request is None else request
    bundle = case["bundle"] if bundle is None else bundle
    artifacts = dict(case["artifacts"])
    artifacts[request["request_id"]] = CI.canonical_bytes(request)
    artifacts[bundle["bundle_id"]] = CI.canonical_bytes(bundle)
    return artifacts



def remint_bundle(bundle):
    bundle["bundle_id"] = COMPLETION._mint(COMPLETION.BUNDLE_V2_SCHEMA, bundle["body"])["bundle_id"]



def build_cases():
    parent = parent_spec(
        "NORMAL_RETURN_REPLAY_VEC_Z2", "normal-return-replay-parent")
    parent_reference, parent_raw = reference(
        "normal-return-replay-n-parent",
        "complete-exact-n-presentation@v1", parent)
    fusion_request = COMPLETION.build_request(
        query_kind="find_one_presentation",
        target_profile="fusion-category-validity@v1",
        presentation_profile=REPLAY.FUSION_PRESENTATION_PROFILE,
        input_artifacts=[parent_reference],
        exact_coordinate_domain=parent_reference,
        solver_route_profile=REPLAY.FUSION_ROUTE,
        equivalence_profile="no-equivalence-claim@v1",
        source_mode="synthetic_regression")
    minus = fusion_child(parent, -1)
    plus = fusion_child(parent, 1)
    fusion_rows = [
        {"origin_id": "fusion/return-1", "spec": minus},
        {"origin_id": "fusion/return-2", "spec": minus},
        {"origin_id": "fusion/return-3", "spec": plus},
    ]
    fusion_output = category_output("fusion", fusion_rows)
    ADAPTER.validate_category_output(fusion_output, "fusion", parent)
    fusion_output_raw = CI.canonical_bytes(fusion_output)
    fusion_output_reference = CONTRACT.artifact_reference(
        "category-producer-output-sha256-" +
        REPLAY._sha256(fusion_output_raw),
        REPLAY.CATEGORY_OUTPUT_SCHEMA, fusion_output_raw)
    fusion = make_case(
        fusion_request, fusion_rows, fusion_output,
        fusion_output_reference, fusion_output_raw,
        lane="category_coordinates",
        retained_input_bytes=[(parent_reference, parent_raw)],
        raw_candidate_accounting=COMPLETION.raw_candidates_not_exposed())

    f_parent = minus
    f_reference, f_raw = reference(
        "normal-return-replay-f-parent",
        REPLAY.FUSION_PRESENTATION_PROFILE, f_parent)
    parent_receipt = {"fixture": "positive exact F parent receipt"}
    parent_receipt_reference, parent_receipt_raw = reference(
        "normal-return-replay-f-parent-receipt",
        CONTRACT.RECEIPT_SCHEMA, parent_receipt)
    braiding_request = COMPLETION.build_request(
        query_kind="complete_partial_presentation",
        target_profile="braided-fusion-category-validity@v1",
        presentation_profile=REPLAY.BRAIDED_PRESENTATION_PROFILE,
        input_artifacts=[f_reference, parent_receipt_reference],
        exact_coordinate_domain=f_reference,
        solver_route_profile=REPLAY.BRAIDING_ROUTE,
        equivalence_profile="no-equivalence-claim@v1",
        source_mode="synthetic_regression")
    nfr = braided_child(f_parent)
    braiding_rows = [{"origin_id": "braiding/return-1", "spec": nfr}]
    braiding_output = category_output("braiding", braiding_rows)
    ADAPTER.validate_category_output(
        braiding_output, "braiding", f_parent)
    braiding_output_raw = CI.canonical_bytes(braiding_output)
    braiding_output_reference = CONTRACT.artifact_reference(
        "category-producer-output-sha256-" +
        REPLAY._sha256(braiding_output_raw),
        REPLAY.CATEGORY_OUTPUT_SCHEMA, braiding_output_raw)
    braiding = make_case(
        braiding_request, braiding_rows, braiding_output,
        braiding_output_reference, braiding_output_raw,
        lane="category_coordinates",
        retained_input_bytes=[
            (f_reference, f_raw),
            (parent_receipt_reference, parent_receipt_raw),
        ],
        raw_candidate_accounting=COMPLETION.raw_candidates_not_exposed())

    (
        _parameter, parameter_raw, parameter_reference,
        _ruleset, ruleset_raw, ruleset_reference,
    ) = ADAPTER._symmetry_parameter_documents(1)
    a1_request = COMPLETION.build_request(
        query_kind="complete_partial_presentation",
        target_profile="braided-fusion-category-validity@v1",
        presentation_profile=REPLAY.BRAIDED_PRESENTATION_PROFILE,
        input_artifacts=[parameter_reference, ruleset_reference],
        exact_coordinate_domain=parameter_reference,
        solver_route_profile=REPLAY.A1_ROUTE,
        equivalence_profile="no-equivalence-claim@v1",
        source_mode="synthetic_regression")
    primary = a1_primary_level_one()
    primary_raw = CI.canonical_bytes(primary)
    primary_reference = CONTRACT.artifact_reference(
        "a1-primary-output-sha256-" + REPLAY._sha256(primary_raw),
        A1.PRIMARY_SCHEMA, primary_raw)
    a1_rows = [{
        "origin_id": "a1-wzw-q6j-fr/level-0001",
        "spec": primary["spec"],
    }]
    a1 = make_case(
        a1_request, a1_rows, None, primary_reference, primary_raw,
        lane="symmetry_coordinates",
        retained_input_bytes=[
            (parameter_reference, parameter_raw),
            (ruleset_reference, ruleset_raw),
        ],
        raw_candidate_accounting=(
            COMPLETION.raw_candidates_not_applicable_constructor(
                a1_request, [parameter_reference], [ruleset_reference])))
    return fusion, braiding, a1



def positive_controls(fusion, braiding, a1):
    fusion_receipt = REPLAY.replay_normal_return(
        fusion["request"], fusion["bundle"], fusion["artifacts"])
    REPLAY.validate_normal_return_replay_receipt(
        fusion_receipt, fusion["request"], fusion["bundle"], fusion["artifacts"])
    fusion_body = fusion_receipt["body"]
    assert fusion_body["route_replay"]["kind"] == (
        "DIRECT_SCALAR_FUSION_NORMAL_RETURN")
    assert fusion_body["authenticated_normal_return_presentation_count"] == 3
    assert fusion_body["distinct_proposal_count"] == 2
    assert fusion_body["byte_duplicate_materialization_count"] == 1

    braiding_receipt = REPLAY.replay_normal_return(
        braiding["request"], braiding["bundle"], braiding["artifacts"])
    assert braiding_receipt["body"]["route_replay"]["kind"] == (
        "DIRECT_SCALAR_BRAIDING_NORMAL_RETURN")
    assert braiding_receipt["body"][
        "authenticated_normal_return_presentation_count"] == 1

    a1_receipt = REPLAY.replay_normal_return(
        a1["request"], a1["bundle"], a1["artifacts"])
    a1_route = a1_receipt["body"]["route_replay"]
    assert a1_route["kind"] == (
        "A1_SINGLE_PARAMETERIZED_CONSTRUCTOR_NORMAL_RETURN")
    assert a1_route["level"] == 1
    assert a1_route[
        "single_parameterized_constructor_return_authenticated"] is True
    assert a1_route["constructor_semantics_authentication_authority"] is False
    assert a1_route["family_exhaustion_authority"] is False

    for receipt in (fusion_receipt, braiding_receipt, a1_receipt):
        body = receipt["body"]
        assert body["adapter_normal_return_batch_authenticated"] is True
        assert body[
            "adapter_normal_return_batch_retention_authenticated"] is True
        for field in (
                "arbitrary_interruption_losslessness_authority",
                "raw_cas_candidate_accounting_authority",
                "raw_candidate_disposition_authority", "coverage_authority",
                "c8_set_claim_authority", "search_exhaustion_authority",
                "family_exhaustion_authority",
                "constructor_semantics_authentication_authority",
                "equivalence_authority", "object_validity_authority",
                "verdict_authority", "identity_authority",
                "category_identity_authority", "admission_authority",
                "release_authority", "writer_authority",
                "product_authority"):
            assert body[field] is False
        assert body["scientific_verdict"] == "NONE"

    # The schema must reject every attempted authority escalation even when
    # the attacker remints the content identity.
    for field in (
            "coverage_authority", "c8_set_claim_authority",
            "family_exhaustion_authority",
            "constructor_semantics_authentication_authority",
            "verdict_authority", "object_validity_authority",
            "identity_authority", "category_identity_authority",
            "admission_authority", "release_authority",
            "writer_authority", "product_authority"):
        escalated = copy.deepcopy(fusion_receipt)
        escalated["body"][field] = True
        escalated["receipt_id"] = REPLAY._receipt_id(escalated["body"])
        reject(lambda escalated=escalated: (
            REPLAY.validate_normal_return_replay_receipt(
                escalated, fusion["request"], fusion["bundle"], fusion["artifacts"])))



def invocation_controls(fusion, braiding):
    # Removing the only invocation is invalid even under a reminted bundle.
    broken = copy.deepcopy(fusion["bundle"])
    broken["body"]["proposal_accounting"]["invocations"] = []
    remint_bundle(broken)
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], broken, current_artifacts(fusion, bundle=broken)))

    # Exchanging a byte-valid invocation from another exact request cannot be
    # repaired by reminting only the outer bundle.
    exchanged = copy.deepcopy(fusion["bundle"])
    exchanged["body"]["proposal_accounting"]["invocations"] = [
        copy.deepcopy(braiding["bundle"]["body"][
            "proposal_accounting"]["invocations"][0])]
    remint_bundle(exchanged)
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], exchanged,
        current_artifacts(fusion, bundle=exchanged)))

    # A second empty invocation is structurally representable by generic v2,
    # but this candidate explicitly refuses to flatten it.
    extra_raw = CI.canonical_bytes({"extra": "normal return"})
    extra_reference = CONTRACT.artifact_reference(
        "extra-return-artifact", "solver-return-batch@v1", extra_raw)
    multi = copy.deepcopy(fusion["bundle"])
    multi["body"]["proposal_accounting"]["invocations"].append(
        COMPLETION.build_invocation(
            fusion["request"], 2, COMPLETION.NORMAL_RETURN, [],
            [extra_reference]))
    remint_bundle(multi)
    COMPLETION.validate_bundle_v2(multi, fusion["request"])
    artifacts = current_artifacts(fusion, bundle=multi)
    artifacts[extra_reference["artifact_id"]] = extra_raw
    replay_unsupported(lambda: REPLAY.replay_normal_return(
        fusion["request"], multi, artifacts))

    # Splitting one returned batch's origin assignments across two invocation
    # rows is likewise representable in generic v2 and explicitly replay_unsupported.
    assignments = observed_assignments(fusion["bundle"]["body"]["proposals"])
    split_invocations = [
        COMPLETION.build_invocation(
            fusion["request"], 1, COMPLETION.NORMAL_RETURN,
            assignments[:1], [fusion["return_reference"]]),
        COMPLETION.build_invocation(
            fusion["request"], 2, COMPLETION.NORMAL_RETURN,
            assignments[1:], [fusion["return_reference"]]),
    ]
    split = COMPLETION.build_bundle_v2(
        fusion["request"], "COMPLETED",
        fusion["bundle"]["body"]["proposals"], [], [], split_invocations,
        COMPLETION.raw_candidates_not_exposed())
    artifacts = current_artifacts(fusion, bundle=split)
    replay_unsupported(lambda: REPLAY.replay_normal_return(
        fusion["request"], split, artifacts))

    # The first-positive nested shape is not one of the direct routes and may
    # not be collapsed to a synthetic single invocation.
    request = COMPLETION.build_request(
        query_kind="find_one_presentation",
        target_profile="fusion-category-validity@v1",
        presentation_profile=REPLAY.FUSION_PRESENTATION_PROFILE,
        input_artifacts=fusion["request"]["body"]["input_artifacts"],
        exact_coordinate_domain=fusion["request"]["body"][
            "exact_coordinate_domain"],
        solver_route_profile=(
            "first-positive-scalar-pentagon-with-full-ideal-fallback@v1"),
        equivalence_profile="no-equivalence-claim@v1",
        source_mode="synthetic_regression")
    return_one, raw_one = reference(
        "first-positive-pentagon-return", "solver-return-batch@v1",
        {"stage": "pentagon"})
    return_two, raw_two = reference(
        "first-positive-hexagon-return", "solver-return-batch@v1",
        {"stage": "hexagon", "selected_parent": "not-expressible-here"})
    first_positive = COMPLETION.build_bundle_v2(
        request, "COMPLETED", [], [], [], [
            COMPLETION.build_invocation(
                request, 1, COMPLETION.NORMAL_RETURN, [], [return_one]),
            COMPLETION.build_invocation(
                request, 2, COMPLETION.NORMAL_RETURN, [], [return_two]),
        ], COMPLETION.raw_candidates_not_exposed())
    artifacts = dict(fusion["artifacts"])
    artifacts[request["request_id"]] = CI.canonical_bytes(request)
    artifacts[first_positive["bundle_id"]] = CI.canonical_bytes(first_positive)
    artifacts[return_one["artifact_id"]] = raw_one
    artifacts[return_two["artifact_id"]] = raw_two
    replay_unsupported(lambda: REPLAY.replay_normal_return(
        request, first_positive, artifacts))



def return_artifact_controls(fusion, braiding):
    missing = current_artifacts(fusion)
    del missing[fusion["return_reference"]["artifact_id"]]
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], fusion["bundle"], missing))

    # Two identities for one byte string cannot duplicate the direct return.
    alias = CONTRACT.artifact_reference(
        "aliased-category-return", REPLAY.CATEGORY_OUTPUT_SCHEMA,
        fusion["return_raw"])
    invocation = COMPLETION.build_invocation(
        fusion["request"], 1, COMPLETION.NORMAL_RETURN,
        observed_assignments(fusion["bundle"]["body"]["proposals"]),
        [fusion["return_reference"], alias])
    duplicate = COMPLETION.build_bundle_v2(
        fusion["request"], "COMPLETED",
        fusion["bundle"]["body"]["proposals"], [], [], [invocation],
        COMPLETION.raw_candidates_not_exposed())
    artifacts = current_artifacts(fusion, bundle=duplicate)
    artifacts[alias["artifact_id"]] = fusion["return_raw"]
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], duplicate, artifacts))

    # A caller cannot split a direct producer document into several purported
    # return artifacts.
    midpoint = len(fusion["return_raw"]) // 2
    left = CONTRACT.artifact_reference(
        "split-category-return-left", REPLAY.CATEGORY_OUTPUT_SCHEMA,
        fusion["return_raw"][:midpoint])
    right = CONTRACT.artifact_reference(
        "split-category-return-right", REPLAY.CATEGORY_OUTPUT_SCHEMA,
        fusion["return_raw"][midpoint:])
    invocation = COMPLETION.build_invocation(
        fusion["request"], 1, COMPLETION.NORMAL_RETURN,
        observed_assignments(fusion["bundle"]["body"]["proposals"]),
        [left, right])
    split = COMPLETION.build_bundle_v2(
        fusion["request"], "COMPLETED",
        fusion["bundle"]["body"]["proposals"], [], [], [invocation],
        COMPLETION.raw_candidates_not_exposed())
    artifacts = current_artifacts(fusion, bundle=split)
    artifacts[left["artifact_id"]] = fusion["return_raw"][:midpoint]
    artifacts[right["artifact_id"]] = fusion["return_raw"][midpoint:]
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], split, artifacts))

    # A byte-valid braiding producer return cannot be exchanged for the fusion
    # invocation's return artifact.
    swapped_invocation = COMPLETION.build_invocation(
        fusion["request"], 1, COMPLETION.NORMAL_RETURN,
        observed_assignments(fusion["bundle"]["body"]["proposals"]),
        [braiding["return_reference"]])
    swapped = COMPLETION.build_bundle_v2(
        fusion["request"], "COMPLETED",
        fusion["bundle"]["body"]["proposals"], [], [],
        [swapped_invocation], COMPLETION.raw_candidates_not_exposed())
    artifacts = current_artifacts(fusion, bundle=swapped)
    artifacts[braiding["return_reference"]["artifact_id"]] = (
        braiding["return_raw"])
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], swapped, artifacts))



def origin_and_proposal_controls(fusion):
    proposals = fusion["bundle"]["body"]["proposals"]
    origin_ids = [
        origin_id for proposal in proposals
        for origin_id in proposal["origin_ids"]]
    proposal_ids = [
        proposal["proposal_artifact"]["artifact_id"]
        for proposal in proposals]

    missing_origin = current_artifacts(fusion)
    del missing_origin[origin_ids[0]]
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], fusion["bundle"], missing_origin))

    missing_proposal = current_artifacts(fusion)
    del missing_proposal[proposal_ids[0]]
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], fusion["bundle"], missing_proposal))

    mutated_proposal = current_artifacts(fusion)
    mutated_proposal[proposal_ids[0]] += b" "
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], fusion["bundle"], mutated_proposal))

    exchanged = current_artifacts(fusion)
    exchanged[proposal_ids[0]], exchanged[proposal_ids[1]] = (
        exchanged[proposal_ids[1]], exchanged[proposal_ids[0]])
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], fusion["bundle"], exchanged))

    # Swap two origin-to-proposal assignments while preserving a completely
    # self-consistent generic-v2 union.  Producer replay must still recover the
    # original assignment from exact return bytes and reject the exchange.
    swapped = copy.deepcopy(fusion["bundle"])
    swapped_proposals = swapped["body"]["proposals"]
    first_origin = swapped_proposals[0]["origin_ids"][0]
    second_origin = swapped_proposals[1]["origin_ids"][0]
    swapped_proposals[0]["origin_ids"][0] = second_origin
    swapped_proposals[1]["origin_ids"][0] = first_origin
    for proposal in swapped_proposals:
        proposal["origin_ids"].sort()
    swapped["body"]["proposal_accounting"]["invocations"][0][
        "observed_presentations"] = sorted(
            observed_assignments(swapped_proposals),
            key=lambda row: (
                row["origin_id"], row["proposal_artifact"]["artifact_id"]))
    remint_invocation(
        swapped["body"]["proposal_accounting"]["invocations"][0])
    remint_bundle(swapped)
    COMPLETION.validate_bundle_v2(swapped, fusion["request"])
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], swapped,
        current_artifacts(fusion, bundle=swapped)))

    # Generic v2 itself must reject splitting one byte-identical proposal into
    # two purportedly distinct proposal identities.
    split = copy.deepcopy(fusion["bundle"])
    source = split["body"]["proposals"][0]
    split_origin = source["origin_ids"].pop()
    alias_reference = copy.deepcopy(source["proposal_artifact"])
    alias_reference["artifact_id"] = "split-proposal-alias"
    alias_proposal = copy.deepcopy(source)
    alias_proposal["proposal_artifact"] = alias_reference
    alias_proposal["origin_ids"] = [split_origin]
    split["body"]["proposals"].append(alias_proposal)
    split["body"]["proposals"].sort(
        key=lambda row: row["proposal_artifact"]["artifact_id"])
    accounting = split["body"]["proposal_accounting"]
    accounting["distinct_complete_presentations"] += 1
    accounting["emitted_distinct_proposals"] += 1
    accounting["byte_duplicate_materializations"] -= 1
    accounting["invocations"][0]["observed_presentations"] = sorted(
        observed_assignments(split["body"]["proposals"]),
        key=lambda row: (
            row["origin_id"], row["proposal_artifact"]["artifact_id"]))
    remint_invocation(accounting["invocations"][0])
    remint_bundle(split)
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], split,
        current_artifacts(fusion, bundle=split)))

    # Duplicate one origin assignment; generic v2 validation must fail before
    # producer-specific authentication can be considered.
    duplicate = copy.deepcopy(fusion["bundle"])
    observed = duplicate["body"]["proposal_accounting"]["invocations"][0][
        "observed_presentations"]
    observed.append(copy.deepcopy(observed[0]))
    observed.sort(key=lambda row: (
        row["origin_id"], row["proposal_artifact"]["artifact_id"]))
    remint_invocation(
        duplicate["body"]["proposal_accounting"]["invocations"][0])
    remint_bundle(duplicate)
    reject(lambda: REPLAY.replay_normal_return(
        fusion["request"], duplicate,
        current_artifacts(fusion, bundle=duplicate)))



def cross_request_control(fusion):
    original_input = fusion["request"]["body"]["input_artifacts"][0]
    input_raw = fusion["artifacts"][original_input["artifact_id"]]
    aliased_input = CONTRACT.artifact_reference(
        "cross-request-aliased-n-parent",
        original_input["artifact_schema"], input_raw)
    request = COMPLETION.build_request(
        query_kind="find_one_presentation",
        target_profile="fusion-category-validity@v1",
        presentation_profile=REPLAY.FUSION_PRESENTATION_PROFILE,
        input_artifacts=[aliased_input],
        exact_coordinate_domain=aliased_input,
        solver_route_profile=REPLAY.FUSION_ROUTE,
        equivalence_profile="no-equivalence-claim@v1",
        source_mode="synthetic_regression")
    proposals = fusion["bundle"]["body"]["proposals"]
    invocation = COMPLETION.build_invocation(
        request, 1, COMPLETION.NORMAL_RETURN,
        observed_assignments(proposals), [fusion["return_reference"]])
    bundle = COMPLETION.build_bundle_v2(
        request, "COMPLETED", proposals, [], [], [invocation],
        COMPLETION.raw_candidates_not_exposed())
    artifacts = current_artifacts(fusion, request=request, bundle=bundle)
    artifacts[aliased_input["artifact_id"]] = input_raw
    COMPLETION.validate_bundle_v2(bundle, request)
    reject(lambda: REPLAY.replay_normal_return(request, bundle, artifacts))



def a1_controls(a1):
    # Generic v2 permits an empty declared A1 return projection.  The
    # producer-specific route knows that one parameter returns exactly one
    # primary output and therefore rejects the omitted proposal.
    empty = COMPLETION.build_bundle_v2(
        a1["request"], "COMPLETED", [], [], [], [
            COMPLETION.build_invocation(
                a1["request"], 1, COMPLETION.NORMAL_RETURN, [],
                [a1["return_reference"]]),
        ], a1["bundle"]["body"]["proposal_accounting"][
            "raw_candidate_accounting"])
    reject(lambda: REPLAY.replay_normal_return(
        a1["request"], empty, current_artifacts(a1, bundle=empty)))

    # Bind a different exact parameter to the same level-one primary output.
    parameter_reference, ruleset_reference = a1["request"]["body"][
        "input_artifacts"]
    parameter = CI.loads_exact_json(
        a1["artifacts"][parameter_reference["artifact_id"]].decode("utf-8"))
    parameter["coordinates"]["level"] = 2
    parameter_raw = CI.canonical_bytes(parameter)
    wrong_parameter_reference = CONTRACT.artifact_reference(
        "symmetry-parameter-sha256-" + REPLAY._sha256(parameter_raw),
        parameter_reference["artifact_schema"], parameter_raw)
    request = COMPLETION.build_request(
        query_kind="complete_partial_presentation",
        target_profile="braided-fusion-category-validity@v1",
        presentation_profile=REPLAY.BRAIDED_PRESENTATION_PROFILE,
        input_artifacts=[wrong_parameter_reference, ruleset_reference],
        exact_coordinate_domain=wrong_parameter_reference,
        solver_route_profile=REPLAY.A1_ROUTE,
        equivalence_profile="no-equivalence-claim@v1",
        source_mode="synthetic_regression")
    proposals = a1["bundle"]["body"]["proposals"]
    invocation = COMPLETION.build_invocation(
        request, 1, COMPLETION.NORMAL_RETURN,
        observed_assignments(proposals), [a1["return_reference"]])
    bundle = COMPLETION.build_bundle_v2(
        request, "COMPLETED", proposals, [], [], [invocation],
        COMPLETION.raw_candidates_not_applicable_constructor(
            request, [wrong_parameter_reference], [ruleset_reference]))
    artifacts = current_artifacts(a1, request=request, bundle=bundle)
    artifacts[wrong_parameter_reference["artifact_id"]] = parameter_raw
    reject(lambda: REPLAY.replay_normal_return(request, bundle, artifacts))

    # A fully rehashed but parameter-inconsistent primary document is not an
    # authenticated A1 return.
    primary = CI.loads_exact_json(a1["return_raw"].decode("utf-8"))
    primary["level"] = 2
    primary["qfactorial_index_max"] = 5
    wrong_raw = CI.canonical_bytes(primary)
    wrong_reference = CONTRACT.artifact_reference(
        "a1-primary-output-sha256-" + REPLAY._sha256(wrong_raw),
        A1.PRIMARY_SCHEMA, wrong_raw)
    invocation = COMPLETION.build_invocation(
        a1["request"], 1, COMPLETION.NORMAL_RETURN,
        observed_assignments(proposals), [wrong_reference])
    bundle = COMPLETION.build_bundle_v2(
        a1["request"], "COMPLETED", proposals, [], [], [invocation],
        a1["bundle"]["body"]["proposal_accounting"][
            "raw_candidate_accounting"])
    artifacts = current_artifacts(a1, bundle=bundle)
    artifacts[wrong_reference["artifact_id"]] = wrong_raw
    reject(lambda: REPLAY.replay_normal_return(
        a1["request"], bundle, artifacts))



def operational_failure_controls(fusion):
    class ExhaustedResolver:
        def __getitem__(self, _artifact_id):
            raise MemoryError("injected resolver exhaustion")

    try:
        REPLAY.replay_normal_return(
            fusion["request"], fusion["bundle"], ExhaustedResolver())
    except MemoryError:
        pass
    except Exception as exc:  # noqa: BLE001
        raise AssertionError(
            "resolver MemoryError was converted into scientific rejection") from exc
    else:
        raise AssertionError("resolver MemoryError did not propagate")



def replay_controls():
    fusion, braiding, a1 = build_cases()
    positive_controls(fusion, braiding, a1)
    invocation_controls(fusion, braiding)
    return_artifact_controls(fusion, braiding)
    origin_and_proposal_controls(fusion)
    cross_request_control(fusion)
    a1_controls(a1)
    operational_failure_controls(fusion)
    print(
        "normal_return_replay_controls: "
        "all controls pass")



def main():
    replay_controls()
    archive_controls()


if __name__ == "__main__":
    main()
