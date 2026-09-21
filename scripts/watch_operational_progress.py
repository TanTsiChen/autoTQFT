#!/usr/bin/env python3
"""Render verdict-inert scientific progress in a visible terminal.

This reader does not launch, supervise, resume, validate, or stop scientific
work.  It accepts complete canonical JSON lines from an operational sidecar or
``AUTOTQFT_PROGRESS ``-prefixed stderr transcript.  A truncated final line is
retained until more bytes arrive and is never interpreted as an event.  With
``--singular-trends``, a recognisable unterminated Singular native-protocol
line may additionally produce a periodic byte-growth snapshot.  That snapshot
is a read-only terminal observation, not a scientific event or liveness proof.
With ``--finite-trends``, typed producer elapsed-time observations may instead
produce bounded whole/trailing-window rate and remaining-work projections.
Those projections likewise carry no scientific, liveness, or resume meaning.
``--analyze NAME=PATH`` summarizes complete persisted observations over several
windows, with optional configuration-matched historical runtime calibration.
"""

from __future__ import annotations

import argparse
from contextlib import contextmanager
import json
import math
import os
import re
import stat
import sys
import time
from typing import Any


_HERE = os.path.dirname(os.path.abspath(__file__))
_PROTOTYPE = os.path.join(os.path.dirname(_HERE), "prototype")
if _PROTOTYPE not in sys.path:
    sys.path.insert(0, _PROTOTYPE)

from autotqft.backends import singular_progress as SINGULAR_TELEMETRY


PREFIX = b"AUTOTQFT_PROGRESS "
SCHEMA = "scientific-operational-progress-event@v1-candidate"
DEFAULT_DISCOVERY_BASENAMES = (
    "producer-progress.jsonl",
    "primary-stderr.log",
    "independent-replay-stderr.log",
    "differential-stderr.log",
)
SINGULAR_STALE_AFTER_SECONDS = 75 * 60
_PORTABLE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:@/+>\-]*\Z")
_PORTABLE_UNIT_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:@/+>|\-]*\Z")
_SINGULAR_COMPLETE_PROTOCOL_LINE = re.compile(
    r"^(?:\{\d+\})?\[\d+:\d+\]")
_SINGULAR_PARTIAL_PROTOCOL_LINE = re.compile(
    rb"^(?:\{\d+\})?\[\d+:\d+\]")
_SINGULAR_PARTIAL_SCAN_BYTES = 128 * 1024
_WORKER_RESPONSE_PENDING = re.compile(
    r"^worker process remains present; response pending after (?P<seconds>\d+) "
    r"seconds without a protocol line; last confirmed worker message: "
    r"(?P<last>.*)$")
_STATE = frozenset({"STARTED", "OBSERVED", "PROGRESS", "RETURNED", "FAILED"})
_FALSE_AUTHORITIES = (
    "scientific_authority",
    "execution_authority",
    "resume_authority",
    "standalone_authority",
)


class OperationalProgressRejected(ValueError):
    """One display event is malformed or could overstate its authority."""


def loads_exact_json_bytes(raw: bytes) -> dict[str, Any]:
    """Parse one canonical UTF-8 JSON object with unique keys."""
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise OperationalProgressRejected(
                    "progress event repeats a JSON field")
            result[key] = value
        return result

    def reject_constant(value):
        raise OperationalProgressRejected(
            "progress event uses a non-finite JSON constant: " + value)

    try:
        text = raw.decode("utf-8")
        document = json.loads(
            text, object_pairs_hook=unique, parse_constant=reject_constant)
    except OperationalProgressRejected:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, TypeError) as exc:
        raise OperationalProgressRejected(
            "progress event is not exact UTF-8 JSON") from exc
    if type(document) is not dict:
        raise OperationalProgressRejected("progress event is not an object")
    try:
        canonical = json.dumps(
            document, allow_nan=False, ensure_ascii=False, sort_keys=True,
            separators=(",", ":")).encode("utf-8")
    except (TypeError, ValueError, UnicodeEncodeError) as exc:
        raise OperationalProgressRejected(
            "progress event cannot be canonical UTF-8 JSON") from exc
    if canonical != raw:
        raise OperationalProgressRejected(
            "progress event is not canonical JSON")
    return document


def parse_event(raw_line: bytes) -> dict[str, Any] | None:
    """Parse one complete line; unrelated stderr text is ignored."""
    if not raw_line.endswith(b"\n"):
        raise OperationalProgressRejected("progress line is incomplete")
    payload = raw_line[:-1]
    prefixed = payload.startswith(PREFIX)
    if prefixed:
        payload = payload[len(PREFIX):]
    elif not payload.startswith(b"{"):
        return None
    document = loads_exact_json_bytes(payload)
    required = {
        "schema", "lane", "context", "phase", "unit_kind", "unit_id",
        "unit_ordinal", "unit_count", "state", *_FALSE_AUTHORITIES,
    }
    # The mixed log also carries a plain JSON terminal summary. It is not a
    # progress event; prefixed or partially declared events stay strict.
    if not prefixed and required.isdisjoint(document):
        return None
    if not required.issubset(document):
        raise OperationalProgressRejected(
            "progress event omits its common display contract")
    if document["schema"] != SCHEMA:
        raise OperationalProgressRejected("progress event schema changed")
    for field in ("lane", "context", "phase", "unit_kind", "unit_id"):
        value = document[field]
        pattern = _PORTABLE_UNIT_ID if field == "unit_id" else _PORTABLE
        if type(value) is not str or pattern.fullmatch(value) is None:
            raise OperationalProgressRejected(
                "progress event has a nonportable " + field)
    ordinal = document["unit_ordinal"]
    count = document["unit_count"]
    if type(ordinal) is not int or ordinal < 1:
        raise OperationalProgressRejected(
            "progress event unit ordinal is not a positive integer")
    if count is not None and (
            type(count) is not int or count < ordinal):
        raise OperationalProgressRejected(
            "progress event unit count is not an exact upper bound")
    if type(document["state"]) is not str or document["state"] not in _STATE:
        raise OperationalProgressRejected("progress event state is unsupported")
    if "elapsed_nanoseconds" in document and (
            type(document["elapsed_nanoseconds"]) is not int or
            document["elapsed_nanoseconds"] < 0):
        raise OperationalProgressRejected(
            "progress event elapsed time is not a nonnegative integer")
    if any(document[field] is not False for field in _FALSE_AUTHORITIES):
        raise OperationalProgressRejected(
            "progress event acquired authority")
    return document


