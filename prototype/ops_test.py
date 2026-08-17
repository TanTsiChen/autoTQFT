"""Focused process-group regression for the campaign operations layer."""
import json
import os
import signal
import shutil
import subprocess
import sys
import tempfile
import time
from types import SimpleNamespace

import ops
import production_specs as PROD
import theory_boundary_gate as BOUNDARY


class _CommandResult:
    def __init__(self, returncode=0, stdout="", stderr=""):
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


def _test_ship_runs_one_gate_on_the_exact_commit():
    original_work = ops.WORK
    original_repo = ops.REPO
    original_sh = ops._sh
    original_run = ops.subprocess.run
    calls = []
    tested_head = "a" * 40

    def fake_run(command, **kwargs):
        calls.append(("run", command, kwargs))
        return _CommandResult()

    def fake_sh(command, **kwargs):
        calls.append(("sh", command, kwargs))
        if "symbolic-ref" in command:
            return _CommandResult(stdout="symmetry-next\n")
        if "branch.symmetry-next.remote" in command:
            return _CommandResult(stdout="origin\n")
        if "branch.symmetry-next.merge" in command:
            return _CommandResult(stdout="refs/heads/main\n")
        if "diff" in command and "--name-only" in command:
            return _CommandResult(stdout="prototype/current.py\0")
        if "diff" in command and "--quiet" in command:
            return _CommandResult()
        if "ls-files" in command:
            return _CommandResult(stdout="")
        if "status" in command and "-z" in command:
            return _CommandResult(stdout=" M prototype/current.py\0")
        if "rev-parse" in command:
            return _CommandResult(stdout=tested_head + "\n")
        if "status" in command:
            return _CommandResult(stdout="")
        if "push" in command:
            return _CommandResult(stdout="pushed\n")
        raise AssertionError("unexpected ship command: %r" % (command,))

    with tempfile.TemporaryDirectory(prefix="autotqft-ops-ship-") as root:
        ops.WORK = root
        ops.REPO = "/repository"
        ops._sh = fake_sh
        ops.subprocess.run = fake_run
        try:
            ops.cmd_ship(SimpleNamespace(
                files=["prototype/current.py"], message="test checkpoint"))
        finally:
            ops.WORK = original_work
            ops.REPO = original_repo
            ops._sh = original_sh
            ops.subprocess.run = original_run

    commands = [row[1] for row in calls]
    assert [
        "git", "-C", "/repository", "add", "--",
        "prototype/current.py"] in commands
    assert [
        "git", "-C", "/repository", "commit", "-q", "-m",
        "test checkpoint"] in commands
    assert commands.count([
        "git", "-C", "/repository", "rev-parse", "HEAD"]) == 2
    assert commands.count([
        "git", "-C", "/repository", "status", "--porcelain=v1"]) == 2
    assert ["sh", "/repository/scripts/prepush_suites.sh"] in commands
    push = commands[-1]
    assert push == [
        "git", "-C", "/repository", "push", "--no-verify", "origin",
        tested_head + ":refs/heads/main"]
    assert sum(
        command == ["sh", "/repository/scripts/prepush_suites.sh"]
        for command in commands) == 1


