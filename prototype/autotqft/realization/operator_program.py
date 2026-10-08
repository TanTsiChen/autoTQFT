"""Operations helper over existing run roots: inventory, fixed transitions, approved dispatch.

This role reads run roots and prepared tasks in the current formats, prepares
the next role's input through the existing prepared-task writers, and starts a
role session in a fresh tmux session after the host's approval panel allows it.
It has no scientific authority: it selects nothing scientifically, writes no
free text into a blind role, and records only operational facts. Selection is
the human's Allow; the model fills parameters from fixed catalogues.
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from autotqft.lattice import materials
import shlex
import shutil
import subprocess
import time

import jsonschema

from autotqft.evidence import category as CATEGORY
from autotqft.realization.lattice_task import (
    REFERENCES, RESEARCH_PREFERENCES, artifact_name, binding, json_text, prepare_lattice_task, read_task)
from autotqft.search.programs import AUTHORITY

_REPO = Path(__file__).resolve().parents[3]
INTEGRATION = _REPO / "integrations" / "dsh"
LAUNCHER = INTEGRATION / "packages" / "bundle" / "lib" / "launch.js"
ENV_LOCAL = _REPO / ".autotqft" / "env.local"

TEXT = {"type": "string", "minLength": 1, "pattern": r"\S"}
NAME = {"type": "string", "minLength": 1, "maxLength": 120, "pattern": r"^[A-Za-z0-9][A-Za-z0-9._-]*$"}
REVISION = {"type": "string", "pattern": r"^r[0-9]{4}$"}

ROLE_FLAGS = {"lattice-proposal": "--lattice-task", "proposal-check": "--check-task",
              "numerical-study": "--numerical-task", "target-comparison": "--comparison-task"}
TASK_ROLES = {"lattice-proposal": "lattice_proposer", "proposal-check": "proposal_check",
              "target-comparison": "target_comparison"}
# Fixed task sentences. Neither the model nor the human types text for a blind role.
CATEGORY_TASK = ("Read the program skill, then propose candidates within the run's proposal budget "
                 "and validate each candidate within the run's validation budget. Report every typed outcome verbatim.")
LATTICE_TASK = ("Read the prepared research task and original feedback. Research the selected "
                "question and deliver the next action using decide.")
DEFAULT_BRIEFS = {"first-open-lattice-proposal-task.md": _REPO / "docs/design/examples/first-open-lattice-proposal-task.md"}

TRANSITIONS = {
    "category_search": {"program": "<category program>", "requires": ["program"],
                        "optional": ["slots"], "from": ["nothing"],
                        "meaning": "An accounted category proposal/validation run with the fixed task sentence."},
    "lattice_task": {"program": "lattice-proposal", "requires": ["category_root", "brief"],
                     "optional": ["interpretation", "interpretation_profile", "interpretation_witness", "interpretation_seconds", "preference"],
                     "from": ["retained_category"],
                     "meaning": "Prepare a lattice-proposer input from one retained complete category and a catalogued brief."},
    "proposal_check": {"program": "proposal-check", "requires": ["proposal_run", "revision"], "optional": [],
                       "from": ["lattice run"],
                       "meaning": "Prepare an independent check task for one frozen model/source revision."},
    "check_feedback": {"program": "lattice-proposal", "requires": ["proposal_run", "revision", "category_root", "checks"],
                       "optional": [], "from": ["lattice run", "check run(s)"],
                       "meaning": "Return independent check reports to a fresh lattice proposer."},
    "numerical_initial": {"program": "numerical-study", "requires": ["proposal_run", "revision", "category_root", "checks", "policy"],
                          "optional": [], "from": ["lattice run", "check run(s)"],
                          "meaning": "Prepare a blind numerical study of one checked candidate under a catalogued numerical policy."},
    "comparison": {"program": "target-comparison", "requires": ["proposal_run", "revision", "category_root", "numerical_run"],
                   "optional": ["checks"], "from": ["numerical run"],
                   "meaning": "Join the frozen numerical study to its proposal for a separate target-aware assessment."},
    "feedback": {"program": "lattice-proposal", "requires": ["comparison_run"], "optional": [],
                 "from": ["comparison run"],
                 "meaning": "Return the frozen numerical analysis and comparison to a fresh lattice proposer."},
    "followup": {"program": "numerical-study",
                 "requires": ["proposal_run", "revision", "category_root", "checks", "numerical_run", "comparison_run", "feedback_run", "policy"],
                 "optional": [], "from": ["feedback run"],
                 "meaning": "Route a recorded study decision to the next blind numerical study."},
}


def _load(path):
    return json.loads(Path(path).read_bytes())


def _catalogue(directory, suffix, defaults=None):
    entries = dict(defaults or {})
    if directory:
        base = Path(directory)
        if base.is_dir():
            for child in sorted(base.iterdir()):
                if child.is_file() and not child.is_symlink() and child.suffix == suffix:
                    entries.setdefault(child.name, child)
    return entries


def _ledger(root):
    path = root / "worker" / "ledger.json"
    return _load(path) if path.is_file() else None


def _sha(raw):
    return binding(raw)["sha256"]


def _read_bytes(path):
    path = Path(path)
    if path.is_symlink():
        return None
    if not materials.exists(path.parent, path.name):
        return None
    return materials.read(path.parent, path.name)


def _role_summary(root, program, ledger, manifest_body):
    """Operational stage facts for one run root, from its own recorded bytes only."""
    summary = {"program": program}
    bindings = {}
    if ledger is None:
        summary["ledger"] = "absent"
        return summary, bindings
    if "lattice_proposal" in ledger:
        entry = ledger["lattice_proposal"]
        summary["revisions"] = [{"revision": r.get("revision"), "status": r.get("status")} for r in entry.get("revisions", [])]
        responses = entry.get("responses", [])
        summary["responses"] = len(responses)
        if entry.get('decision'):
            summary['decision'] = entry['decision']
        if responses:
            last = responses[-1]
            summary["last_response"] = {k: last.get(k) for k in ("revision", "decision", "stop_kind") if k in last}
        category = _read_bytes(root / "lattice" / "inputs" / "category.json")
        if category is not None:
            bindings["category_sha256"] = _sha(category)
        predecessor = _read_bytes(root / "lattice" / "inputs" / "predecessor.json")
        if predecessor is not None:
            parent = json.loads(predecessor)
            bindings["predecessor_origin"] = parent.get("origin")
            summary["feedback_run"] = True
    if "proposal_check" in ledger:
        entry = ledger["proposal_check"]
        summary["report"] = entry.get("report") is not None
        subject = _read_bytes(root / "checks" / "inputs" / "subject.json")
        if subject is not None:
            index = json.loads(subject)
            for key in ("model_binding", "principle_binding"):
                if key in index:
                    bindings[key.replace("_binding", "_sha256")] = index[key]["sha256"]
        report = _read_bytes(root / "checks" / "report.json")
        if report is not None:
            rows = json.loads(report).get("checks", [])
            counts = {}
            for row in rows:
                counts[row.get("status")] = counts.get(row.get("status"), 0) + 1
            summary["check_statuses"] = counts
    if "numerical_study" in ledger:
        entry = ledger["numerical_study"]
        summary["plans"] = len(entry.get("plans", []))
        summary["runs"] = [{"plan": r.get("plan"), "status": r.get("status")} for r in entry.get("runs", [])]
        summary["analysis"] = entry.get("analysis") is not None
        jobs = entry.get("jobs")
        if isinstance(jobs, dict):
            summary["jobs"] = {key: value.get("state") if isinstance(value, dict) else None for key, value in jobs.items()}
        model_binding = entry.get("input_bindings", {}).get("model.json")
        if isinstance(model_binding, dict):
            bindings["model_sha256"] = model_binding.get("sha256")
    if "target_comparison" in ledger:
        entry = ledger["target_comparison"]
        summary["assessment"] = entry.get("assessment") is not None
        handoff = _read_bytes(root / "comparison" / "inputs" / "handoff.json")
        if handoff is not None:
            index = json.loads(handoff)
            bindings["category_sha256"] = index.get("category_binding", {}).get("sha256")
            bindings["model_sha256"] = index.get("model_binding", {}).get("sha256")
    if not any(key in ledger for key in ("lattice_proposal", "proposal_check", "numerical_study", "target_comparison")):
        summary["candidates"] = len(ledger.get("candidates", []))
        summary["validations"] = [{k: row.get(k) for k in ("ordinal", "outcome", "retained_root", "identity") if k in row}
                                  for row in ledger.get("validations", [])]
    if manifest_body is not None:
        summary["policy_denials"] = manifest_body.get("session", {}).get("policy_denials")
    return summary, bindings


def _classify(path):
    """One inventory row; only the current formats are read, everything else is unreadable."""
    root = Path(path)
    row = {"path": os.fspath(root), "name": root.name}
    try:
        if (root / "launch.json").is_file():
            launch = _load(root / "launch.json")
            manifest_path = root / "autotqft-dsh-run.json"
            body = None
            if manifest_path.is_file():
                document = _load(manifest_path)
                if document.get("schema") != "autotqft-dsh-run@v1":
                    return {**row, "kind": "unreadable", "readable": False, "reason": "run manifest is not autotqft-dsh-run@v1"}
                body = document["body"]
            ledger = _ledger(root)
            program = launch.get("program")
            summary, bindings = _role_summary(root, program, ledger, body)
            return {**row, "kind": "dsh_run", "readable": True, "reason": None,
                    "program": program, "mode": launch.get("mode"), "profile": launch.get("profile"),
                    "route": launch.get("route"), "model": launch.get("model"),
                    "started_utc": launch.get("started_utc"), "tmux_session": launch.get("tmux_session"),
                    "manifest": body is not None,
                    "terminal": None if body is None else body["terminal"]["state"],
                    "run_kind": None if body is None else body.get("run_kind"),
                    "stage": summary, "bindings": bindings,
                    "thread": bindings.get("category_sha256")}
        if (root / "inputs.json").is_file():
            role = _load(root / "inputs.json").get("role")
            manifest, files, raw = read_task(root, role=role)
            bindings = {"task_sha256": _sha(raw)}
            if "category.json" in files:
                bindings["category_sha256"] = _sha(files["category.json"])
            if "subject.json" in files:
                index = json.loads(files["subject.json"])
                for key in ("model_binding", "principle_binding"):
                    if key in index:
                        bindings[key.replace("_binding", "_sha256")] = index[key]["sha256"]
            return {**row, "kind": "prepared_task", "readable": True, "reason": None, "role": role,
                    "files": [e["name"] for e in manifest["files"]], "bindings": bindings,
                    "thread": bindings.get("category_sha256")}
        if (root / "model.json").is_file() and (root / "policy.json").is_file():
            from autotqft.realization.numerical_program import task_inputs
            files = task_inputs(root)
            bindings = {"model_sha256": _sha(files["model.json"]), "policy_sha256": _sha(files["policy.json"])}
            return {**row, "kind": "numerical_task", "readable": True, "reason": None,
                    "files": sorted(files), "bindings": bindings, "thread": None}
        if CATEGORY.marker(root) is not None:
            from autotqft.realization.category_input import export_category_input
            # The public export already checks the complete recorded proof and
            # identity joins. Derive this row from that same checked result.
            category = export_category_input(root)
            result = category["retained_result"]
            sha = _sha(json_text(category).encode("utf-8"))
            identity = result.get("body", {}).get("braided_category_identity")
            return {**row, "kind": "retained_category", "readable": True, "reason": None,
                    "disposition": ("TERMINAL_COMPLETE_VERIFIED_IDENTITY" if identity else "COMPLETE_VERIFIED_IDENTITY_UNRESOLVED"),
                    "result_id": category["retained_result_reference"]["artifact_id"],
                    "identity": {k: identity.get(k) for k in ("id", "domain")} if identity else None,
                    "bindings": {"category_sha256": sha}, "thread": sha}
        if root.is_file() and root.suffix == ".json":
            document = _load(root)
            if isinstance(document, dict) and {"pool", "session_id", "input_bindings", "jobs"} <= set(document):
                return {**row, "kind": "execution_receipt", "readable": True, "reason": None,
                        "jobs": sorted(document["jobs"]), "bindings": {"model_sha256": document["input_bindings"].get("model.json", {}).get("sha256")},
                        "thread": None}
        return {**row, "kind": "unreadable", "readable": False, "reason": "no current-format marker file"}
    except Exception as exc:  # A damaged or foreign directory is listed, never interpreted.
        return {**row, "kind": "unreadable", "readable": False, "reason": type(exc).__name__ + ": " + str(exc)[:160]}


def scan(roots):
    """Rows for every immediate child of every root, sorted by start time then name."""
    rows = []
    seen = set()
    for base in roots:
        base = Path(base)
        if not base.is_dir():
            continue
        for child in sorted(base.iterdir()):
            resolved = child.resolve()
            if resolved in seen or child.is_symlink():
                continue
            seen.add(resolved)
            if child.is_dir() or child.suffix == ".json":
                rows.append(_classify(child))
    rows.sort(key=lambda r: (r.get("started_utc") or "", r["path"]))
    return rows


def transitions_for(row):
    """Applicable transitions and the inputs each still needs; the writers decide validity."""
    kind = row.get("kind")
    options = [{"transition": "category_search", "missing": ["program"]}]
    if kind == "retained_category":
        options.append({"transition": "lattice_task", "missing": ["brief"], "given": {"category_root": row["path"]}})
    if kind == "dsh_run":
        stage = row.get("stage", {})
        if stage.get("revisions"):
            given = {"proposal_run": row["path"]}
            options.append({"transition": "proposal_check", "missing": ["revision"], "given": given})
            options.append({"transition": "check_feedback", "missing": ["revision", "category_root", "checks"], "given": given})
            options.append({"transition": "numerical_initial", "missing": ["revision", "category_root", "checks", "policy"], "given": given})
            options.append({"transition": "comparison", "missing": ["revision", "category_root", "numerical_run"], "given": given})
        if stage.get("analysis"):
            options.append({"transition": "comparison", "missing": ["proposal_run", "revision", "category_root"], "given": {"numerical_run": row["path"]}})
        if stage.get("assessment"):
            options.append({"transition": "feedback", "missing": [], "given": {"comparison_run": row["path"]}})
        if stage.get("feedback_run") and stage.get("responses"):
            options.append({"transition": "followup",
                            "missing": ["proposal_run", "revision", "category_root", "checks", "numerical_run", "comparison_run", "policy"],
                            "given": {"feedback_run": row["path"]}})
        if stage.get("validations"):
            retained = [v["retained_root"] for v in stage["validations"] if v.get("retained_root")]
            for relative in retained:
                options.append({"transition": "lattice_task", "missing": ["brief"],
                                "given": {"category_root": os.fspath(Path(row["path"]) / relative)}})
    return options


class Session:
    """One operator session: private records under <run root>/operator, roots read-only."""

    def __init__(self, run_root, roots, *, briefs=None, policies=None, spawn=None, settings=None, environ=None):
        if not run_root:
            raise ValueError("A fresh operator run root is required.")
        env = os.environ if environ is None else environ
        self.root = Path(run_root) / "operator"
        self.root.mkdir(parents=True, exist_ok=False)
        for name in ("tasks", "runs", "dispatches"):
            (self.root / name).mkdir()
        self.scan_roots = [Path(r).absolute() for r in roots if r]
        self.briefs = _catalogue(briefs, ".md", DEFAULT_BRIEFS)
        self.policies = _catalogue(policies, ".json")
        self.settings = settings if settings is not None else {
            "route": env.get("AUTOTQFT_DSH_ROUTE", ""), "model": env.get("AUTOTQFT_DSH_MODEL", ""),
            "effort": env.get("AUTOTQFT_DSH_EFFORT", ""), "dsh_bin": env.get("AUTOTQFT_DSH_BIN", ""),
            "dsh_patch": env.get("AUTOTQFT_DSH_PATCH", ""),
            "identity_budget": env.get("AUTOTQFT_IDENTITY_WALL_SECONDS", ""),
            "pool": env.get("AUTOTQFT_NUMERICAL_POOL", ""),
            "threads": env.get("AUTOTQFT_JOB_THREADS", ""), "memory_bytes": env.get("AUTOTQFT_JOB_MEMORY_BYTES", ""),
            "review_after_seconds": env.get("AUTOTQFT_JOB_REVIEW_SECONDS", "")}
        self.spawn = spawn or tmux_spawn
        self.ledger = {"roots": [os.fspath(r) for r in self.scan_roots], "prepared": [], "dispatches": []}

    # --- confinement -----------------------------------------------------------------
    def roots(self):
        return [*self.scan_roots, self.root / "tasks", self.root / "runs"]

    def confine(self, value, *, label="path"):
        """A model-supplied path must lie under a scanned root or this session's own records."""
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Select an inventory " + label + ".")
        path = Path(value)
        if not path.is_absolute():
            raise ValueError("Inventory paths are absolute, as listed.")
        resolved = path.resolve()
        for base in self.roots():
            try:
                base_resolved = base.resolve()
            except OSError:
                continue
            if resolved != base_resolved and resolved.is_relative_to(base_resolved):
                return resolved
        raise ValueError("The " + label + " is outside this session's inventory roots.")

    def store(self, relative, document):
        path = self.root / relative
        if path.is_symlink() or path.parent.is_symlink():
            raise ValueError("Operator records must be private regular files.")
        with path.open("xb") as stream:
            stream.write(json_text(document).encode("utf-8"))
        return {"resource": "operator/" + relative, **binding(json_text(document).encode("utf-8"))}

    # --- reading -----------------------------------------------------------------------
    def rows(self):
        return scan(self.roots())

    def row(self, value):
        path = self.confine(value)
        return _classify(path)

    # --- preparing ---------------------------------------------------------------------
    def prepare(self, params):
        name = params["transition"]
        spec = TRANSITIONS[name]
        missing = [key for key in spec["requires"] if key not in params]
        if missing:
            raise ValueError("Transition " + name + " needs " + ", ".join(spec["requires"]) +
                             (" (optional " + ", ".join(spec["optional"]) + ")" if spec["optional"] else "") +
                             "; missing " + json.dumps(missing) + ".")
        # A model often fills every advertised field. Inputs the transition does not
        # use are recorded and ignored; they never reach a writer.
        ignored = sorted(key for key in params if key not in {"transition", *spec["requires"], *spec["optional"]})
        params = {key: value for key, value in params.items() if key not in ignored}
        ordinal = len(self.ledger["prepared"]) + 1
        record = {"ordinal": ordinal, "transition": name, "program": spec["program"], "inputs": {}, "task": None,
                  "ignored_inputs": ignored,
                  "execution_receipt": None, "prepared_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        if name == "category_search":
            from autotqft.search.programs import registry
            programs = {k: v for k, v in registry().items() if v.manifest["constructor_state"] == "exists"}
            program = params["program"]
            if program not in programs:
                raise ValueError("Select a constructor-backed category program: " + ", ".join(sorted(programs)) + ".")
            record.update(program=program, inputs={"program": program, "slots": params.get("slots", 4)})
        else:
            task = self.root / "tasks" / ("%04d-%s" % (ordinal, name))
            record["task"] = os.fspath(task)
            self._prepare_role_task(name, params, task, record)
        self.ledger["prepared"].append(record)
        self.store("tasks/%04d-%s.json" % (ordinal, name), record)
        return record

    def _proposal(self, params):
        proposal_run = self.confine(params["proposal_run"], label="proposal_run")
        revision = params["revision"]
        directory = proposal_run / "lattice" / "revisions" / revision
        if not directory.is_dir():
            raise ValueError("The proposal run has no frozen revision " + revision + ".")
        return proposal_run, revision

    def _checks(self, values):
        reports = []
        for value in values:
            run = self.confine(value, label="check run")
            report = run / "checks" / "report.json"
            if not materials.exists(report.parent, report.name):
                raise ValueError("A check run has no frozen report: " + os.fspath(run))
            reports.append(report)
        return reports

    def _policy(self, name):
        if name not in self.policies:
            raise ValueError("Select a catalogued numerical policy: " + ", ".join(sorted(self.policies)) + ".")
        from autotqft.realization.numerical_program import validate_policy
        policy = _load(self.policies[name])
        validate_policy(policy)
        return policy

    def _prepare_role_task(self, name, params, task, record):
        from autotqft.realization import proposal_check_program, study_handoff
        inputs = record["inputs"]
        if name == "lattice_task":
            category_root = self.confine(params["category_root"], label="category_root")
            brief = params["brief"]
            if brief not in self.briefs:
                raise ValueError("Select a catalogued brief: " + ", ".join(sorted(self.briefs)) + ".")
            inputs.update(category_root=os.fspath(category_root), brief=brief)
            options = {key: params[key] for key in TRANSITIONS[name]['optional'] if key in params}
            for key in ('interpretation', 'interpretation_witness'):
                if key in options:
                    options[key] = os.fspath(self.confine(options[key], label=key))
            prepare_lattice_task(task, category_root=category_root, brief=self.briefs[brief],
                                 allow_uninterpreted=True, **options)
            inputs.update(options)
            return
        if name == "proposal_check":
            proposal_run, revision = self._proposal(params)
            from autotqft.realization.research_loop import CHECK_BRIEF
            files = {key: materials.select(proposal_run / "lattice" / "revisions" / revision, key)
                     for key in ("model.json", "source.md")}
            inputs.update(proposal_run=os.fspath(proposal_run), revision=revision)
            proposal_check_program.prepare_check_task(task, brief=CHECK_BRIEF,
                subjects={"model_binding": ("model.json", files["model.json"]), "source_binding": ("source.md", files["source.md"])},
                references=[(ref, (_REPO / path).read_bytes()) for ref, path in REFERENCES.items()])
            return
        if name == "check_feedback":
            proposal_run, revision = self._proposal(params)
            category_root = self.confine(params["category_root"], label="category_root")
            checks = self._checks(params["checks"])
            inputs.update(proposal_run=os.fspath(proposal_run), revision=revision, category_root=os.fspath(category_root),
                          checks=[os.fspath(c) for c in checks])
            study_handoff.prepare_check_feedback_task(task, proposal_run=proposal_run, revision=revision,
                                                      category_root=category_root, checks=checks)
            return
        if name == "comparison":
            proposal_run, revision = self._proposal(params)
            category_root = self.confine(params["category_root"], label="category_root")
            numerical_run = self.confine(params["numerical_run"], label="numerical_run")
            checks = self._checks(params.get("checks", []))
            inputs.update(proposal_run=os.fspath(proposal_run), revision=revision, category_root=os.fspath(category_root),
                          numerical_run=os.fspath(numerical_run), checks=[os.fspath(c) for c in checks])
            study_handoff.prepare_comparison_task(task, proposal_run=proposal_run, revision=revision,
                                                  category_root=category_root, numerical_run=numerical_run, reviews=checks)
            return
        if name == "feedback":
            comparison_run = self.confine(params["comparison_run"], label="comparison_run")
            inputs.update(comparison_run=os.fspath(comparison_run))
            study_handoff.prepare_feedback_task(task, comparison_run=comparison_run)
            return
        if name in {"numerical_initial", "followup"}:
            proposal_run, revision = self._proposal(params)
            category_root = self.confine(params["category_root"], label="category_root")
            checks = self._checks(params["checks"])
            policy = self._policy(params["policy"])
            inputs.update(proposal_run=os.fspath(proposal_run), revision=revision, category_root=os.fspath(category_root),
                          checks=[os.fspath(c) for c in checks], policy=params["policy"])
            if name == "numerical_initial":
                route = study_handoff.prepare_initial_task(task, policy=policy, proposal_run=proposal_run, revision=revision,
                                                           checks=checks, category_root=category_root)
            else:
                sources = {key: self.confine(params[key], label=key) for key in ("numerical_run", "comparison_run", "feedback_run")}
                inputs.update({key: os.fspath(value) for key, value in sources.items()})
                route = study_handoff.prepare_followup_task(task, policy=policy, proposal_run=proposal_run, revision=revision,
                                                            checks=checks, category_root=category_root, **sources)
            record["route_status"] = route["status"]
            if not route["task_created"]:
                raise ValueError("No numerical task was created: " + route["status"] + ".")
            if self.settings["pool"]:
                from autotqft.realization.numerical_jobs import prepare
                receipt = self.root / "tasks" / ("%04d-%s-execution.json" % (record["ordinal"], name))
                allocation = {key: int(self.settings[key]) for key in ("threads", "memory_bytes", "review_after_seconds") if self.settings[key]}
                prepare(task, self.settings["pool"], receipt, **allocation)
                record["execution_receipt"] = os.fspath(receipt)
            return
        raise ValueError("Unknown transition.")

    # --- dispatching -------------------------------------------------------------------
    def command(self, record):
        """The exact launcher argv for one prepared record; every value is code-assembled."""
        settings = self.settings
        if not (settings["route"] and settings["model"]):
            raise ValueError("Dispatch needs the operator's own route and model settings.")
        ordinal = len(self.ledger["dispatches"]) + 1
        program = record["program"]
        run = self.root / "runs" / ("%04d-%s" % (ordinal, program))
        argv = ["node", os.fspath(LAUNCHER), "--mode", "run", "--program", program]
        environment = {}
        if record["transition"] == "category_search":
            argv += ["--slots", str(record["inputs"]["slots"])]
            if settings["identity_budget"]:
                argv += ["--identity-budget", str(settings["identity_budget"])]
            task_text = CATEGORY_TASK
        else:
            argv += [ROLE_FLAGS[program], record["task"]]
            task_text = LATTICE_TASK if program == "lattice-proposal" else None
            if record.get("execution_receipt"):
                environment["AUTOTQFT_NUMERICAL_EXECUTION"] = record["execution_receipt"]
        # The effort is passed even when empty: the launcher would otherwise apply its
        # own default, and a dispatched role must use exactly this launch's selection.
        argv += ["--run-root", os.fspath(run), "--route", settings["route"], "--model", settings["model"],
                 "--effort", settings["effort"]]
        if settings.get("dsh_patch"):
            argv += ["--dsh-patch", settings["dsh_patch"]]
        if task_text is not None:
            argv.append(task_text)
        return {"ordinal": ordinal, "program": program, "run_root": os.fspath(run), "argv": argv, "environment": environment,
                "session": "autotqft-%s-%s-%04d" % (program, time.strftime("%Y%m%d-%H%M%S", time.gmtime()), ordinal)}

    def dispatch(self, params):
        prepared = [r for r in self.ledger["prepared"] if r["ordinal"] == params["prepared"]]
        if not prepared:
            raise ValueError("Prepare a transition first; unknown prepared ordinal.")
        record = prepared[0]
        if any(d["prepared"] == record["ordinal"] for d in self.ledger["dispatches"]):
            raise ValueError("This prepared task was already dispatched; prepare a fresh one for another run.")
        plan = self.command(record)
        if Path(plan["run_root"]).exists():
            raise ValueError("The dispatch run root must be fresh.")
        if self.settings["dsh_bin"] and not Path(self.settings["dsh_bin"]).is_file():
            raise ValueError("The pinned dsh executable named by AUTOTQFT_DSH_BIN is missing.")
        observation = self.spawn(plan)
        dispatch = {**plan, "prepared": record["ordinal"], "transition": record["transition"],
                    "dispatched_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "spawn": observation,
                    "authority": "operational dispatch record; approval and outcomes live in the host session log and the run root"}
        self.ledger["dispatches"].append(dispatch)
        self.store("dispatches/%04d.json" % plan["ordinal"], dispatch)
        return dispatch

    def status(self, ordinal):
        matches = [d for d in self.ledger["dispatches"] if d["ordinal"] == ordinal]
        if not matches:
            raise ValueError("Unknown dispatch ordinal.")
        dispatch = matches[0]
        run = Path(dispatch["run_root"])
        tmux = shutil.which("tmux")
        alive = None
        if tmux is not None:
            probe = subprocess.run([tmux, "has-session", "-t", "=" + dispatch["session"]], stdin=subprocess.DEVNULL,
                                   capture_output=True, timeout=5, check=False)
            alive = probe.returncode == 0
        manifest = run / "autotqft-dsh-run.json"
        terminal = None
        if manifest.is_file():
            terminal = _load(manifest)["body"]["terminal"]["state"]
        log = run / "worker.log"
        tail = ""
        if log.is_file():
            raw = log.read_bytes()
            tail = raw[-2000:].decode("utf-8", errors="replace")
        return {"dispatch": dispatch["ordinal"], "session": dispatch["session"], "tmux_alive": alive,
                "run_root": os.fspath(run), "launch_recorded": (run / "launch.json").is_file(),
                "manifest": manifest.is_file(), "terminal": terminal, "worker_log_tail": tail,
                "row": _classify(run) if run.exists() else None}


def tmux_spawn(plan):
    """Start the launcher in a detached tmux session with compute and progress windows.

    The shell command sources the machine-local environment file inside tmux, so
    provider credentials never pass through this worker or the model. Every
    argument comes from the plan the session assembled.
    """
    tmux = shutil.which("tmux")
    if tmux is None:
        raise ValueError("tmux is unavailable; dispatch needs the durable session backend.")
    if not ENV_LOCAL.is_file():
        raise ValueError("The machine-local environment file .autotqft/env.local is missing.")
    if not LAUNCHER.is_file():
        raise ValueError("The compiled launcher is missing; build integrations/dsh first.")
    run = Path(plan["run_root"])
    run.parent.mkdir(parents=True, exist_ok=True)
    log = run.parent / (run.name + ".log")
    exports = " ".join("export %s=%s;" % (key, shlex.quote(value)) for key, value in sorted(plan["environment"].items()))
    # env.local must be sourced from the checkout root (its paths are relative to it).
    # The window stays open after the role exits so the pane can be inspected; the
    # session is closed by hand with `tmux kill-session`.
    script = ("cd %s && source %s && cd %s && %s %s 2>&1 | tee %s; "
              "echo \"autotqft dispatch %s finished; this tmux session stays for inspection\"; sleep 86400" % (
        shlex.quote(os.fspath(_REPO)), shlex.quote(os.fspath(ENV_LOCAL)), shlex.quote(os.fspath(INTEGRATION)), exports,
        " ".join(shlex.quote(a) for a in plan["argv"]), shlex.quote(os.fspath(log)), plan["session"])).strip()
    started = subprocess.run([tmux, "new-session", "-d", "-s", plan["session"], "-n", "compute", "-c", os.fspath(run.parent),
                              "/bin/bash", "-c", script], stdin=subprocess.DEVNULL, capture_output=True, timeout=10, check=False)
    if started.returncode != 0:
        raise ValueError("tmux refused the session: " + started.stderr.decode("utf-8", errors="replace")[:200])
    progress = subprocess.run([tmux, "new-window", "-d", "-t", "=" + plan["session"], "-n", "progress",
                               "tail -F " + shlex.quote(os.fspath(run / "worker.log"))],
                              stdin=subprocess.DEVNULL, capture_output=True, timeout=10, check=False)
    return {"backend": "tmux", "session": plan["session"], "compute_returncode": started.returncode,
            "progress_returncode": progress.returncode, "log": os.fspath(log)}


# --- verbs -------------------------------------------------------------------------------
def verb(properties=None, required=()):
    def decorate(function):
        schema = {"type": "object", "properties": properties or {}, "required": list(required), "additionalProperties": False}

        def call(params, worker, program):
            from autotqft.dshworker import WorkerRefused
            # Null, empty-string and empty-list values are "not supplied", as a model
            # filling every advertised field would send them.
            params = {key: value for key, value in params.items() if value not in (None, "", [])}
            error = next(jsonschema.Draft202012Validator(schema).iter_errors(params), None)
            if error is not None:
                raise WorkerRefused("invalid_request", error.message[:300])
            try:
                return {"authority": AUTHORITY, **function(params, worker.operator_session)}
            except (ValueError, KeyError) as exc:
                raise WorkerRefused("invalid_request", str(exc)) from exc
            except OSError as exc:
                raise WorkerRefused("implementation_failure", type(exc).__name__) from exc
        call.parameters, call.__doc__ = schema, function.__doc__
        return call
    return decorate


@verb()
def describe(params, session):
    """Roots, catalogues, the fixed transition table and dispatch settings of this operator session."""
    return {"role": "operator", "roots": [os.fspath(r) for r in session.roots()],
            "briefs": sorted(session.briefs), "policies": sorted(session.policies),
            "transitions": TRANSITIONS,
            "dispatch_settings": {key: bool(session.settings.get(key)) for key in ("route", "model", "effort", "dsh_bin", "dsh_patch", "pool")},
            "prepared": len(session.ledger["prepared"]), "dispatches": len(session.ledger["dispatches"]),
            "limits": "Operations helper only. Inventory reads current-format run roots; older or foreign directories are unreadable. "
                      "Preparation uses the existing prepared-task writers with catalogued briefs and policies; no free text reaches a role. "
                      "Dispatch starts one role session in tmux after the host's approval; it selects no science and grades nothing."}


@verb({"offset": {"type": "integer", "minimum": 0}, "count": {"type": "integer", "minimum": 1, "maximum": 100},
       "thread": TEXT, "kind": {"type": "string", "enum": ["dsh_run", "prepared_task", "numerical_task", "retained_category", "execution_receipt", "unreadable"]}})
def inventory(params, session):
    """Page the inventory of run roots, prepared tasks and retained categories under the scanned roots."""
    rows = session.rows()
    if "thread" in params:
        rows = [r for r in rows if r.get("thread") == params["thread"]]
    if "kind" in params:
        rows = [r for r in rows if r.get("kind") == params["kind"]]
    start = params.get("offset", 0)
    if start > len(rows):
        raise ValueError("Offset exceeds the inventory size.")
    end = min(len(rows), start + params.get("count", 25))
    threads = sorted({r["thread"] for r in rows if r.get("thread")})
    return {"rows": rows[start:end], "total": len(rows), "next_offset": end if end < len(rows) else None,
            "threads": threads, "unreadable": sum(1 for r in rows if not r["readable"])}


@verb({"path": TEXT}, ("path",))
def inspect(params, session):
    """One inventory entry with its recorded stage details and applicable transitions."""
    row = session.row(params["path"])
    details = {}
    root = Path(row["path"])
    if row["kind"] == "dsh_run":
        ledger = _ledger(root) or {}
        if "lattice_proposal" in ledger:
            details["responses"] = [{k: r.get(k) for k in ("revision", "decision", "stop_kind", "reason") if k in r}
                                    for r in ledger["lattice_proposal"].get("responses", [])]
            details["revisions"] = ledger["lattice_proposal"].get("revisions", [])
            if ledger['lattice_proposal'].get('decision'):
                from autotqft.realization.study_handoff import reopen_lattice_run
                details['decision'] = reopen_lattice_run(root)['decision']
        if "proposal_check" in ledger:
            report = _read_bytes(root / "checks" / "report.json")
            if report is not None:
                details["checks"] = [{k: c.get(k) for k in ("id", "role", "area", "status", "claim")} for c in json.loads(report).get("checks", [])]
        if "numerical_study" in ledger:
            details["plans"] = ledger["numerical_study"].get("plans", [])
            details["analysis"] = ledger["numerical_study"].get("analysis")
        if "target_comparison" in ledger:
            assessment_ref = ledger["target_comparison"].get("assessment")
            if assessment_ref:
                raw = _read_bytes(root / "comparison" / assessment_ref["resource"])
                if raw is not None:
                    assessment = json.loads(raw)
                    details["assessment"] = {k: assessment.get(k) for k in ("summary", "alternatives", "missing_evidence", "feedback")}
        if row["stage"].get("validations") is not None:
            from autotqft.realization.category_handoff import inspect_category_run
            try:
                details["category_run"] = inspect_category_run(root)
            except (ValueError, OSError) as exc:
                details["category_run"] = {"unavailable": str(exc)[:200]}
        details["errors"] = [{k: e.get(k) for k in ("method", "class", "reason")} for e in ledger.get("errors", [])][-10:]
    return {"row": row, "details": details, "transitions": transitions_for(row)}


@verb({"transition": {"type": "string", "enum": sorted(TRANSITIONS)}, "program": NAME, "slots": {"type": "integer", "minimum": 1, "maximum": 8},
       "category_root": TEXT, "brief": NAME, "proposal_run": TEXT, "revision": REVISION,
       "interpretation": TEXT, "interpretation_profile": TEXT, "interpretation_witness": TEXT,
       "interpretation_seconds": {"type": "number", "exclusiveMinimum": 0},
       "preference": {"type": "string", "enum": list(RESEARCH_PREFERENCES)},
       "checks": {"type": "array", "items": TEXT, "minItems": 1, "maxItems": 8},
       "numerical_run": TEXT, "comparison_run": TEXT, "feedback_run": TEXT, "policy": NAME}, ("transition",))
def prepare(params, session):
    """Prepare one transition's role input through the existing writers; nothing is launched."""
    return {"prepared": session.prepare(params)}


@verb({"prepared": {"type": "integer", "minimum": 1}}, ("prepared",))
def dispatch(params, session):
    """Start the prepared role session in a fresh tmux session after the host's approval."""
    return {"dispatch": session.dispatch(params)}


@verb({"dispatch": {"type": "integer", "minimum": 1}}, ("dispatch",))
def status(params, session):
    """Read-only observation of one dispatched session: tmux liveness, run root files, log tail."""
    return {"status": session.status(params["dispatch"])}
