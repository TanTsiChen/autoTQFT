#!/usr/bin/env python3
"""Focused typed/legacy parsing and no-fake-percent trend controls."""

from __future__ import annotations

import copy
import json

import singular_native_protocol_telemetry as TELEMETRY


def _message(
        *, chars: int, total: int, basis: int, zeros: int, queue: int,
        degree: int, iteration: int = 1, selected: int = 16,
        remaining: int = 5488, engine: str = "std",
        ) -> str:
    return (
        "Singular native protocol advanced by %d characters to %d total "
        "since its last complete line; internal events since last report: "
        "new_standard_basis_elements=%d, reductions_to_zero=%d, "
        "postponed_reductions=0, hilbert_criteria=0; "
        "latest leading-term degree=%d; latest critical-pair queue=%d; "
        "raw protocol tail: s(123)-s; enclosing worker stage: pentagon: "
        "exact GB basis_start iteration=%d selected=%d basis=0 "
        "remaining=%d added=8 inputs=16 candidate_ordering=term_count "
        "basis_engine=%s" % (
            chars, total, basis, zeros, degree, queue, iteration, selected,
            remaining, engine))


def _event(ordinal: int, elapsed_seconds: int, **message_fields):
    return {
        "event_kind": "WORKER_NATIVE_PROTOCOL_PROGRESS",
        "event_ordinal": ordinal,
        "elapsed_nanoseconds": elapsed_seconds * 1_000_000_000,
        "message": _message(**message_fields),
        "scientific_authority": False,
        "execution_authority": False,
        "resume_authority": False,
        "standalone_authority": False,
    }


def _reject(function, *args, **kwargs):
    try:
        function(*args, **kwargs)
    except TELEMETRY.SingularTelemetryRejected:
        return
    raise AssertionError("Singular telemetry accepted malformed input")


