#!/usr/bin/env python3
"""Hermetic governed-launch and resume tests for s2_campaign."""
import hashlib
import json
import os
import stat
import tempfile
from types import SimpleNamespace

import s2_campaign as s2


def reject(fn, text):
    try:
        fn()
    except ValueError as exc:
        assert text in str(exc), (text, str(exc))
    else:
        raise AssertionError("expected rejection containing %r" % text)


campaign = {
    "id": "positive-strata-v1",
    "manifest_sha256": "0" * 64,
    "code_snapshot": "1" * 40,
    "prototype_tree_git_oid": "2" * 40,
}
binding = {
    "spec_sha256": "3" * 64,
    "n_payload_sha256": "4" * 64,
}
success = {
    "kind": "strata",
    "ring": "FR_1_1_0_1",
    "certified": True,
    "attempt_status": "OK",
    "campaign": campaign,
    "input_binding": binding,
}

assert s2._timeout_seconds(0) is None
assert s2._timeout_seconds(17) == 17

with tempfile.TemporaryDirectory() as td:
    results = os.path.join(td, "results.jsonl")
    with open(results, "w") as handle:
        handle.write(json.dumps(success) + "\n")
    bindings = {"FR_1_1_0_1": binding}
    s2._validate_governed_results(results, "ring", campaign, bindings)
    assert s2._done_keys(
        results, "ring", campaign=campaign,
        input_bindings=bindings) == {"FR_1_1_0_1"}

    mixed = dict(success)
    mixed["campaign"] = dict(campaign, code_snapshot="5" * 40)
    with open(results, "a") as handle:
        handle.write(json.dumps(mixed) + "\n")
    reject(
        lambda: s2._validate_governed_results(
            results, "ring", campaign, bindings),
        "mixes a campaign")

# The setup helper passes the actual --code and --repo paths and binds each input.
with tempfile.TemporaryDirectory() as td:
    code = os.path.join(td, "snapshot", "prototype")
    repo = os.path.join(td, "repo")
    specs = os.path.join(td, "specs")
    os.makedirs(code)
    os.makedirs(repo)
    os.makedirs(specs)
    spec = os.path.join(specs, "FR_1_1_0_1.json")
    spec_doc = {
        "ring": "FR_1_1_0_1",
        "labels": ["1"],
        "unit": "1",
        "N": [["1", "1", "1", 1]],
    }
    with open(spec, "w") as handle:
        json.dump(spec_doc, handle)

    calls = {}

    def campaign_identity(manifest, snapshot, repo, code_dir):
        calls["identity"] = (manifest, snapshot, repo, code_dir)
        return campaign

    def load_manifest(manifest, repo):
        calls["manifest_repo"] = repo
        return {"execution": {"algorithm": {}}}

    fake = SimpleNamespace(
        campaign_identity=campaign_identity,
        load_manifest=load_manifest,
        validate_spec_paths=lambda _manifest, paths, repo: paths,
        algorithm_env=lambda _manifest: {"CLEAN": "1"},
        _n_payload_sha=lambda _doc: "4" * 64,
    )
    returned = s2._governed_setup(
        "manifest.json", code, repo, [spec], "1" * 40, fake)
    assert calls["identity"] == (
        "manifest.json", "1" * 40, repo, code)
    assert calls["manifest_repo"] == os.path.dirname(os.path.realpath(code))
    assert returned[1] == campaign
    assert returned[3] == {"CLEAN": "1"}
    assert returned[4]["FR_1_1_0_1"]["n_payload_sha256"] == "4" * 64

    duplicate = os.path.join(specs, "duplicate.json")
    with open(duplicate, "w") as handle:
        handle.write(
            '{"ring":"FR_1_1_0_1","ring":"FR_9_1_0_1",'
            '"labels":["1"],"unit":"1","N":[]}')
    reject(
        lambda: s2._load_item_document(duplicate),
        "duplicate JSON key")

# Only the exact witness bytes from a certified attempt enter the replay partition.
with tempfile.TemporaryDirectory() as td:
    base = os.path.join(td, "witnesses")
    attempt = os.path.join(td, "attempt")
    ring = "FR_1_1_0_1"
    source = os.path.join(attempt, ring)
    os.makedirs(source)
    witness = os.path.join(source, "strata_pivot_1.json")
    with open(witness, "wb") as handle:
        handle.write(b"{\"schema\":\"witness@test\"}\n")
    digest = hashlib.sha256(open(witness, "rb").read()).hexdigest()
    row = {
        "kind": "strata",
        "ring": ring,
        "certified": True,
        "attempt_status": "OK",
        "strata": [{
            "witness": {
                "file": os.path.basename(witness),
                "sha256": digest,
            },
        }],
    }
    s2._publish_governed_witnesses(base, ring, attempt, [row])
    published = os.path.join(
        base, "certified", ring, os.path.basename(witness))
    assert os.path.isfile(published)
    assert s2._sha_file(published) == digest

# A disabled wall-clock limit still runs the ordinary process-isolated path,
# while child chatter is bounded and does not affect the scientific row.
with tempfile.TemporaryDirectory() as td:
    code = os.path.join(td, "snapshot", "prototype")
    os.makedirs(os.path.join(code, "jl"))
    spec = os.path.join(td, "FR_1_1_0_1.json")
    with open(spec, "w") as handle:
        json.dump({"ring": "FR_1_1_0_1"}, handle)
    fake_julia = os.path.join(td, "fake-julia")
    with open(fake_julia, "w") as handle:
        handle.write(
            "#!/usr/bin/env python3\n"
            "import json, os\n"
            "print('strata_progress ring=FR_1_1_0_1 stage=stratum "
            "event=attempt pivot=1 degBound=2', flush=True)\n"
            "print('inner-loop diagnostic that must remain in memory', flush=True)\n"
            "print('strata_progress ring=FR_1_1_0_1 stage=stratum "
            "event=attempt pivot=1 degBound=3', flush=True)\n"
            "with open(os.environ['RESULTS_JSONL'], 'w') as fh:\n"
            "    fh.write(json.dumps({'ring':'FR_1_1_0_1','kind':'strata',"
            "'certified':True}) + '\\n')\n")
    os.chmod(
        fake_julia,
        os.stat(fake_julia).st_mode | stat.S_IXUSR)
    key, rows, status = s2.run_item(
        spec, "ring", code, 0, fake_julia, os.path.join(code, "jl"))
    assert key == "FR_1_1_0_1" and status == "OK"
    row = json.loads(rows[0])
    assert row["certified"] is True and row["attempt_status"] == "OK"

    slow_julia = os.path.join(td, "slow-julia")
    with open(slow_julia, "w") as handle:
        handle.write(
            "#!/usr/bin/env python3\n"
            "import time\n"
            "print('strata_progress ring=FR_1_1_0_1 stage=stratum "
            "event=attempt pivot=1 degBound=2', flush=True)\n"
            "time.sleep(60)\n")
    os.chmod(
        slow_julia,
        os.stat(slow_julia).st_mode | stat.S_IXUSR)
    _key, timeout_rows, timeout_status = s2.run_item(
        spec, "ring", code, 0.05, slow_julia, os.path.join(code, "jl"))
    assert timeout_status == "TIMEOUT_BUDGET"
    timeout_row = json.loads(timeout_rows[0])
    assert timeout_row["status"] == "TIMEOUT_BUDGET"
    assert timeout_row["attempt_status"] == "TIMEOUT_BUDGET"

print(
    "s2_campaign_test: governed setup, generation-safe resume, and "
    "certified witness publication plus unlimited attempts pass")
