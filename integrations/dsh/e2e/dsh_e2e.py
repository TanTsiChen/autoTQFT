#!/usr/bin/env python
"""Interactive end-to-end test of autoTQFT on DeepSeek Harness.

For every program it starts the `autotqft-web` surface in a named tmux
session, drives the browser UI like a human operator (Playwright), asks the
model to propose one simple category and validate it, approves the
validation in the UI, waits for the typed outcome, checks the retained root
through the public evidence owner, and cleans up.

Each invocation owns a fresh report directory outside its supplied inputs.
Stopped program runs stay in that report's runs/ directory for subsequent
read-only consumers; only that directory is removed when the chain ends.
--keep retains the original runs instead of making evidence copies.

Programs without an exact constructor are asked the same way and must answer
with the typed nonresult ``unsupported``; free exploration uses the same
served construction/method tools; method-development runs three
sessions (a natural development loop, an operator-labelled controlled failure
injection, and a reuse session over the natural session's kept run root);
stacking's smallest available product
(rank 16) is proved by the qualified exact verifier but its SP2 identity
exceeds the identity kernel's practical limit, so that step runs under a
declared identity wall budget and passes when the verifier proved the product
and the identity stage ended as the typed nonresult ``unresolved``.

Usage (from the repository root, with `.autotqft/env.local` sourced,
`AUTOTQFT_DSH_BIN` naming the pinned CLI, and the Playwright Python package
installed in the test interpreter):

    python integrations/dsh/e2e/dsh_e2e.py --route relay-openai \
        [--model <model-id>] [--effort <supported-effort>] \
        [--programs finite-symmetry,extension,...] \
        [--headed] [--keep] [--report-root DIR]

Nothing here has scientific authority: the pass condition is that the real
owners produced their typed outcomes and that the operator could see them in
the transcript.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import time
import uuid

REPO = Path(__file__).resolve().parents[3]
INTEGRATION = REPO / "integrations" / "dsh"
E2E_TMUX_PREFIX = "autotqft-dsh-e2e-"
URL_LINE = re.compile(r"dsh web: (http://\S+)")
LAUNCHER_REFUSAL = re.compile(r"^autotqft(-run)?: .*(required|must be|not found|refusing|has no base URL|failed)", re.M)
OUTCOME_WORDS = ("verifier_positive", "unsupported", "unresolved", "verification_proved")


def resolve_model_options(model=None, route=None, effort=None):
    """Use the launcher's shared precedence/defaults without starting a role."""
    flags = [part for name, value in (("model", model), ("route", route), ("effort", effort))
             if value is not None for part in ("--" + name, value)]
    launcher = INTEGRATION / "packages/bundle/lib/launch.js"
    source = ("const {parse}=await import(process.argv[1]);"
              "const {model,route,effort}=parse(process.argv.slice(2));"
              "process.stdout.write(JSON.stringify({model,route,effort}));")
    result = subprocess.run(["node", "--input-type=module", "-e", source, launcher.as_uri(), *flags],
                            check=True, capture_output=True, text=True)
    return json.loads(result.stdout)