def _test_ship_rejects_head_change_during_gate():
    original_work = ops.WORK
    original_repo = ops.REPO
    original_sh = ops._sh
    original_run = ops.subprocess.run
    rev_parse_calls = {"count": 0}
    pushed = {"value": False}

    def fake_run(_command, **_kwargs):
        return _CommandResult()

    def fake_sh(command, **_kwargs):
        if "symbolic-ref" in command:
            return _CommandResult(stdout="symmetry-next\n")
        if "branch.symmetry-next.remote" in command:
            return _CommandResult(stdout="origin\n")
        if "branch.symmetry-next.merge" in command:
            return _CommandResult(stdout="refs/heads/main\n")
        if "diff" in command and "--name-only" in command:
            return _CommandResult(stdout="prototype/current.py\0")
        if "diff" in command and "--quiet" in command:
            return _CommandResult()
        if "ls-files" in command:
            return _CommandResult(stdout="")
        if "status" in command and "-z" in command:
            return _CommandResult(stdout=" M prototype/current.py\0")
        if "rev-parse" in command:
            rev_parse_calls["count"] += 1
            identity = "a" * 40 if rev_parse_calls["count"] == 1 else "b" * 40
            return _CommandResult(stdout=identity + "\n")
        if "status" in command:
            return _CommandResult(stdout="")
        if "push" in command:
            pushed["value"] = True
            return _CommandResult(stdout="pushed\n")
        raise AssertionError("unexpected ship command: %r" % (command,))

    with tempfile.TemporaryDirectory(prefix="autotqft-ops-ship-race-") as root:
        ops.WORK = root
        ops.REPO = "/repository"
        ops._sh = fake_sh
        ops.subprocess.run = fake_run
        try:
            try:
                ops.cmd_ship(SimpleNamespace(
                    files=["prototype/current.py"], message="test checkpoint"))
            except SystemExit as exc:
                assert "HEAD changed" in str(exc)
            else:
                raise AssertionError("ship accepted an untested replacement HEAD")
        finally:
            ops.WORK = original_work
            ops.REPO = original_repo
            ops._sh = original_sh
            ops.subprocess.run = original_run

    assert rev_parse_calls["count"] == 2
    assert pushed["value"] is False


def _test_ship_rejects_dirty_worktree_before_gate():
    original_work = ops.WORK
    original_repo = ops.REPO
    original_sh = ops._sh
    original_run = ops.subprocess.run
    calls = []
    status_calls = {"count": 0}

    def fake_run(command, **_kwargs):
        calls.append(command)
        return _CommandResult()

    def fake_sh(command, **_kwargs):
        calls.append(command)
        if "symbolic-ref" in command:
            return _CommandResult(stdout="symmetry-next\n")
        if "branch.symmetry-next.remote" in command:
            return _CommandResult(stdout="origin\n")
        if "branch.symmetry-next.merge" in command:
            return _CommandResult(stdout="refs/heads/main\n")
        if "diff" in command and "--name-only" in command:
            return _CommandResult(stdout="prototype/current.py\0")
        if "diff" in command and "--quiet" in command:
            return _CommandResult()
        if "ls-files" in command:
            return _CommandResult(stdout="")
        if "status" in command and "-z" in command:
            return _CommandResult(stdout=" M prototype/current.py\0")
        if "rev-parse" in command:
            return _CommandResult(stdout="a" * 40 + "\n")
        if "status" in command:
            status_calls["count"] += 1
            return _CommandResult(stdout=" M unrelated.py\n")
        raise AssertionError("unexpected ship command: %r" % (command,))

    with tempfile.TemporaryDirectory(prefix="autotqft-ops-ship-dirty-") as root:
        ops.WORK = root
        ops.REPO = "/repository"
        ops._sh = fake_sh
        ops.subprocess.run = fake_run
        try:
            try:
                ops.cmd_ship(SimpleNamespace(
                    files=["prototype/current.py"], message="test checkpoint"))
            except SystemExit as exc:
                assert "gate was not started" in str(exc)
            else:
                raise AssertionError("ship ran a gate on a dirty worktree")
        finally:
            ops.WORK = original_work
            ops.REPO = original_repo
            ops._sh = original_sh
            ops.subprocess.run = original_run

    assert ["sh", "/repository/scripts/prepush_suites.sh"] not in calls