def _display_text(value: str, limit: int = 512) -> str:
    rendered = []
    for character in value:
        ordinal = ord(character)
        if character.isprintable() and ordinal != 127:
            rendered.append(character)
        elif ordinal <= 0xff:
            rendered.append("\\x%02x" % ordinal)
        else:
            rendered.append("\\u%04x" % ordinal)
    result = "".join(rendered)
    if len(result) > limit:
        return result[:limit] + "...<truncated>"
    return result


def _display_source(source: str) -> str:
    """Keep a log locatable without repeating its machine-wide path."""
    escaped = _display_text(source)
    parts = escaped.split(os.sep)
    if len(parts) <= 4:
        return escaped
    visible = parts[-4:]
    for index, part in enumerate(visible):
        if len(part) > 52:
            visible[index] = part[:28] + "..." + part[-12:]
    return "..." + os.sep + os.sep.join(visible)


def _display_token(value: str, limit: int = 72) -> str:
    escaped = _display_text(value)
    if len(escaped) <= limit:
        return escaped
    return escaped[:44] + "..." + escaped[-16:]


def _display_message(document: dict[str, Any]) -> str | None:
    """Compact a complete native Singular line without discarding evidence.

    The source JSONL remains byte-for-byte untouched.  Only the terminal view
    is shortened: a single complete Singular protocol line can otherwise be
    hundreds of kilobytes and obscure the phase boundaries and rolling trend
    reports that make the long computation inspectable.
    """
    message = document.get("message")
    if document.get("event_kind") == "WORKER_NATIVE_PROTOCOL_PROGRESS":
        try:
            native = SINGULAR_TELEMETRY.observation_from_progress_event(
                document)
        except SINGULAR_TELEMETRY.SingularTelemetryRejected:
            native = None
        if native is not None:
            fields = [
                "Singular native",
                "delta_chars=%d" % native["protocol_character_delta"],
                "total_chars=%d" % native["protocol_character_total"],
                "new_basis=%d" %
                native["new_standard_basis_elements_delta"],
                "zero_reductions=%d" % native["reductions_to_zero_delta"],
                "degree=%s" % native["latest_leading_term_degree"],
                "queue=%s" % native["latest_critical_pair_queue"],
            ]
            if native["postponed_reductions_delta"]:
                fields.append(
                    "postponed=%d" %
                    native["postponed_reductions_delta"])
            if native["hilbert_criteria_delta"]:
                fields.append(
                    "hilbert=%d" % native["hilbert_criteria_delta"])
            stage = native["stage"]
            if stage is not None:
                fields.extend((
                    "stage=%s" % stage["stage"],
                    "iteration=%d" % stage["iteration"],
                    "selected=%d" % stage["selected"],
                    "remaining=%d" % stage["remaining"],
                ))
            fields.append("raw_retained=true")
            return " ".join(fields)
    if type(message) is not str or not message:
        return None
    if document.get("event_kind") == "WORKER_RESPONSE_PENDING":
        pending = _WORKER_RESPONSE_PENDING.fullmatch(message)
        if pending is not None:
            return (
                "worker_alive=true response_pending_seconds=%s "
                "protocol_line_pending=true last=%s" % (
                    pending.group("seconds"),
                    _display_token(pending.group("last"), 96)))
    if (
            document.get("lane") == "category_persistent_proposer" and
            document.get("phase") == "producer_worker" and
            document.get("event_kind") == "WORKER_PROGRESS" and
            _SINGULAR_COMPLETE_PROTOCOL_LINE.match(message)):
        native = SINGULAR_TELEMETRY.scan_native_tail(message)
        return (
            "Singular native complete line characters=%d "
            "latest_leading_term_degree=%s "
            "latest_critical_pair_queue=%s raw_retained=true" % (
                len(message),
                native["latest_leading_term_degree"],
                native["latest_critical_pair_queue"]))
    return message


def render_event(
        document: dict[str, Any], source: str,
        *, returned_units: int | None = None) -> str:
    count = document["unit_count"]
    position = "%d/%s" % (
        document["unit_ordinal"], "?" if count is None else count)
    rendered = (
        "[%s] %s %s %s %s=%s ordinal=%s" % (
            document["lane"], _display_token(document["context"]),
            document["phase"],
            document["state"], document["unit_kind"], document["unit_id"],
            position))
    if returned_units is not None:
        # One unit ID may report an entire finite loop. Its returned-ID count
        # has no equation/coordinate denominator, unlike the ordinal above.
        rendered += " returned_unit_ids=%d" % returned_units
    message = _display_message(document)
    if message is not None:
        rendered += " message=" + _display_text(message)
    return "%s source=%s" % (rendered, _display_source(source))


@contextmanager
def _open_progress(path: str):
    """Open one regular log, not a lock or a snapshot of the running writer."""
    before = os.lstat(path)
    if not stat.S_ISREG(before.st_mode):
        raise OperationalProgressRejected("progress input is not a regular file")
    descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) |
                         getattr(os, "O_NONBLOCK", 0))
    try:
        observed = os.fstat(descriptor)
        if (not stat.S_ISREG(observed.st_mode) or
                (before.st_dev, before.st_ino) != (observed.st_dev, observed.st_ino)):
            raise OperationalProgressRejected("progress input changed while opening")
        with os.fdopen(descriptor, "rb") as handle:
            descriptor = None
            yield handle, observed
    finally:
        if descriptor is not None:
            os.close(descriptor)


