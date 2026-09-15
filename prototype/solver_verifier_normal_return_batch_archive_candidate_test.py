#!/usr/bin/env python3
"""Complete direct-return replay, projection and archive controls."""

from autotqft.completion import contract as COMPLETION
from contextlib import ExitStack
import copy
import os
import pickle
from pathlib import Path
import sys
import tempfile
import types
from unittest.mock import patch

from autotqft.evidence import exact_json as CI
from autotqft.verification import environment as VERIFY_ENVIRONMENT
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


def source_batch_controls(batch):
    """Exercise the actual adapter boundary and every retained artifact role."""
    artifacts = {key: batch.artifact_bytes(key) for key in batch.artifact_ids}
    request, bundle = batch.request, batch.bundle
    producer = producer_id(batch)
    # Discovery uses the documented return namespace, not a parse of every F/R
    # object. Full replay and the closed inventory still reject hidden returns.
    with patch.object(BATCH_ARCHIVE, "_parse_canonical",
                      wraps=BATCH_ARCHIVE._parse_canonical) as parses:
        found = BATCH_ARCHIVE._find_return_artifact(
            request["body"]["solver_route_profile"], artifacts)
        assert found["artifact_id"] == producer and parses.call_count == 1
    for key in artifacts:
        for transform in (bytearray, lambda raw: raw + b" "):
            changed = dict(artifacts)
            changed[key] = transform(changed[key])
            reject_archive(clone_batch(batch, artifacts=changed),
                           "modified retained artifact " + key)
    for key in ("aliased-return", "category-producer-output-sha256-" + "0" * 64):
        changed = dict(artifacts)
        changed[key] = artifacts[producer]
        reject_archive(clone_batch(batch, artifacts=changed),
                       "extra or misidentified producer return")
    reject_archive(clone_batch(batch, bundle_raw=CI.canonical_bytes(bundle) + b" "),
                   "noncanonical v1 bundle")
    unsupported(lambda: BATCH_ARCHIVE._state_from_batch((batch, batch)),
                "multiple direct batches")

    parent_ref = request["body"]["input_artifacts"][0]
    parent_raw = artifacts[parent_ref["artifact_id"]]
    # Input references do not reserve the producer's namespace. A valid N
    # input with that prefix is not a second producer-return document.
    prefixed_parent = CONTRACT.artifact_reference(
        "category-producer-output-sha256-" + REPLAY._sha256(parent_raw),
        parent_ref["artifact_schema"], parent_raw)
    with patch.object(ADAPTER, "_run_category_driver", return_value=(
            CI.loads_exact_json(artifacts[producer].decode("utf-8")))):
        prefixed = ADAPTER.propose_scalar_fusion_children(
            prefixed_parent, parent_raw, source_mode="synthetic_regression")
    with tempfile.TemporaryDirectory() as directory:
        state = BATCH_ARCHIVE.archive_batch(prefixed, os.path.join(directory, "archive"))
        assert_authority_boundary(state, prefixed)
    for outcome in ("COMPLETED", "UNSUPPORTED", "IMPLEMENTATION_FAILURE"):
        output = category_output("fusion", [])
        output["execution_outcome"] = outcome
        with patch.object(ADAPTER, "_run_category_driver", return_value=output):
            empty = ADAPTER.propose_scalar_fusion_children(
                parent_ref, parent_raw, source_mode="synthetic_regression")
        if outcome != "COMPLETED":
            no_normal_return(lambda: BATCH_ARCHIVE._state_from_batch(empty), outcome)
            continue
        with tempfile.TemporaryDirectory() as directory:
            state = BATCH_ARCHIVE.archive_batch(empty, os.path.join(directory, "archive"))
            assert_authority_boundary(state, empty)
            assert not state["proposal_artifacts"] and not state["origin_artifacts"]
            assert not state["v2_bundle"]["body"]["certificate_candidates"]
            assert not state["v2_bundle"]["body"]["resume_frontiers"]
            accounting = state["v2_bundle"]["body"]["proposal_accounting"]
            assert all(accounting[key] == 0 for key in (
                "adapter_declared_normal_return_presentations_observed",
                "distinct_complete_presentations", "byte_duplicate_materializations"))
            receipt = state["replay_receipt"]["body"]
            assert not receipt["reconstructed_presentations"] and not receipt["proposal_artifacts"]
            assert all(receipt[key] == 0 for key in (
                "authenticated_normal_return_presentation_count",
                "distinct_proposal_count", "byte_duplicate_materialization_count"))
            assert "empty_locus_authority" not in receipt
            assert all(value is False for key, value in receipt.items()
                       if key.endswith("_authority"))

    original_replay = REPLAY.replay_normal_return
    def changed_replay(request, bundle, resolver):
        receipt = original_replay(request, bundle, resolver)
        resolver[producer] += b" "
        return receipt
    with patch.object(REPLAY, "replay_normal_return", side_effect=changed_replay):
        reject_archive(batch, "replay changed retained producer bytes")


