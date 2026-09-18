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
"""

from __future__ import annotations

import argparse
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


class _Tail:
    def __init__(self, path: str, *, start_at_end: bool = False):
        self.path = os.path.abspath(path)
        self.offset = 0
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

    def read_complete_lines(self) -> list[bytes]:
        descriptor = None
        try:
            observed = os.lstat(self.path)
            if (not stat.S_ISREG(observed.st_mode) or
                    stat.S_ISLNK(observed.st_mode)):
                return []
            descriptor = os.open(
                self.path,
                os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
            opened = os.fstat(descriptor)
            if (
                    not stat.S_ISREG(opened.st_mode) or
                    (opened.st_dev, opened.st_ino) !=
                    (observed.st_dev, observed.st_ino)):
                os.close(descriptor)
                return []
            size = opened.st_size
            if size < self.offset:
                self.offset = 0
                self.pending = b""
                self.native_pending_total = 0
                self.native_pending_tail = b""
            with os.fdopen(descriptor, "rb") as handle:
                descriptor = None
                handle.seek(self.offset)
                chunk = handle.read()
                self.offset = handle.tell()
        except OSError:
            if descriptor is not None:
                try:
                    os.close(descriptor)
                except OSError:
                    pass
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


def _trend_number(value: float | None) -> str:
    return "unknown" if value is None else "%.6g" % value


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
        print(
            "finite_progress_trend source=%s lane=%s context=%s phase=%s "
            "unit_kind=%s unit_id=%s state=%s completed=%d total=%d "
            "exact_unit_fraction=%.8f elapsed_seconds=%.3f "
            "observations=%d whole_rate_units_per_second=%s "
            "trailing_half_rate_units_per_second=%s "
            "trailing_quarter_rate_units_per_second=%s "
            "whole_linear_remaining_seconds=%s "
            "trailing_half_linear_remaining_seconds=%s "
            "trailing_quarter_linear_remaining_seconds=%s "
            "linear_remaining_projection_low_seconds=%s "
            "linear_remaining_projection_high_seconds=%s "
            "projection_is_observational=true variable_unit_cost_allowed=true "
            "scientific_event=false process_liveness_inferred=false "
            "verdict_authority=false resume_authority=false" % (
                _display_source(key[0]), summary["lane"],
                _display_token(summary["context"]), summary["phase"],
                summary["unit_kind"], _display_token(summary["unit_id"]),
                summary["state"], summary["completed"], summary["total"],
                summary["exact_unit_fraction"], summary["elapsed_seconds"],
                summary["observation_count"],
                _trend_number(summary["whole_rate_units_per_second"]),
                _trend_number(
                    summary["trailing_half_rate_units_per_second"]),
                _trend_number(
                    summary["trailing_quarter_rate_units_per_second"]),
                _trend_number(summary["whole_linear_remaining_seconds"]),
                _trend_number(
                    summary["trailing_half_linear_remaining_seconds"]),
                _trend_number(
                    summary["trailing_quarter_linear_remaining_seconds"]),
                _trend_number(
                    summary["linear_remaining_projection_low_seconds"]),
                _trend_number(
                    summary["linear_remaining_projection_high_seconds"])),
            flush=True)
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
        for raw_line in tail.read_complete_lines():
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
                        if observation is not None:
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
        window_seconds: int = 2 * 60 * 60,
        ) -> int:
    emitted = 0
    for source, events in sorted(singular_history.items()):
        try:
            summary = SINGULAR_TELEMETRY.summarize_events(
                events, window_seconds=window_seconds)
        except SINGULAR_TELEMETRY.SingularTelemetryRejected as exc:
            print(
                "singular_trend_rejected source=%s reason=%s" % (
                    _display_text(source), exc),
                file=sys.stderr, flush=True)
            continue
        stage = summary["stage"] or {}
        try:
            source_age_seconds = max(
                0.0, time.time() - os.lstat(source).st_mtime)
        except OSError:
            source_age_seconds = None
        stale_after_seconds = max(
            SINGULAR_STALE_AFTER_SECONDS,
            summary["suggested_stale_after_seconds"])
        freshness = (
            "UNKNOWN" if source_age_seconds is None else
            "FRESH" if source_age_seconds <= stale_after_seconds else
            "STALE_REQUIRES_EXTERNAL_LIVENESS_CHECK")
        print(
            "singular_trend source=%s state=%s confidence=%s "
            "window_seconds=%d stage=%s iteration=%s selected=%s "
            "remaining=%s basis=%s queue=%s queue_slope_per_hour=%s "
            "basis_per_second=%s zero_reductions_per_second=%s "
            "log_age_seconds=%s stale_after_seconds=%s freshness=%s "
            "process_liveness_inferred=false "
            "completion_fraction=unknown eta=unknown" % (
                _display_source(source), summary["trend_state"],
                summary["trend_confidence"], window_seconds,
                stage.get("stage", "unknown"),
                stage.get("iteration", "unknown"),
                stage.get("selected", "unknown"),
                stage.get("remaining", "unknown"),
                stage.get("basis_size", "unknown"),
                summary["latest_critical_pair_queue"],
                summary["critical_pair_queue_slope_per_hour"],
                summary["new_standard_basis_elements_per_second"],
                summary["reductions_to_zero_per_second"],
                source_age_seconds, stale_after_seconds, freshness),
            flush=True)
        emitted += 1
    return emitted


def _render_pending_singular_streams(
        tails: list[_Tail],
        history: dict[str, tuple[int, float]],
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
        history[tail.path] = (total, now)
        emitted += 1
    return emitted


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
    arguments = parser.parse_args(argv)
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