def _read_regular(path: str) -> tuple[bytes, int]:
    """Read the opened prefix; a concurrent append belongs to the next read."""
    try:
        with _open_progress(path) as (handle, observed):
            return handle.read(observed.st_size), observed.st_mtime_ns
    except OSError as exc:
        raise OperationalProgressRejected("progress input could not be read") from exc


class _Tail:
    def __init__(self, path: str, *, start_at_end: bool = False):
        self.path = os.path.abspath(path)
        self.offset = 0
        self.identity = None
        self.generation = 0
        self.pending = b""
        self.native_pending_total = 0
        self.native_pending_tail = b""
        if start_at_end:
            try:
                observed = os.lstat(self.path)
            except OSError:
                return
            if (stat.S_ISREG(observed.st_mode) and
                    not stat.S_ISLNK(observed.st_mode)):
                self.offset = observed.st_size
                self.identity = (observed.st_dev, observed.st_ino)

    def read_complete_lines(self) -> list[bytes]:
        try:
            with _open_progress(self.path) as (handle, observed):
                identity = (observed.st_dev, observed.st_ino)
                if ((self.identity is not None and identity != self.identity) or
                        observed.st_size < self.offset):
                    self.offset = 0
                    self.pending = b""
                    self.native_pending_total = 0
                    self.native_pending_tail = b""
                    self.generation += 1
                self.identity = identity
                handle.seek(self.offset)
                chunk = handle.read(observed.st_size - self.offset)
                self.offset = handle.tell()
        except (OSError, OperationalProgressRejected):
            return []
        if self.native_pending_total:
            newline = chunk.find(b"\n")
            if newline < 0:
                self.native_pending_total += len(chunk)
                self.native_pending_tail = (
                    self.native_pending_tail + chunk
                )[-_SINGULAR_PARTIAL_SCAN_BYTES:]
                return []
            self.native_pending_total += newline
            # The complete raw line remains in the source file.  It is
            # unrelated stderr rather than a progress event, so the reader
            # can retire its bounded in-memory view and continue after the
            # newline without reconstructing the full potentially huge line.
            self.native_pending_total = 0
            self.native_pending_tail = b""
            chunk = chunk[newline + 1:]

        combined = self.pending + chunk
        pieces = combined.splitlines(keepends=True)
        if pieces and not pieces[-1].endswith(b"\n"):
            self.pending = pieces.pop()
            if _SINGULAR_PARTIAL_PROTOCOL_LINE.match(self.pending):
                self.native_pending_total = len(self.pending)
                self.native_pending_tail = self.pending[
                    -_SINGULAR_PARTIAL_SCAN_BYTES:]
                self.pending = b""
        else:
            self.pending = b""
        return pieces

    def pending_singular_snapshot(self) -> dict[str, Any] | None:
        """Describe one native long line without treating it as an event."""
        if not self.native_pending_total:
            return None
        try:
            text = self.native_pending_tail.decode("ascii")
            native = SINGULAR_TELEMETRY.scan_native_tail(text)
        except (UnicodeDecodeError,
                SINGULAR_TELEMETRY.SingularTelemetryRejected):
            return None
        return {
            "protocol_character_total": self.native_pending_total,
            "latest_leading_term_degree":
                native["latest_leading_term_degree"],
            "latest_critical_pair_queue":
                native["latest_critical_pair_queue"],
        }


def _discovery_basenames(values: list[str] | tuple[str, ...]) -> tuple[str, ...]:
    selected = values or DEFAULT_DISCOVERY_BASENAMES
    result = []
    for value in selected:
        if (
                type(value) is not str or not value or
                value in {".", ".."} or os.path.basename(value) != value or
                _PORTABLE.fullmatch(value) is None):
            raise OperationalProgressRejected(
                "progress discovery name is not an exact basename")
        if value not in result:
            result.append(value)
    return tuple(result)


def _discover_progress_paths(
        roots: list[str],
        basenames: list[str] | tuple[str, ...] = DEFAULT_DISCOVERY_BASENAMES,
        ) -> list[str]:
    """Find selected regular logs without following directory/file symlinks."""
    selected = frozenset(_discovery_basenames(basenames))
    discovered = []
    for token in roots:
        root = os.path.abspath(token)
        try:
            root_stat = os.lstat(root)
        except OSError:
            # A task output root may legitimately appear after the watcher.
            continue
        if not stat.S_ISDIR(root_stat.st_mode) or stat.S_ISLNK(
                root_stat.st_mode):
            continue
        for directory, names, files in os.walk(root, followlinks=False):
            retained_names = []
            for name in names:
                path = os.path.join(directory, name)
                try:
                    mode = os.lstat(path).st_mode
                except OSError:
                    continue
                if stat.S_ISDIR(mode) and not stat.S_ISLNK(mode):
                    retained_names.append(name)
            names[:] = retained_names
            for name in selected.intersection(files):
                path = os.path.join(directory, name)
                try:
                    mode = os.lstat(path).st_mode
                except OSError:
                    continue
                if stat.S_ISREG(mode) and not stat.S_ISLNK(mode):
                    discovered.append(os.path.abspath(path))
    return sorted(set(discovered))


def _refresh_tails(
        tails: dict[str, _Tail], discovery_roots: list[str],
        basenames: list[str] | tuple[str, ...] = DEFAULT_DISCOVERY_BASENAMES,
        *, start_at_end: bool = False,
        ) -> None:
    for path in _discover_progress_paths(discovery_roots, basenames):
        tails.setdefault(path, _Tail(path, start_at_end=start_at_end))


