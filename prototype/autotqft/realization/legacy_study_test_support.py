"""Fixtures for original Study evidence and predecessor-consumer regressions.

This is qualification code, never a research entry. It retains the producing
semantics needed to construct small original-format evidence for reader, C-job
and historical comparison tests. Current research uses ordinary physical files.
The production Worker accepts only an existing Study context. Tests of that
boundary must import the real Worker, not this fixture producer.
"""

from copy import deepcopy
import json
import os
from pathlib import Path

from autotqft.dshworker import Worker as ProductionWorker, PROGRAMS
from autotqft.realization import numerical_program, study_handoff, research_loop
from autotqft.realization.numerical_program import (
    Session, binding, encoded, load, prepare_numerical_input, storage)
from autotqft.realization.study_handoff import (
    _candidate, _episode, _legacy_numerical_model, blind_history,
    materials, numerical_research, read_file,
    reopen_numerical, proposal_checks, reopen_proposal)
from autotqft.realization.research_loop import (
    category_handoff, construction_research, freeze_task, json_text, numerical_storage,
    read_task, reference_name, research_invocation)
from autotqft.verification.tqft import PROFILE
from autotqft.realization.category_input import check_category_input, export_category_input
from autotqft.realization.lattice_task import definition_or_source_defects, prepare_lattice_task


def Worker(run_root, program, *args, **kwargs):
    """Build original-format evidence; other roles use the production Worker."""
    if program != 'numerical-study':
        return ProductionWorker(run_root, program, *args, **kwargs)
    worker = ProductionWorker.__new__(ProductionWorker)
    worker.investment = None
    worker.run_root, worker.program = Path(run_root).absolute(), program
    entry = PROGRAMS.Program(Path(__file__).resolve().parents[3]/'integrations/dsh/programs'/program)
    entry.manifest['verbs'] = [dict(name=name, role=role, firewall_class='prepared_context',
        module='autotqft.realization.numerical_program', function=name,
        output_schema={'type': 'object'}) for name, role in FIXTURE_VERBS]
    entry._verbs = {v['name']: v for v in entry.manifest['verbs']}
    worker.registry = {program: entry}
    worker.numerical_session = Session(worker.run_root, kwargs['numerical_task'],
        execution=kwargs.get('numerical_execution'), context=kwargs.get('numerical_context'))
    worker.ledger = {'program': program, 'candidates': [], 'validations': [], 'errors': [],
                     'numerical_study': worker.numerical_session.ledger}
    worker.checkpoint()
    return worker

FIXTURE_VERBS = [('guide', 'plan'), ('describe', 'describe'), ('read', 'knowledge'), ('create_experiment', 'plan'), ('run', 'execute'), ('analyze', 'analyze'), ('pause', 'plan'), ('submit', 'execute'), ('inspect', 'knowledge'), ('progress', 'knowledge'), ('control', 'execute'), ('collect', 'execute'), ('estimate_measurement', 'plan'), ('measure', 'execute'), ('compare_sectors', 'analyze'), ('analyze_correlations', 'analyze'), ('compare_measurements', 'analyze'), ('compare_sizes', 'analyze')]


