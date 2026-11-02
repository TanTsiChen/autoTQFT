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
import time

from autotqft.execution.grants import time_allocation as checked_allocation

from autotqft.realization import category_handoff, construction_research, proposal_check_program, study_handoff
from autotqft.realization import numerical_storage, research_invocation
from autotqft.realization.lattice_task import binding, candidate_check_subjects, definition_or_source_defects, freeze_task, json_text, read_task, reference_name, task_context, REFERENCES, STANDING_CONTEXT


CHECK_BRIEF = """Check the supplied microscopic model and source formula independently.
Inspect definition and transcription fidelity, physical constraints, and the
actual optional mechanism claims. Preserve finite scope, failures and nonresults.
Exact solvability, commuting terms and translation symmetry are not prerequisites.
No category target is supplied by the router. Claims in source.md are untrusted
claims, not desired answers. Return a scoped report and retain its actual evidence.
Generated checks require separate scientific qualification; no phase verdict.
"""


def preflight(*, programs=("lattice-proposal", "proposal-check", "target-comparison"),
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
            roles[name] = {"available": False, **research_invocation.failure_details(exc)}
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
            stages[program] = {"status": "not_frozen", "run": selected["run"],
                               **research_invocation.failure_details(exc)}
    return {"selection": selection, "stages": stages,
            "can_continue_after_numerics": stages["numerical-study"]["status"] == "frozen",
            "scope": "Read-only stage inspection. Unfinished numerical jobs remain with their existing executor; no resubmission or solver-state resume."}


def continue_completed_step(output, *, step, launch, numerical_run=None):
    """Continue downstream of one whole frozen study without submitting jobs.

    Reuse matching completed comparison/feedback artifacts at their original
    locations. A new output root retains any replacement role after an incomplete
    attempt. Further research uses the ordinary-file research host, outside this retained consumer.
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
        result = {"status": "stage_incomplete", "stage": stage,
                  **research_invocation.failure_details(exc)}
    store("result.json", result)
    return result


def _check_delivery(run, task):
    """Discover the committed selection, then read only its evidence closure."""
    receipt = json.loads(material_store.read(run, 'worker/ledger.json'))['proposal_check']['report']
    if receipt is None:
        return None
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


def _research_materials(run, references):
    """Select cited originals and calculation files, without copying run history."""
    manifest, inputs, _ = read_task(Path(run) / 'lattice/inputs')
    input_names = {(entry['sha256'], entry['byte_count']): entry['name']
                   for entry in manifest['files']}
    def calculation_file(ref):
        name = input_names.get((ref['sha256'], ref['byte_count']))
        return inputs[name] if name is not None else material_store.read(
            Path(run) / 'lattice', ref['resource'])
    selected = {}
    for ref in {r['resource']: r for r in references}.values():
        original = material_store.select(Path(run) / 'lattice', ref['resource'], ref)
        selected[ref['resource']] = (ref, original)
        try:
            value = json.loads(original.raw) if ref['resource'].endswith('.json') else None
        except (ValueError, UnicodeError):
            value = None
        if isinstance(value, dict) and value.get('operation') in {'proposal_calculation', 'research_note'}:
            if value['operation'] == 'proposal_calculation':
                from autotqft.lattice.products import read_calculation
                value = read_calculation(original.raw, read=calculation_file)['record']
            for item in value['files']:
                name = input_names.get((item['sha256'], item['byte_count']))
                located = {**item, 'resource': 'inputs/' + name} if name is not None else item
                selected[located['resource']] = (located, material_store.select(
                    Path(run) / 'lattice', located['resource'], located))
    resources, index = {}, []
    for ref, raw in selected.values():
        name = reference_name(ref['resource'], raw, prefix='research-material')
        resources[name] = raw
        index.append({**ref, 'original_resource': ref['resource'], 'resource': 'inputs/' + name})
    return resources, index


def _repair_questions(reports):
    """Name outstanding checks explicitly; identifiers are local to this task."""
    return [{'id': 'repair-%04d' % (index + 1), 'report': report['binding'],
             'check_id': row['id'], 'area': row['area'], 'claim': row['claim'],
             'scope': row['scope'], 'findings': row['findings']}
            for index, (report, row) in enumerate(
                (report, row) for report in reports
                for row in definition_or_source_defects(report['report']))]


REPAIR_BRIEF = """The selected study still has outstanding definition/source checks.
Read repair-questions.json and the original reports and evidence. Correct the
actual failed subject: a derivation-only repair need not change the Hamiltonian.
A response note alone does not close an independent check. Use check with the
model, source and corrected material as subjects to reexamine these failures;
or submit an actual physical/source correction, investigate further, or stop.
Unresolved or unsupported checks are not physical refutations. Do not repeat a
study request as if its outstanding checks had already been resolved.
"""

RECHECK_BRIEF = """Also independently assess every item in repair-questions.json
against the current supplied subjects. For each item, return a subject_claim
row with its listed id and area. Its claim is whether the current material
resolves that recorded failure, not whether the original false claim was true.
Preserve failed, unresolved, unsupported or implementation_failure outcomes
when appropriate. Only a demonstrated correction or refutation of the original
finding passes; a proposer response is not verification. Keep any new failures
and all remaining limitations. These rows close only their scoped questions,
not a phase verdict or qualification of the checker itself.
"""


def _repairs_answered(report, questions):
    """A replacement preserves each failure or explicitly resolves it."""
    rows = {row['id']: row for row in report['checks']}
    return all((row := rows.get(item['id'])) is not None
               and row.get('role') == 'subject_claim' and row['area'] == item['area']
               and row['status'] in {'passed', 'failed'} for item in questions)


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
                         study=None, max_studies=0, receive=None,
                         question=None, question_subject=None, time_allocation=None):
    """Consume every lattice decision through one research/check/study/stop loop.

    A caller may start with a committed decision or an explicitly selected
    candidate. Independent checks return original evidence to lattice research;
    they do not choose a successor. Study returns the selected, checked product
    to the numerical owner. Neither this loop nor a positive check judges phases.
    Research and conformance-check allocations bound launches, not validity.
    An optional host ``study(directory, candidate, question, checks,
    lattice_context=...)`` returns original numerical/comparison feedback for
    this same decision consumer. Standing context stays outside blind numerical
    inputs. The host cannot select another candidate or grant a physical verdict.
    An optional host receiver owns invocation recovery; its returned ``host``
    identifies the actual producing attempt. Without it, launch once and return.
    A retained question carries its original physical subject. A new explicit
    decision replaces it; a changed subject cannot inherit it.
    """
    time_allocation = checked_allocation(time_allocation)
    receiver = receive
    def receive(program, task, run, read):
        # Every destination in this fresh routing output is new work. Already
        # completed checks are received separately, without invoking a role.
        if time_allocation is not None and time.time() >= time_allocation['deadline']:
            # Preserve the refused stage's allocation for cold Host receiving.
            # Only refused stages need a caller container here: successful
            # one-shot launches still require a fresh native invocation root.
            Path(run).mkdir(parents=True, exist_ok=True)
            with research_invocation.exclusive(run) as descriptor:
                if descriptor is None:
                    return None, {'status': 'host_active', 'host': str(run)}
                allocation = research_invocation.bind_allocation(run, time_allocation)
            return None, {'status': 'research_allocation_expired', 'host': str(run),
                          'inference_attempted': False, 'time_allocation': allocation}
        if receiver is not None:
            return receiver(program, task, run, read)
        return research_invocation.invoke(run, lambda: launch(program, task, run), lambda: read(run))
    for value in (max_rounds, max_check_rounds):
        if value is not None and (type(value) is not int or value < 0):
            raise ValueError('Select nonnegative research/check allocations or leave them unallocated.')
    if type(max_studies) is not int or max_studies < 0:
        raise ValueError('Select a nonnegative number of additional numerical episodes.')
    if research_run is None and candidate is None:
        raise ValueError('Select a committed research decision or an explicit candidate.')
    question = study_handoff.numerical_research(question)
    if question is not None and question_subject is None:
        raise ValueError('A retained numerical question requires its original physical subject.')
    question_subject = deepcopy(question_subject)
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
    if question is None and run is None and selected is not None and 'candidate_reference' not in selected:
        initial_choice = study_handoff.read_lattice_decision(selected['proposal_run'])
        if initial_choice and initial_choice.get('action') == 'study' and initial_choice.get('revision') == selected['revision']:
            question = study_handoff.numerical_research(None, response=initial_choice)
            if question is not None:
                record = json.loads(material_store.read(Path(selected['proposal_run']) / 'lattice',
                    'revisions/' + selected['revision'] + '/record.json', initial_choice.get('candidate')))
                question_subject = study_handoff.numerical_subject(record)

    def store(name, value):
        with (root / name).open('x', encoding='utf-8') as stream:
            stream.write(json_text(value))

    def finish(status, **details):
        result = {'status': status, 'research_run': str(run) if run else None,
                  'rounds_completed': completed, 'round_limit': max_rounds,
                  'check_rounds_completed': check_completed, 'check_round_limit': max_check_rounds,
                  'candidate': selected, 'pending_requests': pending, 'decision': decision,
                  'numerical_research': question,
                  'numerical_research_subject': question_subject if question is not None else None, **details,
                  'authority': 'Delivery of selected work and original evidence; no phase or checker qualification.'}
        if time_allocation is not None:
            result['time_allocation'] = time_allocation
        if study is not None:
            result.update(studies=studies, study_limit=max_studies)
        store('result.json', result)
        return result

    store('request.json', {'research_run': str(run) if run else None, 'candidate': selected,
        'numerical_research': question, 'numerical_research_subject': question_subject,
        'round_limit': max_rounds, 'check_round_limit': max_check_rounds,
        'completed_check_run': str(completed_check_run) if completed_check_run else None,
        **({'time_allocation': time_allocation} if time_allocation is not None else {})})
    while True:
        stage = 'read_research'
        try:
            decision = study_handoff.read_lattice_decision(run) if run is not None else None
            pending = (decision or {}).get('checks', [])
            if run is not None and decision is None:
                return finish('no_decision_recorded')
            context = None
            if run is not None:
                manifest, inputs, _ = read_task(run / 'lattice/inputs')
                context = task_context(manifest, inputs)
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
                if time_allocation is not None and time.time() >= time_allocation['deadline']:
                    return finish('research_allocation_expired')
                if successor_revision is not None or successor_checks or max_rounds is None:
                    return finish('research_continuation_required')
                if completed >= max_rounds:
                    return finish('research_round_limit_reached')
                intent = decision
                directory = root / ("research-%04d" % (completed + 1))
                directory.mkdir()
                store(str(directory.relative_to(root) / "requests.json"), pending)
                resources, required, materials = {}, [], list(intent['sources'])
                repair_questions, repair_files, rechecked = [], {}, []
                if selected is not None and category_root is not None:
                    candidate = _selected_candidate(selected, category_root)
                    if not selected['checks']:
                        selected['checks'] = _selected_feedback_checks(run, decision, candidate['record'])
                    reports = study_handoff.proposal_checks(selected['checks'], candidate['record']) if selected['checks'] else []
                    repair_questions = _repair_questions(reports)
                    if repair_questions:
                        repair_files = {name: raw for name, (kind, raw) in
                            study_handoff.candidate_inputs(candidate=candidate, checks=selected['checks']).items()
                            if kind == 'proposal_check' or name.startswith('check-evidence')}
                        repair_files['repair-questions.json'] = json_text(repair_questions).encode()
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
                    from autotqft.lattice.checks import binds_inputs
                    correcting = bool(repair_questions) and binds_inputs(
                        {'subject': {key: binding(raw) for key, (_, raw) in subjects.items()}},
                        [candidate['record'][key] for key in ('model_binding', 'source_binding')])
                    if correcting:
                        references.update(repair_files)
                    check_task, check_run = directory / ("check-input-%04d" % ordinal), directory / ("check-run-%04d" % ordinal)
                    proposal_check_program.prepare_check_task(check_task,
                        brief="Independently examine the explicit research question below. The selected material is untrusted. Check premises and counterexamples, distinguish finite controls from general arguments, and retain unresolved or unsupported claims. Generated checks require separate qualification; give no phase verdict.\n\n" + request['question'] + ('\n\n' + RECHECK_BRIEF if correcting else ''),
                        subjects=subjects, references=references.items())
                    stage = "proposal-check"
                    store(str(directory.relative_to(root) / ("check-request-%04d.json" % ordinal)),
                          {"task": str(check_task), "run": str(check_run), "subjects": request['subjects']})
                    checked, outcome = receive(stage, check_task, check_run,
                        lambda current: _check_delivery(current, check_task))
                    if outcome['status'] != 'delivered':
                        return finish(stage=stage, **outcome)
                    check_run = Path(outcome['host'])
                    store(str(directory.relative_to(root) / ("check-result-%04d.json" % ordinal)), checked)
                    resources.update(_check_resources(check_run, checked,
                        index_name="check-evidence-index-" + checked["binding"]["sha256"] + ".json"))
                    required.append({'subjects': request['subjects'], 'report': checked['binding']})
                    if correcting:
                        original = material_store.select(check_run / 'checks', 'report.json', checked['binding'])
                        rechecked.append((str(original.path), checked['report']))
                stage = "prepare_research_feedback"
                if rechecked:
                    # A complete recheck either resolves or preserves every
                    # failure. Do not accumulate duplicate active failures on
                    # repeated negative checks; originals remain in evidence.
                    answered = all(_repairs_answered(report, repair_questions) for _, report in rechecked)
                    # Receive checks before invoking their consumer. A later
                    # feedback interruption cannot restore superseded failures.
                    selected['checks'] = [path for path, report in zip(selected['checks'], reports)
                                          if not answered or not definition_or_source_defects(report['report'])]
                    selected['checks'].extend(path for path, _ in rechecked)
                # Use the same standing context as candidate retention even before
                # a valid candidate exists; keep installed reference tools too.
                # Research context is explicitly selected below, not recursively imported.
                candidate_context = any(e['kind'] == 'predecessor' for e in manifest['files'])
                files = {e['name']: (e['kind'], inputs.selected(e['name'])) for e in manifest['files']
                         if candidate_context or e['kind'] in STANDING_CONTEXT | {'brief'}
                         or e['name'] in REFERENCES}
                if (selected is not None and category_root is not None and
                        (rechecked or not candidate_context or intent.get('revision') not in {None, 'previous'})):
                    candidate = _selected_candidate(selected, category_root)
                    files = study_handoff.candidate_inputs(candidate=candidate,
                        checks=selected['checks'] if rechecked else (), context=context)
                if 'resource' in intent:
                    materials.append({k: intent[k] for k in ('resource', 'sha256', 'byte_count')})
                material_files, material_index = _research_materials(run, materials)
                resources.update(material_files)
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
                choice, outcome = receive(stage, task, next_run,
                    lambda current: study_handoff.read_lattice_decision(current, checkpoint=True, task=task))
                if outcome['status'] != 'delivered':
                    return finish(stage=stage, **outcome)
                next_run = Path(outcome['host'])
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
            physical_subject = study_handoff.numerical_subject(proposal['record'])
            if physical_subject != question_subject:
                question = None
            question_subject = physical_subject
            if decision and decision.get('numerical_research') is not None:
                question = study_handoff.numerical_research(None, response=decision)
            if (time_allocation is not None and time.time() >= time_allocation['deadline']
                    and not (check_completed == 0 and completed_check_run is not None and not selected['checks'])):
                return finish('research_allocation_expired')
            if study is not None and len(studies) >= max_studies:
                return finish('study_limit_reached')
            if decision and not selected['checks']:
                selected['checks'] = _selected_feedback_checks(run, decision, proposal['record'])
            if selected['checks']:
                reports = study_handoff.proposal_checks(selected['checks'], proposal['record'])
                outstanding = _repair_questions(reports)
                if outstanding:
                    if max_rounds is None or completed >= max_rounds:
                        return finish('definition_or_source_repair_required', outstanding_checks=outstanding)
                    directory = root / ('research-%04d' % (completed + 1))
                    directory.mkdir()
                    stage = 'prepare_repair_feedback'
                    files = study_handoff.candidate_inputs(candidate=proposal,
                        checks=selected['checks'], context=context)
                    refs = list((decision or {}).get('sources', []))
                    if decision and 'resource' in decision:
                        refs.append({key: decision[key] for key in ('resource', 'sha256', 'byte_count')})
                    resources, material_index = _research_materials(run, refs) if run else ({}, [])
                    files.update({name: ('reference', raw) for name, raw in resources.items()})
                    files['repair-questions.json'] = ('reference', json_text(outstanding).encode())
                    files['brief.md'] = ('brief', files['brief.md'][1] + b'\n' + REPAIR_BRIEF.encode())
                    files['research-feedback.json'] = ('reference', json_text({
                        'reports': [{'resource': 'inputs/' + name, **binding(raw)}
                                    for name, (kind, raw) in files.items() if kind == 'proposal_check'],
                        'materials': material_index,
                        'remaining_rounds': max_rounds - completed - 1,
                        'scope': 'Outstanding correction/check feedback. Original failures remain evidence; a study request or correction note does not close them.'}).encode())
                    task, next_run = directory / 'feedback-input', directory / 'feedback-run'
                    freeze_task(task, role='lattice_proposer', files=files)
                    store(str(directory.relative_to(root) / 'feedback-request.json'), {
                        'task': str(task), 'run': str(next_run), 'outstanding_checks': outstanding})
                    stage = 'lattice-proposal'
                    def read_repair(current):
                        if study_handoff.read_lattice_decision(current, checkpoint=True, task=task) is None:
                            return None
                        return study_handoff.reopen_check_feedback(current, candidate=proposal, checks=selected['checks'])
                    feedback, outcome = receive(stage, task, next_run, read_repair)
                    if outcome['status'] != 'delivered':
                        return finish(stage=stage, outstanding_checks=outstanding, **outcome)
                    next_run = Path(outcome['host'])
                    store(str(directory.relative_to(root) / 'feedback.json'), feedback)
                    run = next_run
                    completed += 1
                    continue
                if study is None:
                    return finish('candidate_ready')
                stage = 'numerical_episode'
                if time_allocation is not None and time.time() >= time_allocation['deadline']:
                    return finish('research_allocation_expired')
                received = study(root / ('study-%04d' % (len(studies) + 1)), proposal, question,
                    selected['checks'], lattice_context=context)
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
                subjects=candidate_check_subjects(proposal['record'],
                    lambda name, ref: proposal['files'].selected(name)
                    if isinstance(proposal['files'], material_store.Files) else proposal['files'][name]),
                references=[(name, (repo / path).read_bytes()) for name, path in REFERENCES.items()])
            store(str(directory.relative_to(root) / "candidate.json"), {
                "selection": selected, "proposal": proposal["origin"], "decision": decision})
            stage = "proposal-check"
            store(str(directory.relative_to(root) / "proposal-check.json"), {
                "task": str(task), "run": str(check_run), "completed_input": received})
            if not received:
                checked, outcome = receive(stage, task, check_run,
                    lambda current: _check_delivery(current, task))
                if outcome['status'] != 'delivered':
                    return finish(stage=stage, check_round=check_completed + 1, **outcome)
                check_run = Path(outcome['host'])
            else:
                checked = _check_delivery(check_run, task)
                if checked is None:
                    raise ValueError('The selected completed check has no committed report.')
            selected["checks"] = [str(check_run / "checks/report.json")]
            store(str(directory.relative_to(root) / "check-result.json"), checked)
            stage = "prepare_check_feedback"
            task, next_run = directory / "feedback-input", directory / "feedback-run"
            files = study_handoff.candidate_inputs(candidate=proposal,
                checks=selected['checks'], context=context)
            freeze_task(task, role="lattice_proposer", files=files)
            stage = "lattice-proposal"
            store(str(directory.relative_to(root) / "lattice-proposal.json"), {"task": str(task), "run": str(next_run)})
            def read_feedback(current):
                if study_handoff.read_lattice_decision(current, checkpoint=True, task=task) is None:
                    return None
                return study_handoff.reopen_check_feedback(current, candidate=proposal, checks=selected['checks'])
            feedback, outcome = receive(stage, task, next_run, read_feedback)
            if outcome['status'] != 'delivered':
                return finish(stage=stage, check_round=check_completed + 1, **outcome)
            next_run = Path(outcome['host'])
            store(str(directory.relative_to(root) / "feedback.json"), feedback)
            run = next_run
            check_completed += 1
        except (Exception, KeyboardInterrupt) as exc:
            return finish('stage_incomplete', stage=stage, **research_invocation.failure_details(exc))






def make_launcher(*, max_research_rounds=None):
    """Launch lattice/check/comparison roles; numerical research has its own host."""
    launcher = Path(__file__).resolve().parents[3] / "integrations/dsh/packages/bundle/lib/launch.js"
    def launch(program, task, run):
        flags = {"target-comparison": "--comparison-task",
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
        # The shared launcher owns local model/auth settings and role isolation.
        # No shell, credential copying, automatic fallback or solver cancellation.
        with (run.parent / (run.name + "." + program + ".log")).open("xb") as stream:
            return subprocess.run(command, env=environment, stdout=stream, stderr=subprocess.STDOUT, check=False).returncode

    return launch


def main():
    """Inspect retained steps or continue downstream of completed numerics."""
    parser = argparse.ArgumentParser(description=main.__doc__)
    parser.add_argument("operation", choices=["preflight", "inspect", "continue-step"])
    parser.add_argument("--step")
    parser.add_argument("--output")
    parser.add_argument("--numerical-run", help="Completed continuation of the original step; never resubmit its jobs.")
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


if __name__ == "__main__":
    raise SystemExit(main())
