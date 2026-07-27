"""agent_system: the autonomous work loop, increments 1-3 (docs/design/agent-system.md).

The orchestrator loop as committed machinery: schedule (ledger `exec:` tasks, create-order
FIFO, visible skips) -> session (generated profile prompt + task prompt on an untrusted
executor backend; tool-using sessions where the kind allows it) -> adjudicate (per-kind
mechanical validator; verdicts never collapse) -> advance (ledger moves only through its
committed CLI writer; accepted artifacts land in the proposals/ inbox, never in guarded
trees).

Increment 3 adds the currently registered THEORY-SIDE worker species: VERB kinds --
deterministic execution of committed ops verbs with mechanical postconditions and no LLM
backend. This is an implementation fact, not a permanent ban on untrusted AI theory
proposals; main-agent control and proposal placement remain later increments. A verb kind may
declare a `ready` predicate: a not-yet-ready task (campaign still live) is a VISIBLE
WAITING skip at scheduling time -- no lease, no ledger churn, no attempt burned; `loop`
in poll mode sleeps and re-checks until the queue truly drains.  This mechanizes the
campaign lifecycle: retry-wave (campaign resume at escalated budget) -> harvest-validate
(default whole-set scope requires accounting green, zero deferred/quarantine,
and event-log contiguity; explicit partial checkpoints are non-closure) ->
claims-audit (session kind), chained by
ordinary ledger depends_on.  The KB COMMIT stays OUTSIDE the loop: publication is not the
loop's authority.

Supervision (increment 2): every attempt takes a LEASE (in_progress + a lease note);
stale leases are reclaimed, never silently stolen; a kind's attempt budget exhausting
escalates the task to `blocked` with a HUMAN-GATE note -- the async human-gate queue in
its minimal form (`gate()` lists it; the loop never blocks on a human). This
operational pause never retires a feasible scientific obligation or supports a
terminal scientific verdict. `loop()` runs
steps until NOOP, an attempt ceiling, or a consecutively-failing backend.

Executor backends are zero-trust plumbing (the CAS-backend pattern): claude-cli (tool
sessions via its allowed-tools surface), openai-compat (text only; tool sessions are a
NAMED unsupported input, never a silent degradation), fake (hermetic tests).  Sessions
are RECORDED, not replayed: full transcript in $AUTOTQFT_WORK/agent_runs/<run>/; the
committed side is artifact + agent-run@v1 manifest with content hashes and run ids only
(never machine-local absolute paths).
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.request

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO_CODE = os.path.dirname(os.path.dirname(_HERE))   # code imports (validators) stay real
EXEC_PREFIX = "exec: "
VERDICTS = ("ACCEPTED", "REJECTED_CONTRACT", "PARSE_ERROR", "TIMEOUT_BUDGET",
            "RUNNER_ERROR", "NOOP")
_FAIL_NOTE = re.compile(r"^agent-run \S+: (REJECTED_CONTRACT|PARSE_ERROR|"
                        r"TIMEOUT_BUDGET|RUNNER_ERROR)")
_LEASE_NOTE = re.compile(r"^agent-lease (\S+) started=(\d+)$")


class RunnerError(Exception):
    """The backend failed operationally (never a statement about the task's content)."""


class ParseError(Exception):
    """No JSON document could be extracted from the session output."""


# ---------------------------------------------------------------- executor backends

def _run_fake(system_prompt, task_prompt, budget_s, tools=(), cwd=None):
    path = os.environ.get("AUTOTQFT_AGENT_FAKE_OUTPUT")
    if not path:
        raise RunnerError("fake backend needs AUTOTQFT_AGENT_FAKE_OUTPUT=<file>")
    return {"text": open(path).read(), "model": "fake"}


def _run_claude_cli(system_prompt, task_prompt, budget_s, tools=(), cwd=None):
    cmd = ["claude", "-p", "--output-format", "text",
           "--append-system-prompt", system_prompt]
    if tools:
        cmd += ["--allowedTools", ",".join(tools)]
    model = os.environ.get("AUTOTQFT_AGENT_MODEL")
    if model:
        cmd += ["--model", model]
    r = subprocess.run(
        cmd, input=task_prompt, capture_output=True, text=True,
        timeout=_timeout_seconds(budget_s), cwd=cwd)
    if r.returncode != 0:
        raise RunnerError("claude-cli exit %d: %s" % (r.returncode,
                                                      (r.stderr or "").strip()[-400:]))
    return {"text": r.stdout, "model": model or "claude-cli-default"}


def _run_openai_compat(system_prompt, task_prompt, budget_s, tools=(), cwd=None):
    if tools:
        raise RunnerError("openai-compat backend has no tool-using sessions "
                          "(UNSUPPORTED input, not a degradation); use claude-cli or "
                          "the adopted runtime backend")
    base = os.environ.get("AUTOTQFT_AGENT_ENDPOINT")
    model = os.environ.get("AUTOTQFT_AGENT_MODEL")
    if not base or not model:
        raise RunnerError("openai-compat backend needs AUTOTQFT_AGENT_ENDPOINT and "
                          "AUTOTQFT_AGENT_MODEL (machine-local .autotqft/env.local)")
    body = json.dumps({"model": model, "messages": [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": task_prompt}]}).encode()
    req = urllib.request.Request(base.rstrip("/") + "/chat/completions", data=body,
                                 headers={"Content-Type": "application/json"})
    key = os.environ.get("AUTOTQFT_AGENT_API_KEY")
    if key:
        req.add_header("Authorization", "Bearer " + key)
    try:
        with urllib.request.urlopen(
                req, timeout=_timeout_seconds(budget_s)) as resp:
            doc = json.load(resp)
    except Exception as e:                                             # noqa: BLE001
        raise RunnerError("openai-compat request failed: %s" % str(e)[:400])
    try:
        return {"text": doc["choices"][0]["message"]["content"], "model": model}
    except (KeyError, IndexError, TypeError):
        raise RunnerError("openai-compat: unexpected response shape")


BACKENDS = {"fake": _run_fake, "claude-cli": _run_claude_cli,
            "openai-compat": _run_openai_compat}


# ---------------------------------------------------------------- helpers

def _timeout_seconds(budget_s):
    """Zero disables an operational agent/verb watchdog."""
    if budget_s < 0:
        raise ValueError("agent budget must be nonnegative")
    return None if budget_s == 0 else budget_s

def _sha256(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


_LOCAL_PATH = re.compile(r"(/Users/|/home/|[A-Za-z]:\\\\)")


def _no_local_paths(doc):
    """Committed artifacts must be machine-portable: reject local absolute paths."""
    m = _LOCAL_PATH.search(json.dumps(doc))
    if m:
        raise ValueError("artifact carries a machine-local absolute path (%s...) -- "
                         "manifests and artifacts hold run ids and repo-relative "
                         "refs only" % m.group(0))


def _extract_json(text):
    """The single JSON object in the session output (fences and prose tolerated)."""
    i, j = text.find("{"), text.rfind("}")
    if i < 0 or j <= i:
        raise ParseError("no JSON object delimiters in output (%d chars)" % len(text))
    try:
        return json.loads(text[i:j + 1])
    except ValueError as e:
        raise ParseError("JSON extraction failed: %s" % e)


# ---------------------------------------------------------------- the system

class AgentSystem:
    def __init__(self, root=None, work=None):
        self.root = root or _REPO_CODE
        self.work = work or os.path.expanduser(
            os.environ.get("AUTOTQFT_WORK", "~/autoTQFT-data/work"))
        self.kinds = {
            "propose-lattice-model": {
                "profile": "proposer", "prompt": self._prompt_lattice_model,
                "adjudicate": self._adjudicate_lattice_model,
                "dest": os.path.join("proposals", "lattice_models"),
                "slug_key": "model", "tools": (), "budget_s": 900, "max_attempts": 3,
            },
            "audit-claims": {
                "profile": "claims-audit", "prompt": self._prompt_audit,
                "adjudicate": self._adjudicate_report,
                "dest": os.path.join("proposals", "audits"),
                "slug_key": "audit", "audit": "claims-audit",
                "tools": ("Read", "Glob", "Grep", "Bash"),
                "budget_s": 1500, "max_attempts": 2,
            },
            "audit-docs-consistency": {
                "profile": "docs-consistency", "prompt": self._prompt_audit,
                "adjudicate": self._adjudicate_report,
                "dest": os.path.join("proposals", "audits"),
                "slug_key": "audit", "audit": "docs-consistency",
                "tools": ("Read", "Glob", "Grep", "Bash"),
                "budget_s": 1500, "max_attempts": 2,
            },
            "campaign-retry-wave": {
                "executor": "verb", "profile": "orchestrator",
                "ready": self._ready_campaign_exited,
                "execute": self._exec_retry_wave,
                "dest": os.path.join("proposals", "ops"),
                "slug_key": "campaign", "budget_s": 300, "max_attempts": 2,
            },
            "harvest-validate": {
                "executor": "verb", "profile": "orchestrator",
                "ready": self._ready_campaign_exited,
                "execute": self._exec_harvest_validate,
                "dest": os.path.join("proposals", "ops"),
                "slug_key": "campaign", "budget_s": 600, "max_attempts": 2,
            },
            "wall-digest": {
                "executor": "verb", "profile": "orchestrator",
                "ready": self._ready_campaign_exited,
                "execute": self._exec_wall_digest,
                "dest": os.path.join("proposals", "ops"),
                "slug_key": "campaign", "budget_s": 300, "max_attempts": 2,
            },
        }

    def _p(self, *parts):
        return os.path.join(self.root, *parts)

    # -------------------------------------------------- scheduler

    def _fold_ledger(self):
        path = self._p("tasks", "ledger.jsonl")
        tasks = {}
        if not os.path.exists(path):
            return tasks
        for line in open(path):
            line = line.strip()
            if not line:
                continue
            ev = json.loads(line)
            t = ev["task"]
            if ev["event"] == "create":
                tasks[t] = {"task": t, "title": ev["title"], "state": ev["state"],
                            "depends_on": ev.get("depends_on", []), "notes": [],
                            "created_seq": ev["seq"]}
                if ev.get("note"):
                    tasks[t]["notes"].append(ev["note"])
            elif ev["event"] == "state":
                tasks[t]["state"] = ev["state"]
                if ev.get("note"):
                    tasks[t]["notes"].append(ev["note"])
            elif ev["event"] == "note":
                tasks[t]["notes"].append(ev["note"])
        return tasks

    def _directive(self, task):
        """(directive|None, reason).  Latest exec: note wins; malformed is VISIBLE."""
        for note in reversed(task["notes"]):
            if not note.startswith(EXEC_PREFIX):
                continue
            try:
                d = json.loads(note[len(EXEC_PREFIX):])
            except ValueError as e:
                return None, "BAD_DIRECTIVE: not JSON (%s)" % e
            if d.get("kind") not in self.kinds:
                return None, "BAD_DIRECTIVE: unknown kind %r" % d.get("kind")
            return d, None
        return None, "no exec directive"

    def eligible(self):
        """([(task, directive)] in create order, [(task_id, reason)] visible skips)."""
        tasks = self._fold_ledger()
        picks, skips = [], []
        for t in tasks.values():
            if t["state"] != "queued":
                continue
            d, reason = self._directive(t)
            if d is None:
                if reason != "no exec directive":     # plain human tasks aren't "skips"
                    skips.append((t["task"], reason))
                continue
            unmet = [x for x in t["depends_on"]
                     if tasks.get(x, {}).get("state") not in ("done", "superseded")]
            if unmet:
                skips.append((t["task"], "unmet deps: %s" % ",".join(unmet)))
                continue
            ready = self.kinds[d["kind"]].get("ready")
            if ready is not None:
                ok, reason = ready(t, d)
                if not ok:                    # WAITING: visible, no lease, no attempt
                    skips.append((t["task"], reason))
                    continue
            picks.append((t["created_seq"], t, d))
        picks.sort(key=lambda x: x[0])
        return [(t, d) for _, t, d in picks], skips

    # -------------------------------------------------- supervision (increment 2)

    def _failed_attempts(self, task):
        return sum(1 for n in task["notes"] if _FAIL_NOTE.match(n))

    def gate(self):
        """The async human-gate queue: blocked tasks, for the lead, loop never waits."""
        return sorted((t for t in self._fold_ledger().values()
                       if t["state"] == "blocked"), key=lambda t: t["created_seq"])

    def reclaim(self, ttl_s=7200):
        """Return stale agent leases (in_progress, lease note older than ttl) to queued."""
        reclaimed = []
        for t in self._fold_ledger().values():
            if t["state"] != "in_progress" or not t["notes"]:
                continue
            m = _LEASE_NOTE.match(t["notes"][-1])
            if m and time.time() - int(m.group(2)) > ttl_s:
                self._ledger_cli("set", t["task"], "queued", "--note",
                                 "stale agent lease reclaimed (run %s)" % m.group(1))
                reclaimed.append(t["task"])
        return reclaimed

    # -------------------------------------------------- task kind: propose-lattice-model

    def _prompt_lattice_model(self, task, directive, kind):
        schema = open(self._p("harness", "contracts",
                              "lattice-model.v1.schema.json")).read()
        example = open(self._p("harness", "contracts", "examples",
                               "toric_code.lattice-model.json")).read()
        params = directive.get("params", {})
        return "\n".join([
            "TASK %s: %s" % (task["task"], task["title"]),
            "",
            "Parameters:",
            json.dumps(params, indent=1, sort_keys=True),
            "",
            "Emit exactly ONE lattice-model@v1 JSON document for the target above.",
            "Requirements (the validator, not you, decides):",
            "- conform to the lattice-model@v1 contract; spatial dimension 2 only;",
            "- every term's coupling name declared in `couplings`;",
            "- operator strings and selectors are opaque notation, but be conventional",
            "  and self-explanatory (as in the example);",
            "- symmetries go in `symmetries_nominated` -- nominations only;",
            "- `provenance.trail` must record your actual search trail: what you",
            "  considered, why this construction, expected correspondence;",
            "- English only; no absolute filesystem paths; no personal information.",
            "",
            "The contract schema:",
            schema,
            "",
            "A committed reference example:",
            example,
            "",
            "Output ONLY the JSON document (no prose before or after).",
        ])

    def _adjudicate_lattice_model(self, text, kind):
        doc = _extract_json(text)
        sys.path.insert(0, os.path.join(_REPO_CODE, "prototype"))
        from lattice_contracts import validate_lattice_model
        validate_lattice_model(doc)                    # ValueError -> REJECTED_CONTRACT
        return doc, "lattice_contracts.validate_lattice_model"

    # -------------------------------------------------- task kinds: audits

    def _prompt_audit(self, task, directive, kind):
        schema = open(self._p("harness", "contracts",
                              "audit-report.v1.schema.json")).read()
        example = open(self._p("harness", "contracts", "examples",
                               "claims_audit.audit-report.json")).read()
        params = directive.get("params", {})
        return "\n".join([
            "TASK %s: %s" % (task["task"], task["title"]),
            "",
            "Parameters:",
            json.dumps(params, indent=1, sort_keys=True),
            "",
            "Run the audit your profile mandates, from the repository root, using ONLY",
            "your allowed read-only tools.  Then output exactly ONE audit-report@v1",
            "JSON document with `audit` = %r." % kind["audit"],
            "Requirements (the validator, not you, decides):",
            "- verdict_scope is the literal 'advisory' -- you report evidence, you",
            "  never adjudicate;",
            "- every finding carries claim / observed / evidence, and the evidence",
            "  must name the exact command, file or path so any harness can replay it;",
            "- an empty findings list IS a valid (clean) report -- never invent",
            "  findings to look useful;",
            "- `provenance.trail` records what you checked and how;",
            "- English only; no absolute filesystem paths; no personal information.",
            "",
            "The contract schema:",
            schema,
            "",
            "A committed reference example (shape only, not real findings):",
            example,
            "",
            "End your session by outputting ONLY the JSON document (no prose after).",
        ])

    def _adjudicate_report(self, text, kind):
        doc = _extract_json(text)
        sys.path.insert(0, os.path.join(_REPO_CODE, "prototype"))
        from report_contracts import validate_audit_report
        validate_audit_report(doc)                     # ValueError -> REJECTED_CONTRACT
        if doc["audit"] != kind["audit"]:
            raise ValueError("report audit=%r but the task's kind mandates %r"
                             % (doc["audit"], kind["audit"]))
        return doc, "report_contracts.validate_audit_report"

    # ---------------- current theory verb kinds (deterministic, no LLM backend)

    def _registry(self):
        path = os.path.join(self.work, "campaigns.json")
        return json.load(open(path)) if os.path.exists(path) else {"campaigns": {}}

    @staticmethod
    def _pid_alive(pid):
        try:
            os.kill(int(pid), 0)
            return True
        except Exception:                                  # noqa: BLE001
            return False

    def _ready_campaign_exited(self, task, directive):
        cid = directive.get("params", {}).get("campaign")
        if not cid:
            return True, ""                  # malformed param surfaces at execute time
        c = self._registry()["campaigns"].get(cid)
        if c is None:
            return True, ""                  # unknown campaign surfaces at execute time
        if self._pid_alive(c["pid"]):
            return False, "WAITING: campaign %s still live (pid %s)" % (cid, c["pid"])
        return True, ""

    def _ops(self, *argv, timeout=None):
        r = subprocess.run([sys.executable, self._p("prototype", "ops.py")]
                           + list(argv), capture_output=True, text=True,
                           timeout=timeout, cwd=self.root)
        return r

    def _exec_retry_wave(self, task, directive, budget_s):
        params = directive.get("params", {})
        cid = params.get("campaign")
        if not cid:
            raise ValueError("directive params need 'campaign'")
        wave_budget = str(params.get("budget", 7200))
        args = ["campaign", "resume", cid, "--budget", wave_budget]
        if "jobs" in params:
            args += ["--jobs", str(params["jobs"])]
        if "mem_envelope_gb" in params:
            args += [
                "--mem-envelope-gb",
                str(params["mem_envelope_gb"])]
        r = self._ops(*args, timeout=_timeout_seconds(budget_s))
        out = (r.stdout or "") + (r.stderr or "")
        if r.returncode != 0:
            raise RunnerError("campaign resume failed: %s" % out.strip()[-400:])
        c = self._registry()["campaigns"].get(cid, {})
        if not self._pid_alive(c.get("pid", -1)):          # postcondition: wave is LIVE
            raise ValueError("resume reported success but campaign %s is not live "
                             "(registry pid %s)" % (cid, c.get("pid")))
        # NO raw verb output in the artifact: shell output carries machine-local paths;
        # committed artifacts stay machine-portable (run ids + repo-relative refs only).
        doc = {"kind": "campaign-retry-wave", "campaign": cid,
               "budget_s": int(wave_budget), "pid_live": True}
        if "mem_envelope_gb" in params:
            doc["mem_envelope_gb"] = float(params["mem_envelope_gb"])
        return doc, "ops.py campaign resume + registry pid-live postcondition"

    @staticmethod
    def _events_contiguous(path):
        """(distinct-seq count, ok) for kb/events.jsonl's REAL invariant: integer seqs,
        monotone non-decreasing line to line, and the DISTINCT seq values form the
        gapless range 1..max.  Consecutive lines legitimately SHARE a seq — the
        intent+commit pair of the plan-then-commit ingest pattern (kb-ingest playbook);
        line-number == seq is the task_ledger convention, NOT this file's."""
        seen, prev, line_no = set(), 0, 0
        for line in open(path):
            line = line.strip()
            if not line:
                continue
            line_no += 1
            ev = json.loads(line)
            s = ev.get("seq")
            if not isinstance(s, int) or s < 1 or s < prev:
                return line_no, False
            prev = s
            seen.add(s)
        ok = (not seen) or (seen == set(range(1, max(seen) + 1)))
        return len(seen), ok

    def _exec_harvest_validate(self, task, directive, budget_s):
        params = directive.get("params", {})
        cid = params.get("campaign", "")
        allow_partial = params.get("allow_partial_checkpoint", False)
        if not isinstance(allow_partial, bool):
            raise ValueError("allow_partial_checkpoint must be Boolean")
        out_json = os.path.join(self.work, "harvest_audit_%s.json" % task["task"])
        r = subprocess.run([sys.executable,
                            self._p("prototype", "coverage_audit.py"),
                            "--json", out_json],
                           capture_output=True, text=True,
                           timeout=_timeout_seconds(budget_s),
                           cwd=self.root)
        if r.returncode != 0 and not os.path.exists(out_json):
            raise RunnerError("coverage_audit did not run: %s"
                              % ((r.stderr or r.stdout).strip()[-400:]))
        audit = json.load(open(out_json))
        events_path = self._p("kb", "events.jsonl")
        n_events, contiguous = self._events_contiguous(events_path)
        quarantine = {}
        c = self._registry()["campaigns"].get(cid)
        if c and os.path.exists(os.path.join(c["run_dir"], "quarantine.jsonl")):
            for line in open(os.path.join(c["run_dir"], "quarantine.jsonl")):
                row = json.loads(line)
                key = row.get("reason", "?")
                quarantine[key] = quarantine.get(key, 0) + 1
        accounting_green = bool(
            audit.get("accounting_green", audit.get("green")))
        audited_scope_complete = bool(
            audit.get("audited_scope_complete", False))
        residual_count = sum(quarantine.values())
        doc = {"kind": "harvest-validate", "campaign": cid,
               "validation_scope": (
                   "partial_checkpoint" if allow_partial else
                   "whole_set_closure"),
               "coverage_accounting_green": accounting_green,
               "coverage_audited_scope_complete":
                   audited_scope_complete,
               "coverage_leaks": audit.get("leaks_total"),
               "coverage_deferred": audit.get("deferred_total"),
               "whole_set_closure_eligible": (
                   audited_scope_complete and residual_count == 0),
               "events": {"count": n_events, "contiguous": contiguous},
               "quarantine_remaining": quarantine,
               "operational_residual_count": residual_count}
        if not accounting_green:
            raise ValueError("coverage accounting RED (%s leaks) -- validation blocked, the "
                             "red list is the todo inventory" % audit.get("leaks_total"))
        if not contiguous:
            raise ValueError("kb/events.jsonl seq NOT contiguous at %d -- event-log "
                             "integrity broken, do not commit" % n_events)
        if not allow_partial:
            if residual_count:
                raise ValueError(
                    "whole-set closure has %d operational residual(s); "
                    "retry with raised or disabled watchdogs" % residual_count)
            if not audited_scope_complete:
                raise ValueError(
                    "whole-set closure has named deferred obligations; "
                    "NO-LEAK accounting green does not complete the audited scope")
        adjudicator = (
            "partial checkpoint only: NO-LEAK accounting + event-log integrity; "
            "not scientific closure"
            if allow_partial else
            "audited_scope_complete + zero operational residuals + "
            "event-log integrity; applies only to the declared campaign scope")
        return doc, adjudicator

    def _exec_wall_digest(self, task, directive, budget_s):
        """Mechanical triage of a campaign's unresolved tail (algorithm-evolution lane,
        first station): every quarantined ring attributed to a named wall or honestly
        UNATTRIBUTED; the artifact is the knife line's demand queue."""
        params = directive.get("params", {})
        cid = params.get("campaign")
        if not cid:
            raise ValueError("directive params need 'campaign'")
        c = self._registry()["campaigns"].get(cid)
        if c is None:
            raise ValueError("unknown campaign %r in the ops registry" % cid)
        sys.path.insert(0, os.path.join(_REPO_CODE, "prototype"))
        import wall_digest
        doc = wall_digest.digest(c["run_dir"])
        doc["campaign"] = cid
        return doc, "wall_digest.digest (named-wall registry + death signatures; " \
                    "unattributed stays unattributed)"

    # -------------------------------------------------- state advance (committed writers)

    def _ledger_cli(self, *args):
        r = subprocess.run([sys.executable, self._p("scripts", "task_ledger.py")]
                           + list(args), capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError("ledger CLI failed: %s" % (r.stderr or r.stdout).strip())
        return r.stdout

    # -------------------------------------------------- the step

    def step(self, backend="claude-cli", task_id=None, budget_s=None):
        """ONE closed loop: schedule -> lease -> session -> adjudicate -> advance."""
        picks, skips = self.eligible()
        if task_id is not None:
            picks = [(t, d) for t, d in picks if t["task"] == task_id]
            if not picks:
                raise SystemExit("task %r is not eligible (missing, closed, leased, "
                                 "no/bad directive, or unmet deps)" % task_id)
        if not picks:
            return {"verdict": "NOOP", "skips": skips}
        task, directive = picks[0]
        kind = self.kinds[directive["kind"]]
        budget = kind["budget_s"] if budget_s is None else budget_s
        _timeout_seconds(budget)
        is_verb = kind.get("executor") == "verb"

        run_id = "%s-%d" % (task["task"], int(time.time()))
        run_dir = os.path.join(self.work, "agent_runs", run_id)
        os.makedirs(run_dir, exist_ok=True)
        system_prompt, task_prompt, text, model = "", "", None, None
        if not is_verb:
            system_prompt = open(self._p("harness", "generated",
                                         kind["profile"] + ".system.md")).read()
            task_prompt = kind["prompt"](task, directive, kind)
            open(os.path.join(run_dir, "system.md"), "w").write(system_prompt)
            open(os.path.join(run_dir, "task.md"), "w").write(task_prompt)
        open(os.path.join(run_dir, "directive.json"), "w").write(
            json.dumps(directive, indent=1, sort_keys=True))
        self._ledger_cli("set", task["task"], "in_progress", "--note",
                         "agent-lease %s started=%d" % (run_id, int(time.time())))

        t0 = time.time()
        verdict, detail, doc, adjudicator = None, "", None, None
        if is_verb:
            try:
                doc, adjudicator = kind["execute"](task, directive, budget)
                _no_local_paths(doc)
                verdict = "ACCEPTED"
            except subprocess.TimeoutExpired:
                verdict, detail = "TIMEOUT_BUDGET", "verb exceeded %ds" % budget
            except RunnerError as e:
                verdict, detail = "RUNNER_ERROR", str(e)
            except ValueError as e:
                verdict, detail = "REJECTED_CONTRACT", str(e)
            model = "verb"
            text = json.dumps(doc, sort_keys=True) if doc is not None else detail
            open(os.path.join(run_dir, "output.txt"), "w").write(text or "")
        else:
            try:
                res = BACKENDS[backend](system_prompt, task_prompt, budget,
                                        tools=kind["tools"], cwd=self.root)
                text, model = res["text"], res["model"]
            except subprocess.TimeoutExpired:
                verdict, detail = "TIMEOUT_BUDGET", "backend exceeded %ds" % budget
            except RunnerError as e:
                verdict, detail = "RUNNER_ERROR", str(e)
            if text is not None:
                open(os.path.join(run_dir, "output.txt"), "w").write(text)
                try:
                    doc, adjudicator = kind["adjudicate"](text, kind)
                    _no_local_paths(doc)
                    verdict = "ACCEPTED"
                except ParseError as e:
                    verdict, detail = "PARSE_ERROR", str(e)
                except ValueError as e:
                    verdict, detail = "REJECTED_CONTRACT", str(e)
        seconds = round(time.time() - t0, 2)

        backend_name = "verb" if is_verb else backend
        result = {"verdict": verdict, "task": task["task"], "kind": directive["kind"],
                  "run": run_id, "backend": backend_name, "seconds": seconds,
                  "detail": detail, "skips": skips}
        if verdict == "ACCEPTED":
            slug = re.sub(r"[^A-Za-z0-9_-]", "-",
                          str(doc.get(kind["slug_key"], "artifact")))[:60]
            rel = os.path.join(kind["dest"], "%s__%s.json" % (task["task"], slug))
            artifact = json.dumps(doc, indent=1, sort_keys=True) + "\n"
            os.makedirs(self._p(kind["dest"]), exist_ok=True)
            open(self._p(rel), "w").write(artifact)
            manifest = {"schema": "agent-run@v1", "run": run_id, "task": task["task"],
                        "kind": directive["kind"], "profile": kind["profile"],
                        "backend": backend_name, "model": model, "started": int(t0),
                        "seconds": seconds, "verdict": verdict,
                        "adjudicator": adjudicator, "artifact": rel.replace(os.sep, "/"),
                        "prompt_sha256": _sha256(system_prompt + "\n" + task_prompt),
                        "output_sha256": _sha256(text),
                        "artifact_sha256": _sha256(artifact)}
            mrel = rel[:-len(".json")] + ".run.json"
            open(self._p(mrel), "w").write(
                json.dumps(manifest, indent=1, sort_keys=True) + "\n")
            self._ledger_cli("set", task["task"], "done", "--evidence",
                             "agent-run %s: ACCEPTED %s sha256=%s; adjudicator=%s; "
                             "backend=%s" % (run_id, rel.replace(os.sep, "/"),
                                             manifest["artifact_sha256"][:16],
                                             adjudicator, backend_name))
            result.update(artifact=rel.replace(os.sep, "/"),
                          manifest=mrel.replace(os.sep, "/"))
        else:
            fail_note = "agent-run %s: %s -- %s" % (run_id, verdict, detail[:300])
            failed = self._failed_attempts(task) + 1
            if failed >= kind["max_attempts"]:
                self._ledger_cli("set", task["task"], "blocked", "--note",
                                 "HUMAN-GATE: %d/%d attempts exhausted; %s"
                                 % (failed, kind["max_attempts"], fail_note))
                result["escalated"] = "HUMAN-GATE"
            else:
                self._ledger_cli("set", task["task"], "queued", "--note", fail_note)
        open(os.path.join(run_dir, "run.json"), "w").write(
            json.dumps(result, indent=1, sort_keys=True) + "\n")
        return result

    # -------------------------------------------------- the loop (increment 2)

    def loop(self, backend="claude-cli", max_steps=20):
        """Steps until NOOP, the step ceiling, or a consecutively-failing backend."""
        out = []
        reclaimed = self.reclaim()
        if reclaimed:
            out.append({"verdict": "RECLAIMED", "tasks": reclaimed})
        consec_runner_err = 0
        for _ in range(max_steps):
            r = self.step(backend=backend)
            out.append(r)
            if r["verdict"] == "NOOP":
                break
            consec_runner_err = (consec_runner_err + 1
                                 if r["verdict"] == "RUNNER_ERROR" else 0)
            if consec_runner_err >= 2:
                out.append({"verdict": "ABORT",
                            "detail": "backend failed twice consecutively; stopping "
                                      "the loop instead of burning attempts"})
                break
        return out

    @staticmethod
    def waiting(results):
        """Task ids currently in a WAITING skip, from a loop()/step() result list."""
        last = results[-1] if results else {}
        return [tid for tid, reason in last.get("skips", [])
                if reason.startswith("WAITING")]
