#!/usr/bin/env python3
"""Cheap parser, partial-tail, authority, and CLI controls."""

from __future__ import annotations

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
from unittest.mock import patch

import watch_operational_progress as WATCH


def _raw(**changes) -> bytes:
    event = {
        "schema": WATCH.SCHEMA,
        "lane": "focused_lane",
        "context": "BUILD",
        "phase": "CANONICAL_VALIDATOR",
        "unit_kind": "KAC_RECORD",
        "unit_id": "A1_1",
        "unit_ordinal": 1,
        "unit_count": 11,
        "state": "STARTED",
        "elapsed_nanoseconds": 1_000_000_000,
        "scientific_authority": False,
        "execution_authority": False,
        "resume_authority": False,
        "standalone_authority": False,
    }
    event.update(changes)
    return json.dumps(
        event, ensure_ascii=False, sort_keys=True,
        separators=(",", ":")).encode("utf-8")


def _reject(raw: bytes) -> None:
    try:
        WATCH.parse_event(raw)
    except WATCH.OperationalProgressRejected:
        return
    raise AssertionError("progress reader accepted a malformed event")


def check_emitter_receiving() -> None:
    from autotqft.search.execution import emit_progress

    messages = (
        ("ASCII operation", "ASCII operation"),
        ("caf\u00e9", "caf\u00e9"),
        ("operation e\u0301", "operation e\u0301"),
        ("\U0001f600", "\U0001f600"),
        ("high \ud800 low \udcff", r"high \ud800 low \udcff"),
        ('line\n\x1b[2J "quoted"', r'line\x0a\x1b[2J "quoted"'),
    )
    stream = io.StringIO()
    expected = []
    with contextlib.redirect_stderr(stream):
        for message, display in messages:
            for state in ("STARTED", "RETURNED", "FAILED"):
                emit_progress("TEST", state, message)
                expected.append((message, display, state))
    raw = stream.getvalue().encode("utf-8")
    lines = raw.splitlines(keepends=True)
    assert len(lines) == len(expected)
    events = []
    for line, (message, _, state) in zip(lines, expected):
        event = WATCH.parse_event(line)
        assert event["message"] == message
        assert event["state"] == state
        assert all(event[field] is False for field in WATCH._FALSE_AUTHORITIES)
        events.append(event)
    assert WATCH._events(raw) == (events, False)

    with tempfile.TemporaryDirectory(prefix="autotqft-progress-text-") as temporary:
        path = os.path.join(temporary, "progress.log")
        # A partial Unicode escape is still an incomplete line, not an event.
        split = raw.index(b"\\u") + 3
        with open(path, "wb") as handle:
            handle.write(raw[:split])
        tail = WATCH._Tail(path)
        observed = tail.read_complete_lines()
        with open(path, "ab") as handle:
            handle.write(raw[split:])
        observed.extend(tail.read_complete_lines())
        assert observed == lines
        result = subprocess.run(
            [sys.executable, "-B", WATCH.__file__, path],
            capture_output=True, timeout=20,
            env={**os.environ, "PYTHONIOENCODING": "utf-8:strict"})
        assert result.returncode == 0, result.stderr
        assert result.stderr == b"", result.stderr
        rendered = result.stdout.decode("utf-8").splitlines()
        assert len(rendered) == len(expected), result.stdout
        for line, (_, display, state) in zip(rendered, expected):
            assert "TEST " + state in line
            assert "message=" + display + " source=" in line
        assert b"\x1b" not in result.stdout
        analysis = WATCH.analyze_file(path)
        assert analysis["source_event_count"] == len(expected)
        assert analysis["native_observation_count"] == 0
        assert analysis["process_liveness_inferred"] is False
        assert analysis["standalone_authority"] is False
        with open(path, "rb") as handle:
            assert handle.read() == raw
    print("progress_emitter_receiving=PASS events=18 text=lossless display=escaped "
          "cli=true offline=true original_bytes=unchanged")


def check_json_contract() -> None:
    event = json.loads(_raw(message="caf\u00e9 e\u0301", metadata={"ratio": 0.25},
                            elapsed_nanoseconds=2**80))
    for ensure_ascii in (False, True):
        # Progress has a value contract, not a sorted/canonical byte identity.
        raw = json.dumps(event, ensure_ascii=ensure_ascii).encode("utf-8")
        assert WATCH.parse_event(raw + b"\n") == event
        assert WATCH.parse_event(WATCH.PREFIX + raw + b"\n") == event
    raw = _raw(message="plain")
    malformed = (
        raw.replace(b'"plain"', b'"\xff"'),
        raw.replace(b'"plain"', b'"unterminated'),
        raw[:-1] + b',"lane":"duplicate"}',
        raw[:-1] + b',"la\\u006ee":"duplicate"}',
        raw[:-1] + b',"metadata":{"x":1,"x":2}}',
        *(raw.replace(b'"plain"', token) for token in
          (b"NaN", b"Infinity", b"-Infinity", b"1e400", b"-1e400")),
    )
    for payload in malformed:
        _reject(WATCH.PREFIX + payload + b"\n")
    for payload in (b"null", b"[]", b"true"):
        _reject(WATCH.PREFIX + payload + b"\n")
    for field in WATCH._FALSE_AUTHORITIES:
        for value in (True, 0, "false"):
            _reject(_raw(**{field: value}) + b"\n")
    for field in ("unit_ordinal", "unit_count", "elapsed_nanoseconds"):
        _reject(_raw(**{field: 1.0}) + b"\n")
    # A mixed transcript's ordinary summary remains a non-event, even when
    # its original diagnostic text needs escaping.
    assert WATCH.parse_event(b'{"checks":{"detail":"\\udcff"}}\n') is None
    print("progress_json_contract=PASS encodings=equivalent numbers=finite "
          "duplicates=rejected malformed=rejected")