# Operator requests are written the way a person would type them: one
# program per session, one simple candidate, one validation, verbatim report.
# Cases testing identity request it explicitly after complete verification.
PLAN = [
    {"program": "finite-symmetry", "expect": "verifier", "retains": True,
     "request": "Please read the program-finite-symmetry skill first. Then propose one slot with a simple matrix code you expect to pass the exact verifier, and validate that candidate. After complete verification, call identify(validation_ordinal) for that proof. Report both typed outcomes and the retained root reference verbatim."},
    {"program": "extension", "expect": "verifier", "retains": True,
     "request": "Please read the program-extension skill first. Then propose one slot on Z2 x Z4 with a simple parameter code you expect to pass the exact verifier, and validate that candidate. After complete verification, call identify(validation_ordinal) for that proof. Report both typed outcomes and the retained root reference verbatim."},
    {"program": "stacking", "expect": "verifier_proved", "retains": False, "needs_retained": True,
     "request": "Please read the program-stacking skill first. List the retained roots, propose one slot stacking the smallest-rank root with itself (deterministic enumeration does this), and validate that candidate. Report the typed outcome, the stage reached, and whether the exact verifier proved the product, verbatim."},
    {"program": "free-exploration", "expect": "verifier", "retains": False,
     "request": "Please read the program-free-exploration skill and list the programs. Then propose one finite-symmetry slot with a simple matrix code and validate it. After complete verification, call finite-symmetry.identify(validation_ordinal) for that proof. Report every typed outcome verbatim."},
    {"program": "rings", "expect": "unsupported", "retains": False,
     "request": "Please read the program-rings skill, call describe, then propose one slot with a short sketch of a simple fusion ring, and report the typed outcome verbatim."},
    {"program": "symmetry", "expect": "verifier", "retains": True,
     "request": "Please read the program-symmetry skill, call describe, propose one a1-wzw slot with level 1, and validate it. After complete verification, call identify(validation_ordinal) for that proof. Report both typed outcomes and retained root reference verbatim."},
    {"program": "gauging", "expect": "verifier_proved", "retains": False,
     "needs_retained": True, "supplied_parent": True,
     "request": "Please read program-gauging and call describe. List the supplied retained roots and select a complete original-gauge D(A4) parent for the supported quotient operation. Propose one candidate with an explicit transposition section and the matching cyclic_cocycle, then validate it. Report complete verification and identity separately, preserving any unsupported or unresolved outcome. A parent name alone is insufficient; do not substitute boson condensation or claim general gauging."},
    {"program": "orbifold", "expect": "unsupported", "retains": False,
     "request": "Please read the program-orbifold skill, call describe, then propose one slot with a short sketch of a simple orbifold, and report the typed outcome verbatim."},
    # Method development. The natural session is research evidence; the injected
    # session is an operator-labelled controlled failure injection that qualifies
    # the feedback and revision mechanism and is reported separately; the reuse
    # session runs over the natural session's kept run root as its method root.
    {"key": "method-development-natural", "program": "method-development", "expect": "method_verified", "retains": False,
     "keep_method_root": True, "slots": 6,
     "request": "Please read the program-method-development skill and call describe. Develop one new construction method: the complete pointed braided N/F/R presentation of a cyclic group Z_n equipped with a quadratic form, for n from 2 to 4, with the form parametrized by an integer k of your choice. Derive the associator and braiding yourself from the quadratic form. Propose the method with a complete statement, run it on n=2 and n=3, validate every written candidate, read feedback, revise if any diagnostic requires it, then call identify(validation_ordinal) for each complete positive proof and report which individual outputs have complete verification and terminal identity. Report every typed outcome verbatim, including any counterexample."},
    {"key": "method-development-injected", "program": "method-development", "expect": "method_revised_after_rejection", "retains": False,
     "labelled": "controlled_failure_injection", "slots": 6,
     "request": "This session is an operator-labelled controlled failure injection, not natural research evidence. Please read the program-method-development skill and call describe. Propose a method for the complete pointed braided N/F/R presentation of Z_2 with the quadratic form whose value at the generator is a primitive fourth root of unity, but deliberately set every associator coordinate to 1 in version 1 and state that as an explicit assumption. Run it on n=2, validate the candidate, then read feedback. When the verifier rejects it, use the reported first failing equation to revise the associator in a new version, run and validate again. After complete verification, call identify(validation_ordinal) for the repaired proof. Report every typed outcome verbatim."},
    {"key": "method-development-reuse", "program": "method-development", "expect": "method_reused", "retains": False,
     "needs_method_root": True, "slots": 4,
     "request": "Please read the program-method-development skill. This session has an authorized method root. Call list_methods, inspect the selected method and its previous experiments with read_method, then apply it to one input not among those experiments (for example n=4, or a different k), and validate the written candidate. After complete verification, call identify(validation_ordinal) for that proof. Do not propose a new method. Report every typed outcome verbatim, including a counterexample if the verifier rejects the reused output."},
]
for _entry in PLAN:
    _entry.setdefault("key", _entry["program"])


def sh(command, **kw):
    return subprocess.run(command, check=False, text=True, capture_output=True, **kw)


def repository_python(python, code, *arguments, **kw):
    """Keep repository dependencies in the explicitly selected interpreter."""
    return sh([python, "-B", "-c", code, *arguments],
              cwd=os.fspath(REPO), env={**os.environ, "PYTHONPATH": os.fspath(REPO / "prototype")}, **kw)


