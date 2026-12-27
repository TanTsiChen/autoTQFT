"""Hosted research over ordinary scientific files and one lattice decision loop.

This is an integration adapter, not a numerical program or a scientific
controller. DSH owns inference, C owns commands, and the domains own their
decisions and products. Local runtime grants are operator configuration.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import signal
import subprocess
import sys
import tempfile
import time

from autotqft.lattice import materials
from autotqft.execution.grants import (continuation as continuing_grants,
    time_allocation as checked_allocation, AdmissionExpired)
from autotqft.execution import investment as investment_control
from autotqft.lattice.numerical_input import prepare_numerical_study
from autotqft.realization import study_handoff
from autotqft.realization import research_invocation
from autotqft.realization.lattice_task import artifact_name, binding, comparison_materials, inherited_context, json_text, STANDING_CONTEXT, TASK_SETTINGS


REPO = Path(__file__).resolve().parents[3]
TEXT = {'.json', '.md', '.txt', '.csv', '.py'}
QUESTION = {
    'question': 'Characterize the low-energy physics of this Hamiltonian in its stated physical '
                'conditions. Choose initial and subsequent methods, sizes and accuracy from the '
                'physical question, available evidence, representation and computational cost. '
                'Examine manifold structure, gaps, geometry and competing physical explanations. '
                'Pursue applicable topological '
                'entanglement and modular evidence when informative. Preserve finite scope and '
                'uncertainty, and identify useful next research or reasons to conclude.',
    'resources': {}, 'target_answers': 'not_supplied',
}


def store(path, value):
    """Publish a complete immutable record; failed writes leave no commitment."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    directory = Path(tempfile.mkdtemp(prefix='.' + path.name + '-', dir=path.parent))
    try:
        temporary = directory / path.name
        with temporary.open('x', encoding='utf-8') as stream:
            stream.write(json_text(value))
            stream.flush()
            os.fsync(stream.fileno())
        # Unlike replace(), link() preserves the original exclusive-create rule.
        os.link(temporary, path)
    finally:
        # Cleanup cannot revoke a published record or hide a publication error.
        try:
            shutil.rmtree(directory)
        except OSError as error:
            try:
                print(f'Research record staging cleanup failed (errno {error.errno}).', file=sys.stderr)
            except OSError:
                pass  # Even an unavailable diagnostic sink cannot change the outcome.


def selected_file(path):
    path = Path(path).resolve(strict=True)
    return {'file': str(path), **binding(path.read_bytes())}


def checked_file(ref):
    path = Path(ref['file'])
    materials.select(path.parent, path.name, ref)
    return path


def read_investment(root, *, expected=None, owner_input=None):
    """Read/check an existing Host association without binding or admitting work.

    expected is the caller's (investment binding, original root), when supplied.
    Cold receiving needs the retained association, not active investment.
    """
    original = json.loads((Path(root) / 'investment.json').read_bytes())
    grant = investment_control.selection(original['binding'])
    original_root = Path(original['root']).resolve(strict=True)
    if expected is not None and expected != (grant, original_root):
        raise ValueError('Continue with the original investment authority.')
    owner_ref = original.get('owner_input')
    if owner_input is not None and owner_input != owner_ref:
        raise ValueError('Continue with the original owner input selection.')
    return grant, original_root, owner_ref


def read_file_report(path, *, materialize=True):
    """Read a committed ordinary-file delivery and its selected original bytes.

    This is receiving only: no Host entry, conversation restore or computation.
    Logical report/file names keep consumers independent of storage locations.
    Receipt-only callers validate each original without retaining its payload.
    """
    path = Path(path)
    result = json.loads(materials.read(path.parent, path.name))
    if result.get('status') != 'delivered':
        raise ValueError('Select a committed ordinary-file delivery.')
    refs = {'report': result['report'], **{'files/'+name: ref for name, ref in result['files'].items()}}
    selected = {}
    for name, ref in refs.items():
        if materialize:
            original = Path(ref['file'])
            selected[name] = materials.select(original.parent, original.name, ref)
        else:
            checked_file(ref)
    return result, selected


def text_files(workspace):
    """Select original small records, not state arrays or temporary runtimes."""
    return {str(p.relative_to(workspace)): selected_file(p) for p in sorted(workspace.rglob('*'))
            if p.is_file() and p.suffix.lower() in TEXT
            and not any(part.startswith('.') for part in p.relative_to(workspace).parts)}


def attempts(root, role):
    """Host attempts only; sibling scientific product directories are not hosts."""
    return sorted((p for p in root.glob(role + '-*')
                   if p.is_dir() and p.name.removeprefix(role + '-').isdigit()),
                  key=lambda p: int(p.name.removeprefix(role + '-')))


def next_attempt(root, role, previous):
    """Allocate after every attempt, including those that never started work."""
    ordinal = int(previous[-1].name.rsplit('-', 1)[1]) + 1 if previous else 1
    return root / (role + '-%04d' % ordinal)


def worker_context(previous):
    """Locate retained Worker work, without accepting its checkpoint or product.

    Startup-only directories do not replace earlier context. Include the host's
    independent commitments so a missing checkpoint cannot masquerade as an
    unstarted attempt. Its owning reader/launcher must validate the selection;
    a failure there never authorizes fallback to older work or a fresh inquiry.
    """
    return next((run for run in reversed(previous)
                 if any((run / name).exists() for name in (
                     'worker/ledger.json', 'worker/owner.json', 'autotqft-dsh-run.json'))), None)


