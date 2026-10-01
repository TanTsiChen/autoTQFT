"""Connect selected numerical experiments to existing C jobs.

Trusted preparation chooses the shared pool and research allocation. Model tools
select known experiments, thread allocations and memory estimates, without supplying code,
paths, stage argv, another task's job or a different physical definition.
The compute producer stays immutable; collection supplies the same attempts
to a fresh numerical analysis context with its declared research inputs.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path
import re
import uuid
import fcntl

from autotqft.realization.numerical_execution import LocalExecution, numerical_sources, TERMINAL
from autotqft.realization import numerical_storage as storage


EXPERIMENT_STAGES = [{"id": "experiment", "argv": ["python", "-B", "-m", "autotqft.realization.numerical_program",
    "execute", "--task", "../input/task", "--plan", "../input/experiment.json", "--output", "study"],
    "required_outputs": ["study/worker/ledger.json", "study/numerical/computation.json"]}]


MEASUREMENT_STAGES = [{"id": "measurement", "argv": ["python", "-B", "-m", "autotqft.realization.numerical_program",
    "execute-measurement", "--measurement", "../input/measurement.json", "--output", "measurement"],
    "required_outputs": ["measurement/result.json"]}]


def computation_inputs(inputs):
    """A solve uses its physical model and numerical policy, not agent history."""
    return {name: inputs[name] for name in ('model.json', 'policy.json')}


def measurement_stages(stages):
    """Recognize the selected measurement, including retained context-bearing jobs."""
    contextual = deepcopy(MEASUREMENT_STAGES)
    contextual[0]['argv'][5:5] = ['--task', '../input/task']
    return stages in (MEASUREMENT_STAGES, contextual)


def retained_task_bindings(specification, bindings):
    """Check whichever original task files a retained computation actually used."""
    names = [name.removeprefix('input/task/') for name in specification['files'] if name.startswith('input/task/')]
    if any(name not in bindings for name in names):
        raise ValueError('The calculation includes an unprovided research input.')
    return {'task/'+name: bindings[name] for name in names}


def execution_estimate(request, inputs):
    """Add the persistent driver and text-context allowance to method storage.

    The method already counts the compute interpreter and native workspaces.
    C observes that process group plus its separate driver. Serialized task
    text can coexist as bytes, decoded JSON and retained catalogue entries;
    keep an explicit empirical expansion margin for those copies. Binary MPS
    inputs are counted by the method and are not charged a second time here.
    These are planning allowances, not runtime termination thresholds.
    """
    method = request.get('resource_estimate', {}).get('estimated_peak_bytes')
    if method is None:
        return None
    driver, context = 64*2**20, 16*sum(len(raw) for raw in inputs.values())
    return {'estimated_peak_bytes': method+driver+context,
            'method_peak_bytes': method, 'driver_allowance_bytes': driver,
            'task_context_allowance_bytes': context,
            'scope': 'One persistent numerical job including its driver and supplied text context; empirical planning margins, not an RSS guarantee or a kill threshold. The separate research agent is outside this job.'}


def preview(task, pool, *, threads=None, memory_bytes=None, wall_seconds=None, review_after_seconds=None):
    """Observe resources without turning current capacity into caller limits.

    Return caller ceilings, current resources and the supplied instance's method
    requirements separately. Only C submission decides whether a selected job
    can run. Keep original requested sizes and preflight nonresults; do not infer
    runtime or reduce scientific requests from temporary headroom.
    """
    from autotqft.realization.numerical_program import task_inputs, method_request
    inputs = task_inputs(task, check_frames=False)
    report = _allocation(inputs, pool, threads=threads, memory_bytes=memory_bytes,
                         wall_seconds=wall_seconds, review_after_seconds=review_after_seconds)
    preflight = method_request(json.loads(inputs['model.json']), report['policy'])
    estimate = execution_estimate(preflight, computation_inputs(inputs))
    if estimate is not None:
        preflight['execution_resource_estimate'] = estimate
    return {**report, 'supplied_instance_preflight': preflight}


def _validate_allocation(*, threads, memory_bytes, wall_seconds, review_after_seconds):
    if ((threads is not None and (type(threads) is not int or threads <= 0)) or
            (memory_bytes is not None and (type(memory_bytes) is not int or memory_bytes <= 0)) or
            any(value is not None and (type(value) not in (int, float) or
                not math.isfinite(value) or value <= 0) for value in (wall_seconds, review_after_seconds))):
        raise ValueError("Positive local allocations and optional positive time estimates/review intervals are required.")


def _allocation(inputs, pool, *, threads, memory_bytes, wall_seconds, review_after_seconds):
    """Preview current capacity; temporary shortages do not invalidate a policy."""
    from autotqft.realization.numerical_program import binding, validate_policy
    _validate_allocation(threads=threads, memory_bytes=memory_bytes, wall_seconds=wall_seconds,
                         review_after_seconds=review_after_seconds)
    policy = json.loads(inputs["policy.json"])
    resources = LocalExecution(pool).resources()
    # This value can be passed directly to prepare. Preserve omitted ceilings:
    # the resource observation is neither an authorization nor a memory prior.
    allocation = {"threads": threads, "memory_bytes": memory_bytes, "wall_seconds": wall_seconds}
    if review_after_seconds is not None:
        allocation["review_after_seconds"] = review_after_seconds
    report = {"input_bindings": {name: binding(raw) for name, raw in inputs.items()},
              "requested_limits": {"threads": threads, "memory_bytes": memory_bytes},
              "execution_defaults": {"wall_seconds_estimate": wall_seconds,
                                     "review_after_seconds": review_after_seconds},
              "resources": resources, "allocation": allocation,
              "scope": "resource validation only; no experiment selection, reservation or runtime forecast"}
    # A connection ceiling is not a selected job's requirement. Comparing the
    # ceiling (or the whole pool) with free memory would falsely defer work that
    # fits. The single admission decision belongs to LocalExecution.submit.
    validate_policy(policy)
    return {**report, "status": "planned", "policy": policy}


def prepare(task, pool, output, *, threads=None, memory_bytes=None, wall_seconds=None, review_after_seconds=None):
    """Connect to C with optional explicit ceilings, independently of capacity.

    This trusted connection value is independent of numerical memory priors.
    It neither selects a scientific experiment nor reserves a job's memory.
    Current pool/host capacity is observed when previewing or admitting work.
    """
    from autotqft.realization.numerical_program import task_inputs, encoded, binding
    inputs = task_inputs(task, check_frames=False)
    output = Path(output)
    storage.require_external_output(output, storage.task_owners(task) | {Path(pool)/'jobs'})
    if output.exists() or output.is_symlink():
        raise ValueError("Use a fresh local execution receipt outside the physical task.")
    executor = LocalExecution(pool)
    _validate_allocation(threads=threads, memory_bytes=memory_bytes, wall_seconds=wall_seconds,
                         review_after_seconds=review_after_seconds)
    receipt = {"pool": str(executor.root), "session_id": uuid.uuid4().hex,
               "input_bindings": {name: binding(raw) for name, raw in inputs.items()},
               "allocation": {"threads": threads, "memory_bytes": memory_bytes,
                              "wall_seconds": wall_seconds, "review_after_seconds": review_after_seconds}, "jobs": {}}
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as stream:
        stream.write(encoded(receipt))
    return {"status": "research_execution_connected", "input_bindings": receipt["input_bindings"],
            "allocation": receipt["allocation"], "scope": "No experiment selected, prepared or submitted."}



def authorize(task, pool, output, *, reason, threads=None, memory_bytes=None,
              wall_seconds=None, review_after_seconds=None):
    """Trusted explicit operational change; retain science and accepted jobs.

    Omitted ceilings remove a connection restriction, not the pool's physical
    admission checks. This is an operator interface, never a research-agent tool.
    """
    from autotqft.realization.numerical_program import task_inputs, binding, encoded
    _validate_allocation(threads=threads, memory_bytes=memory_bytes, wall_seconds=wall_seconds,
                         review_after_seconds=review_after_seconds)
    if not isinstance(reason, str) or not reason.strip() or len(reason) > 8192:
        raise ValueError('An authorization change needs an explicit operational reason.')
    inputs = task_inputs(task, check_frames=False)
    path = Path(output)
    storage.require_external_output(path, storage.task_owners(task) | {Path(pool)/'jobs'})
    with path.with_suffix(path.suffix+'.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        config = json.loads(path.read_bytes())
        if (Path(config['pool']).resolve() != Path(pool).resolve() or
                config['input_bindings'] != {name: binding(raw) for name, raw in inputs.items()}):
            raise ValueError('Authorization must retain the original numerical task and execution pool.')
        config['allocation'] = dict(threads=threads, memory_bytes=memory_bytes,
            wall_seconds=wall_seconds, review_after_seconds=review_after_seconds)
        config['authorization_reason'] = reason
        temporary = path.with_suffix(path.suffix+'.pending')
        temporary.write_bytes(encoded(config))
        temporary.replace(path)
    return {'status': 'research_execution_authorized', 'allocation': config['allocation'], 'reason': reason}


def execution_context(session):
    """Separate actual restrictions from estimates and observation scheduling.

    Existing receipts keep their original allocation bytes. This is the one
    research-facing interpretation of those connection settings, not a new
    authorization or a mutation of accepted numerical jobs.
    """
    if session.executor is None:
        return {'execution_authorization': None, 'execution_defaults': None}
    config = session.executor['config']
    settings = config['allocation']
    return {'execution_authorization': {
            'limits': {key: settings.get(key) for key in ('threads', 'memory_bytes')},
            'explicit_update': 'authorization_reason' in config,
            'reason': config.get('authorization_reason'),
            'scope': 'Current resource restrictions; an explicit update supersedes historical resource notes. Omitted ceilings are not inferred from host observations. Existing dispatched allocations remain unchanged.'},
            'execution_defaults': {'wall_seconds_estimate': settings.get('wall_seconds'),
                                   'review_after_seconds': settings.get('review_after_seconds')}}


def connection_owners(receipt):
    """C owns its job directories even before an output has been collected."""
    from autotqft.realization.resource_read import read_file
    path = Path(receipt)
    config = json.loads(read_file(path.parent, path.name))
    return {Path(config['pool'])/'jobs'}


def _attach_job(session, job):
    # A selected job is already a dependency while prepared, running or pending
    # collection. Location does not grant a scientific result or a collection.
    if not job.collected:
        storage.register(session.root, 'jobs', job.key, job.pool.root/'jobs'/job.job)
    job.study_root = session.root
    config = session.executor['config']
    job.authorization = ({'memory_bytes': config['allocation']['memory_bytes'],
                          'threads': config['allocation']['threads'], 'reason': config['authorization_reason']}
                         if 'authorization_reason' in config else None)
    session.jobs[job.key] = job
    session.ledger['jobs'][job.key] = job.ledger


def connect(session, receipt, inputs):
    """Reconnect submitted experiments by their original C identities."""
    from autotqft.realization.numerical_program import binding, install_experiment
    from autotqft.realization.study_handoff import read_file
    path = Path(receipt)
    config = json.loads(read_file(path.parent, path.name))
    if (set(config)-{"authorization_reason"} != {"pool", "session_id", "input_bindings", "allocation", "jobs"} or
            config["input_bindings"] != {name: binding(raw) for name, raw in inputs.items()}):
        raise ValueError("Research execution configuration differs from this numerical task.")
    # A connection is a mutable job index, possibly inside an older invocation.
    # It must still remain separate from the scientific files it consumes.
    storage.require_external_output(path, storage.evidence_owners(session.root) | {Path(config['pool'])/'jobs'})
    session.executor = {"path": path, "inputs": inputs, "config": config}
    restored = deepcopy(session.ledger.get("jobs", {}))
    if any(key not in config["jobs"] for key, job in restored.items() if not job.get("collection")):
        raise ValueError("The connection lost an unfinished numerical experiment.")
    session.ledger.setdefault("jobs", {})
    for key in dict.fromkeys([*restored, *config["jobs"]]):
        previous = restored.get(key)
        request = config['jobs'].get(key)
        if key in config['jobs'] and (not isinstance(request, dict) or set(request) != {'job', 'request'}):
            raise ValueError('Unexpected local numerical execution configuration.')
        if previous is not None and request is not None and any(
                previous[field] != request[field] for field in ('job', 'request')):
            raise ValueError("The connection changed a continued experiment's identity.")
        if previous is not None and previous.get('collection'):
            # Session restoration already checked the complete retained evidence.
            # A connection index is not a reason to reopen its retired producer.
            job = StudyJob(None, inputs, collected=(key, previous))
        else:
            job = StudyJob({"pool": config["pool"], **request}, inputs)
        if job.key != key:
            raise ValueError("A recorded numerical job changed its selected experiment.")
        if job.experiment is not None:
            install_experiment(session, **job.experiment)
        if previous is not None:
            job.ledger = previous
        _attach_job(session, job)


def submit_experiment(session, key, allocation):
    """Bind one agent-selected experiment before launch; retries reuse that job."""
    from autotqft.realization.numerical_program import encoded, mps_input_references, mps_input_path
    from autotqft.realization.study_handoff import read_file
    if session.executor is None or key not in session.experiments:
        raise ValueError("A connected execution pool and a frozen numerical experiment are required.")
    if key in session.jobs:
        if set(allocation)-{'memory_bytes'}:
            raise ValueError("Only a memory estimate can be revised before dispatch; scientific and thread settings stay frozen.")
        return session.jobs[key].submit(memory_bytes=allocation.get('memory_bytes'))
    if key in session.runs:
        raise ValueError("The selected experiment has already run.")
    document, request = session.experiments[key]
    if request['availability'] == 'ready' and not session.experiment_budget()['remaining_runs']:
        raise ValueError("The declared experiment count is exhausted.")
    inputs = {"task/" + name: raw for name, raw in computation_inputs(session.executor['inputs']).items()}
    inputs["experiment.json"] = encoded({"document": document, "request": request})
    for name, reference in mps_input_references(request).items():
        source = mps_input_path(session, request, name, reference)
        read_file(source.parent, source.name, reference['arrays'], check_only=True)
        inputs[name] = source
    estimate = request.get('execution_resource_estimate', request.get('resource_estimate', {}))
    return _submit(session, key, inputs, EXPERIMENT_STAGES, estimate, allocation)


def measurement_identity(payload, inputs):
    """Identify selected science in an existing frozen measurement catalogue."""
    from autotqft.realization.numerical_program import binding, encoded, measurement_dependencies
    history = json.loads(inputs['history.json']) if 'history.json' in inputs else None
    def read(ref):
        name = ref['resource']
        if name in payload['resources']:
            raw = payload['resources'][name].encode()
        else:
            _, study, resource = name.split('/', 2)
            raw = history['studies'][int(study[1:])-1]['files'][resource].encode()
        if binding(raw) != {k: ref[k] for k in ('sha256', 'byte_count')}:
            raise ValueError('A frozen measurement changed its selected evidence.')
        return json.loads(raw)
    identity = {k: payload[k] for k in ('request', 'sources')}
    dependencies = measurement_dependencies(payload['request'], payload['ledger'], read, history=history)
    if dependencies:
        identity['dependencies'] = dependencies
    return encoded(identity)


def submit_measurement(session, params, allocation):
    """Submit a selected ordinary measurement, preserving its physical sources."""
    from autotqft.realization.numerical_program import prepare_measurement
    if session.executor is None:
        raise ValueError('Connect the existing execution pool before submitting a measurement.')
    preview, inputs = prepare_measurement(session, params)
    payload = json.loads(inputs['measurement.json'])
    identity = measurement_identity(payload, session.executor['inputs'])
    key = 'nexec-' + hashlib.sha256(session.executor['config']['session_id'].encode()+identity).hexdigest()[:32]
    if key in session.jobs:
        if set(allocation)-{'memory_bytes'}:
            raise ValueError('Only the memory estimate can change before dispatch of the same measurement.')
        return session.jobs[key].submit(memory_bytes=allocation.get('memory_bytes'))
    estimate = execution_estimate(preview, {name: raw for name, raw in inputs.items() if isinstance(raw, bytes)})
    return _submit(session, key, inputs, MEASUREMENT_STAGES, estimate, allocation)


def _submit(session, key, inputs, stages, estimate, allocation):
    from autotqft.realization.numerical_program import encoded
    path = session.executor['path']
    # One accepted-request index and the existing C owner for both operations.
    with path.with_suffix(path.suffix + '.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        config = json.loads(path.read_bytes())
        if key in config['jobs']:
            job = StudyJob({'pool': config['pool'], **config['jobs'][key]}, session.executor['inputs'])
            if job.experiment is not None:
                same = job.experiment == json.loads(inputs['experiment.json'])
            else:
                payload = json.loads(inputs['measurement.json'])
                same = measurement_identity(payload, session.executor['inputs']) == measurement_identity(
                    job.measurement, session.executor['inputs'])
            if not same:
                raise ValueError('Another session bound this identifier to a different calculation.')
        else:
            pool = LocalExecution(config['pool'])
            grant = {**config['allocation'], 'memory_bytes': estimate.get('estimated_peak_bytes',
                         config['allocation']['memory_bytes'] or pool.config['memory_bytes']),
                     **allocation}
            if (grant['threads'] is not None and config['allocation']['threads'] is not None
                    and grant['threads'] > config['allocation']['threads']):
                raise ValueError('The job thread allocation exceeds the explicit study ceiling.')
            job_id = key if stages == MEASUREMENT_STAGES else 'nexec-' + hashlib.sha256(
                config['session_id'].encode()+inputs['experiment.json']).hexdigest()[:32]
            checkout = Path(__file__).resolve().parents[3]
            if (pool.root/'jobs'/job_id/'request.json').exists():
                prepared = pool.prepared(job_id, load_inputs=False)
                from autotqft.realization.numerical_program import binding, file_binding
                bindings = {name: file_binding(raw) if isinstance(raw, Path) else binding(raw) for name, raw in inputs.items()}
                original = {name.removeprefix('input/'): ref for name, ref in prepared['specification']['files'].items()
                            if name.startswith('input/')}
                if stages == MEASUREMENT_STAGES:
                    frozen = json.loads(prepared['inputs']['measurement.json'].read_bytes())
                    if measurement_identity(frozen, session.executor['inputs']) != measurement_identity(
                            json.loads(inputs['measurement.json']), session.executor['inputs']):
                        raise ValueError('A previous preparation differs from this measurement.')
                    # Recover the original prepared bytes, not today's incidental
                    # catalogue. All task and physical archive bindings still match.
                    bindings['measurement.json'] = original['measurement.json']
                if original != bindings or prepared['specification']['stages'] != stages:
                    raise ValueError('A previous preparation differs from this calculation.')
                identity = {'job': job_id, 'request': prepared['request']}
            else:
                identity = pool.prepare(source_root=checkout, source_paths=numerical_sources(checkout), inputs=inputs,
                    stages=deepcopy(stages), request_id=job_id,
                    memory_capacity_bytes=config['allocation']['memory_bytes'], **grant)
                identity = {k: identity[k] for k in ('job', 'request')}
            # Do not accept a request that cannot subsequently be reconnected.
            job = StudyJob({'pool': config['pool'], **identity}, session.executor['inputs'])
            config['jobs'][key] = identity
            temporary = path.with_suffix(path.suffix + '.pending')
            temporary.write_bytes(encoded(config))
            temporary.replace(path)
    _attach_job(session, job)
    return job.submit()


def execution_observation(record):
    """Expose numerical execution costs without process identities or paths."""
    fields = {"state", "stage", "completed_stages", "total_stages", "observed_at",
              "elapsed_seconds", "sampled_rss_bytes", "sampled_peak_rss_bytes", "reason",
              "allocated_threads", "sampled_stage_cpu_seconds", "sampled_stage_cpu_cores",
              "sampled_stage_peak_cpu_cores", "sampled_stage_process_threads", "sampled_cpu_seconds",
              "cpu_observation_status", "incomplete_cpu_samples", "memory_observation_status",
              "incomplete_memory_samples", "estimate_exceeded", "budget_exceeded", "observation_write_failures",
              "memory_estimate_bytes", "memory_estimate_revisions", "stages"}
    return {k: v for k, v in record.items() if k in fields}


class StudyJob:
    def __init__(self, receipt, inputs, *, collected=None):
        from autotqft.realization.study_handoff import read_file
        if collected is not None:
            self.key, self.ledger = collected
            self.job = self.ledger['job']
            self.experiment_id = None if 'measurement_request' in self.ledger else self.key
            self.experiment = self.measurement = self.pool = None
            return
        if isinstance(receipt, dict):
            config = receipt
        else:
            path = Path(receipt)
            config = json.loads(read_file(path.parent, path.name))
        if set(config) != {"pool", "job", "request"}:
            raise ValueError("Unexpected local numerical execution configuration.")
        self.pool = LocalExecution(config["pool"])
        prepared = self.pool.prepared(config['job'], load_inputs=False)
        stages = prepared['specification']['stages']
        from autotqft.realization.numerical_program import binding, mps_input_references
        expected = retained_task_bindings(prepared['specification'], {name: binding(raw) for name, raw in inputs.items()})
        self.experiment, self.measurement = None, None
        if stages == EXPERIMENT_STAGES:
            if not {'task/model.json', 'task/policy.json'} <= expected.keys():
                raise ValueError('The solve lost its original physical inputs.')
            raw = prepared['inputs']['experiment.json'].read_bytes()
            self.experiment = json.loads(raw)
            self.experiment_id = self.experiment['request']['plan']
            self.key = self.experiment_id
            expected['experiment.json'] = binding(raw)
            for name, source in mps_input_references(self.experiment['request']).items():
                expected[name] = {k: source['arrays'][k] for k in ('sha256', 'byte_count')}
                if prepared['specification']['files'].get('input/'+name) != expected[name]:
                    raise ValueError('The frozen experiment changed its retained MPS input.')
        elif measurement_stages(stages):
            raw = prepared['inputs']['measurement.json'].read_bytes()
            self.measurement = json.loads(raw)
            if self.measurement['ledger']['input_bindings'] != {name: binding(raw) for name, raw in inputs.items()}:
                raise ValueError('The measurement changed its original research inputs.')
            self.experiment_id, self.key = None, prepared['job']
            expected['measurement.json'] = binding(raw)
            for source in self.measurement['sources'].values():
                expected.update({source['directory']+'/'+name: ref for name, ref in source['files'].items()})
        else:
            raise ValueError('The numerical job does not run a selected experiment or measurement.')
        actual = {name.removeprefix('input/'): ref for name, ref in prepared['specification']['files'].items()
                  if name.startswith('input/')}
        if prepared['request'] != config['request'] or actual != expected:
            raise ValueError('The numerical job differs from this physical task or frozen calculation.')
        self.job = prepared["job"]
        # C writes canonical JSON. Collection verifies these bytes against the
        # original request binding before retaining them outside the catalogue.
        self.request_bytes = (json.dumps(prepared["specification"], sort_keys=True, allow_nan=False) + "\n").encode()
        self.ledger = {"job": self.job, "request": prepared["request"],
                       "state": "PREPARED", "collection": None}
        if self.measurement is not None:
            self.ledger['measurement_request'] = deepcopy(self.measurement['request'])

    @property
    def collected(self):
        return bool(self.ledger.get('collection'))

    def retained_view(self):
        """Accepted terminal facts, without manufacturing a live observation."""
        return {'job': self.job, 'request': deepcopy(self.ledger['request']),
                'plan': self.experiment_id, 'state': self.ledger['state'],
                'last_observation': {'state': self.ledger['state']},
                'observation': 'retained_collection', 'computation_collected': True,
                'collection': deepcopy(self.ledger['collection']),
                'source': deepcopy(self.ledger['source']),
                'scope': 'Previously accepted numerical collection, not a live execution observation or a new numerical check.'}

    def inspect(self, *, include_control_history=False):
        from autotqft.realization.numerical_program import progress_event
        if self.pool is None:
            from autotqft.realization.resource_read import read_file
            _, _, result_path, _ = storage.collection(self.study_root, self.key,
                measurement=self.experiment_id is None, succeeded=self.ledger['state'] == 'SUCCEEDED')
            result = json.loads(read_file(result_path.parent, result_path.name, self.ledger['collection']))
            return {**self.retained_view(), 'last_observation': execution_observation(result),
                    'allocation': result.get('allocation')}
        view = self.pool.reconcile(self.job, authorization=getattr(self, 'authorization', None))
        self.ledger["state"] = view["last_observation"]["state"]
        # Routine inspection needs the latest applied review, not every past
        # repetition. Keep interventions and unresolved/failed reviews visible;
        # the complete durable history remains available on explicit request.
        earlier_reviews = set()
        if not include_control_history:
            reviews = [c for c in view["controls"] if c["request"]["action"] == "review"
                       and c["result"] is not None and c["result"].get("outcome") == "applied"]
            if reviews:
                latest = max(c["result"]["observed_at"] for c in reviews)
                earlier_reviews = {c["control"] for c in reviews if c["result"]["observed_at"] < latest}
        controls = [{"control": c["control"], "action": c["request"]["action"]
                     if c["request"]["action"] in {"stop", "cancel", "review"} else "unsupported",
                     "observed_at": c["request"]["observed_at"], "result": c["result"],
                     **({"review_notes": c["request"]["review_notes"]} if c["request"].get("review_notes") else {})}
                    for c in view["controls"] if c["control"] not in earlier_reviews]
        # Current producer progress is a closed set of finite-reference stage
        # lines. Native raw logs remain available to operators through C, but
        # paths/tracebacks from those logs are not a model resource.
        progress = [line for line in view["log_tail"].splitlines()
                    if re.fullmatch(r"numerical p[0-9]+: (?:starting finite reference|starting matrix-free low-energy|"
                                    r"computed|"
                                    r"unavailable|physical_check_failed|quality_failed|implementation_failure)", line)]
        solver_progress = []
        for line in view["log_tail"].splitlines():
            if not line.startswith("numerical-progress "):
                continue
            try:
                event = json.loads(line.removeprefix("numerical-progress "))
                clean = progress_event(event)
                event = {**event, "plan": event.get("experiment_id", event.get("plan"))}
                if clean is not None and isinstance(event.get("plan"), str) and re.fullmatch(r"(?:history/s[0-9]{4}/)?p[0-9]+", event["plan"]):
                    solver_progress.append({"plan": event["plan"], **clean})
            except (ValueError, TypeError):
                continue
        return {"job": self.job, "request": deepcopy(self.ledger["request"]),
                "last_observation": execution_observation(view["last_observation"]),
                **{k: view[k] for k in ("observation", "backend", "allocation", "estimate_policy", "review", "startup", "logs",
                                      "memory_capacity_bytes", "initial_memory_capacity_bytes", "execution_authorization", "initial_memory_estimate_bytes",
                                      "capabilities", "reservation_held")},
                "controls": controls, "earlier_reviews_omitted": len(earlier_reviews),
                "progress": progress, "solver_progress": solver_progress,
                "computation_collected": self.collected,
                "scope": "Operational observation, not convergence, numerical quality or a phase verdict."}

    def submit(self, *, memory_bytes=None):
        if self.collected:
            return self.retained_view()
        self.pool.submit(self.job, memory_bytes=memory_bytes, authorization=getattr(self, 'authorization', None))
        return self.inspect()

    def progress(self, *, stage=0, offset=0):
        """Page every registered numerical event; unknown raw lines stay private."""
        from autotqft.realization.numerical_program import progress_event
        if self.pool is None:
            return {**self.retained_view(), 'available': False,
                    'reason': 'Live execution logs are not attached to this restored collection; read its retained scientific records.'}
        page = self.pool.log_page(self.job, stage=stage, offset=offset)
        events, messages, unparsed = [], [], 0
        for line in page.pop("text").splitlines():
            if line.startswith("numerical-progress "):
                try:
                    event = json.loads(line.removeprefix("numerical-progress "))
                    clean = progress_event(event)
                    event = {**event, "plan": event.get("experiment_id", event.get("plan"))}
                    if clean is not None and isinstance(event.get("plan"), str) and re.fullmatch(r"(?:history/s[0-9]{4}/)?p[0-9]+", event["plan"]):
                        events.append({"plan": event["plan"], **clean})
                        continue
                except (ValueError, TypeError):
                    pass
            if re.fullmatch(r"numerical p[0-9]+: (?:starting finite reference|starting matrix-free low-energy|"
                            r"computed|"
                            r"unavailable|failed|low_energy_computed|implementation_failure|physical_check_failed|quality_failed)", line):
                messages.append(line)
            else:
                unparsed += 1
        return {**page, "events": events, "messages": messages, "unparsed_line_count": unparsed,
                "scope": "Live numerical diagnostics, not independently checked results. Native raw logs remain available to the operator."}

    def control(self, action, observed_at, review_after_seconds=None, review_notes=None):
        if self.collected:
            raise ValueError('This execution has already been collected; no live intervention is needed.')
        if action not in {"stop", "cancel", "review"}:
            raise ValueError("Only the declared review, stop and cancel controls are supported.")
        # A retry of the same intervention/observation has the same identity.
        identity = [self.job, action, observed_at]
        if review_after_seconds is not None:
            identity.append(review_after_seconds)
        if review_notes is not None:
            identity.append(review_notes)
        key = hashlib.sha256(json.dumps(identity).encode()).hexdigest()[:32]
        return self.pool.control(self.job, control_id=key, action=action,
                                 expected_request=self.ledger["request"], observed_at=observed_at,
                                 review_after_seconds=review_after_seconds, review_notes=review_notes)

    def _retain_collection(self, session, texts):
        """Keep the validated C output in place and publish only new study records."""
        paths = {name: session.root / name for name in texts}
        if any(name in session.resources for name in texts):
            raise ValueError('Collection destinations already contain accepted evidence.')
        try:
            for name, value in texts.items():
                session.store(name, value)
        except BaseException:
            # No ledger or scientific catalogue entry has been accepted.
            # Remove even a partially written file owned by this attempt.
            for name, path in paths.items():
                if name in session.resources:
                    session.resources.pop(name)
                    path.unlink(missing_ok=True)
                    if path.parent.is_dir() and not any(path.parent.iterdir()):
                        path.parent.rmdir()
            raise

    def collect(self, session):
        """Retain the complete producer and then publish its one planned outcome."""
        from autotqft.realization.numerical_program import (encoded, binding, measurement_source,
            measurement_dependencies, evidence_reader)
        from autotqft.realization.study_handoff import reopen_numerical
        if self.pool is None:
            return self.retained_view()
        if self.measurement is not None:
            read = evidence_reader(session)
            for key, source in self.measurement['sources'].items():
                original = measurement_source(session, key, read)
                if any(value != source[field] for field, value in original.items()):
                    raise ValueError('Retain or reconnect the original source experiments before collecting their measurement.')
            current = measurement_dependencies(self.measurement['request'], session.ledger,
                                               read, history=session.history)
            frozen = json.loads(measurement_identity(self.measurement, session.executor['inputs'])).get('dependencies', [])
            if current != frozen:
                raise ValueError('Retain the original MES and sector evidence before collecting this measurement.')
        if self.collected:
            return {"plan": self.experiment_id, "job": self.job, "computation_collected": True, "state": self.ledger["state"]}
        collected = self.pool.collect(self.job)
        result = collected["result"]
        raw = (json.dumps(result, sort_keys=True, allow_nan=False) + "\n").encode()
        if (binding(raw) != collected["result_binding"] or result["request"] != self.ledger["request"] or
                binding(self.request_bytes) != result["request"] or json.loads(self.request_bytes)["job"] != self.job):
            raise ValueError("Collected experiment differs from its original C request.")
        if self.measurement is not None:
            return self._collect_measurement(session, collected, raw)
        succeeded = result['state'] == 'SUCCEEDED'
        provenance = {"execution_result_binding": binding(raw), "execution_request_binding": binding(self.request_bytes)}
        texts, resources = {}, {}
        source = collected['output_root']
        if succeeded:
            source = source / 'study'
            reopened = reopen_numerical(source, session.document, stage="computation")
            original = json.loads((source / "worker/ledger.json").read_bytes())["numerical_study"]
            expected_inputs = retained_task_bindings(json.loads(self.request_bytes), session.ledger['input_bindings'])
            if (reopened['input_bindings'] != {k.removeprefix('task/'): v for k, v in expected_inputs.items()} or
                    len(original["runs"]) != 1 or original["runs"][0]["plan"] != self.experiment_id or
                    json.loads(reopened["files"][original["plans"][0]["resource"]]) != self.experiment["request"]):
                raise ValueError("The worker did not compute this exact selected experiment.")
            provenance.update(ledger_binding=reopened['ledger_binding'], completion_binding=reopened['computation'])
            record = deepcopy(original['runs'][0])
            resources = {name: value for name, value in reopened['files'].items() if name.startswith(('plans/', 'runs/'))}
        else:
            # Retain the operational nonresult without inventing states.
            record = {"plan": self.experiment_id, "model": session.experiments[self.experiment_id][1]["model"], "arrays": None,
                      "status": "unavailable", "reason": "execution_" + result["state"].lower()}
            name = 'runs/' + self.experiment_id + '/record.json'
            texts[name] = encoded(record)
            record = {**record, 'resource': name, **binding(texts[name])}
        name = 'jobs/' + self.key + '.json'
        texts[name] = encoded(provenance)
        ref = {'resource': name, **binding(texts[name])}
        self._retain_collection(session, texts)
        session.resources.update(resources)
        session.runs[self.experiment_id] = record
        session.ledger['runs'].append(record)
        self.ledger.update(state=result['state'], collection=binding(raw), source=ref)
        return {'plan': self.experiment_id, 'state': result['state'], 'computation_collected': True,
                'status': record['status'], 'source': ref}

    def _collect_measurement(self, session, collected, raw):
        from autotqft.realization.numerical_program import encoded, binding
        from autotqft.realization.study_handoff import read_file
        result = collected['result']
        succeeded = result['state'] == 'SUCCEEDED'
        source = collected['output_root']/'measurement' if succeeded else collected['output_root']
        texts, ref, measured = {}, None, None
        provenance = {'execution_result_binding': binding(raw), 'execution_request_binding': binding(self.request_bytes),
                      'measurement_input_binding': binding(encoded(self.measurement))}
        if succeeded:
            measured = json.loads(read_file(source, 'result.json'))
            record = read_file(source/'numerical', measured['resource'], measured)
            value = json.loads(record)
            if (value['request'] != self.measurement['request'] or
                    value['input_bindings'] != session.ledger['input_bindings'] or value['status'] != measured['status']):
                raise ValueError('The producer changed the selected measurement or its research inputs.')
            # Assign the receiving catalogue name without changing producer bytes.
            name = 'measurements/m%04d.json' % (len(session.ledger.get('measurements', []))+1)
            texts[name] = record
            ref = {'resource': name, **binding(record)}
            provenance['measurement'] = ref
            provenance['producer_measurement'] = {k: measured[k] for k in ('resource', 'sha256', 'byte_count')}
        name = 'jobs/' + self.key + '.json'
        texts[name] = encoded(provenance)
        source_ref = {'resource': name, **binding(texts[name])}
        self._retain_collection(session, texts)
        if ref is not None:
            session.ledger.setdefault('measurements', []).append(ref)
        self.ledger.update(state=result['state'], collection=binding(raw), source=source_ref)
        return {'job': self.job, 'state': result['state'], 'computation_collected': True,
                'status': measured['status'] if measured is not None else 'unavailable',
                **({'measurement': ref} if ref is not None else {}), 'source': source_ref}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", required=True)
    parser.add_argument("--pool", required=True)
    parser.add_argument("--output", help="Fresh machine-local reconnection receipt, outside the task.")
    parser.add_argument("--preview", action="store_true", help="Print resource observations, the unchanged policy and supplied-instance preflight without preparing or submitting a job.")
    parser.add_argument("--threads", type=int,
                        help="Optional per-job thread ceiling; omission leaves selection to current pool capacity at submission.")
    parser.add_argument("--memory-bytes", type=int, help="Optional per-job memory ceiling; omission leaves capacity admission to the shared pool.")
    parser.add_argument("--wall-seconds", type=float, help="Optional elapsed-time estimate, never a termination threshold.")
    parser.add_argument("--review-after-seconds", type=float, help="Routine review interval (default 300 seconds), independent of wall-time estimates. Startup review is immediate.")
    parser.add_argument('--authorize-existing', action='store_true', help='Explicitly update the existing connection ceilings; preserve its science and jobs. Omitted ceilings are removed.')
    parser.add_argument('--reason', help='Operational reason for an explicit authorization update.')
    args = parser.parse_args()
    if args.authorize_existing:
        if args.preview or not args.output:
            parser.error('--authorize-existing requires the existing --output receipt, without --preview')
        values = vars(args)
        values.pop('preview'); values.pop('authorize_existing')
        print(json.dumps(authorize(**values)))
        return
    if args.reason is not None:
        parser.error('--reason applies to --authorize-existing')
    if args.preview:
        if args.output:
            parser.error("--preview writes JSON to stdout; omit --output")
        print(json.dumps(preview(args.task, args.pool, threads=args.threads,
                                memory_bytes=args.memory_bytes, wall_seconds=args.wall_seconds,
                                review_after_seconds=args.review_after_seconds)))
    else:
        if not args.output:
            parser.error("--output is required for job preparation")
        values = vars(args)
        values.pop("preview")
        values.pop("authorize_existing")
        values.pop("reason")
        print(json.dumps(prepare(**values)))


if __name__ == "__main__":
    main()
