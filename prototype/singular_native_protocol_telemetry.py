"""Verdict-inert Singular native-protocol telemetry and trend analysis.

Singular's standard-basis protocol reports useful internal activity but no
fixed terminal work denominator.  This module turns those observations into a
strict, typed operational record and derives rolling trends without inventing
a completion percentage or ETA.

The module never launches Singular, changes a solver option, reads a category
result, or grants scientific/execution/resume authority.  It accepts both the
typed observation emitted by current producers and the legacy human-readable
message retained by already-running campaigns.
"""

from __future__ import annotations

import json
import math
import re
from typing import Any, Iterable, Mapping


OBSERVATION_SCHEMA = "singular-native-protocol-observation@v1-candidate"
STAGE_SCHEMA = "singular-exact-gb-stage@v1-candidate"
SUMMARY_SCHEMA = "singular-operational-trend-summary@v1-candidate"
CALIBRATION_SCHEMA = "singular-terminal-runtime-calibration@v1-candidate"
STAGE_PREFIX = "AUTOTQFT_SINGULAR_PROGRESS "

_FALSE_AUTHORITIES = (
    "scientific_authority",
    "execution_authority",
    "resume_authority",
    "standalone_authority",
)
_NONNEGATIVE_FIELDS = (
    "protocol_character_delta",
    "protocol_character_total",
    "new_standard_basis_elements_delta",
    "reductions_to_zero_delta",
    "postponed_reductions_delta",
    "hilbert_criteria_delta",
)
_OPTIONAL_NONNEGATIVE_FIELDS = (
    "latest_leading_term_degree",
    "latest_critical_pair_queue",
)
_STAGE_FIELDS = (
    "iteration",
    "selected",
    "basis_size",
    "remaining",
)
_MESSAGE_PREFIX = re.compile(
    r"^Singular native protocol advanced by (?P<char_delta>\d+) "
    r"characters to (?P<char_total>\d+) total since its last complete line; "
    r"internal events since last report: "
    r"new_standard_basis_elements=(?P<basis_delta>\d+), "
    r"reductions_to_zero=(?P<zero_delta>\d+), "
    r"postponed_reductions=(?P<postponed_delta>\d+), "
    r"hilbert_criteria=(?P<hilbert_delta>\d+)")
_DEGREE = re.compile(r"(?:^|; )latest leading-term degree=(\d+)(?:;|$)")
_QUEUE = re.compile(r"(?:^|; )latest critical-pair queue=(\d+)(?:;|$)")
_STAGE = re.compile(
    r"^(?P<system>pentagon|hexagon): exact GB "
    r"(?P<stage>[A-Za-z0-9_]+) "
    r"iteration=(?P<iteration>\d+) selected=(?P<selected>\d+) "
    r"basis=(?P<basis_size>\d+) remaining=(?P<remaining>\d+)"
    r"(?P<details>.*)$")
_DETAIL = re.compile(r" ([A-Za-z][A-Za-z0-9_]*)=([^ ]+)")
_PORTABLE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:@/+>\-]*\Z")
_NATIVE_TOKEN = re.compile(
    r"\{\d+\}|<\d+>|\[\d+:\d+\]|H\(\d+\)|\(S:\d+\)|\(\d+\)|"
    r"M\[\d+,[be]*\d+\]|[s\-.hbe]|\d+")


class SingularTelemetryRejected(ValueError):
    """One operational observation is malformed or overclaims authority."""


def _exact_nonnegative(value: Any, field: str) -> int:
    if type(value) is not int or value < 0:
        raise SingularTelemetryRejected(
            "Singular telemetry field is not a nonnegative integer: " + field)
    return value


def _exact_optional_nonnegative(value: Any, field: str) -> int | None:
    if value is None:
        return None
    return _exact_nonnegative(value, field)


