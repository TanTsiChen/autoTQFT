#!/usr/bin/env python3
"""Regression guard: operational resources never become scientific boundaries."""

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
from unittest.mock import patch

import jsonschema

import coverage_audit as CA
import kac_backend
import verify_parallel


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def _dashboard_fresh_coverage():
    spec = importlib.util.spec_from_file_location(
        "coverage_dashboard_control", os.path.join(ROOT, "scripts", "dashboard.py"))
    dashboard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dashboard)
    good = {"green": True, "accounting_green": True,
        "audited_scope_complete": False, "leaks_total": 0,
        "deferred_total": 1, "sets": [{"deferred": 1}], "invariant": "control"}
    bad = dict(good, green=False, accounting_green=False, leaks_total=1)
    with tempfile.TemporaryDirectory() as temporary:
        stale = Path(temporary) / "coverage.json"
        stale.write_text(json.dumps(dict(good, audited_scope_complete=True)))
        old = stale.read_bytes()
        with patch.object(dashboard, "OUT_DIR", temporary):
            for code, payload, expected in (
                    (2, None, "UNAVAILABLE"), (0, None, "UNAVAILABLE"),
                    (0, "{", "UNAVAILABLE"), (0, "{}", "UNAVAILABLE"),
                    (0, "[]", "UNAVAILABLE"), (2, json.dumps(good), "UNAVAILABLE"),
                    (0, json.dumps(good), "GREEN"), (1, json.dumps(bad), "RED")):
                def run(command, **_kwargs):
                    if payload is not None:
                        Path(command[-1]).write_text(payload)
                    return subprocess.CompletedProcess(command, code, stdout="", stderr="")
                with patch.object(dashboard.subprocess, "run", run):
                    result = dashboard.collect_coverage()
                assert result["status"] == expected, (code, payload, result)
                if expected in {"GREEN", "RED"}:
                    assert result["audited_scope_complete"] is False
                assert stale.read_bytes() == old
            with patch.object(dashboard.subprocess, "run",
                    side_effect=subprocess.TimeoutExpired("coverage", 120)):
                assert dashboard.collect_coverage()["status"] == "UNAVAILABLE"


