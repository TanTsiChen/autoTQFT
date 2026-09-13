"""Focused process-tree resource-control regression for ring_pipeline."""
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

import ring_pipeline as RP
from db_schema_test import (
    _ring_result_counterexample,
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
    assert RP._timeout_seconds(0) is None
    assert RP._timeout_seconds(17) == 17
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
        # Neither a terminal status, malformed result nor an interrupted
        # directory is this request's proof. Refusal must preserve all bytes
        # and start no worker, including a changed scientific request.
        previous = _ring_result_counterexample()
        previous["ring"] = "different-input"
        result_path = Path(outdir, "ring_result.json")
        log_path = Path(outdir, "runner.log")
        log_path.write_bytes(b"preserved previous log")
        with patch.object(RP.subprocess, "Popen", side_effect=AssertionError("reused old output")):
            for raw in (json.dumps(previous).encode(), b"incomplete JSON", None):
                if raw is None:
                    result_path.unlink()
                else:
                    result_path.write_bytes(raw)
                for strict in ("0", "1"):
                    with patch.dict(os.environ, {"AUTOTQFT_GLOBAL_BRAIDED_COMPLETENESS": strict}):
                        refused = RP.run_one(spec_path, os.path.join(td, "run"), 1, "unused", "unused")
                    assert refused["status"] == "OUTPUT_EXISTS" and refused["ingest"] is None
                    assert (result_path.read_bytes() if result_path.exists() else None) == raw
                    assert log_path.read_bytes() == b"preserved previous log"

            for name in ("../outside", "/absolute", "a/b", "a\\b", ".", "..", "bad\x00name"):
                invalid = _spec_v3_scalar()
                invalid["ring"] = name
                Path(spec_path).write_text(json.dumps(invalid))
                refused = RP.run_one(spec_path, os.path.join(td, "invalid-run"), 0, "unused", "unused")
                assert refused["status"] == "INPUT_INVALID" and refused["ingest"] is None
                assert not Path(td, "invalid-run").exists()

            ordinary = _spec_v3_scalar()
            ordinary["ring"] = "linked"
            Path(spec_path).write_text(json.dumps(ordinary))
            linked_root = Path(td, "linked-run")
            linked_root.mkdir()
            target = Path(td, "absent-target")
            (linked_root / "linked").symlink_to(target, target_is_directory=True)
            refused = RP.run_one(spec_path, str(linked_root), 0, "unused", "unused")
            assert refused["status"] == "OUTPUT_EXISTS" and not target.exists()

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

        # One atomic directory owner for concurrent requests sharing a label;
        # the short failing executable is deliberate, not a scientific solver.
        with patch.object(RP.subprocess, "Popen", wraps=RP.subprocess.Popen) as launches:
            with ThreadPoolExecutor(max_workers=2) as pool:
                outcomes = list(pool.map(lambda _: RP.run_one(
                    v3_path, os.path.join(td, "collision-run"), 0,
                    "/usr/bin/false", "unused-project"), range(2)))
        assert sorted(row["status"] for row in outcomes) == ["OUTPUT_EXISTS", "RUNNER_ERROR"]
        assert launches.call_count == 1 and all(row["ingest"] is None for row in outcomes)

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
    print("ring_pipeline_test: fresh output ownership, unchanged old bytes, aggregate RSS and exact worker-tree kill pass")


if __name__ == "__main__":
    main()
