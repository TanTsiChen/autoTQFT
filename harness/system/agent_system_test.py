"""agent_system_test: the closed loop is hermetic and honest about every verdict.

A miniature repo root (own ledger via the copied committed CLI writer, real contract
schemas + examples, fake executor backend) exercises: FIFO scheduling with visible skips,
the ACCEPTED path (artifact + manifest + ledger done-with-evidence), the non-accepting
verdicts (REJECTED_CONTRACT / PARSE_ERROR / RUNNER_ERROR) each leaving the task OPEN with
a named note, attempt exhaustion escalating to the HUMAN-GATE blocked queue, stale-lease
reclaim, the audit kinds (report contract + audit-name cross-check), loop() draining to
NOOP, and the increment-3 verb species: WAITING visibility for a live campaign (no lease,
no attempt burned), verb-kind ACCEPTED/REJECTED via the step plumbing, and the
harvest-validate postconditions (stub coverage audit + real event-log contiguity) -- no
verdict collapse, no silent drops, no network.  The campaign-resume verb itself is
integration-covered by its live fire, not here (it needs a real snapshot).
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from agent_system import AgentSystem, _REPO_CODE, _timeout_seconds  # noqa: E402


def build_root(tmp):
    root = os.path.join(tmp, "root")
    for d in ("scripts", "tasks", os.path.join("harness", "generated"),
              os.path.join("harness", "contracts", "examples")):
        os.makedirs(os.path.join(root, d))
    shutil.copy(os.path.join(_REPO_CODE, "scripts", "task_ledger.py"),
                os.path.join(root, "scripts", "task_ledger.py"))
    for rel in (("harness", "contracts", "lattice-model.v1.schema.json"),
                ("harness", "contracts", "audit-report.v1.schema.json"),
                ("harness", "contracts", "examples", "toric_code.lattice-model.json"),
                ("harness", "contracts", "examples", "claims_audit.audit-report.json")):
        shutil.copy(os.path.join(_REPO_CODE, *rel), os.path.join(root, *rel))
    for prof in ("proposer", "claims-audit", "docs-consistency"):
        open(os.path.join(root, "harness", "generated", prof + ".system.md"),
             "w").write("test %s system prompt\n" % prof)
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
    assert _timeout_seconds(0) is None
    assert _timeout_seconds(17) == 17
    try:
        _timeout_seconds(-1)
    except ValueError:
        pass
    else:
        raise AssertionError("negative agent watchdog was accepted")

    tmp = tempfile.mkdtemp(prefix="agent_system_test_")
    root = build_root(tmp)
    s = AgentSystem(root=root, work=os.path.join(tmp, "work"))
    resume_probe = AgentSystem(root=root, work=os.path.join(tmp, "work"))
    resume_call = {}
    resume_probe._ops = lambda *args, **kwargs: (
        resume_call.update(args=args, kwargs=kwargs) or
        subprocess.CompletedProcess(args, 0, "resumed", ""))
    resume_probe._registry = lambda: {
        "campaigns": {"c-memory": {"pid": os.getpid()}}}
    resume_doc, _ = resume_probe._exec_retry_wave(
        {}, {"params": {
            "campaign": "c-memory", "budget": 14400,
            "jobs": 1, "mem_envelope_gb": 12}}, 30)
    assert resume_call["args"] == (
        "campaign", "resume", "c-memory", "--budget", "14400",
        "--jobs", "1", "--mem-envelope-gb", "12")
    assert resume_doc["mem_envelope_gb"] == 12.0
    print("retry wave: explicit soft-memory override propagated and recorded")
    resume_probe._exec_retry_wave(
        {}, {"params": {
            "campaign": "c-memory", "budget": 14400, "jobs": 0}}, 0)
    assert resume_call["args"][-2:] == ("--jobs", "0")
    assert resume_call["kwargs"]["timeout"] is None
    print("retry wave: explicit invalid jobs value reaches the validating ops verb")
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

    fake_output(tmp, "garbage2.txt", "still not json")
    r = s.step(backend="fake", task_id="A2")             # 3rd failure = attempt budget
    assert r["verdict"] == "PARSE_ERROR" and r.get("escalated") == "HUMAN-GATE", r
    t = s._fold_ledger()["A2"]
    assert t["state"] == "blocked" and "HUMAN-GATE" in t["notes"][-1]
    assert not any(x["task"] == "A2" for x, _ in s.eligible()[0])
    assert [g["task"] for g in s.gate()] == ["A2"]
    print("attempt exhaustion: A2 escalated to the HUMAN-GATE blocked queue")

    ledger(root, "add", "L1", "stale-leased task", "--note", directive)
    ledger(root, "set", "L1", "in_progress", "--note", "agent-lease L1-0 started=1000")
    assert not any(x["task"] == "L1" for x, _ in s.eligible()[0])
    assert s.reclaim(ttl_s=3600) == ["L1"]
    assert s._fold_ledger()["L1"]["state"] == "queued"
    print("stale lease: L1 reclaimed to queued (visible note)")

    fake_output(tmp, "good.txt",
                "```json\n%s\n```" % json.dumps(dict(example, model="loop-model")))
    rs = s.loop(backend="fake", max_steps=10)
    assert [r["verdict"] for r in rs] == ["ACCEPTED", "ACCEPTED", "NOOP"], rs
    assert {r.get("task") for r in rs[:2]} == {"A3", "L1"}
    print("loop: drained A3+L1 to ACCEPTED, ended on NOOP")

    audit_directive = 'exec: {"kind": "audit-claims", "params": {}}'
    ledger(root, "add", "AU1", "run the claims audit", "--note", audit_directive)
    ledger(root, "add", "AU2", "another claims audit", "--note", audit_directive)
    report = json.load(open(os.path.join(root, "harness", "contracts", "examples",
                                         "claims_audit.audit-report.json")))
    fake_output(tmp, "report.txt", json.dumps(report))
    r = s.step(backend="fake", task_id="AU1")
    assert r["verdict"] == "ACCEPTED", r
    assert r["artifact"] == "proposals/audits/AU1__claims-audit.json", r
    man = json.load(open(os.path.join(root, r["manifest"])))
    assert man["profile"] == "claims-audit"
    assert man["adjudicator"] == "report_contracts.validate_audit_report"
    print("audit kind: report ACCEPTED into proposals/audits/")

    fake_output(tmp, "badscope.txt", json.dumps(dict(report, verdict_scope="binding")))
    r = s.step(backend="fake", task_id="AU2")
    assert r["verdict"] == "REJECTED_CONTRACT" and "advisory" in r["detail"], r
    fake_output(tmp, "mismatch.txt",
                json.dumps(dict(report, audit="docs-consistency")))
    r = s.step(backend="fake", task_id="AU2")            # 2nd failure = audit budget
    assert r["verdict"] == "REJECTED_CONTRACT" and "mandates" in r["detail"], r
    assert r.get("escalated") == "HUMAN-GATE", r
    assert [g["task"] for g in s.gate()] == ["A2", "AU2"]
    print("audit kind: non-advisory scope + audit-name mismatch rejected; "
          "AU2 escalated after 2 attempts")

    # ---- increment 3: verb kinds + WAITING ----
    wave = ('exec: {"kind": "campaign-retry-wave", '
            '"params": {"campaign": "c-test", "budget": 7200}}')
    ledger(root, "add", "W1", "retry wave for c-test", "--note", wave)
    reg = {"campaigns": {"c-test": {"pid": os.getpid(), "kind": "production",
                                    "run_dir": os.path.join(tmp, "c-run")}}}
    os.makedirs(os.path.join(tmp, "c-run"), exist_ok=True)
    json.dump(reg, open(os.path.join(s.work, "campaigns.json"), "w"))
    picks, skips = s.eligible()
    assert not any(t["task"] == "W1" for t, _ in picks)
    assert dict(skips)["W1"].startswith("WAITING: campaign c-test still live"), skips
    n_events_before = len(open(os.path.join(root, "tasks",
                                            "ledger.jsonl")).readlines())
    r = s.step(backend="fake")               # W1 waiting -> NOOP, no lease written
    assert r["verdict"] == "NOOP" and s.waiting([r]) == ["W1"], r
    assert len(open(os.path.join(root, "tasks",
                                 "ledger.jsonl")).readlines()) == n_events_before, \
        "WAITING must not touch the ledger"
    print("WAITING: live campaign -> visible skip, no lease, no ledger churn")

    reg["campaigns"]["c-test"]["pid"] = 99999999          # dead -> ready
    open(os.path.join(tmp, "c-run", "quarantine.jsonl"), "w").write(
        '{"ring": "R9_001", "reason": "TIMEOUT_BUDGET"}\n')
    json.dump(reg, open(os.path.join(s.work, "campaigns.json"), "w"))
    s.kinds["campaign-retry-wave"]["execute"] = lambda t, d, b: (
        {"kind": "campaign-retry-wave", "campaign": "c-test", "pid_live": True},
        "test-stub adjudicator")
    r = s.step(backend="fake", task_id="W1")
    assert r["verdict"] == "ACCEPTED", r
    assert r["artifact"] == "proposals/ops/W1__c-test.json", r
    man = json.load(open(os.path.join(root, r["manifest"])))
    assert man["backend"] == "verb" and man["model"] == "verb"
    print("verb kind: ACCEPTED through the step plumbing (backend=verb manifest)")

    ledger(root, "add", "W2", "leaky verb artifact", "--note", wave)
    leaky = "run=" + "/".join(["", "Us" + "ers", "nobody", "work", "x"])
    s.kinds["campaign-retry-wave"]["execute"] = lambda t, d, b: (
        {"campaign": "c-test", "log_tail": leaky}, "stub")
    r = s.step(backend="fake", task_id="W2")
    assert r["verdict"] == "REJECTED_CONTRACT" and "machine-local" in r["detail"], r
    print("leak guard: machine-local path in artifact -> REJECTED_CONTRACT")

    strict_harv = (
        'exec: {"kind": "harvest-validate", '
        '"params": {"campaign": "c-test"}}')
    partial_harv = (
        'exec: {"kind": "harvest-validate", '
        '"params": {"campaign": "c-test", '
        '"allow_partial_checkpoint": true}}')
    os.makedirs(os.path.join(root, "prototype"), exist_ok=True)
    open(os.path.join(root, "prototype", "coverage_audit.py"), "w").write(
        "import json,sys\n"
        "json.dump({'green': True, 'accounting_green': True, "
        "'audited_scope_complete': False, 'leaks_total': 0, "
        "'deferred_total': 1}, open(sys.argv[2], 'w'))\n")
    os.makedirs(os.path.join(root, "kb"), exist_ok=True)
    with open(os.path.join(root, "kb", "events.jsonl"), "w") as fh:
        # seq 2 SHARED by two lines: the legal intent+commit pair shape
        fh.write('{"seq": 1}\n{"seq": 2}\n{"seq": 2}\n{"seq": 3}\n')
    ledger(root, "add", "HV0", "strict closure with residual", "--note",
           strict_harv)
    r = s.step(backend="fake", task_id="HV0")
    assert r["verdict"] == "REJECTED_CONTRACT"
    assert "operational residual" in r["detail"], r
    print("harvest-validate: strict closure rejects a TIMEOUT residual")

    ledger(root, "add", "HV1", "partial checkpoint after c-test", "--note",
           partial_harv)
    r = s.step(backend="fake", task_id="HV1")
    assert r["verdict"] == "ACCEPTED", r
    doc = json.load(open(os.path.join(root, r["artifact"])))
    assert doc["coverage_accounting_green"]
    assert doc["validation_scope"] == "partial_checkpoint"
    assert doc["coverage_audited_scope_complete"] is False
    assert doc["whole_set_closure_eligible"] is False
    assert doc["events"] == {"count": 3, "contiguous": True}
    assert doc["quarantine_remaining"] == {"TIMEOUT_BUDGET": 1}, doc
    print("harvest-validate: explicit partial checkpoint accepted without closure")

    import tempfile as _tf
    p_mono = os.path.join(tmp, "events_mono.jsonl")
    open(p_mono, "w").write('{"seq": 1}\n{"seq": 3}\n{"seq": 2}\n')
    assert AgentSystem._events_contiguous(p_mono)[1] is False, "monotonicity must fail"
    print("harvest-validate: seq regression (1,3,2) rejected")

    ledger(root, "add", "HV2", "harvest with broken event log", "--note",
           partial_harv)
    with open(os.path.join(root, "kb", "events.jsonl"), "a") as fh:
        fh.write('{"seq": 5}\n')                           # gap: 3 -> 5
    r = s.step(backend="fake", task_id="HV2")
    assert r["verdict"] == "REJECTED_CONTRACT" and "contiguous" in r["detail"], r
    assert s._fold_ledger()["HV2"]["state"] == "queued"
    print("harvest-validate: seq gap -> REJECTED_CONTRACT, task stays open")

    wd = 'exec: {"kind": "wall-digest", "params": {"campaign": "c-test"}}'
    ledger(root, "add", "WD1", "triage the c-test tail", "--note", wd)
    os.makedirs(os.path.join(tmp, "c-run", "R9_002"), exist_ok=True)
    open(os.path.join(tmp, "c-run", "R9_002", "runner.log"), "w").close()  # 0-byte
    with open(os.path.join(tmp, "c-run", "quarantine.jsonl"), "a") as fh:
        fh.write('{"ring": "R9_002", "reason": "RUNNER_ERROR"}\n')
    os.makedirs(os.path.join(tmp, "c-run", "R9_003"), exist_ok=True)
    with open(os.path.join(tmp, "c-run", "R9_003", "progress.jsonl"), "w") as fh:
        fh.write('{"stage": "run", "event": "start", "t": 0}\n'
                 '{"stage": "gate", "event": "done", "t": 1}\n'
                 '{"stage": "pentagon_solve", "event": "start", "t": 2}\n')
    with open(os.path.join(tmp, "c-run", "quarantine.jsonl"), "a") as fh:
        fh.write('{"ring": "R9_003", "reason": "TIMEOUT_BUDGET"}\n')
    r = s.step(backend="fake", task_id="WD1")
    assert r["verdict"] == "ACCEPTED", r
    doc = json.load(open(os.path.join(root, r["artifact"])))
    assert doc["summary_by_wall"] == {"UNATTRIBUTED_NO_FORENSICS": 1, "memory_wall": 1,
                                      "W1_class_pentagon_groebner": 1}, doc
    assert doc["forensics_gap"]["present"] is True
    hb_ring = [p for p in doc["per_ring"] if p["ring"] == "R9_003"][0]
    assert hb_ring["attribution_basis"][0].startswith("stage heartbeat"), hb_ring
    md_ring = [p for p in doc["per_ring"] if p["ring"] == "R9_002"][0]
    assert md_ring["attribution_basis"][0].startswith("RUNNER_ERROR + empty")
    print("wall-digest: heartbeat-attributed TIMEOUT + startup-death + honest unattributed")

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
