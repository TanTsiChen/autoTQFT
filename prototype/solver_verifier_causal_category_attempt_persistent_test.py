#!/usr/bin/env python3
"""Request-causal archive controls for the persistent direct F/R proposer."""

import io
import json
import os
import tempfile
import time

import canonical_identity as CI
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_causal_category_attempt_test as FIXTURE
import solver_verifier_causal_proposal_campaign as PROPOSER
import solver_verifier_contract as CONTRACT
import solver_verifier_local_verification_campaign as VERIFIER


class _ExitedProcess:
    def __init__(self, returncode):
        self.returncode = returncode

    def poll(self):
        return self.returncode


class _ProgressProcess:
    def __init__(self, lines):
        self.stdout = io.StringIO("".join(lines))

    def poll(self):
        return None


class _DelayedProgressStream:
    def __init__(self, delayed_lines):
        self._delayed_lines = list(delayed_lines)

    def readline(self):
        if not self._delayed_lines:
            return ""
        delay_seconds, line = self._delayed_lines.pop(0)
        time.sleep(delay_seconds)
        return line


class _DelayedCharacterStream:
    def __init__(self, characters):
        self._characters = list(characters)

    def read(self, _count):
        if not self._characters:
            return ""
        delay_seconds, character = self._characters.pop(0)
        time.sleep(delay_seconds)
        return character


class _DelayedCharacterProcess:
    def __init__(self, characters):
        self.stdout = _DelayedCharacterStream(characters)

    def poll(self):
        return None


class _DelayedProgressProcess:
    def __init__(self, delayed_lines):
        self.stdout = _DelayedProgressStream(delayed_lines)

    def poll(self):
        return None


class _ShortProgressWriter(io.BytesIO):
    def write(self, raw):
        return super().write(bytes(raw[:7]))