class Server:
    """One web-surface server in a named tmux session with compute and progress windows."""

    def __init__(self, program, port, run_root, log, model, route, effort, retained_roots, identity_budget, method_roots="", slots=None):
        self.program, self.port, self.run_root, self.log = program, port, Path(run_root), Path(log)
        self.session = E2E_TMUX_PREFIX + program + "-" + uuid.uuid4().hex[:12]
        self.started = False
        self.model, self.route, self.effort, self.retained_roots = model, route, effort, retained_roots
        self.identity_budget = identity_budget
        self.method_roots, self.slots = method_roots, slots
        self.url = None

    def start(self, timeout=240):
        self.log.parent.mkdir(parents=True, exist_ok=True)
        env_file = REPO / ".autotqft" / "env.local"
        extra = ""
        if self.retained_roots:
            extra += " --retained-roots '%s'" % self.retained_roots
        if self.identity_budget:
            extra += " --identity-budget %d" % self.identity_budget
        if self.method_roots:
            extra += " --method-roots '%s'" % self.method_roots
        if self.slots:
            extra += " --slots %d" % self.slots
        # A tmux server does not inherit the driver's environment, so the pinned
        # CLI path is passed explicitly from the operator's AUTOTQFT_DSH_BIN
        # (no fallback path is committed); everything else comes from env.local.
        dsh_bin = os.environ["AUTOTQFT_DSH_BIN"].replace("'", "'\\''")
        command = (
            "cd '%s' && source '%s' && export AUTOTQFT_DSH_BIN='%s' && cd '%s' && node packages/bundle/lib/launch.js --mode web --port %d --program %s"
            " --route %s --model %s --effort %s --run-root '%s'%s 2>&1 | tee '%s'; sleep 86400"
            % (REPO, env_file, dsh_bin, INTEGRATION, self.port, self.program,
               shlex.quote(self.route), shlex.quote(self.model), shlex.quote(self.effort), self.run_root, extra, self.log))
        result = sh(["tmux", "new-session", "-d", "-s", self.session, "-n", "compute", command])
        if result.returncode != 0:
            raise RuntimeError("tmux new-session failed: " + result.stderr.strip())
        self.started = True
        pattern = "AUTOTQFT_PROGRESS.\\{0,160\\}"
        progress = "until [ -f '%s/worker.log' ]; do sleep 1; done; tail -F '%s/worker.log' | grep --line-buffered -o '%s'" % (self.run_root, self.run_root, pattern)
        sh(["tmux", "new-window", "-t", self.session, "-n", "progress", progress])
        deadline = time.time() + timeout
        while time.time() < deadline:
            if self.log.is_file():
                text = self.log.read_text(encoding="utf-8", errors="replace")
                match = URL_LINE.search(text)
                if match:
                    self.url = match.group(1)
                    return self.url
                refusal = LAUNCHER_REFUSAL.search(text)
                if refusal:
                    raise RuntimeError("launcher refused: " + refusal.group(0).strip())
            time.sleep(1)
        raise RuntimeError("web surface did not print its URL within %d s" % timeout)

    def stop(self):
        """Kill the tmux session, then the worker's detached process group (the exact backend children live there)."""
        if not self.started:
            return
        sh(["tmux", "kill-session", "-t", self.session])
        marker = re.escape("autotqft.dshworker --run-root %s" % self.run_root) + r"($|[[:space:]])"
        found = sh(["pgrep", "-f", marker])
        for pid in found.stdout.split():
            pgid = sh(["ps", "-o", "pgid=", "-p", pid]).stdout.strip()
            if pgid.isdigit():
                sh(["kill", "-TERM", "--", "-" + pgid])
            sh(["kill", "-TERM", pid])
        time.sleep(1)
        for pid in sh(["pgrep", "-f", marker]).stdout.split():
            sh(["kill", "-KILL", pid])
        self.started = False