def _stage_document(
        *, stage: str, iteration: int, selected: int, basis_size: int,
        remaining: int, details: Mapping[str, Any] | None = None,
        ) -> dict[str, Any]:
    if type(stage) is not str or _PORTABLE.fullmatch(stage) is None:
        raise SingularTelemetryRejected("Singular stage name is not portable")
    document: dict[str, Any] = {
        "stage": stage,
        "iteration": _exact_nonnegative(iteration, "iteration"),
        "selected": _exact_nonnegative(selected, "selected"),
        "basis_size": _exact_nonnegative(basis_size, "basis_size"),
        "remaining": _exact_nonnegative(remaining, "remaining"),
    }
    normalized_details = {}
    for key, value in (details or {}).items():
        if type(key) is not str or _PORTABLE.fullmatch(key) is None:
            raise SingularTelemetryRejected(
                "Singular stage detail name is not portable")
        # Progress events are persisted with autotqft-exact-json@v1, whose
        # value language deliberately excludes floating point.  Accepting a
        # float here would let parsing succeed and then disable the best-effort
        # JSONL observer at its canonical-write boundary.  Durations therefore
        # travel as exact integer nanoseconds.
        if type(value) not in (str, int, bool):
            raise SingularTelemetryRejected(
                "Singular stage detail has an unsupported value")
        normalized_details[key] = value
    document["details"] = dict(sorted(normalized_details.items()))
    return document


def build_stage_event(
        *, stage: str, iteration: int, selected: int, basis_size: int,
        remaining: int, details: Mapping[str, Any] | None = None,
        ) -> dict[str, Any]:
    """Build one structured exact-GB outer-stage event."""
    stage_document = _stage_document(
        stage=stage, iteration=iteration, selected=selected,
        basis_size=basis_size, remaining=remaining, details=details)
    return {
        "schema": STAGE_SCHEMA,
        **stage_document,
        "scientific_authority": False,
        "execution_authority": False,
        "resume_authority": False,
        "standalone_authority": False,
    }


def validate_stage_event(document: Mapping[str, Any]) -> dict[str, Any]:
    required = {
        "schema", "stage", *_STAGE_FIELDS, "details", *_FALSE_AUTHORITIES,
    }
    if type(document) is not dict or set(document) != required:
        raise SingularTelemetryRejected("Singular stage event fields changed")
    if document["schema"] != STAGE_SCHEMA:
        raise SingularTelemetryRejected("Singular stage event schema changed")
    if any(document[field] is not False for field in _FALSE_AUTHORITIES):
        raise SingularTelemetryRejected("Singular stage event acquired authority")
    result = build_stage_event(
        stage=document["stage"], iteration=document["iteration"],
        selected=document["selected"], basis_size=document["basis_size"],
        remaining=document["remaining"], details=document["details"])
    input_total = result["details"].get("input_total")
    resolved_count = result["details"].get("resolved_count")
    if input_total is not None:
        _exact_nonnegative(input_total, "input_total")
        if input_total < result["selected"] + result["remaining"]:
            raise SingularTelemetryRejected(
                "Singular stage input total is below selected plus remaining")
    if resolved_count is not None:
        _exact_nonnegative(resolved_count, "resolved_count")
        if input_total is None or (
                result["selected"] + result["remaining"] + resolved_count !=
                input_total):
            raise SingularTelemetryRejected(
                "Singular stage generator accounting does not close")
    return result


def stage_payload_from_event(document: Mapping[str, Any]) -> dict[str, Any]:
    """Return the stage subset embedded in a native observation."""
    validated = validate_stage_event(document)
    return {
        field: validated[field]
        for field in ("stage", *_STAGE_FIELDS, "details")
    }