def _native_event(ordinal: int, queue: int) -> bytes:
    message = (
        "Singular native protocol advanced by 50000 characters to %d total "
        "since its last complete line; internal events since last report: "
        "new_standard_basis_elements=3000, reductions_to_zero=15000, "
        "postponed_reductions=0, hilbert_criteria=0; "
        "latest leading-term degree=35; latest critical-pair queue=%d; "
        "raw protocol tail: s(123)-s; enclosing worker stage: pentagon: "
        "exact GB basis_start iteration=1 selected=16 basis=0 "
        "remaining=5488 added=16 inputs=16 basis_engine=std" % (
            ordinal * 50000, queue))
    return _raw(
        lane="category_persistent_proposer", context="focused-session",
        phase="producer_worker", unit_kind="proposal_request",
        unit_id="request-000001", unit_ordinal=1, unit_count=None,
        state="PROGRESS", event_kind="WORKER_NATIVE_PROTOCOL_PROGRESS",
        event_ordinal=ordinal, elapsed_nanoseconds=ordinal * 1800 * 10**9,
        message=message) + b"\n"


def _heartbeat() -> bytes:
    return _raw(
        unit_count=None, state="OBSERVED", event_kind="WORKER_RESPONSE_PENDING",
        event_ordinal=1, elapsed_nanoseconds=1800 * 10**9,
        message="worker response pending; no native observation") + b"\n"


def _worker_stage(ordinal: int) -> bytes:
    return _raw(
        lane="category_persistent_proposer", context="focused-session",
        phase="producer_worker", unit_kind="proposal_request",
        unit_id="request-000001", unit_count=None, state="OBSERVED",
        event_kind="WORKER_PROGRESS", event_ordinal=ordinal,
        elapsed_nanoseconds=ordinal * 1800 * 10**9,
        singular_exact_gb_stage=WATCH.SINGULAR_TELEMETRY.build_stage_event(
            stage="scan_returned", iteration=2, selected=16,
            basis_size=14601, remaining=5473,
            details={"input_total": 5490, "resolved_count": 1})) + b"\n"


def check_analysis() -> int:
    with tempfile.TemporaryDirectory(
            prefix="autotqft-singular-analysis-test-") as temporary:
        first = os.path.join(temporary, "batch16.jsonl")
        second = os.path.join(temporary, "batch8.jsonl")
        raw = b"".join(
            _native_event(index, 2_000_000 + index * 30_000)
            for index in range(1, 14)) + _worker_stage(14)
        for path in (first, second):
            with open(path, "wb") as handle:
                handle.write(raw)
        heartbeat = os.path.join(temporary, "heartbeat-only.jsonl")
        with open(heartbeat, "wb") as handle:
            handle.write(_heartbeat())
        observed = os.stat(first).st_mtime_ns + 10_000_000_000
        analysis = WATCH.analyze_file(
            first, now_nanoseconds=observed)
        assert analysis["completion_fraction"] is None
        assert analysis["eta_seconds"] is None
        assert len(analysis["summaries"]) == 3
        assert analysis["summaries"][1]["trend_state"] == "EXPANDING"
        assert analysis["source_age_seconds"] == 10
        assert analysis["source_stale_after_seconds"] == 4500
        assert analysis["source_freshness"] == "FRESH"
        assert analysis["process_liveness_inferred"] is False
        assert analysis["analysis_state"] == "NATIVE_PROGRESS_OBSERVED"
        assert analysis["native_observation_count"] == 13
        assert analysis["latest_worker_stage"]["stage"]["stage"] == \
            "scan_returned"
        assert "position" not in analysis["latest_worker_stage"]
        assert analysis["worker_advanced_since_native"] is True
        heartbeat_now = os.stat(heartbeat).st_mtime_ns + 1_000_000_000
        heartbeat_analysis = WATCH.analyze_file(
            heartbeat, now_nanoseconds=heartbeat_now)
        assert heartbeat_analysis["analysis_state"] == \
            "NO_NATIVE_OBSERVATIONS"
        assert heartbeat_analysis["source_event_count"] == 1
        assert heartbeat_analysis["native_observation_count"] == 0
        assert heartbeat_analysis["summaries"] == []
        assert heartbeat_analysis["completion_fraction"] is None
        assert heartbeat_analysis["eta_seconds"] is None
        stale = WATCH.analyze_file(
            first,
            now_nanoseconds=(
                os.stat(first).st_mtime_ns +
                (analysis["source_stale_after_seconds"] + 1) * 10**9))
        assert stale["source_freshness"] == (
            "STALE_REQUIRES_EXTERNAL_LIVENESS_CHECK")

        with open(first, "ab") as handle:
            handle.write(b'{"incomplete":')
        incomplete_now = os.stat(first).st_mtime_ns + 1_000_000_000
        incomplete = WATCH.analyze_file(
            first, now_nanoseconds=incomplete_now)
        assert incomplete["source_incomplete_tail_ignored"] is True

        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            assert WATCH.main(["--analyze",
                "batch16=" + first, "batch8_mstd=" + second,
                "heartbeat_only=" + heartbeat]) == 0
        rendered = output.getvalue()
        assert "native_state=EXPANDING" in rendered
        assert "current_stage=scan_returned current_stage_iteration=2" in rendered
        assert "native_stage=basis_start native_stage_iteration=1" in rendered
        assert "worker_advanced_since_native=true" in rendered
        assert "stale_after_seconds=4500" in rendered
        assert "completion_fraction=unknown eta_seconds=unknown" in rendered
        assert "strategy_winner=unknown" in rendered
        assert "heartbeat_only native_state=NO_NATIVE_OBSERVATIONS" in rendered
        assert "no_native_observation_inputs=heartbeat_only" in rendered
        no_native_output = io.StringIO()
        with contextlib.redirect_stdout(no_native_output):
            assert WATCH.main(["--analyze",
                "heartbeat_only=" + heartbeat]) == 0
        assert "native_observation_inputs=none" in \
            no_native_output.getvalue()

        json_output = io.StringIO()
        with contextlib.redirect_stdout(json_output), patch.object(
                WATCH.time, "time_ns", return_value=incomplete_now):
            assert WATCH.main(["--analyze",
                "--json", "batch16=" + first,
                "batch8_mstd=" + second,
                "heartbeat_only=" + heartbeat]) == 0
        report = json.loads(json_output.getvalue())
        assert report["analyses"] == {
            name: WATCH.analyze_file(path, now_nanoseconds=incomplete_now)
            for name, path in (
                ("batch16", first), ("batch8_mstd", second),
                ("heartbeat_only", heartbeat))
        }
        assert report["comparison"]["winner"] is None
        assert report["standalone_authority"] is False
        assert report["native_observation_inputs"] == [
            "batch16", "batch8_mstd"]
        assert report["no_native_observation_inputs"] == [
            "heartbeat_only"]
        assert report["analyses"]["heartbeat_only"]["analysis_state"] == \
            "NO_NATIVE_OBSERVATIONS"
        link = os.path.join(temporary, "linked.jsonl")
        os.symlink(first, link)
        try:
            WATCH.analyze_file(link)
        except WATCH.OperationalProgressRejected:
            pass
        else:
            raise AssertionError("Singular analysis followed an input symlink")

    print(
        "persisted_progress_analysis=PASS read_only=true windows=3 "
        "partial_tail=ignored symlink=false winner=null authority=false")
    return 0