def _parallel_result_accounting():
    # Use the actual partition/harvest/merge driver; only process execution is
    # simulated. A budget is not evidence that an abnormal exit was a timeout.
    for mode in ("positive", "exit", "timeout", "foreign", "foreign_single",
                 "wrong_schema", "wrong_schema_single"):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary) / "specs"
            directory.mkdir()
            (directory / "candidate.json").write_text("{}")
            (directory / "source_enumeration.json").write_text("{}")
            output = directory / "verdicts.json"
            calls = []
            checked_rows = []
            validate = verify_parallel.db_schema.validate_verdicts

            def checked(document):
                result = validate(document)
                checked_rows.extend(result["results"])
                return result

            def launch(cdir, out, *_args):
                names = sorted(p.name for p in Path(cdir).glob("*.json"))
                assert names == ["candidate.json"], names
                calls.append(cdir)
                process = type("Process", (), {})()
                process.returncode = 0 if mode == "positive" else 1
                def wait(timeout=None):
                    if mode == "timeout" and timeout is not None:
                        raise subprocess.TimeoutExpired("controlled-worker", timeout)
                    return process.returncode
                process.wait = wait
                process.kill = lambda: None
                if mode in {"positive", "foreign", "wrong_schema"} or (mode.endswith("_single") and len(calls) == 2):
                    key = "foreign.json" if mode.startswith("foreign") else "candidate.json"
                    schema = "unqualified-worker-output" if mode.startswith("wrong_schema") else "verdicts@v1"
                    Path(out).write_text(json.dumps({"schema": schema,
                        "results": {key: {"verdict": "UNRESOLVED", "detail": "control", "time": 0}}}))
                return process, open(Path(cdir) / "classify.log", "a")

            with patch.object(verify_parallel, "_launch", launch), patch.object(
                    verify_parallel.db_schema, "validate_verdicts", checked):
                if mode.startswith(("foreign", "wrong_schema")):
                    try:
                        verify_parallel.main(str(directory), str(output), 1, 5, 5)
                    except (ValueError, jsonschema.ValidationError):
                        assert not output.exists()
                    else:
                        raise AssertionError("foreign input or unqualified worker envelope entered the selected set")
                    continue
                verify_parallel.main(str(directory), str(output), 1, 5, 5)
                assert checked_rows == ["candidate.json"], checked_rows
                result = json.loads(output.read_text())["results"]
                assert set(result) == {"candidate.json"}
                assert result["candidate.json"]["verdict"] == (
                    "TIMEOUT" if mode == "timeout" else "UNRESOLVED")
                manifest = json.loads(Path(str(output) + ".run.json").read_text())
                assert manifest["spec_timeouts"] == (["candidate.json"] if mode == "timeout" else [])
                assert manifest["spec_failures"] == (["candidate.json"] if mode == "exit" else [])
                assert "whole_set_closure_eligible" not in manifest
                before = output.read_bytes()
                count = len(calls)
                try:
                    verify_parallel.main(str(directory), str(output), 1)
                except FileExistsError:
                    assert len(calls) == count and output.read_bytes() == before
                else:
                    raise AssertionError("completed output was reused or overwritten")

    with tempfile.TemporaryDirectory() as temporary:
        directory = Path(temporary) / "specs"
        directory.mkdir()
        (directory / "candidate.json").write_text("{}")
        prior = Path(str(directory) + "_chunks")
        prior.mkdir()
        evidence = prior / "retained.txt"
        evidence.write_bytes(b"preserve previous attempt")
        with patch.object(verify_parallel, "_launch", side_effect=AssertionError("must not launch")):
            try:
                verify_parallel.main(str(directory), str(directory / "verdicts.json"), 1)
            except FileExistsError:
                assert evidence.read_bytes() == b"preserve previous attempt"
            else:
                raise AssertionError("previous scratch was reused or deleted")

    with tempfile.TemporaryDirectory() as temporary:
        partial = Path(temporary) / "verdicts.json"
        assert verify_parallel._partial_results(partial) == {}
        partial.write_text('{"schema": "verdicts@v1", "results": {')
        assert verify_parallel._partial_results(partial) == {}
        for malformed in ({"results": {}}, {"schema": "verdicts@v1"}, [],
                          {"schema": "verdicts@v1", "results": [], "extra": True}):
            partial.write_text(json.dumps(malformed))
            try:
                verify_parallel._partial_results(partial)
            except jsonschema.ValidationError:
                pass
            else:
                raise AssertionError("decoded malformed worker envelope was reinterpreted")


def main():
    _dashboard_fresh_coverage()
    _parallel_result_accounting()
    # Every retained outer scientific watchdog has an explicit off state.
    assert kac_backend._watchdog_seconds(0) is None
    assert kac_backend._watchdog_seconds(17) == 17
    assert verify_parallel._watchdog_seconds(0, "test") is None
    assert verify_parallel._watchdog_seconds(None, "test") is None
    # The retained governed manifest states the non-semantic policy, accepts
    # disabled outer watchdogs, and requires zero resource exits for closure.
    nocat = json.load(open(os.path.join(
        HERE, "campaigns", "c4_nocat_v2.json")))
    policy = nocat["execution"]["resource_policy"]
    assert policy["resource_exit"] == "UNRESOLVED"
    assert all(policy[key] is False for key in (
        "time_is_hard_constraint", "memory_is_hard_constraint"))
    assert all(policy[key] is True for key in (
        "retry_may_raise_or_disable_limits", "closure_requires_zero_resource_exits",
        "algorithmic_controls_are_proposer_only", "exact_fallback_required_after_miss"))
    # NO-LEAK accounting cannot be promoted into scientific completion while
    # even one named obligation remains.
    accounting = CA._summary([{"unaccounted": 0, "deferred": 1}])
    assert accounting["accounting_green"]
    assert not accounting["audited_scope_complete"]
    closed = CA._summary([{"unaccounted": 0, "deferred": 0}])
    assert closed["audited_scope_complete"]

    # Guard user-facing regressions that previously made an operational pass
    # sound terminal or installed an implicit 6 GiB kill threshold.
    verify_source = open(os.path.join(HERE, "verify_parallel.py")).read()
    dashboard_source = open(os.path.join(
        ROOT, "scripts", "dashboard.py")).read()
    assert "parallel classify COMPLETE" not in verify_source
    assert "scientific_complete" not in dashboard_source

    print(
        "resource_semantics_test: watchdog-off, manifest policy, "
        "and closure/accounting separation pass")


if __name__ == "__main__":
    main()