def _retain_finite_progress(
        history: dict[
            tuple[str, str, str, str, str, str, int],
            list[dict[str, Any]]
        ], source: str, event: dict[str, Any]) -> None:
    """Retain one monotone finite-loop observation segment.

    This consumes only typed common-protocol fields.  It deliberately does not
    parse the human-readable message for elapsed time or completed work.
    """
    count = event["unit_count"]
    if (
            count is None or
            "elapsed_nanoseconds" not in event or
            event["state"] not in {"OBSERVED", "RETURNED"}):
        return
    key = (
        source, event["lane"], event["context"], event["phase"],
        event["unit_kind"], event["unit_id"], count)
    retained = history.setdefault(key, [])
    if retained:
        previous = retained[-1]
        if (
                event["elapsed_nanoseconds"] <=
                    previous["elapsed_nanoseconds"] or
                event["unit_ordinal"] < previous["unit_ordinal"]):
            retained[:] = []
        elif event["unit_ordinal"] == previous["unit_ordinal"]:
            retained[-1] = event
            return
    retained.append(event)
    # Preserve the first observation so that the whole-trajectory rate remains
    # whole even after bounding memory.  At a fifteen-minute reporting cadence
    # the recent tail still spans more than three weeks.  Source logs remain
    # the complete operational record.
    if len(retained) > 2048:
        del retained[1:-2047]


def _finite_rate(
        rows: list[dict[str, Any]], start_index: int) -> float | None:
    first = rows[start_index]
    last = rows[-1]
    elapsed = (
        last["elapsed_nanoseconds"] - first["elapsed_nanoseconds"])
    completed = last["unit_ordinal"] - first["unit_ordinal"]
    if elapsed <= 0 or completed <= 0:
        return None
    return completed / (elapsed / 1_000_000_000)


def _trailing_start_index(
        rows: list[dict[str, Any]], fraction: float) -> int:
    first_elapsed = rows[0]["elapsed_nanoseconds"]
    last_elapsed = rows[-1]["elapsed_nanoseconds"]
    cutoff = last_elapsed - (last_elapsed - first_elapsed) * fraction
    index = 0
    while index < len(rows) - 1 and (
            rows[index]["elapsed_nanoseconds"] < cutoff):
        index += 1
    return min(index, len(rows) - 2)


def summarize_finite_progress(
        events: list[dict[str, Any]]) -> dict[str, Any]:
    """Summarize a typed finite loop without assuming uniform unit cost."""
    if type(events) is not list or len(events) < 2:
        raise OperationalProgressRejected(
            "finite progress needs at least two observations")
    rows = list(events)
    first = rows[0]
    fields = (
        "lane", "context", "phase", "unit_kind", "unit_id", "unit_count")
    identity = tuple(first[field] for field in fields)
    count = first["unit_count"]
    if type(count) is not int or count < 1:
        raise OperationalProgressRejected(
            "finite progress has no exact positive denominator")
    for index, event in enumerate(rows):
        if tuple(event.get(field) for field in fields) != identity:
            raise OperationalProgressRejected(
                "finite progress observations cross one loop identity")
        if event.get("state") not in {"OBSERVED", "RETURNED"}:
            raise OperationalProgressRejected(
                "finite progress contains a non-observation state")
        elapsed = event.get("elapsed_nanoseconds")
        ordinal = event.get("unit_ordinal")
        if (
                type(elapsed) is not int or elapsed < 0 or
                type(ordinal) is not int or not 1 <= ordinal <= count):
            raise OperationalProgressRejected(
                "finite progress contains an invalid typed counter")
        if index and (
                elapsed <= rows[index - 1]["elapsed_nanoseconds"] or
                ordinal <= rows[index - 1]["unit_ordinal"]):
            raise OperationalProgressRejected(
                "finite progress observations are not strictly increasing")

    whole_rate = _finite_rate(rows, 0)
    half_rate = _finite_rate(
        rows, _trailing_start_index(rows, 0.5))
    quarter_rate = _finite_rate(
        rows, _trailing_start_index(rows, 0.25))
    latest = rows[-1]
    remaining = count - latest["unit_ordinal"]

    def projection(rate):
        if remaining == 0:
            return 0.0
        return None if rate is None else remaining / rate

    projections = tuple(
        value for value in map(
            projection, (whole_rate, half_rate, quarter_rate))
        if value is not None)
    return {
        "lane": latest["lane"],
        "context": latest["context"],
        "phase": latest["phase"],
        "unit_kind": latest["unit_kind"],
        "unit_id": latest["unit_id"],
        "state": latest["state"],
        "completed": latest["unit_ordinal"],
        "total": count,
        "exact_unit_fraction": latest["unit_ordinal"] / count,
        "elapsed_seconds": latest["elapsed_nanoseconds"] / 1_000_000_000,
        "observation_count": len(rows),
        "whole_rate_units_per_second": whole_rate,
        "trailing_half_rate_units_per_second": half_rate,
        "trailing_quarter_rate_units_per_second": quarter_rate,
        "whole_linear_remaining_seconds": projection(whole_rate),
        "trailing_half_linear_remaining_seconds": projection(half_rate),
        "trailing_quarter_linear_remaining_seconds": projection(quarter_rate),
        "linear_remaining_projection_low_seconds": (
            min(projections) if projections else None),
        "linear_remaining_projection_high_seconds": (
            max(projections) if projections else None),
    }


def _render_fields(prefix: str, fields: dict) -> str:
    def value(item):
        if item is None:
            return "unknown"
        if type(item) is bool:
            return str(item).lower()
        if type(item) is float:
            if not math.isfinite(item):
                raise OperationalProgressRejected("non-finite display number")
            return "%.6g" % item
        return _display_text(str(item))
    return prefix + " " + " ".join(
        key + "=" + value(item) for key, item in fields.items())