def main() -> int:
    check_emitter_receiving()
    check_json_contract()
    raw = _raw()
    event = WATCH.parse_event(WATCH.PREFIX + raw + b"\n")
    assert event is not None
    terminal = {
        "fresh_verification_executed": True,
        "identity_executed": False,
        "outcome": "IMPLEMENTATION_FAILURE",
        "recorded_complete_closure_reopened": True,
        "release_authority": False,
    }
    terminal_raw = json.dumps(
        terminal, sort_keys=True, separators=(",", ":")).encode() + b"\n"
    assert WATCH.parse_event(terminal_raw) is None
    _reject(WATCH.PREFIX + terminal_raw)
    _reject(_raw(schema="changed-progress-schema") + b"\n")
    incomplete_event = json.loads(raw)
    del incomplete_event["schema"]
    _reject(json.dumps(incomplete_event, sort_keys=True,
                       separators=(",", ":")).encode() + b"\n")
    assert WATCH.parse_event(raw + b"\n") == event
    legacy_event = json.loads(raw)
    del legacy_event["elapsed_nanoseconds"]
    legacy_raw = json.dumps(
        legacy_event, ensure_ascii=False, sort_keys=True,
        separators=(",", ":")).encode("utf-8")
    assert WATCH.parse_event(legacy_raw + b"\n") == legacy_event
    rendered = WATCH.render_event(event, "focused.log")
    assert "focused_lane" in rendered
    assert "CANONICAL_VALIDATOR STARTED" in rendered
    assert "1/11" in rendered
    pair_id = (
        "KAC:kac-single-factor-wzw-baseline-plus-ghy-v2:A:14:1->"
        "KAC:kac-single-factor-wzw-baseline-plus-ghy-v2:E:8:5")
    pair_event = WATCH.parse_event(
        _raw(
            unit_kind="ORDERED_RECORD_PAIR", unit_id=pair_id,
            unit_ordinal=37, unit_count=121) + b"\n")
    assert pair_event is not None
    assert pair_id in WATCH.render_event(pair_event, "kac-progress.log")
    replay_phase_id = "R|CANONICAL_MINIMIZER_ATLAS"
    replay_phase_event = WATCH.parse_event(
        _raw(unit_kind="REPLAY_PHASE", unit_id=replay_phase_id) + b"\n")
    assert replay_phase_event is not None
    assert replay_phase_id in WATCH.render_event(
        replay_phase_event, "c7-progress.log")
    _reject(_raw(context="BUILD|REOPEN") + b"\n")
    assert WATCH.parse_event(b"ordinary worker stderr\n") is None
    hostile = WATCH.parse_event(
        _raw(message="line\n\x1b[2J") + b"\n")
    hostile_rendered = WATCH.render_event(hostile, "focused\nsource")
    assert "\n" not in hostile_rendered
    assert "\x1b" not in hostile_rendered
    assert "\\x0a" in hostile_rendered and "\\x1b" in hostile_rendered

    native_complete = WATCH.parse_event(
        _raw(
            lane="category_persistent_proposer",
            phase="producer_worker",
            state="OBSERVED",
            event_kind="WORKER_PROGRESS",
            message="[65535:41]1(2047)s(2046)-35-s(1999)" * 1000) + b"\n")
    native_rendered = WATCH.render_event(
        native_complete, "native-progress.jsonl")
    assert "Singular native complete line characters=" in native_rendered
    assert "latest_leading_term_degree=35" in native_rendered
    assert "latest_critical_pair_queue=1999" in native_rendered
    assert "raw_retained=true" in native_rendered
    assert "[65535:41]" not in native_rendered
    prefixed_native = WATCH.parse_event(
        _raw(
            lane="category_persistent_proposer",
            phase="producer_worker",
            state="OBSERVED",
            event_kind="WORKER_PROGRESS",
            message="{1}[65535:41]1(2047)s-35-s(1999)<367>") + b"\n")
    prefixed_rendered = WATCH.render_event(
        prefixed_native, "prefixed-native-progress.jsonl")
    assert "Singular native complete line characters=" in prefixed_rendered
    assert "latest_leading_term_degree=35" in prefixed_rendered
    assert "latest_critical_pair_queue=1999" in prefixed_rendered
    ordinary_bracket = WATCH.parse_event(
        _raw(message="[not-native] retained ordinary message") + b"\n")
    assert "[not-native] retained ordinary message" in WATCH.render_event(
        ordinary_bracket, "ordinary-progress.jsonl")
    pending = WATCH.parse_event(_raw(
        lane="category_persistent_proposer",
        context="causal-proposal-campaign-session-sha256-" + "a" * 64,
        phase="producer_worker", state="OBSERVED",
        event_kind="WORKER_RESPONSE_PENDING",
        message=(
            "worker process remains present; response pending after 900 "
            "seconds without a protocol line; last confirmed worker message: "
            "product criterion:1257852 chain criterion:370137")) + b"\n")
    pending_rendered = WATCH.render_event(
        pending, "/long/output/attempt/operational/producer-progress.jsonl")
    assert "worker_alive=true response_pending_seconds=900" in \
        pending_rendered
    assert "protocol_line_pending=true" in pending_rendered
    assert "last=product criterion:1257852 chain criterion:370137" in \
        pending_rendered
    assert "causal-proposal-campaign-session-sha256-" + "a" * 64 not in \
        pending_rendered

    _reject(raw)
    assert WATCH.parse_event(b" " + raw + b"\n") is None
    _reject(_raw(scientific_authority=True) + b"\n")
    _reject(_raw(unit_ordinal=True) + b"\n")
    _reject(_raw(unit_count=0) + b"\n")
    _reject(_raw(state=[]) + b"\n")
    _reject(_raw(state="PROVED") + b"\n")
    _reject(_raw(elapsed_nanoseconds=True) + b"\n")
    _reject(_raw(elapsed_nanoseconds=-1) + b"\n")
    _reject(_raw(elapsed_nanoseconds=1.5) + b"\n")
    nan_event = json.loads(raw)
    nan_event["message"] = float("nan")
    _reject(json.dumps(
        nan_event, ensure_ascii=False, sort_keys=True,
        separators=(",", ":")).encode("utf-8") + b"\n")
    _reject(WATCH.PREFIX + b'{"message":"\\ud800"}\n')
    duplicate = raw[:-1] + b',"lane":"second"}\n'
    _reject(duplicate)

    with tempfile.TemporaryDirectory(
            prefix="autotqft-progress-reader-test-") as temporary:
        path = os.path.join(temporary, "progress.jsonl")
        split = len(raw) // 2
        with open(path, "wb") as handle:
            handle.write(raw[:split])
        tail = WATCH._Tail(path)
        assert tail.read_complete_lines() == []
        with open(path, "ab") as handle:
            handle.write(raw[split:] + b"\n")
        assert tail.read_complete_lines() == [raw + b"\n"]

        native_partial_path = os.path.join(
            temporary, "singular-native-partial.log")
        first_native = b"[65535:29]1(100)s(99)-s"
        with open(native_partial_path, "wb") as handle:
            handle.write(first_native)
        native_partial_tail = WATCH._Tail(native_partial_path)
        assert native_partial_tail.read_complete_lines() == []
        pending_history = {}
        pending_output = io.StringIO()
        with contextlib.redirect_stdout(pending_output):
            assert WATCH._render_pending_singular_streams(
                [native_partial_tail], pending_history,
                now_monotonic=10.0) == 1
        first_pending = pending_output.getvalue()
        assert "singular_native_partial" in first_pending
        assert "state=INITIAL_SNAPSHOT" in first_pending
        assert "protocol_chars=%d" % len(first_native) in first_pending
        assert "delta_since_report=%d" % len(first_native) in first_pending
        assert "latest_critical_pair_queue=99" in first_pending

        prefixed_partial_path = os.path.join(
            temporary, "singular-prefixed-native-partial.log")
        prefixed_native = b"{1}[65535:36]2(1721)s-35-s(2878)<367>"
        with open(prefixed_partial_path, "wb") as handle:
            handle.write(prefixed_native)
        prefixed_partial_tail = WATCH._Tail(prefixed_partial_path)
        assert prefixed_partial_tail.read_complete_lines() == []
        prefixed_snapshot = prefixed_partial_tail.pending_singular_snapshot()
        assert prefixed_snapshot == {
            "protocol_character_total": len(prefixed_native),
            "latest_leading_term_degree": 35,
            "latest_critical_pair_queue": 2878,
        }
        assert "complete_line=false raw_retained=true" in first_pending
        assert "scientific_event=false" in first_pending
        assert "process_liveness_inferred=false" in first_pending
        assert "completion_fraction=unknown eta=unknown" in first_pending

        second_native = b"(98)s(97)"
        with open(native_partial_path, "ab") as handle:
            handle.write(second_native)
        assert native_partial_tail.read_complete_lines() == []
        advanced_output = io.StringIO()
        with contextlib.redirect_stdout(advanced_output):
            assert WATCH._render_pending_singular_streams(
                [native_partial_tail], pending_history,
                now_monotonic=20.0) == 1
        advanced = advanced_output.getvalue()
        assert "state=ADVANCING" in advanced
        assert "delta_since_report=%d" % len(second_native) in advanced
        assert "sample_window_seconds=10.0" in advanced
        assert "latest_critical_pair_queue=97" in advanced

        # Completion returns the native line to the ordinary complete-line
        # path.  It remains unrelated stderr, not a scientific event, and its
        # partial-stream monitor state is retired.
        with open(native_partial_path, "ab") as handle:
            handle.write(b"\n" + raw + b"\n")
        assert native_partial_tail.read_complete_lines() == [raw + b"\n"]
        assert WATCH._render_pending_singular_streams(
            [native_partial_tail], pending_history,
            now_monotonic=30.0) == 0
        assert pending_history == {}

        json_partial_path = os.path.join(temporary, "json-partial.log")
        with open(json_partial_path, "wb") as handle:
            handle.write(raw[:split])
        json_partial_tail = WATCH._Tail(json_partial_path)
        assert json_partial_tail.read_complete_lines() == []
        assert WATCH._render_pending_singular_streams(
            [json_partial_tail], {}, now_monotonic=10.0) == 0

        bounded_native_path = os.path.join(
            temporary, "singular-native-bounded.log")
        bounded_native = (
            b"[65535:29]" +
            b"s" * (WATCH._SINGULAR_PARTIAL_SCAN_BYTES + 37))
        with open(bounded_native_path, "wb") as handle:
            handle.write(bounded_native)
        bounded_native_tail = WATCH._Tail(bounded_native_path)
        assert bounded_native_tail.read_complete_lines() == []
        assert bounded_native_tail.pending == b""
        assert bounded_native_tail.native_pending_total == len(bounded_native)
        assert len(bounded_native_tail.native_pending_tail) == (
            WATCH._SINGULAR_PARTIAL_SCAN_BYTES)
        bounded_snapshot = bounded_native_tail.pending_singular_snapshot()
        assert bounded_snapshot["protocol_character_total"] == len(
            bounded_native)
        with open(bounded_native_path, "ab") as handle:
            handle.write(b"\n")
        assert bounded_native_tail.read_complete_lines() == []
        assert bounded_native_tail.native_pending_total == 0
        assert bounded_native_tail.native_pending_tail == b""

        restart_path = os.path.join(temporary, "restart-progress.jsonl")
        with open(restart_path, "wb") as handle:
            handle.write(raw + b"\n")
        restart_tail = WATCH._Tail(restart_path, start_at_end=True)
        assert restart_tail.read_complete_lines() == []
        returned_raw = _raw(state="RETURNED")
        with open(restart_path, "ab") as handle:
            handle.write(returned_raw + b"\n")
        assert restart_tail.read_complete_lines() == [returned_raw + b"\n"]

        with open(path, "wb") as handle:
            handle.write(raw + b"\n")
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            assert WATCH.main([path]) == 0
        assert "CANONICAL_VALIDATOR STARTED" in output.getvalue()
        assert "operational_progress_stable" not in output.getvalue()

        concurrent_path = os.path.join(
            temporary, "concurrent-progress.jsonl")
        with open(concurrent_path, "wb") as handle:
            handle.write(_raw(
                context="RUN", phase="SUBTREE", unit_kind="subtree",
                unit_id="subtree-0001", unit_ordinal=1, unit_count=1024,
                state="STARTED") + b"\n")
            handle.write(_raw(
                context="RUN", phase="SUBTREE", unit_kind="subtree",
                unit_id="subtree-1024", unit_ordinal=1024, unit_count=1024,
                state="RETURNED") + b"\n")
            handle.write(_raw(
                context="RUN", phase="SUBTREE", unit_kind="subtree",
                unit_id="subtree-1024", unit_ordinal=1024, unit_count=1024,
                state="RETURNED") + b"\n")
            handle.write(_raw(
                context="RUN", phase="SUBTREE", unit_kind="subtree",
                unit_id="subtree-0001", unit_ordinal=1, unit_count=1024,
                state="OBSERVED") + b"\n")
        concurrent_output = io.StringIO()
        with contextlib.redirect_stdout(concurrent_output):
            assert WATCH.main([concurrent_path]) == 0
        concurrent_lines = concurrent_output.getvalue().splitlines()
        assert "ordinal=1024/1024 returned_unit_ids=1" in \
            concurrent_lines[1]
        assert "ordinal=1024/1024 returned_unit_ids=1" in \
            concurrent_lines[2]
        assert "ordinal=1/1024 returned_unit_ids=1" in \
            concurrent_lines[3]
        assert "returned_unit_ids=1024" not in \
            concurrent_output.getvalue()
        assert "returned_units=" not in concurrent_output.getvalue()

        # A single constructor ID returns a complete equation loop, not one
        # equation out of that loop. Preserve both facts without mixing units.
        whole_loop = WATCH.parse_event(_raw(
            context="CONSTRUCTION", phase="SOURCE_EQUATIONS",
            unit_kind="EXACT_CONSTRUCTION_CHECK", unit_id="compiler",
            unit_ordinal=271, unit_count=271, state="RETURNED",
            message="completed=271/271") + b"\n")
        rendered_loop = WATCH.render_event(whole_loop, path, returned_units=1)
        assert "ordinal=271/271 returned_unit_ids=1 " in rendered_loop
        assert "message=completed=271/271" in rendered_loop
        assert "returned_unit_ids=1/271" not in rendered_loop

        finite_events = [WATCH.parse_event(_raw(
            context="FINITE", phase="EXACT_ROWS", unit_kind="row",
            unit_id="selected-subject", unit_ordinal=ordinal,
            unit_count=1000, state="OBSERVED",
            elapsed_nanoseconds=elapsed * 1_000_000_000) + b"\n")
            for ordinal, elapsed in (
                (100, 100), (200, 200), (300, 300), (500, 400))]
        finite_summary = WATCH.summarize_finite_progress(finite_events)
        assert finite_summary["completed"] == 500
        assert finite_summary["total"] == 1000
        assert finite_summary["exact_unit_fraction"] == 0.5
        assert finite_summary["whole_rate_units_per_second"] == 4 / 3
        assert finite_summary["trailing_half_rate_units_per_second"] == 2
        assert finite_summary[
            "trailing_quarter_rate_units_per_second"] == 2
        assert finite_summary["whole_linear_remaining_seconds"] == 375
        assert finite_summary[
            "trailing_half_linear_remaining_seconds"] == 250
        assert finite_summary[
            "linear_remaining_projection_low_seconds"] == 250
        assert finite_summary[
            "linear_remaining_projection_high_seconds"] == 375
        finite_history = {}
        for finite_event in finite_events:
            WATCH._retain_finite_progress(
                finite_history, "finite-progress.jsonl", finite_event)
        legacy_finite = dict(finite_events[-1])
        del legacy_finite["elapsed_nanoseconds"]
        WATCH._retain_finite_progress(
            finite_history, "legacy-progress.jsonl", legacy_finite)
        assert len(finite_history) == 1
        finite_output = io.StringIO()
        with contextlib.redirect_stdout(finite_output):
            assert WATCH._render_finite_trends(finite_history) == 1
        rendered_finite = finite_output.getvalue()
        assert "finite_progress_trend" in rendered_finite
        assert "completed=500 total=1000" in rendered_finite
        assert "linear_remaining_projection_low_seconds=250" in \
            rendered_finite
        assert "variable_unit_cost_allowed=true" in rendered_finite
        assert "verdict_authority=false resume_authority=false" in \
            rendered_finite

        finite_path = os.path.join(temporary, "finite-progress.jsonl")
        with open(finite_path, "wb") as handle:
            for finite_event in finite_events:
                handle.write(WATCH.PREFIX + json.dumps(
                    finite_event, ensure_ascii=False, sort_keys=True,
                    separators=(",", ":")).encode("utf-8") + b"\n")
        finite_cli_output = io.StringIO()
        with contextlib.redirect_stdout(finite_cli_output):
            assert WATCH.main(["--finite-trends", finite_path]) == 0
        assert finite_cli_output.getvalue().count(
            "finite_progress_trend") == 1

        bounded_history = {}
        for ordinal in range(1, 2051):
            event = WATCH.parse_event(_raw(
                context="BOUNDED", phase="EXACT_ROWS", unit_kind="row",
                unit_id="selected-subject", unit_ordinal=ordinal,
                unit_count=3000, state="OBSERVED",
                elapsed_nanoseconds=ordinal * 1_000_000_000) + b"\n")
            WATCH._retain_finite_progress(
                bounded_history, "bounded-progress.jsonl", event)
        bounded_rows = next(iter(bounded_history.values()))
        assert len(bounded_rows) == 2048
        assert bounded_rows[0]["unit_ordinal"] == 1
        assert bounded_rows[-1]["unit_ordinal"] == 2050
        bounded_summary = WATCH.summarize_finite_progress(bounded_rows)
        assert bounded_summary["whole_rate_units_per_second"] == 1

        hostile_path = os.path.join(temporary, "bad\n\x1b[2J.log")
        with open(hostile_path, "wb") as handle:
            handle.write(_raw(scientific_authority=True) + b"\n")
        diagnostic = io.StringIO()
        with contextlib.redirect_stderr(diagnostic):
            assert WATCH.main([hostile_path]) == 0
        assert "\x1b" not in diagnostic.getvalue()
        assert "bad\\x0a\\x1b[2J.log" in diagnostic.getvalue()

        discovery_root = os.path.join(temporary, "future-output")
        tails = {}
        WATCH._refresh_tails(tails, [discovery_root])
        assert tails == {}
        sidecar_directory = os.path.join(
            discovery_root, "attempt-0001", "operational")
        os.makedirs(sidecar_directory)
        sidecar = os.path.join(
            sidecar_directory, "producer-progress.jsonl")
        with open(sidecar, "wb") as handle:
            handle.write(raw + b"\n")
        member_directory = os.path.join(discovery_root, "members", "level-0005")
        os.makedirs(member_directory)
        primary_log = os.path.join(member_directory, "primary-stderr.log")
        replay_log = os.path.join(
            member_directory, "independent-replay-stderr.log")
        differential_log = os.path.join(
            member_directory, "differential-stderr.log")
        for log in (primary_log, replay_log, differential_log):
            with open(log, "wb") as handle:
                handle.write(raw + b"\n")
        WATCH._refresh_tails(tails, [discovery_root])
        assert list(tails) == sorted(map(os.path.abspath, (
            differential_log, replay_log, primary_log, sidecar)))
        WATCH._refresh_tails(tails, [discovery_root])
        assert len(tails) == 4
        discovered_output = io.StringIO()
        with contextlib.redirect_stdout(discovered_output):
            assert WATCH.main([
                "--discover-under", discovery_root]) == 0
        assert discovered_output.getvalue().count(
            "CANONICAL_VALIDATOR STARTED") == 4
        selected_paths = WATCH._discover_progress_paths(
            [discovery_root], [
                "producer-progress.jsonl", "primary-stderr.log",
                "independent-replay-stderr.log", "primary-stderr.log"])
        assert selected_paths == sorted(map(os.path.abspath, (
            replay_log, primary_log, sidecar)))
        selected_output = io.StringIO()
        with contextlib.redirect_stdout(selected_output):
            assert WATCH.main([
                "--discover-under", discovery_root,
                "--discover-name", "primary-stderr.log",
                "--discover-name", "independent-replay-stderr.log"]) == 0
        assert selected_output.getvalue().count(
            "CANONICAL_VALIDATOR STARTED") == 2

        singular_history = {}
        native_path = os.path.join(temporary, "native-progress.jsonl")
        native_events = [
            _native_event(i, 2_000_000 + i * 30_000) for i in range(1, 7)]
        with open(native_path, "wb") as handle:
            handle.write(b"".join(native_events))
        native_output = io.StringIO()
        with contextlib.redirect_stdout(native_output):
            assert WATCH._render_new(
                [WATCH._Tail(native_path)], singular_history) == 6
            assert WATCH._render_singular_trends(singular_history) == 1
        assert "Singular native delta_chars=50000" in \
            native_output.getvalue()
        assert "total_chars=300000" in native_output.getvalue()
        assert "new_basis=3000" in native_output.getvalue()
        assert "zero_reductions=15000" in native_output.getvalue()
        assert "queue=2180000" in native_output.getvalue()
        assert "raw_retained=true" in native_output.getvalue()
        assert "raw protocol tail:" not in native_output.getvalue()
        assert " source=.../" in native_output.getvalue()
        assert "singular_trend" in native_output.getvalue()
        assert "state=EXPANDING" in native_output.getvalue()
        assert "stale_after_seconds=4500" in native_output.getvalue()
        assert "freshness=FRESH" in native_output.getvalue()
        assert "process_liveness_inferred=false" in native_output.getvalue()
        assert "completion_fraction=unknown eta_seconds=unknown" in \
            native_output.getvalue()

        one_shot_trend = io.StringIO()
        with contextlib.redirect_stdout(one_shot_trend):
            assert WATCH.main([
                "--singular-trends", native_path]) == 0
        assert one_shot_trend.getvalue().count("singular_trend ") == 1
        assert "state=EXPANDING" in one_shot_trend.getvalue()
        assert "operational_progress_stable" not in \
            one_shot_trend.getvalue()
        assert "operational_progress_periodic" not in \
            one_shot_trend.getvalue()

        original_refresh = WATCH._refresh_tails
        original_render_new = WATCH._render_new
        original_render_trends = WATCH._render_singular_trends
        original_monotonic = WATCH.time.monotonic
        original_sleep = WATCH.time.sleep
        trend_calls = []
        clock = iter((0.0, 2.0))
        sleeps = 0

        def fake_sleep(_seconds):
            nonlocal sleeps
            sleeps += 1
            if sleeps > 1:
                raise KeyboardInterrupt

        WATCH._refresh_tails = lambda *_args, **_keywords: None
        WATCH._render_new = lambda *_args, **_keywords: 1
        WATCH._render_singular_trends = lambda history: (
            trend_calls.append(history) or 1)
        WATCH.time.monotonic = lambda: next(clock)
        WATCH.time.sleep = fake_sleep
        periodic_output = io.StringIO()
        try:
            with contextlib.redirect_stdout(periodic_output):
                assert WATCH.main([
                    "--follow", "--stable-seconds", "1",
                    "--singular-trends", native_path]) == 130
        finally:
            WATCH._refresh_tails = original_refresh
            WATCH._render_new = original_render_new
            WATCH._render_singular_trends = original_render_trends
            WATCH.time.monotonic = original_monotonic
            WATCH.time.sleep = original_sleep
        assert len(trend_calls) == 2
        assert (
            "operational_progress_periodic singular_trends=true "
            "singular_trend_summaries=1 pending_streams=0 "
            "finite_trends=false finite_trend_summaries=0") in \
            periodic_output.getvalue()
        assert "operational_progress_stable" not in \
            periodic_output.getvalue()

        outside = os.path.join(temporary, "outside-progress.jsonl")
        with open(outside, "wb") as handle:
            handle.write(raw + b"\n")
        linked_directory = os.path.join(discovery_root, "linked-attempt")
        os.symlink(os.path.dirname(outside), linked_directory)
        linked_file = os.path.join(
            sidecar_directory, "linked-producer-progress.jsonl")
        os.symlink(outside, linked_file)
        assert WATCH._discover_progress_paths([discovery_root]) == sorted(
            map(os.path.abspath, (
                differential_log, replay_log, primary_log, sidecar)))
        explicit_link = os.path.join(temporary, "explicit-progress-link")
        os.symlink(outside, explicit_link)
        assert WATCH._Tail(explicit_link).read_complete_lines() == []
        replaced = os.path.join(temporary, "replaced-progress.jsonl")
        with open(replaced, "wb") as handle:
            handle.write(raw + b"\n")
        replaced_tail = WATCH._Tail(replaced)
        os.unlink(replaced)
        os.symlink(outside, replaced)
        assert replaced_tail.read_complete_lines() == []


        # Same-path replacement must not join pending bytes or trajectory data
        # across files, regardless of whether the new file is shorter.
        for content in (returned_raw + b"\n", (returned_raw + b"\n") * 3):
            rotating = os.path.join(temporary, "rotating.log")
            with open(rotating, "wb") as handle:
                handle.write(raw[:split])
            rotating_tail = WATCH._Tail(rotating)
            assert rotating_tail.read_complete_lines() == []
            replacement = rotating + ".next"
            with open(replacement, "wb") as handle:
                handle.write(content)
            os.replace(replacement, rotating)
            assert rotating_tail.read_complete_lines() == content.splitlines(keepends=True)
            assert rotating_tail.generation == 1
            assert rotating_tail.pending == b""
        with open(rotating, "wb") as handle:
            handle.write(b"x\n")
        assert rotating_tail.read_complete_lines() == [b"x\n"]
        assert rotating_tail.generation == 2

        for old_content, new_content in ((raw+b"\n", raw+b"\n"),
                                          (raw+b"\n", b"x\n")):
            with open(rotating, "wb") as handle:
                handle.write(old_content)
            started_at_end = WATCH._Tail(rotating, start_at_end=True)
            with open(replacement, "wb") as handle:
                handle.write(new_content)
            os.replace(replacement, rotating)
            assert started_at_end.read_complete_lines() == [new_content]
            assert started_at_end.generation == 1

        rotating_history = {rotating: [json.loads(_native_event(1, 100))]}
        finite_key = (rotating, "lane", "context", "phase", "kind", "id", 100)
        finite_rotating = {finite_key: [json.loads(raw)]}
        returned_rotating = {finite_key: {"old-id"}}
        with open(replacement, "wb") as handle:
            handle.write(returned_raw + b"\n")
        os.replace(replacement, rotating)
        with contextlib.redirect_stdout(io.StringIO()):
            WATCH._render_new([rotating_tail], rotating_history,
                              returned_rotating, finite_rotating)
        assert rotating_history == {} and finite_rotating
        assert finite_key not in finite_rotating
        assert all("old-id" not in row for row in returned_rotating.values())

        # A bounded read of the opened prefix accepts an active append without
        # pretending that unseen bytes or the new partial tail were observed.
        prefix_path = os.path.join(temporary, "active-prefix.log")
        with open(prefix_path, "wb") as handle:
            handle.write(raw + b"\n")
        original_open = WATCH._open_progress

        @contextlib.contextmanager
        def append_after_open(path):
            with original_open(path) as opened:
                with open(path, "ab") as writer:
                    writer.write(returned_raw + b"\n")
                yield opened
        WATCH._open_progress = append_after_open
        try:
            analysis = WATCH.analyze_file(prefix_path)
            assert analysis["source_event_count"] == 1
            assert analysis["source_byte_count"] == len(raw) + 1
        finally:
            WATCH._open_progress = original_open
        assert WATCH.analyze_file(prefix_path)["source_event_count"] == 2
        fifo = os.path.join(temporary, "not-a-log.fifo")
        os.mkfifo(fifo)
        assert WATCH._Tail(fifo).read_complete_lines() == []

        for arguments in (
                ["--poll-seconds", "nan", path],
                ["--poll-seconds", "inf", path],
                ["--follow", "--stable-seconds", "nan", path],
                ["--follow", "--stable-seconds", "inf", path],
                ["--start-at-end", path]):
            with contextlib.redirect_stderr(io.StringIO()):
                try:
                    WATCH.main(arguments)
                except SystemExit as exc:
                    assert exc.code == 2
                else:
                    raise AssertionError(
                        "progress reader accepted a non-finite interval")

        for name in (
                "", ".", "..", "../progress.log", "/tmp/progress.log",
                "bad\nprogress.log"):
            with contextlib.redirect_stderr(io.StringIO()):
                try:
                    WATCH.main([
                        "--discover-under", discovery_root,
                        "--discover-name", name])
                except SystemExit as exc:
                    assert exc.code == 2
                else:
                    raise AssertionError(
                        "progress reader accepted a non-basename discovery")

        with contextlib.redirect_stderr(io.StringIO()):
            try:
                WATCH.main([])
            except SystemExit as exc:
                assert exc.code == 2
            else:
                raise AssertionError(
                    "progress reader accepted no file and no discovery root")

    check_analysis()
    print(
        "watch_operational_progress_test=PASS ordinary_json=true "
        "duplicate=false authority=false partial_tail=deferred "
        "singular_partial_stream=observable_non_event "
        "late_discovery=true standard_basenames=true "
        "selected_basenames=true symlink_follow=false "
        "supervision=false resume=false")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
