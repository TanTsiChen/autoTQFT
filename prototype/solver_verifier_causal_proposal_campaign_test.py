"""Exact one-shot/persistent differential for the untrusted F/R proposer."""

import copy
import os
from pathlib import Path
import subprocess
import tempfile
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


def _native_stdio_controls(n_raw, parent_raw, fusion, braiding, environment):
    """Exercise real native buffers through the actual driver, not fake pipes."""
    instrumented = r'''
include(popfirst!(ARGS))
function propose(mode::String, input_path::String, output_directory::Nothing)
    name = basename(input_path)
    if name == "failure"
        ccall(:printf, Cint, (Cstring,), "NATIVE_FAILURE_TAIL")
        error("deliberate native diagnostic failure")
    end
    result = invoke(propose, Tuple{Any,Any,Any}, mode, input_path, output_directory)
    if name == "short"
        S = Solve.Singular
        ring, (x, y, z) = S.polynomial_ring(S.QQ, ["x", "y", "z"]; ordering=:degrevlex)
        ideal = S.Ideal(ring, [x*y-z, x^2-y, y^2-x])
        plain = S.with_prot(() -> S.std(ideal), false)
        Solve.C4_NATIVE_PROTOCOL_ENABLED[] = true
        observed = Solve._c4_observed_std(ideal, (_...) -> nothing)
        @assert [plain[i] for i in 1:S.ngens(plain)] ==
                [observed[i] for i in 1:S.ngens(observed)]
    end
    payload = (name == "long" ? repeat("x", 2^21) : "") * "NATIVE_REQUEST_TAIL"
    ccall(:printf, Cint, (Cstring,), payload)
    result
end
main()
Base.Libc.flush_cstdio()
'''
    command = ADAPTER._category_driver_command(
        environment, "-e", instrumented, ADAPTER._CATEGORY_DRIVER)
    with tempfile.TemporaryDirectory(prefix="proposal-native-stdio-") as temporary:
        root = Path(temporary).resolve()
        for name, raw in (("short", n_raw), ("long", parent_raw), ("failure", n_raw)):
            (root / name).write_bytes(raw)

        def request(identity, mode=None, name=None):
            return CI.canonical_bytes({
                "schema": CAMPAIGN_PROPOSER.COMMAND_SCHEMA,
                "command": "close" if name is None else "propose",
                "request_id": identity, "mode": mode,
                "input_path": None if name is None else str(root / name),
                "output_path": None if name is None else str(root / (identity + ".json")),
            }) + b"\n"

        def run(arguments, commands=b""):
            # Use a blocking native sink for the deliberately oversized printf.
            # A libuv nonblocking pipe can short-write that diagnostic burst;
            # the persistent-reader suite separately covers chunked consumption.
            with tempfile.TemporaryFile() as diagnostics:
                result = subprocess.run(command + arguments, input=commands, env=environment,
                                        stdout=subprocess.PIPE, stderr=diagnostics,
                                        timeout=180, check=False)
                diagnostics.seek(0)
                result.stderr = diagnostics.read()
                return result

        completed = run(["--session", str(root)],
                        request("first", "fusion", "short") +
                        request("second", "braiding", "long") + request("done"))
        assert completed.returncode == 0, completed.stderr[-4000:]
        assert completed.stdout == (
            b"AUTOTQFT_PROPOSAL_CAMPAIGN_READY direct-fr\n"
            b"AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT first\n"
            b"AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT second\n"
            b"AUTOTQFT_PROPOSAL_CAMPAIGN_CLOSED done\n"), completed.stdout[-4000:]
        assert completed.stderr.count(b"NATIVE_REQUEST_TAIL") == 2, completed.stderr[-4000:]
        assert b"x" * (2**21) + b"NATIVE_REQUEST_TAIL" in completed.stderr
        assert (root / "first.json").read_bytes() == CI.canonical_bytes(fusion)
        assert (root / "second.json").read_bytes() == CI.canonical_bytes(braiding)

        failed = run(["--session", str(root)],
                     request("preserved", "fusion", "short") +
                     request("failed", "fusion", "failure") + request("unreached"))
        assert failed.returncode != 0
        assert failed.stdout == (
            b"AUTOTQFT_PROPOSAL_CAMPAIGN_READY direct-fr\n"
            b"AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT preserved\n")
        assert b"NATIVE_FAILURE_TAIL" in failed.stderr
        assert (root / "preserved.json").read_bytes() == CI.canonical_bytes(fusion)
        assert not (root / "failed.json").exists()

        failed_once = run(["fusion", str(root / "failure")])
        assert failed_once.returncode == 0
        result = CI.loads_exact_json(failed_once.stdout.decode("utf-8"))
        assert result["execution_outcome"] == "IMPLEMENTATION_FAILURE"
        assert result["complete_presentations"] == []
        assert b"NATIVE_FAILURE_TAIL" in failed_once.stderr
        assert failed_once.stdout == CI.canonical_bytes(result)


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
    _native_stdio_controls(n_raw, parent_raw, one_shot_f, one_shot_r, scientific_environment)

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