def parse_stage_protocol_line(line: str) -> dict[str, Any] | None:
    """Parse one complete Julia-to-controller structured stage line."""
    if type(line) is not str:
        raise SingularTelemetryRejected("Singular stage protocol line is not text")
    if not line.startswith(STAGE_PREFIX):
        return None

    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise SingularTelemetryRejected(
                    "Singular stage protocol repeats a JSON field")
            result[key] = value
        return result

    def reject_constant(value):
        raise SingularTelemetryRejected(
            "Singular stage protocol uses a non-finite constant: " + value)

    payload = line[len(STAGE_PREFIX):]
    try:
        document = json.loads(
            payload, object_pairs_hook=unique, parse_constant=reject_constant)
        canonical = json.dumps(
            document, allow_nan=False, ensure_ascii=False, sort_keys=True,
            separators=(",", ":"))
    except SingularTelemetryRejected:
        raise
    except (json.JSONDecodeError, TypeError, ValueError, UnicodeError) as exc:
        raise SingularTelemetryRejected(
            "Singular stage protocol is not exact JSON") from exc
    if canonical != payload:
        raise SingularTelemetryRejected(
            "Singular stage protocol is not canonical JSON")
    return validate_stage_event(document)


def build_observation(
        *, protocol_character_delta: int, protocol_character_total: int,
        new_standard_basis_elements_delta: int,
        reductions_to_zero_delta: int,
        postponed_reductions_delta: int, hilbert_criteria_delta: int,
        latest_leading_term_degree: int | None,
        latest_critical_pair_queue: int | None,
        stage: Mapping[str, Any] | None,
        ) -> dict[str, Any]:
    """Build and validate one typed, zero-authority native observation."""
    document = {
        "schema": OBSERVATION_SCHEMA,
        "protocol_character_delta": protocol_character_delta,
        "protocol_character_total": protocol_character_total,
        "new_standard_basis_elements_delta":
            new_standard_basis_elements_delta,
        "reductions_to_zero_delta": reductions_to_zero_delta,
        "postponed_reductions_delta": postponed_reductions_delta,
        "hilbert_criteria_delta": hilbert_criteria_delta,
        "latest_leading_term_degree": latest_leading_term_degree,
        "latest_critical_pair_queue": latest_critical_pair_queue,
        "stage": None if stage is None else dict(stage),
        "scientific_authority": False,
        "execution_authority": False,
        "resume_authority": False,
        "standalone_authority": False,
    }
    return validate_observation(document)


def validate_observation(document: Mapping[str, Any]) -> dict[str, Any]:
    """Validate and copy one typed native observation."""
    required = {
        "schema", *_NONNEGATIVE_FIELDS, *_OPTIONAL_NONNEGATIVE_FIELDS,
        "stage", *_FALSE_AUTHORITIES,
    }
    if type(document) is not dict or set(document) != required:
        raise SingularTelemetryRejected(
            "Singular native observation fields changed")
    if document["schema"] != OBSERVATION_SCHEMA:
        raise SingularTelemetryRejected(
            "Singular native observation schema changed")
    if any(document[field] is not False for field in _FALSE_AUTHORITIES):
        raise SingularTelemetryRejected(
            "Singular native observation acquired authority")
    result = {
        "schema": OBSERVATION_SCHEMA,
        **{
            field: _exact_nonnegative(document[field], field)
            for field in _NONNEGATIVE_FIELDS
        },
        **{
            field: _exact_optional_nonnegative(document[field], field)
            for field in _OPTIONAL_NONNEGATIVE_FIELDS
        },
        **{field: False for field in _FALSE_AUTHORITIES},
    }
    raw_stage = document["stage"]
    if raw_stage is None:
        result["stage"] = None
    else:
        if type(raw_stage) is not dict or set(raw_stage) != {
                "stage", *_STAGE_FIELDS, "details"}:
            raise SingularTelemetryRejected(
                "Singular native stage fields changed")
        result["stage"] = _stage_document(
            stage=raw_stage["stage"],
            iteration=raw_stage["iteration"],
            selected=raw_stage["selected"],
            basis_size=raw_stage["basis_size"],
            remaining=raw_stage["remaining"],
            details=raw_stage["details"])
    # The total counts characters since the last complete protocol line.  It
    # cannot be smaller than the newly observed suffix in the same snapshot.
    if result["protocol_character_total"] < result[
            "protocol_character_delta"]:
        raise SingularTelemetryRejected(
            "Singular native character total is below its delta")
    return json.loads(json.dumps(result, sort_keys=True, separators=(",", ":")))