class Operator:
    """A human-like operator over the dsh web UI."""

    COMPOSER = re.compile(r"Describe what you want to build|Message or run a task")

    def __init__(self, url, shots, headed=False, slow_ms=0):
        from playwright.sync_api import sync_playwright
        self._pw = sync_playwright().start()
        self.browser = self._pw.chromium.launch(headless=not headed, slow_mo=slow_ms)
        self.context = self.browser.new_context(locale="en-US", viewport={"width": 1440, "height": 960})
        self.page = self.context.new_page()
        self.shots = Path(shots)
        self.shots.mkdir(parents=True, exist_ok=True)
        self.shot_count = 0
        self.url = url

    def shot(self, label):
        self.shot_count += 1
        path = self.shots / ("%02d-%s.png" % (self.shot_count, label))
        try:
            self.page.screenshot(path=os.fspath(path), full_page=False)
        except Exception:  # a screenshot never fails the test
            return None
        return path.name

    def open(self):
        self.page.goto(self.url, wait_until="domcontentloaded", timeout=60000)
        # The first visit shows an onboarding notice that keeps the app inert
        # until acknowledged; every program gets a fresh home, so wait for it.
        deadline = time.time() + 30
        while time.time() < deadline:
            cont = self.page.get_by_role("button", name="Continue")
            if cont.count() and cont.first.is_visible():
                cont.first.click()
                break
            if self.page.get_by_role("textbox", name=self.COMPOSER).count():
                break
            self.page.wait_for_timeout(500)
        self.page.get_by_role("textbox", name=self.COMPOSER).first.wait_for(state="visible", timeout=60000)
        self.shot("landing")

    def labels(self):
        body = self.page.inner_text("body")
        model = self.page.get_by_role("button", name=re.compile("Select model"))
        return {
            "workspace": "autoTQFT scratch" in body,
            "preset": "autoTQFT proposer" in body,
            "model_button": model.first.get_attribute("aria-label") if model.count() else None,
        }

    def ask(self, text):
        # The composer is a contenteditable div with role=textbox; the hidden
        # session-search input is also a textbox, so select by accessible name.
        box = self.page.get_by_role("textbox", name=self.COMPOSER).first
        box.wait_for(state="visible", timeout=60000)
        box.click()
        box.type(text, delay=8)
        self.shot("typed")
        self.page.get_by_role("button", name="Send message").first.click()
        self.page.wait_for_timeout(1000)
        self.shot("sent")

    def approve_if_asked(self):
        allow = self.page.get_by_role("button", name="Allow once")
        if allow.count() and allow.first.is_visible():
            self.shot("approval-requested")
            allow.first.click()
            self.page.wait_for_timeout(500)
            self.shot("approved")
            return True
        return False

    def generating(self):
        stop = self.page.get_by_role("button", name="Stop generating")
        return bool(stop.count() and stop.first.is_visible())

    def transcript(self):
        try:
            return self.page.inner_text("body")
        except Exception:
            return ""

    def close(self):
        try:
            self.shot("final")
            self.context.close()
            self.browser.close()
        finally:
            self._pw.stop()