def _test_ship_rejects_preexisting_index_and_unselected_worktree():
    original_work = ops.WORK
    original_repo = ops.REPO
    original_sh = ops._sh
    original_run = ops.subprocess.run
    run_calls = []

    def fake_run(command, **_kwargs):
        run_calls.append(command)
        return _CommandResult()

    def base(command, **_kwargs):
        if "symbolic-ref" in command:
            return _CommandResult(stdout="symmetry-next\n")
        if "branch.symmetry-next.remote" in command:
            return _CommandResult(stdout="origin\n")
        if "branch.symmetry-next.merge" in command:
            return _CommandResult(stdout="refs/heads/main\n")
        raise AssertionError("unexpected ship command: %r" % (command,))

    with tempfile.TemporaryDirectory(prefix="autotqft-ops-ship-scope-") as root:
        ops.WORK = root
        ops.REPO = "/repository"
        ops.subprocess.run = fake_run
        try:
            def staged(command, **kwargs):
                if "diff" in command and "--cached" in command:
                    return _CommandResult(returncode=1)
                return base(command, **kwargs)

            ops._sh = staged
            try:
                ops.cmd_ship(SimpleNamespace(
                    files=["prototype/current.py"], message="test checkpoint"))
            except SystemExit as exc:
                assert "initially empty index" in str(exc)
            else:
                raise AssertionError("ship accepted a preexisting staged set")
            assert run_calls == []

            def unrelated(command, **kwargs):
                if "diff" in command and "--cached" in command:
                    return _CommandResult()
                if "status" in command and "-z" in command:
                    if "--" in command:
                        return _CommandResult(
                            stdout=" M prototype/current.py\0")
                    return _CommandResult(
                        stdout=" M prototype/current.py\0 M unrelated.py\0")
                return base(command, **kwargs)

            ops._sh = unrelated
            try:
                ops.cmd_ship(SimpleNamespace(
                    files=["prototype/current.py"], message="test checkpoint"))
            except SystemExit as exc:
                assert "outside the requested ship files" in str(exc)
            else:
                raise AssertionError("ship accepted unselected worktree changes")
            assert run_calls == []
        finally:
            ops.WORK = original_work
            ops.REPO = original_repo
            ops._sh = original_sh
            ops.subprocess.run = original_run


def _test_ship_lock_has_no_elapsed_expiry():
    original_work = ops.WORK
    with tempfile.TemporaryDirectory(prefix="autotqft-ops-ship-lock-") as root:
        lock_path = os.path.join(root, "ops_ship.lock")
        lock = open(lock_path, "a+", encoding="utf-8")
        ops.fcntl.flock(lock.fileno(), ops.fcntl.LOCK_EX | ops.fcntl.LOCK_NB)
        os.utime(lock_path, (0, 0))
        ops.WORK = root
        try:
            try:
                ops.cmd_ship(SimpleNamespace(
                    files=["prototype/current.py"], message="test checkpoint"))
            except SystemExit as exc:
                assert "ship is in flight" in str(exc)
            else:
                raise AssertionError("ship ignored a held old-mtime lock")
        finally:
            ops.WORK = original_work
            ops.fcntl.flock(lock.fileno(), ops.fcntl.LOCK_UN)
            lock.close()