def _parse_detail_value(value: str) -> Any:
    if value.isdigit():
        return int(value)
    if value.endswith("s"):
        try:
            seconds = float(value[:-1])
        except ValueError:
            pass
        else:
            if math.isfinite(seconds) and seconds >= 0:
                return seconds
    return value


def parse_stage_message(message: str | None) -> dict[str, Any] | None:
    """Parse one complete exact-GB stage line emitted by Solve.jl."""
    if message is None:
        return None
    if type(message) is not str:
        raise SingularTelemetryRejected("Singular stage message is not text")
    stage_match = _STAGE.fullmatch(message)
    if stage_match is None:
        return None
    details = {
        key: _parse_detail_value(value)
        for key, value in _DETAIL.findall(stage_match.group("details"))
    }
    details.setdefault("system", stage_match.group("system"))
    return _stage_document(
        stage=stage_match.group("stage"),
        iteration=int(stage_match.group("iteration")),
        selected=int(stage_match.group("selected")),
        basis_size=int(stage_match.group("basis_size")),
        remaining=int(stage_match.group("remaining")),
        details=details)


def scan_native_tail(tail: str) -> dict[str, int | None]:
    """Read documented complete degree/queue tokens from a bounded tail."""
    if type(tail) is not str:
        raise SingularTelemetryRejected("Singular native tail is not text")
    latest_degree = None
    latest_queue = None
    for match in _NATIVE_TOKEN.finditer(tail):
        token = match.group(0)
        if token.startswith("(") and token.endswith(")"):
            inner = token[1:-1]
            if inner.isdigit():
                latest_queue = int(inner)
        elif token.isdigit() and match.start() > 0 and match.end() < len(tail):
            latest_degree = int(token)
    return {
        "latest_leading_term_degree": latest_degree,
        "latest_critical_pair_queue": latest_queue,
    }


def parse_legacy_message(message: str) -> dict[str, Any]:
    """Parse a complete legacy WORKER_NATIVE_PROTOCOL_PROGRESS message."""
    if type(message) is not str:
        raise SingularTelemetryRejected(
            "Singular native legacy message is not text")
    prefix = _MESSAGE_PREFIX.match(message)
    if prefix is None:
        raise SingularTelemetryRejected(
            "Singular native legacy message prefix changed")
    degree_match = _DEGREE.search(message)
    queue_match = _QUEUE.search(message)
    stage = None
    marker = "; enclosing worker stage: "
    if marker in message:
        stage_text = message.rsplit(marker, 1)[1]
        stage = parse_stage_message(stage_text)
        if stage is None:
            raise SingularTelemetryRejected(
                "Singular native enclosing stage changed")
    return build_observation(
        protocol_character_delta=int(prefix.group("char_delta")),
        protocol_character_total=int(prefix.group("char_total")),
        new_standard_basis_elements_delta=int(prefix.group("basis_delta")),
        reductions_to_zero_delta=int(prefix.group("zero_delta")),
        postponed_reductions_delta=int(prefix.group("postponed_delta")),
        hilbert_criteria_delta=int(prefix.group("hilbert_delta")),
        latest_leading_term_degree=(
            None if degree_match is None else int(degree_match.group(1))),
        latest_critical_pair_queue=(
            None if queue_match is None else int(queue_match.group(1))),
        stage=stage)


def observation_from_progress_event(
        event: Mapping[str, Any]) -> dict[str, Any] | None:
    """Extract one native observation from a common progress event."""
    if type(event) is not dict:
        raise SingularTelemetryRejected("progress event is not an object")
    if event.get("event_kind") != "WORKER_NATIVE_PROTOCOL_PROGRESS":
        return None
    if any(event.get(field) is not False for field in _FALSE_AUTHORITIES):
        raise SingularTelemetryRejected("progress event acquired authority")
    typed = event.get("singular_native_observation")
    if typed is not None:
        return validate_observation(typed)
    return parse_legacy_message(event.get("message"))