def _cheap_progress_controls():
    short_writer = _ShortProgressWriter()
    short_event = {
        "schema": PROPOSER.PROGRESS_SCHEMA,
        "scientific_authority": False,
        "message": "short-write control",
    }
    ATTEMPT._write_persistent_worker_progress_event(
        short_writer, short_event)
    assert short_writer.getvalue() == CI.canonical_bytes(short_event) + b"\n"

    events = []
    session = object.__new__(PROPOSER.CausalProposalCampaignSession)
    session._process = _ProgressProcess([
        "presolve: vars 335 -> 121\n",
        "presolve: singular degrevlex GB start\n",
        "AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT request-000003\n",
    ])
    session._session_id = (
        "causal-proposal-campaign-session-sha256-" + "3" * 64)
    session._request_ordinal = 3
    session._telemetry = {
        "worker_protocol_log_line_count": 0,
        "worker_progress_event_count": 0,
        "worker_progress_observer_failure_count": 0,
    }
    dispatched = session._progress_event(
        event_kind="REQUEST_DISPATCHED", request_id="request-000003",
        mode="fusion", event_ordinal=1, elapsed_nanoseconds=7,
        message=None)
    assert dispatched["phase"] == "producer_request"
    assert dispatched["state"] == "STARTED"
    assert dispatched["unit_count"] is None
    session._read_marker(
        "AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT request-000003",
        progress_observer=events.append,
        progress_context={
            "request_id": "request-000003",
            "mode": "fusion",
        },
        first_event_ordinal=2,
        started_nanoseconds=time.perf_counter_ns())
    assert [event["event_kind"] for event in events] == [
        "WORKER_PROGRESS", "WORKER_PROGRESS",
        "REQUEST_RESPONSE_RECEIVED"]
    assert [event["event_ordinal"] for event in events] == [2, 3, 4]
    assert events[0]["message"] == "presolve: vars 335 -> 121"
    assert events[1]["message"] == (
        "presolve: singular degrevlex GB start")
    assert events[2]["message"] is None
    assert all(event["schema"] == PROPOSER.PROGRESS_SCHEMA for event in events)
    assert all(event["lane"] == "category_persistent_proposer"
               for event in events)
    assert all(event["context"] == session._session_id for event in events)
    assert [event["phase"] for event in events] == [
        "producer_worker", "producer_worker", "producer_request"]
    assert [event["state"] for event in events] == [
        "OBSERVED", "OBSERVED", "RETURNED"]
    assert all(event["unit_kind"] == "proposal_request" for event in events)
    assert all(event["unit_id"] == "request-000003" for event in events)
    assert all(event["unit_ordinal"] == 3 for event in events)
    assert all(event["unit_count"] is None for event in events)
    assert all(event["request_ordinal"] == 3 for event in events)
    assert all(event["request_id"] == "request-000003" for event in events)
    assert all(event["mode"] == "fusion" for event in events)
    assert all(event["elapsed_nanoseconds"] >= 0 for event in events)
    assert all(
        event["request_identity_influence"] is False and
        event["proposal_result_identity_influence"] is False and
        event["scientific_authority"] is False and
        event["execution_authority"] is False and
        event["resume_authority"] is False and
        event["standalone_authority"] is False and
        event["coverage_authority"] is False and
        event["identity_authority"] is False
        for event in events)
    assert session._telemetry["worker_protocol_log_line_count"] == 2
    assert session._telemetry["worker_progress_event_count"] == 3
    assert session._telemetry[
        "worker_progress_observer_failure_count"] == 0

    # A native protocol line can remain open for hours.  Its control reader
    # must not retain or publish the complete multi-megabyte line: only exact
    # counters and a bounded tail survive, followed by the normal marker.
    long_events = []
    long_protocol = "s-" * (
        PROPOSER._MAX_WORKER_PROTOCOL_LINE_CHARACTERS // 2 + 97)
    long_session = object.__new__(PROPOSER.CausalProposalCampaignSession)
    long_session._process = _ProgressProcess([
        long_protocol + "\n",
        "AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT request-000010\n",
    ])
    long_session._session_id = (
        "causal-proposal-campaign-session-sha256-" + "a" * 64)
    long_session._request_ordinal = 10
    long_session._telemetry = {
        "worker_protocol_log_line_count": 0,
        "worker_progress_event_count": 0,
        "worker_progress_observer_failure_count": 0,
    }
    long_session._read_marker(
        "AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT request-000010",
        progress_observer=long_events.append,
        progress_context={
            "request_id": "request-000010",
            "mode": "fusion",
        },
        first_event_ordinal=1,
        started_nanoseconds=time.perf_counter_ns())
    assert [event["event_kind"] for event in long_events] == [
        "WORKER_NATIVE_PROTOCOL_PROGRESS", "REQUEST_RESPONSE_RECEIVED"]
    bounded = long_events[0]
    assert "overlong protocol line is now complete" in bounded["message"]
    assert len(bounded["message"]) < 2048
    assert bounded["singular_native_observation"][
        "protocol_character_total"] == len(long_protocol)
    assert bounded["singular_native_observation"][
        "new_standard_basis_elements_delta"] == len(long_protocol) // 2
    assert bounded["singular_native_observation"][
        "reductions_to_zero_delta"] == len(long_protocol) // 2
    assert long_session._telemetry["worker_protocol_log_line_count"] == 1

    # No observer means no operational heartbeat, but the pre-existing
    # telemetry still counts dispatch-external worker lines and the response.
    counted_session = object.__new__(PROPOSER.CausalProposalCampaignSession)
    counted_session._process = _ProgressProcess([
        "one worker line\n",
        "AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT request-000006\n",
    ])
    counted_session._session_id = (
        "causal-proposal-campaign-session-sha256-" + "6" * 64)
    counted_session._request_ordinal = 6
    counted_session._telemetry = {
        "worker_protocol_log_line_count": 0,
        "worker_progress_event_count": 0,
        "worker_progress_observer_failure_count": 0,
    }
    counted_session._read_marker(
        "AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT request-000006",
        progress_context={
            "request_id": "request-000006",
            "mode": "fusion",
        },
        started_nanoseconds=time.perf_counter_ns())
    assert counted_session._telemetry["worker_protocol_log_line_count"] == 1
    assert counted_session._telemetry["worker_progress_event_count"] == 2
    assert counted_session._telemetry[
        "worker_progress_observer_failure_count"] == 0

    failed_session = object.__new__(PROPOSER.CausalProposalCampaignSession)
    failed_session._process = _ProgressProcess([
        "one operational line\n",
        "AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT request-000004\n",
    ])
    failed_session._session_id = (
        "causal-proposal-campaign-session-sha256-" + "4" * 64)
    failed_session._request_ordinal = 4
    failed_session._telemetry = {
        "worker_protocol_log_line_count": 0,
        "worker_progress_event_count": 0,
        "worker_progress_observer_failure_count": 0,
    }

    def broken_observer(_event):
        raise OSError("focused progress sink failure")

    failed_session._read_marker(
        "AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT request-000004",
        progress_observer=broken_observer,
        progress_context={
            "request_id": "request-000004",
            "mode": "fusion",
        },
        started_nanoseconds=time.perf_counter_ns())
    assert failed_session._telemetry[
        "worker_progress_observer_failure_count"] == 1
    assert failed_session._telemetry["worker_progress_event_count"] == 2

    delayed_events = []
    delayed_session = object.__new__(PROPOSER.CausalProposalCampaignSession)
    delayed_session._process = _DelayedProgressProcess(
        [
            (0, "presolve: singular degrevlex GB start "
                "(strategy=std, vars=121, gens=5504)\n"),
            (0.03,
             "AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT request-000005\n"),
        ])
    delayed_session._session_id = (
        "causal-proposal-campaign-session-sha256-" + "5" * 64)
    delayed_session._request_ordinal = 5
    delayed_session._telemetry = {
        "worker_protocol_log_line_count": 0,
        "worker_progress_event_count": 0,
        "worker_progress_observer_failure_count": 0,
    }
    original_interval = PROPOSER._progress_silence_interval_ns
    PROPOSER._progress_silence_interval_ns = lambda _elapsed: 5_000_000
    try:
        delayed_session._read_marker(
            "AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT request-000005",
            progress_observer=delayed_events.append,
            progress_context={
                "request_id": "request-000005",
                "mode": "fusion",
            },
            started_nanoseconds=time.perf_counter_ns())
    finally:
        PROPOSER._progress_silence_interval_ns = original_interval
    assert delayed_events[-1]["event_kind"] == "REQUEST_RESPONSE_RECEIVED"
    pending = [
        event for event in delayed_events
        if event["event_kind"] == "WORKER_RESPONSE_PENDING"]
    assert pending
    assert all(event["phase"] == "producer_worker" for event in pending)
    assert all(event["state"] == "OBSERVED" for event in pending)
    assert all("response pending" in event["message"] for event in pending)
    assert all("last confirmed worker message: presolve: singular "
               "degrevlex GB start" in event["message"] for event in pending)
    assert all(event["scientific_authority"] is False for event in pending)
    assert all(event["execution_authority"] is False for event in pending)
    assert all(event["resume_authority"] is False for event in pending)
    assert all(event["standalone_authority"] is False for event in pending)

    # Native Singular protocol may advance through individual characters
    # without a newline.  The reader retains a bounded partial-line tail and
    # reports it only at the dynamically paced observation interval rather
    # than either hiding it behind readline() or emitting one event per byte.
    fragment_events = []
    marker = "AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT request-000008\n"
    stage_document = PROPOSER.SINGULAR_TELEMETRY.build_stage_event(
        stage="basis_start", iteration=2, selected=16, basis_size=10727,
        remaining=5487,
        details={
            "basis_engine": "mstd", "input_total": 5504,
            "resolved_count": 1,
            "duration_nanoseconds": 45_500_000_000})
    structured_stage = (
        PROPOSER.SINGULAR_TELEMETRY.STAGE_PREFIX +
        CI.canonical_json(stage_document) + "\n")
    human_stage = (
        "pentagon: exact GB basis_start iteration=2 selected=16 "
        "basis=10727 remaining=5487 input_total=5504 resolved_count=1 "
        "basis_engine=mstd\n")
    fragment_stream = [
        (0, character) for character in structured_stage + human_stage
    ] + [
        (0, character) for character in "[42:7]12(31)sss--.h"
    ] + [(0.02, character) for character in "\n" + marker]
    fragment_session = object.__new__(
        PROPOSER.CausalProposalCampaignSession)
    fragment_session._process = _DelayedCharacterProcess(fragment_stream)
    fragment_session._session_id = (
        "causal-proposal-campaign-session-sha256-" + "8" * 64)
    fragment_session._request_ordinal = 8
    fragment_session._telemetry = {
        "worker_protocol_log_line_count": 0,
        "worker_progress_event_count": 0,
        "worker_progress_observer_failure_count": 0,
    }
    PROPOSER._progress_silence_interval_ns = lambda _elapsed: 5_000_000
    try:
        fragment_session._read_marker(
            marker.rstrip("\n"),
            progress_observer=fragment_events.append,
            progress_context={
                "request_id": "request-000008",
                "mode": "fusion",
            },
            started_nanoseconds=time.perf_counter_ns())
    finally:
        PROPOSER._progress_silence_interval_ns = original_interval
    fragment_progress = [
        event for event in fragment_events
        if event["event_kind"] == "WORKER_NATIVE_PROTOCOL_PROGRESS"]
    assert fragment_progress
    assert any(
        "Singular native protocol advanced by" in event["message"] and
        "to 19 total" in event["message"] and
        "new_standard_basis_elements=3" in event["message"] and
        "reductions_to_zero=2" in event["message"] and
        "postponed_reductions=1" in event["message"] and
        "hilbert_criteria=1" in event["message"] and
        "latest leading-term degree=12" in event["message"] and
        "latest critical-pair queue=31" in event["message"] and
        "raw protocol tail: [42:7]12(31)sss--.h" in event["message"] and
        event["message"].index("internal events") <
        event["message"].index("raw protocol tail")
        for event in fragment_progress)
    assert all(event["state"] == "PROGRESS" for event in fragment_progress)
    native_event = next(
        event for event in fragment_progress if "to 19 total" in event["message"])
    native = native_event["singular_native_observation"]
    assert native["schema"] == (
        "singular-native-protocol-observation@v1-candidate")
    assert native["protocol_character_total"] == 19
    assert native["new_standard_basis_elements_delta"] == 3
    assert native["reductions_to_zero_delta"] == 2
    assert native["postponed_reductions_delta"] == 1
    assert native["hilbert_criteria_delta"] == 1
    assert native["latest_leading_term_degree"] == 12
    assert native["latest_critical_pair_queue"] == 31
    assert native["stage"]["iteration"] == 2
    assert native["stage"]["selected"] == 16
    assert native["stage"]["remaining"] == 5487
    assert native["stage"]["details"]["input_total"] == 5504
    assert native["stage"]["details"]["resolved_count"] == 1
    assert native["stage"]["details"]["duration_nanoseconds"] == \
        45_500_000_000
    assert all(native[field] is False for field in (
        "scientific_authority", "execution_authority", "resume_authority",
        "standalone_authority"))
    assert fragment_events[-1]["event_kind"] == "REQUEST_RESPONSE_RECEIVED"
    durable_progress = _ShortProgressWriter()
    for event in fragment_events:
        ATTEMPT._write_persistent_worker_progress_event(
            durable_progress, event)
    assert durable_progress.getvalue().count(b"\n") == len(fragment_events)

    # A finite float used to pass stage validation but fail only when the
    # attempt observer encoded exact JSON, silently disabling every later
    # progress event for that request.  Treat the legacy-shaped line as an
    # ordinary retained message and prove the following exact stage and marker
    # still cross the same reader -> canonical JSONL path.
    float_stage = dict(stage_document)
    float_stage["details"] = dict(float_stage["details"])
    float_stage["details"]["seconds"] = 12.085
    float_line = (
        PROPOSER.SINGULAR_TELEMETRY.STAGE_PREFIX +
        json.dumps(
            float_stage, allow_nan=False, ensure_ascii=False,
            sort_keys=True, separators=(",", ":")) + "\n")
    post_float_marker = (
        "AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT request-000011\n")
    post_float_session = object.__new__(
        PROPOSER.CausalProposalCampaignSession)
    post_float_session._process = _ProgressProcess([
        float_line, structured_stage, post_float_marker])
    post_float_session._session_id = (
        "causal-proposal-campaign-session-sha256-" + "b" * 64)
    post_float_session._request_ordinal = 11
    post_float_session._telemetry = {
        "worker_protocol_log_line_count": 0,
        "worker_progress_event_count": 0,
        "worker_progress_observer_failure_count": 0,
    }
    post_float_log = _ShortProgressWriter()

    def durable_observer(event):
        ATTEMPT._write_persistent_worker_progress_event(
            post_float_log, event)

    post_float_session._read_marker(
        post_float_marker.rstrip("\n"),
        progress_observer=durable_observer,
        progress_context={
            "request_id": "request-000011",
            "mode": "fusion",
        },
        started_nanoseconds=time.perf_counter_ns())
    post_float_rows = [
        CI.loads_exact_json(line.decode("utf-8"))
        for line in post_float_log.getvalue().splitlines()]
    assert [row["event_kind"] for row in post_float_rows] == [
        "WORKER_PROGRESS", "WORKER_PROGRESS", "REQUEST_RESPONSE_RECEIVED"]
    assert "singular_exact_gb_stage" not in post_float_rows[0]
    assert post_float_rows[1]["singular_exact_gb_stage"] == stage_document
    assert post_float_session._telemetry[
        "worker_progress_observer_failure_count"] == 0

    # Typed parsing is an optional view over the retained raw protocol.  A
    # broken typed-observation builder must neither poison the request nor
    # suppress the already available operational message/terminal marker.
    typed_failure_events = []
    typed_failure_marker = (
        "AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT request-000009\n")
    typed_failure_stream = [
        (0, character) for character in human_stage
    ] + [
        (0, character) for character in "[7:2]13(29)ss-.h"
    ] + [(0.02, character) for character in "\n" + typed_failure_marker]
    typed_failure_session = object.__new__(
        PROPOSER.CausalProposalCampaignSession)
    typed_failure_session._process = _DelayedCharacterProcess(
        typed_failure_stream)
    typed_failure_session._session_id = (
        "causal-proposal-campaign-session-sha256-" + "9" * 64)
    typed_failure_session._request_ordinal = 9
    typed_failure_session._telemetry = {
        "worker_protocol_log_line_count": 0,
        "worker_progress_event_count": 0,
        "worker_progress_observer_failure_count": 0,
    }
    original_builder = PROPOSER.SINGULAR_TELEMETRY.build_observation
    PROPOSER.SINGULAR_TELEMETRY.build_observation = \
        lambda **_fields: (_ for _ in ()).throw(
            ValueError("focused typed-observation failure"))
    PROPOSER._progress_silence_interval_ns = lambda _elapsed: 5_000_000
    try:
        typed_failure_session._read_marker(
            typed_failure_marker.rstrip("\n"),
            progress_observer=typed_failure_events.append,
            progress_context={
                "request_id": "request-000009",
                "mode": "fusion",
            },
            started_nanoseconds=time.perf_counter_ns())
    finally:
        PROPOSER._progress_silence_interval_ns = original_interval
        PROPOSER.SINGULAR_TELEMETRY.build_observation = original_builder
    raw_only_events = [
        event for event in typed_failure_events
        if event["event_kind"] == "WORKER_NATIVE_PROTOCOL_PROGRESS"]
    assert raw_only_events
    assert all("singular_native_observation" not in event
               for event in raw_only_events)
    assert typed_failure_events[-1]["event_kind"] == \
        "REQUEST_RESPONSE_RECEIVED"

    # The real cadence starts relatively close to an unexpectedly silent
    # request and widens for a demonstrated long-running opaque stage.
    assert PROPOSER._progress_silence_interval_ns(0) == 5 * 60 * 10**9
    assert PROPOSER._progress_silence_interval_ns(
        30 * 60 * 10**9) == 15 * 60 * 10**9
    assert PROPOSER._progress_silence_interval_ns(
        2 * 60 * 60 * 10**9) == 30 * 60 * 10**9

    delayed_failure = object.__new__(
        PROPOSER.CausalProposalCampaignSession)
    delayed_failure._process = _DelayedProgressProcess([
        (0.02, "AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT request-000007\n"),
    ])
    delayed_failure._session_id = (
        "causal-proposal-campaign-session-sha256-" + "7" * 64)
    delayed_failure._request_ordinal = 7
    delayed_failure._telemetry = {
        "worker_protocol_log_line_count": 0,
        "worker_progress_event_count": 0,
        "worker_progress_observer_failure_count": 0,
    }
    PROPOSER._progress_silence_interval_ns = lambda _elapsed: 5_000_000
    try:
        delayed_failure._read_marker(
            "AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT request-000007",
            progress_observer=broken_observer,
            progress_context={
                "request_id": "request-000007",
                "mode": "fusion",
            },
            started_nanoseconds=time.perf_counter_ns())
    finally:
        PROPOSER._progress_silence_interval_ns = original_interval
    assert delayed_failure._telemetry[
        "worker_progress_observer_failure_count"] == 1
    assert delayed_failure._telemetry["worker_progress_event_count"] == 2


def _captured_worker_exit(returncode, stderr_raw, request_ordinal):
    with tempfile.TemporaryDirectory() as temporary:
        session = object.__new__(PROPOSER.CausalProposalCampaignSession)
        session._process = _ExitedProcess(returncode)
        session._temporary = None
        session._closed = False
        session._poisoned = False
        session._request_ordinal = request_ordinal
        session._session_id = (
            "causal-proposal-campaign-session-sha256-" + "1" * 64)
        session._root = temporary
        session._stderr_path = os.path.join(temporary, "worker.stderr.log")
        session._telemetry = {"worker_poison_count": 0}
        with open(session._stderr_path, "wb") as handle:
            handle.write(stderr_raw)
        try:
            session._poison("focused pre-response worker exit")
        except PROPOSER.CausalProposalCampaignUnavailable as exc:
            assert session._poisoned
            assert session._process is None
            assert session._telemetry["worker_poison_count"] == 1
            return exc.worker_exit
    raise AssertionError("focused worker exit did not poison the session")


def _cheap_operational_exit_controls():
    exit_failure = _captured_worker_exit(7, b"focused exit stderr\n", 3)
    signal_failure = _captured_worker_exit(
        -9, b"focused signal stderr\n", 4)
    assert exit_failure["wait_status_kind"] == "EXIT_CODE"
    assert exit_failure["process_returncode"] == 7
    assert exit_failure["exit_code"] == 7
    assert exit_failure["signal_number"] is None
    assert signal_failure["wait_status_kind"] == "SIGNAL"
    assert signal_failure["process_returncode"] == -9
    assert signal_failure["exit_code"] is None
    assert signal_failure["signal_number"] == 9

    with tempfile.TemporaryDirectory() as temporary:
        session = object.__new__(PROPOSER.CausalProposalCampaignSession)
        session._process = _ExitedProcess(7)
        session._request_ordinal = 5
        session._session_id = (
            "causal-proposal-campaign-session-sha256-" + "2" * 64)
        session._stderr_path = os.path.join(temporary, "missing.stderr.log")
        assert session._worker_exit_observation() is None

    with tempfile.TemporaryDirectory() as temporary:
        documents = []
        for index, failure in enumerate((exit_failure, signal_failure), 2):
            attempt_id = ATTEMPT._INTENT_PREFIX + str(index) * 64
            attempt_directory = ATTEMPT._new_attempt_directory(
                temporary, attempt_id)
            intent = {
                "attempt_id": attempt_id,
                "body": {
                    "invocation_ordinal": failure["request_ordinal"],
                    "producer_session_binding": {
                        "artifact_id": failure["producer_session_id"],
                    },
                },
            }
            if index == 2:
                progress = ATTEMPT._open_persistent_worker_progress_log(
                    attempt_directory)
                assert progress is not None
                progress.write(CI.canonical_bytes({
                    "schema": PROPOSER.PROGRESS_SCHEMA,
                    "scientific_authority": False,
                    "message": "retained before worker exit",
                }) + b"\n")
                ATTEMPT._close_persistent_worker_progress_log(
                    progress, attempt_directory)
            document = ATTEMPT._publish_persistent_worker_exit_observation(
                intent, "focused-intent-manifest", failure,
                attempt_directory)
            assert ATTEMPT.load_persistent_worker_exit_observation(
                temporary, attempt_id) == document
            documents.append((attempt_id, document, failure))
            body = document["body"]
            assert body["stderr_artifact"]["byte_count"] == len(
                failure["stderr_raw"])
            assert body["request_identity_influence"] is False
            assert body["proposal_result_identity_influence"] is False
            assert body["batch_published"] is False
            assert body["terminal_published"] is False
            attempt_path = ATTEMPT._attempt_directory(temporary, attempt_id)
            assert not os.path.exists(os.path.join(attempt_path, "batch"))
            assert not os.path.exists(os.path.join(attempt_path, "terminal"))
            if index == 2:
                progress_path = os.path.join(
                    attempt_path, "operational", "producer-progress.jsonl")
                assert os.path.isfile(progress_path)
                with open(progress_path, "rb") as handle:
                    assert handle.read().endswith(b"\n")

        exit_body = documents[0][1]["body"]
        signal_body = documents[1][1]["body"]
        assert exit_body["wait_status_kind"] == "EXIT_CODE"
        assert exit_body["process_returncode"] == 7
        assert exit_body["exit_code"] == 7
        assert exit_body["signal_number"] is None
        assert signal_body["wait_status_kind"] == "SIGNAL"
        assert signal_body["process_returncode"] == -9
        assert signal_body["exit_code"] is None
        assert signal_body["signal_number"] == 9

        crossed = CI.loads_exact_json(CI.canonical_json(documents[1][1]))
        crossed["body"]["exit_code"] = 9
        try:
            ATTEMPT._validate_persistent_worker_exit_observation(
                crossed, signal_failure["stderr_raw"])
        except ATTEMPT.CausalCategoryAttemptRejected:
            pass
        else:
            raise AssertionError("signal observation accepted an exit code")

        attempt_id = documents[1][0]
        attempt_path = ATTEMPT._attempt_directory(temporary, attempt_id)
        with open(os.path.join(
                attempt_path, "operational", "worker.stderr.log"), "ab") as handle:
            handle.write(b"tamper")
        try:
            ATTEMPT.load_persistent_worker_exit_observation(
                temporary, attempt_id)
        except ATTEMPT.CausalCategoryAttemptRejected:
            pass
        else:
            raise AssertionError(
                "persistent worker stderr tamper reopened successfully")


def _layout(base, attempt_id):
    path = ATTEMPT._attempt_directory(base, attempt_id)
    return tuple(
        len(FIXTURE.root_files(os.path.join(path, name)))
        for name in ("intent", "batch", "terminal"))


def main():
    _cheap_progress_controls()
    _cheap_operational_exit_controls()
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        print(
            "solver_verifier_causal_category_attempt_persistent_test: "
            "runtime unavailable; no scientific verdict")
        return

    n_document = FIXTURE.rank_one_n("persistent-causal-attempt")
    n_raw = CI.canonical_bytes(n_document)
    n_reference = CONTRACT.artifact_reference(
        "persistent-causal-attempt-rank-one-n",
        "complete-exact-n-presentation@v1", n_raw)

    original_intent = ATTEMPT._publish_intent
    original_archive = (
        ATTEMPT.BATCH_ARCHIVE.NormalReturnBatchArchiveSession.archive_bridge)
    original_terminal = ATTEMPT._publish_terminal
    original_execute = PROPOSER.CausalProposalCampaignSession.execute
    original_open = ATTEMPT._open_completed_attempt_state
    order = []
    completed_opens = []

    def traced_intent(*arguments, **keywords):
        result = original_intent(*arguments, **keywords)
        order.append("intent")
        return result

    def traced_execute(
            self, mode, raw, *, dispatch_observer=None,
            progress_observer=None):
        def observed():
            assert order and order[-1] == "intent"
            dispatch_observer()
            order.append("dispatch-" + mode)

        return original_execute(
            self, mode, raw, dispatch_observer=observed,
            progress_observer=progress_observer)

    def traced_archive(self, *arguments, **keywords):
        result = original_archive(self, *arguments, **keywords)
        order.append("batch")
        return result

    def traced_terminal(*arguments, **keywords):
        result = original_terminal(*arguments, **keywords)
        order.append("terminal")
        return result

    def traced_open(*arguments, **keywords):
        completed_opens.append(arguments[1:])
        return original_open(*arguments, **keywords)

    with tempfile.TemporaryDirectory() as temporary:
        ATTEMPT._publish_intent = traced_intent
        ATTEMPT.BATCH_ARCHIVE.NormalReturnBatchArchiveSession.archive_bridge = (
            traced_archive)
        ATTEMPT._publish_terminal = traced_terminal
        ATTEMPT._open_completed_attempt_state = traced_open
        PROPOSER.CausalProposalCampaignSession.execute = traced_execute
        proposer = None
        try:
            proposer = PROPOSER.CausalProposalCampaignSession(
                session_nonce="persistent-causal-rank-one")
            fusion = ATTEMPT.supervise_scalar_fusion(
                n_reference, n_raw, base_directory=temporary,
                attempt_nonce="persistent-fusion-0001", invocation_ordinal=1,
                proposal_session=proposer,
                source_mode="synthetic_regression")
            assert order == ["intent", "dispatch-fusion", "batch", "terminal"]
            assert _layout(temporary, fusion.attempt_id) == (1, 1, 1)
            fusion_terminal = fusion.terminal["body"]
            assert fusion_terminal["invocation_topology_profile"] == (
                "persistent-worker-request@v1")
            assert fusion_terminal["process_boundary_outcome"] == (
                "PROCESS_REMAINS_SESSION_SCOPED")
            assert fusion_terminal["request_dispatch_observed_after_intent"]
            assert fusion_terminal["request_normal_return_observed"]
            assert fusion_terminal["producer_launch_observed"] is False
            assert fusion_terminal["producer_zero_exit_observed"] is False
            assert fusion_terminal[
                "producer_normal_return_causally_observed"] is False
            assert fusion_terminal[
                "persistent_worker_alive_after_response_observed"] is True
            assert fusion._initial_state["intent"]["body"][
                "selected_component_bytes_bound"] is False
            assert proposer.worker_alive

            order.clear()
            with VERIFIER.LocalVerificationCampaignSession() as verifier:
                parents = fusion.verify_many(verifier_session=verifier)
                assert len(parents) == 1
                parent = parents[0]
                assert parent.receipt["body"]["outcome"] == "PROVED"
                braided = ATTEMPT.supervise_scalar_braiding(
                    parent, base_directory=temporary,
                    attempt_nonce="persistent-braiding-0002",
                    invocation_ordinal=2, proposal_session=proposer,
                    source_mode="synthetic_regression")
                assert order == [
                    "intent", "dispatch-braiding", "batch", "terminal"]
                children = braided.verify_many(
                    parent_verification=parent, verifier_session=verifier)
                assert len(children) == 1
                assert children[0].receipt["body"]["outcome"] == "PROVED"
            assert proposer.telemetry["worker_process_started_count"] == 1
            assert proposer.telemetry["request_count"] == 2
            assert proposer.next_request_ordinal == 3
            # Each completed attempt is freshly loaded once when its terminal
            # becomes visible. The first verifier consumes that exact loaded
            # capability; the two additional opens are the independent F-parent
            # freshness checks at R proposal and R verification handoffs.
            assert len(completed_opens) == 4, completed_opens
        finally:
            ATTEMPT._publish_intent = original_intent
            ATTEMPT.BATCH_ARCHIVE.NormalReturnBatchArchiveSession.archive_bridge = (
                original_archive)
            ATTEMPT._publish_terminal = original_terminal
            ATTEMPT._open_completed_attempt_state = original_open
            PROPOSER.CausalProposalCampaignSession.execute = original_execute
            if proposer is not None:
                proposer.close()

    # A worker loss after durable dispatch intent but before a valid response
    # may leave that intent only.  It must not mint an empty batch, terminal,
    # or scientific negative result.
    with tempfile.TemporaryDirectory() as temporary:
        proposer = PROPOSER.CausalProposalCampaignSession(
            session_nonce="persistent-causal-failure")
        dispatched = []

        def die_after_intent(
                self, _mode, _raw, *, dispatch_observer=None,
                progress_observer=None):
            del progress_observer
            # Mirror the production execute boundary: the session allocates
            # its request ordinal before durable dispatch is observed.
            self._request_ordinal += 1
            dispatch_observer()
            dispatched.append(True)
            self._process.kill()
            self._process.wait()
            self._poison("focused worker loss after durable intent")

        PROPOSER.CausalProposalCampaignSession.execute = die_after_intent
        try:
            try:
                ATTEMPT.supervise_scalar_fusion(
                    n_reference, n_raw, base_directory=temporary,
                    attempt_nonce="persistent-failure-0001",
                    invocation_ordinal=1, proposal_session=proposer,
                    source_mode="synthetic_regression")
            except ATTEMPT.CausalCategoryAttemptNonterminal as exc:
                assert dispatched == [True]
                assert _layout(temporary, exc.attempt_id) == (1, 0, 0)
                operational = (
                    ATTEMPT.load_persistent_worker_exit_observation(
                        temporary, exc.attempt_id))
                assert operational["body"]["wait_status_kind"] == "SIGNAL"
                assert operational["body"]["signal_number"] == 9
                assert operational["body"]["batch_published"] is False
                assert operational["body"]["terminal_published"] is False
            else:
                raise AssertionError(
                    "persistent worker loss acquired a terminal attempt")
        finally:
            PROPOSER.CausalProposalCampaignSession.execute = original_execute
            proposer.close()

    print(
        "solver_verifier_causal_category_attempt_persistent_test: one "
        "persistent proposer served request-causal F/R attempts; each exact "
        "intent preceded its dispatch and complete batch archive, terminals "
        "did not invent worker exit, dependent verification remained archive "
        "bound, and worker loss left a nonterminal intent plus an operational "
        "returncode-or-signal and exact stderr reference")


if __name__ == "__main__":
    main()
