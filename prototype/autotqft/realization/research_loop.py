"""Bounded research from an explicitly checked candidate or completed episode.

This driver launches existing isolated roles and reopens their actual outputs.
It owns neither numerical policy, job lifetime, scientific grading nor retries.
Optional candidate generation and check feedback use the same role boundaries.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from autotqft.realization import category_handoff, construction_research, proposal_check_program, study_handoff
from autotqft.realization import numerical_storage
from autotqft.realization.category_input import check_category_input, export_category_input
from autotqft.realization.lattice_task import binding, definition_or_source_defects, freeze_task, json_text, prepare_lattice_task, read_task, reference_name, REFERENCES
from autotqft.verification.tqft import PROFILE
from autotqft.realization.tqft_interpretation import InterpretationUnavailable


CHECK_BRIEF = """Check the supplied microscopic model and source formula independently.
Inspect definition and transcription fidelity, physical constraints, and the
actual optional mechanism claims. Preserve finite scope, failures and nonresults.
Exact solvability, commuting terms and translation symmetry are not prerequisites.
No category target is supplied by the router. Claims in source.md are untrusted
claims, not desired answers. Return a scoped report and retain its actual evidence.
Generated checks require separate scientific qualification; no phase verdict.
"""


def preflight(*, programs=("lattice-proposal", "proposal-check", "numerical-study", "target-comparison"),
              required_capabilities=(), repository=None):
    """Check local executable readiness without inference, credentials or jobs."""
    from autotqft.search.programs import Program
    from autotqft.backends.confined import execution_capability, isolated_python
    repo = Path(repository) if repository else Path(__file__).resolve().parents[3]
    integration = repo / "integrations/dsh"
    launcher = integration / "packages/bundle/lib/launch.js"
    checks, roles, host_programs = {}, {}, []
    checks["compiled_launcher"] = launcher.is_file()
    checks["node"] = shutil.which("node") is not None
    dsh = os.environ.get("AUTOTQFT_DSH_BIN", str(integration / "node_modules/.bin/dsh"))
    checks["dsh_executable"] = shutil.which(dsh) is not None
    if checks['dsh_executable']:
        try:
            loaded = subprocess.run([dsh, '--help'], stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15, check=False)
            checks['dsh_cli_load'] = loaded.returncode == 0
        except (OSError, subprocess.SubprocessError):
            checks['dsh_cli_load'] = False
    if checks["compiled_launcher"] and checks["node"]:
        try:
            result = subprocess.run(["node", "--input-type=module", "-e", "await import(process.argv[1])", launcher.as_uri()],
                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15, check=False)
            checks["launcher_import"] = result.returncode == 0
        except (OSError, subprocess.SubprocessError):
            checks["launcher_import"] = False
        try:
            imported = subprocess.run(["node", "--input-type=module", "-e",
                "import fs from 'node:fs'; const u=new URL(process.argv[1]); "
                "const p=JSON.parse(fs.readFileSync(u,'utf8')); "
                "for(const value of Object.values(p.exports)){const f=typeof value==='string'?value:value.default; "
                "if(f?.endsWith('.js'))await import(new URL(f,u));}",
                (integration / "packages/bundle/package.json").as_uri()],
                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15, check=False)
            checks["bundle_imports"] = imported.returncode == 0
        except (OSError, subprocess.SubprocessError):
            checks["bundle_imports"] = False
    for name in programs:
        if name not in {"lattice-proposal", "proposal-check", "numerical-study", "target-comparison"}:
            raise ValueError("Select an existing isolated realization role.")
        try:
            entry = Program(integration / "programs" / name)
            advertised = entry.advertise()
            host_programs.append(advertised)
            roles[name] = {"available": True, "verbs": [v["name"] for v in advertised["verbs"]],
                           "firewall_class": advertised["firewall_class"]}
        except (OSError, ValueError, ImportError) as exc:
            roles[name] = {"available": False, "error_type": type(exc).__name__}
    if checks["compiled_launcher"] and checks["node"] and len(host_programs) == len(programs):
        try:
            compiled = subprocess.run(["node", "--input-type=module", "-e",
                "import fs from 'node:fs'; const m=await import(process.argv[1]); m.checkParameterSchemas(JSON.parse(fs.readFileSync(0,'utf8')))",
                (integration / "packages/bundle/lib/tools.js").as_uri()], input=json_text(host_programs).encode(),
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15, check=False)
            checks["host_tool_schemas"] = compiled.returncode == 0
        except (OSError, subprocess.SubprocessError):
            checks["host_tool_schemas"] = False
    confined = execution_capability()["available"]
    pdf = importlib.util.find_spec("pymupdf") is not None
    capabilities = {"confined_python": False, "pdf_pages": False}
    if confined:
        # Check the actual clean child: an import available to the parent can
        # still be denied by confinement (for example an external .pth target).
        code = b'import numpy, scipy, json, os\nwith open(os.path.join(os.environ["RESEARCH_OUTPUT"],"runtime.json"),"w") as stream: json.dump({"imports":"available"},stream)\n'
        probe, _ = isolated_python(code, {}, ["runtime.json"], seconds=15)
        capabilities["confined_python"] = probe["status"] == "completed"
        if pdf:
            probe, _ = isolated_python(b'import pymupdf\n' + code, {}, ["runtime.json"], seconds=15)
            capabilities["pdf_pages"] = probe["status"] == "completed"
    if not set(required_capabilities) <= capabilities.keys():
        raise ValueError("Unknown optional capability requirement.")
    ready = all(checks.values()) and all(row["available"] for row in roles.values()) and all(
        capabilities[name] for name in required_capabilities)
    return {"status": "ready" if ready else "not_ready", "checks": checks, "roles": roles,
            "optional_capabilities": capabilities, "required_capabilities": list(required_capabilities),
            "model": os.environ.get("AUTOTQFT_DSH_MODEL", "gpt-6-astra"),
            "effort": os.environ.get("AUTOTQFT_DSH_EFFORT", "max"),
            "scope": "Local imports and capabilities only; no network/credit probe, physical qualification or numerical launch."}


def inspect_step(step, *, numerical_run=None):
    """Inspect an explicitly recorded study step through the public readers."""
    root = Path(step).resolve(strict=True)
    selection = json.loads(study_handoff.read_file(root, "selection.json"))
    route = json.loads(study_handoff.read_file(root, "route.json"))
    stages = {}
    for program, reader in (("numerical-study", lambda run: study_handoff.reopen_followup(route, run)),
                            ("target-comparison", study_handoff.reopen_comparison),
                            ("lattice-proposal", study_handoff.reopen_lattice_run)):
        request = root / (program + ".json")
        if not request.is_file():
            stages[program] = {"status": "not_requested"}
            continue
        selected = json.loads(study_handoff.read_file(root, request.name))
        if program == "numerical-study" and numerical_run is not None:
            selected["run"] = str(Path(numerical_run).resolve(strict=True))
        try:
            record = reader(selected["run"])
            if program == "lattice-proposal" and not record["responses"]:
                raise ValueError("The candidate feedback is not frozen.")
            stages[program] = {"status": "research_paused" if record.get("status") == "numerical_research_paused" else "frozen",
                               "run": selected["run"],
                               **({"research_pause": record["research_pause"]} if "research_pause" in record else {})}
        except (ValueError, KeyError, OSError) as exc:
            stages[program] = {"status": "not_frozen", "run": selected["run"], "error_type": type(exc).__name__}
    return {"selection": selection, "stages": stages,
            "can_continue_after_numerics": stages["numerical-study"]["status"] == "frozen",
            "scope": "Read-only stage inspection. Unfinished numerical jobs remain with their existing executor; no resubmission or solver-state resume."}


def continue_completed_step(output, *, step, launch, numerical_run=None):
    """Continue downstream of one whole frozen study without submitting jobs.

    Reuse matching completed comparison/feedback artifacts at their original
    locations. A new output root retains any replacement role after an incomplete
    attempt. The caller can feed the resulting episode into ordinary run_loop.
    """
    old = Path(step).resolve(strict=True)
    inspected = inspect_step(old, numerical_run=numerical_run)
    if not inspected["can_continue_after_numerics"]:
        raise ValueError("The original numerical study is not frozen; inspect/collect its existing jobs, without resubmission.")
    root = Path(output).resolve()
    selection = inspected["selection"]
    sources = deepcopy(selection["sources"])
    owners = [old, selection["research_origin"]]
    owners.extend(value for key, value in sources.items()
                  if key.endswith("_run") or key == "category_root")
    owners.extend(stage["run"] for stage in inspected["stages"].values() if "run" in stage)
    sources["numerical_run"] = inspected["stages"]["numerical-study"]["run"]
    owners.extend(numerical_storage.study_owners(sources["numerical_run"]))
    if root.exists():
        raise ValueError("Continue into a fresh root outside the original evidence.")
    numerical_storage.require_external_output(root, owners)
    category, category_root = category_handoff.select_category(**{
        k: sources[k] for k in ("category_run", "validation", "category_root") if k in sources})
    if category_root is None:
        raise ValueError("The selected complete category is unavailable.")
    root.mkdir(parents=True)
    def store(name, value):
        with (root / name).open("x", encoding="utf-8") as stream:
            stream.write(json_text(value))
    store("selection.json", selection)
    store("route.json", json.loads(study_handoff.read_file(old, "route.json")))
    store("numerical-study.json", {"program": "numerical-study", "run": sources["numerical_run"], "completed_input": True})
    stage = "prepare_comparison"
    try:
        for program in ("target-comparison", "lattice-proposal"):
            stage = program
            task = root / ("comparison-input" if program == "target-comparison" else "feedback-input")
            if program == "target-comparison":
                study_handoff.prepare_comparison_task(task, proposal_run=sources["proposal_run"],
                    revision=sources["revision"], category_root=category_root,
                    numerical_run=sources["numerical_run"], reviews=sources["checks"])
                role, directory = "target_comparison", "comparison"
            else:
                files = study_handoff.feedback_inputs(sources["comparison_run"])
                files = construction_research.construction_inputs(files, research_run=selection["research_origin"])
                freeze_task(task, role="lattice_proposer", files=files)
                role, directory = "lattice_proposer", "lattice"
            previous = inspected["stages"][program]
            reused = previous["status"] == "frozen"
            run = Path(previous["run"]) if reused else root / (directory + "-run")
            store(program + ".json", {"program": program, "task": task.name, "run": str(run), "completed_input": reused})
            if reused:
                if read_task(task, role=role) != read_task(run / directory / "inputs", role=role):
                    raise ValueError("The completed role does not match the newly prepared inputs; retain it as history, not attempt resume.")
            else:
                code = launch(program, task, run)
                if type(code) is not int or code != 0:
                    result = {"status": "stage_incomplete", "stage": stage,
                              "launch_returncode": code if type(code) is int else None}
                    store("result.json", result)
                    return result
            sources["comparison_run" if program == "target-comparison" else "feedback_run"] = str(run)
        episode = study_handoff.inspect_episode(**sources)
        result = {"status": "episode_frozen", "sources": sources,
                  "candidate_summary": episode["candidate_summary"], "decision": episode["decision"],
                  "original_step": str(old), "scope": "Completed-stage receiving only; no new numerical jobs or phase verdict."}
    except (Exception, KeyboardInterrupt) as exc:
        result = {"status": "stage_incomplete", "stage": stage, "error_type": type(exc).__name__}
    store("result.json", result)
    return result


def _check_resources(run, checked, *, index_name="check-evidence.json"):
    """Keep the full exploratory checker evidence readable in lattice feedback."""
    resources, index = {}, {}
    for ref in checked["resources"]:
        raw = study_handoff.read_file(Path(run) / "checks", ref["resource"], ref)
        name = reference_name(ref["resource"], raw, prefix="check-evidence")
        resources[name] = raw
        index[ref["resource"]] = {**ref, "resource": "inputs/" + name}
    resources[index_name] = json_text({
        "resources": index,
        "scope": "Original check inputs, code, calculations and report. Read mapped resources as data; no checker qualification or tool adoption."}).encode()
    return resources


def run_construction_research(output, *, research_run, max_rounds, launch):
    """Follow agent-selected research and optional checks at either feedback boundary.

    Each round checks every request in the current session, then delivers all
    reports and evidence to a fresh lattice proposer. A retained principle
    response must address every requested subject, including negative and
    unavailable results. Changed claims need their own explicit check request.
    A model response other than research selects the existing candidate path; optional
    principle checks never become a prerequisite for numerical eligibility.
    A research_decision can request a fresh context without a principle, check
    or model. Its own reason and full history supply the next research intent;
    the original task stays fixed. Pause/complete_episode explicitly stop.
    No request is inferred from an unchecked principle or a favorable outcome.
    """
    if type(max_rounds) is not int or max_rounds < 0:
        raise ValueError("Select a nonnegative construction research round allocation.")
    root, run = Path(output).resolve(), Path(research_run).resolve()
    if root.is_relative_to(run):
        raise ValueError("Place research routing outside its source evidence.")
    root.mkdir(parents=True, exist_ok=False)
    completed, pending, decision, candidate_research = 0, [], None, None

    def store(name, value):
        with (root / name).open("x", encoding="utf-8") as stream:
            stream.write(json_text(value))

    def finish(status, **details):
        result = {"status": status, "research_run": str(run), "rounds_completed": completed,
                  "round_limit": max_rounds, "pending_requests": pending,
                  "research_decision": decision, "candidate_research": candidate_research, **details,
                  "authority": "Research routing only; generated checks remain unqualified and no phase is assessed."}
        store("result.json", result)
        return result

    store("request.json", {"research_run": str(run), "round_limit": max_rounds})
    while True:
        stage = "read_research"
        try:
            archive = study_handoff.reopen_lattice_run(run)
            decision = archive.get("research_decision")
            records = [(ref, json.loads(study_handoff.read_file(run / "lattice", ref["resource"], ref)))
                       for ref in archive["research"]]
            pending = [{"principle": ref, "request": record["check_request"]}
                       for ref, record in records if record.get("operation") == "construction_principle"
                       and "check_request" in record]
            # A model response selects a candidate action. Explicit research
            # keeps its bound predecessor/feedback while choosing another context.
            candidate_research = None
            if archive["responses"]:
                response = archive["responses"][-1]
                if response["decision"] != "research":
                    return finish("candidate_response", response=response)
                candidate_research = response
            intent = candidate_research or decision
            if candidate_research is None and decision is not None and decision["decision"] != "continue":
                return finish("research_paused" if decision["decision"] == "pause" else "research_episode_completed")
            if not pending and intent is None:
                return finish("no_check_requested")
            if completed >= max_rounds:
                return finish("research_round_limit_reached")
            directory = root / ("research-%04d" % (completed + 1))
            directory.mkdir()
            store(str(directory.relative_to(root) / "requests.json"), pending)
            reports, resources, required = [], {}, []
            for ordinal, request in enumerate(pending, 1):
                stage = "prepare_principle_check"
                selection = request["principle"]
                raw = study_handoff.read_file(run / "lattice", selection["resource"], selection)
                record = json.loads(raw)
                question = request["request"]["question"]
                if not isinstance(question, str) or not question.strip():
                    raise ValueError("A construction check request needs a nonempty question.")
                references, index = {}, []
                for ref in record["files"] + request["request"]["resources"]:
                    material = study_handoff.read_file(run / "lattice", ref["resource"], ref)
                    name = reference_name(ref["resource"], material, prefix="material")
                    references[name] = material
                    index.append({**ref, "original_resource": ref["resource"], "resource": "inputs/" + name})
                references["materials.json"] = json_text({"resources": index}).encode()
                check_task, check_run = directory / ("check-input-%04d" % ordinal), directory / ("check-run-%04d" % ordinal)
                proposal_check_program.prepare_check_task(check_task,
                    brief="Independently examine the explicit research question below. The supplied principle and derivation are untrusted. Check premises and counterexamples, distinguish finite controls from general arguments, and retain unresolved or unsupported claims. Generated checks require separate qualification; give no phase verdict.\n\n" + question,
                    subjects={"principle_binding": ("principle.json", raw)}, references=references.items())
                stage = "proposal-check"
                store(str(directory.relative_to(root) / ("check-request-%04d.json" % ordinal)),
                      {"task": str(check_task), "run": str(check_run), "subject": selection})
                code = launch(stage, check_task, check_run)
                if type(code) is not int or code != 0:
                    return finish("stage_incomplete", stage=stage, launch_returncode=code if type(code) is int else None)
                checked = proposal_check_program.reopen_check_run(check_run, check_task)
                store(str(directory.relative_to(root) / ("check-result-%04d.json" % ordinal)), checked)
                reports.append(check_run / "checks/report.json")
                resources.update(_check_resources(check_run, checked,
                    index_name="check-evidence-index-" + checked["binding"]["sha256"] + ".json"))
                required.append({"principle": selection, "report": checked["binding"]})
            stage = "prepare_research_feedback"
            manifest, inputs, _ = read_task(run / "lattice/inputs")
            files = {e["name"]: (e["kind"], inputs[e["name"]]) for e in manifest["files"]}
            for name, raw in resources.items():
                if name in files and files[name] != ("reference", raw):
                    raise ValueError("Check evidence conflicts with an existing research input.")
                files[name] = ("reference", raw)
            # Replace only the current routing guide. Its predecessor bytes
            # remain in the imported source history, like the old task brief.
            files["construction-feedback.json"] = ("reference", json_text({
                "required_responses": required,
                "continuation": {k: intent[k] for k in ("resource", "sha256", "byte_count")}
                                if intent is not None else None,
                "remaining_rounds": max_rounds - completed - 1,
                "scope": "This round only. The continuation, when present, records the lattice proposer's own research intent. Retain a principle response to each listed check subject; historical feedback is context, not another unanswered request. Further scientific choices belong to the lattice proposer. No numerical or phase authority."}).encode())
            task, next_run = directory / "feedback-input", directory / "feedback-run"
            files = construction_research.construction_inputs(files, research_run=run, checks=reports)
            freeze_task(task, role="lattice_proposer", files=files)
            stage = "lattice-proposal"
            store(str(directory.relative_to(root) / "feedback-request.json"),
                  {"task": str(task), "run": str(next_run), "required_responses": required})
            code = launch(stage, task, next_run)
            if type(code) is not int or code != 0:
                return finish("stage_incomplete", stage=stage, launch_returncode=code if type(code) is int else None)
            if read_task(task) != read_task(next_run / "lattice/inputs"):
                raise ValueError("Research feedback did not consume its prepared inputs.")
            stage = "read_research_feedback"
            feedback = study_handoff.reopen_lattice_run(next_run)
            responses = [(ref, json.loads(study_handoff.read_file(next_run / "lattice", ref["resource"], ref)))
                         for ref in feedback["research"]]
            answered = []
            for obligation in required:
                matches = []
                expected = {k: obligation["principle"][k] for k in ("sha256", "byte_count")}
                for ref, record in responses:
                    parent = record.get("predecessor") or {}
                    if (record.get("operation") != "construction_principle" or
                            {k: parent.get(k) for k in expected} != expected):
                        continue
                    study_handoff.read_file(next_run / "lattice", parent["resource"], parent, check_only=True)
                    for response in record.get("feedback", []):
                        if ({k: response[k] for k in expected} == obligation["report"] and
                                isinstance(response.get("response"), str) and response["response"].strip()):
                            study_handoff.read_file(next_run / "lattice", response["resource"], response, check_only=True)
                            matches.append(ref)
                if not matches:
                    return finish("research_feedback_required", feedback_run=str(next_run), missing=obligation)
                answered.append({**obligation, "responses": matches})
            store(str(directory.relative_to(root) / "feedback.json"), {"archive": feedback, "answered": answered})
            run = next_run
            completed += 1
        except (Exception, KeyboardInterrupt) as exc:
            return finish("stage_incomplete", stage=stage, error_type=type(exc).__name__)


def run_candidate_checks(output, *, category_root, proposal_run, revision, max_rounds, launch,
                         max_research_rounds=None, completed_check_run=None):
    """Check an explicit candidate and follow explicitly selected revisions.

    This is exploratory check/feedback routing, not checker qualification. Each
    changed submission receives a fresh check context. No report is replaced by
    a later favorable result, and there is no implicit candidate selection.
    An explicit whole first check may be received against the exact prepared
    inputs; subsequent changed candidates always need a new check.
    """
    if type(max_rounds) is not int or max_rounds < 1:
        raise ValueError("Select a positive check/feedback round allocation.")
    if max_research_rounds is not None and (type(max_research_rounds) is not int or max_research_rounds < 0):
        raise ValueError("Select a nonnegative construction research round allocation.")
    root = Path(output).resolve()
    if any(root.is_relative_to(Path(p).resolve()) for p in (category_root, proposal_run)):
        raise ValueError("Place check routing outside its source evidence.")
    if completed_check_run is not None:
        completed_check_run = Path(completed_check_run).resolve(strict=True)
        if root.is_relative_to(completed_check_run):
            raise ValueError("Place check routing outside the completed check.")
    root.mkdir(parents=True, exist_ok=False)
    selected = {"proposal_run": str(Path(proposal_run).resolve()), "revision": revision, "checks": []}
    response, research_completed = None, 0

    def store(name, record):
        with (root / name).open("x", encoding="utf-8") as stream:
            stream.write(json_text(record))

    store("request.json", {"candidate": selected, "category_root": str(Path(category_root).resolve()),
                           "check_round_limit": max_rounds,
                           "completed_check_run": str(completed_check_run) if completed_check_run else None})

    def finish(status, **details):
        result = {"status": status, "candidate": selected, "response": response,
                  "research_rounds_completed": research_completed, **details,
                  "authority": "Exploratory routing only; generated-check qualification remains separate."}
        store("result.json", result)
        return result

    for ordinal in range(1, max_rounds + 1):
        directory = root / ("check-%04d" % ordinal)
        directory.mkdir()
        stage = "prepare_check"
        try:
            archive = study_handoff.reopen_lattice_run(selected["proposal_run"])
            proposal = study_handoff.reopen_proposal(selected["proposal_run"], selected["revision"], category_root)
            task, run = directory / "check-input", directory / "check-run"
            received = ordinal == 1 and completed_check_run is not None
            if received:
                run = completed_check_run
            repo = Path(__file__).resolve().parents[3]
            proposal_check_program.prepare_check_task(task, brief=CHECK_BRIEF,
                subjects={field: (name, proposal["files"][name]) for field, name in (
                    ("model_binding", "model.json"), ("source_binding", "source.md"))},
                references=[(name, (repo / path).read_bytes()) for name, path in REFERENCES.items()])
            store(str(directory.relative_to(root) / "candidate.json"), {
                "selection": selected, "proposal": proposal["origin"], "archive": archive})
            stage = "proposal-check"
            store(str(directory.relative_to(root) / "proposal-check.json"), {
                "task": str(task), "run": str(run), "completed_input": received})
            if not received:
                code = launch(stage, task, run)
                if type(code) is not int or code != 0:
                    return finish("stage_incomplete", stage=stage, check_round=ordinal,
                                  launch_returncode=code if type(code) is int else None)
            checked = proposal_check_program.reopen_check_run(run, task)
            selected["checks"] = [str(run / "checks/report.json")]
            store(str(directory.relative_to(root) / "check-result.json"), checked)
            stage = "prepare_check_feedback"
            resources = _check_resources(run, checked)
            task, run = directory / "feedback-input", directory / "feedback-run"
            files = study_handoff.check_feedback_inputs(category_root=category_root,
                resources=resources.items(), **selected)
            files = construction_research.construction_inputs(files, research_run=selected["proposal_run"])
            freeze_task(task, role="lattice_proposer", files=files)
            stage = "lattice-proposal"
            store(str(directory.relative_to(root) / "lattice-proposal.json"), {"task": str(task), "run": str(run)})
            code = launch(stage, task, run)
            if type(code) is not int or code != 0:
                return finish("stage_incomplete", stage=stage, check_round=ordinal,
                              launch_returncode=code if type(code) is int else None)
            if read_task(task) != read_task(run / "lattice/inputs"):
                raise ValueError("Check feedback did not consume its prepared research inputs.")
            feedback = study_handoff.reopen_check_feedback(run, category_root=category_root, **selected)
            response = feedback["responses"][-1]
            store(str(directory.relative_to(root) / "feedback.json"), feedback)
            if response["decision"] == "research":
                if max_research_rounds is None:
                    return finish("research_continuation_required", research_run=str(run))
                stage = "construction_research"
                research = run_construction_research(directory / "construction-research", research_run=run,
                    max_rounds=max_research_rounds - research_completed, launch=launch)
                research_completed += research["rounds_completed"]
                if research["status"] != "candidate_response":
                    return finish(research["status"], research=research)
                run = Path(research["research_run"])
                feedback = study_handoff.reopen_check_feedback(run, category_root=category_root, **selected)
                response = feedback["responses"][-1]
                store(str(directory.relative_to(root) / "research-feedback.json"),
                      {"research": research, "feedback": feedback})
        except (Exception, KeyboardInterrupt) as exc:
            return finish("stage_incomplete", stage=stage, check_round=ordinal, error_type=type(exc).__name__)
        if response["decision"] == "stop":
            return finish("stopped_by_proposer", stop_kind=response.get("stop_kind", "not_recorded"))
        if response["decision"] == "continue":
            defects = definition_or_source_defects(checked["report"])
            return finish("definition_or_source_repair_required" if defects else "candidate_ready",
                          research_run=str(run), check_rounds_completed=ordinal)
        if "successor" not in response:
            return finish("revision_required", research_run=str(run))
        selected = {"proposal_run": str(run), "revision": response["successor"]["revision"], "checks": []}
    return finish("check_round_limit_reached", check_rounds_completed=max_rounds)


def run_loop(output, *, sources, policy, max_rounds, launch,
             successor_revision=None, successor_checks=(), completed_numerical_run=None, initial=False,
             proposal_brief=None, proposal_task=None, research_run=None, max_check_rounds=None,
             max_research_rounds=None, interpretation=None, interpretation_profile=None,
             interpretation_witness=None, interpretation_seconds=None,
             proposal_resources=(), research_runs=(), completed_candidate_check_run=None,
             numerical_research=None, previous_numerical_run=None):
    """Execute at most max_rounds *additional* study/comparison/feedback rounds.

    With initial=True, first execute the selected candidate's initial study.
    The same additional-round allocation then applies after round zero freezes.
    An optional proposal brief starts candidate generation from the explicitly
    selected category. max_check_rounds enables generated check/feedback routing,
    without scientific qualification or admission. Selection uses the lattice
    proposer's frozen response, never revision order or check outcomes.
    A prepared lattice task alternatively supplies the existing full input
    interface, including separate physical interpretations and reviewed history.
    Its category must match the selected publicly readable retained result.
    max_research_rounds optionally follows explicitly requested principle
    checks or fresh research contexts before selection and after either candidate
    feedback boundary. All transitions share this invocation's operational
    allocation; it does not require exact solvability or a positive check.

    launch(program, prepared_task, fresh_run) returns the process exit code.
    It must enforce the isolated role boundary. Numerical research receives
    no supplied target answers. An explicitly selected numerical_research
    packet accompanies the first numerical task of this invocation; later tasks
    retain actual same-model history without automatically adding target feedback.
    Supplied or unknown target context is refused. Numerical policy
    is supplied independently by its owner. Every launch uses a fresh
    directory; an incomplete stage is retained and never automatically retried.
    With initial=True, previous_numerical_run supplies a completed study as
    history for the selected identical physical model. The existing handoff
    checks its evidence and target exposure; a changed model starts fresh.
    This does not skip the new numerical research or select its next experiment.
    An explicitly supplied completed next study may be reopened against the
    freshly prepared input, then consumed without repeating its computation.
    """
    numerical_research = study_handoff.numerical_research(numerical_research)
    if type(max_rounds) is not int or max_rounds < 0:
        raise ValueError("Select a nonnegative additional-round allocation.")
    if previous_numerical_run is not None and not initial:
        raise ValueError("Initial numerical history requires initial=True; a continuing episode already supplies its latest study.")
    if max_check_rounds is not None and (type(max_check_rounds) is not int or max_check_rounds < 1):
        raise ValueError("Select a positive check/feedback round allocation.")
    generation = proposal_brief is not None or proposal_task is not None
    if (interpretation is not None and interpretation_profile is not None or
            (interpretation is not None or interpretation_profile is not None or proposal_resources or
             interpretation_witness is not None or interpretation_seconds is not None)
            and proposal_brief is None):
        raise ValueError("Interpretation selectors and proposal resources accompany a brief; select supplied bytes or a profile, not both.")
    selected_profile = None if interpretation is not None else interpretation_profile or PROFILE
    if (proposal_brief is not None and proposal_task is not None or
            proposal_brief is not None and (not isinstance(proposal_brief, str) or not proposal_brief.strip())):
        raise ValueError("Supply a nonempty proposal brief or an existing prepared task, not both.")
    if generation and (not initial or max_check_rounds is None or
            set(sources) not in ({"category_run", "validation"}, {"category_root"})):
        raise ValueError("Candidate generation needs an initial category, a proposal input and an explicit check allocation.")
    if research_run is not None and research_runs:
        raise ValueError("Select research_run or research_runs, not both.")
    selected_research = [research_run] if research_run is not None else list(research_runs)
    if selected_research and not generation:
        raise ValueError("An initial research archive accompanies a candidate-generation input.")
    if completed_candidate_check_run is not None and (
            not initial or generation or max_check_rounds is None or sources.get("checks")
            or not {"proposal_run", "revision"} <= sources.keys()):
        raise ValueError("A completed first check needs an explicit initial candidate and check routing, without other check selectors.")
    if max_research_rounds is not None and (type(max_research_rounds) is not int or max_research_rounds < 0):
        raise ValueError("Construction feedback needs a nonnegative round allocation.")
    completed_sources = {"numerical_run", "comparison_run", "feedback_run"}
    if (type(initial) is not bool or
            (initial and (completed_sources & sources.keys() or successor_revision is not None or successor_checks)) or
            (not initial and not completed_sources <= sources.keys())):
        raise ValueError("Select an initial checked candidate or a whole completed episode, without mixing their inputs.")
    root = Path(output).resolve()
    current = deepcopy(sources)
    for key, value in current.items():
        if key.endswith("_run") or key == "category_root":
            current[key] = Path(value).resolve()
            if root.is_relative_to(current[key]):
                raise ValueError("Place the loop outside all original runs.")
    if "checks" in current:
        current["checks"] = [Path(path).resolve() for path in current["checks"]]
    category_sources = {k: current[k] for k in ("category_run", "validation", "category_root") if k in current}
    if proposal_task is not None:
        proposal_task = Path(proposal_task).resolve(strict=True)
        if root.is_relative_to(proposal_task):
            raise ValueError("Place the loop outside the prepared proposal task.")
    if any(root.is_relative_to(Path(run).resolve()) for run in selected_research):
        raise ValueError("Place the loop outside the supplied research archive.")
    if completed_numerical_run is not None:
        completed_numerical_run = Path(completed_numerical_run).resolve()
    if previous_numerical_run is not None:
        previous_numerical_run = Path(previous_numerical_run).resolve()
    for run in (current.get('numerical_run'), completed_numerical_run, previous_numerical_run):
        if run is not None:
            owners = numerical_storage.study_owners(run) if Path(run).is_dir() else {Path(run)}
            numerical_storage.require_external_output(root, owners)
    episode = None if initial else study_handoff.inspect_episode(**current)
    root.mkdir(parents=True, exist_ok=False)

    def store(name, record):
        with (root / name).open("x", encoding="utf-8") as stream:
            stream.write(json_text(record))

    if initial:
        store("initial-request.json", {
            "sources": {key: [str(p) for p in value] if key == "checks" else str(value)
                        if isinstance(value, Path) else value for key, value in current.items()},
            "policy": deepcopy(policy), "additional_round_limit": max_rounds,
            "proposal_brief": proposal_brief, "check_round_limit": max_check_rounds,
            "research_round_limit": max_research_rounds,
            "numerical_research": numerical_research,
            "proposal_task": str(proposal_task) if proposal_task is not None else None,
            "research_runs": [str(Path(run).resolve()) for run in selected_research],
            "completed_numerical_run": str(completed_numerical_run) if completed_numerical_run else None,
            "previous_numerical_run": str(previous_numerical_run) if previous_numerical_run else None,
            "completed_candidate_check_run": str(completed_candidate_check_run) if completed_candidate_check_run else None,
            "scope": "Requested inputs only; no completed study or scientific qualification."})

    def source_record():
        return {key: [str(p) for p in value] if key == "checks" else str(value)
                if isinstance(value, Path) else value for key, value in current.items()}

    def freeze_round(ordinal):
        record = {"sources": source_record(),
                  "candidate_summary": episode["candidate_summary"],
                  "response": episode["feedback"]["responses"][-1]}
        store("round-%04d.json" % ordinal, record)

    completed = -1 if initial else 0
    construction_result = None
    research_completed, research_continuations = 0, []
    if episode is not None:
        freeze_round(completed)

    def finish(status, **details):
        result = {"status": status, "additional_rounds_completed": max(completed, 0),
                  "additional_round_limit": max_rounds,
                  "initial_study_requested": initial, "initial_study_completed": initial and completed >= 0,
                  "last_completed_round": "round-%04d.json" % completed if episode is not None else None,
                  "latest_episode_sources": source_record() if episode is not None else None,
                  "latest_research_run": ((research_continuations[-1] if research_continuations else construction_result) or {}).get("research_run"),
                  "candidate_summary": episode["candidate_summary"] if episode is not None else None,
                  "research_rounds_completed": research_completed,
                  "research_continuations": research_continuations,
                  "response": episode["feedback"]["responses"][-1] if episode is not None else None, **details,
                  **({"construction_research": construction_result} if construction_result is not None else {}),
                  "authority": "Operational continuation; no scientific acceptance or rejection."}
        store("result.json", result)
        return result

    if generation:
        stage = "prepare_proposal"
        try:
            base, task, run = root / "proposal-base", root / "proposal-input", root / "proposal-run"
            destination = base if selected_research else task
            if proposal_task is not None:
                category, category_root = category_handoff.select_category(**category_sources)
                if category_root is None:
                    return finish("category_not_ready")
                manifest, inputs, raw_manifest = read_task(proposal_task)
                uncomputed = check_category_input(json.loads(inputs["category.json"]), export_category_input(category_root))
                files = {e["name"]: (e["kind"], inputs[e["name"]]) for e in manifest["files"]}
                diagnostic_resource = None
                if uncomputed:
                    raw = json_text({"source_task_binding": binding(raw_manifest),
                        "uncomputed_category_diagnostics": uncomputed}).encode()
                    diagnostic_resource = reference_name("category-reopen.json", raw, prefix="category-reopen")
                    files.setdefault(diagnostic_resource, ("reference", raw))
                prepared = freeze_task(destination, role="lattice_proposer", files=files)
                route = {"task_created": True, "status": "proposal_input_ready", "category": category,
                         "source_task_binding": binding(raw_manifest), "input_manifest": prepared}
                if diagnostic_resource:
                    route["category_diagnostic_resource"] = diagnostic_resource
            else:
                brief = root / "proposal-brief.md"
                with brief.open("x", encoding="utf-8") as stream:
                    stream.write(proposal_brief)
                if "category_run" in current:
                    route = category_handoff.prepare_category_run_task(destination,
                        run_root=current["category_run"], validation=current["validation"], brief=brief,
                        profile=selected_profile, interpretation=interpretation, resources=proposal_resources,
                        interpretation_witness=interpretation_witness, interpretation_seconds=interpretation_seconds,
                        allow_uninterpreted=True)
                else:
                    category, category_root = category_handoff.select_category(**category_sources)
                    try:
                        manifest = prepare_lattice_task(destination, category_root=category_root,
                            brief=brief, interpretation_profile=selected_profile, interpretation=interpretation,
                            interpretation_witness=interpretation_witness, interpretation_seconds=interpretation_seconds,
                            resources=proposal_resources, allow_uninterpreted=True)
                        route = {"task_created": True, "status": "proposal_input_ready",
                                 "category": category, "input_manifest": manifest}
                    except InterpretationUnavailable as exc:
                        route = {"task_created": False, "status": "interpretation_unavailable",
                                 "category": category, "interpretation": exc.interpretation}
            store("proposal-route.json", route)
            if not route["task_created"]:
                return finish(route["status"])
            if len(selected_research) == 1:
                construction_research.prepare_construction_task(task, base_task=base, research_run=selected_research[0])
            elif selected_research:
                construction_research.prepare_research_collection(task, base_task=base, research_runs=selected_research)
            stage = "lattice-proposal"
            store("proposal-request.json", {"task": str(task), "run": str(run)})
            code = launch(stage, task, run)
            if type(code) is not int or code != 0:
                return finish("stage_incomplete", stage=stage,
                              launch_returncode=code if type(code) is int else None)
            if read_task(task) != read_task(run / "lattice/inputs"):
                raise ValueError("Candidate generation did not consume its prepared inputs.")
            generated = study_handoff.reopen_lattice_run(run)
            store("proposal-result.json", generated)
            if max_research_rounds is not None:
                stage = "construction_checks"
                construction_result = run_construction_research(root / "construction-checks", research_run=run,
                                                              max_rounds=max_research_rounds, launch=launch)
                research_completed += construction_result["rounds_completed"]
                if construction_result["status"] not in {"candidate_response", "no_check_requested"}:
                    return finish(construction_result["status"])
                run = Path(construction_result["research_run"])
                generated = study_handoff.reopen_lattice_run(run)
            if not generated["responses"]:
                return finish("candidate_selection_required" if generated["revisions"] else "candidate_not_submitted")
            choice = generated["responses"][-1]
            if choice["decision"] == "stop":
                return finish("stopped_by_proposer", proposal_response=choice,
                              stop_kind=choice.get("stop_kind", "not_recorded"))
            if choice["decision"] != "continue" or choice["revision"] == "previous":
                return finish("candidate_selection_required", proposal_response=choice)
            current.update(proposal_run=run, revision=choice["revision"], checks=[])
        except (Exception, KeyboardInterrupt) as exc:
            return finish("stage_incomplete", stage=stage, error_type=type(exc).__name__)

    while True:
        if episode is not None:
            response = episode["feedback"]["responses"][-1]
            if response["decision"] == "research":
                if successor_revision is not None or successor_checks:
                    return finish("research_continuation_required")
                if max_research_rounds is None:
                    return finish("research_continuation_required")
                try:
                    research = run_construction_research(
                        root / ("feedback-research-%04d" % (len(research_continuations) + 1)),
                        research_run=current["feedback_run"],
                        max_rounds=max_research_rounds - research_completed, launch=launch)
                    research_completed += research["rounds_completed"]
                    research_continuations.append(research)
                    if research["status"] != "candidate_response":
                        return finish(research["status"])
                    current["feedback_run"] = Path(research["research_run"])
                    episode = study_handoff.inspect_episode(**current)
                    response = episode["feedback"]["responses"][-1]
                except (Exception, KeyboardInterrupt) as exc:
                    return finish("stage_incomplete", stage="feedback_research", error_type=type(exc).__name__)
            if response["decision"] == "stop":
                return finish("stopped_by_proposer", stop_kind=response.get("stop_kind", "not_recorded"))
            if response["decision"] == "revise" and successor_revision is None and max_check_rounds is None:
                return finish("revision_required")
            if response["decision"] == "revise" and not successor_checks and max_check_rounds is None:
                return finish("successor_checks_required")
            if completed >= max_rounds:
                return finish("round_limit_reached")

        directory = root / ("step-%04d" % (completed + 1))
        directory.mkdir()
        stage = "prepare_initial" if episode is None else "prepare_followup"
        try:
            selected = deepcopy(current)
            next_question = (response if episode is not None else
                             choice if generation else {})
            research_origin = current.get("feedback_run", current["proposal_run"])
            category, category_root = category_handoff.select_category(**category_sources)
            if category_root is None:
                return finish("category_not_ready")
            automatic = max_check_rounds is not None and (episode is None or response["decision"] == "revise")
            if automatic:
                if episode is not None:
                    choice = response.get("successor", {}).get("revision")
                    if successor_revision is not None and choice is not None and choice != successor_revision:
                        raise ValueError("Explicit and lattice-selected successor choices differ.")
                    choice = successor_revision or choice
                    if choice is None:
                        return finish("revision_required")
                    successor = study_handoff.reopen_proposal(current["feedback_run"], choice, category_root)
                    if successor["record"].get("predecessor_origin") != episode["proposal"] or successor["record"]["predecessor"] != "previous":
                        raise ValueError("The selected candidate does not descend from the numerical response.")
                    selected.update(proposal_run=current["feedback_run"], revision=choice, checks=list(successor_checks))
                if not selected.get("checks"):
                    stage = "candidate_checks"
                    checked = run_candidate_checks(directory / "candidate-checks", category_root=category_root,
                        proposal_run=selected["proposal_run"], revision=selected["revision"],
                        max_rounds=max_check_rounds, launch=launch,
                        max_research_rounds=None if max_research_rounds is None else max_research_rounds - research_completed,
                        completed_check_run=completed_candidate_check_run)
                    completed_candidate_check_run = None
                    research_completed += checked["research_rounds_completed"]
                    if checked["status"] != "candidate_ready":
                        return finish(checked["status"], pending_step=directory.name, check_route=checked)
                    selected.update(checked["candidate"])
                    research_origin = checked["research_run"]
                    if checked["response"].get("numerical_research") is not None:
                        next_question = checked["response"]
                else:
                    research_origin = selected["proposal_run"]
            if episode is None or automatic:
                route = study_handoff.prepare_initial_task(directory / "numerical-input", policy=policy,
                    previous_numerical_run=current["numerical_run"] if episode else previous_numerical_run,
                    research=study_handoff.numerical_research(numerical_research, response=next_question),
                    **category_sources, **{k: selected[k] for k in ("proposal_run", "revision", "checks")})
            else:
                route = study_handoff.prepare_followup_task(directory / "numerical-input", policy=policy,
                    successor_revision=successor_revision, successor_checks=successor_checks,
                    research=numerical_research, **current)
            store(str(directory.relative_to(root) / "route.json"), route)
            if not route["task_created"]:
                return finish(route["status"], pending_step=directory.name)
            numerical_research = None
            if successor_revision is not None and not automatic:
                selected.update(proposal_run=current["feedback_run"], revision=successor_revision,
                                checks=list(successor_checks))
            selected["numerical_run"] = completed_numerical_run or directory / "numerical-run"
            store(str(directory.relative_to(root) / "selection.json"), {
                "sources": {key: [str(path) for path in value] if key == "checks" else str(value)
                            if isinstance(value, Path) else value for key, value in selected.items()
                            if key not in completed_sources},
                "research_origin": str(research_origin)})
            for program in ("numerical-study", "target-comparison", "lattice-proposal"):
                stage = program
                if program == "numerical-study":
                    task, run = directory / "numerical-input", selected["numerical_run"]
                elif program == "target-comparison":
                    task, run = directory / "comparison-input", directory / "comparison-run"
                    study_handoff.prepare_comparison_task(task, proposal_run=selected["proposal_run"],
                        revision=selected["revision"], category_root=category_root,
                        numerical_run=selected["numerical_run"], reviews=selected["checks"])
                    selected["comparison_run"] = run
                else:
                    task, run = directory / "feedback-input", directory / "feedback-run"
                    files = study_handoff.feedback_inputs(selected["comparison_run"])
                    files = construction_research.construction_inputs(files, research_run=research_origin)
                    freeze_task(task, role="lattice_proposer", files=files)
                    selected["feedback_run"] = run
                # Record the requested stage before any external process starts.
                store(str(directory.relative_to(root) / (program + ".json")),
                      {"program": program, "task": task.name, "run": str(run),
                       "completed_input": program == "numerical-study" and completed_numerical_run is not None})
                code = 0 if program == "numerical-study" and completed_numerical_run is not None else launch(program, task, run)
                launch_failed = type(code) is not int or code != 0
                if program == "numerical-study":
                    # The accepted pause is a checkpoint handover, not a claim
                    # that inference/launcher shutdown succeeded. Verify its
                    # actual inputs and evidence before returning that handover.
                    try:
                        checked = study_handoff.reopen_followup(route, run)
                    except Exception:
                        if not launch_failed:
                            raise
                    else:
                        if checked["status"] == "numerical_research_paused":
                            return finish(checked["status"], pending_step=directory.name,
                                          numerical_context=str(run), numerical_task=str(task),
                                          research_pause=checked["research_pause"],
                                          **({"launch_returncode": code if type(code) is int else None}
                                             if launch_failed else {}))
                if launch_failed:
                    return finish("stage_incomplete", stage=stage, pending_step=directory.name,
                                  launch_returncode=code if type(code) is int else None)
                if program == "target-comparison":
                    study_handoff.reopen_comparison(run)
            next_episode = study_handoff.inspect_episode(**selected)
        except (Exception, KeyboardInterrupt) as exc:
            # Logs and original artifacts retain the actual error; never echo
            # environment/credential-bearing exception text into the summary.
            return finish("stage_incomplete", stage=stage, pending_step=directory.name,
                          error_type=type(exc).__name__)
        current, episode = selected, next_episode
        completed += 1
        freeze_round(completed)
        successor_revision, successor_checks = None, ()
        completed_numerical_run = None


def run_cohort(output, *, requests, launch):
    """Run declared ordinary research requests sequentially, without grading them.

    Each entry has exactly the existing run_loop arguments. An operational
    failure preserves that attempt and the unstarted allocation; this driver
    neither retries inference nor resubmits jobs. Scoped research nonresults
    proceed to the next independent input. Local launch/model/auth settings
    belong to the caller's launcher and are not part of these requests.
    """
    from inspect import signature
    if not isinstance(requests, list) or not requests:
        raise ValueError('Declare a nonempty list of ordinary research requests.')
    declared = json.loads(json.dumps(requests, default=os.fspath, allow_nan=False))
    root = Path(output).resolve()
    for request in declared:
        if not isinstance(request, dict) or {'output', 'launch'} & request.keys():
            raise ValueError('Each cohort entry supplies only ordinary research arguments.')
        signature(run_loop).bind('fresh-entry', launch=launch, **request)
        sources = request['sources']
        owners = [value for key, value in sources.items()
                  if key.endswith('_run') or key == 'category_root']
        owners += [request[key] for key in ('proposal_task', 'research_run',
                   'completed_numerical_run', 'completed_candidate_check_run',
                   'previous_numerical_run') if request.get(key)]
        owners += list(request.get('research_runs', ()))
        owners += list(sources.get('checks', ()))
        owners += list(request.get('successor_checks', ()))
        owners += [path for _, path in request.get('proposal_resources', ())]
        for run in (sources.get('numerical_run'), request.get('completed_numerical_run'),
                    request.get('previous_numerical_run')):
            if run is not None and Path(run).is_dir():
                owners.extend(numerical_storage.study_owners(run))
        numerical_storage.require_external_output(root, owners)
    root.mkdir(parents=True, exist_ok=False)
    (root/'requests.json').write_text(json_text(declared))
    entries = []
    for ordinal, request in enumerate(declared, 1):
        name = 'entry-%04d' % ordinal
        try:
            result = run_loop(root/name, launch=launch, **request)
        except (Exception, KeyboardInterrupt) as exc:
            result = {'status': 'stage_incomplete', 'error_type': type(exc).__name__}
        entry = {'entry': name, 'result': result}
        (root/(name+'.json')).write_text(json_text(entry))
        entries.append(entry)
        if result['status'] == 'stage_incomplete':
            break
    record = {'status': 'allocation_completed' if len(entries) == len(declared) and
              entries[-1]['result']['status'] != 'stage_incomplete' else 'stage_incomplete',
              'requested': len(declared), 'entries': entries,
              'unstarted': ['entry-%04d' % i for i in range(len(entries)+1, len(declared)+1)],
              'scope': 'Declared independent research allocation; no acceptance rate, automatic retry or phase verdict.'}
    (root/'result.json').write_text(json_text(record))
    return record


def make_launcher(*, pool=None, threads=None, memory_bytes=None, review_after_seconds=None, max_research_rounds=None):
    """Use the shared DSH launcher and existing per-study numerical connection."""
    launcher = Path(__file__).resolve().parents[3] / "integrations/dsh/packages/bundle/lib/launch.js"
    def launch(program, task, run):
        flags = {"numerical-study": "--numerical-task", "target-comparison": "--comparison-task",
                 "lattice-proposal": "--lattice-task", "proposal-check": "--check-task"}
        command = ["node", str(launcher), "--program", program, flags[program], str(task), "--run-root", str(run)]
        if program == "lattice-proposal":
            allocation = "Automatic research continuation/check-feedback allocation: " + (
                (str(max_research_rounds) + " rounds shared across this invocation; the current feedback guide records the remaining allocation. "
                 if max_research_rounds is not None else "not enabled in this invocation. ") +
                "This allocation is operational, not a scientific threshold.")
            command.append(allocation + " Read the prepared task and describe.construction_research.current_feedback. A continuation records your predecessor's own research intent; you choose the scientific work. Respond to each current check subject, preserving nonresults. Before selecting a model, research_decision can request a fresh research context or explicitly pause/complete the episode. After candidate feedback, respond(revision=previous, decision=research) requests further research and must cite the required feedback. principle.check_request can request an independent check of a specified question. End the session to deliver these requests. Other model responses select the existing candidate/feedback route. A research-only outcome is allowed; operational exhaustion is not a scientific conclusion.")
        environment = dict(os.environ)
        environment.pop("AUTOTQFT_NUMERICAL_EXECUTION", None)
        environment.pop("AUTOTQFT_NUMERICAL_CONTEXT", None)
        if program == "numerical-study":
            from autotqft.realization.numerical_jobs import prepare
            receipt = run.parent / "numerical-execution.json"
            prepare(task, pool, receipt, threads=threads, memory_bytes=memory_bytes,
                    review_after_seconds=review_after_seconds)
            environment["AUTOTQFT_NUMERICAL_EXECUTION"] = str(receipt)
        # The shared launcher owns local model/auth settings and role isolation.
        # No shell, credential copying, automatic fallback or solver cancellation.
        with (run.parent / (run.name + "." + program + ".log")).open("xb") as stream:
            return subprocess.run(command, env=environment, stdout=stream, stderr=subprocess.STDOUT, check=False).returncode

    return launch


def main():
    if len(sys.argv) > 1 and sys.argv[1] in {"preflight", "inspect", "continue-step"}:
        parser = argparse.ArgumentParser(description="Inspect readiness or continue after a whole frozen numerical study.")
        parser.add_argument("operation", choices=["preflight", "inspect", "continue-step"])
        parser.add_argument("--step")
        parser.add_argument("--output")
        parser.add_argument("--numerical-run", help="Explicit completed continuation of the step's original numerical input; original step records are unchanged.")
        parser.add_argument("--require", action="append", default=[], dest="required")
        args = parser.parse_args()
        if args.operation == "preflight":
            result = preflight(required_capabilities=args.required)
        else:
            if not args.step or (args.operation == "continue-step" and not args.output):
                parser.error("Select --step and, for continuation, a fresh --output.")
            if args.operation == "inspect":
                result = inspect_step(args.step, numerical_run=args.numerical_run)
            else:
                ready = preflight(programs=("target-comparison", "lattice-proposal"), required_capabilities=args.required)
                if ready["status"] != "ready":
                    print(json_text(ready))
                    return 1
                result = continue_completed_step(args.output, step=args.step, launch=make_launcher(), numerical_run=args.numerical_run)
        print(json_text(result))
        return 1 if result.get("status") in {"stage_incomplete", "not_ready"} else 0
    parser = argparse.ArgumentParser(description=__doc__)
    category = parser.add_mutually_exclusive_group(required=True)
    category.add_argument("--category-run")
    category.add_argument("--category-root", help="Existing complete retained category; no worker accounting is invented.")
    for flag in ("proposal-run", "revision"):
        parser.add_argument("--" + flag)
    for flag in ("numerical-run", "comparison-run", "feedback-run"):
        parser.add_argument("--" + flag)
    parser.add_argument("--initial", action="store_true", help="Start the first study from the explicit checked candidate; omit completed-episode inputs.")
    parser.add_argument("--numerical-research", help="Selected question/resources JSON for the first numerical task; declare target_answers. Separate from proposal context.")
    parser.add_argument("--validation", type=int)
    parser.add_argument("--check", action="append", default=[])
    proposal = parser.add_mutually_exclusive_group()
    proposal.add_argument("--proposal-brief", help="With --initial, generate candidates from this brief and select via a frozen lattice proposer response.")
    proposal.add_argument("--proposal-task", help="Existing prepared lattice task, including supplied interpretation and research resources; bind its category to the selected retained result.")
    physical = parser.add_mutually_exclusive_group()
    physical.add_argument("--interpretation", help="With a brief, supply a scoped physical interpretation bound to the exact selected category. Qualification remains with its producer.")
    physical.add_argument("--interpretation-profile", help="With a brief, choose an implemented physical profile. Unavailable predictions remain explicit while research can continue.")
    parser.add_argument("--interpretation-witness", help="With the matrix profile, supply exact JSON metric/twists for this presentation.")
    parser.add_argument("--interpretation-seconds", type=float, help="Explicit native interpretation wall time.")
    parser.add_argument("--proposal-reference", action="append", default=[], metavar="NAME=FILE",
                        help="Explicit initial research or interpretation evidence; no implicit directory access.")
    parser.add_argument("--research-run", action="append", default=[], help="Explicit initial lattice research archive; repeat to register completed runs as one searchable collection.")
    parser.add_argument("--max-check-rounds", type=int, help="Enable bounded independent-context check/feedback routing. Generated checks remain unqualified.")
    parser.add_argument("--max-research-rounds", type=int, help="Shared allocation of fresh research contexts before selection and after candidate/check/numerical feedback. No scientific acceptance threshold.")
    parser.add_argument("--policy", required=True, help="Numerical-side policy; never generated from target feedback.")
    parser.add_argument("--max-rounds", type=int, required=True, help="Additional rounds, not a physical convergence criterion.")
    parser.add_argument("--output", required=True)
    parser.add_argument("--pool", required=True, help="Existing numerical execution pool; every round gets a fresh task-bound connection.")
    parser.add_argument("--memory-capacity-bytes", type=int,
                        help="Optional execution-capacity restriction; defaults to pool capacity, independently of numerical memory priors.")
    parser.add_argument("--threads", type=int, help="Per-call numerical allocation; defaults to the existing numerical thread resolver.")
    parser.add_argument("--review-after-seconds", type=float, required=True)
    parser.add_argument("--successor-revision")
    parser.add_argument("--successor-check", action="append", default=[])
    parser.add_argument("--completed-numerical-run", help="Explicit whole completed next study; reopen exact prepared inputs and continue at comparison without a new solve.")
    parser.add_argument("--previous-numerical-run", help="With --initial, supply original numerical history for the identical selected physical model; the new numerical role still chooses and executes its research.")
    parser.add_argument("--completed-candidate-check-run", help="Explicit whole first check of the initial candidate; require identical prepared inputs and continue at feedback without repeating that check.")
    args = parser.parse_args()
    if (args.category_run is not None) != (args.validation is not None):
        parser.error("Supply --validation only with --category-run.")
    prior = [args.numerical_run, args.comparison_run, args.feedback_run]
    if (args.initial and (any(prior) or args.successor_revision or args.successor_check) or
            not args.initial and not all(prior)):
        parser.error("Use --initial with the checked candidate, or supply all three completed-episode runs.")
    if args.previous_numerical_run and not args.initial:
        parser.error("Use --previous-numerical-run only with --initial.")
    if args.proposal_brief or args.proposal_task:
        if not args.initial or args.proposal_run or args.revision or args.check or not args.max_check_rounds:
            parser.error("A proposal input uses --initial, --max-check-rounds and category selectors only.")
    elif not args.proposal_run or not args.revision or (not args.check and (not args.initial or not args.max_check_rounds)):
        parser.error("Supply an explicit candidate and checks, or enable initial independent check routing.")
    policy = json.loads(Path(args.policy).read_bytes())
    if args.memory_capacity_bytes is not None and args.memory_capacity_bytes <= 0:
        parser.error("An explicit memory capacity must be positive.")

    ready = preflight()
    if ready["status"] != "ready":
        print(json_text(ready))
        return 1
    launch = make_launcher(pool=args.pool, threads=args.threads, memory_bytes=args.memory_capacity_bytes,
                           review_after_seconds=args.review_after_seconds, max_research_rounds=args.max_research_rounds)

    sources = {key: getattr(args, key) for key in (
        "category_run", "validation", "category_root", "proposal_run", "revision", "numerical_run", "comparison_run", "feedback_run")
        if getattr(args, key) is not None}
    if not args.proposal_brief and not args.proposal_task:
        sources["checks"] = args.check
    result = run_loop(args.output, sources=sources, policy=policy,
                      max_rounds=args.max_rounds, launch=launch, successor_revision=args.successor_revision,
                      successor_checks=args.successor_check, completed_numerical_run=args.completed_numerical_run,
                      completed_candidate_check_run=args.completed_candidate_check_run,
                      previous_numerical_run=args.previous_numerical_run,
                      initial=args.initial, max_check_rounds=args.max_check_rounds,
                      numerical_research=json.loads(Path(args.numerical_research).read_bytes()) if args.numerical_research else None,
                      max_research_rounds=args.max_research_rounds,
                      proposal_brief=Path(args.proposal_brief).read_text() if args.proposal_brief else None,
                      proposal_task=args.proposal_task,
                      interpretation=args.interpretation, interpretation_profile=args.interpretation_profile,
                      interpretation_witness=args.interpretation_witness,
                      interpretation_seconds=args.interpretation_seconds,
                      proposal_resources=[(entry.split("=", 1)[0], "reference", entry.split("=", 1)[1])
                                          for entry in args.proposal_reference],
                      research_runs=args.research_run)
    print(json_text(result))
    return 1 if result["status"] == "stage_incomplete" else 0


if __name__ == "__main__":
    raise SystemExit(main())