def _render_finite_trends(
        history: dict[
            tuple[str, str, str, str, str, str, int],
            list[dict[str, Any]]
        ]) -> int:
    emitted = 0
    for key, events in sorted(history.items()):
        if len(events) < 2:
            continue
        try:
            summary = summarize_finite_progress(events)
        except OperationalProgressRejected as exc:
            print(
                "finite_trend_rejected source=%s reason=%s" % (
                    _display_text(key[0]), exc),
                file=sys.stderr, flush=True)
            continue
        summary["context"] = _display_token(summary["context"])
        summary["unit_id"] = _display_token(summary["unit_id"])
        summary["observations"] = summary.pop("observation_count")
        print(_render_fields("finite_progress_trend", {
            "source": _display_source(key[0]), **summary,
            "projection_is_observational": True, "variable_unit_cost_allowed": True,
            "scientific_event": False, "process_liveness_inferred": False,
            "verdict_authority": False, "resume_authority": False,
        }), flush=True)
        emitted += 1
    return emitted


def _render_new(
        tails: list[_Tail],
        singular_history: dict[str, list[dict[str, Any]]] | None = None,
        returned_unit_ids: dict[
            tuple[str, str, str, str, str, int | None], set[str]
        ] | None = None,
        finite_history: dict[
            tuple[str, str, str, str, str, str, int],
            list[dict[str, Any]]
        ] | None = None,
        ) -> int:
    emitted = 0
    if returned_unit_ids is None:
        returned_unit_ids = {}
    for tail in tails:
        generation = tail.generation
        lines = tail.read_complete_lines()
        if generation != tail.generation:
            # A replacement log is another history, even at the same path.
            for history in (singular_history, returned_unit_ids, finite_history):
                if history is not None:
                    for key in list(history):
                        if (key if isinstance(key, str) else key[0]) == tail.path:
                            del history[key]
        for raw_line in lines:
            try:
                event = parse_event(raw_line)
            except OperationalProgressRejected as exc:
                print(
                    "progress_reader_rejected source=%s reason=%s" % (
                        _display_text(tail.path), exc),
                    file=sys.stderr, flush=True)
                continue
            if event is not None:
                group = (
                    tail.path, event["lane"], event["context"],
                    event["phase"], event["unit_kind"], event["unit_count"])
                returned = returned_unit_ids.setdefault(group, set())
                if event["state"] == "RETURNED":
                    returned.add(event["unit_id"])
                print(
                    render_event(
                        event, tail.path, returned_units=len(returned)),
                    flush=True)
                if singular_history is not None:
                    try:
                        observation = \
                            SINGULAR_TELEMETRY.observation_from_progress_event(
                                event)
                    except SINGULAR_TELEMETRY.SingularTelemetryRejected as exc:
                        print(
                            "singular_progress_rejected source=%s reason=%s" % (
                                _display_text(tail.path), exc),
                            file=sys.stderr, flush=True)
                    else:
                        if (observation is not None or
                                "singular_exact_gb_stage" in event):
                            retained = singular_history.setdefault(tail.path, [])
                            retained.append(event)
                            # More than 2,048 half-hour observations is over
                            # six weeks of history.  Keep terminal memory
                            # bounded; the source JSONL remains the durable
                            # operational trace.
                            del retained[:-2048]
                if finite_history is not None:
                    _retain_finite_progress(
                        finite_history, tail.path, event)
                emitted += 1
    return emitted


def _render_singular_trends(
        singular_history: dict[str, list[dict[str, Any]]],
        window_seconds: int = 2 * 60 * 60) -> int:
    emitted = 0
    for source, events in sorted(singular_history.items()):
        try:
            analysis = _analyze_events(
                events, path=source, mtime_ns=os.stat(source).st_mtime_ns,
                windows_seconds=(window_seconds,))
            print(render_analysis(
                "singular_trend source=" + _display_source(source), analysis),
                flush=True)
        except (OSError, OperationalProgressRejected,
                SINGULAR_TELEMETRY.SingularTelemetryRejected) as exc:
            print("singular_trend_rejected source=%s reason=%s" %
                  (_display_text(source), exc), file=sys.stderr, flush=True)
            continue
        emitted += 1
    return emitted


def _render_pending_singular_streams(
        tails: list[_Tail],
        history: dict[str, tuple[int, float, int]],
        *, now_monotonic: float | None = None,
        ) -> int:
    """Render bounded snapshots of identifiable unterminated native lines.

    Singular may stream a standard-basis trace for hours before terminating
    its one physical line.  The complete-line parser must continue to defer
    that line, but the terminal can still expose honest byte growth and the
    documented tokens present in its bounded tail.  No process state,
    completion denominator, or ETA is inferred here.
    """
    snapshots = []
    for tail in tails:
        snapshot = tail.pending_singular_snapshot()
        if snapshot is None:
            continue
        snapshots.append((tail, snapshot))
    active_sources = {tail.path for tail, _snapshot in snapshots}
    for source in set(history).difference(active_sources):
        del history[source]
    if not snapshots:
        return 0

    now = time.monotonic() if now_monotonic is None else now_monotonic
    emitted = 0
    for tail, snapshot in snapshots:
        total = snapshot["protocol_character_total"]
        previous = history.get(tail.path)
        if previous is not None and previous[2] != tail.generation:
            previous = None
        delta = total if previous is None else max(0, total - previous[0])
        window = None if previous is None else max(0.0, now - previous[1])
        rate = (
            None if window is None or window == 0 else delta / window)
        try:
            log_age = max(0.0, time.time() - os.lstat(tail.path).st_mtime)
        except OSError:
            log_age = None
        state = "INITIAL_SNAPSHOT" if previous is None else (
            "ADVANCING" if delta > 0 else "NO_BYTE_GROWTH")
        print(
            "singular_native_partial source=%s state=%s "
            "protocol_chars=%d delta_since_report=%d "
            "sample_window_seconds=%s chars_per_second=%s "
            "latest_leading_term_degree=%s "
            "latest_critical_pair_queue=%s log_age_seconds=%s "
            "complete_line=false raw_retained=true "
            "scientific_event=false process_liveness_inferred=false "
            "completion_fraction=unknown eta=unknown" % (
                _display_source(tail.path), state, total, delta,
                window, rate,
                snapshot["latest_leading_term_degree"],
                snapshot["latest_critical_pair_queue"], log_age),
            flush=True)
        history[tail.path] = (total, now, tail.generation)
        emitted += 1
    return emitted