def prepare_task(model_path, output, policy, *, history=None, history_run=None, research=None):
    """Prepare the physical model and explicitly selected research inputs."""
    from autotqft.realization.resource_read import checked_reader
    read_file = checked_reader()
    root = Path(output)
    owners = storage.input_owners(model_path)
    if history_run is not None:
        owners.update(storage.study_owners(history_run))
    if root.resolve() == Path(model_path).resolve().parent:
        raise ValueError('Prepare a fresh directory, separate from the source.')
    storage.require_external_output(root, owners)
    numerical_program.validate_policy(policy)
    if research is not None:
        numerical_program.validate_research(research, for_research=True)
    document = prepare_numerical_input(load(model_path))
    if history is not None:
        numerical_program.validate_history(history, document, for_research=True)
    previous = None
    if history_run is not None:
        from autotqft.realization.study_handoff import study_history, reopen_numerical
        previous = reopen_numerical(history_run, document, reader=read_file)
        if history != study_history(previous, document):
            raise ValueError('Retained frames require the complete original study history.')
    with storage.directory(root) as root:
        root.mkdir(parents=True, exist_ok=False)
        files = {'model.json': encoded(document), 'policy.json': encoded(policy)}
        if history is not None:
            files['history.json'] = encoded(history)
        if research is not None:
            files['research.json'] = encoded(research)
        for (name, raw) in files.items():
            (root / name).write_bytes(raw)
        if previous is not None:
            source = storage.study_root(history_run)
            inherited = storage.frame_sources(source, history)
            frames = {}
            for (ordinal, study) in enumerate(history['studies'], 1):
                for ref in study['raw_arrays']:
                    experiment_id = ref['resource'].split('/')[1]
                    key = 'history/s%04d/' % ordinal + experiment_id
                    if ordinal == len(history['studies']):
                        owner = source / 'computation/numerical' if previous.get('source_computation') else storage.collection(source, experiment_id)[0] / 'numerical' if previous.get('jobs', {}).get(experiment_id, {}).get('collection') else source
                    elif key not in inherited:
                        continue
                    else:
                        owner = inherited[key]
                    if not storage.check_array(owner, ref, reader=read_file):
                        continue
                    frames[key] = str(owner.absolute())
            storage.write_json(root / 'frames.json', frames)
    return {name: binding(raw) for (name, raw) in files.items()}



def prepare_initial_task(output, *, policy, proposal_run, revision, checks, category_run=None, validation=None, category_root=None, previous_numerical_run=None, research=None, candidate_reference=None):
    """Prepare a checked candidate without supplied target answers.

    The caller supplies the numerical allocation and independent check records.
    This join does not choose a candidate or qualify a generated checker.
    An explicit previous numerical run is reopened unchanged. Only an identical
    physical model receives its original history; a changed model starts fresh.
    General research enters only through research; target-aware materials
    remain with independent comparison.
    """
    from autotqft.realization import numerical_program
    research = numerical_research(research)
    owners = {Path(run) for run in (category_run, category_root, proposal_run) if run is not None}
    if previous_numerical_run is not None:
        owners.update(storage.study_owners(previous_numerical_run))
    storage.require_external_output(output, owners)
    (category, proposal, reviews, _) = _candidate(category_run=category_run, validation=validation, category_root=category_root, proposal_run=proposal_run, revision=revision, checks=checks, candidate_reference=candidate_reference)
    route = {'episode': None, 'category': category, 'checks': reviews, 'selected_proposal': proposal['origin'], 'task_created': False, 'input_bindings': None}
    if any((definition_or_source_defects(review['report']) for review in reviews)):
        return {**route, 'status': 'definition_or_source_repair_required'}
    _legacy_numerical_model(proposal)
    model = Path(proposal_run) / 'lattice/revisions' / revision / 'model.json'
    history = None
    if previous_numerical_run is not None:
        old_physical = json.loads(read_file(storage.study_root(previous_numerical_run), 'inputs/model.json'))
        numerical = reopen_numerical(previous_numerical_run, old_physical)
        history = blind_history(numerical, _legacy_numerical_model(proposal))
        route['previous_numerical_binding'] = numerical['ledger_binding']
    (model, _) = materials.location(model.parent, model.name)
    inputs = prepare_task(model, output, policy, history=history, history_run=previous_numerical_run if history else None, research=research)
    return {**route, 'status': 'numerical_input_ready', 'task_created': True, 'input_bindings': inputs, 'history_studies': len(history['studies']) if history else 0, 'research_context': numerical_program.research_context(inputs, history, research=research)}