def main() -> int:
    events = [
        _event(
            ordinal, ordinal * 1800, chars=50_000, total=ordinal * 50_000,
            basis=3_000, zeros=15_000, queue=2_000_000 + ordinal * 30_000,
            degree=30 + ordinal)
        for ordinal in range(1, 7)
    ]
    parsed = TELEMETRY.observation_from_progress_event(events[0])
    assert parsed["protocol_character_delta"] == 50_000
    assert parsed["latest_critical_pair_queue"] == 2_030_000
    assert parsed["stage"]["iteration"] == 1
    assert parsed["stage"]["details"]["basis_engine"] == "std"
    assert parsed["stage"]["details"]["system"] == "pentagon"
    prefixed_tail = TELEMETRY.scan_native_tail(
        "{1}[65535:36]2(1721)s-35-s(2878)<367>")
    assert prefixed_tail == {
        "latest_leading_term_degree": 35,
        "latest_critical_pair_queue": 2878,
    }
    hexagon_stage = TELEMETRY.parse_stage_message(
        "hexagon: exact GB basis_start iteration=1 selected=12 "
        "basis=0 remaining=0 inputs=12 basis_engine=stdfglm")
    assert hexagon_stage["details"]["system"] == "hexagon"
    assert hexagon_stage["details"]["basis_engine"] == "stdfglm"

    stage = TELEMETRY.build_stage_event(
        stage="basis_start", iteration=2, selected=16, basis_size=10727,
        remaining=5487,
        details={
            "basis_engine": "mstd", "input_total": 5504,
            "resolved_count": 1})
    stage_line = TELEMETRY.STAGE_PREFIX + json.dumps(
        stage, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    assert TELEMETRY.parse_stage_protocol_line(stage_line) == stage
    presentation = TELEMETRY.build_stage_event(
        stage="presentation_ready", iteration=0, selected=0,
        basis_size=0, remaining=170,
        details={
            "input_total": 170,
            "presentation_generator_count": 170,
            "presentation_variable_count": 12,
            "presentation_term_count": 473,
            "presentation_min_terms": 2,
            "presentation_max_terms": 5,
            "presentation_max_monomial_degree": 15,
            "presentation_total_monomial_degree": 2930,
        })
    presentation_line = TELEMETRY.STAGE_PREFIX + json.dumps(
        presentation, ensure_ascii=False, sort_keys=True,
        separators=(",", ":"))
    assert TELEMETRY.parse_stage_protocol_line(
        presentation_line) == presentation
    presentation_message = TELEMETRY.parse_stage_message(
        "pentagon: exact GB presentation_ready iteration=0 selected=0 "
        "basis=0 remaining=170 presentation_generators=170 "
        "presentation_variables=12 presentation_terms=473 "
        "presentation_term_range=2-5 presentation_max_degree=15 "
        "presentation_total_degree=2930")
    assert presentation_message["stage"] == "presentation_ready"
    assert presentation_message["remaining"] == 170
    assert presentation_message["details"][
        "presentation_generators"] == 170
    assert presentation_message["details"][
        "presentation_total_degree"] == 2930
    assert TELEMETRY.parse_stage_protocol_line("ordinary worker line") is None
    bad_accounting = copy.deepcopy(stage)
    bad_accounting["details"]["resolved_count"] = 2
    _reject(TELEMETRY.validate_stage_event, bad_accounting)
    _reject(
        TELEMETRY.parse_stage_protocol_line,
        stage_line.replace('"schema"', '"schema" :'))

    summary = TELEMETRY.summarize_events(events, window_seconds=3 * 3600)
    assert summary["trend_state"] == "EXPANDING"
    assert summary["trend_confidence"] == "MEDIUM"
    assert summary["completion_fraction"] is None
    assert summary["eta_seconds"] is None
    assert summary["completion_denominator_available"] is False
    assert summary["critical_pair_queue_slope_per_hour"] > 0
    assert summary["new_standard_basis_elements_per_second"] > 0
    assert summary["expected_observation_cadence_seconds"] == 1800
    assert summary["suggested_stale_after_seconds"] == 4500

    draining = [
        _event(
            ordinal, ordinal * 1800, chars=50_000, total=ordinal * 50_000,
            basis=3_000, zeros=15_000, queue=2_200_000 - ordinal * 40_000,
            degree=30, engine="mstd")
        for ordinal in range(1, 7)
    ]
    draining_summary = TELEMETRY.summarize_events(
        draining, window_seconds=3 * 3600)
    assert draining_summary["trend_state"] == "DRAINING"
    comparison = TELEMETRY.compare_summaries({
        "batch16": summary,
        "batch8_mstd": draining_summary,
    })
    assert comparison["winner"] is None
    assert len(comparison["rows"]) == 2
    unavailable = TELEMETRY.empirical_eta(
        summary, configuration_id="exact-r4-005-batch16",
        terminal_calibrations=[])
    assert unavailable["estimate_kind"] == "UNAVAILABLE"
    assert unavailable["eta_seconds"] is None
    calibrations = [
        {
            "schema": TELEMETRY.CALIBRATION_SCHEMA,
            "configuration_id": "exact-r4-005-batch16",
            "terminal_elapsed_nanoseconds": duration * 10**9,
            "terminal_observation": "NORMAL_RETURN_REOPENED",
            "scientific_authority": False,
            "execution_authority": False,
            "resume_authority": False,
            "standalone_authority": False,
        }
        for duration in (40_000, 42_000, 44_000)
    ]
    estimate = TELEMETRY.empirical_eta(
        summary, configuration_id="exact-r4-005-batch16",
        terminal_calibrations=calibrations)
    assert estimate["estimate_kind"] == "HISTORICAL_RUNTIME_ONLY"
    assert estimate["confidence"] == "NONE"
    assert estimate["eta_seconds"] is None
    assert estimate["completion_fraction"] is None
    assert estimate["terminal_elapsed_seconds_median"] == 42_000
    exceeded = copy.deepcopy(summary)
    exceeded["latest_elapsed_nanoseconds"] = 50_000 * 10**9
    overdue = TELEMETRY.empirical_eta(
        exceeded, configuration_id="exact-r4-005-batch16",
        terminal_calibrations=calibrations)
    assert overdue["estimate_kind"] == "HISTORICAL_RUNTIME_ONLY"
    assert overdue["eta_seconds"] is None
    assert overdue["elapsed_over_terminal_median_seconds"] == 8_000
    duplicated = TELEMETRY.empirical_eta(
        summary, configuration_id="exact-r4-005-batch16",
        terminal_calibrations=[calibrations[0]] * 8)
    assert duplicated["matching_terminal_sample_count"] == 8
    assert duplicated["eta_seconds"] is None
    assert duplicated["confidence"] == "NONE"
    forged_calibration = copy.deepcopy(calibrations[0])
    forged_calibration["terminal_observation"] = "PROCESS_PRESENT"
    _reject(TELEMETRY.validate_terminal_calibration, forged_calibration)

    typed_event = copy.deepcopy(events[0])
    typed_event["message"] = "human text may change after typed transport"
    typed_event["singular_native_observation"] = parsed
    assert TELEMETRY.observation_from_progress_event(typed_event) == parsed

    typed_series = []
    for ordinal in range(1, 4):
        event = copy.deepcopy(events[ordinal - 1])
        observation = copy.deepcopy(parsed)
        observation["protocol_character_total"] = ordinal * 50_000
        observation["stage"] = TELEMETRY.stage_payload_from_event(stage)
        event["singular_native_observation"] = observation
        typed_series.append(event)
    accounted = TELEMETRY.summarize_events(typed_series)[
        "generator_accounting"]
    assert accounted["selected_or_resolved_count"] == 17
    assert accounted["input_generator_count"] == 5504
    assert accounted["fraction"] == 17 / 5504

    nonnative = copy.deepcopy(events[0])
    nonnative["event_kind"] = "WORKER_RESPONSE_PENDING"
    assert TELEMETRY.observation_from_progress_event(nonnative) is None

    forged = copy.deepcopy(parsed)
    forged["scientific_authority"] = True
    _reject(TELEMETRY.validate_observation, forged)
    boolean = copy.deepcopy(parsed)
    boolean["protocol_character_delta"] = True
    _reject(TELEMETRY.validate_observation, boolean)
    bad_total = copy.deepcopy(parsed)
    bad_total["protocol_character_total"] = 1
    _reject(TELEMETRY.validate_observation, bad_total)
    bad_stage = copy.deepcopy(parsed)
    bad_stage["stage"]["details"]["seconds"] = float("nan")
    _reject(TELEMETRY.validate_observation, bad_stage)
    finite_float = copy.deepcopy(stage)
    finite_float["details"]["seconds"] = 12.085
    _reject(TELEMETRY.validate_stage_event, finite_float)
    durable_stage = copy.deepcopy(stage)
    durable_stage["details"]["duration_nanoseconds"] = 12_085_000_000
    assert TELEMETRY.validate_stage_event(durable_stage) == durable_stage
    out_of_order = [copy.deepcopy(events[1]), copy.deepcopy(events[0])]
    # Sorting by elapsed/event ordinal makes an unordered file harmless.
    assert TELEMETRY.summarize_events(out_of_order)["sample_count"] == 2
    duplicate_time = [copy.deepcopy(events[0]), copy.deepcopy(events[0])]
    duplicate_time[1]["event_ordinal"] += 1
    _reject(TELEMETRY.summarize_events, duplicate_time)
    stage_shift = copy.deepcopy(events)
    for event in stage_shift[-2:]:
        event["message"] = event["message"].replace(
            "iteration=1", "iteration=2").replace(
            "queue=", "queue=")
    shifted = TELEMETRY.summarize_events(stage_shift)
    assert shifted["current_stage_segment_sample_count"] == 2
    assert shifted["window_sample_count"] == 2
    _reject(TELEMETRY.summarize_events, [], window_seconds=3600)
    _reject(TELEMETRY.summarize_events, events, window_seconds=True)

    print(
        "singular_native_protocol_telemetry_test=PASS typed=true legacy=true "
        "expanding=true draining=true completion_fraction=null eta=null "
        "winner=null authority=false")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
