"""Focused process-tree resource-control regression for ring_pipeline."""
import json
import os
import signal
import subprocess
import sys
import tempfile
import time

import ring_pipeline as RP
from db_schema_test import (
    _ring_result_braided_complete,
    _ring_result_counterexample,
    _ring_result_solved,
    _spec_v3_matrix,
    _spec_v3_scalar,
)


def _alive_non_zombie(pid):
    row = subprocess.run(
        ["ps", "-o", "stat=", "-p", str(pid)],
        capture_output=True, text=True, check=False).stdout.strip()
    return bool(row) and not row.startswith("Z")


def _spawn_tree():
    script = (
        "import subprocess,sys,time; "
        "p=subprocess.Popen([sys.executable,'-c',"
        "'import time; time.sleep(60)']); "
        "print(p.pid,flush=True); time.sleep(60)"
    )
    parent = subprocess.Popen(
        [sys.executable, "-c", script],
        stdout=subprocess.PIPE, text=True)
    child_pid = int(parent.stdout.readline().strip())
    return parent, child_pid


def _wait_dead(pid):
    deadline = time.time() + 10
    while _alive_non_zombie(pid) and time.time() < deadline:
        time.sleep(0.05)
    assert not _alive_non_zombie(pid)


def _cleanup(parent, child_pid):
    for pid in (child_pid, parent.pid):
        try:
            os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    if parent.poll() is None:
        parent.wait(timeout=10)


def main():
    assert "COUNTEREXAMPLE" in RP.TERMINAL
    assert RP._timeout_seconds(0) is None
    assert RP._timeout_seconds(17) == 17
    strict_braided = {
        "AUTOTQFT_GLOBAL_BRAIDED_COMPLETENESS": "1",
    }
    assert RP._strict_evidence_absent(
        _ring_result_solved(), strict_braided)
    assert not RP._strict_evidence_absent(
        _ring_result_braided_complete(),
        strict_braided)
    # A strict request never changes the terminal meaning of a counterexample:
    # it has no globally solved F parent on which to demand braided coverage.
    assert not RP._strict_evidence_absent(
        _ring_result_counterexample(),
        strict_braided)
    with tempfile.TemporaryDirectory() as td:
        spec_path = os.path.join(td, "R7_999.json")
        with open(spec_path, "w") as fh:
            json.dump({
                "schema": "spec@v1", "ring": "R7_999", "cat": "candidate",
                "labels": ["1", "x"], "unit": "1", "N": [],
                "F": {}, "R": {}, "unrecognised": [],
                "multiplicity_free": True,
            }, fh)
        outdir = os.path.join(td, "run", "R7_999")
        os.makedirs(outdir)
        with open(os.path.join(outdir, "ring_result.json"), "w") as fh:
            json.dump(_ring_result_counterexample(), fh)
        skipped = RP.run_one(
            spec_path, os.path.join(td, "run"), 1, "unused-julia", "unused-project")
        assert skipped["status"] == "SKIP(COUNTEREXAMPLE)"
        assert skipped["ingest"] is None

        # The production scalar door accepts exact-root v3 and retains v1
        # compatibility, but never projects a matrix v3 document onto the
        # scalar runner.
        v3_path = os.path.join(td, "v3-scalar.json")
        with open(v3_path, "w") as handle:
            json.dump(_spec_v3_scalar(), handle)
        v3_run = os.path.join(td, "v3-run")
        v3_result = RP.run_one(
            v3_path, v3_run, 0,
            "/usr/bin/false", "unused-project")
        assert v3_result["status"] == "RUNNER_ERROR"

        matrix_path = os.path.join(td, "v3-matrix.json")
        with open(matrix_path, "w") as handle:
            json.dump(_spec_v3_matrix(), handle)
        matrix_result = RP.run_one(
            matrix_path, os.path.join(td, "matrix-run"), 0,
            "/usr/bin/false", "unused-project")
        assert matrix_result["status"] == "INPUT_INVALID"

        # The production byte boundary must reject an ambiguous document before
        # either duplicate member can be selected by the host JSON parser.  It
        # must also do so before creating per-ring run debris.
        duplicate_path = os.path.join(td, "duplicate-schema.json")
        duplicate_text = json.dumps(
            _spec_v3_scalar(), sort_keys=True, separators=(",", ":"))
        with open(duplicate_path, "w") as handle:
            handle.write('{"schema":"spec@v1",' + duplicate_text[1:])
        duplicate_run = os.path.join(td, "duplicate-run")
        duplicate_result = RP.run_one(
            duplicate_path, duplicate_run, 0,
            "/usr/bin/false", "unused-project")
        assert duplicate_result["status"] == "INPUT_INVALID"
        assert "duplicate JSON key" in duplicate_result["quarantine"][1]
        assert not os.path.exists(duplicate_run)

    parent, child_pid = _spawn_tree()
    try:
        snapshot = RP._process_snapshot()
        tree = RP._process_tree(parent.pid, snapshot)
        assert {row[0] for row in tree} == {parent.pid, child_pid}
        assert sum(row[2] for row in tree) > 0
        killed = RP._kill_process_tree(parent.pid, snapshot)
        assert {parent.pid, child_pid} <= killed
        parent.wait(timeout=10)
        _wait_dead(child_pid)
    finally:
        _cleanup(parent, child_pid)

    parent, child_pid = _spawn_tree()
    try:
        with RP._LOCK:
            RP._CHILDREN[parent.pid] = "test"
        RP._watchdog_sample(1e-9)
        parent.wait(timeout=10)
        with RP._LOCK:
            assert parent.pid in RP._MEM_KILLED
            assert RP._PEAK_TREE_RSS_KB[parent.pid] > 0
        _wait_dead(child_pid)
    finally:
        with RP._LOCK:
            RP._CHILDREN.pop(parent.pid, None)
            RP._MEM_KILLED.discard(parent.pid)
            RP._PEAK_TREE_RSS_KB.pop(parent.pid, None)
        _cleanup(parent, child_pid)
    print("ring_pipeline_test: aggregate RSS and exact worker-tree kill pass")


if __name__ == "__main__":
    main()
