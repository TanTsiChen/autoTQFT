"""agent_system: the autonomous work loop, increment 1 (docs/design/agent-system.md).

The orchestrator loop as committed machinery: schedule (ledger `exec:` tasks, create-order
FIFO) -> session (generated profile prompt + task prompt on an untrusted executor backend)
-> adjudicate (per-kind mechanical validator; verdicts never collapse) -> advance (ledger
moves only through its committed CLI writer; accepted artifacts land in the proposals/
inbox, never in guarded trees).

Executor backends are zero-trust plumbing (the CAS-backend pattern): claude-cli,
openai-compat (endpoint/model/key from machine-local env), fake (hermetic tests).
Sessions are RECORDED, not replayed: full transcript in $AUTOTQFT_WORK/agent_runs/<run>/;
the committed side is artifact + agent-run@v1 manifest with content hashes and run ids
only (never machine-local absolute paths).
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


class RunnerError(Exception):
    """The backend failed operationally (never a statement about the task's content)."""


class ParseError(Exception):
    """No JSON document could be extracted from the session output."""


# ---------------------------------------------------------------- executor backends

def _run_fake(system_prompt, task_prompt, budget_s):
    path = os.environ.get("AUTOTQFT_AGENT_FAKE_OUTPUT")
    if not path:
        raise RunnerError("fake backend needs AUTOTQFT_AGENT_FAKE_OUTPUT=<file>")
    return {"text": open(path).read(), "model": "fake"}


def _run_claude_cli(system_prompt, task_prompt, budget_s):
    cmd = ["claude", "-p", "--output-format", "text",
           "--append-system-prompt", system_prompt]
    model = os.environ.get("AUTOTQFT_AGENT_MODEL")
    if model:
        cmd += ["--model", model]
    r = subprocess.run(cmd, input=task_prompt, capture_output=True, text=True,
                       timeout=budget_s)
    if r.returncode != 0:
        raise RunnerError("claude-cli exit %d: %s" % (r.returncode,
                                                      (r.stderr or "").strip()[-400:]))
    return {"text": r.stdout, "model": model or "claude-cli-default"}


def _run_openai_compat(system_prompt, task_prompt, budget_s):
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
        with urllib.request.urlopen(req, timeout=budget_s) as resp:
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

def _sha256(data):
    return hashlib.sha256(data if isinstance(data, bytes) else data.encode()).hexdigest()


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
        self.kinds = {"propose-lattice-model": {
            "profile": "proposer",
            "prompt": self._prompt_lattice_model,
            "adjudicate": self._adjudicate_lattice_model,
            "dest": os.path.join("proposals", "lattice_models"),
        }}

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
            picks.append((t["created_seq"], t, d))
        picks.sort(key=lambda x: x[0])
        return [(t, d) for _, t, d in picks], skips

    # -------------------------------------------------- task kind: propose-lattice-model

    def _prompt_lattice_model(self, task, directive):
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

    def _adjudicate_lattice_model(self, text):
        doc = _extract_json(text)
        sys.path.insert(0, os.path.join(_REPO_CODE, "prototype"))
        from lattice_contracts import validate_lattice_model
        validate_lattice_model(doc)                    # ValueError -> REJECTED_CONTRACT
        return doc, "lattice_contracts.validate_lattice_model"

    # -------------------------------------------------- state advance (committed writers)

    def _ledger_cli(self, *args):
        r = subprocess.run([sys.executable, self._p("scripts", "task_ledger.py")]
                           + list(args), capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError("ledger CLI failed: %s" % (r.stderr or r.stdout).strip())
        return r.stdout

    # -------------------------------------------------- the step

    def step(self, backend="claude-cli", task_id=None, budget_s=900):
        """ONE closed loop: schedule -> session -> adjudicate -> advance."""
        picks, skips = self.eligible()
        if task_id is not None:
            picks = [(t, d) for t, d in picks if t["task"] == task_id]
            if not picks:
                raise SystemExit("task %r is not eligible (missing, closed, no/bad "
                                 "directive, or unmet deps)" % task_id)
        if not picks:
            return {"verdict": "NOOP", "skips": skips}
        task, directive = picks[0]
        kind = self.kinds[directive["kind"]]
        system_prompt = open(self._p("harness", "generated",
                                     kind["profile"] + ".system.md")).read()
        task_prompt = kind["prompt"](task, directive)

        run_id = "%s-%d" % (task["task"], int(time.time()))
        run_dir = os.path.join(self.work, "agent_runs", run_id)
        os.makedirs(run_dir, exist_ok=True)
        open(os.path.join(run_dir, "system.md"), "w").write(system_prompt)
        open(os.path.join(run_dir, "task.md"), "w").write(task_prompt)

        t0 = time.time()
        text, verdict, detail, doc, adjudicator = None, None, "", None, None
        try:
            res = BACKENDS[backend](system_prompt, task_prompt, budget_s)
            text = res["text"]
            model = res["model"]
        except subprocess.TimeoutExpired:
            verdict, detail, model = "TIMEOUT_BUDGET", "backend exceeded %ds" % budget_s, None
        except RunnerError as e:
            verdict, detail, model = "RUNNER_ERROR", str(e), None
        if text is not None:
            open(os.path.join(run_dir, "output.txt"), "w").write(text)
            try:
                doc, adjudicator = kind["adjudicate"](text)
                verdict = "ACCEPTED"
            except ParseError as e:
                verdict, detail = "PARSE_ERROR", str(e)
            except ValueError as e:
                verdict, detail = "REJECTED_CONTRACT", str(e)
        seconds = round(time.time() - t0, 2)

        result = {"verdict": verdict, "task": task["task"], "kind": directive["kind"],
                  "run": run_id, "backend": backend, "seconds": seconds,
                  "detail": detail, "skips": skips}
        if verdict == "ACCEPTED":
            slug = re.sub(r"[^A-Za-z0-9_-]", "-", str(doc.get("model", "proposal")))[:60]
            rel = os.path.join(kind["dest"], "%s__%s.json" % (task["task"], slug))
            artifact = json.dumps(doc, indent=1, sort_keys=True) + "\n"
            os.makedirs(self._p(kind["dest"]), exist_ok=True)
            open(self._p(rel), "w").write(artifact)
            manifest = {"schema": "agent-run@v1", "run": run_id, "task": task["task"],
                        "kind": directive["kind"], "profile": kind["profile"],
                        "backend": backend, "model": model, "started": int(t0),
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
                                             adjudicator, backend))
            result.update(artifact=rel.replace(os.sep, "/"),
                          manifest=mrel.replace(os.sep, "/"))
        else:
            self._ledger_cli("note", task["task"],
                             "agent-run %s: %s -- %s" % (run_id, verdict, detail[:300]))
        open(os.path.join(run_dir, "run.json"), "w").write(
            json.dumps(result, indent=1, sort_keys=True) + "\n")
        return result