def worker_resume_context(context, output, *, extra_outputs=()):
    """Resolve an unchanged, closed restore that never reached native startup.

    Missing manifests alone never authorize rollback. The retained transport
    must show no admitted RPC, and the copied scientific checkpoint and files
    must still agree with their explicit source. Any later work stays selected
    for the native reader to validate, including an incomplete native session.
    """
    from autotqft.worker_transport import owner_status

    run, seen = Path(context).resolve(strict=True), set()
    while True:
        research_invocation.check_invocation_root(output, context=run, extra_outputs=extra_outputs)
        if run in seen:
            raise ValueError('Worker recovery contains a cyclic startup chain.')
        seen.add(run)
        if (run / 'autotqft-dsh-run.json').exists():
            return run
        if not all((run / name).is_file() for name in
                   ('launch.json', 'worker/owner.json', 'worker/ledger.json')):
            return run
        launch = json.loads((run / 'launch.json').read_bytes())
        source = launch.get('resume_run')
        role = {'lattice-proposal': 'lattice', 'proposal-check': 'checks'}.get(launch.get('program'))
        if role is None or not isinstance(source, str) or not source:
            return run
        owner = json.loads((run / 'worker/owner.json').read_bytes())
        operations, session = run / 'worker/operations', run / 'session'
        if (owner.get('state') != 'closed' or owner.get('last_operation') is not None
                or owner_status(owner)['owner_alive']
                or not operations.is_dir() or any(operations.iterdir())
                or (run / 'worker/active.json').exists()
                or (session.exists() and any(session.iterdir()))
                or (run / 'turn.json').exists()):
            return run
        source = Path(source).resolve(strict=True)
        if (run / 'worker/ledger.json').read_bytes() != (source / 'worker/ledger.json').read_bytes():
            return run
        # Use the scientific owners' checkpoint readers for missing/changed
        # commitments; compare copied drafts and unregistered files as well.
        if role == 'lattice':
            study_handoff.reopen_lattice_run(run, checkpoint=True)
            if materials.names(run / role / 'drafts') != materials.names(source / role / 'drafts'):
                raise ValueError('Worker startup recovery found missing or additional drafts.')
        else:
            from autotqft.realization.proposal_check_program import check_checkpoint
            from autotqft.realization.lattice_task import read_task
            _, inputs, manifest = read_task(run / role / 'inputs', role='proposal_check')
            check_checkpoint(run, inputs, manifest)
        directories = [Path()]
        while directories:
            relative = directories.pop()
            directory = run / role / relative
            if directory.is_symlink():
                raise ValueError('Worker startup recovery cannot discard linked scientific material.')
            for name in materials.names(directory):
                path = relative / name
                if (run / role / path).is_dir() and not (run / role / path).is_symlink():
                    directories.append(path)
                elif materials.read(run / role, path.as_posix()) != materials.read(source / role, path.as_posix()):
                    raise ValueError('Worker startup recovery found changed scientific material.')
        run = source


def file_context(previous):
    """A native turn or tool handoff commits context; a startup signal does not."""
    for run in reversed(previous):
        if any((run / name).exists() for name in
               ('native-session.json', 'pending.json', 'access-failure.json')):
            return run
        terminal = run / 'turn.json'
        # The signal observer is installed before session creation. Other
        # terminal kinds come from native session events; their missing context
        # must reach the adapter's validation, never start another conversation.
        if terminal.exists() and json.loads(terminal.read_bytes()).get('kind') != 'interrupted':
            return run
    return None


def retain_candidate(root, candidate):
    """Retain selected product locators; recovery needs no producer invocation."""
    reference = candidate['reference']
    prefix = PurePosixPath(reference['resource']).parent
    for name in candidate['files']:
        materials.retain(root, str(prefix / name), candidate['files'].selected(name))
    for ref in [candidate['proposal']['category_resource'], *candidate['proposal'].get('research_context', [])]:
        name = PurePosixPath(ref['resource']).name
        _kind, raw = candidate['context'].selected(name)
        materials.retain(root, ref['resource'], raw)


def runtime_locations(runtime):
    """Bind operator paths before an invocation changes the working directory."""
    result = dict(runtime)
    for key in ('read_paths', 'runtime_paths'):
        result[key] = [str(Path(p).resolve()) for p in runtime[key]]
    if 'pool' in runtime:
        result['pool'] = str(Path(runtime['pool']).resolve())
    # Dereferencing a venv's executable can silently select system Python.
    result['python'] = os.path.abspath(runtime['python'])
    if sys.platform == 'linux' or 'bubblewrap' in runtime:
        launcher = runtime.get('bubblewrap', 'bwrap')
        if launcher is not None and not os.path.dirname(launcher):
            launcher = shutil.which(launcher)
        result['bubblewrap'] = None if launcher is None else str(Path(launcher).resolve())
    return result