def _events(raw: bytes) -> tuple[list[dict], bool]:
    pieces = raw.splitlines(keepends=True)
    incomplete_tail = bool(pieces and not pieces[-1].endswith(b"\n"))
    if incomplete_tail:
        pieces.pop()
    events = []
    for line in pieces:
        try:
            event = parse_event(line)
        except OperationalProgressRejected as exc:
            raise OperationalProgressRejected(
                "Singular progress contains a malformed contract line") from exc
        if event is not None:
            events.append(event)
    return events, incomplete_tail


def _native_observation_count(events: list[dict]) -> int:
    count = 0
    for event in events:
        try:
            observation = SINGULAR_TELEMETRY.observation_from_progress_event(event)
        except SINGULAR_TELEMETRY.SingularTelemetryRejected as exc:
            raise OperationalProgressRejected(
                "Singular native observation is malformed") from exc
        if observation is not None:
            count += 1
    return count


def _latest_worker_stage(events: list[dict]) -> dict | None:
    latest = None
    latest_position = None
    for event in events:
        document = event.get("singular_exact_gb_stage")
        if document is None:
            continue
        try:
            stage = SINGULAR_TELEMETRY.stage_payload_from_event(document)
        except SINGULAR_TELEMETRY.SingularTelemetryRejected as exc:
            raise OperationalProgressRejected(
                "Singular worker stage is malformed") from exc
        elapsed = event.get("elapsed_nanoseconds")
        ordinal = event.get("event_ordinal")
        if (
                type(elapsed) is not int or elapsed < 0 or
                type(ordinal) is not int or ordinal < 1):
            raise OperationalProgressRejected(
                "Singular worker stage position is malformed")
        position = (elapsed, ordinal)
        if latest_position is not None and position <= latest_position:
            raise OperationalProgressRejected(
                "Singular worker stages are not strictly increasing")
        latest_position = position
        latest = {
            "elapsed_nanoseconds": elapsed,
            "event_ordinal": ordinal,
            "stage": stage,
        }
    return latest


def analyze_file(path: str, *, windows_seconds=(1800, 7200, 21600),
                 now_nanoseconds: int | None = None) -> dict:
    raw, mtime_ns = _read_regular(path)
    events, incomplete_tail = _events(raw)
    return {
        **_analyze_events(events, path=path, mtime_ns=mtime_ns,
                          windows_seconds=windows_seconds,
                          now_nanoseconds=now_nanoseconds),
        "source_byte_count": len(raw),
        "source_incomplete_tail_ignored": incomplete_tail,
    }


def _analyze_events(events, *, path, mtime_ns, windows_seconds,
                    now_nanoseconds=None) -> dict:
    if (not isinstance(windows_seconds, tuple) or not windows_seconds or
            any(type(value) is not int or value <= 0 for value in windows_seconds) or
            tuple(sorted(set(windows_seconds))) != windows_seconds):
        raise OperationalProgressRejected("invalid analysis windows")
    native_observation_count = _native_observation_count(events)
    latest_worker_stage = _latest_worker_stage(events)
    summaries = []
    if native_observation_count:
        for seconds in windows_seconds:
            try:
                summary = SINGULAR_TELEMETRY.summarize_events(
                    events, window_seconds=seconds)
            except SINGULAR_TELEMETRY.SingularTelemetryRejected as exc:
                raise OperationalProgressRejected(str(exc)) from exc
            summaries.append({
                "requested_window_seconds": seconds, **summary})
    observed_now = time.time_ns() if now_nanoseconds is None else now_nanoseconds
    if type(observed_now) is not int or observed_now < mtime_ns:
        raise OperationalProgressRejected(
            "Singular analysis observation clock precedes its input")
    source_age_seconds = (observed_now - mtime_ns) / 1_000_000_000
    stale_after_seconds = (
        SINGULAR_STALE_AFTER_SECONDS if not summaries else
        max(SINGULAR_STALE_AFTER_SECONDS,
            summaries[-1]["suggested_stale_after_seconds"]))
    source_freshness = (
        "FRESH" if source_age_seconds <= stale_after_seconds else
        "STALE_REQUIRES_EXTERNAL_LIVENESS_CHECK")
    worker_advanced_since_native = None
    if summaries and latest_worker_stage is not None:
        worker_advanced_since_native = (
            latest_worker_stage["elapsed_nanoseconds"] >
            summaries[0]["latest_elapsed_nanoseconds"])
    return {
        "schema": "singular-persisted-progress-analysis@v1-candidate",
        "source_path": os.path.abspath(path),
        "source_age_seconds": source_age_seconds,
        "source_stale_after_seconds": stale_after_seconds,
        "source_freshness": source_freshness,
        "analysis_state": (
            "NATIVE_PROGRESS_OBSERVED" if native_observation_count else
            "NO_NATIVE_OBSERVATIONS"),
        "source_event_count": len(events),
        "native_observation_count": native_observation_count,
        "latest_worker_stage": latest_worker_stage,
        "worker_advanced_since_native": worker_advanced_since_native,
        "process_liveness_inferred": False,
        "summaries": summaries,
        "completion_fraction": None,
        "eta_seconds": None,
        "scientific_authority": False,
        "execution_authority": False,
        "resume_authority": False,
        "standalone_authority": False,
    }


