"""Focused real gate for candidate-equivalence operational progress."""

import os
import subprocess
import sys

import candidate_equivalence as EQ
from autotqft.evidence import exact_json as CI


PREFIX = b"AUTOTQFT_PROGRESS "


def _z2_spec():
    return {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "candidate-equivalence-progress-z2",
        "cat": "candidate-equivalence-progress-z2",
        "labels": ["0", "1"],
        "unit": "0",
        "N": [[str(a), str(b), str((a + b) % 2), 1]
              for a in range(2) for b in range(2)],
        "F": {"1|1|1|1|0|0": {"rat": [1, 1]}},
        "R": {"1|1|0": {"rat": [1, 1]}},
        "unrecognised": [],
        "multiplicity_free": True,
    }


def _child():
    _binding, snapshot = EQ._implementation_snapshot()
    environment = EQ._scrubbed_environment(snapshot)
    runtime = EQ.RUNTIME.observe(
        environment,
        observation_context="candidate_equivalence_solver_process",
        operational_timeout_seconds=None,
        repo=EQ.REPO)
    raw = EQ._canonical_bytes(_z2_spec())
    result = EQ._run_kernel(
        raw, raw, "braided_fusion_category", runtime,
        implementation_snapshot=snapshot, environment=environment)
    sys.stdout.buffer.write(EQ._canonical_bytes(result))


def main():
    if len(sys.argv) == 2 and sys.argv[1] == "--child":
        _child()
        return
    if len(sys.argv) != 1:
        raise SystemExit("usage: candidate_equivalence_progress_test.py")
    if not os.environ.get("JULIA_BIN") or not os.environ.get(
            "JULIA_VERIFY_PROJECT"):
        print("candidate_equivalence_progress_test: UNRUN")
        return

    completed = subprocess.run(
        [sys.executable, "-B", os.path.abspath(__file__), "--child"],
        cwd=EQ.REPO, env=dict(os.environ), check=False,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert completed.returncode == 0, completed.stderr.decode(
        "utf-8", "replace")
    result = CI.loads_exact_json(completed.stdout.decode("utf-8"))
    EQ._validate_kernel(result, "braided_fusion_category")
    assert result["outcome"] == "EQUIVALENT"
    assert result["proof_kind"] == (
        "EXACT_COMPLETE_CHARACTER_LATTICE_ORBIT_MATCH")
    assert result["evidence"] == {
        "equivalence_ruleset": "equivalence@v1-joint-fr-gauge@2",
        "based_ring_isomorphism_count": 1,
        "isomorphisms_examined_before_witness": 1,
        "relabeling": {"0": "0", "1": "1"},
        "complete_coordinate_universe": True,
        "arithmetic": "EXACT_QQBAR_AND_INTEGER_LATTICE",
    }

    events = [
        CI.loads_exact_json(line[len(PREFIX):].decode("utf-8"))
        for line in completed.stderr.splitlines()
        if line.startswith(PREFIX)
    ]
    assert events
    assert {event["lane"] for event in events} == {
        "candidate_equivalence"}
    assert {event["unit_id"] for event in events} == {
        "candidate-profile", "reference-profile",
        "based-ring-isomorphism-search", "gauge-orbit-relabelings"}
    phases = {event["phase"] for event in events}
    assert {
        "SCALAR_PENTAGON", "SCALAR_HEXAGON",
        "BASED_RING_ISOMORPHISM_SEARCH", "GAUGE_ORBIT_RELABELING",
    }.issubset(phases)
    search = [
        event for event in events
        if event["phase"] == "BASED_RING_ISOMORPHISM_SEARCH"]
    assert search[0]["state"] == "STARTED"
    assert search[-1]["state"] == "RETURNED"
    assert all(event["unit_count"] is None for event in search)
    assert {event["unit_kind"] for event in search} == {"SEARCH_NODE"}
    gauge = [
        event for event in events
        if event["phase"] == "GAUGE_ORBIT_RELABELING"]
    assert gauge[0]["state"] == "STARTED"
    assert gauge[-1]["state"] == "RETURNED"
    assert {event["unit_count"] for event in gauge} == {1}
    assert {event["unit_kind"] for event in gauge} == {
        "GAUGE_RELABELING"}
    for event in events:
        for field in (
                "scientific_authority", "execution_authority",
                "resume_authority", "standalone_authority"):
            assert event[field] is False

    binding, _snapshot = EQ._implementation_snapshot()
    component_names = {row["file"] for row in binding["files"]}
    assert "prototype/jl/scientific_exact_verifier_progress.jl" in (
        component_names)
    assert "prototype/jl/src/CanonicalIdentity.jl" in component_names
    print(
        "candidate_equivalence_progress_test: PASS events=%d" %
        len(events))


if __name__ == "__main__":
    main()