class Host:
    def __init__(self, runtime=None, *, comparison_runtime=None, launch=None, time_allocation=None):
        # Ordinary-file grants belong to numerical/comparison episodes. A
        # standalone Worker receives its prepared task and confined tools only.
        self.runtime = None if runtime is None else runtime_locations(runtime)
        self.comparison_runtime = (None if comparison_runtime is None
                                   else runtime_locations(comparison_runtime))
        if any(grants.get('time_allocation') is not None
               for grants in (self.runtime or {}, self.comparison_runtime or {})):
            raise ValueError('Select the caller time_allocation separately from runtime grants; '
                             'the host derives each role restriction from that one selection.')
        self.launch = launch or self.launch_native
        self.review_seconds = research_invocation.interval((self.runtime or {}).get('review_interval_seconds', 300))
        self._lock_fd = None
        self.time_allocation = checked_allocation(time_allocation)
        self.investment = None
        self.investment_root = None
        self.owner_input = None

    def bind_investment(self, root):
        """A new Host must retain an original controlled caller's authority."""
        path = Path(root) / 'investment.json'
        if path.exists():
            selected_ref = None if self.owner_input is None else self.owner_input.reference
            grant, original_root, owner_ref = read_investment(root,
                expected=None if self.investment is None else (self.investment, self.investment_root),
                owner_input=selected_ref)
            if owner_ref is not None:
                from autotqft.realization import research_scope
                self.owner_input = research_scope.read(Path(owner_ref['file']).parent, expected=owner_ref)
            self.investment, self.investment_root = grant, original_root
        elif self.investment is not None:
            if Path(root).resolve() != self.investment_root:
                raise investment_control.InvestmentRequired()
            selected = {'binding': self.investment, 'root': str(self.investment_root)}
            if self.owner_input is not None:
                selected['owner_input'] = self.owner_input.reference
            store(path, selected)
        if self.investment is not None and Path(root).resolve() != self.investment_root:
            raise investment_control.InvestmentRequired()

    def investment_active(self):
        return investment_control.active(self.investment, self.investment_root)

    def investment_wait(self, root):
        return {'status': 'investment_required', 'host': str(root), 'inference_attempted': False,
                'reason': str(investment_control.InvestmentRequired())}

    def _unstarted_closure(self, root, closed, *, episode=False):
        """Receive Program's terminal selection while holding the original lock.

        Reservation and startup-only attempts do not prove role entry. Existing
        context readers and deliveries own that distinction; an episode must
        account for every role, not just its next unstarted one. No owner policy
        is inferred here, and existing work always keeps its receiving path.
        """
        if closed is None:
            return None
        if (not isinstance(closed, dict) or closed.get('status') not in ('ended', 'answered')
                or self.investment is None or closed.get('work') != self.investment['work']
                or closed.get('original_root') != str(root.resolve())):
            raise ValueError('Use the original Program terminal selection for unstarted closure.')
        hosts = root / 'hosts' if episode else root
        if worker_context(attempts(hosts, 'feedback' if episode else 'attempt')) is not None:
            return None
        if episode:
            for role in ('numerical', 'comparison'):
                previous = attempts(hosts, role)
                if ((root / (role + '-report.json')).exists()
                        or any((run / 'delivered.json').exists() for run in previous)
                        or file_context(previous) is not None):
                    return None
        # Known work above remains readable even when authority is unavailable.
        # For a never-started entry, confirm withdrawal before receiving closure.
        if self.investment_active():
            raise ValueError('Active investment cannot close as an unstarted original.')
        return {'status': closed['status'], 'host': str(root), 'inference_attempted': False,
                'reason': 'The owner explicitly closed this original before any retained role work.'}

    def inherit_allocation(self, previous):
        self.time_allocation = research_invocation.inherit_allocation(previous, self.time_allocation)

    def bind_allocation(self, root):
        self.time_allocation = research_invocation.bind_allocation(root, self.time_allocation)

    def allocation_expired(self):
        return self.time_allocation is not None and time.time() >= self.time_allocation['deadline']

    def allocation_wait(self, host, **details):
        return {**details, 'status': 'research_allocation_expired', 'host': str(host),
                'inference_attempted': False,
                'time_allocation': self.time_allocation,
                'reason': 'No additional work is allocated. Retain original jobs and evidence; '
                          'receive or safely stop accepted work, or explicitly renew this allocation.'}

    def launch_native(self, program, task, run, *, prompt='', resume=None):
        flags = {'lattice-proposal': '--lattice-task', 'proposal-check': '--check-task',
                 'research-files': '--file-config'}
        command = ['node', str(REPO / 'integrations/dsh/packages/bundle/lib/launch.js'),
                   '--program', program, flags[program], str(task), '--run-root', str(run),
                   '--keep-home', '--no-tmux-check']
        if resume is not None:
            command += ['--resume-run', str(resume)]
            if program == 'research-files':
                command.append(prompt)
        elif program == 'lattice-proposal':
            command.append(prompt or 'Read the prepared task and original feedback. '
                           'Choose and deliver the next research action using decide.')
        elif prompt:
            command.append(prompt)
        environment = dict(os.environ)
        environment.pop('AUTOTQFT_INVESTMENT', None)
        if self.investment is not None:
            if not Path(run).resolve().is_relative_to(self.investment_root):
                raise investment_control.InvestmentRequired()
            if resume is not None:
                if not Path(resume).resolve(strict=True).is_relative_to(self.investment_root):
                    raise investment_control.InvestmentRequired()
                research_invocation.check_invocation_root(run, context=resume)
            try:
                with investment_control.admit(self.investment, self.investment_root,
                                               original=resume is not None):
                    pass
            except investment_control.InvestmentUnavailable:
                if resume is None:
                    raise
                # Resume the original receiving context, still validated by the
                # native adapter. Keep its binding: each new calculation/command
                # checks authority at its owner and remains refused offline.
            environment['AUTOTQFT_INVESTMENT'] = json.dumps({
                'binding': self.investment, 'root': str(self.investment_root)})
        if self._lock_fd is not None:
            environment['AUTOTQFT_RESEARCH_LOCK_FD'] = str(self._lock_fd)
        for key in ('AUTOTQFT_NUMERICAL_EXECUTION', 'AUTOTQFT_NUMERICAL_CONTEXT',
                    'AUTOTQFT_SLOTS', 'AUTOTQFT_ALLOCATION', 'AUTOTQFT_RETAINED_ROOTS',
                    'AUTOTQFT_METHOD_ROOTS', 'AUTOTQFT_OPERATOR_ROOTS'):
            environment.pop(key, None)
        run.parent.mkdir(parents=True, exist_ok=True)
        # Preflight can fail before the launcher creates its run directory.
        # Retrying that unstarted host keeps all of its startup diagnostics.
        with run.with_suffix('.log').open('ab') as stream:
            return subprocess.run(command, env=environment, stdout=stream,
                                  stderr=subprocess.STDOUT, check=False,
                                  pass_fds=() if self._lock_fd is None else (self._lock_fd,)).returncode

    def prepare(self, root, candidate, question, category_root, *, history=(), checks=(),
                lattice_context=None):
        if self.investment is not None:
            # A controlled entry finishes its original question. A new episode
            # is prepared by the owner and accepted as an explicit next request.
            raise investment_control.InvestmentRequired()
        if self.runtime is None:
            raise ValueError('Numerical episodes require explicit ordinary-file runtime grants.')
        root = Path(root).resolve()
        # A checker invocation may expose only a bound locator. Select its
        # scientific original before crossing into ordinary-file receiving.
        checks = [materials.select(Path(p).parent, Path(p).name).path for p in checks]
        owners = [Path(category_root).resolve(), *(Path(p).resolve() for p in history)]
        owners += [value.path.parent for value in candidate['files'].originals.values()]
        if any(root.is_relative_to(owner) for owner in owners):
            raise ValueError('Create an episode outside its original evidence.')
        # The unchanged candidate and the current task are separate selections.
        # Validate their association before publishing or launching an episode.
        inherited_context(candidate['context'], current=lattice_context)
        if self.allocation_expired():
            raise AdmissionExpired(self.time_allocation['deadline'])
        root.mkdir(parents=True, exist_ok=False)
        self.bind_allocation(root)
        retain_candidate(root / 'candidate', candidate)
        declared = candidate['proposal'].get('physical_conditions')
        physical = (prepare_numerical_study(candidate['model'], declared) if declared is not None
                    else {'model': candidate['physical']})
        inputs = root / 'input'
        inputs.mkdir()
        for name, value in physical.items():
            store(inputs / (name + '.json'), value)
        question = study_handoff.numerical_research(question) or QUESTION
        store(inputs / 'question.json', question)
        history = [str(Path(p).resolve(strict=True)) for p in history]
        context = None
        if lattice_context is not None:
            context = {}
            destination = root / 'lattice-context'
            destination.mkdir()
            for name, (kind, raw) in lattice_context.items():
                path = destination / artifact_name(name)
                with path.open('xb') as stream:
                    stream.write(materials.data(raw))
                context[name] = {'kind': kind, **selected_file(path)}
        comparison = {}
        if self.comparison_runtime is not None:
            store(root / 'comparison-runtime.json', self.comparison_runtime)
            comparison['comparison_runtime'] = selected_file(root / 'comparison-runtime.json')
        store(root / 'episode.json', {'candidate': candidate['reference'],
            'category_root': str(Path(category_root).resolve(strict=True)),
            'inputs': text_files(inputs), 'history': history,
            'checks': [selected_file(p) for p in checks], 'lattice_context': context,
            **comparison})
        # Runtime paths and credentials never enter scientific products or prompts.
        store(root / 'runtime.json', self.runtime)
        return root

    def file_access(self, grants):
        """Observe the original file owner before spending an inference turn.

        This is not a retry of a scientific request or a scheduler observation.
        The existing caller owns waiting; errors returned by a reachable owner
        remain actionable configuration/operation failures.
        """
        environment = {key: os.environ[key] for key in ('PATH', 'SSH_AUTH_SOCK') if key in os.environ}
        environment.update(PYTHONPATH=str(REPO / 'prototype'), PYTHONDONTWRITEBYTECODE='1')
        observed = subprocess.run([sys.executable, '-B', str(REPO / 'integrations/dsh/research_files.py'),
                                   str(grants)], input=json.dumps({'operation': 'read',
                                       'arguments': {'path': '.', 'length': 1}}),
                                  text=True, capture_output=True, env=environment, check=False)
        answer = json.loads(observed.stdout)
        if answer.get('remote_control_unavailable') is True:
            return answer['error']
        if observed.returncode or 'error' in answer:
            raise RuntimeError(answer.get('error', 'File-owner access probe failed.'))
        if not isinstance(answer.get('result', {}).get('entries'), list):
            raise ValueError('File-owner access probe returned no valid observation.')
        return None

    def review_jobs(self, grants, names, timeout):
        """Bound one read-only pull; its failure says nothing about original work.

        End only this observation's local group on caller loss or query timeout.
        Accepted C commands have their own lifetime. Ordinary file operations,
        especially submissions, do not acquire this background-query deadline.
        """
        environment = {key: os.environ[key] for key in ('PATH', 'SSH_AUTH_SOCK') if key in os.environ}
        environment.update(PYTHONPATH=str(REPO / 'prototype'), PYTHONDONTWRITEBYTECODE='1')
        lifetime, owner = os.pipe()
        process, completed = None, False
        try:
            process = subprocess.Popen([sys.executable, '-B',
                str(REPO / 'integrations/dsh/research_files.py'), str(grants),
                '--observe-jobs', str(lifetime)],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                text=True, env=environment, start_new_session=True, pass_fds=(lifetime,))
            os.close(lifetime)
            lifetime = None
            stdout, stderr = process.communicate(json.dumps({'operation': 'job',
                'arguments': {'names': names, 'details': False}}), timeout=timeout)
            completed = True
        finally:
            # This also fences a child created before Popen returns its handle.
            # Process exit closes owner even when Python cannot run this finally.
            os.close(owner)
            if lifetime is not None:
                os.close(lifetime)
            if process is not None and not completed:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.communicate()
        answer = json.loads(stdout)
        if not isinstance(answer, dict):
            raise ValueError('File owner returned no observation envelope.')
        if process.returncode or 'error' in answer:
            raise RuntimeError(answer.get('error') or stderr[-4000:] or 'Job observation failed.')
        result = answer['result']
        if (not isinstance(result, dict) or not isinstance(result.get('jobs'), list)
                or any(not isinstance(row, dict) for row in result['jobs'])):
            raise ValueError('File owner returned no selected job observations.')
        return result

    def _files_role(self, root, role, reads, prompt):
        runtime = (self.comparison_runtime if role == 'comparison' and self.comparison_runtime is not None
                   else self.runtime)
        if runtime is None:
            raise ValueError('Ordinary-file research requires explicit runtime grants.')
        review_seconds = (self.review_seconds if runtime is self.runtime else
                          research_invocation.interval(runtime.get('review_interval_seconds', 300)))
        receipt = root / (role + '-report.json')
        if receipt.exists():
            return read_file_report(receipt, materialize=False)[0]
        workspace = root / role
        workspace.mkdir(exist_ok=True)
        hosts = root / 'hosts'
        hosts.mkdir(exist_ok=True)
        def read_delivery(path):
            if not path.exists():
                return None
            raw = json.loads(path.read_bytes())
            report = {'file': raw['file'], 'sha256': raw['sha256'], 'byte_count': raw['bytes']}
            for ref in [report, *raw.get('files', {}).values()]:
                if not checked_file(ref).resolve().is_relative_to(workspace):
                    raise ValueError('Delivered evidence is outside its scientific workspace.')
            return {'status': 'delivered', 'report': report, 'files': raw.get('files', {})}
        previous = attempts(hosts, role)
        # A durable delivery is usable even if the launcher subsequently failed.
        delivered = next((p / 'delivered.json' for p in reversed(previous)
                          if (p / 'delivered.json').is_file()), None)
        if delivered is None:
            context = file_context(previous)
            if context is None and not self.investment_active():
                return self.investment_wait(hosts)
            if context is None and self.allocation_expired():
                return self.allocation_wait(hosts, stage=role)
            handoff = next((p / 'pending.json' for p in reversed(previous)
                            if (p / 'pending.json').is_file()), None)
            pending = None if handoff is None else research_invocation.read_pause(handoff, review_seconds)
            # A pause can outlive a caller that exits before checkpointing.
            # Honor the latest committed time before launching another model.
            if (pending is not None and handoff.parent == context
                    and not (context / 'access-failure.json').exists()
                    and 'attention_error' not in pending and pending['review_at'] > time.time()
                    and not self.allocation_expired() and not pending.get('review_jobs')):
                return {'status': 'research_pending', 'host': str(context), 'stage': role, **pending}
            run = next_attempt(hosts, role, previous)
            if context is not None:
                prompt = ('Continue the same research task with your retained conversation. '
                          'Inspect current original job output and act on the next unresolved question. '
                          'Earlier observations remain dated evidence, not the current job state.')
            config = {**runtime, 'workspace': str(workspace),
                      'review_interval_seconds': review_seconds,
                      'read_paths': [*runtime['read_paths'], *map(str, reads)]}
            if self.investment is not None:
                config['investment'] = self.investment
                investment_control.require_private(self.investment, workspace=workspace,
                    reads=config['read_paths'], runtime=config['runtime_paths'])
                try:
                    restriction = None if self.investment_active() else str(investment_control.InvestmentRequired())
                except investment_control.InvestmentUnavailable as error:
                    if context is None:
                        raise
                    restriction = str(error)
                if restriction is not None:
                    prompt += '\n' + restriction
            if self.time_allocation is not None:
                config['time_allocation'] = self.time_allocation
                prompt += ('\nThe caller has allocated new work until Unix time '
                           + str(self.time_allocation['deadline']) + '. After expiry do not expand research; '
                           'inspect and receive original jobs, request supported safe stopping where appropriate, '
                           'and deliver the available evidence and unresolved questions. This allocation is '
                           'not a physical conclusion and does not relax accuracy. Accepted commands keep '
                           'their original identity and execution limits.')
            if role == 'comparison' and self.owner_input is not None:
                prompt += self.owner_input.comparison_guidance()
            while True:
                grants = root / (run.name + '-grants.json')
                if not grants.exists():
                    store(grants, config)
                    break
                prepared = json.loads(grants.read_bytes())
                if not continuing_grants(prepared, config):
                    raise ValueError('Continue with the host original file grants.')
                if prepared == config:
                    break
                # A failed preflight can retain grants without a host directory.
                # Keep that preparation immutable; an authorized transport handoff
                # gets a fresh record, but still resumes the same native context.
                run = hosts / (role + '-%04d' % (int(run.name.rsplit('-', 1)[1]) + 1))
            if (pending is not None and handoff.parent == context and pending.get('review_jobs')
                    and not (context / 'access-failure.json').exists()
                    and pending['review_at'] > time.time() and not self.allocation_expired()):
                # The same caller wakes for a bounded observation, not inference.
                # A late/failed pull never postpones the saved scientific review.
                deadline = pending['review_at']
                if self.time_allocation is not None:
                    deadline = min(deadline, self.time_allocation['deadline'])
                timeout = min(research_invocation.JOB_OBSERVATION_TIMEOUT_SECONDS,
                              max(.001, deadline - time.time()))
                observation, observation_error = None, None
                try:
                    observation = self.review_jobs(grants, pending['review_jobs'], timeout)
                except (OSError, ValueError, RuntimeError, KeyError, subprocess.SubprocessError) as error:
                    observation_error = research_invocation.failure_details(error)
                # C validates command receipts. A finished payload can warrant
                # review even if native allocation status is still unavailable.
                terminal = [] if observation is None else [row for row in observation['jobs']
                    if row.get('name') in pending['review_jobs'] and
                    (row.get('status') in {'completed', 'failed', 'stopped'} or row.get('command_exit'))]
                if not terminal and time.time() < deadline:
                    result = {'status': 'research_pending', 'host': str(context), 'stage': role,
                              **pending, 'inference_attempted': False,
                              'observe_at': time.time() + research_invocation.JOB_OBSERVATION_SECONDS}
                    if observation_error is not None:
                        result['observation_error'] = observation_error
                    elif observation is not None:
                        result['job_observation'] = observation
                    return result
                if terminal:
                    prompt += ('\nA caller-side read-only observation found selected original commands '
                               'finished before the saved review time. Inspect their original results; '
                               'completion is not scientific acceptance or proof of allocation release.\n'
                               + json.dumps([{'name': row['name'], 'status': row.get('status'),
                                              'command_exit': row.get('command_exit')}
                                             for row in terminal]) + '\n')
                elif observation_error is not None:
                    prompt += ('\nThe last optional result pull was unavailable; the original '
                               'scientific review is now due. Inspect original work before acting.\n'
                               + json.dumps(observation_error) + '\n')
            unavailable = self.file_access(grants)
            if unavailable is not None:
                # No new invocation, conversation or scientific request.
                # Retain the original pause/context; the same caller probes
                # again at its operational interval without invoking a model.
                result = {**research_invocation.access_wait(unavailable),
                        'stage': role, 'inference_attempted': False,
                        **({'host': str(context)} if context is not None else {})}
                return result
            if context is None and self.allocation_expired():
                return self.allocation_wait(hosts, stage=role)
            if pending is not None:
                # Same-role notes, not scientific authority or another role's
                # target-aware context. Original jobs/output remain the source.
                prompt += ('\nLast saved handoff from this research role (check against current output):\n'
                           + pending['reason'] + '\n')
            prompt += ('\nOn continuation, start with that handoff and inspect original jobs using '
                       'research_job. Read changed output and the needed sections of notes or method '
                       'help; a new invocation does not require rereading all documentation or history. '
                       'List existing jobs before submitting anything. Reuse original commands and results; a network '
                       'or inference interruption does not authorize a second solve. The workspace and '
                       'C jobs survive this host. If research needs later attention (including waiting '
                       'for resources before submission), save useful notes and use research_pause '
                       'with the next review interval and its reason. Choose the interval from the observed '
                       'stage, progress rate and next decision or possible intervention; review unfamiliar '
                       'initialization sooner. The host interval is a fallback, not a fixed cadence. '
                       'When particular original commands can enable the next decision before that time, '
                       'supply their returned execution names as review_jobs in research_pause. The caller '
                       'pulls their status without inference and resumes on completion or failure; '
                       'otherwise the saved review time still applies. Select useful result dependencies, '
                       'not peer work or results already received. '
                       'Remote-access failures are handled by the runtime with fixed-cadence probes '
                       'without inference. Do not schedule network recovery with research_pause. '
                       'For persistent PBS waiting, inspect the scheduler reason and use research_site to '
                       'review authorized destinations rather than only increasing the interval. '
                       'Distinguish temporary contention from placement/configuration problems. '
                       'For an unstarted queued job, research_job can adjust its destination to an eligible, '
                       'actually idle authorized host after checking input availability. This keeps the original '
                       'job; do not stop it or submit a replacement. After a lost reply inspect that same job. '
                       'If those observations or permissions are unavailable, identify the needed operator action. '
                       'The caller will return at that time even without '
                       'new output. Use research_finish only when delivering your final scoped assessment; '
                       'scientific uncertainty may remain in that assessment. Deliver your report, '
                       'selecting completed cited text records in files. Do not freeze mutable progress '
                       'or scratch; numerical arrays remain in their original files.')
            result, disposition = research_invocation.invoke(run,
                lambda: self.launch('research-files', grants, run, prompt=prompt,
                                    **({'resume': context} if context is not None else {})),
                lambda: read_delivery(run / 'delivered.json'), review_seconds)
            if disposition['status'] != 'delivered':
                return {**disposition, 'stage': role}
        else:
            # A new explicit entry may receive an earlier committed delivery,
            # including one retained during interruption, without relaunch.
            result = read_delivery(delivered)
        store(receipt, result)
        return result

    def _worker_role(self, program, task, hosts, role, read, *, prompt=''):
        """One attempt, or receipt of its already committed scientific product."""
        previous = attempts(hosts, role)
        context = worker_context(previous)
        if context is not None:
            delivery = read(context)
            if delivery is not None:
                return delivery, {'status': 'delivered', 'host': str(context),
                                  'delivery_available': True}
        if context is None and not self.investment_active():
            return None, self.investment_wait(hosts)
        if self.allocation_expired():
            return None, self.allocation_wait(context or hosts)
        run = next_attempt(hosts, role, previous)
        result, disposition = research_invocation.invoke(run,
            lambda: self.launch(program, task, run,
                **({'resume': context} if context is not None else {'prompt': prompt})),
            lambda: read(run), self.review_seconds)
        return result, disposition

    def receive(self, program, task, root, read, *, follow=True, retry_inference=False, prompt='',
                closed_original=None):
        """Receive one Worker role using the existing bounded invocation supervisor.

        Attempts are operational history, not new scientific rounds. Only the
        caller-supplied product reader can authorize delivery and further routing.
        Standalone proposer/check receiving needs no ordinary-file runtime;
        supplying one does not expose its file or execution grants to the Worker.
        """
        root = Path(root)
        root.mkdir(parents=True, exist_ok=True)
        delivery = None
        def step():
            nonlocal delivery
            delivery, outcome = self._worker_role(program, task, root, 'attempt', read, prompt=prompt)
            return outcome
        with research_invocation.exclusive(root) as descriptor:
            if descriptor is None:
                return None, {'status': 'host_active', 'host': str(root)}
            self.bind_investment(root)
            self.bind_allocation(root)
            closure = self._unstarted_closure(root, closed_original)
            if closure is not None:
                return None, closure
            previous_fd, self._lock_fd = self._lock_fd, descriptor
            try:
                outcome = research_invocation.supervise(step, root / 'continuation.json',
                    follow=follow, retry_inference=retry_inference,
                    admit_before=None if self.time_allocation is None else self.time_allocation['deadline'])
                return delivery, outcome
            finally:
                self._lock_fd = previous_fd

    def episode(self, root, *, follow=True, retry_inference=False, closed_original=None):
        """Follow one research episode, or explicitly hand re-entry to a caller.

        The host's attention timer never stops computation or decides science.
        Run this caller persistently; re-entry uses the saved review and files.
        """
        if self.runtime is None:
            raise ValueError('Numerical episodes require explicit ordinary-file runtime grants.')
        root = Path(root).resolve(strict=True)
        with research_invocation.exclusive(root) as descriptor:
            if descriptor is None:
                return {'status': 'host_active', 'episode': str(root)}
            self.bind_investment(root)
            self.bind_allocation(root)
            closure = self._unstarted_closure(root, closed_original, episode=True)
            if closure is not None:
                return {**closure, 'episode': str(root)}
            self._lock_fd = descriptor
            try:
                return research_invocation.supervise(lambda: self._episode(root),
                    root / 'continuation.json', follow=follow, retry_inference=retry_inference,
                    admit_before=None if self.time_allocation is None else self.time_allocation['deadline'])
            finally:
                self._lock_fd = None

    def _episode(self, root):
        root = Path(root).resolve(strict=True)
        selection = json.loads((root / 'episode.json').read_bytes())
        # Permissions stay fixed. A separately qualified operator handoff may
        # explicitly replace only the transport, retaining its original route.
        if not continuing_grants(json.loads((root / 'runtime.json').read_bytes()), self.runtime):
            raise ValueError('Continue with the episode original runtime grants.')
        selected_comparison = selection.get('comparison_runtime')
        if ((selected_comparison is None) != (self.comparison_runtime is None)
                or (selected_comparison is not None and not continuing_grants(
                    json.loads(checked_file(selected_comparison).read_bytes()), self.comparison_runtime))):
            raise ValueError('Continue with the episode original comparison runtime grants.')
        candidate = study_handoff.selected_proposal(selection['candidate'],
            category_root=selection['category_root'],
            read=lambda ref: materials.select(root / 'candidate', ref['resource'], ref))
        context = selection.get('lattice_context', selection.get('lattice_settings'))
        if context is not None:
            context = {name: (ref['kind'], materials.select(Path(ref['file']).parent,
                       Path(ref['file']).name, ref)) for name, ref in context.items()}
            if 'lattice_context' not in selection:
                # Older retained episodes selected only permissions/preferences.
                # Preserve their original scientific context without rewriting them.
                context = {**{name: candidate['context'].selected(name)
                              for name, (kind, _) in candidate['context'].items()
                              if kind in STANDING_CONTEXT - TASK_SETTINGS}, **context}
        current = inherited_context(candidate['context'], current=context)
        if self.owner_input is not None:
            self.owner_input.check_target(current)
        inputs = {name: checked_file(ref) for name, ref in selection['inputs'].items()}
        history = []
        for prior in selection['history']:
            prior = Path(prior)
            previous = json.loads((prior / 'numerical-report.json').read_bytes())
            checked_file(previous['report'])
            for ref in previous['files'].values():
                checked_file(ref)
            # Only this adapter's original blind inputs and numerical workspace
            # cross this boundary; comparison and proposer feedback never do.
            previous_input = json.loads((prior / 'episode.json').read_bytes())['inputs']
            history.extend(checked_file(ref) for ref in previous_input.values())
            history.append(prior / 'numerical')
        numerical_inputs = [*inputs.values(), *history]
        numerical = self._files_role(root, 'numerical', numerical_inputs,
            'You are independent numerical research. On first entry read the supplied model, physical conditions '
            '(absence means unspecified), question.json and the numerical API research guidance. '
            'No target answers are supplied. Use the methods available in this qualified runtime; '
            'choose informative methods and numerical settings within the requested physical scope, '
            'including sizes and points left open by the question. Address explicit size/geometry growth '
            'or retained-state refinement requests; explain any unperformed part and its reason instead '
            'of silently substituting an easier physical problem. Suggested tactics do not bind solver '
            'settings or allocations. Preserve '
            'actual H, geometry, physical scope, computational coverage, state precision and raw '
            'observations. Earlier numerical work, if supplied, retains its own input and scope. '
            'A changed parameter or physical restriction does not inherit an earlier spectrum. '
            'Make a useful scoped physical assessment and identify missing evidence without '
            'turning unavailable computation into a scientific rejection.')
        if numerical['status'] != 'delivered':
            return {**numerical, 'episode': str(root)}
        target = [raw.path for raw in comparison_materials(current).values()]
        comparison = self._files_role(root, 'comparison',
            [*numerical_inputs, root / 'numerical', *target],
            'Compare the original numerical observations and assessment with the selected physical target. '
            'For a supplied hypothesis use the declared predictions and source. '
            'For computed category data preserve the selected branch. State-sum center, given-braiding anyon data '
            'and a separately selected fermionic spin refinement have different subjects. '
            'Read the actual assumptions and '
            'geometry before matching data. This is independent target-aware comparison, not new '
            'numerical evidence. Optional finite-quantity helpers are documented in '
            'autotqft.realization.comparison_program; their conditional comparisons do not '
            'establish physical correspondence. No new solves. Preserve supported alternative physics and '
            'unresolved classification. Do not promote finite evidence to proof or treat absent '
            'or inapplicable measurements as refutation.\n\n'
            + study_handoff.COMPARISON_INQUIRY_GUIDANCE
            + study_handoff.TQFT_COMPARISON_GUIDANCE
            + '\nCite original files and deliver a report.')
        if comparison['status'] != 'delivered':
            return {**comparison, 'episode': str(root)}
        task = root / 'feedback-input'
        if not task.exists():
            study_handoff.prepare_scientific_feedback(task, candidate=candidate,
                model=inputs['model.json'], question=inputs['question.json'],
                physical_conditions=inputs.get('physical_conditions.json'),
                assessment=checked_file(numerical['report']), comparison=checked_file(comparison['report']),
                observations={k: checked_file(v) for k, v in numerical['files'].items()},
                comparisons={k: checked_file(v) for k, v in comparison['files'].items()},
                checks=[checked_file(ref) for ref in selection['checks']], context=context)
        decision, disposition = self._worker_role('lattice-proposal', task, root / 'hosts', 'feedback',
            lambda current: study_handoff.read_lattice_decision(current, checkpoint=True, task=task),
            prompt='Read both original reports and decide the next research action.')
        return {**disposition, 'status': 'feedback_ready' if disposition['status'] == 'delivered' else disposition['status'],
                'stage': 'lattice_feedback', 'episode': str(root), 'feedback_run': disposition['host']}


