"""Focused scientific controls for the persistent discovery verifier worker."""

import copy
import os

from autotqft.evidence import exact_json as CI
import solver_verifier_braided_child_executor as CHILD
import solver_verifier_contract as CONTRACT
from autotqft.verification import receipt as RECEIPT
import solver_verifier_local_verification_batch as BATCH
import solver_verifier_local_verification_campaign as CAMPAIGN
from autotqft.verification import closed_object as OBJECT


HERE = os.path.dirname(os.path.abspath(__file__))


def _rejects(action, expected, label):
    try:
        action()
    except expected:
        return
    raise AssertionError("persistent verifier accepted " + label)


def _reference(artifact_id, schema, raw):
    return CONTRACT.artifact_reference(artifact_id, schema, raw)


def _rank_one(cat):
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "CAMPAIGN_RANK_ONE",
        "cat": cat,
        "labels": ["1"],
        "unit": "1",
        "N": [["1", "1", "1", 1]],
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }


def _artifact_document(execution, schema):
    references = {
        reference["artifact_id"]: reference
        for row in execution.receipt["body"]["execution_trace"]
        for reference in row["evidence_artifacts"]
        if reference["artifact_schema"] == schema
    }
    assert len(references) == 1
    reference = next(iter(references.values()))
    return CI.loads_exact_json(
        execution.artifact_bytes(reference["artifact_id"]).decode("utf-8"))


def _scientific_signature(execution, kernel_schema):
    kernel = _artifact_document(execution, kernel_schema)
    stage_names = (
        ("contract", "fusion", "braided")
        if kernel_schema == OBJECT.KERNEL_SCHEMA else
        ("contract", "parent_binding", "braided"))
    return (
        execution.receipt["body"]["outcome"],
        tuple(
            (name, None if kernel[name] is None else kernel[name]["outcome"])
            for name in stage_names),
        tuple(
            (row["predicate_id"], row["outcome"])
            for row in execution.receipt["body"]["execution_trace"]),
    )


def _assert_campaign_receipt(execution, expected_subject, expected_mode):
    CONTRACT.validate_verification_receipt(execution.receipt)
    body = execution.receipt["body"]
    assert "telemetry" not in CI.canonical_json(execution.receipt)
    assert body["subject"] == expected_subject
    assert body["fresh_process"] is False
    assert body["unknown_coordinates_selected"] is False
    assert body["solver_invoked"] is False
    assert body["writer_authority"] is False
    assert body["product_authority"] is False
    batch = _artifact_document(execution, BATCH.CAMPAIGN_BATCH_SCHEMA)
    assert batch["mode"] == expected_mode
    assert batch["scope"] == BATCH.CAMPAIGN_BATCH_SCOPE
    assert batch["item_count"] == 1
    assert batch["result_count"] == 1
    assert batch["item_ids"] == [expected_subject["artifact_id"]]
    assert all(batch[field] is False for field in BATCH._FALSE_BATCH_FIELDS)
    diagnostics = batch["diagnostics"]
    assert diagnostics["worker_runtime_binding_consumed"] is True
    assert diagnostics["shared_process_campaign_worker"] is True
    assert diagnostics["fresh_process_per_batch"] is False
    assert diagnostics["independent_replay_shared"] is False
    assert diagnostics["validated_campaign_result_completed"] is True
    implementation_reference = body["implementation"]
    implementation = CI.loads_exact_json(
        execution.artifact_bytes(
            implementation_reference["artifact_id"]).decode("utf-8"))
    implementation_body = implementation["body"]
    assert implementation_body["one_julia_process_per_worker"] is True
    assert implementation_body["runtime_observations_per_worker"] == 1
    assert implementation_body[
        "one_runtime_observation_per_verifier_context"] is False
    assert implementation_body["multiple_separately_bound_immutable_batches"] is True
    assert implementation_body["fresh_process_per_batch"] is False
    assert implementation_body["exact_n_domain_reuse_across_batches"] is False
    assert implementation_body["unexpected_backend_failure_poisons_worker"] is True
    assert implementation_body["untrusted_proposer_process_shared"] is False
    assert implementation_body["independent_replay_shared"] is False
    return batch


