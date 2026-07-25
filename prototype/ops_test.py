"""Focused process-group regression for the campaign operations layer."""
import os
import signal
import subprocess
import sys
import tempfile
import time

import ops


def main():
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
    print("ops_test: campaign kill terminates the exact worker process group")


if __name__ == "__main__":
    main()