def continue_research(root):
    """Select an explicitly deferred routing decision, not a new inquiry.

    This is completed-caller reuse, not recovery of an interrupted operation.
    The original decision/product readers remain responsible for their evidence.
    Completed episodes retain the complete blind history needed by their successor.
    """
    root = Path(root).resolve(strict=True)
    result_path = root / 'research/result.json'
    result = json.loads(result_path.read_bytes())
    if result['status'] not in {'study_limit_reached', 'research_round_limit_reached',
                                'check_round_limit_reached', 'research_continuation_required',
                                'candidate_checks_required', 'definition_or_source_repair_required',
                                'research_allocation_expired'}:
        raise ValueError('Continue an allocation-deferred decision; recover pending operations at their original episode.')
    if result.get('pending_episode', {}).get('episode'):
        raise ValueError('Receive the original pending episode before continuing research.')
    if result['status'] == 'research_allocation_expired' and result.get('stage'):
        raise ValueError('Receive the retained partial research/check stage at its original inputs '
                         'before routing a new round; do not repeat completed checks.')
    request_path = root / 'request.json'
    request = json.loads(request_path.read_bytes()) if request_path.exists() else None
    episodes = [Path(row['episode']).resolve(strict=True) for row in result.get('studies', [])
                if row['status'] == 'feedback_ready']
    continued = root / 'continued.json'
    if not episodes and continued.exists():
        episodes = [Path(json.loads(continued.read_bytes())['episode']).resolve(strict=True)]
    if episodes:
        episode = episodes[-1]
        history = [*json.loads((episode / 'episode.json').read_bytes())['history'], str(episode)]
    elif request is not None:
        history = request['history']
    else:
        raise ValueError('The original caller did not retain its history; select an original episode explicitly.')
    question = result.get('numerical_research')
    subject = result.get('numerical_research_subject')
    if question is not None and 'numerical_research_subject' not in result:
        # Recover the actual selecting record for retained pre-merge outputs;
        # never assign a stale question to whichever candidate is selected now.
        decision = study_handoff.read_lattice_decision(result['research_run']) if result.get('research_run') else None
        if decision and decision.get('numerical_research') == question and decision.get('candidate'):
            ref = decision['candidate']
            record = json.loads(materials.read(Path(result['research_run']) / 'lattice', ref['resource'], ref))
            subject = study_handoff.numerical_subject(record)
        elif history:
            prior = Path(history[-1])
            selection = json.loads((prior / 'episode.json').read_bytes())
            if json.loads(checked_file(selection['inputs']['question.json']).read_bytes()) == question:
                ref = selection['candidate']
                record = json.loads(materials.read(prior / 'candidate', ref['resource'], ref))
                subject = study_handoff.numerical_subject(record)
        if subject is None:
            raise ValueError('The retained question has no physical-subject binding; select an original episode explicitly.')
    return {'research_run': result['research_run'], 'candidate': result['candidate'],
            'history': history, 'previous_result': selected_file(result_path),
            'question': question, 'question_subject': subject,
            'category_root': None if request is None else request['category_root'],
            'time_allocation': checked_allocation(json.loads((root / 'time-allocation.json').read_bytes())
                if (root / 'time-allocation.json').exists() else result.get('time_allocation'))}


