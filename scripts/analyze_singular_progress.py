#!/usr/bin/env python3
"""Summarize persisted Singular protocol traces without supervising a job.

The command is intentionally read-only.  It renders activity and queue trends
over several wall-time windows, but never invents a completion percentage,
ETA, solver verdict, or strategy winner.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import stat
import sys
import time


_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_PROTOTYPE = os.path.join(_REPO, "prototype")
for _path in (_HERE, _PROTOTYPE):
    if _path not in sys.path:
        sys.path.insert(0, _path)

from autotqft.backends import singular_progress as TELEMETRY  # noqa: E402
import watch_operational_progress as WATCH  # noqa: E402


DEFAULT_WINDOWS_SECONDS = (30 * 60, 2 * 60 * 60, 6 * 60 * 60)
DEFAULT_STALE_AFTER_SECONDS = 75 * 60


class SingularProgressAnalysisRejected(ValueError):
    """An input path or requested analysis shape is unsafe or malformed."""


def _read_regular(path: str) -> tuple[bytes, int]:
    direct = os.path.abspath(path)
    descriptor = None
    try:
        before = os.lstat(direct)
        if not stat.S_ISREG(before.st_mode) or stat.S_ISLNK(before.st_mode):
            raise SingularProgressAnalysisRejected(
                "Singular progress input is not a regular nonsymlink file")
        descriptor = os.open(
            direct, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
        opened = os.fstat(descriptor)
        if (
                not stat.S_ISREG(opened.st_mode) or
                (opened.st_dev, opened.st_ino) !=
                (before.st_dev, before.st_ino)):
            raise SingularProgressAnalysisRejected(
                "Singular progress input changed while opening")
        with os.fdopen(descriptor, "rb") as handle:
            descriptor = None
            raw = handle.read()
        after = os.lstat(direct)
        if (
                not stat.S_ISREG(after.st_mode) or
                (after.st_dev, after.st_ino, after.st_size,
                 after.st_mtime_ns) !=
                (before.st_dev, before.st_ino, before.st_size,
                 before.st_mtime_ns)):
            raise SingularProgressAnalysisRejected(
                "Singular progress input changed while reading")
        return raw, after.st_mtime_ns
    except OSError as exc:
        raise SingularProgressAnalysisRejected(
            "Singular progress input could not be read") from exc
    finally:
        if descriptor is not None:
            os.close(descriptor)


def _events(raw: bytes) -> tuple[list[dict], bool]:
    pieces = raw.splitlines(keepends=True)
    incomplete_tail = bool(pieces and not pieces[-1].endswith(b"\n"))
    if incomplete_tail:
        pieces.pop()
    events = []
    for line in pieces:
        try:
            event = WATCH.parse_event(line)
        except WATCH.OperationalProgressRejected as exc:
            raise SingularProgressAnalysisRejected(
                "Singular progress contains a malformed contract line") from exc
        if event is not None:
            events.append(event)
    return events, incomplete_tail


def _native_observation_count(events: list[dict]) -> int:
    count = 0
    for event in events:
        try:
            observation = TELEMETRY.observation_from_progress_event(event)
        except TELEMETRY.SingularTelemetryRejected as exc:
            raise SingularProgressAnalysisRejected(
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
            stage = TELEMETRY.stage_payload_from_event(document)
        except TELEMETRY.SingularTelemetryRejected as exc:
            raise SingularProgressAnalysisRejected(
                "Singular worker stage is malformed") from exc
        elapsed = event.get("elapsed_nanoseconds")
        ordinal = event.get("event_ordinal")
        if (
                type(elapsed) is not int or elapsed < 0 or
                type(ordinal) is not int or ordinal < 1):
            raise SingularProgressAnalysisRejected(
                "Singular worker stage position is malformed")
        position = (elapsed, ordinal)
        if latest_position is not None and position <= latest_position:
            raise SingularProgressAnalysisRejected(
                "Singular worker stages are not strictly increasing")
        latest_position = position
        latest = {
            "elapsed_nanoseconds": elapsed,
            "event_ordinal": ordinal,
            "stage": stage,
        }
    return latest


def analyze_file(
        path: str, *,
        windows_seconds: tuple[int, ...] = DEFAULT_WINDOWS_SECONDS,
        now_nanoseconds: int | None = None,
        ) -> dict:
    if (
            type(windows_seconds) is not tuple or not windows_seconds or
            any(type(value) is not int or value <= 0
                for value in windows_seconds) or
            tuple(sorted(set(windows_seconds))) != windows_seconds):
        raise SingularProgressAnalysisRejected(
            "Singular analysis windows must be unique increasing seconds")
    raw, mtime_ns = _read_regular(path)
    events, incomplete_tail = _events(raw)
    native_observation_count = _native_observation_count(events)
    latest_worker_stage = _latest_worker_stage(events)
    summaries = []
    if native_observation_count:
        for seconds in windows_seconds:
            try:
                summary = TELEMETRY.summarize_events(
                    events, window_seconds=seconds)
            except TELEMETRY.SingularTelemetryRejected as exc:
                raise SingularProgressAnalysisRejected(str(exc)) from exc
            summaries.append({
                "requested_window_seconds": seconds, **summary})
    observed_now = time.time_ns() if now_nanoseconds is None else now_nanoseconds
    if type(observed_now) is not int or observed_now < mtime_ns:
        raise SingularProgressAnalysisRejected(
            "Singular analysis observation clock precedes its input")
    source_age_seconds = (observed_now - mtime_ns) / 1_000_000_000
    stale_after_seconds = (
        DEFAULT_STALE_AFTER_SECONDS if not summaries else
        max(DEFAULT_STALE_AFTER_SECONDS,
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
        "source_byte_count": len(raw),
        "source_incomplete_tail_ignored": incomplete_tail,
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
            raise SingularProgressAnalysisRejected(
                "Singular calibration file has an incomplete final row")
        for line in pieces:
            try:
                document = WATCH.loads_exact_json_bytes(line[:-1])
                rows.append(
                    TELEMETRY.validate_terminal_calibration(document))
            except (
                    WATCH.OperationalProgressRejected,
                    TELEMETRY.SingularTelemetryRejected) as exc:
                raise SingularProgressAnalysisRejected(
                    "Singular calibration row is invalid") from exc
    return rows


def _assignment(token: str) -> tuple[str, str]:
    if "=" not in token:
        raise SingularProgressAnalysisRejected(
            "Singular progress input must be NAME=PATH")
    name, path = token.split("=", 1)
    if not name or WATCH._PORTABLE.fullmatch(name) is None or not path:
        raise SingularProgressAnalysisRejected(
            "Singular progress input name or path is invalid")
    return name, path


def _finite(value: float | None, digits: int = 3) -> str:
    if value is None:
        return "unknown"
    if not math.isfinite(value):
        raise SingularProgressAnalysisRejected(
            "Singular progress renderer received a non-finite number")
    return str(round(value, digits))


def _render_stage(prefix: str, stage: dict | None) -> str:
    if not stage:
        return prefix + "=unknown"
    return (
        "%s=%s iteration=%d selected=%d remaining=%d basis=%d" % (
            prefix, stage["stage"], stage["iteration"], stage["selected"],
            stage["remaining"], stage["basis_size"]))


def render_analysis(name: str, analysis: dict) -> str:
    latest_worker = analysis.get("latest_worker_stage") or {}
    current_stage_text = _render_stage(
        "current_stage", latest_worker.get("stage"))
    if not analysis["summaries"]:
        return (
            "%s state=NO_NATIVE_OBSERVATIONS confidence=NONE "
            "%s queue=unknown queue_slope_per_hour=unknown "
            "basis_per_second=unknown zero_reductions_per_second=unknown "
            "log_age_seconds=%s stale_after_seconds=%s freshness=%s "
            "source_events=%d native_observations=0 "
            "completion_fraction=unknown eta_seconds=unknown "
            "eta_kind=UNAVAILABLE" % (
                name, current_stage_text,
                _finite(analysis["source_age_seconds"], 1),
                analysis["source_stale_after_seconds"],
                analysis["source_freshness"],
                analysis["source_event_count"]))
    current = analysis["summaries"][1 if len(analysis["summaries"]) > 1 else 0]
    native_stage_text = _render_stage("native_stage", current["stage"])
    advanced = analysis.get("worker_advanced_since_native")
    advanced_text = "unknown" if advanced is None else str(advanced).lower()
    estimate = analysis.get("empirical_eta") or {}
    eta = estimate.get("eta_seconds")
    eta_text = "unknown" if eta is None else _finite(eta, 1)
    return (
        "%s native_state=%s confidence=%s %s %s "
        "worker_advanced_since_native=%s queue=%s queue_slope_per_hour=%s "
        "basis_per_second=%s zero_reductions_per_second=%s "
        "log_age_seconds=%s stale_after_seconds=%s freshness=%s "
        "completion_fraction=unknown "
        "eta_seconds=%s "
        "eta_kind=%s" % (
            name, current["trend_state"], current["trend_confidence"],
            current_stage_text, native_stage_text, advanced_text,
            current["latest_critical_pair_queue"],
            _finite(current["critical_pair_queue_slope_per_hour"]),
            _finite(current["new_standard_basis_elements_per_second"]),
            _finite(current["reductions_to_zero_per_second"]),
            _finite(analysis["source_age_seconds"], 1),
            analysis["source_stale_after_seconds"],
            analysis["source_freshness"], eta_text,
            estimate.get("estimate_kind", "UNAVAILABLE")))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "inputs", nargs="+", metavar="NAME=PATH",
        help="named producer-progress JSONL path")
    parser.add_argument(
        "--json", action="store_true",
        help="emit one canonical JSON comparison instead of terminal lines")
    parser.add_argument(
        "--configuration", action="append", default=[], metavar="NAME=ID",
        help=(
            "exact input/strategy/implementation/runtime configuration ID; "
            "repeat for each input to enable empirical ETA lookup"))
    parser.add_argument(
        "--calibration", action="append", default=[], metavar="JSONL",
        help=(
            "read-only canonical terminal-runtime calibration rows; only "
            "exact configuration IDs are matched"))
    arguments = parser.parse_args(argv)
    try:
        assignments = [_assignment(token) for token in arguments.inputs]
        names = [name for name, _ in assignments]
        if len(set(names)) != len(names):
            raise SingularProgressAnalysisRejected(
                "Singular progress input names are duplicated")
        analyses = {
            name: analyze_file(path) for name, path in assignments
        }
        configurations = dict(
            _assignment(token) for token in arguments.configuration)
        if set(configurations) - set(names):
            raise SingularProgressAnalysisRejected(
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
                analysis["empirical_eta"] = TELEMETRY.empirical_eta(
                    analysis["summaries"][1],
                    configuration_id=configuration_id,
                    terminal_calibrations=calibrations)
        current_summaries = {
            name: analysis["summaries"][1]
            for name, analysis in analyses.items()
            if analysis["summaries"]
        }
        if current_summaries:
            comparison = TELEMETRY.compare_summaries(current_summaries)
        else:
            comparison = {
                "schema":
                    "singular-operational-strategy-comparison@v1-candidate",
                "rows": [],
                "winner": None,
                "winner_boundary": (
                    "no strategy has a native observation, comparable "
                    "terminal run, or completion-time basis"),
                "scientific_authority": False,
                "execution_authority": False,
                "resume_authority": False,
                "standalone_authority": False,
            }
        native_inputs = sorted(current_summaries)
        no_native_inputs = sorted(set(names) - set(current_summaries))
    except (
            SingularProgressAnalysisRejected,
            TELEMETRY.SingularTelemetryRejected) as exc:
        parser.error(str(exc))
    if arguments.json:
        document = {
            "schema": "singular-progress-comparison-report@v1-candidate",
            "analyses": analyses,
            "comparison": comparison,
            "native_observation_inputs": native_inputs,
            "no_native_observation_inputs": no_native_inputs,
            "scientific_authority": False,
            "execution_authority": False,
            "resume_authority": False,
            "standalone_authority": False,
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


if __name__ == "__main__":
    raise SystemExit(main())
