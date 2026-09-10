#!/usr/bin/env python3
"""Focused read-only CLI and persisted-trace controls."""

from __future__ import annotations

import contextlib
import io
import json
import os
import tempfile

import analyze_singular_progress as ANALYZE
import watch_operational_progress as WATCH


def _event(ordinal: int, queue: int) -> bytes:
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
    document = {
        "schema": WATCH.SCHEMA,
        "lane": "category_persistent_proposer",
        "context": "focused-session",
        "phase": "producer_worker",
        "unit_kind": "proposal_request",
        "unit_id": "request-000001",
        "unit_ordinal": 1,
        "unit_count": None,
        "state": "PROGRESS",
        "event_kind": "WORKER_NATIVE_PROTOCOL_PROGRESS",
        "event_ordinal": ordinal,
        "elapsed_nanoseconds": ordinal * 1800 * 1_000_000_000,
        "message": message,
        "scientific_authority": False,
        "execution_authority": False,
        "resume_authority": False,
        "standalone_authority": False,
    }
    return json.dumps(
        document, ensure_ascii=False, sort_keys=True,
        separators=(",", ":")).encode("utf-8") + b"\n"


def _heartbeat() -> bytes:
    document = {
        "schema": WATCH.SCHEMA,
        "lane": "category_persistent_proposer",
        "context": "focused-no-native-session",
        "phase": "producer_worker",
        "unit_kind": "proposal_request",
        "unit_id": "request-000001",
        "unit_ordinal": 1,
        "unit_count": None,
        "state": "OBSERVED",
        "event_kind": "WORKER_RESPONSE_PENDING",
        "event_ordinal": 1,
        "elapsed_nanoseconds": 1800 * 1_000_000_000,
        "message": (
            "worker response pending for 1800 seconds; last complete "
            "protocol line: product criterion:1 chain criterion:1"),
        "scientific_authority": False,
        "execution_authority": False,
        "resume_authority": False,
        "standalone_authority": False,
    }
    return json.dumps(
        document, ensure_ascii=False, sort_keys=True,
        separators=(",", ":")).encode("utf-8") + b"\n"


def _worker_stage(ordinal: int) -> bytes:
    document = {
        "schema": WATCH.SCHEMA,
        "lane": "category_persistent_proposer",
        "context": "focused-session",
        "phase": "producer_worker",
        "unit_kind": "proposal_request",
        "unit_id": "request-000001",
        "unit_ordinal": 1,
        "unit_count": None,
        "state": "OBSERVED",
        "event_kind": "WORKER_PROGRESS",
        "event_ordinal": ordinal,
        "elapsed_nanoseconds": ordinal * 1800 * 1_000_000_000,
        "message": "pentagon exact GB advanced to another worker stage",
        "singular_exact_gb_stage": ANALYZE.TELEMETRY.build_stage_event(
            stage="scan_returned", iteration=2, selected=16,
            basis_size=14601, remaining=5473,
            details={"input_total": 5490, "resolved_count": 1}),
        "scientific_authority": False,
        "execution_authority": False,
        "resume_authority": False,
        "standalone_authority": False,
    }
    return json.dumps(
        document, ensure_ascii=False, sort_keys=True,
        separators=(",", ":")).encode("utf-8") + b"\n"