def adapter_controls():
    """Keep source isolation, launch selection and quantifiers in this vertical."""
    environment = {"JULIA_BIN": "configured"}
    with patch.object(ADAPTER.BACKEND, "configured_julia_command",
                      side_effect=lambda env, *args, repo: ["configured-julia", *args]) as command, \
            patch.object(ADAPTER.subprocess, "Popen") as process:
        process.return_value.returncode = 0
        process.return_value.communicate.return_value = (b"{}", None)
        assert ADAPTER._run_category_driver("fusion", b"{}", environment) == {}
        assert command.call_count == process.call_count == 1
        args, keywords = command.call_args
        assert args[0] == environment and args[1:3] == (ADAPTER._CATEGORY_DRIVER, "fusion")
        assert keywords == {"repo": ADAPTER._REPO}
        args, keywords = process.call_args
        assert args[0][:3] == ["configured-julia", ADAPTER._CATEGORY_DRIVER, "fusion"]
        assert keywords["cwd"] == ADAPTER._REPO
    forbidden = (VERIFY_ENVIRONMENT.EXTERNAL_SOURCE_ENVIRONMENT |
                 VERIFY_ENVIRONMENT.theory_control_environment() | {"KB_DIR"})
    hostile = dict(os.environ, **{name: "forbidden-source" for name in forbidden})
    assert not forbidden.intersection(VERIFY_ENVIRONMENT.scrub_source_blind(hostile))
    for choice in (0, 1, None, "true", [], {}):
        for prepare, args in ((ADAPTER._prepare_scalar_fusion, (None, None)),
                              (ADAPTER._prepare_scalar_braiding, (None,))):
            try:
                prepare(*args, full_domain=choice)
            except ADAPTER.ProposalAdapterRejected as exc:
                assert "Boolean quantifier" in str(exc)
            else:
                raise AssertionError("ambiguous full-domain quantifier accepted")

    parent = parent_spec()
    parent_ref, parent_raw = reference("adapter-parent", "complete-exact-n-presentation@v1", parent)
    child = fusion_child(parent, 1)
    rows = [{"origin_id": "adapter/o1", "spec": child},
            {"origin_id": "adapter/o2", "spec": child}]
    with patch.object(ADAPTER, "_run_category_driver",
                      return_value=category_output("fusion", rows)):
        duplicate = ADAPTER.propose_scalar_fusion_children(
            parent_ref, parent_raw, source_mode="synthetic_regression")
    accounting = duplicate.bundle["body"]["materialization_accounting"]
    assert len(duplicate.proposal_ids) == 1
    assert len(duplicate.bundle["body"]["proposals"][0]["origin_ids"]) == 2
    assert [accounting[key] for key in (
        "complete_presentations_materialized", "distinct_complete_presentations",
        "byte_duplicate_materializations")] == [2, 1, 1]
    bad = category_output("fusion", rows)
    bad["complete_presentations"][0]["spec"]["cat"] = "solver-index-is-not-a-category-label"
    with patch.object(ADAPTER, "_run_category_driver", return_value=bad):
        reject(lambda: ADAPTER.propose_scalar_fusion_children(
            parent_ref, parent_raw, source_mode="synthetic_regression"),
            "solver-origin index disguised as presentation label")


