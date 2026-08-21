#!/usr/bin/env python3
"""Cheap adversarial tests for the durable long-task supervisor.

Only tiny Python fixtures are launched.  This file never starts a scientific
or Julia task and has no real-run environment switch.
"""

from __future__ import annotations

import copy
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time


HERE = Path(__file__).resolve().parent
SOURCE = HERE / "durable_long_scientific_task_supervisor.py"
PYTHON = os.path.realpath(sys.executable)


def _run(argv: list[str], *, timeout: float = 15.0) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True, timeout=timeout, check=False)


def _git(repo: Path, *arguments: str) -> str:
    completed = _run(["git", "-C", str(repo), *arguments])
    assert completed.returncode == 0, completed.stderr
    return completed.stdout.strip()


def _canonical(value: object) -> bytes:
    return (json.dumps(
        value, ensure_ascii=True, allow_nan=False, sort_keys=True,
        separators=(",", ":")) + "\n").encode()


def _read(path: Path) -> dict:
    raw = path.read_bytes()
    value = json.loads(raw)
    assert raw == _canonical(value)
    return value


def _write(path: Path, value: dict) -> None:
    path.write_bytes(_canonical(value))


def _expect_reject(argv: list[str], needle: str | None = None) -> None:
    completed = _run(argv)
    assert completed.returncode != 0, completed.stdout
    if needle is not None:
        assert needle in completed.stderr, completed.stderr


def _status(script: Path, state: Path) -> dict:
    completed = _run([
        PYTHON, "-B", str(script), "status", "--state-dir", str(state), "--json"])
    assert completed.returncode == 0, completed.stderr
    value = json.loads(completed.stdout)
    assert set(value) == {"launch", "state", "claim", "observation"}
    return value


def _wait_status(script: Path, state: Path, accepted: set[str],
                 timeout: float = 10.0) -> dict:
    deadline = time.monotonic() + timeout
    last: dict | None = None
    while time.monotonic() < deadline:
        last = _status(script, state)
        if last["state"]["operational_status"] in accepted:
            return last
        time.sleep(0.025)
    raise AssertionError("timed out waiting for %r; last=%r" % (accepted, last))


def _launch_argv(script: Path, repo: Path, commit: str, worker: Path,
                 state: Path, output: Path, protected: list[Path], mode: str,
                 *, run: bool = True) -> list[str]:
    argv = [PYTHON, "-B", str(script), "launch"]
    if run:
        argv.append("--run")
    argv.extend([
        "--task-id", "cheap-%s" % mode,
        "--state-dir", str(state),
        "--output-path", str(output),
        "--repo", str(repo),
        "--expected-commit", commit,
        "--entrypoint", str(worker),
        "--heartbeat-seconds", "0.05",
        "--progress-path", str(output),
        "--progress-path", str(output / "link" / "protected_payload.dat"),
    ])
    for path in protected:
        argv.extend(["--protected-input-root", str(path)])
    argv.extend([
        "--", PYTHON, str(worker), mode, str(output), str(protected[0])])
    return argv


def _load_module():
    specification = importlib.util.spec_from_file_location(
        "durable_supervisor_under_test", SOURCE)
    assert specification is not None and specification.loader is not None
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


def _direct_reject(module, callback) -> None:
    try:
        callback()
    except module.DurableLongTaskRejected:
        return
    raise AssertionError("direct semantic validator unexpectedly accepted mutation")