def _exact_event_integer(event: Mapping[str, Any], field: str) -> int:
    return _exact_nonnegative(event.get(field), field)


def _linear_slope(points: list[tuple[float, float]]) -> float | None:
    if len(points) < 2:
        return None
    mean_x = sum(x for x, _ in points) / len(points)
    mean_y = sum(y for _, y in points) / len(points)
    denominator = sum((x - mean_x) ** 2 for x, _ in points)
    if denominator == 0:
        return None
    return sum(
        (x - mean_x) * (y - mean_y) for x, y in points) / denominator


def _rate(rows: list[dict[str, Any]], field: str) -> float | None:
    if len(rows) < 2:
        return None
    duration = (
        rows[-1]["elapsed_nanoseconds"] - rows[0]["elapsed_nanoseconds"])
    if duration <= 0:
        return None
    # Every delta belongs to the interval immediately preceding its event.
    # Exclude the first selected row because that interval may start outside
    # the requested rolling window.
    return sum(row["observation"][field] for row in rows[1:]) / (
        duration / 1_000_000_000)


def summarize_events(
        events: Iterable[Mapping[str, Any]], *,
        window_seconds: int = 2 * 60 * 60,
        ) -> dict[str, Any]:
    """Derive one evidence-labelled trend without a fake percent or ETA."""
    if type(window_seconds) is not int or window_seconds <= 0:
        raise SingularTelemetryRejected(
            "Singular trend window is not a positive integer")
    rows = []
    for event in events:
        observation = observation_from_progress_event(event)
        if observation is None:
            continue
        elapsed = _exact_event_integer(event, "elapsed_nanoseconds")
        event_ordinal = _exact_event_integer(event, "event_ordinal")
        if event_ordinal < 1:
            raise SingularTelemetryRejected(
                "Singular progress event ordinal is not positive")
        rows.append({
            "elapsed_nanoseconds": elapsed,
            "event_ordinal": event_ordinal,
            "observation": observation,
        })
    if not rows:
        raise SingularTelemetryRejected(
            "no Singular native observations were supplied")
    rows.sort(key=lambda row: (row["elapsed_nanoseconds"], row["event_ordinal"]))
    for previous, current in zip(rows, rows[1:]):
        if (
                current["elapsed_nanoseconds"] <=
                previous["elapsed_nanoseconds"] or
                current["event_ordinal"] <= previous["event_ordinal"]):
            raise SingularTelemetryRejected(
                "Singular observation order is not strictly increasing")
    def stage_key(row):
        stage = row["observation"]["stage"]
        if stage is None:
            return None
        return (
            stage["stage"], stage["iteration"],
            stage["details"].get("basis_engine"),
            stage["details"].get("system"))

    last_key = stage_key(rows[-1])
    segment_start = len(rows) - 1
    while segment_start > 0 and stage_key(rows[segment_start - 1]) == last_key:
        segment_start -= 1
    segment = rows[segment_start:]
    last_elapsed = segment[-1]["elapsed_nanoseconds"]
    lower = last_elapsed - window_seconds * 1_000_000_000
    window = [
        row for row in segment if row["elapsed_nanoseconds"] >= lower]
    if len(window) == 1 and len(segment) > 1:
        window.insert(0, segment[-2])
    duration_seconds = (
        (window[-1]["elapsed_nanoseconds"] -
         window[0]["elapsed_nanoseconds"]) / 1_000_000_000)
    recent_intervals = [
        (current["elapsed_nanoseconds"] - previous["elapsed_nanoseconds"]) /
        1_000_000_000
        for previous, current in zip(segment, segment[1:])
        if current["elapsed_nanoseconds"] > previous["elapsed_nanoseconds"]
    ][-5:]
    if recent_intervals:
        ordered_intervals = sorted(recent_intervals)
        middle_interval = len(ordered_intervals) // 2
        expected_cadence = (
            ordered_intervals[middle_interval]
            if len(ordered_intervals) % 2 else
            (ordered_intervals[middle_interval - 1] +
             ordered_intervals[middle_interval]) / 2)
    else:
        expected_cadence = None
    # 75 minutes is 2.5 times the established 30-minute cadence for an
    # hours-long Singular native-protocol phase.  Slower claim-specific
    # cadences widen this threshold instead of generating noisy alerts.
    suggested_stale_after_seconds = max(
        75 * 60,
        75 * 60 if expected_cadence is None else
        int(math.ceil(2.5 * expected_cadence)))
    queues = [
        (row["elapsed_nanoseconds"] / 1_000_000_000,
         float(row["observation"]["latest_critical_pair_queue"]))
        for row in window
        if row["observation"]["latest_critical_pair_queue"] is not None
    ]
    queue_slope_per_second = _linear_slope(queues)
    queue_slope_per_hour = (
        None if queue_slope_per_second is None else
        queue_slope_per_second * 3600)
    character_rate = _rate(window, "protocol_character_delta")
    basis_rate = _rate(window, "new_standard_basis_elements_delta")
    zero_rate = _rate(window, "reductions_to_zero_delta")
    activity = any(
        (character_rate or 0) > 0 for character_rate in (
            character_rate, basis_rate, zero_rate))
    latest_queue = rows[-1]["observation"]["latest_critical_pair_queue"]
    material_queue_slope = max(
        1000.0,
        0.01 * float(latest_queue or 0))
    if not activity:
        state = "POSSIBLY_STALLED"
        reason = "no native protocol activity was observed in the selected window"
    elif queue_slope_per_hour is None:
        state = "STABLE_ACTIVITY"
        reason = "native activity is present but the queue trend is unavailable"
    elif queue_slope_per_hour > material_queue_slope:
        state = "EXPANDING"
        reason = "the critical-pair queue has a material positive trend"
    elif queue_slope_per_hour < -material_queue_slope:
        state = "DRAINING"
        reason = "the critical-pair queue has a material negative trend"
    else:
        state = "STABLE_ACTIVITY"
        reason = "native activity is present without a material queue trend"
    if len(window) < 3 or duration_seconds < 3600:
        confidence = "LOW"
    elif duration_seconds < 4 * 3600:
        confidence = "MEDIUM"
    else:
        confidence = "HIGH"
    latest = rows[-1]["observation"]
    generator_accounting = None
    latest_stage = latest["stage"]
    if latest_stage is not None:
        input_total = latest_stage["details"].get("input_total")
        resolved_count = latest_stage["details"].get("resolved_count")
        if (
                type(input_total) is int and input_total > 0 and
                type(resolved_count) is int and resolved_count >= 0 and
                latest_stage["selected"] + latest_stage["remaining"] +
                resolved_count == input_total):
            accounted = latest_stage["selected"] + resolved_count
            generator_accounting = {
                "selected_or_resolved_count": accounted,
                "input_generator_count": input_total,
                "fraction": accounted / input_total,
                "semantic_boundary": (
                    "exact finite input-generator accounting only; it is "
                    "not elapsed-time or standard-basis completion"),
            }
    summary = {
        "schema": SUMMARY_SCHEMA,
        "sample_count": len(rows),
        "current_stage_segment_sample_count": len(segment),
        "window_sample_count": len(window),
        "window_seconds_observed": duration_seconds,
        "expected_observation_cadence_seconds": expected_cadence,
        "suggested_stale_after_seconds": suggested_stale_after_seconds,
        "staleness_boundary": (
            "dynamic operational reminder only; source age cannot establish "
            "process liveness, convergence, or failure"),
        "trend_state": state,
        "trend_confidence": confidence,
        "trend_reason": reason,
        "latest_elapsed_nanoseconds": last_elapsed,
        "latest_protocol_character_total":
            latest["protocol_character_total"],
        "latest_critical_pair_queue": latest_queue,
        "latest_leading_term_degree":
            latest["latest_leading_term_degree"],
        "protocol_characters_per_second": character_rate,
        "new_standard_basis_elements_per_second": basis_rate,
        "reductions_to_zero_per_second": zero_rate,
        "critical_pair_queue_slope_per_hour": queue_slope_per_hour,
        "stage": latest_stage,
        "generator_accounting": generator_accounting,
        "completion_fraction": None,
        "eta_seconds": None,
        "completion_denominator_available": False,
        "completion_boundary": (
            "Singular standard-basis termination dynamically creates and "
            "eliminates critical pairs; the observed queue is not a fixed "
            "remaining-work denominator"),
        "scientific_authority": False,
        "execution_authority": False,
        "resume_authority": False,
        "standalone_authority": False,
    }
    # Reject accidental non-finite output before it reaches JSON or a terminal.
    for key, value in summary.items():
        if type(value) is float and not math.isfinite(value):
            raise SingularTelemetryRejected(
                "Singular trend contains a non-finite value: " + key)
    return summary


