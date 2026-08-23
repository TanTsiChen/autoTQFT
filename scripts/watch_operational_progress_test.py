#!/usr/bin/env python3
"""Cheap parser, partial-tail, authority, and CLI controls."""

from __future__ import annotations

import contextlib
import io
import json
import os
import tempfile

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


def main() -> int:
    raw = _raw()
    event = WATCH.parse_event(WATCH.PREFIX + raw + b"\n")
    assert event is not None
    rendered = WATCH.render_event(event, "focused.log")
    assert "focused_lane" in rendered
    assert "CANONICAL_VALIDATOR STARTED" in rendered
    assert "1/11" in rendered
    assert WATCH.parse_event(b"ordinary worker stderr\n") is None
    hostile = WATCH.parse_event(
        _raw(message="line\n\x1b[2J") + b"\n")
    hostile_rendered = WATCH.render_event(hostile, "focused\nsource")
    assert "\n" not in hostile_rendered
    assert "\x1b" not in hostile_rendered
    assert "\\x0a" in hostile_rendered and "\\x1b" in hostile_rendered

    _reject(raw)
    assert WATCH.parse_event(b" " + raw + b"\n") is None
    _reject(_raw(scientific_authority=True) + b"\n")
    _reject(_raw(unit_ordinal=True) + b"\n")
    _reject(_raw(unit_count=0) + b"\n")
    _reject(_raw(state=[]) + b"\n")
    _reject(_raw(state="PROVED") + b"\n")
    nan_event = json.loads(raw)
    nan_event["message"] = float("nan")
    _reject(json.dumps(
        nan_event, ensure_ascii=False, sort_keys=True,
        separators=(",", ":")).encode("utf-8") + b"\n")
    _reject(b'{"message":"\\ud800"}\n')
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

        with open(path, "wb") as handle:
            handle.write(raw + b"\n")
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            assert WATCH.main([path]) == 0
        assert "CANONICAL_VALIDATOR STARTED" in output.getvalue()
        assert "operational_progress_stable" not in output.getvalue()

        hostile_path = os.path.join(temporary, "bad\n\x1b[2J.log")
        with open(hostile_path, "wb") as handle:
            handle.write(_raw(scientific_authority=True) + b"\n")
        diagnostic = io.StringIO()
        with contextlib.redirect_stderr(diagnostic):
            assert WATCH.main([hostile_path]) == 0
        assert "\x1b" not in diagnostic.getvalue()
        assert "bad\\x0a\\x1b[2J.log" in diagnostic.getvalue()

        for arguments in (
                ["--poll-seconds", "nan", path],
                ["--poll-seconds", "inf", path],
                ["--follow", "--stable-seconds", "nan", path],
                ["--follow", "--stable-seconds", "inf", path]):
            with contextlib.redirect_stderr(io.StringIO()):
                try:
                    WATCH.main(arguments)
                except SystemExit as exc:
                    assert exc.code == 2
                else:
                    raise AssertionError(
                        "progress reader accepted a non-finite interval")

    print(
        "watch_operational_progress_test=PASS canonical=true "
        "duplicate=false authority=false partial_tail=deferred "
        "supervision=false resume=false")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