def _read_calibrations(paths: list[str]) -> list[dict]:
    rows = []
    for path in paths:
        raw, _mtime_ns = _read_regular(path)
        pieces = raw.splitlines(keepends=True)
        if pieces and not pieces[-1].endswith(b"\n"):
            raise OperationalProgressRejected(
                "Singular calibration file has an incomplete final row")
        for line in pieces:
            try:
                document = loads_exact_json_bytes(line[:-1])
                rows.append(
                    SINGULAR_TELEMETRY.validate_terminal_calibration(document))
            except (
                    OperationalProgressRejected,
                    SINGULAR_TELEMETRY.SingularTelemetryRejected) as exc:
                raise OperationalProgressRejected(
                    "Singular calibration row is invalid") from exc
    return rows


def _assignment(token: str) -> tuple[str, str]:
    if "=" not in token:
        raise OperationalProgressRejected(
            "Singular progress input must be NAME=PATH")
    name, path = token.split("=", 1)
    if not name or _PORTABLE.fullmatch(name) is None or not path:
        raise OperationalProgressRejected(
            "Singular progress input name or path is invalid")
    return name, path


def render_analysis(name: str, analysis: dict) -> str:
    worker = analysis.get("latest_worker_stage") or {}
    summaries = analysis["summaries"]
    current = summaries[min(1, len(summaries) - 1)] if summaries else {}
    estimate = analysis.get("empirical_eta") or {}
    fields = {
        "native_state": current.get("trend_state", "NO_NATIVE_OBSERVATIONS"),
        "confidence": current.get("trend_confidence", "NONE"),
        "queue": current.get("latest_critical_pair_queue"),
        "queue_slope_per_hour": current.get("critical_pair_queue_slope_per_hour"),
        "basis_per_second": current.get("new_standard_basis_elements_per_second"),
        "zero_reductions_per_second": current.get("reductions_to_zero_per_second"),
        "worker_advanced_since_native": analysis["worker_advanced_since_native"],
        "source_events": analysis["source_event_count"],
        "native_observations": analysis["native_observation_count"],
        "log_age_seconds": analysis["source_age_seconds"],
        "stale_after_seconds": analysis["source_stale_after_seconds"],
        "freshness": analysis["source_freshness"],
        "process_liveness_inferred": False,
        "completion_fraction": None,
        "eta_seconds": estimate.get("eta_seconds"),
        "eta_kind": estimate.get("estimate_kind", "UNAVAILABLE"),
    }
    for prefix, stage in (("current_stage", worker.get("stage")),
                          ("native_stage", current.get("stage"))):
        stage = stage or {}
        fields[prefix] = stage.get("stage")
        # Keep the stage's own counters adjacent and explicitly labelled.
        for key in ("iteration", "selected", "remaining", "basis_size"):
            fields[prefix + "_" + key] = stage.get(key)
    return _render_fields(name, fields)


