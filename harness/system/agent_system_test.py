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
Increment 4 adds advisory algorithm-proposal binding, current-summary versus
historical-quarantine semantics, named-wall/closed/unattributed next-wave
branches, allowlisted knife-trial plumbing, strict-versus-partial harvest
commit admission, and exact machine-attestation staged-set positives and
negatives. Increment 5 adds the content-bound main-agent state/action contract,
non-FIFO nomination, registered one-level worker capabilities, stale-state and
capability-tamper rejection, deterministic FIFO fallback without burning a
scientific task attempt, frozen-campaign identity, and the production source
firewall.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from agent_system import (  # noqa: E402
    AgentSystem, BACKENDS, _REPO_CODE, _timeout_seconds,
)


def build_root(tmp):
    root = os.path.join(tmp, "root")
    for d in ("scripts", "tasks", os.path.join("harness", "generated"),
              os.path.join("harness", "contracts", "examples"),
              os.path.join("harness", "profiles"),
              "prototype", os.path.join("kb", "registry")):
        os.makedirs(os.path.join(root, d))
    shutil.copy(os.path.join(_REPO_CODE, "scripts", "task_ledger.py"),
                os.path.join(root, "scripts", "task_ledger.py"))
    for rel in (("harness", "contracts", "lattice-model.v1.schema.json"),
                ("harness", "contracts", "audit-report.v1.schema.json"),
                ("harness", "contracts", "algorithm-proposal.v1.schema.json"),
                ("harness", "contracts", "main-agent-action.v1.schema.json"),
                ("harness", "contracts", "examples", "toric_code.lattice-model.json"),
                ("harness", "contracts", "examples", "claims_audit.audit-report.json"),
                ("harness", "contracts", "examples", "w1.algorithm-proposal.json"),
                ("harness", "contracts", "examples",
                 "fifo.main-agent-action.json"),
                ("prototype", "main_agent_contracts.py"),
                ("kb", "registry", "profiles.json")):
        shutil.copy(os.path.join(_REPO_CODE, *rel), os.path.join(root, *rel))
    for prof in (
        "proposer", "claims-audit", "docs-consistency",
        "algorithm-proposer", "orchestrator", "main-agent",
    ):
        for suffix in (".json", ".md"):
            shutil.copy(
                os.path.join(
                    _REPO_CODE, "harness", "profiles",
                    prof + suffix),
                os.path.join(
                    root, "harness", "profiles",
                    prof + suffix))
        open(os.path.join(root, "harness", "generated", prof + ".system.md"),
             "w").write("test %s system prompt\n" % prof)
    open(os.path.join(root, "prototype", "coverage_audit.py"), "w").write(
        "import json,sys\n"
        "json.dump({'green': True, 'accounting_green': True, "
        "'audited_scope_complete': True, 'leaks_total': 0, "
        "'deferred_total': 0}, open(sys.argv[2], 'w'))\n")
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


def main_action(state, state_rel, state_sha, task_id):
    action = [
        row for row in state["eligible_actions"]
        if row["task"] == task_id
    ][0]
    return {
        "schema": "main-agent-action@v1",
        "decision": "choose-" + task_id.lower(),
        "selection_source": "main_agent",
        "state": {
            "artifact": state_rel,
            "sha256": state_sha,
        },
        "nomination": {
            key: action[key]
            for key in (
                "task", "kind", "action_fingerprint",
                "execution_mode", "profile", "capability_sha256",
                "delegation_depth",
            )
        },
        "rationale": {
            "objective": "Advance the selected exact pipeline obligation.",
            "evidence": [
                "The content-bound state lists this action as eligible."
            ],
            "expected_progress":
                "Run one registered worker under its mechanical adjudicator.",
            "open_obligations":
                "No controller choice closes a scientific obligation by itself.",
        },
        "authority": {
            "scientific_verdict": False,
            "agent_direct_canonical_write": False,
            "rule_evolution": False,
            "source_firewall": "kernel_rechecked",
            "admission_authority": "mechanical_postconditions_only",
        },
    }


def _state_binding_from_prompt(root, prompt):
    state_rel = [
        line.split(": ", 1)[1] for line in prompt.splitlines()
        if line.startswith("State artifact: ")
    ][0]
    state_sha = [
        line.split(": ", 1)[1] for line in prompt.splitlines()
        if line.startswith("State SHA-256: ")
    ][0]
    return (
        json.load(open(os.path.join(root, state_rel))),
        state_rel,
        state_sha,
    )


