"""Exact one-shot/persistent differential for the untrusted F/R proposer."""

import copy
import os
import time

import canonical_identity as CI
import causal_discovery_positive_test as FIXTURE
import discovery_campaign as CAMPAIGN
import solver_verifier_causal_proposal_campaign as CAMPAIGN_PROPOSER
import solver_verifier_proposal_adapters_v2_candidate as ADAPTER


def _must_fail(action, expected):
    try:
        action()
    except expected:
        return
    raise AssertionError("persistent proposer accepted an off-contract action")


def main():
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        print(
            "solver_verifier_causal_proposal_campaign_test: runtime "
            "unavailable; no scientific verdict")
        return

    n_document = FIXTURE._vec_z2()
    n_raw = CI.canonical_bytes(n_document)
    hostile = dict(os.environ)
    for name in CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT:
        hostile[name] = os.path.join("/forbidden-external-answer", name)
    scientific_environment = ADAPTER._scrubbed_environment(hostile)

    one_shot_started = time.perf_counter_ns()
    one_shot_f = ADAPTER._run_category_driver(
        "fusion", n_raw, scientific_environment)
    ADAPTER._validate_category_output(one_shot_f, "fusion", n_document)
    assert one_shot_f["complete_presentations"]
    parent = one_shot_f["complete_presentations"][0]["spec"]
    parent_raw = CI.canonical_bytes(parent)
    one_shot_r = ADAPTER._run_category_driver(
        "braiding", parent_raw, scientific_environment)
    ADAPTER._validate_category_output(one_shot_r, "braiding", parent)
    one_shot_elapsed = time.perf_counter_ns() - one_shot_started

    launches = []
    original_launch = CAMPAIGN_PROPOSER._launch_worker

    def observed_launch(arguments, *, environment):
        launches.append(tuple(arguments))
        return original_launch(arguments, environment=environment)

    CAMPAIGN_PROPOSER._launch_worker = observed_launch
    persistent_started = time.perf_counter_ns()
    session = None
    dispatches = []
    try:
        session = CAMPAIGN_PROPOSER.CausalProposalCampaignSession(
            session_nonce="focused-vec-z2-f-to-r",
            environment=hostile)
        assert not (
            CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT & set(session._environment))
        assert CAMPAIGN_PROPOSER.loads_snapshot_manifest(
            session.snapshot_manifest_raw) == session.snapshot_manifest
        assert session.snapshot_manifest["session_id"] == session.session_id
        component_names = [
            row["logical_name"]
            for row in session.snapshot_manifest["components"]]
        assert component_names == list(
            CAMPAIGN_PROPOSER._SESSION_COMPONENT_FILES)
        assert all(
            name in component_names for name in
            CAMPAIGN_PROPOSER._CONTROLLER_SNAPSHOT_FILES)
        changed_snapshot = copy.deepcopy(session.snapshot_manifest)
        changed_snapshot["components"][0]["sha256"] = "0" * 64
        _must_fail(
            lambda: CAMPAIGN_PROPOSER.validate_snapshot_manifest(
                changed_snapshot),
            CAMPAIGN_PROPOSER.CausalProposalCampaignRejected)
        persistent_f = session.execute(
            "fusion", n_raw,
            dispatch_observer=lambda: dispatches.append("fusion"))
        persistent_r = session.execute(
            "braiding", parent_raw,
            dispatch_observer=lambda: dispatches.append("braiding"))
        persistent_elapsed = time.perf_counter_ns() - persistent_started
        assert CI.canonical_bytes(persistent_f) == CI.canonical_bytes(one_shot_f)
        assert CI.canonical_bytes(persistent_r) == CI.canonical_bytes(one_shot_r)

        # A valid exact presentation supplied to the wrong proposer mode is a
        # typed unsupported request, not a worker failure.  The persistent
        # route must match the one-shot document and remain live afterward.
        unsupported_one_shot = ADAPTER._run_category_driver(
            "fusion", parent_raw, scientific_environment)
        unsupported_persistent = session.execute(
            "fusion", parent_raw,
            dispatch_observer=lambda: dispatches.append(
                "unsupported-fusion"))
        assert unsupported_one_shot["execution_outcome"] == "UNSUPPORTED"
        assert CI.canonical_bytes(unsupported_persistent) == CI.canonical_bytes(
            unsupported_one_shot)
        telemetry = session.telemetry
        assert len(launches) == 1
        assert dispatches == ["fusion", "braiding", "unsupported-fusion"]
        assert telemetry["worker_process_launch_attempt_count"] == 1
        assert telemetry["worker_process_started_count"] == 1
        assert telemetry["worker_restart_count"] == 0
        assert telemetry["request_count"] == 3
        assert telemetry["sealed_request_count"] == 3
        assert telemetry["last_sealed_request_ordinal"] == 3
        assert telemetry["fusion_request_count"] == 2
        assert telemetry["braiding_request_count"] == 1
        assert telemetry["temporary_input_file_write_count"] == 3
        assert telemetry["temporary_output_file_read_count"] == 3
        assert telemetry["explicit_fsync_count"] == 0
        assert session.scientific_authority is False
        assert session.coverage_authority is False
        assert session.identity_authority is False
        assert session.writer_authority is False
        assert session.product_authority is False
        _must_fail(
            lambda: session.execute("fusion_atlas", n_raw),
            CAMPAIGN_PROPOSER.CausalProposalCampaignRejected)

        # An unexpected worker death is operational and poisons the session;
        # it is never converted into an empty proposal or scientific result.
        session._process.kill()
        session._process.wait()
        _must_fail(
            lambda: session.execute("fusion", n_raw),
            CAMPAIGN_PROPOSER.CausalProposalCampaignUnavailable)
        assert session.telemetry["worker_poison_count"] == 1
        _must_fail(
            lambda: session.execute("fusion", n_raw),
            CAMPAIGN_PROPOSER.CausalProposalCampaignUnavailable)
    finally:
        CAMPAIGN_PROPOSER._launch_worker = original_launch
        if session is not None:
            session.close()

    print(
        "solver_verifier_causal_proposal_campaign_test: exact one-shot/"
        "persistent F/R outputs agree; one persistent untrusted worker served "
        "two complete solver requests, external sources stayed scrubbed, and "
        "worker failure remained operational; observed one_shot_ns=%d "
        "persistent_ns=%d" % (one_shot_elapsed, persistent_elapsed))


if __name__ == "__main__":
    main()