def prepare_followup_task(output, *, policy, successor_revision=None, successor_checks=(), research=None, **sources):
    """Route a recorded decision to fresh numerical input, preserving role boundaries.

    The numerical side supplies policy. The lattice proposer chooses neither
    it nor solver settings. Target or comparison feedback must not enter.
    Informed historical evidence stays readable by independent consumers,
    but cannot become new numerical research input.
    """
    from autotqft.realization import numerical_program
    research = numerical_research(research)
    owners = {Path(sources[key]) for key in ('category_run', 'category_root', 'proposal_run', 'comparison_run', 'feedback_run') if sources.get(key) is not None}
    owners.update(storage.study_owners(sources['numerical_run']))
    storage.require_external_output(output, owners)
    (episode, proposal, numerical, category_root) = _episode(**sources)
    research = numerical_research(research, response=episode['feedback']['decision'])
    route = {'episode': episode, 'task_created': False, 'input_bindings': None, 'selected_proposal': proposal['origin'], 'prior_model_binding': episode['numerical']['input_bindings']['model.json']}
    decision = episode['decision']
    if decision == 'stop':
        return {**route, 'status': 'stopped_by_proposer'}
    if decision in {'research', 'check'}:
        if successor_revision is not None or successor_checks:
            raise ValueError('A research continuation cannot substitute a selected model revision.')
        return {**route, 'status': 'research_continuation_required'}
    selected = episode['feedback']['decision'].get('revision')
    changed = decision == 'study' and selected != 'previous'
    if not changed and (successor_revision is not None or successor_checks):
        raise ValueError('An unchanged continuation cannot substitute a revised proposal.')
    model = Path(sources['proposal_run']) / 'lattice/revisions' / sources['revision'] / 'model.json'
    selected_checks = episode['checks']
    if changed:
        if successor_revision is not None and successor_revision != selected:
            raise ValueError('The supplied successor differs from the lattice decision.')
        successor_revision = selected
        if successor_revision is None:
            return {**route, 'status': 'revision_required'}
        successor = reopen_proposal(sources['feedback_run'], successor_revision, category_root)
        if successor['record']['predecessor'] != 'previous' or successor['record'].get('predecessor_origin') != proposal['origin']:
            raise ValueError("The selected revision does not descend from the response's subject.")
        selected_checks = proposal_checks(successor_checks, successor['record'])
        model = Path(sources['feedback_run']) / 'lattice/revisions' / successor_revision / 'model.json'
        route['selected_proposal'] = successor['origin']
        route['successor_checks'] = selected_checks
        proposal = successor
    defects = [row for review in selected_checks for row in definition_or_source_defects(review['report'])]
    if defects:
        return {**route, 'status': 'definition_or_source_repair_required'}
    history = blind_history(numerical, _legacy_numerical_model(proposal))
    (model, _) = materials.location(model.parent, model.name)
    inputs = prepare_task(model, output, policy, history=history, history_run=sources['numerical_run'] if history else None, research=research)
    return {**route, 'status': 'numerical_input_ready', 'task_created': True, 'input_bindings': inputs, 'history_studies': len(history['studies']) if history else 0, 'research_context': numerical_program.research_context(inputs, history, research=research), 'history_scope': 'same_physical_model_only; original research inputs and analyses are preserved'}



