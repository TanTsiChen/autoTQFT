"""agent_system_test: the closed loop is hermetic and honest about every verdict.

A miniature repo root (own ledger via the copied committed CLI writer, real contract
schema + example, fake executor backend) exercises: FIFO scheduling with visible skips,
the ACCEPTED path (artifact + manifest + ledger done-with-evidence), and the three
non-accepting verdicts (REJECTED_CONTRACT / PARSE_ERROR / RUNNER_ERROR) each leaving the
task OPEN with a named note -- no verdict collapse, no silent drops, no network.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from agent_system import AgentSystem, _REPO_CODE                     # noqa: E402


def build_root(tmp):
    root = os.path.join(tmp, "root")
    for d in ("scripts", "tasks", os.path.join("harness", "generated"),
              os.path.join("harness", "contracts", "examples")):
        os.makedirs(os.path.join(root, d))
    shutil.copy(os.path.join(_REPO_CODE, "scripts", "task_ledger.py"),
                os.path.join(root, "scripts", "task_ledger.py"))
    shutil.copy(os.path.join(_REPO_CODE, "harness", "contracts",
                             "lattice-model.v1.schema.json"),
                os.path.join(root, "harness", "contracts",
                             "lattice-model.v1.schema.json"))
    shutil.copy(os.path.join(_REPO_CODE, "harness", "contracts", "examples",
                             "toric_code.lattice-model.json"),
                os.path.join(root, "harness", "contracts", "examples",
                             "toric_code.lattice-model.json"))
    open(os.path.join(root, "harness", "generated", "proposer.system.md"),
         "w").write("test proposer system prompt\n")
    return root


def ledger(root, *args):
    r = subprocess.run([sys.executable, os.path.join(root, "scripts", "task_ledger.py")]
                       + list(args), capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout


def fake_output(tmp, name, text):
    p = os.path.join(tmp, name)
    open(p, "w").write(text)
    os.environ["AUTOTQFT_AGENT_FAKE_OUTPUT"] = p


def main():
    tmp = tempfile.mkdtemp(prefix="agent_system_test_")
    root = build_root(tmp)
    s = AgentSystem(root=root, work=os.path.join(tmp, "work"))
    directive = 'exec: {"kind": "propose-lattice-model", "params": {"target": "t"}}'

    ledger(root, "add", "D1", "dep-blocked task", "--note", directive,
           "--depends", "GHOST")
    ledger(root, "add", "H1", "plain human task, no directive")
    ledger(root, "add", "B1", "bad directive task", "--note", "exec: {not json")
    ledger(root, "add", "A1", "propose model one", "--note", directive)
    ledger(root, "add", "A2", "propose model two", "--note", directive)
    ledger(root, "add", "A3", "propose model three", "--note", directive)

    picks, skips = s.eligible()
    assert [t["task"] for t, _ in picks] == ["A1", "A2", "A3"], picks
    assert dict(skips)["D1"].startswith("unmet deps"), skips
    assert "BAD_DIRECTIVE" in dict(skips)["B1"], skips
    assert "H1" not in dict(skips), skips
    print("scheduler: FIFO=%s skips=%d (all visible)" %
          ([t["task"] for t, _ in picks], len(skips)))

    example = json.load(open(os.path.join(root, "harness", "contracts", "examples",
                                          "toric_code.lattice-model.json")))
    good = dict(example, model="test-model-x")
    fake_output(tmp, "good.txt",
                "Here is my proposal:\n```json\n%s\n```\ndone." % json.dumps(good))
    r = s.step(backend="fake")
    assert r["verdict"] == "ACCEPTED" and r["task"] == "A1", r
    art = os.path.join(root, r["artifact"])
    man = json.load(open(os.path.join(root, r["manifest"])))
    assert json.load(open(art))["model"] == "test-model-x"
    assert man["schema"] == "agent-run@v1" and man["verdict"] == "ACCEPTED"
    assert not any(isinstance(v, str) and v.startswith("/") for v in man.values()), \
        "manifest must not carry absolute paths: %s" % man
    import hashlib
    assert man["artifact_sha256"] == hashlib.sha256(
        open(art, "rb").read()).hexdigest()
    assert s._fold_ledger()["A1"]["state"] == "done"
    assert os.path.exists(os.path.join(s.work, "agent_runs", r["run"], "output.txt"))
    print("ACCEPTED: artifact+manifest+ledger-done OK (%s)" % r["artifact"])

    bad = dict(example, dimension={"spatial": 3})
    fake_output(tmp, "bad.txt", json.dumps(bad))
    r = s.step(backend="fake", task_id="A2")
    assert r["verdict"] == "REJECTED_CONTRACT", r
    t = s._fold_ledger()["A2"]
    assert t["state"] == "queued" and "REJECTED_CONTRACT" in t["notes"][-1]
    assert any(x["task"] == "A2" for x, _ in s.eligible()[0]), "A2 must stay retryable"

    fake_output(tmp, "garbage.txt", "no json here at all")
    r = s.step(backend="fake", task_id="A3")
    assert r["verdict"] == "PARSE_ERROR", r
    assert "PARSE_ERROR" in s._fold_ledger()["A3"]["notes"][-1]

    del os.environ["AUTOTQFT_AGENT_FAKE_OUTPUT"]
    r = s.step(backend="fake", task_id="A2")
    assert r["verdict"] == "RUNNER_ERROR", r
    assert "RUNNER_ERROR" in s._fold_ledger()["A2"]["notes"][-1]
    print("non-accepting verdicts: REJECTED_CONTRACT / PARSE_ERROR / RUNNER_ERROR "
          "all named, tasks stay open")

    empty = build_root(os.path.join(tmp, "empty"))
    r = AgentSystem(root=empty, work=os.path.join(tmp, "work2")).step(backend="fake")
    assert r["verdict"] == "NOOP", r
    print("empty ledger: NOOP")

    out = subprocess.run([sys.executable, os.path.join(root, "scripts",
                                                       "task_ledger.py"), "validate"],
                         capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    print("ledger after all steps:", out.stdout.strip())
    print("AGENT SYSTEM TESTS PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