def _analyze(arguments, parser) -> int:
    try:
        assignments = [_assignment(token) for token in arguments.files]
        names = [name for name, _ in assignments]
        if len(set(names)) != len(names):
            raise OperationalProgressRejected(
                "Singular progress input names are duplicated")
        analyses = {
            name: analyze_file(path) for name, path in assignments
        }
        configurations = dict(
            _assignment(token) for token in arguments.configuration)
        if set(configurations) - set(names):
            raise OperationalProgressRejected(
                "Singular configuration names do not match an input")
        calibrations = _read_calibrations(arguments.calibration)
        for name, analysis in analyses.items():
            configuration_id = configurations.get(name)
            if not analysis["summaries"]:
                analysis["empirical_eta"] = {
                    "estimate_kind": "UNAVAILABLE",
                    "eta_seconds": None,
                    "matching_terminal_sample_count": 0,
                    "boundary": (
                        "no Singular native observation exists for this "
                        "input"),
                }
            elif configuration_id is None:
                analysis["empirical_eta"] = {
                    "estimate_kind": "UNAVAILABLE",
                    "eta_seconds": None,
                    "matching_terminal_sample_count": 0,
                    "boundary": "no exact configuration ID was supplied",
                }
            else:
                analysis["empirical_eta"] = SINGULAR_TELEMETRY.empirical_eta(
                    analysis["summaries"][1],
                    configuration_id=configuration_id,
                    terminal_calibrations=calibrations)
        current_summaries = {
            name: analysis["summaries"][1]
            for name, analysis in analyses.items()
            if analysis["summaries"]
        }
        if current_summaries:
            comparison = SINGULAR_TELEMETRY.compare_summaries(current_summaries)
        else:
            comparison = {
                "schema":
                    "singular-operational-strategy-comparison@v1-candidate",
                "rows": [],
                "winner": None,
                "winner_boundary": (
                    "no strategy has a native observation, comparable "
                    "terminal run, or completion-time basis"),
                **dict.fromkeys(_FALSE_AUTHORITIES, False),
            }
        native_inputs = sorted(current_summaries)
        no_native_inputs = sorted(set(names) - set(current_summaries))
    except (
            OperationalProgressRejected,
            SINGULAR_TELEMETRY.SingularTelemetryRejected) as exc:
        parser.error(str(exc))
    if arguments.json:
        document = {
            "schema": "singular-progress-comparison-report@v1-candidate",
            "analyses": analyses,
            "comparison": comparison,
            "native_observation_inputs": native_inputs,
            "no_native_observation_inputs": no_native_inputs,
            **dict.fromkeys(_FALSE_AUTHORITIES, False),
        }
        print(json.dumps(
            document, allow_nan=False, ensure_ascii=False, sort_keys=True,
            separators=(",", ":")))
    else:
        for name in names:
            print(render_analysis(name, analyses[name]))
        print(
            "strategy_winner=unknown boundary=no-comparable-terminal-runs "
            "native_observation_inputs=%s "
            "no_native_observation_inputs=%s" % (
                ",".join(native_inputs) or "none",
                ",".join(no_native_inputs) or "none"))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", help="JSONL sidecar or stderr log")
    parser.add_argument(
        "--discover-under", action="append", default=[], metavar="OUTPUT_ROOT",
        help=(
            "read-only discovery of selected progress logs below an output "
            "root, including roots or logs created after startup"))
    parser.add_argument(
        "--discover-name", action="append", default=[], metavar="BASENAME",
        help=(
            "exact progress-log basename to discover; repeat for multiple "
            "claim-specific logs (default: the standard producer, primary, "
            "independent-replay, and differential progress logs)"))
    parser.add_argument(
        "--follow", action="store_true",
        help="continue reading appended complete lines")
    parser.add_argument(
        "--start-at-end", action="store_true",
        help=(
            "with --follow, ignore bytes already present at startup; files "
            "discovered later are read from their beginning"))
    parser.add_argument(
        "--stable-seconds", type=float,
        help=(
            "with --follow, emit a stable summary after this quiet interval; "
            "with --singular-trends or --finite-trends, also emit periodic "
            "trend summaries at this task-chosen interval"))
    parser.add_argument(
        "--poll-seconds", type=float, default=1.0,
        help="silent file polling interval (default: 1 second)")
    parser.add_argument(
        "--singular-trends", action="store_true",
        help=(
            "retain native Singular observations in bounded process memory "
            "and render a two-hour trend plus any identifiable partial "
            "native-stream snapshot at each stable report"))
    parser.add_argument(
        "--finite-trends", action="store_true",
        help=(
            "retain typed elapsed-time observations for exact finite loops "
            "and render whole/trailing-half/trailing-quarter linear "
            "projections without assuming uniform unit cost"))
    parser.add_argument("--analyze", action="store_true",
                        help="analyze persisted NAME=PATH traces instead of following")
    parser.add_argument("--json", action="store_true",
                        help="with --analyze, emit the full multi-window report")
    parser.add_argument("--configuration", action="append", default=[], metavar="NAME=ID",
                        help="with --analyze, match an exact runtime configuration")
    parser.add_argument("--calibration", action="append", default=[], metavar="JSONL",
                        help="with --analyze, read terminal runtime calibrations")
    arguments = parser.parse_args(argv)
    if arguments.analyze:
        if (not arguments.files or arguments.follow or arguments.discover_under or
                arguments.discover_name or arguments.start_at_end or
                arguments.stable_seconds is not None or arguments.singular_trends or
                arguments.finite_trends):
            parser.error("--analyze requires named files, without follow/discovery options")
        return _analyze(arguments, parser)
    if arguments.json or arguments.configuration or arguments.calibration:
        parser.error("--json, --configuration and --calibration require --analyze")
    if not math.isfinite(arguments.poll_seconds) or arguments.poll_seconds <= 0:
        parser.error("--poll-seconds must be positive")
    if arguments.follow and (
            arguments.stable_seconds is None or
            not math.isfinite(arguments.stable_seconds) or
            arguments.stable_seconds <= 0):
        parser.error(
            "--follow requires a positive task-chosen --stable-seconds")
    if not arguments.follow and arguments.stable_seconds is not None:
        parser.error("--stable-seconds is meaningful only with --follow")
    if arguments.start_at_end and not arguments.follow:
        parser.error("--start-at-end requires --follow")
    if not arguments.files and not arguments.discover_under:
        parser.error("provide a progress file or --discover-under output root")
    if arguments.discover_name and not arguments.discover_under:
        parser.error("--discover-name requires --discover-under")
    try:
        discovery_basenames = _discovery_basenames(arguments.discover_name)
    except OperationalProgressRejected as exc:
        parser.error(str(exc))

    tails = {
        os.path.abspath(path): _Tail(
            path, start_at_end=arguments.start_at_end)
        for path in arguments.files}
    singular_history = {} if arguments.singular_trends else None
    singular_pending_history = {} if arguments.singular_trends else None
    finite_history = {} if arguments.finite_trends else None
    returned_unit_ids = {}
    _refresh_tails(
        tails, arguments.discover_under, discovery_basenames,
        start_at_end=arguments.start_at_end)
    _render_new(
        list(tails.values()), singular_history, returned_unit_ids,
        finite_history)
    if singular_history is not None:
        _render_singular_trends(singular_history)
        _render_pending_singular_streams(
            list(tails.values()), singular_pending_history)
    if finite_history is not None:
        _render_finite_trends(finite_history)
    if not arguments.follow:
        return 0
    last_visible = time.monotonic()
    last_trend_report = last_visible
    try:
        while True:
            time.sleep(arguments.poll_seconds)
            _refresh_tails(
                tails, arguments.discover_under, discovery_basenames)
            emitted = _render_new(
                list(tails.values()), singular_history, returned_unit_ids,
                finite_history)
            now = time.monotonic()
            if emitted:
                last_visible = now
            if ((
                    singular_history is not None or
                    finite_history is not None) and
                    now - last_trend_report >= arguments.stable_seconds):
                singular_trend_count = (
                    0 if singular_history is None else
                    _render_singular_trends(singular_history))
                pending_count = (
                    0 if singular_history is None else
                    _render_pending_singular_streams(
                        list(tails.values()), singular_pending_history,
                        now_monotonic=now))
                finite_trend_count = (
                    0 if finite_history is None else
                    _render_finite_trends(finite_history))
                print(
                    "operational_progress_periodic singular_trends=%s "
                    "singular_trend_summaries=%d pending_streams=%d "
                    "finite_trends=%s finite_trend_summaries=%d sources=%d "
                    "discovery_roots=%d" % (
                        str(singular_history is not None).lower(),
                        singular_trend_count, pending_count,
                        str(finite_history is not None).lower(),
                        finite_trend_count, len(tails),
                        len(arguments.discover_under)),
                    flush=True)
                last_trend_report = now
                if pending_count:
                    last_visible = now
            if (
                    not emitted and
                    now - last_visible >= arguments.stable_seconds):
                print(
                    "operational_progress_stable no_new_complete_events "
                    "sources=%d discovery_roots=%d" % (
                        len(tails), len(arguments.discover_under)),
                    flush=True)
                last_visible = time.monotonic()
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