def _instrumented_session():
    counts = {
        "implementation_snapshot": 0,
        "snapshot_write": 0,
        "runtime_observation": 0,
        "worker_launch": 0,
    }
    originals = {
        "implementation": CAMPAIGN._implementation_snapshot,
        "write": CAMPAIGN._write_snapshot,
        "observe": CAMPAIGN.RUNTIME.observe,
        "launch": CAMPAIGN._launch_worker,
    }

    def implementation():
        counts["implementation_snapshot"] += 1
        return originals["implementation"]()

    def write(root, sources):
        counts["snapshot_write"] += 1
        return originals["write"](root, sources)

    def observe(*arguments, **keywords):
        counts["runtime_observation"] += 1
        return originals["observe"](*arguments, **keywords)

    def launch(arguments, *, environment):
        counts["worker_launch"] += 1
        return originals["launch"](arguments, environment=environment)

    CAMPAIGN._implementation_snapshot = implementation
    CAMPAIGN._write_snapshot = write
    CAMPAIGN.RUNTIME.observe = observe
    CAMPAIGN._launch_worker = launch
    try:
        session = CAMPAIGN.LocalVerificationCampaignSession()
    finally:
        CAMPAIGN._implementation_snapshot = originals["implementation"]
        CAMPAIGN._write_snapshot = originals["write"]
        CAMPAIGN.RUNTIME.observe = originals["observe"]
        CAMPAIGN._launch_worker = originals["launch"]
    assert counts == {
        "implementation_snapshot": 1,
        "snapshot_write": 1,
        "runtime_observation": 1,
        "worker_launch": 1,
    }
    return session


def _assert_telemetry(telemetry, *, batch_count, primary_count, child_count):
    assert set(telemetry) == {
        *CAMPAIGN._TELEMETRY_INTEGER_FIELDS, "result_outcome_counts"}
    assert all(
        type(telemetry[field]) is int and telemetry[field] >= 0
        for field in CAMPAIGN._TELEMETRY_INTEGER_FIELDS)
    assert set(telemetry["result_outcome_counts"]) == (
        RECEIPT.OUTCOMES)
    assert all(
        type(value) is int and value >= 0
        for value in telemetry["result_outcome_counts"].values())
    assert telemetry["implementation_snapshot_count"] == 1
    assert telemetry["runtime_observation_count"] == 1
    assert telemetry["runtime_attestation_process_launch_count"] == 1
    assert telemetry["runtime_attestation_file_write_count"] == 2
    assert telemetry["worker_process_launch_attempt_count"] == 1
    assert telemetry["worker_process_started_count"] == 1
    assert telemetry["worker_restart_count"] == 0
    assert telemetry["batch_request_count"] == batch_count
    assert telemetry["sealed_batch_count"] == batch_count
    assert telemetry["last_sealed_batch_ordinal"] == batch_count
    assert telemetry["item_request_count"] == batch_count
    assert telemetry["primary_batch_count"] == primary_count
    assert telemetry["braided_child_batch_count"] == child_count
    assert telemetry["temporary_subject_file_write_count"] == batch_count
    assert telemetry["temporary_parent_file_write_count"] == 2 * child_count
    assert telemetry["temporary_request_file_write_count"] == batch_count
    assert telemetry["temporary_result_file_read_count"] == batch_count
    assert telemetry["temporary_request_directory_cleanup_count"] == batch_count
    assert telemetry["explicit_fsync_count"] == 0
    for field in (
            "implementation_snapshot_elapsed_ns",
            "snapshot_write_elapsed_ns", "runtime_observation_elapsed_ns",
            "worker_startup_elapsed_ns", "request_transport_write_elapsed_ns",
            "batch_roundtrip_elapsed_ns", "result_transport_read_elapsed_ns",
            "request_cleanup_elapsed_ns", "snapshot_byte_count",
            "runtime_attestation_byte_count", "temporary_subject_byte_count",
            "temporary_request_byte_count", "temporary_result_byte_count"):
        assert telemetry[field] > 0
    if child_count:
        assert telemetry["temporary_parent_byte_count"] > 0
    else:
        assert telemetry["temporary_parent_byte_count"] == 0


