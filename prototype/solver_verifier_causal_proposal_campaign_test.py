"""Exact one-shot/persistent differential for the untrusted F/R proposer."""

import copy
import os
import time

from autotqft.evidence import exact_json as CI
import causal_discovery_positive_test as FIXTURE
from autotqft.verification import environment as VERIFY_ENVIRONMENT
import solver_verifier_causal_proposal_campaign as CAMPAIGN_PROPOSER
import solver_verifier_proposal_adapters as ADAPTER


def _must_fail(action, expected):
    try:
        action()
    except expected:
        return
    raise AssertionError("persistent proposer accepted an off-contract action")


def _remint_snapshot(document):
    """Rebind deliberately changed synthetic metadata, never an archived DB."""
    rows = [[r["logical_name"], r["byte_count"], r["sha256"]]
            for r in document["components"]]
    digest = CAMPAIGN_PROPOSER._sha256(CI.canonical_bytes([
        "autotqft-persistent-proposer-snapshot@v1", rows]))
    document["implementation_snapshot_sha256"] = digest
    document["session_id"] = "causal-proposal-campaign-session-sha256-" + (
        CAMPAIGN_PROPOSER._sha256(CI.canonical_bytes([
            "autotqft-causal-proposal-campaign-session@v1",
            document["session_profile"], document["session_nonce"], digest])))
    return document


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
    for name in VERIFY_ENVIRONMENT.EXTERNAL_SOURCE_ENVIRONMENT:
        hostile[name] = os.path.join("/forbidden-external-answer", name)
    scientific_environment = VERIFY_ENVIRONMENT.scrub_source_blind(hostile)

    one_shot_started = time.perf_counter_ns()
    one_shot_f = ADAPTER._run_category_driver(
        "fusion", n_raw, scientific_environment)
    ADAPTER.validate_category_output(one_shot_f, "fusion", n_document)
    assert one_shot_f["complete_presentations"]
    parent = one_shot_f["complete_presentations"][0]["spec"]
    parent_raw = CI.canonical_bytes(parent)
    one_shot_r = ADAPTER._run_category_driver(
        "braiding", parent_raw, scientific_environment)
    ADAPTER.validate_category_output(one_shot_r, "braiding", parent)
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
            VERIFY_ENVIRONMENT.EXTERNAL_SOURCE_ENVIRONMENT & set(session._environment))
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
        historical = copy.deepcopy(session.snapshot_manifest)
        historical["components"][2]["logical_name"] = (
            "prototype/retired_proposal_owner.py")
        _remint_snapshot(historical)
        historical_raw = CI.canonical_bytes(historical)
        assert CAMPAIGN_PROPOSER.loads_snapshot_manifest(historical_raw) == historical
        for changed in (historical, _remint_snapshot(dict(
                copy.deepcopy(historical), components=historical["components"][:-1]))):
            _must_fail(lambda: CAMPAIGN_PROPOSER.validate_snapshot_manifest(
                changed, expected_components=CAMPAIGN_PROPOSER._SESSION_COMPONENT_FILES),
                CAMPAIGN_PROPOSER.CausalProposalCampaignRejected)
        for name in ("", ".", "../outside.py", "/absolute.py", "a//b.py", "a\\b.py"):
            changed = copy.deepcopy(historical)
            changed["components"][0]["logical_name"] = name
            _must_fail(lambda: CAMPAIGN_PROPOSER.validate_snapshot_manifest(
                _remint_snapshot(changed)), CAMPAIGN_PROPOSER.CausalProposalCampaignRejected)
        changed = copy.deepcopy(historical)
        changed["components"].append(copy.deepcopy(changed["components"][0]))
        _must_fail(lambda: CAMPAIGN_PROPOSER.validate_snapshot_manifest(
            _remint_snapshot(changed)), CAMPAIGN_PROPOSER.CausalProposalCampaignRejected)
        assert CI.canonical_bytes(historical) == historical_raw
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
