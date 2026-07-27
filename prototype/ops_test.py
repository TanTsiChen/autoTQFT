"""Focused process-group regression for the campaign operations layer."""
import json
import os
import signal
import subprocess
import sys
import tempfile
import time

import ops


def main():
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
        "ops_test: resume resources, retry progress, "
        "and exact process-group kill pass")


if __name__ == "__main__":
    main()