def checked_native_batch(batch, lane, query, equivalence, *, certificate=False):
    """Check all five real routes through one complete archive consumer."""
    request, bundle = batch.request, batch.bundle
    COMPLETION.validate_bundle(bundle, request)
    assert isinstance(batch, COMPLETION.MaterializedProposalBatch)
    assert request["body"]["query_kind"] == query
    assert request["body"]["equivalence_profile"] == equivalence
    assert request["body"]["scientific_scope"] == COMPLETION.QUERY_SCOPE[query]
    assert request["body"]["operational_controls"] == COMPLETION.default_operational_controls()
    assert bundle["body"]["scientific_verdict"] == "NONE"
    certificates = bundle["body"]["certificate_candidates"]
    assert len(certificates) == int(certificate)
    if certificate:
        assert certificates[0]["certificate_kind"] == "solution_family_coverage"
        assert certificates[0]["scientific_authority"] is False
        assert batch.artifact_bytes(certificates[0]["artifact"]["artifact_id"])
    assert len(batch.proposal_ids) == 1
    proposal_ref, proposal_raw = batch.proposal(batch.proposal_ids[0])
    seen, producers = set(), {}
    for row in bundle["body"]["proposals"]:
        assert row["verification_state"] == "NOT_YET_VERIFIED"
        for origin_id in row["origin_ids"]:
            assert origin_id not in seen
            seen.add(origin_id)
            raw = batch.artifact_bytes(origin_id)
            origin = CI.loads_exact_json(raw.decode("utf-8"))
            body = origin["body"]
            assert CI.canonical_bytes(origin) == raw
            assert origin["schema"] == ADAPTER.ORIGIN_SCHEMA and origin["origin_id"] == origin_id
            assert body["lane"] == lane and body["proposal_artifact"] == row["proposal_artifact"]
            assert body["scientific_verdict"] == "NONE" and body["producer_artifacts"]
            assert all(body[key] is False for key in (
                "coverage_authority", "equivalence_authority", "category_identity_authority",
                "admission_authority", "writer_authority", "product_authority"))
            for ref in [row["proposal_artifact"], *body["input_artifacts"], *body["producer_artifacts"]]:
                raw = batch.artifact_bytes(ref["artifact_id"])
                assert CONTRACT.artifact_reference(
                    ref["artifact_id"], ref["artifact_schema"], raw,
                    media_type=ref["media_type"]) == ref
            for ref in body["producer_artifacts"]:
                producers[ref["artifact_id"]] = CI.loads_exact_json(
                    batch.artifact_bytes(ref["artifact_id"]).decode("utf-8"))
    accounting = bundle["body"]["materialization_accounting"]
    assert len(seen) == accounting["complete_presentations_materialized"] == accounting["raw_engine_candidates_seen"]
    original = CI.canonical_bytes(bundle)
    with tempfile.TemporaryDirectory() as directory:
        archive = os.path.join(directory, "archive")
        state = BATCH_ARCHIVE.archive_batch(batch, archive)
        assert_authority_boundary(state, batch)
        assert state["v1_bundle"] == bundle
        assert state["v2_bundle"]["body"]["proposals"] == bundle["body"]["proposals"]
        assert state["request"] == request
        assert BATCH_ARCHIVE.source_artifact_bytes(state) == {
            key: batch.artifact_bytes(key) for key in batch.artifact_ids}
        assert BATCH_ARCHIVE.load_archive_state(archive, state["manifest_id"]) == state
        assert BATCH_ARCHIVE.qualify_archived_proposals(archive, state["manifest_id"]) == (
            BATCH_ARCHIVE.selection_qualifications_from_state(state))
    assert CI.canonical_bytes(batch.bundle) == original
    return proposal_ref, proposal_raw, list(producers.values())