def run_loop(output, *, sources, policy, max_rounds, launch, successor_revision=None, successor_checks=(), completed_numerical_run=None, initial=False, proposal_brief=None, proposal_task=None, research_run=None, max_check_rounds=None, max_research_rounds=None, interpretation=None, interpretation_profile=None, interpretation_witness=None, interpretation_seconds=None, proposal_resources=(), research_runs=(), completed_candidate_check_run=None, numerical_research=None, previous_numerical_run=None):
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
        raise ValueError('Select a nonnegative additional-round allocation.')
    if previous_numerical_run is not None and (not initial):
        raise ValueError('Initial numerical history requires initial=True; a continuing episode already supplies its latest study.')
    if max_check_rounds is not None and (type(max_check_rounds) is not int or max_check_rounds < 1):
        raise ValueError('Select a positive check/feedback round allocation.')
    generation = proposal_brief is not None or proposal_task is not None
    if interpretation is not None and interpretation_profile is not None or ((interpretation is not None or interpretation_profile is not None or proposal_resources or (interpretation_witness is not None) or (interpretation_seconds is not None)) and proposal_brief is None):
        raise ValueError('Interpretation selectors and proposal resources accompany a brief; select supplied bytes or a profile, not both.')
    selected_profile = None if interpretation is not None else interpretation_profile or PROFILE
    if proposal_brief is not None and proposal_task is not None or (proposal_brief is not None and (not isinstance(proposal_brief, str) or not proposal_brief.strip())):
        raise ValueError('Supply a nonempty proposal brief or an existing prepared task, not both.')
    if generation and (not initial or max_check_rounds is None or set(sources) not in ({'category_run', 'validation'}, {'category_root'})):
        raise ValueError('Candidate generation needs an initial category, a proposal input and an explicit check allocation.')
    if research_run is not None and research_runs:
        raise ValueError('Select research_run or research_runs, not both.')
    selected_research = [research_run] if research_run is not None else list(research_runs)
    if selected_research and (not generation):
        raise ValueError('An initial research archive accompanies a candidate-generation input.')
    if completed_candidate_check_run is not None and (not initial or generation or max_check_rounds is None or sources.get('checks') or (not {'proposal_run', 'revision'} <= sources.keys())):
        raise ValueError('A completed first check needs an explicit initial candidate and check routing, without other check selectors.')
    if max_research_rounds is not None and (type(max_research_rounds) is not int or max_research_rounds < 0):
        raise ValueError('Construction feedback needs a nonnegative round allocation.')
    completed_sources = {'numerical_run', 'comparison_run', 'feedback_run'}
    if type(initial) is not bool or (initial and (completed_sources & sources.keys() or successor_revision is not None or successor_checks)) or (not initial and (not completed_sources <= sources.keys())):
        raise ValueError('Select an initial checked candidate or a whole completed episode, without mixing their inputs.')
    root = Path(output).resolve()
    current = deepcopy(sources)
    for (key, value) in current.items():
        if key.endswith('_run') or key == 'category_root':
            current[key] = Path(value).resolve()
            if root.is_relative_to(current[key]):
                raise ValueError('Place the loop outside all original runs.')
    if 'checks' in current:
        current['checks'] = [Path(path).resolve() for path in current['checks']]
    category_sources = {k: current[k] for k in ('category_run', 'validation', 'category_root') if k in current}
    if proposal_task is not None:
        proposal_task = Path(proposal_task).resolve(strict=True)
        if root.is_relative_to(proposal_task):
            raise ValueError('Place the loop outside the prepared proposal task.')
    if any((root.is_relative_to(Path(run).resolve()) for run in selected_research)):
        raise ValueError('Place the loop outside the supplied research archive.')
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
        with (root / name).open('x', encoding='utf-8') as stream:
            stream.write(json_text(record))
    if initial:
        store('initial-request.json', {'sources': {key: [str(p) for p in value] if key == 'checks' else str(value) if isinstance(value, Path) else value for (key, value) in current.items()}, 'policy': deepcopy(policy), 'additional_round_limit': max_rounds, 'proposal_brief': proposal_brief, 'check_round_limit': max_check_rounds, 'research_round_limit': max_research_rounds, 'numerical_research': numerical_research, 'proposal_task': str(proposal_task) if proposal_task is not None else None, 'research_runs': [str(Path(run).resolve()) for run in selected_research], 'completed_numerical_run': str(completed_numerical_run) if completed_numerical_run else None, 'previous_numerical_run': str(previous_numerical_run) if previous_numerical_run else None, 'completed_candidate_check_run': str(completed_candidate_check_run) if completed_candidate_check_run else None, 'scope': 'Requested inputs only; no completed study or scientific qualification.'})

    def source_record():
        return {key: [str(p) for p in value] if key == 'checks' else str(value) if isinstance(value, Path) else value for (key, value) in current.items()}

    def freeze_round(ordinal):
        record = {'sources': source_record(), 'candidate_summary': episode['candidate_summary'], 'response': episode['feedback']['decision']}
        store('round-%04d.json' % ordinal, record)
    completed = -1 if initial else 0
    decision_run = None if initial else current['feedback_run']
    (research_completed, research_continuations) = (0, [])
    if episode is not None:
        freeze_round(completed)

    def finish(status, **details):
        result = {'status': status, 'additional_rounds_completed': max(completed, 0), 'additional_round_limit': max_rounds, 'initial_study_requested': initial, 'initial_study_completed': initial and completed >= 0, 'last_completed_round': 'round-%04d.json' % completed if episode is not None else None, 'latest_episode_sources': source_record() if episode is not None else None, 'latest_research_run': (research_continuations[-1] if research_continuations else {}).get('research_run'), 'candidate_summary': episode['candidate_summary'] if episode is not None else None, 'research_rounds_completed': research_completed, 'research_continuations': research_continuations, 'response': episode['feedback']['decision'] if episode is not None else None, **details, 'authority': 'Operational continuation; no scientific acceptance or rejection.'}
        store('result.json', result)
        return result
    try:
        (category, category_root) = category_handoff.select_category(**category_sources)
        if category_root is None:
            return finish('category_not_ready')
        if 'category_run' in category_sources:
            store('category-selection.json', category)
        category_sources = {'category_root': category_root}
        current.pop('category_run', None)
        current.pop('validation', None)
        current.update(category_sources)
    except (Exception, KeyboardInterrupt) as exc:
        return finish('stage_incomplete', stage='select_category', error_type=type(exc).__name__)
    if generation:
        stage = 'prepare_proposal'
        try:
            (base, task, run) = (root / 'proposal-base', root / 'proposal-input', root / 'proposal-run')
            destination = base if selected_research else task
            if proposal_task is not None:
                (manifest, inputs, raw_manifest) = read_task(proposal_task)
                uncomputed = check_category_input(json.loads(inputs['category.json']), export_category_input(category_root))
                files = {e['name']: (e['kind'], inputs[e['name']]) for e in manifest['files']}
                diagnostic_resource = None
                if uncomputed:
                    raw = json_text({'source_task_binding': binding(raw_manifest), 'uncomputed_category_diagnostics': uncomputed}).encode()
                    diagnostic_resource = reference_name('category-reopen.json', raw, prefix='category-reopen')
                    files.setdefault(diagnostic_resource, ('reference', raw))
                prepared = freeze_task(destination, role='lattice_proposer', files=files)
                route = {'task_created': True, 'status': 'proposal_input_ready', 'category': category, 'source_task_binding': binding(raw_manifest), 'input_manifest': prepared}
                if diagnostic_resource:
                    route['category_diagnostic_resource'] = diagnostic_resource
            else:
                brief = root / 'proposal-brief.md'
                with brief.open('x', encoding='utf-8') as stream:
                    stream.write(proposal_brief)
                resources = list(proposal_resources)
                if category['source_scope'] == 'selected_category_validation':
                    resources.append(('category-feedback.json', 'reference', json_text(category).encode()))
                manifest = prepare_lattice_task(destination, category_root=category_root, brief=brief, interpretation_profile=selected_profile, interpretation=interpretation, interpretation_witness=interpretation_witness, interpretation_seconds=interpretation_seconds, resources=resources, allow_uninterpreted=True)
                route = {'task_created': True, 'status': 'proposal_input_ready', 'category': category, 'input_manifest': manifest}
            store('proposal-route.json', route)
            if not route['task_created']:
                return finish(route['status'])
            if len(selected_research) == 1:
                construction_research.prepare_construction_task(task, base_task=base, research_run=selected_research[0])
            elif selected_research:
                construction_research.prepare_research_collection(task, base_task=base, research_runs=selected_research)
            stage = 'lattice-proposal'
            store('proposal-request.json', {'task': str(task), 'run': str(run)})

            def read_generated():
                if read_task(task) != read_task(run / 'lattice/inputs'):
                    raise ValueError('Candidate generation did not consume its prepared inputs.')
                return study_handoff.reopen_lattice_run(run)
            (generated, outcome) = research_invocation.invoke(run, lambda : launch(stage, task, run), read_generated)
            if outcome['status'] != 'delivered':
                return finish(stage=stage, **outcome)
            store('proposal-result.json', generated)
            if not generated.get('decision'):
                return finish('candidate_selection_required' if generated['revisions'] else 'candidate_not_submitted')
            decision_run = run
        except (Exception, KeyboardInterrupt) as exc:
            return finish('stage_incomplete', stage=stage, error_type=type(exc).__name__)
    while True:
        directory = root / ('step-%04d' % (completed + 1))
        stage = 'lattice_research'
        try:
            at_limit = episode is not None and completed >= max_rounds
            selected = {key: current[key] for key in ('proposal_run', 'revision', 'checks', 'candidate_reference') if key in current}
            routed = research_loop.run_lattice_research(root / ('lattice-%04d' % (completed + 1)), launch=launch, research_run=decision_run, candidate=selected or None, category_root=category_root, max_rounds=None if max_research_rounds is None else max_research_rounds - research_completed, max_check_rounds=None if at_limit else max_check_rounds, completed_check_run=completed_candidate_check_run, successor_revision=successor_revision, successor_checks=successor_checks)
            completed_candidate_check_run = None
            research_completed += routed['rounds_completed']
            research_continuations.append(routed)
            if episode is not None and routed['check_rounds_completed'] == 0 and (routed['research_run'] != str(current['feedback_run'])) and (routed['research_run'] is not None):
                current['feedback_run'] = Path(routed['research_run'])
                episode = study_handoff.inspect_episode(**current)
            if routed['status'] not in {'candidate_ready', 'candidate_checks_required'}:
                return finish(routed['status'], check_route=routed, **{'stop_kind': routed['stop_kind']} if 'stop_kind' in routed else {})
            if at_limit:
                return finish('round_limit_reached')
            if routed['status'] != 'candidate_ready':
                return finish(routed['status'], check_route=routed)
            selected = {**category_sources, **routed['candidate']}
            research_origin = routed['research_run']
            directory.mkdir()
            stage = 'prepare_initial' if episode is None else 'prepare_followup'
            route = prepare_initial_task(directory / 'numerical-input', policy=policy, previous_numerical_run=current['numerical_run'] if episode else previous_numerical_run, research=study_handoff.numerical_research(numerical_research, response={'numerical_research': routed['numerical_research']}), **selected)
            store(str(directory.relative_to(root) / 'route.json'), route)
            if not route['task_created']:
                return finish(route['status'], pending_step=directory.name)
            numerical_research = None
            selected['numerical_run'] = completed_numerical_run or directory / 'numerical-run'
            store(str(directory.relative_to(root) / 'selection.json'), {'sources': {key: [str(path) for path in value] if key == 'checks' else str(value) if isinstance(value, Path) else value for (key, value) in selected.items() if key not in completed_sources}, 'research_origin': str(research_origin) if research_origin is not None else None})
            for program in ('numerical-study', 'target-comparison', 'lattice-proposal'):
                stage = program
                if program == 'numerical-study':
                    (task, run) = (directory / 'numerical-input', selected['numerical_run'])
                elif program == 'target-comparison':
                    (task, run) = (directory / 'comparison-input', directory / 'comparison-run')
                    study_handoff.prepare_comparison_task(task, proposal_run=selected['proposal_run'], revision=selected['revision'], category_root=category_root, numerical_run=selected['numerical_run'], reviews=selected['checks'], candidate_reference=selected.get('candidate_reference'))
                    selected['comparison_run'] = run
                else:
                    (task, run) = (directory / 'feedback-input', directory / 'feedback-run')
                    files = study_handoff.feedback_inputs(selected['comparison_run'])
                    if research_origin is not None:
                        files = construction_research.construction_inputs(files, research_run=research_origin)
                    freeze_task(task, role='lattice_proposer', files=files)
                    selected['feedback_run'] = run
                store(str(directory.relative_to(root) / (program + '.json')), {'program': program, 'task': task.name, 'run': str(run), 'completed_input': program == 'numerical-study' and completed_numerical_run is not None})

                def read_delivery():
                    if program == 'numerical-study':
                        return study_handoff.reopen_followup(route, run)
                    part = 'comparison' if program == 'target-comparison' else 'lattice'
                    role = 'target_comparison' if program == 'target-comparison' else 'lattice_proposer'
                    if read_task(task, role=role) != read_task(run / part / 'inputs', role=role):
                        raise ValueError('The role did not consume its prepared inputs.')
                    return study_handoff.reopen_comparison(run) if program == 'target-comparison' else study_handoff.reopen_lattice_run(run)
                if program == 'numerical-study' and completed_numerical_run is not None:
                    (checked, outcome) = (read_delivery(), {'status': 'delivered', 'launch_returncode': 0})
                else:
                    (checked, outcome) = research_invocation.invoke(run, lambda : launch(program, task, run), read_delivery)
                if outcome['status'] != 'delivered':
                    return finish(stage=stage, pending_step=directory.name, **outcome)
                if program == 'numerical-study' and checked['status'] == 'numerical_research_paused':
                    return finish(checked['status'], pending_step=directory.name, numerical_context=str(run), numerical_task=str(task), research_pause=checked['research_pause'], launch_returncode=outcome['launch_returncode'])
            next_episode = study_handoff.inspect_episode(**selected)
        except (Exception, KeyboardInterrupt) as exc:
            return finish('stage_incomplete', stage=stage, pending_step=directory.name, error_type=type(exc).__name__)
        (current, episode) = (selected, next_episode)
        decision_run = current['feedback_run']
        completed += 1
        freeze_round(completed)
        (successor_revision, successor_checks) = (None, ())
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
        owners = [value for (key, value) in sources.items() if key.endswith('_run') or key == 'category_root']
        owners += [request[key] for key in ('proposal_task', 'research_run', 'completed_numerical_run', 'completed_candidate_check_run', 'previous_numerical_run') if request.get(key)]
        owners += list(request.get('research_runs', ()))
        owners += list(sources.get('checks', ()))
        owners += list(request.get('successor_checks', ()))
        owners += [path for (_, path) in request.get('proposal_resources', ())]
        for run in (sources.get('numerical_run'), request.get('completed_numerical_run'), request.get('previous_numerical_run')):
            if run is not None and Path(run).is_dir():
                owners.extend(numerical_storage.study_owners(run))
        numerical_storage.require_external_output(root, owners)
    root.mkdir(parents=True, exist_ok=False)
    (root / 'requests.json').write_text(json_text(declared))
    entries = []
    for (ordinal, request) in enumerate(declared, 1):
        name = 'entry-%04d' % ordinal
        try:
            result = run_loop(root / name, launch=launch, **request)
        except (Exception, KeyboardInterrupt) as exc:
            result = {'status': 'stage_incomplete', 'error_type': type(exc).__name__}
        entry = {'entry': name, 'result': result}
        (root / (name + '.json')).write_text(json_text(entry))
        entries.append(entry)
        if result['status'] in research_invocation.INCOMPLETE:
            break
    record = {'status': 'allocation_completed' if len(entries) == len(declared) and entries[-1]['result']['status'] not in research_invocation.INCOMPLETE else entries[-1]['result']['status'], 'requested': len(declared), 'entries': entries, 'unstarted': ['entry-%04d' % i for i in range(len(entries) + 1, len(declared) + 1)], 'scope': 'Declared independent research allocation; no acceptance rate, automatic retry or phase verdict.'}
    (root / 'result.json').write_text(json_text(record))
    return record