def main_agent_control_test(tmp):
    root = build_root(os.path.join(tmp, "main-agent"))
    subprocess.run(["git", "-C", root, "init", "-q"], check=True)
    subprocess.run(
        ["git", "-C", root, "config", "user.name", "Automation"],
        check=True)
    subprocess.run(
        ["git", "-C", root, "config", "user.email",
         "automation@example.invalid"],
        check=True)
    subprocess.run(["git", "-C", root, "add", "."], check=True)
    subprocess.run(
        ["git", "-C", root, "commit", "-qm", "main-agent baseline"],
        check=True)
    work = os.path.join(tmp, "main-agent-work")
    system = AgentSystem(root=root, work=work)
    directive = (
        'exec: {"kind": "propose-lattice-model", '
        '"params": {"target": "control"}}')
    ledger(root, "add", "M1", "FIFO first action", "--note", directive)
    ledger(root, "add", "M2", "Strategically preferred action", "--note",
           directive)

    state = system.main_agent_state()
    assert [row["task"] for row in state["eligible_actions"]] == ["M1", "M2"]
    assert state["fallback"]["action_fingerprint"] == \
        state["eligible_actions"][0]["action_fingerprint"]
    assert all(
        row["execution_mode"] == "registered_worker" and
        row["delegation_depth"] == 1 and
        row["capabilities"]["writable"] == ["proposals/"]
        for row in state["eligible_actions"])
    assert state["repository"]["ruleset"]["available"] is True

    example = json.load(open(os.path.join(
        root, "harness", "contracts", "examples",
        "toric_code.lattice-model.json")))
    good = dict(example, model="main-agent-worker")
    original_fake = BACKENDS["fake"]

    def choose_second(system_prompt, task_prompt, budget_s, tools=(), cwd=None):
        if "Select exactly one action" in task_prompt:
            bound = _state_binding_from_prompt(root, task_prompt)
            return {
                "text": json.dumps(main_action(*bound, "M2")),
                "model": "fake-main-agent",
            }
        return {"text": json.dumps(good), "model": "fake-worker"}

    BACKENDS["fake"] = choose_second
    try:
        result = system.strategic_step(
            controller_backend="fake", worker_backend="fake")
    finally:
        BACKENDS["fake"] = original_fake
    assert result["verdict"] == "ACCEPTED", result
    assert result["controller_verdict"] == "ACCEPTED", result
    assert result["selection_source"] == "main_agent", result
    assert result["task"] == "M2", result
    assert system._fold_ledger()["M2"]["state"] == "done"
    assert system._fold_ledger()["M1"]["state"] == "queued"
    assert any(
        note.startswith("main-agent-decision ")
        for note in system._fold_ledger()["M2"]["notes"])
    control_manifest = json.load(open(os.path.join(
        root, result["manifest"])))
    assert control_manifest["execution"]["verdict"] == "ACCEPTED"
    print("main agent: content-bound non-FIFO nomination executes only the "
          "registered one-level worker")

    def tamper_capability(system_prompt, task_prompt, budget_s, tools=(), cwd=None):
        if "Select exactly one action" in task_prompt:
            bound = _state_binding_from_prompt(root, task_prompt)
            doc = main_action(*bound, "M1")
            doc["nomination"]["capability_sha256"] = "0" * 64
            return {
                "text": json.dumps(doc),
                "model": "fake-main-agent",
            }
        return {"text": json.dumps(good), "model": "fake-worker"}

    BACKENDS["fake"] = tamper_capability
    try:
        result = system.strategic_step(
            controller_backend="fake", worker_backend="fake")
    finally:
        BACKENDS["fake"] = original_fake
    assert result["verdict"] == "ACCEPTED", result
    assert result["controller_verdict"] == "REJECTED_CONTRACT", result
    assert result["selection_source"] == "deterministic_fifo_fallback"
    assert result["task"] == "M1"
    assert system._failed_attempts(system._fold_ledger()["M1"]) == 0
    print("main agent: capability tamper fails closed and FIFO fallback "
          "consumes no extra scientific-task attempt")

    ledger(root, "add", "S1", "Fresh FIFO action", "--note", directive)
    ledger(root, "add", "S2", "Stale-state nomination", "--note", directive)
    mutated = {"done": False}

    def stale_selection(system_prompt, task_prompt, budget_s, tools=(), cwd=None):
        if "Select exactly one action" in task_prompt:
            bound = _state_binding_from_prompt(root, task_prompt)
            doc = main_action(*bound, "S2")
            if not mutated["done"]:
                ledger(root, "note", "S1", "concurrent state change")
                mutated["done"] = True
            return {
                "text": json.dumps(doc),
                "model": "fake-main-agent",
            }
        return {"text": json.dumps(good), "model": "fake-worker"}

    BACKENDS["fake"] = stale_selection
    try:
        result = system.strategic_step(
            controller_backend="fake", worker_backend="fake")
    finally:
        BACKENDS["fake"] = original_fake
    assert result["controller_verdict"] == "REJECTED_STALE_STATE", result
    assert result["selection_source"] == "deterministic_fifo_fallback"
    assert result["task"] == "S1", result
    assert system._fold_ledger()["S1"]["state"] == "done"
    assert system._fold_ledger()["S2"]["state"] == "queued"
    print("main agent: ledger mutation invalidates the state binding before "
          "lease; fresh FIFO state selects S1")

    guarded = (
        'exec: {"kind": "propose-lattice-model", "params": {'
        '"target": "blind", "source_mode": "blind_production"}}')
    ledger(root, "add", "P1", "Blind production firewall probe",
           "--note", guarded)
    old_external = os.environ.get("AUTOTQFT_EXTERNAL_DB_ROOT")
    os.environ["AUTOTQFT_EXTERNAL_DB_ROOT"] = "configured"
    try:
        state = system.main_agent_state()
    finally:
        if old_external is None:
            os.environ.pop("AUTOTQFT_EXTERNAL_DB_ROOT", None)
        else:
            os.environ["AUTOTQFT_EXTERNAL_DB_ROOT"] = old_external
    assert not any(
        row["task"] == "P1" for row in state["eligible_actions"])
    assert "SOURCE_FIREWALL" in {
        row["task"]: row["reason"]
        for row in state["visible_skips"]
    }["P1"]

    bad_campaign = {
        "campaigns": {
            "bad-snapshot": {
                "pid": 99999999,
                "kind": "nocat",
                "snapshot": "not-a-git-oid",
                "run_dir": os.path.join(tmp, "bad-campaign-run"),
            }
        }
    }
    os.makedirs(os.path.join(tmp, "bad-campaign-run"))
    os.makedirs(work, exist_ok=True)
    json.dump(
        bad_campaign,
        open(os.path.join(work, "campaigns.json"), "w"))
    ledger(
        root, "add", "C1", "Frozen identity probe", "--note",
        'exec: {"kind": "wall-digest", '
        '"params": {"campaign": "bad-snapshot"}}')
    state = system.main_agent_state()
    reasons = {
        row["task"]: row["reason"]
        for row in state["visible_skips"]
    }
    assert "frozen Git snapshot" in reasons["C1"]

    snapshot = subprocess.run(
        ["git", "-C", root, "rev-parse", "HEAD"],
        capture_output=True, text=True, check=True).stdout.strip()
    bad_campaign["campaigns"]["bad-accounting"] = {
        "pid": 99999999,
        "kind": "production",
        "snapshot": snapshot,
        "run_dir": os.path.join(tmp, "bad-accounting-run"),
        "items": ["one-item"],
        "n_items": 2,
    }
    os.makedirs(os.path.join(tmp, "bad-accounting-run"))
    json.dump(
        bad_campaign,
        open(os.path.join(work, "campaigns.json"), "w"))
    ledger(
        root, "add", "C2", "Manifest accounting probe", "--note",
        'exec: {"kind": "wall-digest", '
        '"params": {"campaign": "bad-accounting"}}')
    state = system.main_agent_state()
    reasons = {
        row["task"]: row["reason"]
        for row in state["visible_skips"]
    }
    assert "registry-item accounting" in reasons["C2"]
    print("main agent: blind-source, frozen-campaign, and item-accounting "
          "guards remove unsafe actions before nomination")