def native_controls():
    """Actual N->F->R, full F/R domains and A1; no synthetic mathematical verdict."""
    if not (os.environ.get("JULIA_BIN") and os.environ.get("JULIA_VERIFY_PROJECT")):
        raise RuntimeError("--native requires the configured exact runtime")
    parent_execution = None
    for full_domain in (False, True):
        n = rank_one_spec("n-only-parent")
        n["ring"] = "R1_PROPOSAL_ADAPTER_V2" if full_domain else "R1_PROPOSAL_ADAPTER"
        name = "proposal-adapter-v2-rank-one-n" if full_domain else "proposal-adapter-rank-one-n"
        n_ref, n_raw = reference(name, "complete-exact-n-presentation@v1", n)
        make_f = ADAPTER.propose_scalar_fusion_atlas if full_domain else ADAPTER.propose_scalar_fusion_children
        make_r = ADAPTER.propose_scalar_braiding_family if full_domain else ADAPTER.propose_scalar_braiding_children
        fusion = make_f(n_ref, n_raw, source_mode="synthetic_regression")
        query = "enumerate_declared_finite_solution_domain" if full_domain else "find_one_presentation"
        f_ref, f_raw, _ = checked_native_batch(
            fusion, "category_coordinates", query,
            "fusion-equivalence@v1" if full_domain else "no-equivalence-claim@v1",
            certificate=full_domain)
        f_spec = CI.loads_exact_json(f_raw.decode("utf-8"))
        assert f_spec["N"] == n["N"] and f_spec["R"] == {}
        assert fusion.request["body"]["solver_route_profile"] == (
            REPLAY.FUSION_ATLAS_ROUTE if full_domain else REPLAY.FUSION_ROUTE)
        original_bundle = CI.canonical_bytes(fusion.bundle)
        parent_execution = ADAPTER.verify_one_proposal(fusion, f_ref["artifact_id"])
        parent = parent_execution.receipt
        assert parent["body"]["outcome"] == "PROVED"
        assert parent["body"]["verifier_role"] == "primary_exact"
        assert parent["body"]["solver_invoked"] is False
        braiding = make_r(parent_execution, source_mode="synthetic_regression")
        r_ref, r_raw, _ = checked_native_batch(
            braiding, "category_coordinates",
            query if full_domain else "complete_partial_presentation",
            "joint-fr-equivalence@v1" if full_domain else "no-equivalence-claim@v1")
        assert braiding.request["body"]["solver_route_profile"] == (
            REPLAY.BRAIDING_ENUMERATION_ROUTE if full_domain else REPLAY.BRAIDING_ROUTE)
        # The empty rank-one F and R tables have equal bytes but distinct types.
        assert r_raw == f_raw and r_ref["artifact_id"] != f_ref["artifact_id"]
        assert r_ref["artifact_schema"] != f_ref["artifact_schema"]
        child = ADAPTER.verify_one_proposal(
            braiding, r_ref["artifact_id"], parent_execution=parent_execution).receipt
        assert child["body"]["outcome"] == "PROVED"
        assert child["body"]["verifier_role"] == "dependent_exact"
        assert child["body"]["parent_receipt_ids"] == [parent["receipt_id"]]
        assert [row["cost_class"] for row in child["body"]["predicate_plan"]] == [
            "C0_contract_bytes", "C0_contract_bytes", "C5_child_profile"]
        if not full_domain:
            standalone = ADAPTER.OBJECT.execute_closed_presentation(
                r_ref, r_raw, "braided_fusion_category").receipt
            assert standalone["body"]["outcome"] == child["body"]["outcome"]
            cost = lambda receipts: sum(
                row["cost_class"] == "C4_global_coherence"
                for receipt in receipts for row in receipt["body"]["predicate_plan"])
            assert cost((parent, child)) == 1 and cost((parent, standalone)) == 2
        assert CI.canonical_bytes(fusion.bundle) == original_bundle
        assert all(row["verification_state"] == "NOT_YET_VERIFIED"
                   for batch in (fusion, braiding) for row in batch.bundle["body"]["proposals"])
        reject(lambda: ADAPTER.verify_one_proposal(
            fusion, f_ref["artifact_id"], parent_execution=parent_execution),
            "parent on primary verification")
        reject(lambda: ADAPTER.verify_one_proposal(braiding, r_ref["artifact_id"]),
               "R without proved F parent")
        reject(lambda: ADAPTER.verify_one_proposal(fusion, "solver-proposal-sha256-" + "0" * 64),
               "proposal outside batch")
        reject(lambda: ADAPTER.propose_scalar_fusion_children(n_ref, n_raw + b" "),
               "N bytes outside reference")
        reject(lambda: pickle.dumps(fusion), "serialized batch")
        reject(lambda: copy.copy(fusion), "copied batch")

    symmetry = ADAPTER.propose_a1_symmetry_category(1, source_mode="synthetic_regression")
    ref, raw, producers = checked_native_batch(
        symmetry, "symmetry_coordinates", "complete_partial_presentation", "no-equivalence-claim@v1")
    assert all(symmetry.request["body"][key] == braiding.request["body"][key]
               for key in ("target_profile", "presentation_profile"))
    spec = CI.loads_exact_json(raw.decode("utf-8"))
    assert spec["ring"] == "A1-level-1-fusion-ring" and spec["F"] and spec["R"]
    assert len(producers) == 1 and producers[0]["schema"] == A1.PRIMARY_SCHEMA
    assert producers[0]["spec"] == spec
    receipt = ADAPTER.verify_one_proposal(symmetry, ref["artifact_id"]).receipt
    assert receipt["body"]["outcome"] == "PROVED" and receipt["body"]["solver_invoked"] is False
    supplied = CI.loads_exact_json(Path(__file__).with_name("fixtures").joinpath(
        "scalar_refinement_z3_parent.spec.json").read_text())
    supplied["R"] = {}
    ref, raw = reference("proposal-adapter-supplied-f", ADAPTER.FUSION_PRESENTATION_PROFILE, supplied)
    reject(lambda: ADAPTER.propose_scalar_fusion_children(ref, raw), "supplied F on N-only route")
    reject(lambda: ADAPTER.propose_scalar_braiding_children(object()), "unproved F parent")
    print("native return chain: complete F, dependent R, full F/R domains and A1 PASS")


