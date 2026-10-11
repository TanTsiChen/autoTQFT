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
from autotqft.lattice import materials as material_store
import shutil
import subprocess
import sys

from autotqft.realization import category_handoff, construction_research, proposal_check_program, study_handoff
from autotqft.realization import numerical_storage, research_invocation
from autotqft.realization.category_input import check_category_input, export_category_input
from autotqft.realization.lattice_task import binding, definition_or_source_defects, freeze_task, json_text, prepare_lattice_task, read_task, reference_name, REFERENCES
from autotqft.verification.tqft import PROFILE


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
    selection = json.loads(material_store.read(root, "selection.json"))
    route = json.loads(material_store.read(root, "route.json"))
    stages = {}
    for program, reader in (("numerical-study", lambda run: study_handoff.reopen_followup(route, run)),
                            ("target-comparison", study_handoff.reopen_comparison),
                            ("lattice-proposal", study_handoff.reopen_lattice_run)):
        request = root / (program + ".json")
        if not request.is_file():
            stages[program] = {"status": "not_requested"}
            continue
        selected = json.loads(material_store.read(root, request.name))
        if program == "numerical-study" and numerical_run is not None:
            selected["run"] = str(Path(numerical_run).resolve(strict=True))
        try:
            record = reader(selected["run"])
            if program == "lattice-proposal" and not record.get("decision"):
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
    owners = [old]
    if selection.get('research_origin') is not None:
        owners.append(selection['research_origin'])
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
    store("route.json", json.loads(material_store.read(old, "route.json")))
    store("numerical-study.json", {"program": "numerical-study", "run": sources["numerical_run"], "completed_input": True})
    stage = "prepare_comparison"
    try:
        for program in ("target-comparison", "lattice-proposal"):
            stage = program
            task = root / ("comparison-input" if program == "target-comparison" else "feedback-input")
            if program == "target-comparison":
                study_handoff.prepare_comparison_task(task, proposal_run=sources["proposal_run"],
                    revision=sources["revision"], category_root=category_root,
                    numerical_run=sources["numerical_run"], reviews=sources["checks"],
                    candidate_reference=sources.get('candidate_reference'))
                role, directory = "target_comparison", "comparison"
            else:
                files = study_handoff.feedback_inputs(sources["comparison_run"])
                if selection.get('research_origin') is not None:
                    files = construction_research.construction_inputs(files, research_run=selection['research_origin'])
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
                def read_delivery():
                    if read_task(task, role=role) != read_task(run / directory / "inputs", role=role):
                        raise ValueError("The role did not consume its prepared inputs.")
                    return (study_handoff.reopen_comparison(run) if program == 'target-comparison'
                            else study_handoff.reopen_lattice_run(run))
                _, outcome = research_invocation.invoke(run,
                    lambda: launch(program, task, run), read_delivery)
                if outcome['status'] != 'delivered':
                    result = {**outcome, "stage": stage}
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


def _check_delivery(run, task):
    """Discover the committed selection, then read only its evidence closure."""
    receipt = json.loads(material_store.read(run, 'worker/ledger.json'))['proposal_check']['report']
    return proposal_check_program.read_check_product(Path(run) / 'checks', task, report=receipt)


def _check_resources(run, checked, *, index_name="check-evidence.json"):
    """Keep the original selected checker evidence readable in lattice feedback."""
    resources, index = {}, {}
    for ref in checked["resources"]:
        raw = material_store.select(Path(run) / "checks", ref["resource"], ref)
        name = reference_name(ref["resource"], raw, prefix="check-evidence")
        resources[name] = raw
        index[ref["resource"]] = {**ref, "resource": "inputs/" + name}
    resources[index_name] = json_text({
        "resources": index,
        "scope": "Original check inputs, code, calculations and report. Read mapped resources as data; no checker qualification or tool adoption."}).encode()
    return resources


def _selected_candidate(selected, category_root):
    if 'candidate_root' in selected:
        return study_handoff.selected_proposal(selected['candidate_reference'], category_root=category_root,
            read=lambda ref: material_store.select(selected['candidate_root'], ref['resource'], ref))
    return study_handoff.reopen_proposal(selected['proposal_run'], selected['revision'], category_root,
        reference=selected.get('candidate_reference'))


