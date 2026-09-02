"""Focused real transport gate for independent C6 operational progress."""

import os
import subprocess
import sys

import canonical_identity as CI
import solver_verifier_cr1_independent_c6 as C6


PREFIX = b"AUTOTQFT_PROGRESS "


def _unit_transport():
    return {
        "schema": "spec@v3",
        "indexing": "multiplicity@v2",
        "ring": "independent-c6-progress-unit",
        "cat": "independent-c6-progress-unit",
        "labels": ["0"],
        "unit": "0",
        "N": [["0", "0", "0", 1]],
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": True,
    }


def _child():
    (_implementation, _implementation_raw, _implementation_reference,
     _component_closure, snapshot) = C6._implementation_snapshot()
    environment = C6._scrubbed_environment(None, snapshot)
    runtime = C6.RUNTIME.observe(
        environment,
        observation_context=C6.RUNTIME_CONTEXT,
        operational_timeout_seconds=None,
        repo=C6._REPO)
    result = C6._run_math(
        CI.canonical_bytes(_unit_transport()),
        "braided_fusion_category", runtime,
        implementation_snapshot=snapshot, environment=environment)
    C6.validate_math_result(result, "braided_fusion_category")
    sys.stdout.buffer.write(CI.canonical_bytes(result))


def main():
    if len(sys.argv) == 2 and sys.argv[1] == "--child":
        _child()
        return
    if len(sys.argv) != 1:
        raise SystemExit("usage: solver_verifier_cr1_independent_c6_progress_test.py")
    if not os.environ.get("JULIA_BIN") or not os.environ.get(
            "JULIA_VERIFY_PROJECT"):
        print("solver_verifier_cr1_independent_c6_progress_test: UNRUN")
        return

    completed = subprocess.run(
        [sys.executable, "-B", os.path.abspath(__file__), "--child"],
        cwd=C6._REPO, env=dict(os.environ), check=False,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert completed.returncode == 0, completed.stderr.decode(
        "utf-8", "replace")
    result = CI.loads_exact_json(completed.stdout.decode("utf-8"))
    assert result["outcome"] == "PROVED"
    assert result["fusion"]["outcome"] == "PROVED"
    assert result["braided"]["outcome"] == "PROVED"

    events = [
        CI.loads_exact_json(line[len(PREFIX):].decode("utf-8"))
        for line in completed.stderr.splitlines()
        if line.startswith(PREFIX)
    ]
    phases = {
        phase: [event for event in events if event["phase"] == phase]
        for phase in (
            "FUSION_MATRIX_INVERTIBILITY", "FUSION_PENTAGON",
            "BRAIDED_MATRIX_INVERTIBILITY", "BRAIDED_HEXAGON")
    }
    assert all(phases.values())
    for event in events:
        for field in (
                "scientific_authority", "execution_authority",
                "resume_authority", "standalone_authority"):
            assert event[field] is False
    hexagon_events = phases["BRAIDED_HEXAGON"]
    assert (hexagon_events[0]["state"], hexagon_events[0]["unit_count"]) == (
        "STARTED", 2)
    assert (hexagon_events[-1]["state"], hexagon_events[-1]["unit_count"]) == (
        "RETURNED", 2)
    assert all(
        event["state"] == "OBSERVED" and event["unit_count"] == 2
        for event in hexagon_events[1:-1])
    assert all(event["unit_id"] == "braided-replay" for event in events)
    assert all(event["lane"] == "cr1_independent_c6" for event in events)
    print(
        "solver_verifier_cr1_independent_c6_progress_test: PASS "
        "events=%d" % len(events))


if __name__ == "__main__":
    main()