def compare_summaries(
        summaries: Mapping[str, Mapping[str, Any]],
        ) -> dict[str, Any]:
    """Return a side-by-side operational comparison without naming a winner."""
    if type(summaries) is not dict or not summaries:
        raise SingularTelemetryRejected(
            "Singular comparison requires named summaries")
    rows = []
    for name, summary in sorted(summaries.items()):
        if type(name) is not str or _PORTABLE.fullmatch(name) is None:
            raise SingularTelemetryRejected(
                "Singular comparison name is not portable")
        if type(summary) is not dict or summary.get("schema") != SUMMARY_SCHEMA:
            raise SingularTelemetryRejected(
                "Singular comparison received an invalid summary")
        rows.append({
            "name": name,
            "trend_state": summary["trend_state"],
            "trend_confidence": summary["trend_confidence"],
            "latest_critical_pair_queue":
                summary["latest_critical_pair_queue"],
            "critical_pair_queue_slope_per_hour":
                summary["critical_pair_queue_slope_per_hour"],
            "new_standard_basis_elements_per_second":
                summary["new_standard_basis_elements_per_second"],
            "reductions_to_zero_per_second":
                summary["reductions_to_zero_per_second"],
            "protocol_characters_per_second":
                summary["protocol_characters_per_second"],
        })
    return {
        "schema": "singular-operational-strategy-comparison@v1-candidate",
        "rows": rows,
        "winner": None,
        "winner_boundary": (
            "no strategy winner or completion-time prediction is inferred "
            "without comparable terminal runs"),
        "scientific_authority": False,
        "execution_authority": False,
        "resume_authority": False,
        "standalone_authority": False,
    }