def read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def summarize(ledger, expect, *, python):
    validations = ledger.get("validations", [])
    errors = ledger.get("errors", [])
    positive = [v for v in validations if v.get("outcome") == "verifier_positive_identity_terminal"]
    proved = [v for v in validations if v.get("verification_proved")]
    unsupported = [e for e in errors if e.get("class") == "unsupported"]
    state = {
        "candidates": len(ledger.get("candidates", [])),
        "validations": [(v.get("outcome"), v.get("stage"), bool(v.get("verification_proved"))) for v in validations],
        "positive": len(positive),
        "verifier_proved": len(proved),
        "unsupported": len(unsupported),
        "retained_root": positive[0].get("retained_root") if positive else None,
        "validation_ordinal": positive[0].get("ordinal") if positive else None,
        "identity_id": (positive[0].get("identity") or {}).get("id") if positive else None,
        "verifier_cpu_seconds": round(sum(v.get("verifier_cpu_seconds", 0) for v in validations), 3),
        "in_flight": any(v.get("seconds", 0) == 0 for v in validations),
    }
    method = ledger.get("method_development") or {}
    experiments = method.get("experiments", [])
    if expect.startswith("method_") or expect == "verifier_proved":
        by_candidate = {}
        for row in validations:
            by_candidate.setdefault(row.get("candidate_record_id"), []).append(row)
        outcomes = {}
        if by_candidate:
            # One batch through the shared classifier; the browser interpreter
            # neither imports repository packages nor owns another classifier.
            code = (
                "import json,sys\n"
                "from autotqft.search.programs.method_development import candidate_outcome\n"
                "print(json.dumps([candidate_outcome(rows) for rows in json.load(sys.stdin)]))\n")
            result = repository_python(python, code, input=json.dumps(list(by_candidate.values())))
            if result.returncode != 0:
                raise RuntimeError("repository interpreter could not classify recorded candidate outcomes")
            decisions = json.loads(result.stdout)
            outcomes = dict(zip(by_candidate, (row[0] for row in decisions)))
            state["complete_sources"] = [
                row.get("retained_root") or row["complete_verification_root"]
                for outcome, row in decisions
                if outcome in {"terminal_complete_verified_identity", "complete_verified_identity_unresolved"}
                and row.get("seconds", 0) > 0
                and (row.get("retained_root") or row.get("complete_verification_root"))]
        rejected_ids = {key for key, outcome in outcomes.items() if outcome == "mathematical_counterexample"}
        positive_ids = {key for key, outcome in outcomes.items() if outcome == "terminal_complete_verified_identity"}
    state["method"] = {
        "methods": [m.get("name") for m in method.get("methods", [])],
        "versions": len(method.get("versions", [])),
        "experiments": [(e.get("reference"), e.get("classification")) for e in experiments],
        "reuses": [(r.get("method_root"), r.get("name"), r.get("version")) for r in method.get("reuses", [])],
        "diagnoses": len(method.get("diagnoses", [])),
        "concluded": [(c.get("name"), c.get("outcome")) for c in method.get("conclusions", [])],
    }
    if expect == "verifier":
        state["satisfied"] = state["positive"] >= 1
    elif expect == "method_verified":
        # Judge the actual generated objects, never a certificate for the method.
        state["satisfied"] = any(e.get("reuse_of") is None and e.get("candidate_record_id") in positive_ids
                                 for e in experiments)
    elif expect == "method_revised_after_rejection":
        # One method lineage: a version's candidate was rejected by the verifier,
        # that exact experiment was diagnosed, a later version of the same method
        # (linked by predecessor records to the rejected version) reached a
        # terminal identity.
        own = [e for e in experiments if e.get("reuse_of") is None]
        rejected = [e for e in own if e.get("candidate_record_id") in rejected_ids]
        lineage = {e.get("name") for e in rejected}
        # Only a completed diagnosis with the verifier's first failing equation counts.
        diagnosed = {(d.get("name"), d.get("reference")) for d in method.get("diagnoses", [])
                     if d.get("status") == "diagnosed" and d.get("outcome") == "DISPROVED" and d.get("first_failure")}
        versions = {(v.get("name"), v.get("version")): v for v in method.get("versions", [])}

        def descends(name, version, ancestor):
            seen = set()
            while (name, version) in versions and version not in seen:
                seen.add(version)
                if version == ancestor:
                    return True
                version = versions[(name, version)].get("predecessor")
            return False

        rejected_versions = {e.get("version") for e in rejected}
        later = [e for e in own if e.get("candidate_record_id") in positive_ids and e.get("name") in lineage
                 and any(descends(e.get("name"), e.get("version"), r) for r in rejected_versions) and e.get("version") not in rejected_versions]
        state["method"]["lineage"] = sorted(lineage)
        state["satisfied"] = (len(lineage) == 1 and all((e.get("name"), e.get("reference")) in diagnosed for e in rejected)
                              and bool(later))
    elif expect == "method_reused":
        # Authorized source ran in confinement and every generated output
        # crossed independent validation. Prior success never admits an output.
        reused = [e for e in experiments if e.get("reuse_of") and e.get("classification") == "candidate_written"]
        reuses = method.get("reuses", [])
        own_methods = {m.get("name") for m in method.get("methods", [])}
        state["method"]["applied_inputs"] = sum(r.get("inputs", 0) for r in reuses)
        state["satisfied"] = (bool(reuses) and not own_methods and all(r.get("inputs", 0) >= 1 for r in reuses)
                              and bool(reused) and all(e.get("candidate_record_id") in rejected_ids | positive_ids for e in reused))
    elif expect == "verifier_proved":
        # The shared owner classifies complete validity independently of
        # identity. The actual bound evidence is reopened after the run ends.
        state["satisfied"] = bool(state.get("complete_sources"))
    else:
        state["satisfied"] = state["unsupported"] >= 1
    return state