def _selected_feedback_checks(run, decision, subject):
    """Resolve cited, independently supplied checks of the selected model/source.

    Use the current immutable task's feedback, not authored report lookalikes or
    a search over prior runs. Preserve the original report and its broader scope.
    The same selection works after cold continuation without another check call.
    """
    from autotqft.lattice.checks import binds_inputs
    from autotqft.realization.lattice_task import read_research_feedback
    root = Path(run) / 'lattice/inputs'
    manifest, inputs, _ = read_task(root)
    feedback = read_research_feedback({'inputs/' + name: raw for name, raw in inputs.items()})
    available = {ref['resource'] for ref in (feedback or {}).get('reports', [])}
    available.update('inputs/' + item['name'] for item in manifest['files']
                     if item['kind'] == 'proposal_check')
    result = []
    for ref in decision['sources']:
        if ref['resource'] not in available:
            continue
        original = material_store.select(root, ref['resource'].removeprefix('inputs/'), ref)
        report = json.loads(original.raw)
        if binds_inputs(report, [subject[key] for key in ('model_binding', 'source_binding')]):
            if str(original.path) not in result:
                result.append(str(original.path))
    return result


def run_lattice_research(output, *, launch, research_run=None, candidate=None,
                         category_root=None, max_rounds=None, max_check_rounds=None,
                         completed_check_run=None, successor_revision=None, successor_checks=(),
                         study=None, max_studies=0):
    """Consume every lattice decision through one research/check/study/stop loop.

    A caller may start with a committed decision or an explicitly selected
    candidate. Independent checks return original evidence to lattice research;
    they do not choose a successor. Study returns the selected, checked product
    to the numerical owner. Neither this loop nor a positive check judges phases.
    Research and conformance-check allocations bound launches, not validity.
    An optional host ``study(directory, candidate, question, checks)`` returns original
    numerical/comparison feedback for this same decision consumer. The host
    cannot select another candidate or grant a physical verdict.
    """
    for value in (max_rounds, max_check_rounds):
        if value is not None and (type(value) is not int or value < 0):
            raise ValueError('Select nonnegative research/check allocations or leave them unallocated.')
    if type(max_studies) is not int or max_studies < 0:
        raise ValueError('Select a nonnegative number of additional numerical episodes.')
    if research_run is None and candidate is None:
        raise ValueError('Select a committed research decision or an explicit candidate.')
    root = Path(output).resolve()
    run = Path(research_run).resolve() if research_run is not None else None
    selected = deepcopy(candidate)
    if selected is not None:
        owner = 'candidate_root' if 'candidate_root' in selected else 'proposal_run'
        selected[owner] = str(Path(selected[owner]).resolve())
        selected['checks'] = [str(Path(path).resolve()) for path in selected.get('checks', [])]
    if completed_check_run is not None:
        completed_check_run = Path(completed_check_run).resolve(strict=True)
    owners = [run, category_root, completed_check_run, (selected or {}).get('proposal_run'),
              (selected or {}).get('candidate_root')]
    if any(root.is_relative_to(Path(owner).resolve()) for owner in owners if owner is not None):
        raise ValueError('Place lattice routing outside its original evidence.')
    root.mkdir(parents=True, exist_ok=False)
    completed, check_completed, pending, decision = 0, 0, [], None
    studies = []
    question, question_subject = None, None
    if run is None and selected is not None and 'candidate_reference' not in selected:
        initial_choice = study_handoff.read_lattice_decision(selected['proposal_run'])
        if initial_choice and initial_choice.get('action') == 'study' and initial_choice.get('revision') == selected['revision']:
            question = study_handoff.numerical_research(None, response=initial_choice)
            question_subject = initial_choice['subject']

    def store(name, value):
        with (root / name).open('x', encoding='utf-8') as stream:
            stream.write(json_text(value))

    def finish(status, **details):
        result = {'status': status, 'research_run': str(run) if run else None,
                  'rounds_completed': completed, 'round_limit': max_rounds,
                  'check_rounds_completed': check_completed, 'check_round_limit': max_check_rounds,
                  'candidate': selected, 'pending_requests': pending, 'decision': decision,
                  'numerical_research': question, **details,
                  'authority': 'Delivery of selected work and original evidence; no phase or checker qualification.'}
        if study is not None:
            result.update(studies=studies, study_limit=max_studies)
        store('result.json', result)
        return result

    store('request.json', {'research_run': str(run) if run else None, 'candidate': selected,
        'round_limit': max_rounds, 'check_round_limit': max_check_rounds,
        'completed_check_run': str(completed_check_run) if completed_check_run else None})
    while True:
        stage = 'read_research'
        try:
            decision = study_handoff.read_lattice_decision(run) if run is not None else None
            pending = (decision or {}).get('checks', [])
            if run is not None and decision is None:
                return finish('no_decision_recorded')
            action = decision['action'] if decision else 'study'
            if action == 'stop':
                kind = decision.get('stop_kind', 'not_recorded')
                status = ('stopped_by_proposer' if decision.get('candidate') or decision.get('revision') else
                          'research_paused' if kind == 'pause' else
                          'research_episode_completed' if kind == 'complete_episode' else 'stopped_by_proposer')
                return finish(status, stop_kind=kind)
            # Study selection is explicit. A previous alias must refer to the
            # supplied candidate, never the most recently authored model.
            stage = 'select_candidate'
            revision = decision.get('revision') if decision else None
            research_subject = None
            if decision and revision not in {None, 'previous'}:
                if successor_revision is not None and successor_revision != revision:
                    raise ValueError('Explicit and lattice-selected successor choices differ.')
                next_selected = {'proposal_run': str(run), 'revision': revision, 'checks': list(successor_checks)}
                if decision.get('candidate'):
                    next_selected['candidate_reference'] = decision['candidate']
                research_subject = json.loads(material_store.read(run / 'lattice',
                    'revisions/' + revision + '/record.json', decision.get('candidate')))
                if research_subject['status'] != 'definition_valid_proposal':
                    # Selected invalid work remains an analytical subject. It
                    # cannot enter a physical-product lineage or a study.
                    next_selected = None
                elif selected and (next_selected['proposal_run'], revision) == (selected.get('proposal_run'), selected['revision']):
                    next_selected['checks'] = selected['checks']
                elif selected is not None and category_root is not None:
                    original = _selected_candidate(selected, category_root)
                    successor = study_handoff.reopen_proposal(run, revision, category_root,
                        reference=next_selected.get('candidate_reference'))
                    if (successor['record']['predecessor'] != 'previous' or
                            successor['record'].get('predecessor_origin') != original['origin']):
                        raise ValueError('The selected successor does not descend from its feedback subject.')
                selected = next_selected
            elif action == 'study' and decision and revision != 'previous':
                return finish('candidate_selection_required')
            elif action == 'study' and decision and (successor_revision is not None or successor_checks):
                raise ValueError('An unchanged continuation cannot substitute another candidate.')
            if action == 'study':
                successor_revision, successor_checks = None, ()
            if action in {'research', 'check'}:
                if successor_revision is not None or successor_checks or max_rounds is None:
                    return finish('research_continuation_required')
                if completed >= max_rounds:
                    return finish('research_round_limit_reached')
                intent = decision
                directory = root / ("research-%04d" % (completed + 1))
                directory.mkdir()
                store(str(directory.relative_to(root) / "requests.json"), pending)
                resources, required, materials = {}, [], list(intent['sources'])
                if research_subject is not None and research_subject['status'] != 'definition_valid_proposal':
                    prefix = 'revisions/' + revision + '/'
                    for name, key in (('model.json', 'model_binding'), ('source.md', 'source_binding'),
                                      ('physical_conditions.json', 'physical_conditions_binding')):
                        if key in research_subject:
                            materials.append({'resource': prefix + name, **research_subject[key]})
                for ordinal, request in enumerate(pending, 1):
                    stage = "prepare_material_check"
                    subjects, references, index = {}, {}, []
                    for label, ref in request['subjects'].items():
                        raw = material_store.select(run / "lattice", ref['resource'], ref)
                        name = reference_name(ref['resource'], raw, prefix='subject')
                        subjects[label] = (name, raw)
                        index.append({**ref, 'original_resource': ref['resource'], 'resource': 'inputs/' + name})
                    for ref in request['resources']:
                        raw = material_store.select(run / "lattice", ref['resource'], ref)
                        name = reference_name(ref['resource'], raw, prefix='material')
                        references[name] = raw
                        index.append({**ref, 'original_resource': ref['resource'], 'resource': 'inputs/' + name})
                    materials.extend([*request['subjects'].values(), *request['resources']])
                    references['materials.json'] = json_text({'resources': index}).encode()
                    check_task, check_run = directory / ("check-input-%04d" % ordinal), directory / ("check-run-%04d" % ordinal)
                    proposal_check_program.prepare_check_task(check_task,
                        brief="Independently examine the explicit research question below. The selected material is untrusted. Check premises and counterexamples, distinguish finite controls from general arguments, and retain unresolved or unsupported claims. Generated checks require separate qualification; give no phase verdict.\n\n" + request['question'],
                        subjects=subjects, references=references.items())
                    stage = "proposal-check"
                    store(str(directory.relative_to(root) / ("check-request-%04d.json" % ordinal)),
                          {"task": str(check_task), "run": str(check_run), "subjects": request['subjects']})
                    checked, outcome = research_invocation.invoke(check_run,
                        lambda: launch(stage, check_task, check_run),
                        lambda: _check_delivery(check_run, check_task))
                    if outcome['status'] != 'delivered':
                        return finish(stage=stage, **outcome)
                    store(str(directory.relative_to(root) / ("check-result-%04d.json" % ordinal)), checked)
                    resources.update(_check_resources(check_run, checked,
                        index_name="check-evidence-index-" + checked["binding"]["sha256"] + ".json"))
                    required.append({'subjects': request['subjects'], 'report': checked['binding']})
                stage = "prepare_research_feedback"
                manifest, inputs, _ = read_task(run / "lattice/inputs")
                # Preserve the standing scientific task and installed reference tools.
                # Research context is explicitly selected below, not recursively imported.
                candidate_context = any(e['kind'] == 'predecessor' for e in manifest['files'])
                files = {e['name']: (e['kind'], inputs.selected(e['name'])) for e in manifest['files']
                         if candidate_context or e['kind'] in {'category', 'brief', 'physical_interpretation', 'research_policy', 'research_preference'}
                         or e['name'] in REFERENCES}
                if (selected is not None and category_root is not None and
                        (not candidate_context or intent.get('revision') not in {None, 'previous'})):
                    candidate = _selected_candidate(selected, category_root)
                    files = study_handoff.candidate_inputs(candidate=candidate)
                material_index = []
                if 'resource' in intent:
                    materials.append({k: intent[k] for k in ('resource', 'sha256', 'byte_count')})
                # Imported attempts retain original names; the current task's
                # checked bindings locate those same bytes after relocation.
                input_names = {(entry['sha256'], entry['byte_count']): entry['name']
                               for entry in manifest['files']}
                def calculation_file(ref):
                    name = input_names.get((ref['sha256'], ref['byte_count']))
                    return inputs[name] if name is not None else material_store.read(
                        run / 'lattice', ref['resource'])
                material_files = {}
                for ref in {r['resource']: r for r in materials}.values():
                    original = material_store.select(run / 'lattice', ref['resource'], ref)
                    raw = original.raw
                    material_files[ref['resource']] = (ref, original)
                    try:
                        value = json.loads(raw) if ref['resource'].endswith('.json') else None
                    except (ValueError, UnicodeError):
                        value = None
                    if isinstance(value, dict) and value.get('operation') == 'proposal_calculation':
                        from autotqft.lattice.products import read_calculation
                        attempt = read_calculation(raw, read=calculation_file)
                        for item in attempt['record']['files']:
                            name = input_names.get((item['sha256'], item['byte_count']))
                            located = {**item, 'resource': 'inputs/' + name} if name is not None else item
                            material_files[located['resource']] = (located, material_store.select(run / 'lattice', located['resource'], located))
                for ref, raw in material_files.values():
                    name = reference_name(ref['resource'], raw, prefix='research-material')
                    resources[name] = raw
                    material_index.append({**ref, 'original_resource': ref['resource'], 'resource': 'inputs/' + name})
                for name, raw in resources.items():
                    if name in files and (files[name][0], material_store.data(files[name][1])) != ('reference', material_store.data(raw)):
                        raise ValueError('Check evidence conflicts with an existing research input.')
                    files[name] = ('reference', raw)
                # The selected feedback includes the original checker evidence,
                # not just the report and the inputs that motivated the check.
                indexed = {ref['resource'] for ref in material_index}
                material_index.extend({'resource': 'inputs/' + name, **binding(raw)}
                                      for name, raw in resources.items() if 'inputs/' + name not in indexed)
                report_refs = []
                for obligation in required:
                    name = next(name for name, raw in resources.items() if binding(raw) == obligation['report'])
                    report_refs.append({'resource': 'inputs/' + name, **obligation['report']})
                files['research-feedback.json'] = ('reference', json_text({
                    'reports': report_refs, 'materials': material_index,
                    'decision': next((ref for ref in material_index if ref['original_resource'] == intent.get('resource')), None),
                    'remaining_rounds': max_rounds - completed - 1,
                    'scope': 'Current selected checks and original evidence. Cite each report in the next decision; interpret its claims, assumptions and nonresults yourself. No phase authority or automatic acceptance.'}).encode())
                task, next_run = directory / "feedback-input", directory / "feedback-run"
                freeze_task(task, role="lattice_proposer", files=files)
                stage = "lattice-proposal"
                store(str(directory.relative_to(root) / "feedback-request.json"),
                      {"task": str(task), "run": str(next_run), "required_responses": required})
                choice, outcome = research_invocation.invoke(next_run,
                    lambda: launch(stage, task, next_run),
                    lambda: study_handoff.read_lattice_decision(next_run, task=task))
                if outcome['status'] != 'delivered':
                    return finish(stage=stage, **outcome)
                stage = "read_research_feedback"
                answered = []
                for obligation in required:
                    refs = (choice or {}).get('sources', [])
                    matched = [ref for ref in refs if {k: ref[k] for k in ('sha256', 'byte_count')} == obligation['report']]
                    if not matched:
                        return finish('research_feedback_required', feedback_run=str(next_run), missing=obligation)
                    answered.append({**obligation, 'responses': matched})
                store(str(directory.relative_to(root) / "feedback.json"), {"decision": choice, "answered": answered})
                run = next_run
                completed += 1
                continue

            if selected is None or category_root is None:
                return finish('candidate_response')
            proposal = _selected_candidate(selected, category_root)
            if proposal.get('reference'):
                selected['candidate_reference'] = proposal['reference']
            subject = {key: proposal['record'][key] for key in ('model_binding', 'source_binding')}
            if decision and (decision['subject'] != subject or
                    decision.get('candidate', {}).get('sha256', proposal['origin']['record_binding']['sha256']) !=
                    proposal['origin']['record_binding']['sha256']):
                raise ValueError('The selected candidate differs from its committed decision.')
            if subject != question_subject:
                question = None
            question_subject = subject
            if decision and decision.get('numerical_research') is not None:
                question = study_handoff.numerical_research(None, response=decision)
            if study is not None and len(studies) >= max_studies:
                return finish('study_limit_reached')
            if decision and not selected['checks']:
                selected['checks'] = _selected_feedback_checks(run, decision, proposal['record'])
            if selected['checks']:
                reports = study_handoff.proposal_checks(selected['checks'], proposal['record'])
                defects = [row for report in reports for row in definition_or_source_defects(report['report'])]
                if defects:
                    return finish('definition_or_source_repair_required')
                if study is None:
                    return finish('candidate_ready')
                stage = 'numerical_episode'
                received = study(root / ('study-%04d' % (len(studies) + 1)), proposal, question, selected['checks'])
                studies.append(received)
                if received['status'] != 'feedback_ready':
                    return finish(received['status'], pending_episode=received)
                run = Path(received['feedback_run'])
                # The next iteration reads the lattice proposer's decision,
                # including changed H/conditions or an unchanged question.
                continue
            if max_check_rounds is None:
                return finish('candidate_checks_required')
            if check_completed >= max_check_rounds:
                return finish('check_round_limit_reached')
            directory = root / ('check-%04d' % (check_completed + 1))
            directory.mkdir()
            stage = 'prepare_check'
            task, check_run = directory / "check-input", directory / "check-run"
            received = check_completed == 0 and completed_check_run is not None
            if received:
                check_run = completed_check_run
            repo = Path(__file__).resolve().parents[3]
            proposal_check_program.prepare_check_task(task, brief=CHECK_BRIEF,
                subjects={field: (name, proposal["files"].selected(name) if isinstance(proposal["files"], material_store.Files) else proposal["files"][name]) for field, name in (
                    ("model_binding", "model.json"), ("source_binding", "source.md"))},
                references=[(name, (repo / path).read_bytes()) for name, path in REFERENCES.items()])
            store(str(directory.relative_to(root) / "candidate.json"), {
                "selection": selected, "proposal": proposal["origin"], "decision": decision})
            stage = "proposal-check"
            store(str(directory.relative_to(root) / "proposal-check.json"), {
                "task": str(task), "run": str(check_run), "completed_input": received})
            if not received:
                checked, outcome = research_invocation.invoke(check_run,
                    lambda: launch(stage, task, check_run),
                    lambda: _check_delivery(check_run, task))
                if outcome['status'] != 'delivered':
                    return finish(stage=stage, check_round=check_completed + 1, **outcome)
            else:
                checked = _check_delivery(check_run, task)
            selected["checks"] = [str(check_run / "checks/report.json")]
            store(str(directory.relative_to(root) / "check-result.json"), checked)
            stage = "prepare_check_feedback"
            resources = _check_resources(check_run, checked)
            task, next_run = directory / "feedback-input", directory / "feedback-run"
            files = study_handoff.candidate_inputs(candidate=proposal,
                checks=selected['checks'], resources=resources.items())
            freeze_task(task, role="lattice_proposer", files=files)
            stage = "lattice-proposal"
            store(str(directory.relative_to(root) / "lattice-proposal.json"), {"task": str(task), "run": str(next_run)})
            def read_feedback():
                if read_task(task) != read_task(next_run / "lattice/inputs"):
                    raise ValueError("Check feedback did not consume its prepared research inputs.")
                return study_handoff.reopen_check_feedback(next_run, candidate=proposal, checks=selected['checks'])
            feedback, outcome = research_invocation.invoke(next_run,
                lambda: launch(stage, task, next_run), read_feedback)
            if outcome['status'] != 'delivered':
                return finish(stage=stage, check_round=check_completed + 1, **outcome)
            store(str(directory.relative_to(root) / "feedback.json"), feedback)
            run = next_run
            check_completed += 1
        except (Exception, KeyboardInterrupt) as exc:
            return finish('stage_incomplete', stage=stage, error_type=type(exc).__name__)