def main():
    _test_ship_runs_one_gate_on_the_exact_commit()
    _test_ship_rejects_head_change_during_gate()
    _test_ship_rejects_dirty_worktree_before_gate()
    _test_ship_rejects_preexisting_index_and_unselected_worktree()
    _test_ship_lock_has_no_elapsed_expiry()
    base_campaign = {
        "kind": "nocat",
        "snap_dir": "/tmp/snapshot",
        "run_dir": "/tmp/run",
        "items": ["/tmp/spec.json"],
        "budget": 3600,
        "jobs": 1,
        "mem_envelope_gb": 8.0,
    }
    inherited, budget, jobs, memory = ops._resume_pipeline_command(
        base_campaign)
    assert budget == 3600 and jobs == 1 and memory == 8.0
    assert inherited[-3:] == [
        "--mem-envelope-gb", "8.0", "/tmp/spec.json"]
    raised, budget, jobs, memory = ops._resume_pipeline_command(
        base_campaign, budget_override=14400, jobs_override=2,
        mem_envelope_override=12.0)
    assert budget == 14400 and jobs == 2 and memory == 12.0
    assert raised[raised.index("--budget") + 1] == "14400"
    assert raised[raised.index("--jobs") + 1] == "2"
    assert raised[raised.index("--mem-envelope-gb") + 1] == "12.0"
    no_timeout, budget, _, _ = ops._resume_pipeline_command(
        base_campaign, budget_override=0)
    assert budget == 0
    assert no_timeout[no_timeout.index("--budget") + 1] == "0"
    unbounded, _, _, memory = ops._resume_pipeline_command(
        base_campaign, mem_envelope_override=0)
    assert memory == 0.0 and "--mem-envelope-gb" not in unbounded
    production_campaign = dict(base_campaign, kind="production")
    production_resume, _, _, _ = ops._resume_pipeline_command(
        production_campaign)
    assert "--no-ingest" in production_resume
    initial_production = ops._pipeline_command(
        "production", "/snapshot", "/run", ["/spec.json"], 0, 2, 0)
    assert "--no-ingest" in initial_production
    assert initial_production[
        initial_production.index("--budget") + 1] == "0"
    for kwargs in (
            {"budget_override": -1},
            {"jobs_override": 0},
            {"mem_envelope_override": -1},
            {"mem_envelope_override": float("nan")},
            {"mem_envelope_override": float("inf")}):
        try:
            ops._resume_pipeline_command(base_campaign, **kwargs)
        except ValueError:
            pass
        else:
            raise AssertionError(
                "invalid campaign resume resources were accepted")

    with tempfile.TemporaryDirectory(prefix="autotqft-ops-progress-") as root:
        run_dir = os.path.join(root, "run")
        os.makedirs(run_dir)
        log_path = os.path.join(root, "campaign.log")
        with open(log_path, "w") as fh:
            fh.writelines("R7_%03d.json  EMPTY\n" % i for i in range(36))
        campaign = {
            "run_dir": run_dir,
            "log": log_path,
            "n_items": 18,
        }
        with open(os.path.join(run_dir, "run_summary.json"), "w") as fh:
            json.dump({"rows": [{"status": "EMPTY"} for _ in range(18)]}, fh)
        assert ops._campaign_progress(campaign) == 18
        os.remove(os.path.join(run_dir, "run_summary.json"))
        assert ops._campaign_progress(campaign) == 18

    with tempfile.TemporaryDirectory(
            prefix="autotqft-ops-production-") as root:
        os.makedirs(os.path.join(root, "prototype"))
        os.makedirs(os.path.join(root, "rings"))
        os.makedirs(os.path.join(root, "kb", "registry"))
        for relative in (
                "prototype/production_specs.py",
                "prototype/theory_boundary_gate.py",
                "prototype/db_schema.py",
                "prototype/category_l0_canon.py",
                "prototype/category_l0_release.py",
                "prototype/canonical_identity.py",
                "prototype/kb_identity_v2.py",
                "prototype/identity_domain_registry.py",
                "prototype/identity_domain_registry_proposal.json",
                "prototype/spine_origin.py",
                "prototype/verify_based_ring.py",
                "rings/category_l0_multfree_ranks_1_7_release_v1.json",
                "rings/category_l0_canon_v1.json",
                *(
                    "rings/rings_rank%d.json" % rank
                    for rank in range(1, 8)
                ),
                "kb/registry/profiles.json"):
            source = os.path.join(PROD.REPO, relative)
            target = os.path.join(root, relative)
            shutil.copyfile(source, target)
        shutil.copytree(
            os.path.join(PROD.REPO, "prototype", "schemas"),
            os.path.join(root, "prototype", "schemas"))

        registry, _raw = BOUNDARY.load_registry()
        for entry in registry["entries"]:
            if entry["status"] == "open_gap":
                entry["status"] = "active"
        registry_path = os.path.join(
            root, "prototype", "theory_boundary_registry.json")
        with open(registry_path, "w", encoding="utf-8") as handle:
            json.dump(registry, handle, indent=1, sort_keys=True)

        spec_dir = os.path.join(root, "source-specs")
        manifest = PROD.emit(
            spec_dir, 1, "autonomous_blind_product", repo=root)
        manifest_relative = "production-campaign.json"
        shutil.copyfile(
            os.path.join(spec_dir, "campaign_manifest.json"),
            os.path.join(root, manifest_relative))
        rebound_manifest, items = ops._snapshot_production_inputs(
            root, manifest_relative, spec_dir)
        assert rebound_manifest == manifest and len(items) == 1
        assert os.path.dirname(items[0]) == os.path.join(
            root, "_manifest_bound_production_specs")

        boundary_registry, _raw = BOUNDARY.load_registry(registry_path)
        controls = {
            control
            for entry in boundary_registry["entries"]
            for control in entry["controls"]
        }
        ambient = {
            **{control: "ambient-poison" for control in controls},
            **{
                key: "configured-external-source"
                for key in ops.PRODUCTION_EXTERNAL_SOURCE_ENVIRONMENT
            },
            **{
                key: "99"
                for key in manifest["thread_environment"]
            },
            "AUTOTQFT_TEST_UNRELATED": "retained",
        }
        clean = ops._snapshot_production_environment(
            root, manifest_relative, os.path.dirname(items[0]), ambient,
            verify_registry_closure=False)
        assert not (
            set(clean) & ops.PRODUCTION_EXTERNAL_SOURCE_ENVIRONMENT)
        assert all(
            clean[key] == value
            for key, value in manifest["solver_environment"].items())
        assert all(
            clean[key] == value
            for key, value in manifest["thread_environment"].items())
        assert not (
            (set(clean) & controls) -
            set(manifest["solver_environment"]))
        assert clean["AUTOTQFT_TEST_UNRELATED"] == "retained"

    with tempfile.TemporaryDirectory(prefix="autotqft-ops-group-") as root:
        run_dir = os.path.join(root, "run")
        snap_dir = os.path.join(root, "snapshot")
        os.makedirs(run_dir)
        os.makedirs(snap_dir)
        script = (
            "import subprocess,sys,time; "
            "p=subprocess.Popen([sys.executable,'-c',"
            "'import time; time.sleep(60)',sys.argv[1]]); "
            "print(p.pid,flush=True); time.sleep(60)"
        )
        proc = subprocess.Popen(
            [sys.executable, "-c", script, run_dir],
            stdout=subprocess.PIPE,
            text=True,
            start_new_session=True,
        )
        child_pid = int(proc.stdout.readline().strip())
        campaign = {
            "pid": proc.pid,
            "pgid": proc.pid,
            "run_dir": run_dir,
            "snap_dir": snap_dir,
        }
        try:
            assert ops._campaign_alive(campaign)
            wrong = dict(
                campaign,
                run_dir=run_dir + "-wrong",
                snap_dir=snap_dir + "-wrong",
            )
            try:
                ops._terminate_campaign_group(wrong)
            except RuntimeError:
                pass
            else:
                raise AssertionError(
                    "campaign group termination accepted mismatched identity")
            assert ops._campaign_alive(campaign)
            assert ops._terminate_campaign_group(campaign)
            proc.wait(timeout=10)
            deadline = time.time() + 10
            while ops._campaign_alive(campaign) and time.time() < deadline:
                time.sleep(0.05)
            assert not ops._campaign_alive(campaign)
            deadline = time.time() + 10
            while ops._alive(child_pid) and time.time() < deadline:
                time.sleep(0.05)
            assert not ops._alive(child_pid), "Julia-like child was orphaned"
        finally:
            # This process group was created by this test, so cleanup must not
            # depend on the identity predicate under test.
            if ops._campaign_group_exists(campaign):
                os.killpg(proc.pid, signal.SIGKILL)
            if proc.poll() is None:
                proc.wait(timeout=10)
    print(
        "ops_test: scoped configured-upstream exact-commit single-gate ship, "
        "index/worktree/HEAD race rejection, nonexpiring process lock, "
        "resume resources, retry progress, frozen autonomous "
        "manifest/spec binding, no-ingest staging, source/control firewall, "
        "and exact process-group kill pass")


if __name__ == "__main__":
    main()