def main():
    from autotqft.realization.research_loop import run_lattice_research
    parser = argparse.ArgumentParser(description=__doc__)
    start = parser.add_mutually_exclusive_group(required=True)
    start.add_argument('--proposal-task', help='Existing prepared lattice inputs, including selected theory data.')
    start.add_argument('--research-run', help='Committed lattice decision to follow.')
    start.add_argument('--continue-episode', help='Continue original workspaces and C jobs; do not submit a new episode.')
    start.add_argument('--continue-research', help='Previous caller output at an allocation boundary; explicitly grant additional work while preserving its latest decision, candidate and blind study history.')
    parser.add_argument('--category-root', '--target', required=True, help='Original category directory or supplied target JSON file.')
    parser.add_argument('--runtime', required=True, help='Numerical ordinary-file runtime grants without workspace; backend and remote owner are explicit. Never commit credentials.')
    parser.add_argument('--comparison-runtime', help='Optional separate research-files grants for target-aware comparison; retain the same selection on re-entry.')
    parser.add_argument('--output', required=True, help='Fresh routing output; original scientific files stay with their owners.')
    parser.add_argument('--max-studies', type=int, required=True, help='Additional episodes, not a scientific criterion.')
    parser.add_argument('--time-allocation', help='Explicit JSON time allocation: original started_at, absolute deadline and previous_deadlines. Continuations inherit it unless explicitly renewed; expiry stops new admissions, not accepted jobs.')
    parser.add_argument('--max-check-rounds', type=int, default=1)
    parser.add_argument('--max-research-rounds', type=int, default=1)
    parser.add_argument('--completed-check-run', help='Reuse a completed independent candidate check after checking its original inputs; continue at lattice feedback.')
    parser.add_argument('--once', action='store_true', help='Return after one invocation; the caller owns any pending re-entry. Default follows scheduled reviews.')
    parser.add_argument('--retry-inference', action='store_true',
        help='Explicitly renew an exhausted inference retry allowance for --continue-episode after inspecting the failure.')
    args = parser.parse_args()
    if args.retry_inference and not args.continue_episode:
        parser.error('--retry-inference requires --continue-episode.')
    root = Path(args.output).resolve()
    owners = [args.category_root, args.proposal_task, args.research_run,
              args.continue_episode, args.continue_research, args.completed_check_run]
    if any(root.is_relative_to(Path(p).resolve()) for p in owners if p is not None):
        parser.error('Place routing output outside selected scientific and invocation inputs.')
    if min(args.max_studies, args.max_check_rounds, args.max_research_rounds) < 0:
        parser.error('Research allocations must be nonnegative; they are not scientific stopping rules.')
    root.mkdir(parents=True, exist_ok=False)
    host = Host(json.loads(Path(args.runtime).read_bytes()), comparison_runtime=(
        None if args.comparison_runtime is None else json.loads(Path(args.comparison_runtime).read_bytes())),
        time_allocation=None if args.time_allocation is None else json.loads(Path(args.time_allocation).read_bytes()))
    history = []
    selected = None
    question, question_subject = None, None
    previous_result = None
    if args.continue_research:
        previous = continue_research(args.continue_research)
        host.inherit_allocation(previous['time_allocation'])
        if (previous['category_root'] is not None
                and Path(previous['category_root']).resolve() != Path(args.category_root).resolve()):
            raise ValueError('Continue the original target; another category is a separate inquiry.')
        research = Path(previous['research_run']) if previous['research_run'] else None
        selected, history = previous['candidate'], previous['history']
        question, question_subject = previous['question'], previous['question_subject']
        previous_result = previous['previous_result']
    elif args.continue_episode:
        received = host.episode(args.continue_episode, follow=not args.once,
                                retry_inference=args.retry_inference)
        host.bind_allocation(root)
        store(root / 'continued.json', received)
        if received['status'] != 'feedback_ready':
            print(json_text(received))
            return 1
        research = Path(received['feedback_run'])
        original = Path(args.continue_episode).resolve(strict=True)
        selection = json.loads((original / 'episode.json').read_bytes())
        history = [*selection['history'], str(original)]
        question = json.loads(checked_file(selection['inputs']['question.json']).read_bytes())
        record = json.loads(materials.read(original / 'candidate',
            selection['candidate']['resource'], selection['candidate']))
        question_subject = study_handoff.numerical_subject(record)
        selected = {'candidate_root': str(original / 'candidate'),
                    'candidate_reference': selection['candidate'],
                    'revision': PurePosixPath(selection['candidate']['resource']).parent.name,
                    'checks': [str(checked_file(ref)) for ref in selection['checks']]}
    elif args.proposal_task:
        host.bind_allocation(root)
        research = root / 'proposal-run'
        task = Path(args.proposal_task).resolve()
        _, disposition = host.receive('lattice-proposal', task, research,
            lambda current: study_handoff.read_lattice_decision(current, checkpoint=True, task=task), follow=not args.once,
            prompt='Read the prepared research question and deliver a cited decide action.')
        if disposition['status'] != 'delivered':
            print(json_text({**disposition, 'stage': 'lattice-proposal', 'run': str(research)}))
            return 1
        research = Path(disposition['host'])
    else:
        research = Path(args.research_run).resolve(strict=True)

    host.bind_allocation(root)
    store(root / 'request.json', {'category_root': str(Path(args.category_root).resolve(strict=True)),
        'history': history, 'previous_result': previous_result,
        'additional_studies': args.max_studies, 'additional_research_rounds': args.max_research_rounds,
        'additional_check_rounds': args.max_check_rounds,
        **({'time_allocation': host.time_allocation} if host.time_allocation is not None else {})})

    def study(directory, candidate, question, checks, *, lattice_context):
        if host.allocation_expired():
            return host.allocation_wait(directory, stage='numerical_episode')
        try:
            host.prepare(directory, candidate, question, args.category_root,
                history=history, checks=checks, lattice_context=lattice_context)
        except AdmissionExpired:
            # Preparation refused before creating an episode. Keep the same
            # renewable boundary as the precheck, without masking input errors
            # or permitting a prepared episode to restart as fresh research.
            return host.allocation_wait(directory, stage='numerical_episode')
        result = host.episode(directory, follow=not args.once)
        if result['status'] == 'feedback_ready':
            history.append(str(directory))
        return result

    result = run_lattice_research(root / 'research', research_run=research,
        candidate=selected, question=question, question_subject=question_subject,
        category_root=Path(args.category_root).resolve(strict=True), launch=host.launch,
        completed_check_run=args.completed_check_run,
        max_rounds=args.max_research_rounds, max_check_rounds=args.max_check_rounds,
        max_studies=args.max_studies, study=study,
        time_allocation=host.time_allocation,
        receive=lambda *a: host.receive(*a, follow=not args.once))
    print(json_text(result))
    return 1 if result['status'] in research_invocation.INCOMPLETE else 0


if __name__ == '__main__':
    raise SystemExit(main())