def wait_outcome(operator, run_root, expect, timeout, idle_grace, on_progress, *, python):
    """Approve validations as asked; return once the ledger holds the expected outcome and the model stopped, or fail fast when the model stops without it."""
    deadline = time.time() + timeout
    approvals = 0
    last = ""
    last_change = time.time()
    while time.time() < deadline:
        if operator.approve_if_asked():
            approvals += 1
            last_change = time.time()
        state = summarize(read_json(Path(run_root) / "worker" / "ledger.json") or {}, expect, python=python)
        line = json.dumps(state)
        if line != last:
            on_progress(line)
            last = line
            last_change = time.time()
        generating = operator.generating()
        if state["satisfied"] and not generating:
            time.sleep(3)  # let the final assistant message render
            return state, approvals, "satisfied"
        if not generating and not state["in_flight"] and time.time() - last_change > idle_grace:
            return state, approvals, "model_idle_without_outcome"
        time.sleep(2)
    return summarize(read_json(Path(run_root) / "worker" / "ledger.json") or {}, expect, python=python), approvals, "timeout"


def reopen_retained(python, run_root, retained_root, *, validation=None):
    """Read the category; an explicit run validation can also supply identity."""
    code = (
        "import json,sys\nfrom autotqft.realization.category_input import export_category_input\n"
        "view=export_category_input(sys.argv[1])\n"
        "identity=view['retained_result'].get('body',{}).get('braided_category_identity')\n"
        "if len(sys.argv)>2:\n"
        " from autotqft.realization.category_handoff import inspect_category_run\n"
        " row=inspect_category_run(sys.argv[2])['validations'][int(sys.argv[3])-1]\n"
        " assert row['retained_result_reference']==view['retained_result_reference']\n"
        " identity=row.get('identity')\n"
        "print(json.dumps({'result_id':view['retained_result_reference']['artifact_id'],"
        "'identity_id':identity['id'] if identity else None,"
        "'completeness':view['presentation_summary']['completeness']}))\n")
    result = repository_python(python, code, os.fspath(Path(run_root) / retained_root),
                               *([os.fspath(run_root), str(validation)] if validation is not None else []))
    if result.returncode != 0:
        return {"reopened": False, "stderr_tail": result.stderr[-400:]}
    try:
        summary = json.loads(result.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return {"reopened": False, "stdout_tail": result.stdout[-400:]}
    return {"reopened": True, **summary}


def run_program(entry, index, args, report_root, retained_dirs, method_roots):
    program = entry["program"]
    started = time.time()
    run_root = report_root / "runs" / ("%02d-%s" % (index + 1, entry["key"]))
    log = run_root.with_suffix(".log")
    shots = report_root / "screenshots" / run_root.name
    result = {"key": entry["key"], "program": program, "expect": entry["expect"], "run_root": os.fspath(run_root), "screenshots": os.fspath(shots),
              "model": args.model, "route": args.route, "effort": args.effort, "status": "failed", "steps": [],
              **({"labelled": entry["labelled"]} if entry.get("labelled") else {})}
    retained = ":".join(retained_dirs) if entry.get("needs_retained") else ""
    if entry.get("needs_retained") and not retained_dirs:
        result["error"] = "this test needs retained parents; supply --retained-roots or run a producing program first"
        return result
    if entry.get("needs_method_root") and not method_roots:
        result["error"] = "no kept method root from an earlier method-development session"
        return result
    if run_root.exists() or run_root.is_symlink():
        result["error"] = "the program run root must be fresh"
        return result
    server = Server(program, args.port_base + index, run_root, log, args.model, args.route, args.effort, retained, entry.get("identity_budget"),
                    method_roots=":".join(method_roots) if entry.get("needs_method_root") else "", slots=entry.get("slots"))
    operator = None
    try:
        url = server.start()
        result["steps"].append("server up in tmux session %s" % server.session)
        operator = Operator(url, shots, headed=args.headed, slow_ms=args.slow_ms)
        operator.open()
        labels = operator.labels()
        result["ui"] = labels
        if not (labels["workspace"] and labels["preset"]):
            result["error"] = "workspace or preset not visible in the UI: %s" % labels
            return result
        result["steps"].append("ui shows scratch workspace, autotqft preset, model %s" % labels["model_button"])
        operator.ask(entry["request"])
        result["steps"].append("operator sent the request")
        state, approvals, why = wait_outcome(operator, run_root, entry["expect"], args.timeout, args.idle_grace,
                                            lambda line: print("  ", program, line, flush=True), python=args.python)
        result["approvals"] = approvals
        result["worker_state"] = state
        result["wait_end"] = why
        operator.shot("outcome")
        text = operator.transcript()
        result["operator_saw_outcome"] = any(word in text for word in OUTCOME_WORDS)
        if not state["satisfied"]:
            result["error"] = "expected outcome not reached (%s)" % why
            return result
        if not result["operator_saw_outcome"]:
            result["error"] = "the assistant transcript never showed the typed outcome to the operator"
            return result
        if entry["expect"] == "verifier":
            reopened = reopen_retained(args.python, run_root, state["retained_root"],
                                       validation=state.get("validation_ordinal"))
            result["reopen"] = reopened
            if not reopened.get("reopened") or not reopened.get("identity_id"):
                result["error"] = "retained root did not reopen as terminal: %s" % reopened
                return result
            result["steps"].append("retained root reopened by the evidence owner: %s" % reopened["result_id"])
            if entry.get("retains"):
                retained_dirs.append(os.fspath((run_root / state["retained_root"]).parent))
        if entry["expect"] == "verifier_proved":
            result["complete_evidence"] = [reopen_retained(args.python, run_root, reference)
                                          for reference in state["complete_sources"]]
            if not all(row.get("reopened") for row in result["complete_evidence"]):
                result["error"] = "complete verification evidence could not be reopened"
                return result
            result["steps"].append("complete category evidence reopened; recorded identity outcomes remain separate")
        if entry["expect"].startswith("method_"):
            # Every retained identity of the session is reopened by the evidence owner.
            positives = [v for v in (read_json(run_root / "worker" / "ledger.json") or {}).get("validations", [])
                         if v.get("outcome") == "verifier_positive_identity_terminal"]
            for validation in positives:
                reopened = reopen_retained(args.python, run_root, validation["retained_root"], validation=validation["ordinal"])
                if not reopened.get("reopened") or not reopened.get("identity_id"):
                    result["error"] = "retained root %s did not reopen as terminal: %s" % (validation["retained_root"], reopened)
                    return result
            result["steps"].append("%d retained roots reopened by the evidence owner" % len(positives))
            result["method"] = state["method"]
            if entry["expect"] == "method_reused":
                # Freshness is this research experiment's question, not an
                # execution permission or a method-certification gate.
                previous = set()
                for root in method_roots:
                    prior = (read_json(Path(root) / "worker" / "ledger.json") or {}).get("method_development") or {}
                    previous.update(json.dumps(e.get("input"), sort_keys=True) for e in prior.get("experiments", []))
                ledger = read_json(run_root / "worker" / "ledger.json") or {}
                reused_inputs = [json.dumps(e.get("input"), sort_keys=True) for e in (ledger.get("method_development") or {}).get("experiments", []) if e.get("reuse_of")]
                if not reused_inputs or any(item in previous for item in reused_inputs):
                    result["error"] = "experiment did not test new inputs against the recorded history"
                    return result
                result["steps"].append("%d reused inputs differ from %d previous inputs" % (len(reused_inputs), len(previous)))
        result["status"] = "passed"
        return result
    except Exception as exc:  # the report carries the failure; the loop continues with the next program
        result["error"] = "%s: %s" % (type(exc).__name__, str(exc)[:400])
        return result
    finally:
        result["seconds"] = round(time.time() - started, 1)
        if operator is not None:
            try:
                operator.close()
            except Exception:
                pass
        server.stop()
        result["steps"].append("browser closed, tmux session %s and worker process group stopped" % server.session)
        worker_ledger = read_json(run_root / "worker" / "ledger.json")
        if worker_ledger is not None:
            (report_root / "ledgers").mkdir(parents=True, exist_ok=True)
            (report_root / "ledgers" / (run_root.name + ".json")).write_text(json.dumps(worker_ledger, indent=1) + "\n", encoding="utf-8")
        if result["status"] == "passed" and entry.get("keep_method_root"):
            # The stopped original run remains readable until the whole chain
            # ends. No copied proof container or transferred method root.
            method_roots.append(os.fspath(run_root))
            result["steps"].append("method root available for reuse: %s" % run_root)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--programs", default=",".join(e["key"] for e in PLAN if not e.get("supplied_parent")), help="comma-separated plan keys in run order; gauging is opt-in and needs a supplied original parent")
    parser.add_argument("--retained-roots", default="", help="path-separated directories containing original retained roots, supplied read-only")
    parser.add_argument("--model", help="override the shared launcher model selection")
    parser.add_argument("--route", help="override the shared launcher provider route")
    parser.add_argument("--effort", help="override the shared launcher reasoning effort")
    parser.add_argument("--work-root", default=os.path.join(os.environ.get("AUTOTQFT_WORK", "/tmp"), "dsh-runs"))
    parser.add_argument("--report-root", default=None, help="fresh output for screenshots, ledgers and e2e-report.json (default: <work-root>/e2e-reports/<timestamp>-<unique suffix>)")
    parser.add_argument("--python", default=os.environ.get("AUTOTQFT_PYTHON", sys.executable), help="the repository interpreter used to classify outcomes and reopen retained roots")
    parser.add_argument("--port-base", type=int, default=3090)
    parser.add_argument("--timeout", type=int, default=1200, help="seconds to wait per program for the expected outcome")
    parser.add_argument("--idle-grace", type=int, default=90, help="seconds of model idleness without the outcome before failing fast")
    parser.add_argument("--headed", action="store_true", help="show the browser")
    parser.add_argument("--slow-ms", type=int, default=0, help="Playwright slow-motion delay for a watchable run")
    parser.add_argument("--keep", action="store_true", help="also keep this report's runs and server logs after all consumers finish")
    args = parser.parse_args(argv)
    if not os.environ.get("AUTOTQFT_PYTHON") or not os.environ.get("AUTOTQFT_WORK"):
        parser.error("source .autotqft/env.local first (AUTOTQFT_PYTHON and AUTOTQFT_WORK are required)")
    if not os.environ.get("AUTOTQFT_DSH_BIN"):
        parser.error("AUTOTQFT_DSH_BIN must name the pinned dsh CLI")
    try:
        selected_model = resolve_model_options(args.model, args.route, args.effort)
    except (OSError, subprocess.CalledProcessError, ValueError):
        parser.error("cannot resolve model options; build integrations/dsh and check the selected options")
    args.model, args.route, args.effort = (selected_model[k] for k in ("model", "route", "effort"))
    if not args.model or not args.route:
        parser.error("selected model and route must be nonempty")
    if shutil.which("tmux") is None:
        parser.error("tmux is required")
    selected = [name.strip() for name in args.programs.split(",") if name.strip()]
    plan = {e["key"]: e for e in PLAN}
    unknown = [n for n in selected if n not in plan]
    if unknown:
        parser.error("unknown programs: %s" % unknown)
    report_root = Path(args.report_root or os.path.join(args.work_root, "e2e-reports",
        time.strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:12])).resolve()
    retained_dirs = [os.fspath(Path(p).resolve()) for p in args.retained_roots.split(os.pathsep) if p]
    if any(report_root == Path(p) or report_root.is_relative_to(p) or Path(p).is_relative_to(report_root)
           for p in retained_dirs):
        parser.error("report output must be separate from supplied retained inputs")
    try:
        report_root.mkdir(parents=True)
    except FileExistsError:
        parser.error("report output must be fresh; keep prior reports as read-only inputs")
    runs = report_root / "runs"
    runs.mkdir()
    method_roots = []
    results = []
    print("e2e report root:", report_root, flush=True)
    try:
        for index, name in enumerate(selected):
            print("== program", name, flush=True)
            result = run_program(plan[name], index, args, report_root, retained_dirs, method_roots)
            results.append(result)
            print("   ", result["status"], result.get("error", ""), "%.0fs" % result.get("seconds", 0), flush=True)
            (report_root / "e2e-report.json").write_text(json.dumps({"model": args.model, "route": args.route, "effort": args.effort, "results": results}, indent=1) + "\n", encoding="utf-8")
    finally:
        if not args.keep:
            # This directory was created exclusively by this invocation, outside
            # every supplied input. Stop writers before deleting it; reports stay.
            shutil.rmtree(runs)
    failed = [r["program"] for r in results if r["status"] != "passed"]
    print("e2e:", "PASS" if not failed else "FAIL %s" % failed, "report:", report_root / "e2e-report.json")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