def machine_attestation_test(tmp):
    root = os.path.join(tmp, "machine-attestation")
    os.makedirs(root)
    os.makedirs(os.path.join(root, "scripts", "hooks"))
    os.makedirs(os.path.join(root, "scripts", "githooks"))
    shutil.copy(
        os.path.join(_REPO_CODE, "scripts", "hooks",
                     "machine_commit_check.py"),
        os.path.join(root, "scripts", "hooks",
                     "machine_commit_check.py"))
    shutil.copy(
        os.path.join(_REPO_CODE, "scripts", "hooks",
                     "append_only_check.py"),
        os.path.join(root, "scripts", "hooks",
                     "append_only_check.py"))
    shutil.copy(
        os.path.join(_REPO_CODE, "scripts", "githooks", "pre-commit"),
        os.path.join(root, "scripts", "githooks", "pre-commit"))
    subprocess.run(["git", "-C", root, "init", "-q"], check=True)
    subprocess.run(
        ["git", "-C", root, "config", "user.name", "Automation"],
        check=True)
    subprocess.run(
        ["git", "-C", root, "config", "user.email",
         "automation@example.invalid"],
        check=True)
    open(os.path.join(root, "README.md"), "w").write("baseline\n")
    subprocess.run(["git", "-C", root, "add", "README.md"], check=True)
    subprocess.run(
        ["git", "-C", root, "commit", "-qm", "baseline"],
        check=True)

    def write(rel, value):
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if isinstance(value, dict):
            value = json.dumps(value, indent=1, sort_keys=True) + "\n"
        open(path, "w").write(value)
        return hashlib.sha256(open(path, "rb").read()).hexdigest()

    writer_rel = "kb/value.json"
    writer_sha = write(writer_rel, {"schema": "test-writer@v1"})
    validation_artifact_rel = "proposals/ops/HV__campaign.json"
    validation_doc = {
        "kind": "harvest-validate",
        "campaign": "campaign",
        "campaign_snapshot": "1" * 40,
        "validation_scope": "whole_set_closure",
        "coverage_accounting_green": True,
        "coverage_audited_scope_complete": True,
        "whole_set_closure_eligible": True,
        "operational_residual_count": 0,
        "events": {"contiguous": True},
        "commit_files_sha256": {writer_rel: writer_sha},
    }
    validation_artifact_sha = write(
        validation_artifact_rel, validation_doc)
    validation_manifest_rel = "proposals/ops/HV__campaign.run.json"
    validation_manifest = {
        "schema": "agent-run@v1",
        "kind": "harvest-validate",
        "verdict": "ACCEPTED",
        "backend": "verb",
        "artifact": validation_artifact_rel,
        "artifact_sha256": validation_artifact_sha,
    }
    validation_manifest_sha = write(
        validation_manifest_rel, validation_manifest)
    commit_artifact_rel = "proposals/ops/HC__campaign.json"
    commit_doc = {
        "kind": "harvest-commit",
        "campaign": "campaign",
        "source_validation_manifest": validation_manifest_rel,
        "source_validation_manifest_sha256": validation_manifest_sha,
        "source_validation_artifact": validation_artifact_rel,
        "source_validation_artifact_sha256": validation_artifact_sha,
    }
    commit_artifact_sha = write(commit_artifact_rel, commit_doc)
    bound = {
        writer_rel: writer_sha,
        validation_artifact_rel: validation_artifact_sha,
        validation_manifest_rel: validation_manifest_sha,
        commit_artifact_rel: commit_artifact_sha,
    }
    commit_manifest_rel = "proposals/ops/HC__campaign.run.json"
    commit_manifest = {
        "schema": "agent-run@v1",
        "kind": "harvest-commit",
        "verdict": "ACCEPTED",
        "backend": "verb",
        "artifact": commit_artifact_rel,
        "artifact_sha256": commit_artifact_sha,
        "commit_files_sha256": bound,
    }
    commit_manifest_sha = write(commit_manifest_rel, commit_manifest)
    subprocess.run(
        ["git", "-C", root, "add", "--"] +
        sorted(bound) + [commit_manifest_rel],
        check=True)

    sys.path.insert(0, os.path.join(_REPO_CODE, "scripts", "hooks"))
    import machine_commit_check
    result = machine_commit_check.validate(root, commit_manifest_sha)
    assert result["staged_files"] == len(bound) + 1
    env = dict(os.environ)
    env["AUTOTQFT_MACHINE_COMMIT"] = commit_manifest_sha
    env.pop("AUTOTQFT_DATA_COMMIT", None)
    hook = subprocess.run(
        ["sh", os.path.join(root, "scripts", "githooks", "pre-commit")],
        cwd=root, env=env, capture_output=True, text=True)
    assert hook.returncode == 0, hook.stderr
    both = dict(env, AUTOTQFT_DATA_COMMIT="1")
    hook = subprocess.run(
        ["sh", os.path.join(root, "scripts", "githooks", "pre-commit")],
        cwd=root, env=both, capture_output=True, text=True)
    assert hook.returncode == 2

    open(os.path.join(root, "extra.txt"), "w").write("not attested\n")
    subprocess.run(
        ["git", "-C", root, "add", "extra.txt"], check=True)
    try:
        machine_commit_check.validate(root, commit_manifest_sha)
    except ValueError as exc:
        assert "staged set differs" in str(exc)
    else:
        raise AssertionError("machine attestation accepted an extra staged blob")
    print("machine attestation: native hook accepts exact binding, separates "
          "human mode, and rejects an extra blob")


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
    subprocess.run(["git", "-C", root, "init", "-q"], check=True)
    subprocess.run(
        ["git", "-C", root, "config", "user.name", "Automation"],
        check=True)
    subprocess.run(
        ["git", "-C", root, "config", "user.email",
         "automation@example.invalid"],
        check=True)
    subprocess.run(["git", "-C", root, "add", "."], check=True)
    subprocess.run(
        ["git", "-C", root, "commit", "-qm", "test baseline"],
        check=True)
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

    algorithm_digest = "proposals/ops/WALL__c-test.json"
    os.makedirs(os.path.join(root, "proposals", "ops"), exist_ok=True)
    open(os.path.join(root, algorithm_digest), "w").write(
        '{"schema":"wall-digest@v1"}\n')
    algorithm_directive = (
        'exec: {"kind": "algorithm-proposal", "params": '
        '{"digest_artifact": "%s"}}' % algorithm_digest)
    ledger(root, "add", "AP1", "propose an exact wall route",
           "--note", algorithm_directive)
    algorithm = json.load(open(os.path.join(
        root, "harness", "contracts", "examples",
        "w1.algorithm-proposal.json")))
    algorithm["wall"]["digest_artifact"] = algorithm_digest
    fake_output(tmp, "algorithm.txt", json.dumps(algorithm))
    r = s.step(backend="fake", task_id="AP1")
    assert r["verdict"] == "ACCEPTED", r
    assert r["artifact"].startswith(
        "proposals/algorithms/AP1__"), r
    print("algorithm proposal: advisory contract + bound wall digest ACCEPTED")

    ledger(root, "add", "AP2", "proposal with a swapped digest",
           "--note", algorithm_directive)
    swapped = json.loads(json.dumps(algorithm))
    swapped["wall"]["digest_artifact"] = "proposals/ops/OTHER__run.json"
    fake_output(tmp, "algorithm_swapped.txt", json.dumps(swapped))
    r = s.step(backend="fake", task_id="AP2")
    assert r["verdict"] == "REJECTED_CONTRACT"
    assert "task binds" in r["detail"], r
    r = s.step(backend="fake", task_id="AP2")
    assert r["verdict"] == "REJECTED_CONTRACT"
    assert r.get("escalated") == "HUMAN-GATE", r
    print("algorithm proposal: swapped wall evidence rejected")

    # ---- increment 3: verb kinds + WAITING ----
    wave = ('exec: {"kind": "campaign-retry-wave", '
            '"params": {"campaign": "c-test", "budget": 7200}}')
    ledger(root, "add", "W1", "retry wave for c-test", "--note", wave)
    snapshot = subprocess.run(
        ["git", "-C", root, "rev-parse", "HEAD"],
        capture_output=True, text=True, check=True).stdout.strip()
    reg = {"campaigns": {"c-test": {
        "pid": os.getpid(), "kind": "production",
        "snapshot": snapshot,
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

    partial_manifest = os.path.join(
        root, "proposals", "ops", "HV1__c-test.run.json")
    partial_sha = hashlib.sha256(open(partial_manifest, "rb").read()).hexdigest()
    partial_commit = (
        'exec: {"kind": "harvest-commit", "params": {'
        '"campaign": "c-test", '
        '"validation_manifest": "proposals/ops/HV1__c-test.run.json", '
        '"validation_manifest_sha256": "%s"}}' % partial_sha)
    ledger(root, "add", "HC0", "refuse partial harvest commit",
           "--note", partial_commit)
    r = s.step(backend="fake", task_id="HC0")
    assert r["verdict"] == "REJECTED_CONTRACT"
    assert "whole-set commit" in r["detail"], r
    print("harvest-commit: partial checkpoint cannot cross the commit boundary")

    open(os.path.join(root, "prototype", "coverage_audit.py"), "w").write(
        "import json,sys\n"
        "json.dump({'green': True, 'accounting_green': True, "
        "'audited_scope_complete': True, 'leaks_total': 0, "
        "'deferred_total': 0}, open(sys.argv[2], 'w'))\n")
    open(os.path.join(root, "kb", "events.jsonl"), "w").write(
        '{"seq": 1}\n{"seq": 2}\n')
    json.dump(
        {"rows": [{
            "spec": "R9_001.json",
            "ring": "R9_001",
            "status": "SKIP(OK)"}]},
        open(os.path.join(tmp, "c-run", "run_summary.json"), "w"))
    open(os.path.join(root, "kb", "harvest.json"), "w").write(
        '{"schema":"test-harvest@v1"}\n')
    strict_bound = (
        'exec: {"kind": "harvest-validate", "params": {'
        '"campaign": "c-test", '
        '"commit_files": ["kb/harvest.json", "kb/events.jsonl"]}}')
    ledger(root, "add", "HV3", "strict bound harvest", "--note",
           strict_bound)
    r = s.step(backend="fake", task_id="HV3")
    assert r["verdict"] == "ACCEPTED", r
    strict_doc = json.load(open(os.path.join(root, r["artifact"])))
    assert strict_doc["operational_residual_count"] == 0
    assert set(strict_doc["commit_files_sha256"]) == {
        "kb/events.jsonl", "kb/harvest.json"}
    strict_manifest_rel = r["manifest"]
    strict_manifest_sha = hashlib.sha256(open(
        os.path.join(root, strict_manifest_rel), "rb").read()).hexdigest()
    commit_directive = (
        'exec: {"kind": "harvest-commit", "params": {'
        '"campaign": "c-test", '
        '"validation_manifest": "%s", '
        '"validation_manifest_sha256": "%s"}}'
        % (strict_manifest_rel, strict_manifest_sha))
    ledger(root, "add", "HC1", "commit strict harvest",
           "--note", commit_directive)
    s._post_harvest_commit = lambda *args, **kwargs: "a" * 40
    r = s.step(backend="fake", task_id="HC1")
    assert r["verdict"] == "ACCEPTED" and r["commit"] == "a" * 40, r
    print("harvest-commit: strict source acceptance reaches local-commit postcondition")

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
    json.dump(
        {"rows": [
            {"spec": "R9_001.json", "ring": "R9_001",
             "status": "SKIP(OK)"},
            {"spec": "R9_002.json", "ring": "R9_002",
             "status": "RUNNER_ERROR"},
            {"spec": "R9_003.json", "ring": "R9_003",
             "status": "TIMEOUT_BUDGET"},
            {"spec": "R9_004.json", "ring": "R9_004",
             "status": "UNRESOLVED"},
        ]},
        open(os.path.join(tmp, "c-run", "run_summary.json"), "w"))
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
    assert not any(p["ring"] == "R9_001" for p in doc["per_ring"]), \
        "closed historical TIMEOUT must not remain current"
    unresolved = [p for p in doc["per_ring"] if p["ring"] == "R9_004"][0]
    assert unresolved["reason"] == "UNRESOLVED"
    import wall_digest as wall_digest_module
    malformed_run = os.path.join(tmp, "malformed-run")
    os.makedirs(malformed_run)
    json.dump(
        {"n_specs": 1, "rows": [{"ring": "R1_bad"}]},
        open(os.path.join(malformed_run, "run_summary.json"), "w"))
    try:
        wall_digest_module.current_residual_rows(malformed_run)
    except ValueError:
        pass
    else:
        raise AssertionError("malformed current run summary was treated as closure")
    print("wall-digest: current summary removes closed history and retains "
          "heartbeat/startup/unattributed residuals; malformed state fails")

    next_wave = (
        'exec: {"kind": "campaign-next-wave", "params": {'
        '"campaign": "c-test", "next_task": "ALG-NEXT"}}')
    ledger(root, "add", "NW1", "choose action for named walls",
           "--note", next_wave)
    r = s.step(backend="fake", task_id="NW1")
    assert r["verdict"] == "ACCEPTED", r
    assert json.load(open(os.path.join(root, r["artifact"])))[
        "action"] == "algorithm_proposal"
    alg_task = s._fold_ledger()["ALG-NEXT"]
    alg_directive, reason = s._directive(alg_task)
    assert reason is None and alg_directive["kind"] == "algorithm-proposal"
    assert alg_task["depends_on"] == ["NW1"]
    print("next-wave policy: named walls route to falsifiable algorithm work")

    closed_run = os.path.join(tmp, "closed-run")
    os.makedirs(closed_run)
    open(os.path.join(closed_run, "quarantine.jsonl"), "w").write(
        '{"ring":"R2_001","reason":"TIMEOUT_BUDGET"}\n')
    json.dump(
        {"rows": [{
            "spec": "R2_001.json", "ring": "R2_001",
            "status": "SKIP(OK)"}]},
        open(os.path.join(closed_run, "run_summary.json"), "w"))
    reg["campaigns"]["c-closed"] = {
        "pid": 99999999, "kind": "production",
        "run_dir": closed_run, "budget": 100, "jobs": 1}
    json.dump(reg, open(os.path.join(s.work, "campaigns.json"), "w"))
    ledger(
        root, "add", "NW2", "choose action for closed wave", "--note",
        'exec: {"kind": "campaign-next-wave", "params": {'
        '"campaign": "c-closed", "next_task": "HV-NEXT"}}')
    r = s.step(backend="fake", task_id="NW2")
    assert r["verdict"] == "ACCEPTED", r
    hv_directive, reason = s._directive(s._fold_ledger()["HV-NEXT"])
    assert reason is None and hv_directive["kind"] == "harvest-validate"
    print("next-wave policy: zero current residuals route to strict validation")

    diagnostic_run = os.path.join(tmp, "diagnostic-run")
    os.makedirs(diagnostic_run)
    open(os.path.join(diagnostic_run, "quarantine.jsonl"), "w").write(
        '{"ring":"R8_001","reason":"TIMEOUT_BUDGET"}\n')
    json.dump(
        {"rows": [{
            "spec": "R8_001.json", "ring": "R8_001",
            "status": "TIMEOUT_BUDGET"}]},
        open(os.path.join(diagnostic_run, "run_summary.json"), "w"))
    reg["campaigns"]["c-diagnostic"] = {
        "pid": 99999999, "kind": "production",
        "run_dir": diagnostic_run, "budget": 100, "jobs": 1,
        "mem_envelope_gb": 8}
    json.dump(reg, open(os.path.join(s.work, "campaigns.json"), "w"))
    ledger(
        root, "add", "NW3", "choose diagnostic retry", "--note",
        'exec: {"kind": "campaign-next-wave", "params": {'
        '"campaign": "c-diagnostic", "next_task": "RETRY-1", '
        '"followup_task": "PLAN-2", "diagnostic_rung": 0}}')
    r = s.step(backend="fake", task_id="NW3")
    assert r["verdict"] == "ACCEPTED", r
    retry_directive, _ = s._directive(s._fold_ledger()["RETRY-1"])
    plan_directive, _ = s._directive(s._fold_ledger()["PLAN-2"])
    assert retry_directive["kind"] == "campaign-retry-wave"
    assert retry_directive["params"]["budget"] == 200
    assert retry_directive["params"]["mem_envelope_gb"] == 8.0
    assert plan_directive["kind"] == "campaign-next-wave"
    assert plan_directive["params"]["diagnostic_rung"] == 1
    print("next-wave policy: unattributed timeout gets one bounded diagnostic "
          "retry without changing memory or theorem scope")

    try:
        s._exec_knife_trial(
            {}, {"params": {"protocol": "arbitrary-shell"}}, 0)
    except ValueError:
        pass
    else:
        raise AssertionError("knife trial accepted an unregistered protocol")
    ledger(
        root, "add", "KT1", "run exact route twin gate", "--note",
        'exec: {"kind": "knife-trial", "params": {'
        '"protocol": "exact-route-invariance@v1"}}')
    s.kinds["knife-trial"]["execute"] = lambda t, d, b: (
        {
            "kind": "knife-trial",
            "protocol": "exact-route-invariance@v1",
            "known_good_reproduction": True,
            "certificate_replay_controls": True,
            "scientific_verdict": False,
        },
        "test-stub exact twin gate")
    r = s.step(backend="fake", task_id="KT1")
    assert r["verdict"] == "ACCEPTED", r
    print("knife-trial: allowlisted exact twin gate crosses verb plumbing")

    main_agent_control_test(tmp)
    machine_attestation_test(tmp)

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