def main() -> None:
    module = _load_module()
    with tempfile.TemporaryDirectory(prefix="autotqft-durable-cheap-") as raw:
        # Use the canonical no-symlink spelling because the supervisor
        # deliberately refuses every symlink component.
        root = Path(os.path.realpath(raw))
        repo = root / "repo"
        repo.mkdir()
        script = repo / SOURCE.name
        shutil.copyfile(SOURCE, script)
        worker = repo / "tiny_worker.py"
        worker.write_text(
            """#!/usr/bin/env python3
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

mode, output, protected = sys.argv[1:]
if mode == "signal":
    os.kill(os.getpid(), signal.SIGTERM)
Path(output).mkdir()
(Path(output) / "data.txt").write_text("tiny-output", encoding="utf-8")
print("tiny stdout", flush=True)
print("tiny stderr", file=sys.stderr, flush=True)
if mode == "orphan":
    os.symlink(protected, Path(output) / "link")
    descendant = subprocess.Popen([
        os.path.realpath(sys.executable), "-c", "import time; time.sleep(0.9)"])
    (Path(output) / "descendant.pid").write_text(str(descendant.pid))
    time.sleep(0.18)
    raise SystemExit(7)
time.sleep(0.12)
raise SystemExit(0 if mode == "zero" else 7)
""", encoding="utf-8")
        _git(repo, "init", "-q")
        _git(repo, "add", script.name, worker.name)
        _git(repo, "-c", "user.name=Durable Test",
             "-c", "user.email=durable-test@example.invalid",
             "commit", "-qm", "cheap durable fixture")
        commit = _git(repo, "rev-parse", "HEAD")
        _git(repo, "checkout", "-q", "--detach", commit)

        protected = root / "protected"
        protected.mkdir()
        protected_payload = protected / "protected_payload.dat"
        protected_payload.write_text(
            "must-not-be-counted-through-symlink", encoding="utf-8")
        protected_file = root / "second-protected.txt"
        protected_file.write_text("second", encoding="utf-8")
        protected_roots = [protected, protected_file]

        # Default-unrun and exact detached/clean checkout gates.
        no_run_state, no_run_output = root / "no-run-state", root / "no-run-output"
        _expect_reject(_launch_argv(
            script, repo, commit, worker, no_run_state, no_run_output,
            protected_roots, "zero", run=False), "requires --run")
        assert not no_run_state.exists() and not no_run_output.exists()
        _git(repo, "switch", "-q", "-c", "attached-test")
        _expect_reject(_launch_argv(
            script, repo, commit, worker, root / "attached-state",
            root / "attached-output", protected_roots, "zero"), "detached")
        _git(repo, "checkout", "-q", "--detach", commit)
        (repo / "dirty.tmp").write_text("dirty")
        _expect_reject(_launch_argv(
            script, repo, commit, worker, root / "dirty-state",
            root / "dirty-output", protected_roots, "zero"), "clean")
        (repo / "dirty.tmp").unlink()

        # Bidirectional isolation, including state==claim and protected roots.
        equal_output = root / "equal-output"
        equal_state = Path(str(equal_output) + module.OUTPUT_CLAIM_SUFFIX)
        _expect_reject(_launch_argv(
            script, repo, commit, worker, equal_state, equal_output,
            protected_roots, "zero"), "state/claim")
        _expect_reject(_launch_argv(
            script, repo, commit, worker, protected / "mutable-state",
            root / "protected-output", protected_roots, "zero"),
            "protected input/mutable")
        _direct_reject(module, lambda: module._require_bidirectional_disjoint(
            "/tmp/a", "/tmp/a/b", "one-fault"))
        _direct_reject(module, lambda: module._require_bidirectional_disjoint(
            "/tmp/a/b", "/tmp/a", "one-fault"))

        # Main integration: direct child exits but its process group remains.
        state, output = root / "orphan-state", root / "orphan-output"
        launched = _run(_launch_argv(
            script, repo, commit, worker, state, output,
            protected_roots, "orphan"))
        assert launched.returncode == 0, launched.stderr
        assert "launched task_id=cheap-orphan" in launched.stdout
        acknowledged_pid = int(re.search(
            r"supervisor_pid=(\d+)", launched.stdout).group(1))
        draining = _wait_status(
            script, state, {"PROCESS_GROUP_DRAINING_AFTER_CHILD_EXIT"})
        drain_state = draining["state"]
        assert drain_state["supervisor_pid"] == acknowledged_pid
        assert drain_state["supervisor_pgid"] == acknowledged_pid
        assert drain_state["termination"]["wait_status_available"] is True
        assert drain_state["termination"]["exit_code"] == 7
        assert drain_state["process_group_drained"] is False
        assert drain_state["operational_status"] not in module._TERMINAL_OPERATIONAL_STATES
        sequence = drain_state["heartbeat_sequence"]
        later = _wait_status(
            script, state, {"PROCESS_GROUP_DRAINING_AFTER_CHILD_EXIT"})
        deadline = time.monotonic() + 0.4
        while (later["state"]["heartbeat_sequence"] <= sequence and
               time.monotonic() < deadline):
            time.sleep(0.06)
            later = _status(script, state)
        assert later["state"]["heartbeat_sequence"] > sequence
        assert later["state"]["operational_status"] == "PROCESS_GROUP_DRAINING_AFTER_CHILD_EXIT"

        launch = draining["launch"]
        binding = launch["state_directory_binding"]
        # Internal child argv is bound to launch ID and directory device/inode.
        duplicate = _run([
            PYTHON, "-B", str(script), "_supervise", "--state-dir", str(state),
            "--expected-launch-id", launch["launch_id"],
            "--expected-state-device", str(binding["device"]),
            "--expected-state-inode", str(binding["inode"])])
        assert duplicate.returncode != 0
        wrong_id = _run([
            PYTHON, "-B", str(script), "_supervise", "--state-dir", str(state),
            "--expected-launch-id", "wrong",
            "--expected-state-device", str(binding["device"]),
            "--expected-state-inode", str(binding["inode"])])
        assert wrong_id.returncode != 0

        terminal = _wait_status(script, state, module._TERMINAL_OPERATIONAL_STATES)
        deadline = time.monotonic() + 5.0
        while (terminal["state"]["postflight_complete"] is not True and
               time.monotonic() < deadline):
            time.sleep(0.025)
            terminal = _status(script, state)
        final = terminal["state"]
        assert final["operational_status"] == "PROCESS_EXITED_NONZERO"
        assert final["termination"]["exit_code"] == 7
        assert final["process_group_drained"] is True
        assert final["postflight_complete"] is True
        assert final["state_sequence"] > 0
        assert final["previous_state_sha256"].startswith(module._STATE_DIGEST_PREFIX)
        assert final["state_sha256"] == module._state_digest(final)
        assert final["stdout"]["available"] is True
        assert final["stderr"]["available"] is True
        assert final["protected_inputs_at_exit"] == [True, True, True]
        assert launch["command"]["raw_argv_persisted"] is True
        assert launch["command"]["shell_used"] is False
        assert [item["path"] for item in launch["protected_input_roots"]] == [
            str(protected), str(protected_file), str(repo)]
        assert all(set(item) == {"path", "kind", "device", "inode"}
                   for item in launch["protected_input_roots"])
        assert terminal["claim"] == module._claim_for_launch(launch)
        for authority in (
                launch["authority_boundaries"], final["authority_boundaries"],
                terminal["claim"]["authority_boundaries"],
                terminal["observation"]["authority_boundaries"]):
            assert authority == module._AUTHORITY_BOUNDARY
        progress = {row["path"]: row for row in final["progress"]}
        linked = progress[str(output / "link" / "protected_payload.dat")]
        assert linked["scan_error"] == "SYMLINK_COMPONENT_REJECTED"
        assert linked["regular_file_bytes"] == 0
        assert progress[str(output)]["symlink_count"] == 1
        assert (progress[str(output)]["regular_file_bytes"] <
                protected_payload.stat().st_size + 1000)

        # CHILD_STARTED and direct wait status records do not need progress.
        initial = module._initial_state(launch)
        original_progress = module._progress_snapshot
        module._progress_snapshot = lambda _paths: (_ for _ in ()).throw(RuntimeError("boom"))
        try:
            started = module._child_started_state(initial, 12345, time.time_ns())
            running_before_wait = copy.deepcopy(started)
            running_before_wait["operational_status"] = "PROCESS_RUNNING"
            running_before_wait["progress"] = copy.deepcopy(final["progress"])
            waited = module._direct_wait_state(running_before_wait, 7)
        finally:
            module._progress_snapshot = original_progress
        module._validate_state(started, launch)
        module._validate_state(waited, launch)
        assert started["progress"] == []
        assert waited["progress"] == running_before_wait["progress"]

        # Semantic exact validators reject forged IDs, bool-as-int and no-wait terminals.
        bad_launch = copy.deepcopy(launch)
        bad_launch["heartbeat_seconds"] = 0.06
        _direct_reject(module, lambda: module._validate_launch(bad_launch))
        bad_bool_launch = copy.deepcopy(launch)
        bad_bool_launch["state_directory_binding"]["device"] = True
        body = dict(bad_bool_launch); body.pop("launch_id")
        bad_bool_launch["launch_id"] = module._launch_id(body)
        _direct_reject(module, lambda: module._validate_launch(bad_bool_launch))
        one_field_state = copy.deepcopy(final)
        one_field_state["task_id"] = "one-field-forgery"
        _direct_reject(module, lambda: module._validate_state(one_field_state, launch))
        bad_terminal = copy.deepcopy(final)
        bad_terminal["termination"] = None
        module._seal_state(bad_terminal)
        _direct_reject(module, lambda: module._validate_state(bad_terminal, launch))
        bad_group_bool = copy.deepcopy(final)
        bad_group_bool["process_group_drained"] = 1
        module._seal_state(bad_group_bool)
        _direct_reject(module, lambda: module._validate_state(bad_group_bool, launch))
        failure = module._failure_state(initial, RuntimeError("one fault"), True)
        module._validate_state(failure, launch)
        assert failure["operational_status"] not in module._TERMINAL_OPERATIONAL_STATES
        forged_failure = copy.deepcopy(failure)
        forged_failure["operational_status"] = "PROCESS_EXITED_NONZERO"
        _direct_reject(module, lambda: module._validate_state(forged_failure, launch))

        launch_path = state / module.LAUNCH_FILE
        state_path = state / module.STATE_FILE
        claim_path = Path(launch["output_claim_path"])
        launch_raw, state_raw, claim_raw = (
            launch_path.read_bytes(), state_path.read_bytes(), claim_path.read_bytes())

        # Full join rejects one-fault canonical tampering in every authority document.
        tampered_launch = copy.deepcopy(launch)
        tampered_launch["task_id"] = "forged-task"
        _write(launch_path, tampered_launch)
        _expect_reject([
            PYTHON, "-B", str(script), "status", "--state-dir", str(state)],
            "launch ID")
        launch_path.write_bytes(launch_raw)

        tampered_state = copy.deepcopy(final)
        tampered_state["authority_boundaries"]["scientific_authority"] = True
        _write(state_path, tampered_state)
        _expect_reject([
            PYTHON, "-B", str(script), "status", "--state-dir", str(state)])
        state_path.write_bytes(state_raw)

        tampered_claim = copy.deepcopy(terminal["claim"])
        tampered_claim["authority_boundaries"]["release_authority"] = True
        _write(claim_path, tampered_claim)
        _expect_reject([
            PYTHON, "-B", str(script), "status", "--state-dir", str(state)],
            "authority")
        claim_path.write_bytes(claim_raw)

        # Claim reads use O_NOFOLLOW and compare the exact claim body.
        claim_backup = root / "claim-backup"
        os.replace(claim_path, claim_backup)
        os.symlink(protected_payload, claim_path)
        _expect_reject([
            PYTHON, "-B", str(script), "status", "--state-dir", str(state)])
        claim_path.unlink()
        os.replace(claim_backup, claim_path)
        assert _status(script, state)["state"]["operational_status"] == "PROCESS_EXITED_NONZERO"

        # Replacing a protected file changes only verdict-inert exit observation,
        # never authority; the persisted binding remains exact.
        protected_file.unlink()
        protected_file.write_text("replacement")
        assert not module._same_path_binding(
            launch["protected_input_roots"][1], "protected input")

        # Public direct-definition, production-alias, guard-alias, and external
        # callpoint one-fault mutations are rejected before dispatch.
        original_validate = module._validate_launch
        original_names = module._DEFINITION_NAMES
        module._validate_launch = lambda value: value
        module._DEFINITION_NAMES = tuple(
            name for name in original_names if name != "_validate_launch")
        try:
            _direct_reject(module, lambda: module.main([
                "status", "--state-dir", str(state), "--json"]))
        finally:
            module._validate_launch = original_validate
            module._DEFINITION_NAMES = original_names
        original_dispatch = module._PRODUCTION_DISPATCH
        module._PRODUCTION_DISPATCH = lambda _argv: 0
        module._DEFINITION_NAMES = ()
        try:
            _direct_reject(module, lambda: module.main(["--help"]))
        finally:
            module._PRODUCTION_DISPATCH = original_dispatch
            module._DEFINITION_NAMES = original_names
        original_guard = module._guard_public_closure
        module._guard_public_closure = lambda: None
        module._PRODUCTION_DISPATCH = lambda _argv: 0
        try:
            _direct_reject(module, lambda: module.main(["--help"]))
        finally:
            module._guard_public_closure = original_guard
            module._PRODUCTION_DISPATCH = original_dispatch
        original_popen = module.subprocess.Popen
        module.subprocess.Popen = lambda *args, **kwargs: None
        module._DEFINITION_NAMES = ()
        try:
            _direct_reject(module, lambda: module.main(["--help"]))
        finally:
            module.subprocess.Popen = original_popen
            module._DEFINITION_NAMES = original_names

        # Terminal replay is single-use; exact correct internal argv cannot relaunch.
        replay = _run([
            PYTHON, "-B", str(script), "_supervise", "--state-dir", str(state),
            "--expected-launch-id", launch["launch_id"],
            "--expected-state-device", str(binding["device"]),
            "--expected-state-inode", str(binding["inode"])])
        assert replay.returncode != 0

        # Fresh-output and retained-claim collisions never overwrite the target.
        collision_output = root / "collision-output"
        collision_output.write_text("owned")
        _expect_reject(_launch_argv(
            script, repo, commit, worker, root / "collision-state",
            collision_output, [protected], "zero"), "must not already exist")
        assert collision_output.read_text() == "owned"
        claimed_output, claimed_state = root / "claimed-output", root / "claimed-state"
        claimed_path = Path(str(claimed_output) + module.OUTPUT_CLAIM_SUFFIX)
        claimed_path.write_text("owned claim")
        _expect_reject(_launch_argv(
            script, repo, commit, worker, claimed_state,
            claimed_output, [protected], "zero"), "must not already exist")
        assert claimed_path.read_text() == "owned claim"

        # Cheap zero and signal wait statuses exercise the remaining terminal forms.
        for mode, expected, expected_code, expected_signal in (
                ("zero", "PROCESS_EXITED_ZERO", 0, None),
                ("signal", "PROCESS_EXITED_SIGNAL", None, signal.SIGTERM)):
            mode_state, mode_output = root / (mode + "-state"), root / (mode + "-output")
            result = _run(_launch_argv(
                script, repo, commit, worker, mode_state, mode_output,
                [protected], mode))
            assert result.returncode == 0, result.stderr
            mode_final = _wait_status(script, mode_state, {expected})["state"]
            assert mode_final["termination"]["exit_code"] == expected_code
            assert mode_final["termination"]["signal_number"] == expected_signal
            assert mode_final["process_group_drained"] is True

    print("durable long-task supervisor cheap adversarial checks passed")


if __name__ == "__main__":
    main()
