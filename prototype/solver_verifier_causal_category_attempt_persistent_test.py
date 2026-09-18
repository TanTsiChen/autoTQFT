#!/usr/bin/env python3
"""Request-causal archive controls for the persistent direct F/R proposer."""

import io
from contextlib import contextmanager, nullcontext
import json
import os
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch

from autotqft.evidence import exact_json as CI
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_causal_category_attempt_test as FIXTURE
from autotqft.completion import scalar as PROPOSER
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import local_batch as VERIFIER


class _ExitedProcess:
    def __init__(self, returncode):
        self.returncode = returncode

    def poll(self):
        return self.returncode


class _ShortProgressWriter(io.BytesIO):
    def write(self, raw):
        return super().write(bytes(raw[:7]))


_MARKER = "AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT request-000003"


@contextmanager
def _progress_worker(chunks, control=_MARKER + "\n", returncode=0):
    """Real independent descriptors, including native writes without newline."""
    script = (
        "import json,sys,time\n"
        "chunks,control,status=json.loads(sys.argv[1])\n"
        "for delay,chunk in chunks:\n"
        " time.sleep(delay); sys.stderr.write(chunk); sys.stderr.flush()\n"
        "sys.stdout.write(control); sys.stdout.flush()\n"
        "sys.exit(status)\n")
    with tempfile.TemporaryDirectory() as root:
        path = os.path.join(root, "worker.stderr.log")
        # Keep large native payloads out of argv (and its OS size limit).
        input_path = os.path.join(root, "stream.json")
        with open(input_path, "w") as handle:
            json.dump([chunks, control, returncode], handle)
        script = script.replace(
            "json.loads(sys.argv[1])", "json.load(open(sys.argv[1]))")
        with open(path, "xb") as stderr:
            process = subprocess.Popen(
                [sys.executable, "-c", script, input_path],
                stdout=subprocess.PIPE, stderr=stderr, text=True)
        session = object.__new__(PROPOSER.CausalProposalCampaignSession)
        session._process = process
        session._stderr_path = path
        session._stderr_reader = open(path, encoding="utf-8")
        session._session_id = (
            "causal-proposal-campaign-session-sha256-" + "3" * 64)
        session._request_ordinal = 3
        session._telemetry = {
            "worker_protocol_log_line_count": 0,
            "worker_progress_event_count": 0,
            "worker_progress_observer_failure_count": 0}
        try:
            yield session
        finally:
            if process.poll() is None:
                process.kill()
            process.wait()
            process.stdout.close()
            if session._stderr_reader is not None:
                session._stderr_reader.close()


def _read_progress(session, observer=None):
    session._read_marker(
        _MARKER, progress_observer=observer,
        progress_context={"request_id": "request-000003", "mode": "fusion"},
        first_event_ordinal=2, started_nanoseconds=time.perf_counter_ns())