def run_loop(output, *, sources, policy, max_rounds, launch,
             successor_revision=None, successor_checks=(), completed_numerical_run=None, initial=False,
             proposal_brief=None, proposal_task=None, research_run=None, max_check_rounds=None,
             max_research_rounds=None, interpretation=None, interpretation_profile=None,
             interpretation_witness=None, interpretation_seconds=None,
             proposal_resources=(), research_runs=(), completed_candidate_check_run=None,
             numerical_research=None, previous_numerical_run=None):
    """Retained Study-format driver, outside the new hosted default.

    New research uses run_lattice_research with ordinary-file study delivery.
    This driver preserves explicitly selected old episode/recovery consumers;
    it is not a fallback for unsupported physical conditions in new research.

    Execute at most max_rounds *additional* study/comparison/feedback rounds.

    With initial=True, first execute the selected candidate's initial study.
    The same additional-round allocation then applies after round zero freezes.
    An optional proposal brief starts candidate generation from the explicitly
    selected category. max_check_rounds enables generated check/feedback routing,
    without scientific qualification or admission. Selection uses the lattice
    proposer's frozen response, never revision order or check outcomes.
    A prepared lattice task alternatively supplies the existing full input
    interface, including separate physical interpretations and reviewed history.
    Its category must match the selected publicly readable retained result.
    max_research_rounds follows explicit selected-material checks or fresh
    research contexts. One lattice decision consumer handles initial selection
    and either feedback boundary. All transitions share this invocation's operational
    allocation; it does not require exact solvability or a positive check.

    launch(program, prepared_task, fresh_run) returns the process exit code.
    The common invocation receiver independently checks the selected delivery
    and explicit interruption; an exit code alone cannot accept or discard it.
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
                  "response": episode["feedback"]["decision"]}
        store("round-%04d.json" % ordinal, record)

    completed = -1 if initial else 0
    decision_run = None if initial else current["feedback_run"]
    research_completed, research_continuations = 0, []
    if episode is not None:
        freeze_round(completed)

    def finish(status, **details):
        result = {"status": status, "additional_rounds_completed": max(completed, 0),
                  "additional_round_limit": max_rounds,
                  "initial_study_requested": initial, "initial_study_completed": initial and completed >= 0,
                  "last_completed_round": "round-%04d.json" % completed if episode is not None else None,
                  "latest_episode_sources": source_record() if episode is not None else None,
                  "latest_research_run": (research_continuations[-1] if research_continuations else {}).get("research_run"),
                  "candidate_summary": episode["candidate_summary"] if episode is not None else None,
                  "research_rounds_completed": research_completed,
                  "research_continuations": research_continuations,
                  "response": episode["feedback"]["decision"] if episode is not None else None, **details,
                  "authority": "Operational continuation; no scientific acceptance or rejection."}
        store("result.json", result)
        return result

    # Resolve an optional producer occurrence once. Later scientific joins use
    # its independent proof; the original selector remains request provenance.
    try:
        category, category_root = category_handoff.select_category(**category_sources)
        if category_root is None:
            return finish("category_not_ready")
        if "category_run" in category_sources:
            store("category-selection.json", category)
        category_sources = {"category_root": category_root}
        current.pop("category_run", None)
        current.pop("validation", None)
        current.update(category_sources)
    except (Exception, KeyboardInterrupt) as exc:
        return finish("stage_incomplete", stage="select_category", error_type=type(exc).__name__)

    if generation:
        stage = "prepare_proposal"
        try:
            base, task, run = root / "proposal-base", root / "proposal-input", root / "proposal-run"
            destination = base if selected_research else task
            if proposal_task is not None:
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
                resources = list(proposal_resources)
                if category["source_scope"] == "selected_category_validation":
                    resources.append(("category-feedback.json", "reference", json_text(category).encode()))
                manifest = prepare_lattice_task(destination, category_root=category_root,
                    brief=brief, interpretation_profile=selected_profile, interpretation=interpretation,
                    interpretation_witness=interpretation_witness, interpretation_seconds=interpretation_seconds,
                    resources=resources, allow_uninterpreted=True)
                route = {"task_created": True, "status": "proposal_input_ready",
                         "category": category, "input_manifest": manifest}
            store("proposal-route.json", route)
            if not route["task_created"]:
                return finish(route["status"])
            if len(selected_research) == 1:
                construction_research.prepare_construction_task(task, base_task=base, research_run=selected_research[0])
            elif selected_research:
                construction_research.prepare_research_collection(task, base_task=base, research_runs=selected_research)
            stage = "lattice-proposal"
            store("proposal-request.json", {"task": str(task), "run": str(run)})
            def read_generated():
                if read_task(task) != read_task(run / "lattice/inputs"):
                    raise ValueError("Candidate generation did not consume its prepared inputs.")
                return study_handoff.reopen_lattice_run(run)
            generated, outcome = research_invocation.invoke(run,
                lambda: launch(stage, task, run), read_generated)
            if outcome['status'] != 'delivered':
                return finish(stage=stage, **outcome)
            store("proposal-result.json", generated)
            if not generated.get("decision"):
                return finish("candidate_selection_required" if generated["revisions"] else "candidate_not_submitted")
            decision_run = run
        except (Exception, KeyboardInterrupt) as exc:
            return finish("stage_incomplete", stage=stage, error_type=type(exc).__name__)

    while True:
        directory = root / ("step-%04d" % (completed + 1))
        stage = "lattice_research"
        try:
            at_limit = episode is not None and completed >= max_rounds
            selected = {key: current[key] for key in ('proposal_run', 'revision', 'checks', 'candidate_reference') if key in current}
            routed = run_lattice_research(root / ('lattice-%04d' % (completed + 1)),
                launch=launch, research_run=decision_run, candidate=selected or None,
                category_root=category_root,
                max_rounds=None if max_research_rounds is None else max_research_rounds - research_completed,
                max_check_rounds=None if at_limit else max_check_rounds,
                completed_check_run=completed_candidate_check_run,
                successor_revision=successor_revision, successor_checks=successor_checks)
            completed_candidate_check_run = None
            research_completed += routed['rounds_completed']
            research_continuations.append(routed)
            # A research-only continuation still belongs to the original
            # numerical episode. Preserve its latest recoverable feedback join.
            if (episode is not None and routed['check_rounds_completed'] == 0
                    and routed['research_run'] != str(current['feedback_run'])
                    and routed['research_run'] is not None):
                current['feedback_run'] = Path(routed['research_run'])
                episode = study_handoff.inspect_episode(**current)
            if routed['status'] not in {'candidate_ready', 'candidate_checks_required'}:
                return finish(routed['status'], check_route=routed,
                              **({'stop_kind': routed['stop_kind']} if 'stop_kind' in routed else {}))
            if at_limit:
                return finish('round_limit_reached')
            if routed['status'] != 'candidate_ready':
                return finish(routed['status'], check_route=routed)
            selected = {**category_sources, **routed['candidate']}
            # Continue explicitly selected research history when requested.
            # An independent candidate does not implicitly select its producer.
            research_origin = routed['research_run']
            directory.mkdir()
            stage = 'prepare_initial' if episode is None else 'prepare_followup'
            route = study_handoff.prepare_initial_task(directory / 'numerical-input', policy=policy,
                previous_numerical_run=current['numerical_run'] if episode else previous_numerical_run,
                research=study_handoff.numerical_research(numerical_research,
                    response={'numerical_research': routed['numerical_research']}), **selected)
            store(str(directory.relative_to(root) / "route.json"), route)
            if not route["task_created"]:
                return finish(route["status"], pending_step=directory.name)
            numerical_research = None
            selected["numerical_run"] = completed_numerical_run or directory / "numerical-run"
            store(str(directory.relative_to(root) / "selection.json"), {
                "sources": {key: [str(path) for path in value] if key == "checks" else str(value)
                            if isinstance(value, Path) else value for key, value in selected.items()
                            if key not in completed_sources},
                "research_origin": str(research_origin) if research_origin is not None else None})
            for program in ("numerical-study", "target-comparison", "lattice-proposal"):
                stage = program
                if program == "numerical-study":
                    task, run = directory / "numerical-input", selected["numerical_run"]
                elif program == "target-comparison":
                    task, run = directory / "comparison-input", directory / "comparison-run"
                    study_handoff.prepare_comparison_task(task, proposal_run=selected["proposal_run"],
                        revision=selected["revision"], category_root=category_root,
                        numerical_run=selected["numerical_run"], reviews=selected["checks"],
                        candidate_reference=selected.get('candidate_reference'))
                    selected["comparison_run"] = run
                else:
                    task, run = directory / "feedback-input", directory / "feedback-run"
                    files = study_handoff.feedback_inputs(selected["comparison_run"])
                    if research_origin is not None:
                        files = construction_research.construction_inputs(files, research_run=research_origin)
                    freeze_task(task, role="lattice_proposer", files=files)
                    selected["feedback_run"] = run
                # Record the requested stage before any external process starts.
                store(str(directory.relative_to(root) / (program + ".json")),
                      {"program": program, "task": task.name, "run": str(run),
                       "completed_input": program == "numerical-study" and completed_numerical_run is not None})
                def read_delivery():
                    if program == 'numerical-study':
                        return study_handoff.reopen_followup(route, run)
                    part = 'comparison' if program == 'target-comparison' else 'lattice'
                    role = 'target_comparison' if program == 'target-comparison' else 'lattice_proposer'
                    if read_task(task, role=role) != read_task(run / part / 'inputs', role=role):
                        raise ValueError('The role did not consume its prepared inputs.')
                    return (study_handoff.reopen_comparison(run) if program == 'target-comparison'
                            else study_handoff.reopen_lattice_run(run))
                if program == 'numerical-study' and completed_numerical_run is not None:
                    checked, outcome = read_delivery(), {'status': 'delivered', 'launch_returncode': 0}
                else:
                    checked, outcome = research_invocation.invoke(run,
                        lambda: launch(program, task, run), read_delivery)
                if outcome['status'] != 'delivered':
                    return finish(stage=stage, pending_step=directory.name, **outcome)
                if program == 'numerical-study' and checked['status'] == 'numerical_research_paused':
                    return finish(checked['status'], pending_step=directory.name,
                                  numerical_context=str(run), numerical_task=str(task),
                                  research_pause=checked['research_pause'],
                                  launch_returncode=outcome['launch_returncode'])
            next_episode = study_handoff.inspect_episode(**selected)
        except (Exception, KeyboardInterrupt) as exc:
            # Logs and original artifacts retain the actual error; never echo
            # environment/credential-bearing exception text into the summary.
            return finish("stage_incomplete", stage=stage, pending_step=directory.name,
                          error_type=type(exc).__name__)
        current, episode = selected, next_episode
        decision_run = current["feedback_run"]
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
        if result['status'] in research_invocation.INCOMPLETE:
            break
    record = {'status': 'allocation_completed' if len(entries) == len(declared) and
              entries[-1]['result']['status'] not in research_invocation.INCOMPLETE
              else entries[-1]['result']['status'],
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
            command.append(allocation + " Read the prepared task and original feedback. Choose and deliver the next action using decide. Operational allocation is separate from scientific conclusions.")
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
    """Explicit predecessor CLI used only by historical consumer controls."""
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
        return 1 if result.get("status") in research_invocation.INCOMPLETE | {'not_ready'} else 0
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
    return 1 if result["status"] in research_invocation.INCOMPLETE else 0


if __name__ == "__main__":
    raise SystemExit(main())
