#!/usr/bin/env python3
"""Hermetic contract tests for the governed positive-strata barrier."""
import json
import copy
import os
import shutil
import subprocess
import tempfile
from unittest import mock

import positive_strata as ps


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
MANIFEST = os.path.join(HERE, "campaigns", "positive_strata_v1.json")


def reject(fn, text):
    try:
        fn()
    except ValueError as exc:
        assert text in str(exc), (text, str(exc))
    else:
        raise AssertionError("expected rejection containing %r" % text)


manifest = ps.load_manifest(MANIFEST)
assert manifest["source"]["data_tree"] == {
    "algorithm": "autotqft-tree-sha256-nul@v1",
    "n_files": 5038,
    "root_contract": "anyonwiki-data-root@v1",
    "sha256": "ef0313c722ea5db0d7224f3aaf8ca5d9a2d128731105947ed856b1aca0c32ded",
}
watchdogs_off = copy.deepcopy(manifest["execution"])
watchdogs_off["budget_seconds"] = 0
watchdogs_off["mem_envelope_gb"] = 0
ps._validate_execution(watchdogs_off)
bad_resource_policy = copy.deepcopy(watchdogs_off)
bad_resource_policy["resource_policy"].pop("time_is_hard_constraint")
reject(
    lambda: ps._validate_execution(bad_resource_policy),
    "scientifically non-semantic")

# The manifest remains loadable after its writer has replaced the exact bound
# predecessor.  The released state is accepted only with complete manifest,
# target, witness-replay, and evidence-digest receipts.
released = json.load(open(os.path.join(HERE, "fixtures", "s2_w7_campaign.json")))
manifest_sha256 = ps._sha_file(MANIFEST)
assert ps._validate_released_fixture(
    released, manifest, manifest_sha256) == set(manifest["targets"])
bad_release = copy.deepcopy(released)
bad_release["campaign"]["manifest_sha256"] = "0" * 64
reject(
    lambda: ps._validate_released_fixture(bad_release, manifest, manifest_sha256),
    "not manifest-bound")
bad_release = copy.deepcopy(released)
bad_release["targets"].pop()
reject(
    lambda: ps._validate_released_fixture(bad_release, manifest, manifest_sha256),
    "coverage is incomplete")
bad_release = copy.deepcopy(released)
bad_release["targets"][2]["witnesses"][0]["replay_checks"]["cofactor_identity_bub_s"] = False
reject(
    lambda: ps._validate_released_fixture(bad_release, manifest, manifest_sha256),
    "malformed or unreplayed")

# No external answer-key location or host thread setting reaches a governed child.
poisoned = {
    key: "poison" for key in
    ps.EXTERNAL_ENV | ps.STRATA_ENV | ps.THREAD_ENV
}
poisoned["PRESERVED_CONTROL"] = "yes"
child = ps.algorithm_env(manifest, poisoned)
assert all(key not in child for key in ps.EXTERNAL_ENV)
assert child["PRESERVED_CONTROL"] == "yes"
assert all(child[key] == "1" for key in ps.THREAD_ENV)
assert child["AUTOTQFT_KNIFE_DB"] == "2,3,4,6,8"
assert child["AUTOTQFT_STRATA_BOUNDED_GB"] == "std"

# The launch path set is ordered, duplicate-free, and confined to one governed directory.
with tempfile.TemporaryDirectory() as td:
    first = os.path.join(td, "a.json")
    second = os.path.join(td, "b.json")
    for path in (first, second):
        with open(path, "w") as handle:
            json.dump({}, handle)
    with mock.patch.object(ps, "resolve_specs", return_value=[first, second]):
        assert ps.validate_spec_paths("manifest", [first, second]) == [
            os.path.realpath(first), os.path.realpath(second)]
        reject(
            lambda: ps.validate_spec_paths("manifest", [second, first]),
            "canonical target order")
        reject(
            lambda: ps.validate_spec_paths("manifest", [first, first]),
            "duplicate specs")
        with tempfile.TemporaryDirectory() as other:
            third = os.path.join(other, "b.json")
            with open(third, "w") as handle:
                json.dump({}, handle)
            reject(
                lambda: ps.validate_spec_paths("manifest", [first, third]),
                "one governed directory")

# A campaign snapshot is the exact tracked prototype tree, not merely a claimed commit.
with tempfile.TemporaryDirectory() as td:
    source = os.path.join(td, "repo")
    snapshot = os.path.join(td, "snapshot", "prototype")
    os.makedirs(os.path.join(source, "prototype", "nested"))
    with open(os.path.join(source, "prototype", "worker.py"), "w") as handle:
        handle.write("print('pinned')\n")
    executable = os.path.join(source, "prototype", "nested", "runner")
    with open(executable, "w") as handle:
        handle.write("#!/bin/sh\nexit 0\n")
    os.chmod(executable, 0o755)
    subprocess.run(["git", "init", "-q", source], check=True)
    subprocess.run(
        ["git", "-C", source, "config", "user.name", "Snapshot Test"],
        check=True)
    subprocess.run(
        ["git", "-C", source, "config", "user.email", "snapshot@example.invalid"],
        check=True)
    subprocess.run(["git", "-C", source, "add", "prototype"], check=True)
    subprocess.run(
        ["git", "-C", source, "commit", "-q", "-m", "snapshot"], check=True)
    commit = subprocess.run(
        ["git", "-C", source, "rev-parse", "HEAD"],
        check=True, capture_output=True, text=True).stdout.strip()
    shutil.copytree(os.path.join(source, "prototype"), snapshot)
    tree = ps.validate_code_snapshot(source, snapshot, commit)
    expected_tree = subprocess.run(
        ["git", "-C", source, "rev-parse", commit + ":prototype"],
        check=True, capture_output=True, text=True).stdout.strip()
    assert tree == expected_tree

    worker = os.path.join(snapshot, "worker.py")
    with open(worker, "a") as handle:
        handle.write("print('changed')\n")
    reject(
        lambda: ps.validate_code_snapshot(source, snapshot, commit),
        "bytes or mode differ")
    shutil.copy2(os.path.join(source, "prototype", "worker.py"), worker)
    with open(os.path.join(snapshot, "extra.py"), "w") as handle:
        handle.write("pass\n")
    reject(
        lambda: ps.validate_code_snapshot(source, snapshot, commit),
        "file set differs")

identity = {
    "id": "positive-strata-v1",
    "manifest_sha256": "0" * 64,
    "code_snapshot": "1" * 40,
    "prototype_tree_git_oid": "2" * 40,
}
row = {
    "campaign": identity,
    "operational": {
        "budget_seconds": 0,
        "jobs": 1,
        "mem_envelope_gb": 0,
        "threads_per_worker": 1,
    },
    "attempt_id": "replay-1",
    "attempt_status": "OK",
}
ps._validate_campaign_identity(row, identity)
bad_threads = json.loads(json.dumps(row))
bad_threads["operational"]["threads_per_worker"] = 2
reject(
    lambda: ps._validate_campaign_identity(bad_threads, identity),
    "operational telemetry")

print(
    "positive_strata_test: source pin, source firewall, exact launch set, "
    "snapshot tree, and telemetry contracts pass")