def _cheap_progress_controls():
    short_writer = _ShortProgressWriter()
    short_event = {
        "schema": PROPOSER.PROGRESS_SCHEMA,
        "scientific_authority": False, "message": "short-write control"}
    ATTEMPT._write_persistent_worker_progress_event(short_writer, short_event)
    assert short_writer.getvalue() == CI.canonical_bytes(short_event) + b"\n"

    lines = "presolve: vars 335 -> 121\npresolve: singular degrevlex GB start\n"
    events = []
    with _progress_worker([(0, lines)]) as session:
        dispatched = session._progress_event(
            event_kind="REQUEST_DISPATCHED", request_id="request-000003",
            mode="fusion", event_ordinal=1, elapsed_nanoseconds=7,
            message=None)
        assert (dispatched["phase"], dispatched["state"]) == (
            "producer_request", "STARTED")
        _read_progress(session, events.append)
        assert session._telemetry == {
            "worker_protocol_log_line_count": 2,
            "worker_progress_event_count": 3,
            "worker_progress_observer_failure_count": 0}
        session_id = session._session_id
    assert [event["event_kind"] for event in events] == [
        "WORKER_PROGRESS", "WORKER_PROGRESS", "REQUEST_RESPONSE_RECEIVED"]
    assert [event["event_ordinal"] for event in events] == [2, 3, 4]
    assert [event["message"] for event in events] == lines.splitlines() + [None]
    for index, event in enumerate(events):
        assert event["schema"] == PROPOSER.PROGRESS_SCHEMA
        assert event["lane"] == "category_persistent_proposer"
        assert event["context"] == session_id
        assert event["phase"] == (
            "producer_request" if index == 2 else "producer_worker")
        assert event["state"] == ("RETURNED" if index == 2 else "OBSERVED")
        assert event["unit_kind"] == "proposal_request"
        assert event["unit_id"] == event["request_id"] == "request-000003"
        assert event["unit_ordinal"] == event["request_ordinal"] == 3
        assert event["unit_count"] is None and event["mode"] == "fusion"
        assert event["elapsed_nanoseconds"] >= 0
        assert all(event[field] is False for field in (
            "request_identity_influence", "proposal_result_identity_influence",
            "scientific_authority", "execution_authority", "resume_authority",
            "standalone_authority", "coverage_authority", "identity_authority"))

    def broken_observer(_event):
        raise OSError("focused progress sink failure")

    # Same reader with no observer, failed observer, and closed display file.
    for observer in (None, broken_observer):
        with _progress_worker([(0, lines)]) as session:
            _read_progress(session, observer)
            assert session._telemetry["worker_progress_event_count"] == 3
            assert session._telemetry[
                "worker_progress_observer_failure_count"] == int(
                    observer is not None)
    with _progress_worker([(0, lines)]) as session:
        session._stderr_reader.close()
        _read_progress(session)
        assert session._telemetry["worker_progress_event_count"] == 1

    # Native markers are only data. Multi-megabyte unterminated native output
    # cannot eat the independent response, with or without a display observer.
    long_protocol = "s-" * (1024 * 1024 + 97)
    for suffix in ("", "\n"):
        events = []
        with _progress_worker([
                (0, _MARKER + "\n"), (0, long_protocol + suffix)]) as session:
            _read_progress(session, events.append)
        assert events[0]["event_kind"] == "WORKER_PROGRESS"
        assert events[0]["message"] == _MARKER
        assert events[-1]["event_kind"] == "REQUEST_RESPONSE_RECEIVED"
        native = [event for event in events if
                  event["event_kind"] == "WORKER_NATIVE_PROTOCOL_PROGRESS"]
        assert native and all(len(event["message"]) < 2048 for event in native)
        assert native[-1]["singular_native_observation"][
            "protocol_character_total"] == len(long_protocol)
        for key in ("new_standard_basis_elements_delta",
                    "reductions_to_zero_delta"):
            assert sum(event["singular_native_observation"][key]
                       for event in native) == len(long_protocol) // 2
    with _progress_worker([(0, long_protocol)]) as session:
        _read_progress(session)

    for control in ("", _MARKER, "wrong\n", "s" * 2048 + _MARKER + "\n"):
        with _progress_worker([(0, _MARKER + "\n")], control) as session:
            try:
                _read_progress(session)
            except PROPOSER.CausalProposalCampaignUnavailable:
                pass
            else:
                raise AssertionError("native or malformed control was accepted")
    with _progress_worker([(0, "native diagnostic")], "", 7) as session:
        try:
            _read_progress(session)
        except PROPOSER.CausalProposalCampaignUnavailable:
            process_exit = session._worker_exit_observation()
            assert process_exit["exit_code"] == 7
            assert process_exit["stderr_raw"] == b"native diagnostic"
        else:
            raise AssertionError("worker exit was accepted as a response")

    stage = PROPOSER.SINGULAR_TELEMETRY.build_stage_event(
        stage="basis_start", iteration=2, selected=16, basis_size=10727,
        remaining=5487, details={
            "basis_engine": "mstd", "input_total": 5504, "resolved_count": 1,
            "duration_nanoseconds": 45_500_000_000})
    structured = PROPOSER.SINGULAR_TELEMETRY.STAGE_PREFIX + CI.canonical_json(stage)
    human = "pentagon: exact GB basis_start iteration=2 selected=16"
    original_interval = PROPOSER._progress_silence_interval_ns
    PROPOSER._progress_silence_interval_ns = lambda _elapsed: 5_000_000
    try:
        events = []
        with _progress_worker([
                (0, structured + "\n" + human + "\n"),
                (0.04, "[42:7]12(31)sss--.h"), (0.05, "")]) as session:
            _read_progress(session, events.append)
        assert events[-1]["event_kind"] == "REQUEST_RESPONSE_RECEIVED"
        assert any(event["event_kind"] == "WORKER_RESPONSE_PENDING"
                   and "last confirmed worker message: " + human in event["message"]
                   for event in events)
        native = next(event["singular_native_observation"] for event in events
                      if event["event_kind"] == "WORKER_NATIVE_PROTOCOL_PROGRESS")
        assert native["protocol_character_total"] == 19
        assert native["new_standard_basis_elements_delta"] == 3
        assert native["reductions_to_zero_delta"] == 2
        assert native["postponed_reductions_delta"] == 1
        assert native["hilbert_criteria_delta"] == 1
        assert native["latest_leading_term_degree"] == 12
        assert native["latest_critical_pair_queue"] == 31
        assert native["stage"]["details"] == stage["details"]
        assert native["stage"]["iteration"] == 2
        assert all(native[field] is False for field in (
            "scientific_authority", "execution_authority", "resume_authority",
            "standalone_authority"))
        durable = _ShortProgressWriter()
        for event in events:
            ATTEMPT._write_persistent_worker_progress_event(durable, event)
        assert durable.getvalue().count(b"\n") == len(events)
        with _progress_worker([(0.04, "")]) as session:
            _read_progress(session, broken_observer)
            assert session._telemetry[
                "worker_progress_observer_failure_count"] == 1

        for component in ("build_observation", "scan_native_tail"):
            events = []
            with patch.object(PROPOSER.SINGULAR_TELEMETRY, component,
                              side_effect=ValueError("focused optional-display failure")), \
                    _progress_worker([(0, "ss-.h"), (0.04, "")]) as session:
                _read_progress(session, events.append)
            native = [event for event in events if
                      event["event_kind"] == "WORKER_NATIVE_PROTOCOL_PROGRESS"]
            assert native and all("singular_native_observation" not in event
                                  for event in native)
            assert all("raw protocol tail: ss-.h" in event["message"] for event in native)
            assert events[-1]["event_kind"] == "REQUEST_RESPONSE_RECEIVED"
    finally:
        PROPOSER._progress_silence_interval_ns = original_interval

    float_stage = dict(stage, details=dict(stage["details"], seconds=12.085))
    malformed = (PROPOSER.SINGULAR_TELEMETRY.STAGE_PREFIX +
                 json.dumps(float_stage))
    durable = _ShortProgressWriter()
    with _progress_worker([(0, malformed + "\n" + structured + "\n")]) as session:
        _read_progress(session, lambda event:
                       ATTEMPT._write_persistent_worker_progress_event(durable, event))
        assert session._telemetry["worker_progress_observer_failure_count"] == 0
    rows = [CI.loads_exact_json(line.decode())
            for line in durable.getvalue().splitlines()]
    assert [row["event_kind"] for row in rows] == [
        "WORKER_PROGRESS", "WORKER_PROGRESS", "REQUEST_RESPONSE_RECEIVED"]
    assert "singular_exact_gb_stage" not in rows[0]
    assert rows[1]["singular_exact_gb_stage"] == stage
    assert PROPOSER._progress_silence_interval_ns(0) == 5 * 60 * 10**9
    assert PROPOSER._progress_silence_interval_ns(
        30 * 60 * 10**9) == 15 * 60 * 10**9
    assert PROPOSER._progress_silence_interval_ns(
        2 * 60 * 60 * 10**9) == 30 * 60 * 10**9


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
    # An available zero exit without a valid protocol response is still a
    # process observation, never an accepted empty solver result.
    failures = [_captured_worker_exit(code, b"raw stderr\x00\xff\n", i)
                for i, code in enumerate((0, 7, -9), 1)]
    for failure, code in zip(failures, (0, 7, -9)):
        assert failure["process_returncode"] == code
        assert failure["wait_status_kind"] == ("SIGNAL" if code < 0 else "EXIT_CODE")
        assert failure["exit_code"] == (None if code < 0 else code)
        assert failure["signal_number"] == (-code if code < 0 else None)

    with tempfile.TemporaryDirectory() as temporary:
        session = object.__new__(PROPOSER.CausalProposalCampaignSession)
        session._process = _ExitedProcess(7)
        session._request_ordinal = 5
        session._session_id = "causal-proposal-campaign-session-sha256-" + "2" * 64
        session._stderr_path = os.path.join(temporary, "missing.stderr.log")
        assert session._worker_exit_observation() is None

        for index, failure in enumerate(failures, 1):
            attempt_id = ATTEMPT._INTENT_PREFIX + str(index) * 64
            directory = ATTEMPT._new_attempt_directory(temporary, attempt_id)
            intent = {"attempt_id": attempt_id}
            progress = ATTEMPT._open_persistent_worker_progress_log(directory)
            assert progress is not None
            progress.write(b'{"message":"retained before worker exit"}\n')
            ATTEMPT._close_persistent_worker_progress_log(progress, directory)
            with patch.object(ATTEMPT, "_sha256", side_effect=AssertionError("diagnostic hashing")):
                document = ATTEMPT._record_persistent_worker_exit(
                    intent, "focused-intent-manifest", failure, directory)
            operational = os.path.join(directory, "operational")
            with open(os.path.join(operational, "worker-exit.json")) as handle:
                assert json.load(handle) == document
            with open(os.path.join(operational, "worker.stderr.log"), "rb") as handle:
                assert handle.read() == failure["stderr_raw"]
            assert document == dict(
                attempt_id=attempt_id, intent_archive_manifest_id="focused-intent-manifest",
                **{k: v for k, v in failure.items() if k != "stderr_raw"},
                stderr_log="worker.stderr.log",
                scope="operational worker-exit diagnostic; not a scientific result or a resume input")
            assert not os.path.exists(os.path.join(directory, "batch"))
            assert not os.path.exists(os.path.join(directory, "terminal"))
            with open(os.path.join(operational, "producer-progress.jsonl"), "rb") as handle:
                assert handle.read() == b'{"message":"retained before worker exit"}\n'
            try:
                ATTEMPT._record_persistent_worker_exit(
                    intent, "different-manifest", dict(failure, stderr_raw=b"replacement"), directory)
            except FileExistsError:
                pass
            else:
                raise AssertionError("exit logging overwrote existing diagnostics")
            with open(os.path.join(operational, "worker.stderr.log"), "rb") as handle:
                assert handle.read() == failure["stderr_raw"]
            with open(os.path.join(operational, "worker-exit.json")) as handle:
                assert json.load(handle) == document

        other = os.path.join(temporary, "other")
        os.mkdir(other)
        directory = ATTEMPT._new_attempt_directory(temporary, ATTEMPT._INTENT_PREFIX + "4" * 64)
        os.symlink(other, os.path.join(directory, "operational"))
        try:
            ATTEMPT._record_persistent_worker_exit(intent, "manifest", failures[0], directory)
        except OSError:
            pass
        else:
            raise AssertionError("exit logging followed an operational directory symlink")
        assert os.listdir(other) == []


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
    n_reference = REFERENCE.build(
        "persistent-causal-attempt-rank-one-n",
        "complete-exact-n-presentation@v1", n_raw)

    original_intent = ATTEMPT._publish_intent
    original_archive = (
        ATTEMPT.BATCH_ARCHIVE.archive_batch)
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

    def traced_archive(*arguments, **keywords):
        result = original_archive(*arguments, **keywords)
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
        ATTEMPT.BATCH_ARCHIVE.archive_batch = (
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
            assert fusion.reopen_intent()["body"][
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
            # Two terminal loads, one explicit intent read, two verifications,
            # and two independent F-parent handoffs each reopen all roots.
            assert len(completed_opens) == 7, completed_opens
        finally:
            ATTEMPT._publish_intent = original_intent
            ATTEMPT.BATCH_ARCHIVE.archive_batch = (
                original_archive)
            ATTEMPT._publish_terminal = original_terminal
            ATTEMPT._open_completed_attempt_state = original_open
            PROPOSER.CausalProposalCampaignSession.execute = original_execute
            if proposer is not None:
                proposer.close()

    # Native worker loss stays nonterminal with working or failed diagnostics;
    # failure to write logs must not replace the actual worker-exit exception.
    for broken_log in (False, True):
        logging = (patch.object(ATTEMPT, "_record_persistent_worker_exit",
                                side_effect=OSError("focused unavailable log"))
                   if broken_log else nullcontext())
        with tempfile.TemporaryDirectory() as temporary, logging:
            proposer = PROPOSER.CausalProposalCampaignSession(
                session_nonce="persistent-causal-failure")
            dispatched = []

            def die_after_intent(
                    self, _mode, _raw, *, dispatch_observer=None,
                    progress_observer=None):
                del progress_observer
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
                    assert exc.scientific_verdict is None
                    assert isinstance(exc.__cause__, PROPOSER.CausalProposalCampaignUnavailable)
                    assert exc.__cause__.worker_exit["signal_number"] == 9
                    directory = ATTEMPT._attempt_directory(temporary, exc.attempt_id)
                    exit_log = os.path.join(directory, "operational", "worker-exit.json")
                    if broken_log:
                        assert exc.__notes__ == [
                            "Operational worker-exit logs could not be written completely."]
                        assert not os.path.exists(exit_log)
                    else:
                        with open(exit_log) as handle:
                            operational = json.load(handle)
                        assert operational["wait_status_kind"] == "SIGNAL"
                        assert operational["signal_number"] == 9
                        with open(os.path.join(directory, "operational", "worker.stderr.log"), "rb") as handle:
                            assert handle.read() == exc.__cause__.worker_exit["stderr_raw"]
                else:
                    raise AssertionError("persistent worker loss acquired a terminal attempt")
            finally:
                PROPOSER.CausalProposalCampaignSession.execute = original_execute
                proposer.close()

    print(
        "solver_verifier_causal_category_attempt_persistent_test: one "
        "persistent proposer served request-causal F/R attempts; each exact "
        "intent preceded its dispatch and complete batch archive, terminals "
        "did not invent worker exit, dependent verification remained archive "
        "bound, and worker loss left a nonterminal intent plus an operational "
        "returncode-or-signal and raw stderr, even when logging was unavailable")


if __name__ == "__main__":
    main()