def archive_controls():
    batch = build_batch()
    source_batch_controls(batch)
    roles = proposal_roles(batch)
    a_id, a_origins = roles["A"]
    b_id, b_origins = roles["B"]
    assert set(a_origins).isdisjoint(b_origins)

    # Archiving may reopen exact producer-return bytes, but must not invoke a
    # solver, category verifier, selection policy, or independent C7 replay.
    def fatal(*_args, **_kwargs):
        raise AssertionError("forbidden heavy/downstream operation during archive")

    assert all(
        getattr(value, "__name__", "") !=
            "solver_verifier_cr1_independent_c7"
        for value in BATCH_ARCHIVE.__dict__.values())
    c7_module_name = "solver_verifier_cr1_independent_c7"
    fake_c7 = types.ModuleType(c7_module_name)
    fake_c7.validate_replay = fatal
    positive_temporary = tempfile.TemporaryDirectory()
    archive = os.path.join(positive_temporary.name, "archive")
    with ExitStack() as stack:
        for owner,name in ((ADAPTER,"_run_category_driver"), (ADAPTER,"verify_one_proposal"),
                           (ADAPTER.A1,"generate_primary"), (BATCH_ARCHIVE,"qualify_archived_proposals")):
            stack.enter_context(patch.object(owner,name,fatal))
        stack.enter_context(patch.dict(sys.modules,{c7_module_name:fake_c7}))
        state = BATCH_ARCHIVE.archive_batch(batch, archive)
        assert set(row["artifact_id"] for row in state["proposal_artifacts"]) == {a_id,b_id}
        manifest_id = state["manifest_id"]
        reloaded = BATCH_ARCHIVE.load_archive_state(archive,manifest_id)
        assert reloaded == state
    select = lambda ids=None: BATCH_ARCHIVE.qualify_archived_proposals(archive,manifest_id,ids)
    validate = lambda rows: BATCH_ARCHIVE.validate_selection_qualifications_with_archive(rows,archive,manifest_id)
    qa, = select([a_id])
    qb, = select([b_id])
    assert BATCH_ARCHIVE.selection_qualifications_from_state(copy.deepcopy(reloaded),[a_id]) == (qa,)
    for qualification in (qa, qb):
        assert validate([qualification]) == (qualification,)
        body = qualification["body"]
        assert body["archive_manifest_id"] == manifest_id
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
    original_physical_load = CLOSURE.DurableClosureArchiveSession.load
    with patch.object(CLOSURE.DurableClosureArchiveSession,"load",autospec=True,
                      side_effect=original_physical_load) as physical_loads, \
            patch.object(BATCH_ARCHIVE,"_selection_indexes",wraps=BATCH_ARCHIVE._selection_indexes) as index_builds:
        qualified_many = select()
        assert physical_loads.call_count == 1 and index_builds.call_count == 1
        assert tuple(
            row["body"]["selected_proposal"]["artifact_id"]
            for row in qualified_many) == tuple(sorted((a_id, b_id)))
        assert qualified_many == (
            qa if a_id < b_id else qb,
            qb if a_id < b_id else qa,
        )
        validated_many = validate(tuple(reversed(qualified_many)))
        assert validated_many == qualified_many
        assert physical_loads.call_count == 2 and index_builds.call_count == 2
    assert select([a_id]) == (qa,)
    loaded_state = BATCH_ARCHIVE.load_archive_state(archive,manifest_id)
    indexed_root_id, proposals_by_id, origins_by_id = (
        BATCH_ARCHIVE._selection_indexes(loaded_state))
    assert indexed_root_id == loaded_state["root"]["root_id"]
    reject(
        lambda: BATCH_ARCHIVE._qualification_from_state(
            loaded_state, a_id, selection_indexes=(
                "another-archive-root", proposals_by_id, origins_by_id)),
        "selection indexes reused across archive roots")
    reject(
        lambda: select([a_id, a_id]),
        "a repeated multi-selection proposal identity")
    reject(
        lambda: select(["outside-archive"]),
        "an out-of-archive multi-selection proposal identity")
    reject(
        lambda: validate((qa,qa)),
        "repeated documents in archive-aware multi-validation")
    reject(
        lambda: BATCH_ARCHIVE.qualify_archived_proposals(
            archive, manifest_id, [a_id], list(a_origins)),
        "a caller-supplied origin list")
    reject(
        lambda: BATCH_ARCHIVE.qualify_archived_proposals(batch, manifest_id),
        "selection before a durable archive root")

    # A content-addressed but owner-trimmed qualification remains powerless
    # and cannot validate against the actual archived owner set.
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
        lambda: validate([trimmed]),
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
        reject(
            lambda: BATCH_ARCHIVE.qualify_archived_proposals(
                unpublished_path, forged_state["manifest_id"], [a_id]),
            "an unpublished in-memory closure as a physical archive")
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
        state = BATCH_ARCHIVE.archive_batch(batch, archive)
        object_path = CLOSURE._object_path(
            os.path.join(archive, "objects"), b_id)
        with open(object_path, "ab") as handle:
            handle.write(b" ")
        reject(
            lambda: BATCH_ARCHIVE.load_archive_state(archive, state["manifest_id"]),
            "corrupt archived proposal bytes")
        reject(
            lambda: BATCH_ARCHIVE.qualify_archived_proposals(archive, state["manifest_id"], [b_id]),
            "a new selection after archived proposal corruption")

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
            lambda: BATCH_ARCHIVE.qualify_archived_proposals(archive, manifest_id, [a_id]),
            "selection after a pre-root crash")

    print(
        "solver_verifier_normal_return_batch_archive_candidate_test: exact "
        "request/v1/v2/producer/replay/batch/proposal/origin inventory is "
        "published objects-first/root-last and freshly reloaded before "
        "selection; transaction-scoped multi-selection loads and indexes the "
        "complete root-bound batch once while A retains o1+o2 and B/o3 "
        "remains archived and later "
        "selectable; missing B/o3, owner swaps, v1/v2 mismatch, stale "
        "receipt, corruption, caller owner lists, unpublished "
        "closures, and pre-root selection fail closed; each new qualification "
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
    adapter_controls()
    replay_controls()
    archive_controls()
    if sys.argv[1:] == ["--native"]:
        native_controls()
    elif sys.argv[1:]:
        raise SystemExit("usage: normal-return archive controls [--native]")


if __name__ == "__main__":
    main()