def main() -> int:
    with tempfile.TemporaryDirectory(
            prefix="autotqft-singular-analysis-test-") as temporary:
        first = os.path.join(temporary, "batch16.jsonl")
        second = os.path.join(temporary, "batch8.jsonl")
        raw = b"".join(
            _event(index, 2_000_000 + index * 30_000)
            for index in range(1, 14)) + _worker_stage(14)
        for path in (first, second):
            with open(path, "wb") as handle:
                handle.write(raw)
        heartbeat = os.path.join(temporary, "heartbeat-only.jsonl")
        with open(heartbeat, "wb") as handle:
            handle.write(_heartbeat())
        calibration_path = os.path.join(temporary, "calibrations.jsonl")
        calibration = {
            "schema": "singular-terminal-runtime-calibration@v1-candidate",
            "configuration_id": "exact-batch16-fixture",
            "terminal_elapsed_nanoseconds": 30_000 * 10**9,
            "terminal_observation": "NORMAL_RETURN_REOPENED",
            "scientific_authority": False,
            "execution_authority": False,
            "resume_authority": False,
            "standalone_authority": False,
        }
        with open(calibration_path, "wb") as handle:
            handle.write(json.dumps(
                calibration, ensure_ascii=False, sort_keys=True,
                separators=(",", ":")).encode("utf-8") + b"\n")
        observed = os.stat(first).st_mtime_ns + 10_000_000_000
        analysis = ANALYZE.analyze_file(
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
        heartbeat_analysis = ANALYZE.analyze_file(
            heartbeat, now_nanoseconds=heartbeat_now)
        assert heartbeat_analysis["analysis_state"] == \
            "NO_NATIVE_OBSERVATIONS"
        assert heartbeat_analysis["source_event_count"] == 1
        assert heartbeat_analysis["native_observation_count"] == 0
        assert heartbeat_analysis["summaries"] == []
        assert heartbeat_analysis["completion_fraction"] is None
        assert heartbeat_analysis["eta_seconds"] is None
        stale = ANALYZE.analyze_file(
            first,
            now_nanoseconds=(
                os.stat(first).st_mtime_ns +
                (analysis["source_stale_after_seconds"] + 1) * 10**9))
        assert stale["source_freshness"] == (
            "STALE_REQUIRES_EXTERNAL_LIVENESS_CHECK")

        with open(first, "ab") as handle:
            handle.write(b'{"incomplete":')
        incomplete_now = os.stat(first).st_mtime_ns + 1_000_000_000
        incomplete = ANALYZE.analyze_file(
            first, now_nanoseconds=incomplete_now)
        assert incomplete["source_incomplete_tail_ignored"] is True

        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            assert ANALYZE.main([
                "batch16=" + first, "batch8_mstd=" + second,
                "heartbeat_only=" + heartbeat]) == 0
        rendered = output.getvalue()
        assert "native_state=EXPANDING" in rendered
        assert "current_stage=scan_returned iteration=2" in rendered
        assert "native_stage=basis_start iteration=1" in rendered
        assert "worker_advanced_since_native=true" in rendered
        assert "stale_after_seconds=4500" in rendered
        assert "completion_fraction=unknown eta_seconds=unknown" in rendered
        assert "strategy_winner=unknown" in rendered
        assert "heartbeat_only state=NO_NATIVE_OBSERVATIONS" in rendered
        assert "no_native_observation_inputs=heartbeat_only" in rendered
        no_native_output = io.StringIO()
        with contextlib.redirect_stdout(no_native_output):
            assert ANALYZE.main([
                "heartbeat_only=" + heartbeat]) == 0
        assert "native_observation_inputs=none" in \
            no_native_output.getvalue()

        json_output = io.StringIO()
        with contextlib.redirect_stdout(json_output):
            assert ANALYZE.main([
                "--json", "batch16=" + first,
                "batch8_mstd=" + second,
                "heartbeat_only=" + heartbeat,
                "--configuration", "batch16=exact-batch16-fixture",
                "--calibration", calibration_path]) == 0
        report = json.loads(json_output.getvalue())
        assert report["comparison"]["winner"] is None
        assert report["standalone_authority"] is False
        assert report["native_observation_inputs"] == [
            "batch16", "batch8_mstd"]
        assert report["no_native_observation_inputs"] == [
            "heartbeat_only"]
        assert report["analyses"]["heartbeat_only"]["analysis_state"] == \
            "NO_NATIVE_OBSERVATIONS"
        estimate = report["analyses"]["batch16"]["empirical_eta"]
        assert estimate["estimate_kind"] == "HISTORICAL_RUNTIME_ONLY"
        assert estimate["eta_seconds"] is None
        assert estimate["confidence"] == "NONE"
        assert estimate["matching_terminal_sample_count"] == 1
        assert estimate["completion_fraction"] is None

        link = os.path.join(temporary, "linked.jsonl")
        os.symlink(first, link)
        try:
            ANALYZE.analyze_file(link)
        except ANALYZE.SingularProgressAnalysisRejected:
            pass
        else:
            raise AssertionError("Singular analysis followed an input symlink")

    print(
        "analyze_singular_progress_test=PASS read_only=true windows=3 "
        "partial_tail=ignored symlink=false winner=null authority=false")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