def main():
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        print(
            "solver_verifier_local_verification_campaign_test: runtime "
            "unavailable; no scientific verdict")
        return

    fixture = os.path.join(
        HERE, "fixtures", "scalar_refinement_z3_parent.spec.json")
    braided = CI.loads_exact_json(open(fixture, encoding="utf-8").read())
    braided["cat"] = "persistent-campaign-z3"
    fusion = copy.deepcopy(braided)
    fusion["R"] = {}
    fusion_raw = CI.canonical_bytes(fusion)
    rank_one_raw = CI.canonical_bytes(_rank_one("persistent-campaign-rank-one"))
    fusion_item = (
        _reference(
            "persistent-campaign-f-z3",
            "complete-exact-nf-presentation@v1", fusion_raw),
        fusion_raw,
    )
    rank_one_item = (
        _reference(
            "persistent-campaign-f-rank-one",
            "complete-exact-nf-presentation@v1", rank_one_raw),
        rank_one_raw,
    )

    # Two immutable batches share exactly one implementation snapshot and
    # Julia process. One observation has separately bound primary and child
    # contexts. The batches do not share a C1 verdict: each
    # accounts for its own complete N and F proof.
    session = _instrumented_session()
    runtime_rows = {mode: CI.loads_exact_json(raw.decode("utf-8"))
                    for mode, raw in session._runtime_raws.items()}
    assert runtime_rows["primary"]["body"] == runtime_rows["braided_child"]["body"]
    assert runtime_rows["primary"]["observation_context"] == CAMPAIGN.LOCAL.PRIMARY_CONTEXT
    assert runtime_rows["braided_child"]["observation_context"] == CAMPAIGN.LOCAL.CHILD_CONTEXT
    assert runtime_rows["primary"]["attestation_id"] != runtime_rows["braided_child"]["attestation_id"]
    assert not (
        set(OBJECT.VERIFY_ENVIRONMENT.EXTERNAL_SOURCE_ENVIRONMENT) &
        set(session._environment))
    primary_fusion = session.execute_primary_batch([fusion_item])
    primary_rank_one = session.execute_primary_batch([rank_one_item])
    assert [row.receipt["body"]["outcome"] for row in (
            *primary_fusion, *primary_rank_one)] == ["PROVED", "PROVED"]
    fusion_batch = _assert_campaign_receipt(
        primary_fusion[0], fusion_item[0], "primary")
    rank_one_batch = _assert_campaign_receipt(
        primary_rank_one[0], rank_one_item[0], "primary")
    original_batch_bytes = CI.canonical_bytes(rank_one_batch)
    validated = BATCH.validate_kernel_batch(
        rank_one_batch, "primary", (rank_one_item,), "fusion_category",
        persistent_worker=True)
    assert CI.canonical_bytes(validated) == original_batch_bytes
    assert CI.canonical_bytes(rank_one_batch) == original_batch_bytes
    _rejects(lambda: BATCH.validate_kernel_batch(
        rank_one_batch, "primary", (rank_one_item,), "fusion_category"),
        BATCH.LocalVerificationBatchRejected,
        "a persistent result selected as one-shot")
    for field in ("item_count", "result_count"):
        for value in (True, 1.0):
            changed = copy.deepcopy(rank_one_batch)
            changed[field] = value
            _rejects(lambda: BATCH.validate_kernel_batch(
                changed, "primary", (rank_one_item,), "fusion_category",
                persistent_worker=True), BATCH.LocalVerificationBatchRejected,
                "a Boolean or non-integer occurrence count")
    changed = copy.deepcopy(rank_one_batch)
    del changed["results"][0]["kernel"]["outcome"]
    _rejects(lambda: BATCH.validate_kernel_batch(
        changed, "primary", (rank_one_item,), "fusion_category",
        persistent_worker=True), BATCH.LocalVerificationBatchRejected,
        "a poisoned persistent result")
    for batch in (fusion_batch, rank_one_batch):
        assert batch["diagnostics"]["exact_n_domain_count"] == 1
        assert batch["diagnostics"]["based_ring_evaluation_count"] == 1
        assert batch["diagnostics"][
            "fusion_presentation_evaluation_count"] == 1
        assert batch["diagnostics"][
            "braided_presentation_evaluation_count"] == 0
        assert batch["diagnostics"]["parent_load_count"] == 0
    assert (
        primary_fusion[0].receipt["body"]["implementation"] ==
        primary_rank_one[0].receipt["body"]["implementation"])
    assert (
        primary_fusion[0].receipt["body"]["runtime_contract"] ==
        primary_rank_one[0].receipt["body"]["runtime_contract"])
    _assert_telemetry(
        session.telemetry, batch_count=2, primary_count=2, child_count=0)
    assert session.telemetry["result_outcome_counts"]["PROVED"] == 2
    assert session.telemetry["scientific_exact_n_domain_count"] == 2
    assert session.telemetry["scientific_based_ring_evaluation_count"] == 2
    assert session.telemetry[
        "scientific_fusion_presentation_evaluation_count"] == 2
    assert session.telemetry[
        "scientific_braided_presentation_evaluation_count"] == 0
    assert session.telemetry["scientific_parent_load_count"] == 0

    # The current one-shot implementation is the development differential.
    # Only the execution topology differs; scientific stage outcomes and the
    # complete predicate trace are identical.
    one_shot_primary = BATCH.execute_primary_batch(
        [fusion_item, rank_one_item])
    assert [
        _scientific_signature(row, OBJECT.KERNEL_SCHEMA)
        for row in (*primary_fusion, *primary_rank_one)
    ] == [
        _scientific_signature(row, OBJECT.KERNEL_SCHEMA)
        for row in one_shot_primary
    ]

    braided_raw = CI.canonical_bytes(braided)
    bad_braided = copy.deepcopy(braided)
    bad_braided["R"][sorted(bad_braided["R"])[0]] = {"rat": [0, 1]}
    bad_braided_raw = CI.canonical_bytes(bad_braided)
    braided_item = (
        _reference(
            "persistent-campaign-r-z3",
            "complete-exact-nfr-presentation@v1", braided_raw),
        braided_raw,
    )
    bad_braided_item = (
        _reference(
            "persistent-campaign-r-z3-bad",
            "complete-exact-nfr-presentation@v1", bad_braided_raw),
        bad_braided_raw,
    )

    # The same canonical verifier worker opens the exact positive F parent
    # once per R batch and runs complete C5 for every eligible child.  It never
    # shares a process with the untrusted proposer.
    try:
        child_good = session.execute_braided_child_batch(
            primary_fusion[0], [braided_item])
        child_bad = session.execute_braided_child_batch(
            primary_fusion[0], [bad_braided_item])
        assert [row.receipt["body"]["outcome"] for row in (
                *child_good, *child_bad)] == ["PROVED", "DISPROVED"]
        assert (
            child_good[0].receipt["body"]["implementation"] ==
            primary_fusion[0].receipt["body"]["implementation"])
        assert (
            child_good[0].receipt["body"]["runtime_contract"] !=
            primary_fusion[0].receipt["body"]["runtime_contract"])
        for execution, item in zip(
                (*child_good, *child_bad),
                (braided_item, bad_braided_item)):
            child_batch = _assert_campaign_receipt(
                execution, item[0], "braided_child")
            assert child_batch["diagnostics"]["exact_n_domain_count"] == 0
            assert child_batch["diagnostics"][
                "based_ring_evaluation_count"] == 0
            assert child_batch["diagnostics"][
                "fusion_presentation_evaluation_count"] == 0
            assert child_batch["diagnostics"][
                "braided_presentation_evaluation_count"] == 1
            assert child_batch["diagnostics"]["parent_load_count"] == 1
            assert execution.receipt["body"]["parent_receipt_ids"] == [
                primary_fusion[0].receipt["receipt_id"]]
        _assert_telemetry(
            session.telemetry, batch_count=4,
            primary_count=2, child_count=2)
        assert session.telemetry["result_outcome_counts"]["PROVED"] == 3
        assert session.telemetry["result_outcome_counts"]["DISPROVED"] == 1
        assert sum(session.telemetry["result_outcome_counts"].values()) == 4
        assert session.telemetry["scientific_exact_n_domain_count"] == 2
        assert session.telemetry[
            "scientific_based_ring_evaluation_count"] == 2
        assert session.telemetry[
            "scientific_fusion_presentation_evaluation_count"] == 2
        assert session.telemetry[
            "scientific_braided_presentation_evaluation_count"] == 2
        assert session.telemetry["scientific_parent_load_count"] == 2
        one_shot_children = BATCH.execute_braided_child_batch(
            primary_fusion[0], [braided_item, bad_braided_item])
        assert [
            _scientific_signature(row, CHILD.KERNEL_SCHEMA)
            for row in (*child_good, *child_bad)
        ] == [
            _scientific_signature(row, CHILD.KERNEL_SCHEMA)
            for row in one_shot_children
        ]

        # Stored worker output remains independently validated on the Python
        # side.  Self-consistent false-authority or count-type mutations fail.
        changed_authority = copy.deepcopy(child_batch)
        changed_authority["writer_invoked"] = True
        _rejects(
            lambda: BATCH.validate_kernel_batch(
                changed_authority, "braided_child", (bad_braided_item,),
                "fusion_category", persistent_worker=True,
                parent_raw=fusion_raw,
                parent_receipt_raw=CI.canonical_bytes(
                    primary_fusion[0].receipt)),
            BATCH.LocalVerificationBatchRejected,
            "a writer-authority escalation")
        changed_count = copy.deepcopy(child_batch)
        changed_count["diagnostics"][
            "braided_presentation_evaluation_count"] = True
        _rejects(
            lambda: BATCH.validate_kernel_batch(
                changed_count, "braided_child", (bad_braided_item,),
                "fusion_category", persistent_worker=True,
                parent_raw=fusion_raw,
                parent_receipt_raw=CI.canonical_bytes(
                    primary_fusion[0].receipt)),
            BATCH.LocalVerificationBatchRejected,
            "a Boolean scientific count")
    except BaseException:
        session._abort()
        raise

    _rejects(
        session.__reduce__, TypeError,
        "serialization of process-local worker state")

    # A command that attempts to escape the isolated session root terminates
    # the exact worker.  The public session then poisons itself; no later
    # candidate can inherit backend state or receive a verdict.
    outside = os.path.join(
        os.path.dirname(session._root), "campaign-path-escape-control")
    malformed_command = {
        "schema": CAMPAIGN.CAMPAIGN_COMMAND_SCHEMA,
        "command": "verify",
        "request_id": "path-escape-control",
        "request_path": outside,
        "output_path": outside + "-output",
    }
    session._process.stdin.write(CI.canonical_json(malformed_command) + "\n")
    session._process.stdin.flush()
    session._process.wait()
    _rejects(
        lambda: session.execute_primary_batch([rank_one_item]),
        CAMPAIGN.LocalVerificationCampaignUnavailable,
        "reuse after unexpected worker death")
    assert session.telemetry["worker_poison_count"] == 1
    assert session.telemetry["batch_request_count"] == 4
    session.close()

    print(
        "solver_verifier_local_verification_campaign_test: persistent "
        "canonical worker, exact C1/C4/C5 scientific differential, one "
        "verifier launch, immutable batch accounting, worker poison PASS")


if __name__ == "__main__":
    main()
