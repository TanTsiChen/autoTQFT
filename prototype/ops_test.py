"""Focused process-group regression for the campaign operations layer."""
import json
import os
import signal
import shutil
import subprocess
import sys
import tempfile
import time

import ops
import production_specs as PROD
import theory_boundary_gate as BOUNDARY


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
        "ops_test: resume resources, retry progress, frozen autonomous "
        "manifest/spec binding, no-ingest staging, source/control firewall, "
        "and exact process-group kill pass")


if __name__ == "__main__":
    main()