def validate_terminal_calibration(
        document: Mapping[str, Any]) -> dict[str, Any]:
    """Validate one externally supplied same-configuration terminal timing."""
    required = {
        "schema", "configuration_id", "terminal_elapsed_nanoseconds",
        "terminal_observation", *_FALSE_AUTHORITIES,
    }
    if type(document) is not dict or set(document) != required:
        raise SingularTelemetryRejected(
            "Singular terminal calibration fields changed")
    if document["schema"] != CALIBRATION_SCHEMA:
        raise SingularTelemetryRejected(
            "Singular terminal calibration schema changed")
    configuration_id = document["configuration_id"]
    if (
            type(configuration_id) is not str or
            _PORTABLE.fullmatch(configuration_id) is None):
        raise SingularTelemetryRejected(
            "Singular terminal calibration configuration is not portable")
    elapsed = document["terminal_elapsed_nanoseconds"]
    if type(elapsed) is not int or elapsed <= 0:
        raise SingularTelemetryRejected(
            "Singular terminal calibration duration is not positive")
    if document["terminal_observation"] != "NORMAL_RETURN_REOPENED":
        raise SingularTelemetryRejected(
            "Singular terminal calibration is not a reopened normal return")
    if any(document[field] is not False for field in _FALSE_AUTHORITIES):
        raise SingularTelemetryRejected(
            "Singular terminal calibration acquired authority")
    return dict(document)


def empirical_eta(
        summary: Mapping[str, Any], *, configuration_id: str,
        terminal_calibrations: Iterable[Mapping[str, Any]],
        ) -> dict[str, Any]:
    """Estimate remaining wall time only from exact-configuration terminals.

    This is deliberately not an algorithmic completion percentage.  It is a
    historical runtime comparison and stays unavailable until at least one
    independently reopened normal-return timing for the identical bound
    configuration is supplied.
    """
    if type(summary) is not dict or summary.get("schema") != SUMMARY_SCHEMA:
        raise SingularTelemetryRejected(
            "empirical ETA requires a validated trend summary")
    if (
            type(configuration_id) is not str or
            _PORTABLE.fullmatch(configuration_id) is None):
        raise SingularTelemetryRejected(
            "empirical ETA configuration is not portable")
    matched = []
    for document in terminal_calibrations:
        row = validate_terminal_calibration(document)
        if row["configuration_id"] == configuration_id:
            matched.append(row["terminal_elapsed_nanoseconds"])
    base = {
        "schema": "singular-empirical-runtime-estimate@v1-candidate",
        "configuration_id": configuration_id,
        "matching_terminal_sample_count": len(matched),
        "current_elapsed_seconds":
            summary["latest_elapsed_nanoseconds"] / 1_000_000_000,
        "completion_fraction": None,
        "scientific_authority": False,
        "execution_authority": False,
        "resume_authority": False,
        "standalone_authority": False,
    }
    if not matched:
        return {
            **base,
            "estimate_kind": "UNAVAILABLE",
            "eta_seconds": None,
            "confidence": "NONE",
            "terminal_elapsed_seconds_median": None,
            "terminal_elapsed_seconds_range": None,
            "elapsed_over_terminal_median_seconds": None,
            "boundary": (
                "no reopened normal-return history exists for the exact "
                "input, strategy, implementation, and runtime binding"),
        }
    ordered = sorted(matched)
    middle = len(ordered) // 2
    median = (
        ordered[middle] if len(ordered) % 2 else
        (ordered[middle - 1] + ordered[middle]) / 2)
    current = summary["latest_elapsed_nanoseconds"]
    confidence = "LOW" if len(ordered) < 3 else (
        "MEDIUM" if len(ordered) < 8 else "HIGH")
    if current >= median:
        return {
            **base,
            "estimate_kind": "HISTORICAL_MEDIAN_EXCEEDED",
            "eta_seconds": None,
            "confidence": confidence,
            "terminal_elapsed_seconds_median": median / 1_000_000_000,
            "terminal_elapsed_seconds_range": [
                ordered[0] / 1_000_000_000,
                ordered[-1] / 1_000_000_000,
            ],
            "elapsed_over_terminal_median_seconds":
                (current - median) / 1_000_000_000,
            "boundary": (
                "the live run has exceeded the historical terminal median; "
                "its remaining wall time is unknown and is not reported as "
                "zero"),
        }
    remaining = (median - current) / 1_000_000_000
    return {
        **base,
        "estimate_kind": "EMPIRICAL_SAME_CONFIGURATION",
        "eta_seconds": remaining,
        "confidence": confidence,
        "terminal_elapsed_seconds_median": median / 1_000_000_000,
        "terminal_elapsed_seconds_range": [
            ordered[0] / 1_000_000_000,
            ordered[-1] / 1_000_000_000,
        ],
        "elapsed_over_terminal_median_seconds": None,
        "boundary": (
            "historical wall-time estimate only; system load and dynamic "
            "Groebner behavior can differ, and no completion fraction follows"),
    }
