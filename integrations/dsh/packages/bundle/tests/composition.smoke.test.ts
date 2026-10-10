import { fixtureFile, readFileSync } from './material-fixture.js'
/**
 * Loader composition smoke (NFR-5, ADR 0054 Phase 1): boots the real
 * `autotqft-run` profile through the pinned dsh CLI with the real bundle,
 * the real Python worker, and a keyless scripted model; one accounted turn
 * runs end to end and writes a conforming manifest. A second boot with a
 * deliberately drifted patch must end as `profile_drift`, and after either
 * run the worker process tree is gone (disposal). Requires the machine-local
 * `AUTOTQFT_DSH_BIN`, `AUTOTQFT_PYTHON`, and `AUTOTQFT_WORK`; it fails loud
 * without them because a silently skipped smoke is not a control.
 */
import { spawn, spawnSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { existsSync, mkdirSync, mkdtempSync, readdirSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { basename, dirname, join, resolve } from 'node:path'
import { setImmediate } from 'node:timers/promises'
import { beforeEach, describe, expect, it } from 'vitest'
import { numericalTurnOutcome, reviewNumericalJobs } from '../src/run-surface.js'
import { WorkerError } from '../src/worker.js'
import { parseExactJson } from '../src/exact-json.js'

const ROOT = resolve(import.meta.dirname, '..', '..', '..')
const LAUNCH = join(ROOT, 'packages', 'bundle', 'lib', 'launch.js')
const FIXTURES = resolve(import.meta.dirname, 'fixtures')
const SMOKE_TIMEOUT_MS = 240_000
const CATEGORY_TASK = 'Exercise two scripted category proposals and retain every outcome; no scientific search requested.'
const SHORT_OBSERVATION_PATCH = `
- id: autotqft-worker
  config:
    python: !!js process.env.AUTOTQFT_PYTHON
    checkout: !!js process.env.AUTOTQFT_CHECKOUT
    runRoot: !!js process.env.AUTOTQFT_RUN_ROOT
    program: !!js process.env.AUTOTQFT_PROGRAM
    requestTimeoutMs: 1000
`

// Bounded synchronous CLI calls can otherwise starve acknowledgements for
// earlier test reports across several tests. Yield before starting the next
// call; keep every scientific assertion and the existing timeouts unchanged.
beforeEach(async () => { await setImmediate() })

function required(name: string): string {
  const value = process.env[name]
  if (value === undefined || value === '') throw new Error(`composition smoke needs ${name} (source .autotqft/env.local and export AUTOTQFT_DSH_BIN)`)
  return value
}

function launch(label: string, patch: string, extra: string[] = [], latticeTask?: string, projectDefaults = false, environment: NodeJS.ProcessEnv = {}) {
  const python = environment.AUTOTQFT_PYTHON ?? required('AUTOTQFT_PYTHON')
  const work = required('AUTOTQFT_WORK')
  required('AUTOTQFT_DSH_BIN')
  const runs = join(work, 'dsh-runs')
  mkdirSync(runs, { recursive: true })
  const runRoot = join(runs, `smoke-${label}-${new Date().toISOString().replace(/[-:.TZ]/g, '').slice(0, 14)}-${String(process.pid)}`)
  const categoryProgram = environment.AUTOTQFT_PROGRAM ?? 'finite-symmetry'
  const result = spawnSync(process.execPath, [
    LAUNCH, '--mode', 'run', '--program', latticeTask === undefined ? categoryProgram : 'lattice-proposal', '--route', 'autotqft-mock',
    ...projectDefaults ? [] : ['--model', 'mock', '--effort', ''],
    '--run-root', runRoot, ...latticeTask === undefined ? ['--slots', '2', CATEGORY_TASK] : ['--lattice-task', latticeTask, 'Exercise scripted authoring, repair and feedback.'],
    '--dsh-patch', resolve(FIXTURES, patch), '--keep-home', '--no-tmux-check', ...extra,
  ], { env: { ...process.env, ...environment, AUTOTQFT_PYTHON: python,
    ...projectDefaults ? { AUTOTQFT_DSH_MODEL: undefined, AUTOTQFT_DSH_EFFORT: undefined } : {},
  }, encoding: 'utf8', timeout: SMOKE_TIMEOUT_MS - 10_000 })
  const workerAlive = spawnSync('pgrep', ['-f', `autotqft.dshworker --run-root ${runRoot}`], { encoding: 'utf8' }).stdout.trim()
  const manifestPath = join(runRoot, 'autotqft-dsh-run.json')
  const manifest = existsSync(manifestPath) ? JSON.parse(readFileSync(manifestPath, 'utf8')) as { body: Record<string, any> } : null
  return { runRoot, status: result.status, stdout: result.stdout, stderr: result.stderr, workerAlive, manifest }
}

function cleanup(runRoot: string): void {
  if (process.env.AUTOTQFT_DSH_SMOKE_KEEP === '1') return
  rmSync(runRoot, { recursive: true, force: true })
  rmSync(runRoot + '-products', { recursive: true, force: true })
}

describe('autotqft-run composition smoke (real dsh, real bundle, real worker, scripted model)', () => {
  it('preserves structured exact method inputs, Python feedback and model allocation through run and reuse', () => {
    const setup = mkdtempSync(join(tmpdir(), 'autotqft-exact-allocation-'))
    const allocation = join(setup, 'allocation.json')
    writeFileSync(allocation, JSON.stringify({ schema: 'autotqft-dsh-allocation@v1', controller: 'dsh-allocation-controller@v1',
      program: 'method-development', slots_per_run: 4, changed: true, allocation: { deterministic_slots: 1, model_slots: 3 } }))
    const runs: ReturnType<typeof launch>[] = []
    const inspect = (run: ReturnType<typeof launch>) => {
      expect(run.status, run.stderr).toBe(0)
      expect(run.workerAlive).toBe('')
      expect(run.manifest!.body.terminal.state).toBe('completed')
      const original = readFileSync(join(run.runRoot, 'worker/ledger.json'), 'utf8')
      const worker = parseExactJson(original) as any
      expect(worker.errors).toEqual([])
      expect(worker.candidates).toEqual([])
      expect(worker.validations).toEqual([])
      expect(worker.method_development.experiments).toHaveLength(2)
      for (const [i, n] of ['9007199254740993', '59604644775390625'].entries()) {
        const experiment = worker.method_development.experiments[i]
        expect(experiment.classification).toBe('research_report')
        expect(JSON.stringify(experiment.input)).toBe(`{"n":${n}}`)
        expect(JSON.stringify(parseExactJson(readFileSync(join(run.runRoot, experiment.path, 'report.json'), 'utf8'))))
          .toBe(`{"constant":59604644775390625,"received":${n}}`)
      }
      const events = readFileSync(join(run.runRoot, 'session/session.jsonl'), 'utf8').trim().split('\n').map(line => JSON.parse(line))
      const call = events.find(e => e.type === 'tool/call' && ['exact-run', 'method-reuse'].includes(e.data.callId))
      expect(JSON.parse(call.data.arguments).parameters).toEqual([
        { n: { $integer: '9007199254740993' } }, { n: { $integer: '59604644775390625' } },
      ])
      const feedback = events.filter(e => e.type === 'tool/result').flatMap(e => e.data.message.content)
        .find(block => block.toolCallId === 'exact-feedback')
      expect(feedback.isError).not.toBe(true)
      const visible = (parseExactJson(feedback.content[0].text) as any).experiments[0].report.data
      expect(JSON.stringify(visible)).toBe('{"constant":59604644775390625,"received":9007199254740993}')
      const budget = JSON.parse(readFileSync(join(run.runRoot, 'policy/budget.json'), 'utf8'))
      expect(budget).toMatchObject({ deterministic_slots_used: 0, model_slots_used: 2, proposal_slots_used: 2, proposal_denials: 0 })
      expect(run.manifest!.body.budget.proposal_slots_used).toBe(2)
    }
    try {
      runs.push(launch('exact-producer', 'mock-llm.patch.yml', ['--slots', '4', '--allocation', allocation], undefined, false, {
        AUTOTQFT_PROGRAM: 'method-development', AUTOTQFT_MOCK_METHOD_PROPOSE: '1', AUTOTQFT_MOCK_EXACT_TRANSPORT: 'encoded',
      }))
      inspect(runs[0]!)
      runs.push(launch('exact-reuse', 'mock-llm.patch.yml', ['--slots', '4', '--allocation', allocation], undefined, false, {
        AUTOTQFT_PROGRAM: 'method-development', AUTOTQFT_METHOD_ROOTS: runs[0]!.runRoot, AUTOTQFT_MOCK_EXACT_TRANSPORT: 'encoded',
        AUTOTQFT_MOCK_METHOD_REUSE: JSON.stringify({ method_root: basename(runs[0]!.runRoot), name: 'scripted-research', version: 1,
          slots: 2, parameters: [{ n: { $integer: '9007199254740993' } }, { n: { $integer: '59604644775390625' } }] }),
      }))
      inspect(runs[1]!)
      expect(runs[1]!.manifest!.body.method_development.reuses[0].inputs).toBe(2)
    } finally {
      for (const run of runs) cleanup(run.runRoot)
      rmSync(setup, { recursive: true, force: true })
    }
  }, SMOKE_TIMEOUT_MS)

  it.each([
    { mode: 'bare', reason: 'unsafe bare JSON number' },
    { mode: 'runtime-limit', reason: 'unsupported: JSON integer exceeds the configured Python conversion limit' },
  ])('refuses an unsupported integer before admitting a Python experiment ($mode)', ({ mode, reason }) => {
    const run = launch('exact-bare-refused', 'mock-llm.patch.yml', [], undefined, false, {
      AUTOTQFT_PROGRAM: 'method-development', AUTOTQFT_MOCK_METHOD_PROPOSE: '1', AUTOTQFT_MOCK_EXACT_TRANSPORT: mode,
      ...mode === 'runtime-limit' ? { PYTHONINTMAXSTRDIGITS: '640' } : {},
    })
    try {
      expect(run.status, run.stderr).toBe(0)
      expect(run.workerAlive).toBe('')
      const worker = JSON.parse(readFileSync(join(run.runRoot, 'worker/ledger.json'), 'utf8'))
      expect(worker.method_development.experiments).toEqual([])
      expect(worker.candidates).toEqual([])
      expect(worker.validations).toEqual([])
      expect(run.manifest!.body.budget.proposal_slots_used).toBe(0)
      expect(readFileSync(join(run.runRoot, 'session/session.jsonl'), 'utf8')).toContain(reason)
    } finally { cleanup(run.runRoot) }
  }, SMOKE_TIMEOUT_MS)

  it('carries a launch-owned execution grant into the category method worker', () => {
    const grant = { backends: ['python', 'julia'], seconds: 120, memory_bytes: 4 * 1024 ** 3, output_bytes: 8 * 1024 ** 2 }
    const run = launch('method-grant', 'mock-llm.patch.yml', [], undefined, false, {
      AUTOTQFT_PROGRAM: 'method-development', AUTOTQFT_METHOD_EXECUTION: JSON.stringify(grant),
      AUTOTQFT_MOCK_METHOD_PROPOSE: '1',
    })
    try {
      expect(run.status, run.stderr).toBe(0)
      expect(run.workerAlive).toBe('')
      const worker = JSON.parse(readFileSync(join(run.runRoot, 'worker/ledger.json'), 'utf8'))
      expect(worker.method_development.execution_grant).toEqual(grant)
      expect(worker.candidates).toEqual([])
      expect(worker.validations).toEqual([])
      expect(worker.method_development.versions).toHaveLength(1)
      expect(worker.method_development.versions[0]).not.toHaveProperty('source_sha256')
      const method = run.manifest!.body.method_development
      expect(method.version_count).toBe(1)
      expect(method.versions).toEqual([{
        name: 'scripted-research', version: 1, ruleset: 'dsh-generated-method@v1:scripted-research@v1',
        experiment_classes: {}, candidates: 0,
      }])
      expect(method).not.toHaveProperty('qualified')
      expect(method).not.toHaveProperty('revoked')
      expect(run.manifest!.body.program).not.toHaveProperty('digest')
      expect(run.manifest!.body.dsh.worker).not.toHaveProperty('module_sha256')
    } finally { cleanup(run.runRoot) }
  }, SMOKE_TIMEOUT_MS)

  it.each(['missing report', 'unreadable helper', 'admitted reports'])('completes method reuse with exact attempt accounting (%s)', (failure) => {
    const producer = launch('method-reuse-source', 'mock-llm.patch.yml', [], undefined, false, {
      AUTOTQFT_PROGRAM: 'method-development', AUTOTQFT_MOCK_METHOD_PROPOSE: '1',
    })
    let consumer: ReturnType<typeof launch> | undefined
    try {
      expect(producer.status, producer.stderr).toBe(0)
      if (failure === 'unreadable helper') {
        writeFileSync(join(producer.runRoot, 'method-experiments/scripted-research/v0001/kit.py.txt'), Buffer.from([0xff]))
      }
      consumer = launch('method-reuse-refused', 'mock-llm.patch.yml', [], undefined, false, {
        AUTOTQFT_PROGRAM: 'method-development', AUTOTQFT_METHOD_ROOTS: producer.runRoot,
        AUTOTQFT_MOCK_METHOD_REUSE: JSON.stringify({
          method_root: basename(producer.runRoot), name: 'scripted-research', version: 1,
          slots: failure === 'admitted reports' ? 2 : 1,
          parameters: failure === 'admitted reports' ? [{}, {}] : [{}],
          ...failure === 'missing report' ? { input_files: { 'report.json': 'missing-result' } } : {},
        }),
      })
      expect(consumer.status, consumer.stderr).toBe(0)
      expect(consumer.workerAlive).toBe('')
      expect(consumer.manifest!.body.terminal.state).toBe('completed')
      const worker = JSON.parse(readFileSync(join(consumer.runRoot, 'worker/ledger.json'), 'utf8'))
      if (failure === 'admitted reports') {
        expect(consumer.manifest!.body.method_development.reuses).toEqual([{
          method_root: basename(producer.runRoot), name: 'scripted-research', version: 1, inputs: 2,
        }])
        expect(consumer.manifest!.body.method_development.experiment_count).toBe(2)
        expect(consumer.manifest!.body.method_development.experiment_classes).toEqual({ research_report: 2 })
        expect(consumer.manifest!.body.budget.proposal_slots_used).toBe(2)
        expect(worker.errors).toEqual([])
        for (const row of worker.method_development.experiments) {
          expect(JSON.parse(readFileSync(join(consumer.runRoot, row.path, 'report.json'), 'utf8'))).toEqual({ untrusted: true })
          for (const filename of ['input.json', 'result.json']) expect(existsSync(join(consumer.runRoot, row.path, filename))).toBe(false)
        }
        expect(worker.candidates).toEqual([])
        expect(worker.validations).toEqual([])
        return
      }
      expect(consumer.manifest!.body.method_development.reuses).toEqual([])
      expect(consumer.manifest!.body.method_development.experiment_count).toBe(0)
      expect(consumer.manifest!.body.budget.proposal_slots_used).toBe(0)
      expect(existsSync(join(consumer.runRoot, 'method-experiments', 'reused'))).toBe(false)
      expect(worker.errors).toEqual([{
        method: 'method-development.apply_method', class: 'invalid_request',
        reason: failure === 'missing report'
          ? expect.stringContaining('unavailable complete evidence')
          : 'method input unavailable: UnicodeDecodeError',
      }])
    } finally {
      if (consumer !== undefined) cleanup(consumer.runRoot)
      cleanup(producer.runRoot)
    }
  }, SMOKE_TIMEOUT_MS)

  it.each(['history', 'continuation'])('rejects historical owner destinations before creating the agent workspace or home (%s)', (mode) => {
    const root = mkdtempSync(join(tmpdir(), 'autotqft-owner-isolation-'))
    const python = (source: string) => spawnSync(required('AUTOTQFT_PYTHON'), ['-B', '-c', source, root],
      { env: { ...process.env, PYTHONPATH: join(ROOT, '../../prototype') }, encoding: 'utf8' })
    try {
      const prepared = python(`
from pathlib import Path
import hashlib, json, sys
from autotqft.dshworker import Worker
from autotqft.realization.observables_test import two_spins
from autotqft.realization.numerical_program import prepare_task, encoded
from autotqft.realization.study_handoff import reopen_numerical, study_history
r=Path(sys.argv[1]); (r/'model.json').write_bytes(encoded(two_spins()))
policy=dict(max_dimension=16,max_cells=2,max_runs=2,quality_tolerance=1e-9)
prepare_task(r/'model.json',r/'original-input',policy)
a=Worker(r/'original','numerical-study',numerical_task=r/'original-input')
p=a.dispatch('numerical-study.create_experiment',dict(reason='Original frame for actual host isolation.'))
a.dispatch('numerical-study.run',dict(experiment_id=p['experiment_id'])); a.checkpoint(); a.close()
b=Worker(r/'continued','numerical-study',numerical_task=r/'original-input',numerical_context=r/'original')
b.dispatch('numerical-study.analyze',dict(observations='Original finite spectrum.',limitations='No phase.',next_questions='Further physical observations.')); b.checkpoint(); b.close()
physical=b.numerical_session.document
prepare_task(r/'model.json',r/'task',policy,
    history=study_history(reopen_numerical(b.run_root,physical),physical),history_run=b.run_root)
(r/'original-sha.json').write_text(json.dumps({str(p.relative_to(r)):hashlib.sha256(p.read_bytes()).hexdigest()
    for owner in (r/'original',r/'continued') for p in owner.rglob('*') if p.is_file()}))
`)
      expect(prepared.status, prepared.stderr).toBe(0)
      const destinations = ['original', 'original/numerical/runs'].flatMap((relative) => {
        const owner = join(root, relative)
        return [
          { run: join(owner, 'nested-agent'), home: join(root, 'external-home') },
          { run: join(root, 'external-agent'), home: join(owner, 'nested-home') },
        ]
      })
      const task = join(root, mode === 'history' ? 'task' : 'original-input')
      const context = mode === 'continuation' ? ['--numerical-context', join(root, 'continued')] : []
      for (const { run, home } of destinations) {
        const launched = spawnSync(process.execPath, [LAUNCH, '--program', 'numerical-study',
          '--numerical-task', task, ...context, '--run-root', run, '--dsh-home', home,
          '--route', 'autotqft-mock', '--model', 'mock', '--effort', '',
          '--dsh-patch', join(FIXTURES, 'mock-numerical.patch.yml'), '--keep-home', '--no-tmux-check'],
        { env: { ...process.env, AUTOTQFT_NUMERICAL_EXECUTION: undefined }, encoding: 'utf8',
          timeout: SMOKE_TIMEOUT_MS - 10_000 })
        expect(launched.status, launched.stderr).toBe(2)
        expect(launched.stderr).toContain('outside all original numerical owners')
        expect(existsSync(run)).toBe(false)
        expect(existsSync(home)).toBe(false)
      }
      const checked = python(`
from pathlib import Path
import hashlib, json, sys
from autotqft.realization.study_handoff import reopen_numerical
r=Path(sys.argv[1]); study=reopen_numerical(r/'continued',json.loads((r/'task/model.json').read_bytes()))
assert len(study['attempts'])==1
assert json.loads((r/'original-sha.json').read_text())=={str(p.relative_to(r)):hashlib.sha256(p.read_bytes()).hexdigest()
    for owner in (r/'original',r/'continued') for p in owner.rglob('*') if p.is_file()}
`)
      expect(checked.status, checked.stderr).toBe(0)
    } finally { cleanup(root) }
  }, SMOKE_TIMEOUT_MS)

  it('protects pending execution owners after repeated checkpoint export before launching a role', () => {
    const root = mkdtempSync(join(tmpdir(), 'autotqft-pending-export-'))
    const python = (source: string) => spawnSync(required('AUTOTQFT_PYTHON'), ['-B', '-c', source, root],
      { env: { ...process.env, PYTHONPATH: join(ROOT, '../../prototype') }, encoding: 'utf8' })
    try {
      const prepared = python(`
from pathlib import Path
import json, sys
from unittest.mock import patch
from autotqft.dshworker import Worker
from autotqft.realization.observables_test import two_spins
from autotqft.realization.numerical_program import prepare_task, encoded
from autotqft.realization.numerical_execution import LocalExecution
from autotqft.realization import numerical_jobs
from autotqft.realization.study_handoff import export_numerical
r=Path(sys.argv[1]); (r/'model.json').write_bytes(encoded(two_spins()))
prepare_task(r/'model.json',r/'task',dict(max_dimension=16,max_cells=2,max_runs=2,quality_tolerance=1e-9))
pool=LocalExecution.create(r/'pool',threads=2,memory_bytes=512*1024**2)
numerical_jobs.prepare(r/'task',pool.root,r/'connection.json',threads=2,memory_bytes=512*1024**2)
w=Worker(r/'original','numerical-study',numerical_task=r/'task',numerical_execution=r/'connection.json')
p=w.dispatch('numerical-study.create_experiment',dict(reason='A pending execution keeps its original owner.'))
with patch.object(LocalExecution,'submit',return_value=None):
    job=w.dispatch('numerical-study.submit',dict(experiment_id=p['experiment_id']))['job']
w.checkpoint(); w.close()
for source,destination in ((r/'original',r/'first'),(r/'first',r/'second')):
    export_numerical(source,destination,w.numerical_session.document,stage='research')
(r/'job.json').write_text(json.dumps(job))
`)
      expect(prepared.status, prepared.stderr).toBe(0)
      const job = JSON.parse(readFileSync(join(root, 'job.json'), 'utf8')) as string
      for (const directory of ['input', 'source', 'work']) {
        const owner = join(root, 'pool/jobs', job, directory)
        for (const { run, home } of [
          { run: join(owner, 'nested-role'), home: join(root, 'external-home') },
          { run: join(root, 'external-role'), home: join(owner, 'nested-home') },
        ]) {
          const launched = spawnSync(process.execPath, [LAUNCH, '--program', 'numerical-study',
            '--numerical-task', join(root, 'task'), '--numerical-context', join(root, 'second'),
            '--run-root', run, '--dsh-home', home, '--route', 'autotqft-mock', '--model', 'mock', '--effort', '',
            '--dsh-patch', join(FIXTURES, 'mock-numerical.patch.yml'), '--keep-home', '--no-tmux-check'],
          { env: { ...process.env, AUTOTQFT_NUMERICAL_EXECUTION: undefined }, encoding: 'utf8',
            timeout: SMOKE_TIMEOUT_MS - 10_000 })
          expect(launched.status, launched.stderr).toBe(2)
          expect(launched.stderr).toContain('outside all original numerical owners')
          expect(existsSync(run)).toBe(false)
          expect(existsSync(home)).toBe(false)
        }
      }
      const checked = python(`
from pathlib import Path
import json, sys
from autotqft.realization.numerical_execution import LocalExecution
r=Path(sys.argv[1]); LocalExecution(r/'pool').prepared(json.loads((r/'job.json').read_text()),load_inputs=False)
`)
      expect(checked.status, checked.stderr).toBe(0)
    } finally { cleanup(root) }
  }, SMOKE_TIMEOUT_MS)

  it('reviews and collects a remaining job after an archived producer is retired', () => {
    const root = mkdtempSync(join(tmpdir(), 'autotqft-archived-review-'))
    const python = (source: string) => spawnSync(required('AUTOTQFT_PYTHON'), ['-B', '-c', source, root],
      { env: { ...process.env, PYTHONPATH: join(ROOT, '../../prototype') }, encoding: 'utf8' })
    try {
      const prepared = python(`
from pathlib import Path
import json, sys, time
from unittest.mock import patch
from autotqft.dshworker import Worker
from autotqft.realization.observables_test import two_spins
from autotqft.realization.numerical_program import prepare_task, encoded
from autotqft.realization.numerical_execution import LocalExecution
from autotqft.realization import numerical_jobs
from autotqft.realization.study_handoff import export_numerical
r=Path(sys.argv[1]); (r/'model.json').write_bytes(encoded(two_spins()))
prepare_task(r/'model.json',r/'task',dict(max_dimension=16,max_cells=2,max_runs=2,quality_tolerance=1e-9))
pool=LocalExecution.create(r/'pool',threads=2,memory_bytes=512*1024**2)
numerical_jobs.prepare(r/'task',pool.root,r/'connection.json',threads=2,memory_bytes=512*1024**2)
def finish(job):
    deadline=time.monotonic()+60
    while pool.reconcile(job)['last_observation']['state'] not in {'SUCCEEDED','FAILED','CANCELLED','LOST'}:
        assert time.monotonic()<deadline, 'Tiny host control did not finish'
        time.sleep(.02)
    assert pool.reconcile(job)['last_observation']['state']=='SUCCEEDED'
w=Worker(r/'original','numerical-study',numerical_task=r/'task',numerical_execution=r/'connection.json')
p=w.dispatch('numerical-study.create_experiment',dict(reason='A retained finite spectrum for continuation.'))
producer=w.dispatch('numerical-study.submit',dict(experiment_id=p['experiment_id']))['job']
finish(producer); w.dispatch('numerical-study.collect',dict(job=producer))
request=dict(experiment_id=p['experiment_id'],kind='entanglement',qs=[1],regions=[[0]],
             reason='The same entropy before and after producer retirement.')
w.dispatch('numerical-study.measure',request)
with patch.object(LocalExecution,'submit',return_value=None):
    pending=w.dispatch('numerical-study.submit',dict(measurement=request))['job']
w.checkpoint(); w.close()
for source,destination in ((r/'original',r/'first'),(r/'first',r/'second')):
    export_numerical(source,destination,w.numerical_session.document,stage='research')
pool.submit(pending); finish(pending)
(pool.root/'jobs'/producer).rename(r/'retired-producer')
(r/'pending.json').write_bytes(encoded(dict(job=pending,request=pool.prepared(pending,load_inputs=False)['request'])))
`)
      expect(prepared.status, prepared.stderr).toBe(0)
      const pending = JSON.parse(readFileSync(join(root, 'pending.json'), 'utf8'))
      const runRoot = join(root, 'run')
      const launched = spawnSync(process.execPath, [LAUNCH, '--program', 'numerical-study',
        '--numerical-task', join(root, 'task'), '--numerical-context', join(root, 'second'),
        '--run-root', runRoot, '--route', 'autotqft-mock', '--model', 'mock', '--effort', '',
        '--dsh-patch', join(FIXTURES, 'mock-numerical.patch.yml'), '--keep-home', '--no-tmux-check'],
      { env: { ...process.env, AUTOTQFT_MOCK_ARCHIVED_REVIEW: '1',
        AUTOTQFT_NUMERICAL_EXECUTION: join(root, 'connection.json') }, encoding: 'utf8',
        timeout: SMOKE_TIMEOUT_MS - 10_000 })
      expect(launched.status, launched.stderr).toBe(0)
      expect(readFileSync(join(runRoot, 'session/session.jsonl'), 'utf8')).toContain('Numerical job review is due')
      const body = JSON.parse(readFileSync(join(runRoot, 'autotqft-dsh-run.json'), 'utf8')).body
      expect(body.terminal.state).toBe('completed')
      expect(body.numerical_study.runs).toHaveLength(1)
      expect(body.numerical_study.measurements).toHaveLength(2)
      expect(body.numerical_study.jobs[pending.job].collection).not.toBeNull()
      expect(readdirSync(join(root, 'pool/jobs'))).toEqual([pending.job])
      const checked = python(`
from pathlib import Path
import json, sys
from autotqft.realization.study_handoff import reopen_numerical
from autotqft.realization.numerical_execution import LocalExecution
r=Path(sys.argv[1]); physical=json.loads((r/'task/model.json').read_bytes())
study=reopen_numerical(r/'run',physical)
assert json.loads(study['files']['measurements/m0001.json'])['result'] == json.loads(study['files']['measurements/m0002.json'])['result']
pending=json.loads((r/'pending.json').read_bytes())
assert LocalExecution(r/'pool').prepared(pending['job'],load_inputs=False)['request']==pending['request']
assert json.loads((r/'run/worker/ledger.json').read_bytes())['errors']==[]
`)
      expect(checked.status, checked.stderr).toBe(0)
      expect(spawnSync('pgrep', ['-f', `autotqft.dshworker --run-root ${runRoot}`], { encoding: 'utf8' }).stdout.trim()).toBe('')
    } finally {
      const stopped = python(`
from pathlib import Path
import sys, time, uuid
from autotqft.realization.numerical_execution import LocalExecution
r=Path(sys.argv[1])
if (r/'pool/pool.json').is_file():
    pool=LocalExecution(r/'pool')
    for owner in (pool.root/'jobs').iterdir():
        if not (owner/'request.json').exists(): continue
        view=pool.reconcile(owner.name)
        if view['reservation_held']:
            pool.control(owner.name,control_id=uuid.uuid4().hex,action='cancel',
                         expected_request=view['request'],observed_at=view['last_observation']['observed_at'])
            deadline=time.monotonic()+10
            while pool.reconcile(owner.name)['reservation_held']:
                assert time.monotonic()<deadline, 'An owned test execution has not stopped'
                time.sleep(.02)
`)
      expect(stopped.status, stopped.stderr).toBe(0)
      cleanup(root)
    }
  }, SMOKE_TIMEOUT_MS)

  it.each(['inline', 'job'])('measures frozen historical states in a fresh blind role with no new ED allocation (%s)', (mode) => {
    const root = mkdtempSync(join(tmpdir(), 'autotqft-historical-frames-'))
    const python = (source: string) => spawnSync(required('AUTOTQFT_PYTHON'), ['-B', '-c', source, root],
      { env: { ...process.env, PYTHONPATH: join(ROOT, '../../prototype') }, encoding: 'utf8' })
    try {
      const prepared = python(`
from pathlib import Path
import hashlib, json, sys
from autotqft.dshworker import Worker
from autotqft.realization.observables_test import two_spins
from autotqft.realization.numerical_program import prepare_task, encoded
from autotqft.realization.study_handoff import reopen_numerical, blind_history
r=Path(sys.argv[1]); (r/'model.json').write_bytes(encoded(two_spins()))
policy=dict(max_dimension=16,max_cells=2,max_runs=2,quality_tolerance=1e-9)
prepare_task(r/'model.json',r/'original-input',policy)
w=Worker(r/'original','numerical-study',numerical_task=r/'original-input')
for shape in ([1,1],[1,2]):
    p=w.dispatch('numerical-study.create_experiment',dict(shape=shape,reason='Small original interface control.'))
    w.dispatch('numerical-study.run',dict(experiment_id=p['experiment_id']))
w.dispatch('numerical-study.analyze',dict(observations='Original finite spectra.',limitations='No phase.',next_questions='Further physical observations.')); w.checkpoint()
physical=w.numerical_session.document
prepare_task(r/'model.json',r/'task',{**policy,'max_runs':0},
    history=blind_history(reopen_numerical(w.run_root,physical),physical),history_run=w.run_root)
${mode === 'job' ? `from autotqft.realization.numerical_execution import LocalExecution
from autotqft.realization.numerical_jobs import prepare
LocalExecution.create(r/'pool',threads=2,memory_bytes=512*1024**2)
prepare(r/'task',r/'pool',r/'connection.json',threads=2,memory_bytes=256*1024**2,wall_seconds=20)` : ''}
(r/'original-sha.json').write_text(json.dumps({str(p.relative_to(r/'original')):hashlib.sha256(p.read_bytes()).hexdigest() for p in (r/'original').rglob('*') if p.is_file()}))
`)
      expect(prepared.status, prepared.stderr).toBe(0)
      const runRoot = join(root, 'run')
      const run = spawnSync(process.execPath, [LAUNCH, '--program', 'numerical-study', '--numerical-task', join(root, 'task'),
        '--run-root', runRoot, '--route', 'autotqft-mock', '--model', 'mock', '--effort', '',
        '--dsh-patch', join(FIXTURES, 'mock-numerical.patch.yml'), '--keep-home', '--no-tmux-check'],
      { env: { ...process.env, AUTOTQFT_MOCK_REMEASURE: mode === 'inline' ? '1' : undefined,
        AUTOTQFT_MOCK_RETAINED_JOB: mode === 'job' ? '1' : undefined,
        AUTOTQFT_NUMERICAL_EXECUTION: mode === 'job' ? join(root, 'connection.json') : undefined },
        encoding: 'utf8', timeout: SMOKE_TIMEOUT_MS - 10_000 })
      expect(run.status, run.stderr).toBe(0)
      const body = JSON.parse(readFileSync(join(runRoot, 'autotqft-dsh-run.json'), 'utf8')).body
      expect(body.terminal.state).toBe('completed')
      expect(body.numerical_study.runs).toEqual([])
      expect(body.numerical_study.measurements).toHaveLength(1)
      expect(body.numerical_study.size_analyses ?? []).toHaveLength(mode === 'inline' ? 1 : 0)
      if (mode === 'job') {
        const entries = Object.entries(body.numerical_study.jobs) as [string, any][]
        expect(entries).toHaveLength(1)
        const [key, job] = entries[0]!
        expect(key).toMatch(/^nexec-[0-9a-f]{32}$/)
        expect(job.job).toBe(key)
        expect(job.measurement_request.plan).toBe('history/s0001/p0001')
        expect(job.source.resource).toBe(`jobs/${key}.json`)
      }
      const reopened = python(`
from pathlib import Path
import hashlib, json, sys
from autotqft.realization.study_handoff import reopen_numerical
from autotqft.search.programs import contract_errors, RUN_SCHEMA
r=Path(sys.argv[1]); v=reopen_numerical(r/'run',json.loads((r/'task/model.json').read_text()))
assert v['attempts']==[] and len(v['measurements'])==1
assert not contract_errors(json.loads((r/'run/autotqft-dsh-run.json').read_text()),RUN_SCHEMA)
assert json.loads((r/'original-sha.json').read_text())=={str(p.relative_to(r/'original')):hashlib.sha256(p.read_bytes()).hexdigest() for p in (r/'original').rglob('*') if p.is_file()}
`)
      expect(reopened.status, reopened.stderr).toBe(0)
    } finally {
      if (existsSync(join(root, 'connection.json'))) python(`
from pathlib import Path
import json, sys, time, uuid
from autotqft.realization.numerical_execution import LocalExecution
r=Path(sys.argv[1]); c=json.loads((r/'connection.json').read_bytes()); p=LocalExecution(c['pool'])
for job in c['jobs'].values():
    v=p.reconcile(job['job'])
    if v['reservation_held']:
        p.control(job['job'],control_id=uuid.uuid4().hex,action='cancel',expected_request=job['request'],observed_at=v['last_observation']['observed_at'])
        for _ in range(100):
            if not p.reconcile(job['job'])['reservation_held']: break
            time.sleep(.1)
`)
      cleanup(root)
    }
  }, SMOKE_TIMEOUT_MS)

  it('retains complete and incomplete sector unions through the actual numerical profile', () => {
    const root = mkdtempSync(join(tmpdir(), 'autotqft-sector-union-'))
    const python = (source: string) => spawnSync(required('AUTOTQFT_PYTHON'), ['-B', '-c', source, root],
      { env: { ...process.env, PYTHONPATH: join(ROOT, '../../prototype') }, encoding: 'utf8' })
    try {
      const prepared = python(`
from pathlib import Path
import sys
from autotqft.realization.conserved_sectors_test import model_for
from autotqft.realization.numerical_program import encoded, prepare_task
r=Path(sys.argv[1]); model,_=model_for('spinless_fermion',complex_hopping=True)
(r/'source.json').write_bytes(encoded(model))
prepare_task(r/'source.json',r/'task',dict(max_dimension=8,max_cells=1,max_runs=4,quality_tolerance=1e-9,memory_bytes=512*1024**2))
`)
      expect(prepared.status, prepared.stderr).toBe(0)
      const run = join(root, 'run')
      const launched = spawnSync(process.execPath, [LAUNCH, '--program', 'numerical-study',
        '--numerical-task', join(root, 'task'), '--run-root', run, '--route', 'autotqft-mock',
        '--model', 'mock', '--effort', '', '--dsh-patch', join(FIXTURES, 'mock-numerical.patch.yml'),
        '--keep-home', '--no-tmux-check'], { env: { ...process.env, AUTOTQFT_MOCK_SECTOR_UNION: '1',
          AUTOTQFT_NUMERICAL_EXECUTION: undefined }, encoding: 'utf8', timeout: SMOKE_TIMEOUT_MS - 10_000 })
      expect(launched.status, launched.stderr).toBe(0)
      const manifest = JSON.parse(readFileSync(join(run, 'autotqft-dsh-run.json'), 'utf8'))
      expect(manifest.body.numerical_study.sector_analyses).toHaveLength(2)
      expect(manifest.body.numerical_study.runs).toHaveLength(4)
      const reopened = python(`
from pathlib import Path
import sys,json
from autotqft.realization.study_handoff import reopen_numerical
from autotqft.search.programs import contract_errors,RUN_SCHEMA
r=Path(sys.argv[1]); model=json.loads((r/'task/model.json').read_text())
result=reopen_numerical(r/'run',model)
assert len(result['sector_analyses'])==2
assert not contract_errors(json.loads((r/'run/autotqft-dsh-run.json').read_text()),RUN_SCHEMA)
`)
      expect(reopened.status, reopened.stderr).toBe(0)
    } finally { cleanup(root) }
  }, SMOKE_TIMEOUT_MS)

  it('keeps independently reopenable full category proof in the actual run manifest', () => {
    const result = launch('complete-category-proof', 'mock-llm.patch.yml', [], undefined, false,
      { AUTOTQFT_MOCK_VALIDATE: '1', AUTOTQFT_MOCK_PARAMETERS: '[{"matrix":[[0,0],[1,0]]}]' })
    try {
      expect(result.status, result.stderr).toBe(0)
      expect(result.workerAlive).toBe('')
      const body = result.manifest!.body
      expect(body.validation_requests).toHaveLength(1)
      expect(body.validation_requests[0]).toMatchObject({
        outcome: 'verifier_positive', verification_proved: true,
        complete_verification_root: 'verification/0001',
      })
      expect(existsSync(join(result.runRoot, 'identities'))).toBe(false)
      const reopened = spawnSync(required('AUTOTQFT_PYTHON'), ['-B', '-c', `
from pathlib import Path
import json,sys
from unittest.mock import patch
from autotqft.evidence.category import read, mathematical_inputs
from autotqft.realization.category_input import export_category_input
from autotqft.realization.category_handoff import inspect_category_run
root=Path(sys.argv[1])
request=json.loads((root/'autotqft-dsh-run.json').read_bytes())['body']['validation_requests'][0]
row=json.loads((root/'worker/ledger.json').read_bytes())['validations'][0]
assert request['complete_verification_root']==row['complete_verification_root']==row['retained_root']
proof=root/row['retained_root']
original={p.name:p.read_bytes() for p in proof.iterdir() if p.is_file()}
with patch('subprocess.Popen',side_effect=AssertionError('retained read ran a backend')):
    original_product=read(proof)
    assert original_product['record'].outcome=='PROVED'
    assert original_product['result_reference']['artifact_id']==row['retained_root_reference']==row['verification_record_id']
    view=export_category_input(proof)
    assert view['identity_status']=='not_computed'
    assert view['complete_presentation']==mathematical_inputs(original_product)['spec']
    assert view['retained_result_reference']==original_product['result_reference']
    run=inspect_category_run(root)
    assert run['complete_category_input_ordinals']==[1]
    assert run['positive_validation_ordinals']==[]
assert original=={p.name:p.read_bytes() for p in proof.iterdir() if p.is_file()}
assert (proof/'CATEGORY.json').is_file() and not (proof/'RECEIPT.json').exists()
assert not (root/'validations/0001/RESULT.json').exists()
`, result.runRoot], { env: process.env, encoding: 'utf8', timeout: 30_000 })
      expect(reopened.status, reopened.stderr).toBe(0)
    } finally { cleanup(result.runRoot) }
  }, SMOKE_TIMEOUT_MS)

  it.each([false, true])('retains a complete matrix category when identity is uncomputed (braided=%s)', (braided) => {
    const root = mkdtempSync(join(tmpdir(), 'autotqft-matrix-manifest-'))
    const python = (source: string, ...args: string[]) => spawnSync(required('AUTOTQFT_PYTHON'), ['-B', '-c', source, root, ...args],
      { env: process.env, encoding: 'utf8' })
    let run: ReturnType<typeof launch> | undefined
    try {
      const prepared = python(`
from pathlib import Path
import json,sys
from autotqft.dshworker import Worker
from autotqft.completion.representations import alternating_four
r=Path(sys.argv[1]); spec=alternating_four()
if sys.argv[2]=='false': spec['R']={}
profile='complete-exact-nfr-presentation@v1' if sys.argv[2]=='true' else 'complete-exact-nf-presentation@v1'
worker=Worker(r/'source','method-development')
worker.dispatch('method-development.propose_method',dict(name='matrix-control',statement=dict(
    subject='Disclosed matrix manifest control',assumptions=['Known complete presentation'],theorem_dependencies=[],
    input_domain=dict(description='No parameters',parameter_schema={'type':'object'}),
    output_profile=profile,intended_benefit='Check retention independently of identity',max_rank=4),
    python_source='import json\\ndef construct(p): return json.loads('+repr(json.dumps(spec))+')\\n',
    rationale='Scripted integration control, not model-generated science.'))
worker.checkpoint()
`, String(braided))
      expect(prepared.status, prepared.stderr).toBe(0)
      run = launch('matrix-uncomputed-identity', 'mock-llm.patch.yml', [], undefined, false, {
        AUTOTQFT_PROGRAM: 'method-development', AUTOTQFT_METHOD_ROOTS: join(root, 'source'),
        AUTOTQFT_MOCK_VALIDATE: '1', AUTOTQFT_MOCK_METHOD_REUSE: JSON.stringify({
          method_root: 'source', name: 'matrix-control', version: 1, slots: 1, parameters: [{}],
        }),
      })
      expect(run.status, run.stderr).toBe(0)
      expect(run.workerAlive).toBe('')
      const body = run.manifest!.body
      expect(body.terminal.state).toBe('completed')
      expect(body.candidates, readFileSync(join(run.runRoot, 'worker/ledger.json'), 'utf8')).toHaveLength(1)
      expect(body.candidates[0].identity.status).toBe('not_computed')
      expect(body.candidates[0].candidate_record_id).toBe('complete-input:1')
      expect(body.candidates[0].artifact).toBe('candidates/0001-input.json')
      expect(body.candidates[0].outcome).toBe('verifier_positive')
      expect(body.candidates[0].identity.retained_root_reference).toBeTypeOf('string')
      expect(body.validation_requests[0]).toMatchObject({ outcome: 'verifier_positive', verification_proved: true })
      const reopened = python(`
from pathlib import Path
import copy,json,sys
from autotqft.realization.category_handoff import inspect_category_run
from autotqft.search.programs import contract_errors,RUN_SCHEMA
r=Path(sys.argv[2]); result=inspect_category_run(r)
assert result['complete_category_input_ordinals']==[1]
assert result['positive_validation_ordinals']==[]
document=json.loads((r/'autotqft-dsh-run.json').read_text())
assert not contract_errors(document,RUN_SCHEMA)
document['body']['candidates'][0]['identity']['status']='distinct'
assert contract_errors(document,RUN_SCHEMA), 'unresolved identity promoted to distinct'
`, run.runRoot)
      expect(reopened.status, reopened.stderr).toBe(0)
    } finally {
      if (run !== undefined) cleanup(run.runRoot)
      cleanup(root)
    }
  }, SMOKE_TIMEOUT_MS)

  it('returns normally after a research pause without submitting, collecting or cancelling pending jobs', async () => {
    const job = { collection: null }
    const study = { analysis: null, jobs: { p0001: job },
      research_pause: { reason: 'Await useful capacity without losing the original request.', evidence: [] } }
    const calls: string[] = []
    await reviewNumericalJobs(async method => {
      calls.push(method)
      return { numerical_study: study }
    }, async () => { throw new Error('A paused invocation must not request another inference turn') },
    async () => { throw new Error('A paused invocation must not wait indefinitely') })
    expect(calls).toEqual(['ledger'])
    expect(study.jobs.p0001).toBe(job)
    expect(job.collection).toBeNull()
  })

  it('concludes an accepted pause through the real host and resumes the original prepared job', () => {
    const root = mkdtempSync(join(tmpdir(), 'autotqft-pause-composition-'))
    const python = (source: string) => spawnSync(required('AUTOTQFT_PYTHON'), ['-B', '-c', source, root],
      { env: { ...process.env, PYTHONPATH: join(ROOT, '../../prototype') }, encoding: 'utf8' })
    try {
      const prepared = python(`
from pathlib import Path
import sys
from unittest.mock import patch
from autotqft.dshworker import Worker
from autotqft.realization.observables_test import two_spins
from autotqft.realization.numerical_jobs_test import POLICY
from autotqft.realization.numerical_program import prepare_task, encoded
from autotqft.realization.numerical_execution import LocalExecution
from autotqft.realization.numerical_jobs import prepare
r=Path(sys.argv[1]); (r/'model.json').write_bytes(encoded(two_spins()))
prepare_task(r/'model.json',r/'task',POLICY)
LocalExecution.create(r/'pool',threads=2,memory_bytes=512*1024**2)
prepare(r/'task',r/'pool',r/'receipt.json',threads=2,memory_bytes=256*1024**2,wall_seconds=120)
w=Worker(r/'original','numerical-study',numerical_task=r/'task',numerical_execution=r/'receipt.json')
w.dispatch('numerical-study.create_experiment',{'shape':[1,1],'reason':'Keep one accepted tiny calculation.'})
with patch.object(LocalExecution,'submit',return_value=None):
    w.dispatch('numerical-study.submit',{'experiment_id':'p0001'})
w.checkpoint(); w.close()
`)
      expect(prepared.status, prepared.stderr).toBe(0)
      const receipt = readFileSync(join(root, 'receipt.json'))
      const original = JSON.parse(readFileSync(join(root, 'original/worker/ledger.json'), 'utf8'))
      const result = spawnSync(process.execPath, [LAUNCH, '--program', 'numerical-study',
        '--numerical-task', join(root, 'task'), '--numerical-context', join(root, 'original'),
        '--run-root', join(root, 'paused'), '--route', 'autotqft-mock', '--model', 'mock', '--effort', '',
        '--dsh-patch', join(FIXTURES, 'mock-numerical.patch.yml'), '--keep-home', '--no-tmux-check'], {
        env: { ...process.env, AUTOTQFT_NUMERICAL_EXECUTION: join(root, 'receipt.json'), AUTOTQFT_MOCK_PAUSE: '1' },
        encoding: 'utf8', timeout: SMOKE_TIMEOUT_MS - 10_000,
      })
      expect(result.status, result.stderr.slice(-2500)).toBe(0)
      const manifest = JSON.parse(readFileSync(join(root, 'paused/autotqft-dsh-run.json'), 'utf8')).body
      const paused = JSON.parse(readFileSync(join(root, 'paused/worker/ledger.json'), 'utf8'))
      expect(manifest.session.turn_end_kind).toBe('completed')
      expect(paused.errors).toHaveLength(1)
      expect(paused.numerical_study.research_pause.reason).toContain('explicit research continuation')
      expect(paused.numerical_study.analysis).toBeNull()
      expect(Object.keys(paused.numerical_study.jobs)).toEqual(['p0001'])
      expect(paused.numerical_study.jobs).toEqual(original.numerical_study.jobs)
      expect(readFileSync(join(root, 'receipt.json'))).toEqual(receipt)
      const resumed = python(`
from pathlib import Path
import json,sys,time
from autotqft.dshworker import Worker
from autotqft.realization.study_handoff import reopen_numerical
r=Path(sys.argv[1]); w=Worker(r/'resumed','numerical-study',numerical_task=r/'task',
    numerical_execution=r/'receipt.json',numerical_context=r/'paused')
w.dispatch('numerical-study.submit',{'experiment_id':'p0001'})
for _ in range(600):
    job=w.dispatch('numerical-study.inspect',{'experiment_id':'p0001'})
    if job['last_observation']['state']=='SUCCEEDED': break
    time.sleep(.02)
else: raise AssertionError('The original tiny job did not finish')
w.dispatch('numerical-study.collect',{'experiment_id':'p0001'})
w.dispatch('numerical-study.analyze',{'observations':'The original accepted calculation completed.',
    'limitations':'Scripted lifecycle control only.','next_questions':'No new calculation.'})
w.checkpoint(); w.close()
study=reopen_numerical(r/'resumed',json.loads((r/'task/model.json').read_bytes()))
assert len(study['jobs'])==1 and len(study['runs'])==1
assert study['attempts']==[{'plan':'p0001','status':'computed'}]
`)
      expect(resumed.status, resumed.stderr).toBe(0)
    } finally { cleanup(root) }
  }, SMOKE_TIMEOUT_MS)

  it.each([false, true])('reviews job progress independently of unavailable resources (%s)', async unavailable => {
    let now = 100_000
    let collection: object | null = null
    let reminders = 0
    const methods: string[] = []
    const job = { computation_collected: false, last_observation: { state: 'RUNNING' },
      review: { next_review_at: 100 as number | null, interval_seconds: 300, kind: 'startup' as string | null } }
    await reviewNumericalJobs(async method => {
      methods.push(method)
      return method === 'ledger' ? { numerical_study: { analysis: null, jobs: { p0001: { collection } } } }
        : { jobs: { p0001: job }, ...(unavailable ? { resources: { status: 'unavailable', reason: 'execution_resources_unavailable' } } : {}) }
    }, async message => {
      reminders++
      if (reminders === 1) {
        expect(message).toContain('startup')
        job.review = { next_review_at: 102, interval_seconds: 2, kind: 'periodic' }
      } else if (reminders === 2) {
        expect(now).toBe(102_000) // A shorter agent-selected cadence takes effect.
        // An ignored review must not trigger a tight inference loop.
      } else if (reminders === 3) {
        expect(now).toBe(104_000)
        job.review = { next_review_at: 1000, interval_seconds: 300, kind: 'periodic' }
      } else {
        expect(reminders).toBe(4)
        expect(now).toBe(134_000)
        expect(message).toContain('SUCCEEDED')
        collection = {}; job.computation_collected = true
      }
      return 'completed'
    }, async ms => {
      now += ms
      if (now > 104_000) {
        job.last_observation.state = 'SUCCEEDED'
        job.review = { next_review_at: null, interval_seconds: 300, kind: null }
      }
    }, () => now)
    expect(reminders).toBe(4)
    expect(new Set(methods)).toEqual(new Set(['ledger', 'numerical-study.inspect']))
    job.computation_collected = false
    let turns = 0
    await reviewNumericalJobs(async method => method === 'ledger'
      ? { numerical_study: { analysis: null, jobs: { p0001: { collection: null } } } } : { jobs: { p0001: job } },
    async () => { turns++; return 'interrupted' }, async () => { throw new Error('No retry after explicit interruption') }, () => now)
    expect(turns).toBe(1)
  })

  it.each([
    [undefined, 'waiting_for_resources'], ['nexec-' + 'a'.repeat(32), 'waiting_for_resources'],
    [undefined, 'host_observation_unavailable'], ['nexec-' + 'a'.repeat(32), 'host_observation_unavailable'],
  ])('retries a waiting frozen job %s after %s without a new experiment', async (job, reason) => {
    const key = job ?? 'p0001'
    let collection: object | null = null
    const calls: Array<[string, unknown]> = []
    const waiting = { job, computation_collected: false,
      last_observation: { state: 'PREPARED', reason },
      review: { next_review_at: 0, interval_seconds: 300, kind: reason } }
    await reviewNumericalJobs(async (method, params) => {
      calls.push([method, params])
      if (method === 'ledger') return { numerical_study: { analysis: null, jobs: { [key]: { collection } } } }
      if (method === 'numerical-study.inspect') return { jobs: { [key]: waiting },
        resources: { status: 'unavailable', reason: 'execution_resources_unavailable' } }
      expect(method).toBe('numerical-study.submit')
      expect(params).toEqual(job ? { job } : { experiment_id: 'p0001' })
      return { ...waiting, last_observation: { state: 'SUCCEEDED' },
        review: { next_review_at: null, interval_seconds: 300, kind: null } }
    }, async message => {
      expect(calls.some(([method]) => method === 'numerical-study.submit')).toBe(true)
      expect(message).toContain('SUCCEEDED')
      collection = {}
      return 'completed'
    }, async () => { throw new Error('The completed control needs no polling') })
    expect(calls.filter(([method]) => method === 'numerical-study.submit')).toHaveLength(1)
  })

  it('does not hide worker loss behind an unavailable resource observation', async () => {
    const failure = new Error('worker process lost')
    await expect(reviewNumericalJobs(async method => {
      if (method === 'ledger') return { numerical_study: { analysis: null,
        jobs: { p0001: { collection: null } } } }
      throw failure
    }, async () => { throw new Error('No fabricated review without job observations') })).rejects.toBe(failure)
  })

  it.each([
    ['waiting_for_resources', undefined],
    ['host_observation_unavailable', undefined],
    ['waiting_for_resources', 'nexec-' + 'a'.repeat(32)],
    ['host_observation_unavailable', 'nexec-' + 'a'.repeat(32)],
  ])('reviews unchanged %s for %s on time, then startup, quiet computation and completion', async (reason, job) => {
    const key = job ?? 'p0001'
    let now = 100_000
    let collection: object | null = null
    let submissions = 0
    let reviews = 0
    const waits: number[] = []
    const pending = { job, computation_collected: false,
      last_observation: { state: 'PREPARED', reason },
      review: { next_review_at: 0 as number | null, interval_seconds: 300, kind: reason as string | null } }
    await reviewNumericalJobs(async (method, params) => {
      if (method === 'ledger') return { numerical_study: { analysis: null, jobs: { [key]: { collection } } } }
      if (method === 'numerical-study.inspect') return { jobs: { [key]: pending } }
      expect(method).toBe('numerical-study.submit')
      expect(params).toEqual(job ? { job } : { experiment_id: key })
      if (++submissions === 4) {
        pending.last_observation.state = 'RUNNING'
        pending.review = { next_review_at: now / 1000, interval_seconds: 300, kind: 'startup' }
      }
      return pending
    }, async message => {
      if (++reviews === 1) {
        expect(submissions).toBe(1)
        expect(message).toContain(reason)
        pending.review = { next_review_at: 110, interval_seconds: 10, kind: reason }
      } else if (reviews === 2) {
        expect(now).toBe(110_000)
        expect(submissions).toBe(3)
        expect(pending.last_observation.state).toBe('PREPARED')
        pending.review = { next_review_at: 3710, interval_seconds: 3600, kind: reason }
      } else if (reviews === 3) {
        expect(now).toBe(110_000) // Waiting reviews cannot postpone initialization.
        expect(submissions).toBe(4)
        expect(message).toContain('startup')
        pending.review = { next_review_at: 120, interval_seconds: 10, kind: 'periodic' }
      } else if (reviews === 4) {
        expect(now).toBe(120_000)
        expect(message).toContain('periodic')
        expect(pending.last_observation.state).toBe('RUNNING') // No new output or state change.
        pending.last_observation.state = 'SUCCEEDED'
        pending.review = { next_review_at: null, interval_seconds: 300, kind: null }
      } else {
        expect(reviews).toBe(5)
        expect(message).toContain('SUCCEEDED')
        collection = {}; pending.computation_collected = true
      }
      return 'completed'
    }, async ms => { waits.push(ms); now += ms }, () => now)
    expect(waits).toEqual([10_000, 10_000])
    expect(submissions).toBe(4)
    expect(reviews).toBe(5)
  })

  it('reviews requirements while another authorized request waits for temporary capacity', async () => {
    const jobs = {
      p0001: { computation_collected: false,
        last_observation: { state: 'PREPARED', reason: 'waiting_for_resources' },
        review: { next_review_at: 0, interval_seconds: 300, kind: 'waiting_for_resources' } },
      p0002: { computation_collected: false,
        last_observation: { state: 'PREPARED', reason: 'memory_requirements_need_review' },
        review: { next_review_at: 0, interval_seconds: 300, kind: 'memory_requirements_need_review' } },
    }
    let submissions = 0
    let reviews = 0
    await reviewNumericalJobs(async (method, params) => {
      if (method === 'ledger') return { numerical_study: { analysis: null, jobs: {
        p0001: { collection: null }, p0002: { collection: null },
      } } }
      if (method === 'numerical-study.inspect') return { jobs }
      expect(method).toBe('numerical-study.submit')
      expect(params).toEqual({ experiment_id: 'p0001' })
      submissions++
      return jobs.p0001
    }, async message => {
      reviews++
      expect(message).toContain('p0002 (memory_requirements_need_review)')
      expect(message).toContain('p0001 (waiting_for_resources)')
      return 'interrupted' // An interrupted model must leave both requests unchanged.
    }, async () => { throw new Error('A required review is already due') }, () => 100_000)
    expect(submissions).toBe(1)
    expect(reviews).toBe(1)
    expect(Object.values(jobs).every(job => job.last_observation.state === 'PREPARED')).toBe(true)
  })

  it.each(['interrupted', 'aborted', 'blocked', 'max-tokens', null])('does not retry intentional or unclassified host ending %s', async kind => {
    let turns = 0
    await reviewNumericalJobs(async method => method === 'ledger'
      ? { numerical_study: { analysis: null, jobs: { p0001: { collection: null } } } }
      : { jobs: { p0001: { computation_collected: false, last_observation: { state: 'RUNNING' },
        review: { next_review_at: 0, interval_seconds: 300, kind: 'startup' } } } },
    async () => { turns++; return numericalTurnOutcome(kind) },
    async () => { throw new Error('An explicit stop must not become a retry') })
    expect(turns).toBe(1)
  })

  it.each(['TRANSPORT', 'TIMEOUT', 'SERVER', 'RATE_LIMIT'])('recovers %s before submission and after collection', async code => {
    for (const jobs of [{}, { p0001: { collection: { retained: true } } }]) {
      let clock = 0
      let turns = 0
      let analyzed = false
      await reviewNumericalJobs(async method => {
        expect(method).toBe('ledger') // No pending job to inspect or resubmit.
        return { numerical_study: { analysis: analyzed ? {} : null, jobs } }
      }, async message => {
        expect(message).toContain('Re-read retained job and evidence state')
        expect(message).toContain('execution_authorization')
        if (++turns === 1) return numericalTurnOutcome('error', { code, message: 'transient control' })
        analyzed = true
        return 'completed'
      }, async ms => { expect(ms).toBeLessThanOrEqual(30_000); clock += ms }, () => clock,
      numericalTurnOutcome('error', { code, message: 'transient control' }))
      expect(turns).toBe(2)
      expect(clock).toBe(90_000)
    }
  })

  it.each(['AUTH', 'QUOTA', 'INVALID_CREDENTIAL', 'MISSING_CREDENTIAL', 'UNKNOWN'])('retains resumable work without indefinitely retrying %s', async code => {
    const outcome = numericalTurnOutcome('error', { code, message: 'operator action required' })
    expect(outcome).toBe('unavailable')
    await reviewNumericalJobs(async () => { throw new Error('No scientific or job mutation after operational failure') },
      async () => { throw new Error('Do not silently change credentials or retry permanently unavailable access') },
      async () => { throw new Error('No unproductive waiting') }, Date.now, outcome)
  })

  it('keeps admission alive during inference backoff and recovers the same jobs', async () => {
    let now = 100_000
    let collected = false
    let turns = 0
    let submissions = 0
    const times: number[] = []
    const waiting = { job: 'retained-job', computation_collected: false,
      last_observation: { state: 'PREPARED', reason: 'waiting_for_resources' },
      review: { next_review_at: 100, interval_seconds: 3600, kind: 'waiting_for_resources' } }
    await reviewNumericalJobs(async (method, params) => {
      if (method === 'ledger') return { numerical_study: { analysis: null,
        jobs: { p0001: { collection: collected ? {} : null } } } }
      if (method === 'numerical-study.inspect') return { jobs: { p0001: waiting } }
      expect(method).toBe('numerical-study.submit')
      expect(params).toEqual({ job: 'retained-job' })
      if (++submissions === 3) {
        waiting.last_observation = { state: 'SUCCEEDED', reason: 'finished' }
        waiting.review = { next_review_at: 100, interval_seconds: 3600, kind: 'SUCCEEDED' }
      }
      return waiting
    }, async message => {
      times.push(now)
      if (++turns > 1) expect(message).toContain('previous inference turn failed')
      if (turns < 3) return numericalTurnOutcome('error')
      expect(waiting.last_observation.state).toBe('SUCCEEDED')
      waiting.computation_collected = true; collected = true
      return 'completed'
    }, async ms => { expect(ms).toBeLessThanOrEqual(30_000); now += ms }, () => now)
    expect(times).toEqual([100_000, 130_000, 190_000])
    expect(submissions).toBe(3)
  })

  it('keeps other numerical work supervised after a refused automatic submission', async () => {
    let now = 100_000
    let turns = 0
    const submissionTimes: number[] = []
    const refusal = 'Numerical request refused: The execution environment changed after preparation.'
    const jobs = {
      p0001: { job: 'nexec-' + 'a'.repeat(32), computation_collected: false,
        last_observation: { state: 'PREPARED', reason: 'waiting_for_resources' },
        review: { next_review_at: 3600 as number | null, interval_seconds: 120, kind: 'waiting_for_resources' as string | null } },
      p0002: { job: 'nexec-' + 'b'.repeat(32), computation_collected: false,
        last_observation: { state: 'RUNNING', reason: '' },
        review: { next_review_at: 110 as number | null, interval_seconds: 10, kind: 'periodic' as string | null } },
    }
    await reviewNumericalJobs(async (method, params) => {
      if (method === 'ledger') return { numerical_study: { analysis: null,
        jobs: Object.fromEntries(Object.entries(jobs).map(([key, job]) => [key, { collection: job.computation_collected ? {} : null }])) } }
      if (method === 'numerical-study.inspect') return { jobs }
      expect(method).toBe('numerical-study.submit')
      expect(params).toEqual({ job: jobs.p0001.job })
      submissionTimes.push(now)
      if (submissionTimes.length === 1) throw new WorkerError({ class: 'invalid_request', reason: refusal }, -32000)
      jobs.p0001.last_observation = { state: 'SUCCEEDED', reason: 'finished' }
      jobs.p0001.review = { next_review_at: null, interval_seconds: 120, kind: null }
      return jobs.p0001
    }, async message => {
      turns++
      if (turns === 1) {
        expect(now).toBe(100_000) // A new refusal needs attention before the old capacity-review clock.
        expect(message).toContain(refusal)
        expect(message).toContain('submission_refused')
        return 'failed' // Inference trouble must not disable observation or the same-job retry.
      }
      if (!jobs.p0002.computation_collected) {
        expect(now).toBe(130_000)
        expect(message).toContain('p0002 (SUCCEEDED)')
        expect(jobs.p0001.last_observation.state).toBe('PREPARED')
        jobs.p0002.computation_collected = true
      } else {
        expect(now).toBe(220_000)
        expect(message).toContain('p0001 (SUCCEEDED)')
        expect(message).not.toContain(refusal)
        jobs.p0001.computation_collected = true
      }
      return 'completed'
    }, async ms => {
      expect(ms).toBeGreaterThan(0); expect(ms).toBeLessThanOrEqual(30_000)
      now += ms
      if (now >= 110_000 && !jobs.p0002.computation_collected) {
        jobs.p0002.last_observation.state = 'SUCCEEDED'
        jobs.p0002.review = { next_review_at: null, interval_seconds: 10, kind: null }
      }
    }, () => now)
    expect(submissionTimes).toEqual([100_000, 220_000])
    expect(turns).toBe(3)
    expect(Object.values(jobs).every(job => job.computation_collected)).toBe(true)
  })

  it('does not conceal an untyped worker failure as a submission refusal', async () => {
    const failure = new Error('worker process vanished')
    const job = { computation_collected: false, last_observation: { state: 'PREPARED', reason: 'waiting_for_resources' },
      review: { next_review_at: 0, interval_seconds: 300, kind: 'waiting_for_resources' } }
    await expect(reviewNumericalJobs(async method => {
      if (method === 'ledger') return { numerical_study: { analysis: null, jobs: { p0001: { collection: null } } } }
      if (method === 'numerical-study.inspect') return { jobs: { p0001: job } }
      throw failure
    }, async () => { throw new Error('No fabricated operational review after losing the worker') })).rejects.toBe(failure)
  })

  it('keeps requested numerical evidence complete through the pressure-pruning seam', () => {
    const root = mkdtempSync(join(tmpdir(), 'autotqft-complete-tool-result-'))
    const prepare = spawnSync(required('AUTOTQFT_PYTHON'), ['-B', '-c', `
from pathlib import Path
import json, sys
from autotqft.realization.observables_test import two_spins
from autotqft.realization.numerical_program import prepare_task, encoded
r=Path(sys.argv[1]); (r/'source.json').write_bytes(encoded(two_spins()))
research={'question':'Read the complete supplied numerical record; no phase-identification claim.', 'target_answers':'not_supplied',
 'resources':{'precision.json':{'kind':'reference','text':json.dumps({
 'before':'a"'*600,'error_bound':.25,'after':'b"'*600})}}}
prepare_task(r/'source.json',r/'task',dict(max_dimension=16,max_cells=2,max_runs=1,quality_tolerance=1e-9),research=research)
`, root], { env: { ...process.env, PYTHONPATH: join(ROOT, '../../prototype') }, encoding: 'utf8' })
    try {
      expect(prepare.status, prepare.stderr).toBe(0)
      for (const forcePruner of [true, false]) {
        const name = forcePruner ? 'adverse-pruner' : 'ordinary-profile'
        const overlay = readFileSync(join(FIXTURES, 'mock-numerical.patch.yml'), 'utf8')
          .replace('./mock-numerical.js', JSON.stringify(join(FIXTURES, 'mock-numerical.js')))
          + (forcePruner ? '\n- { id: tool-result-pruner, disabled: false }\n' : '')
        const patchPath = join(root, `${name}.yml`)
        writeFileSync(patchPath, overlay)
        const runRoot = join(root, name)
        const result = spawnSync(process.execPath, [LAUNCH, '--program', 'numerical-study',
          '--numerical-task', join(root, 'task'), '--run-root', runRoot, '--route', 'autotqft-mock',
          '--model', 'mock', '--effort', '', '--dsh-patch', patchPath, '--keep-home', '--no-tmux-check'],
        { env: { ...process.env, AUTOTQFT_MOCK_LONG_RESULT: '1' }, encoding: 'utf8', timeout: 120_000 })
        const manifest = JSON.parse(readFileSync(join(runRoot, 'autotqft-dsh-run.json'), 'utf8')).body
        const session = readFileSync(join(runRoot, 'session/session.jsonl'), 'utf8')
        if (forcePruner) {
          expect(result.status).not.toBe(0)
          expect(session).toContain('tool result middle pruned')
          expect(session).toContain('cut before the model could read it')
          expect(manifest.numerical_study.analysis).toBeNull()
        } else {
          expect(result.status, result.stderr + session.slice(-3000)).toBe(0)
          expect(session).not.toContain('tool result middle pruned')
          expect(manifest.numerical_study.analysis.resource).toBe('analysis.json')
          expect(manifest.numerical_study.runs).toHaveLength(1)
          const analysis = JSON.parse(readFileSync(join(runRoot, 'numerical/analysis.json'), 'utf8'))
          expect(analysis.observations).toContain('error_bound=0.25')
        }
      }
    } finally { cleanup(root) }
  }, SMOKE_TIMEOUT_MS)

  it('selects a persistent experiment after startup and reopens recovered research without recomputing', async () => {
    const parent = process.env.AUTOTQFT_C_INTEGRATION_TEST_OUTPUT ?? tmpdir()
    const root = mkdtempSync(join(parent, 'autotqft-selected-experiment-'))
    const python = (source: string) => spawnSync(required('AUTOTQFT_PYTHON'), ['-B', '-c', source, root],
      { env: { ...process.env, PYTHONPATH: join(ROOT, '../../prototype') }, encoding: 'utf8' })
    const prepare = python(`
from pathlib import Path
import sys
from autotqft.realization.observables_test import two_spins
from autotqft.realization.numerical_program import prepare_task, encoded
from autotqft.realization.numerical_execution import LocalExecution
from autotqft.realization.numerical_jobs import prepare
r=Path(sys.argv[1]); (r/'source.json').write_bytes(encoded(two_spins()))
prepare_task(r/'source.json',r/'task',dict(max_dimension=64,max_cells=3,max_runs=3,quality_tolerance=1e-9,memory_bytes=512*1024**2))
LocalExecution.create(r/'pool',threads=4,memory_bytes=512*1024**2)
prepare(r/'task',r/'pool',r/'connection.json',threads=2,memory_bytes=512*1024**2)
`)
    expect(prepare.status, prepare.stderr).toBe(0)
    const invoke = (name: string) => spawnSync(process.execPath, [LAUNCH, '--program', 'numerical-study',
      '--numerical-task', join(root, 'task'), ...name === 'collect' ? ['--numerical-context', join(root, 'submit')] : [], '--run-root', join(root, name), '--route', 'autotqft-mock',
      '--model', 'mock', '--effort', '', '--dsh-patch', join(FIXTURES, 'mock-numerical.patch.yml'), '--keep-home', '--no-tmux-check'],
    { env: { ...process.env, AUTOTQFT_NUMERICAL_EXECUTION: join(root, 'connection.json'),
      JULIA_BIN: join(root, 'absent-julia') },
      encoding: 'utf8', timeout: 120_000 })
    try {
      expect(readdirSync(join(root, 'pool/jobs'))).toEqual([])
      const first = invoke('submit')
      expect(first.status, first.stderr).toBe(0)
      expect(existsSync(join(root, 'submit/session/session.jsonl')), first.stderr).toBe(true)
      expect(readFileSync(join(root, 'submit/session/session.jsonl'), 'utf8')).toContain('Numerical job review is due')
      const connection = JSON.parse(readFileSync(join(root, 'connection.json'), 'utf8'))
      expect(Object.keys(connection.jobs)).toEqual(['p0001'])
      const job = connection.jobs.p0001.job
      const jobRoot = join(root, 'pool/jobs', job)
      const request = readFileSync(join(jobRoot, 'request.json'))
      const deadline = Date.now() + 30_000
      while (!existsSync(join(jobRoot, 'result.json'))) {
        if (Date.now() > deadline) throw new Error('The selected tiny experiment did not finish')
        await new Promise(resolve => setTimeout(resolve, 50))
      }
      const producer = readFileSync(join(jobRoot, 'work/study/worker/ledger.json'))
      const body = JSON.parse(readFileSync(join(root, 'submit/autotqft-dsh-run.json'), 'utf8')).body
      expect(body.numerical_study.runs.map((r: {status: string}) => r.status)).toEqual(['computed', 'computed'])
      expect(body.numerical_study.measurements).toHaveLength(1)
      expect(body.numerical_study.size_analyses).toHaveLength(1)
      expect(body.numerical_study.analysis.resource).toBe('analysis.json')
      expect(readdirSync(join(root, 'pool/jobs'))).toEqual([job])
      expect(readFileSync(join(jobRoot, 'request.json'))).toEqual(request)
      expect(readFileSync(join(jobRoot, 'work/study/worker/ledger.json'))).toEqual(producer)
      const reopened = python(`
from pathlib import Path
import json, sys
from autotqft.realization.study_handoff import reopen_numerical
from autotqft.realization.numerical_jobs_test import blind_history
from autotqft.realization.numerical_program import validate_history
r=Path(sys.argv[1]); physical=json.loads((r/'task/model.json').read_bytes())
study=reopen_numerical(r/'submit',physical)
assert len(study['jobs']) == 1 and len(study['measurements']) == len(study['size_analyses']) == 1
assert 'inputs/first-round.json' not in study['files']
validate_history(blind_history(study,physical),physical)
`)
      expect(reopened.status, reopened.stderr).toBe(0)
      expect(spawnSync('pgrep', ['-f', `autotqft.dshworker --run-root ${join(root, 'submit')}`], { encoding: 'utf8' }).stdout.trim()).toBe('')
    } finally {
      python(`
from pathlib import Path
import json, sys, time, uuid
from autotqft.realization.numerical_execution import LocalExecution
r=Path(sys.argv[1]); c=json.loads((r/'connection.json').read_bytes()); p=LocalExecution(c['pool'])
for job in c['jobs'].values():
    v=p.reconcile(job['job'])
    if v['reservation_held']:
        p.control(job['job'],control_id=uuid.uuid4().hex,action='cancel',expected_request=job['request'],observed_at=v['last_observation']['observed_at'])
        for _ in range(100):
            if not p.reconcile(job['job'])['reservation_held']: break
            time.sleep(.1)
`)
      if (!process.env.AUTOTQFT_C_INTEGRATION_TEST_OUTPUT) cleanup(root)
    }
  }, SMOKE_TIMEOUT_MS)

  it.each([{ partial: false, waiting: false }, { partial: true, waiting: false }, { partial: false, waiting: true }])(
    'reviews an unchanged real job and resumes supervision after inference failure (%j)', async ({ partial, waiting }) => {
    const parent = process.env.AUTOTQFT_C_INTEGRATION_TEST_OUTPUT ?? tmpdir()
    const root = mkdtempSync(join(parent, 'autotqft-persistent-composition-'))
    const python = (source: string) => spawnSync(required('AUTOTQFT_PYTHON'), ['-B', '-c', source, root],
      { env: { ...process.env, PYTHONPATH: join(ROOT, '../../prototype') }, encoding: 'utf8' })
    const prepare = python(`
from pathlib import Path
import sys
${partial ? 'from autotqft.realization.partial_study_test import noncommuting_model as make_model, POLICY' : 'from autotqft.realization.observables_test import two_spins as make_model\nfrom autotqft.realization.numerical_jobs_test import POLICY'}
from autotqft.realization.numerical_program import prepare_task, encoded
from autotqft.realization.numerical_execution import LocalExecution
from autotqft.realization.numerical_jobs import prepare
r=Path(sys.argv[1]); (r/'source.json').write_bytes(encoded(make_model()))
prepare_task(r/'source.json',r/'task',POLICY)
pool=LocalExecution.create(r/'pool',threads=${waiting ? 4 : 2},memory_bytes=512*1024**2)
${waiting ? `(r/'hold.py').write_text("from pathlib import Path\\nimport time\\nwhile not Path('release').exists(): time.sleep(.02)\\nPath('answer').touch()\\n")
occupant=pool.prepare(source_root=r,source_paths=['hold.py'],inputs={},threads=2,memory_bytes=384*1024**2,
    stages=[{'id':'hold','argv':['python','../source/hold.py'],'required_outputs':['answer']}])
(r/'occupant.json').write_bytes(encoded({'job':occupant['job']}))
pool.submit(occupant['job'])` : ''}
print(prepare(r/'task',r/'pool',r/'receipt.json',threads=2,memory_bytes=${partial ? 512 : 256}*1024**2,wall_seconds=120))
`)
    expect(prepare.status, prepare.stderr).toBe(0)
    const receipt = JSON.parse(readFileSync(join(root, 'receipt.json'), 'utf8'))
    let jobRoot = ''
    let job = ''
    const invoke = (name: string) => spawn(process.execPath, [LAUNCH, '--program', 'numerical-study',
      '--numerical-task', join(root, 'task'), ...name === 'collect' ? ['--numerical-context', join(root, 'submit')] : [], '--run-root', join(root, name), '--route', 'autotqft-mock',
      '--model', 'mock', '--effort', '', '--dsh-patch', join(FIXTURES, 'mock-numerical.patch.yml'), '--keep-home', '--no-tmux-check'],
    { env: { ...process.env, AUTOTQFT_NUMERICAL_EXECUTION: join(root, 'receipt.json') }, detached: true, stdio: ['ignore', 'pipe', 'pipe'] })
    const waitFor = async (condition: () => boolean) => {
      const deadline = Date.now() + 120_000
      while (!condition()) {
        if (Date.now() > deadline) throw new Error('Persistent composition did not reach the expected state')
        await new Promise(resolve => setTimeout(resolve, 10))
      }
    }
    const launchRun = (name: string) => {
      const child = invoke(name)
      let output = ''
      child.stdout.on('data', chunk => { output += chunk })
      child.stderr.on('data', chunk => { output += chunk })
      return { child, get output() { return output }, done: new Promise<number | null>((resolve, reject) => {
        child.once('error', reject)
        child.once('close', code => { writeFileSync(join(root, name + '.log'), output); resolve(code) })
      }) }
    }
    let heldGroup: number | undefined
    const first = launchRun('submit')
    try {
      await waitFor(() => {
        const connection = JSON.parse(readFileSync(join(root, 'receipt.json'), 'utf8'))
        if (!connection.jobs.p0001) return false
        job = connection.jobs.p0001.job
        jobRoot = join(root, 'pool/jobs', job)
        if (!existsSync(join(jobRoot, 'state.json'))) return false
        const state = JSON.parse(readFileSync(join(jobRoot, 'state.json'), 'utf8'))
        if (waiting) return state.state === 'PREPARED' && state.reason === 'waiting_for_resources'
        if (state.state !== 'RUNNING') return false
        // Operator-only fault injection holds the real tiny solver during
        // plugin disposal. No test stage or arbitrary code enters role tools.
        heldGroup = state.stage_process_group
        process.kill(-heldGroup!, 'SIGSTOP')
        return true
      })
      await waitFor(() => first.output.includes('numerical inference unavailable; retry'))
      expect(first.child.exitCode).toBeNull()
      const reviews = readdirSync(join(jobRoot, 'controls')).filter(p => p.endsWith('.request.json'))
        .map(p => JSON.parse(readFileSync(join(jobRoot, 'controls', p), 'utf8')))
      expect(reviews).toHaveLength(2)
      expect(reviews.every(r => r.action === 'review' && r.review_notes.includes('Read stage 0'))).toBe(true)
      const pending = JSON.parse(readFileSync(join(root, 'submit/worker/ledger.json'), 'utf8'))
      expect(pending.numerical_study.jobs.p0001.job).toBe(job)
      expect(pending.numerical_study.analysis).toBeNull()
      expect(pending.numerical_study.runs).toEqual([])
      expect(existsSync(join(jobRoot, 'result.json'))).toBe(false)
      let started: Buffer
      if (waiting) {
        expect(existsSync(join(jobRoot, 'started.json'))).toBe(false)
        const resume = python(`
from pathlib import Path
import json,sys,time
from autotqft.realization.numerical_execution import LocalExecution
r=Path(sys.argv[1]); p=LocalExecution(r/'pool')
occupant=json.loads((r/'occupant.json').read_bytes())['job']
(r/'pool/jobs'/occupant/'work/release').touch()
for _ in range(200):
    if not p.reconcile(occupant)['reservation_held']: break
    time.sleep(.02)
else: raise AssertionError('The controlled occupant did not release resources')
`)
        expect(resume.status, resume.stderr).toBe(0)
      } else {
        started = readFileSync(join(jobRoot, 'started.json'))
        process.kill(-heldGroup!, 'SIGCONT'); heldGroup = undefined
      }
      await waitFor(() => existsSync(join(jobRoot, 'result.json')))
      if (waiting) started = readFileSync(join(jobRoot, 'started.json'))
      const result = readFileSync(join(jobRoot, 'result.json'))
      expect(JSON.parse(result.toString()).state).toBe('SUCCEEDED')
      const producer = readFileSync(join(jobRoot, 'work/study/worker/ledger.json'))
      expect(await first.done, first.output).toBe(0)
      const session = readFileSync(join(root, 'submit/session/session.jsonl'), 'utf8')
      expect(session).toContain('previous inference turn failed')
      const complete = JSON.parse(readFileSync(join(root, 'submit/autotqft-dsh-run.json'), 'utf8')).body
      expect(spawnSync('pgrep', ['-f', `autotqft.dshworker --run-root ${join(root, 'submit')}`], { encoding: 'utf8' }).stdout.trim()).toBe('')
      expect(complete.numerical_study.jobs.p0001.job).toBe(job)
      expect(complete.numerical_study.jobs.p0001.collection.sha256).toMatch(/^[0-9a-f]{64}$/)
      expect(complete.numerical_study.runs.map((r: {status: string}) => r.status)).toEqual(['computed', 'computed'])
      expect(complete.numerical_study.analysis.resource).toBe('analysis.json')
      const finalReviews = readdirSync(join(jobRoot, 'controls')).filter(p => p.endsWith('.result.json'))
        .map(p => JSON.parse(readFileSync(join(jobRoot, 'controls', p), 'utf8')))
      expect(finalReviews.some(r => r.outcome === 'applied' && r.next_review_at === null)).toBe(true)
      expect(readFileSync(join(jobRoot, 'started.json'))).toEqual(started!)
      expect(readFileSync(join(jobRoot, 'result.json'))).toEqual(result)
      expect(readFileSync(join(jobRoot, 'work/study/worker/ledger.json'))).toEqual(producer)
      const reopened = python(`
from pathlib import Path
import json, sys
from autotqft.realization.study_handoff import reopen_numerical
r=Path(sys.argv[1]); study=reopen_numerical(r/'submit',json.loads((r/'task/model.json').read_bytes()))
assert len(study['attempts']) == 2 and len(study['jobs']) == 1
${partial ? `from autotqft.realization.numerical_jobs_test import blind_history
from autotqft.realization.numerical_program import validate_history
physical=json.loads((r/'task/model.json').read_bytes())
validate_history(blind_history(study,physical),physical)
summary=json.loads(study['files']['runs/p0001/low-energy/summary.json'])
assert summary['returned_count'] < summary['dimension']
assert summary['quality']['coverage'] == 'unresolved'
assert json.loads(study['files']['runs/p0001/prefixes.json'])['lowest_indices_checked'] is False` : ''}
`)
      expect(reopened.status, reopened.stderr).toBe(0)
      expect(readdirSync(join(root, 'pool/jobs'))).toHaveLength(waiting ? 2 : 1)
    } finally {
      if (first.child.exitCode === null && first.child.signalCode === null) process.kill(-first.child.pid!, 'SIGTERM')
      if (heldGroup !== undefined) process.kill(-heldGroup, 'SIGCONT')
      // Reconcile before cleanup; cancel only this test's owned job if needed.
      python(`
from pathlib import Path
import json, sys, time, uuid
from autotqft.realization.numerical_execution import LocalExecution
r=Path(sys.argv[1]); c=json.loads((r/'receipt.json').read_bytes()); p=LocalExecution(c['pool'])
for directory in (r/'pool/jobs').iterdir():
    v=p.reconcile(directory.name)
    if v['reservation_held']:
        p.control(directory.name,control_id=uuid.uuid4().hex,action='cancel',expected_request=v['request'],observed_at=v['last_observation']['observed_at'])
        for _ in range(100):
            if not p.reconcile(directory.name)['reservation_held']: break
            time.sleep(.1)
`)
      if (!process.env.AUTOTQFT_C_INTEGRATION_TEST_OUTPUT) cleanup(root)
    }
  }, SMOKE_TIMEOUT_MS)

  it('revises an independently checked proposal and requires a fresh check for the changed model', () => {
    const root = mkdtempSync(join(tmpdir(), 'autotqft-proposal-check-smoke-'))
    const python = (source: string) => spawnSync(required('AUTOTQFT_PYTHON'), ['-B', '-c', source, root],
      { env: { ...process.env, PYTHONPATH: join(ROOT, '../../prototype') }, encoding: 'utf8' })
    try {
      const prepare = python(`
from pathlib import Path
from unittest.mock import patch
import sys
from autotqft.realization.proposal_check_feedback_test import setup_fixture, CATEGORY
from autotqft.realization.study_handoff import prepare_check_feedback_task
r=Path(sys.argv[1]); setup_fixture(r)
with patch('autotqft.realization.study_handoff.export_category_input', return_value=CATEGORY):
    prepare_check_feedback_task(r/'feedback-input', proposal_run=r/'proposal', revision='r0001', category_root=r/'category', checks=[r/'check.json'])
`)
      expect(prepare.status, prepare.stderr).toBe(0)
      const oldModel = readFileSync(join(root, 'proposal/lattice/revisions/r0001/model.json'))
      const oldCheck = readFileSync(join(root, 'check.json'))
      const result = spawnSync(process.execPath, [LAUNCH, '--program', 'lattice-proposal',
        '--lattice-task', join(root, 'feedback-input'), '--run-root', join(root, 'repair'),
        '--route', 'autotqft-mock', '--model', 'mock', '--effort', '', '--dsh-patch', join(FIXTURES, 'mock-proposal-check.patch.yml'),
        '--keep-home', '--no-tmux-check', 'Exercise the independent-check revision control.'],
      { env: { ...process.env }, encoding: 'utf8', timeout: SMOKE_TIMEOUT_MS - 10_000 })
      expect(result.status, result.stderr.slice(-3000)).toBe(0)
      const body = JSON.parse(readFileSync(join(root, 'repair/autotqft-dsh-run.json'), 'utf8')).body
      expect(body.terminal.state).toBe('completed')
      expect(body.run_kind).toBe('proposing')
      expect(body.dsh.worker.exit_state).toBe('disposed')
      const ledger = JSON.parse(readFileSync(join(root, 'repair/worker/ledger.json'), 'utf8')).lattice_proposal
      expect(ledger.revisions).toHaveLength(1)
      const decision = JSON.parse(readFileSync(join(root, 'repair/lattice', ledger.decision.resource), 'utf8'))
      expect(decision.action).toBe('study')
      expect(decision.candidate.resource).toBe('revisions/r0001/record.json')
      expect(decision.sources.map((r: { resource: string }) => r.resource)).toEqual(['inputs/check-0001.json'])
      const recheck = python(`
from pathlib import Path
from unittest.mock import patch
import sys
from autotqft.dshworker import Worker
from autotqft.realization.proposal_check_feedback_test import density_check, CATEGORY
from autotqft.realization.study_handoff import prepare_check_feedback_task
from autotqft.realization.lattice_task import json_text
r=Path(sys.argv[1]); p=r/'repair/lattice/revisions/r0001'
report=density_check(p/'model.json',p/'source.md')
assert report['checks'][0]['status']=='passed'
(r/'recheck.json').write_text(json_text(report))
with patch('autotqft.realization.study_handoff.export_category_input', return_value=CATEGORY):
    prepare_check_feedback_task(r/'fresh-input', proposal_run=r/'repair', revision='r0001', category_root=r/'category', checks=[r/'recheck.json'])
w=Worker(r/'fresh', 'lattice-proposal', r/'fresh-input')
previous=w.dispatch('lattice-proposal.describe', {})['predecessor']
w.dispatch('lattice-proposal.decide', {'candidate':'inputs/proposal-record.json','action':'study','reason':'Fresh independent source-action check passes; this is no phase assessment.','sources':previous['required_feedback']})
w.checkpoint()
`)
      expect(recheck.status, recheck.stderr).toBe(0)
      expect(readFileSync(join(root, 'proposal/lattice/revisions/r0001/model.json'))).toEqual(oldModel)
      expect(readFileSync(join(root, 'check.json'))).toEqual(oldCheck)
      expect(readFileSync(join(root, 'repair/lattice/revisions/r0001/source.md')))
        .toEqual(readFileSync(join(root, 'proposal/lattice/revisions/r0001/source.md')))
    } finally { rmSync(root, { recursive: true, force: true }) }
  }, SMOKE_TIMEOUT_MS)

  it('compares frozen evidence and executes a default restricted continuation with its original history', () => {
    const root = mkdtempSync(join(tmpdir(), 'autotqft-comparison-smoke-'))
    const prepare = spawnSync(required('AUTOTQFT_PYTHON'), ['-B', '-c', `
from pathlib import Path
from unittest.mock import patch
import sys
from autotqft.realization.study_handoff_test import setup_fixture, CATEGORY
from autotqft.realization.study_handoff import prepare_comparison_task
from autotqft.realization.lattice_task import binding, json_text
from autotqft.lattice import materials
r=Path(sys.argv[1]); setup_fixture(r)
record=__import__('json').loads(materials.read(r/'proposal/lattice', 'revisions/r0001/record.json'))
check={'subject':{k:record[k] for k in ('model_binding','source_binding')},
       'checker':{'name':'explicit routing nonresult','source_binding':binding(b'synthetic routing control')},
       'checks':[{'id':'source','area':'source_fidelity','status':'unsupported',
                  'claim':'RESTRICTED_TARGET_CHECK_CANARY','scope':'Synthetic transport control only.','findings':{}}],
       'phase_assessment':'not_assessed'}
(r/'check.json').write_text(json_text(check))
with patch('autotqft.realization.study_handoff.export_category_input', return_value=CATEGORY):
    prepare_comparison_task(r/'comparison-input',proposal_run=r/'proposal',revision='r0001',category_root=r/'category',numerical_run=r/'numerical',reviews=[r/'check.json'])
`, root], { env: { ...process.env, PYTHONPATH: join(ROOT, '../../prototype') }, encoding: 'utf8' })
    expect(prepare.status, prepare.stderr).toBe(0)
    const blind = readFileSync(join(root, 'numerical/numerical/analysis.json'))
    const invoke = (program: string, taskFlag: string, task: string, output: string, text: string[] = []) => spawnSync(process.execPath, [LAUNCH,
      '--program', program, taskFlag, task, '--run-root', output, '--route', 'autotqft-mock', '--model', 'mock', '--effort', '',
      '--dsh-patch', join(FIXTURES, 'mock-comparison.patch.yml'), '--keep-home', '--no-tmux-check', ...text,
    ], { env: { ...process.env, AUTOTQFT_MOCK_KEEPALIVE: '1' }, encoding: 'utf8', timeout: SMOKE_TIMEOUT_MS - 10_000 })
    try {
      const comparison = invoke('target-comparison', '--comparison-task', join(root, 'comparison-input'), join(root, 'comparison'))
      expect(comparison.status, comparison.stderr.slice(-3000)).toBe(0)
      expect(comparison.stderr).toContain('exiting accounted host after shutdown grace')
      const body = JSON.parse(readFileSync(join(root, 'comparison/autotqft-dsh-run.json'), 'utf8')).body
      expect(body.terminal.state).toBe('completed')
      expect(body.run_kind).toBe('comparison')
      expect(body.firewall.program_class).toBe('target_aware')
      expect(body.target_comparison.assessment.resource).toBe('assessment.json')
      const comparisonLog = readFileSync(join(root, 'comparison/session/session.jsonl'), 'utf8')
      expect(comparisonLog).toContain('Comparison must cite available resources')
      expect(comparisonLog).toContain('Comparison is frozen')
      expect(comparisonLog).not.toContain('A model request after comparison assessment froze is unnecessary')
      expect(body.session.turn_end_kind).toBe('completed')
      expect(body.budget.slots).toBe(0)
      expect(body.candidates).toEqual([])
      expect(body.validation_requests).toEqual([])
      expect(body.dsh.tool_roster.every((name: string) => !name.includes('numerical_study') && !name.includes('lattice_proposal'))).toBe(true)
      expect(readdirSync(join(root, 'comparison/dsh-home/skills'))).toEqual(['program-target-comparison'])
      expect(JSON.parse(readFileSync(join(root, 'comparison/comparison/assessment.json'), 'utf8')).all_numerical_runs).toHaveLength(2)
      const feedbackInput = spawnSync(required('AUTOTQFT_PYTHON'), ['-B', '-m', 'autotqft.realization.study_handoff', 'feedback',
        '--comparison-run', join(root, 'comparison'), '--output', join(root, 'feedback-input')],
      { env: { ...process.env, PYTHONPATH: join(ROOT, '../../prototype') }, encoding: 'utf8' })
      expect(feedbackInput.status, feedbackInput.stderr).toBe(0)
      const feedback = invoke('lattice-proposal', '--lattice-task', join(root, 'feedback-input'), join(root, 'feedback'), ['Read and respond to the bound previous proposal.'])
      expect(feedback.status, feedback.stderr.slice(-3000)).toBe(0)
      expect(feedback.stderr).toContain('exiting accounted host after shutdown grace')
      const result = JSON.parse(readFileSync(join(root, 'feedback/worker/ledger.json'), 'utf8')).lattice_proposal
      expect(result.revisions).toEqual([])
      const decision = JSON.parse(readFileSync(join(root, 'feedback/lattice', result.decision.resource), 'utf8'))
      expect(decision.action).toBe('study')
      expect(decision.candidate.resource).toBe('inputs/proposal-record.json')
      expect(decision.sources.map((r: { resource: string }) => r.resource)).toEqual(['inputs/blind-analysis.json', 'inputs/comparison.json'])
      expect(readFileSync(join(root, 'numerical/numerical/analysis.json'))).toEqual(blind)
      expect(body.dsh.worker.exit_state).toBe('disposed')
      const continuation = spawnSync(required('AUTOTQFT_PYTHON'), ['-B', '-c', `
from pathlib import Path
from unittest.mock import patch
import json, sys
from autotqft.realization.study_handoff_test import CATEGORY
from autotqft.realization.study_handoff import prepare_followup_task
from autotqft.realization.lattice_task import json_text
r=Path(sys.argv[1])
category=({'source_scope':'selected_category_validation','fixture':'category transport only'}, r/'category/validations/0001')
with patch('autotqft.realization.study_handoff.export_category_input', return_value=CATEGORY), patch('autotqft.realization.category_handoff.select_category', return_value=category):
    route=prepare_followup_task(r/'next-input',category_run=r/'category',validation=1,
        proposal_run=r/'proposal',revision='r0001',numerical_run=r/'numerical',
        comparison_run=r/'comparison',feedback_run=r/'feedback',checks=[r/'check.json'],
        policy={'max_dimension':16,'max_cells':4,'max_runs':1,'quality_tolerance':1e-9})
(r/'route.json').write_text(json_text(route))
`, root], { env: { ...process.env, PYTHONPATH: join(ROOT, '../../prototype') }, encoding: 'utf8' })
      expect(continuation.status, continuation.stderr).toBe(0)
      const next = spawnSync(process.execPath, [LAUNCH, '--program', 'numerical-study',
        '--numerical-task', join(root, 'next-input'), '--run-root', join(root, 'next'),
        '--route', 'autotqft-mock', '--model', 'mock', '--effort', '', '--dsh-patch', join(FIXTURES, 'mock-numerical.patch.yml'),
        '--keep-home', '--no-tmux-check'], { env: { ...process.env }, encoding: 'utf8', timeout: SMOKE_TIMEOUT_MS - 10_000 })
      expect(next.status, next.stderr.slice(-3000)).toBe(0)
      const nextBody = JSON.parse(readFileSync(join(root, 'next/autotqft-dsh-run.json'), 'utf8')).body
      expect(nextBody.terminal.state).toBe('completed')
      expect(nextBody.numerical_study.runs[0].status).toBe('computed')
      expect(JSON.parse(readFileSync(join(root, 'next/numerical/runs/p0001/record.json'), 'utf8')).dimension).toBe(16)
      expect(nextBody.numerical_study.input_bindings['history.json']).toBeDefined()
      expect(nextBody.numerical_study.input_bindings['research.json']).toBeUndefined()
      const nextLog = readFileSync(join(root, 'next/session/session.jsonl'), 'utf8')
      expect(nextLog).toContain('history/s0001/analysis.json')
      expect(nextLog).toContain('unavailable')
      expect(nextLog).not.toContain('RESTRICTED_TARGET_CHECK_CANARY')
      expect(nextLog).not.toContain('Fixture density Hamiltonian')
      expect(nextLog).toContain('Unknown or non-text resource')
      const completed = spawnSync(required('AUTOTQFT_PYTHON'), ['-B', '-m', 'autotqft.realization.study_handoff',
        'followup-complete', '--preparation', join(root, 'route.json'), '--numerical-run', join(root, 'next')],
      { env: { ...process.env, PYTHONPATH: join(ROOT, '../../prototype') }, encoding: 'utf8' })
      expect(completed.status, completed.stderr).toBe(0)
      expect(JSON.parse(completed.stdout).status).toBe('followup_study_frozen')
      expect(readFileSync(join(root, 'numerical/numerical/analysis.json'))).toEqual(blind)
      const loop = spawnSync(required('AUTOTQFT_PYTHON'), ['-B', '-c', `
from pathlib import Path
from unittest.mock import patch
import subprocess, sys
from autotqft.realization.study_handoff_test import CATEGORY
from autotqft.realization.research_loop import run_loop
from autotqft.realization.lattice_task import json_text
r, launcher, fixtures = map(Path, sys.argv[1:])
def launch(program, task, run):
    flag={'numerical-study':'--numerical-task','target-comparison':'--comparison-task','lattice-proposal':'--lattice-task','proposal-check':'--check-task'}[program]
    overlay='mock-numerical.patch.yml' if program=='numerical-study' else 'mock-check-producer.patch.yml' if program=='proposal-check' else 'mock-comparison.patch.yml'
    command=['node',str(launcher),'--program',program,flag,str(task),'--run-root',str(run),
        '--route','autotqft-mock','--model','mock','--effort','','--dsh-patch',str(fixtures/overlay),
        '--keep-home','--no-tmux-check']
    if program=='lattice-proposal': command.append('Read and respond to previous.')
    with (run.parent/(program+'.log')).open('wb') as log:
        return subprocess.run(command,stdout=log,stderr=subprocess.STDOUT).returncode
category=({'source_scope':'selected_category_validation','fixture':'category transport only'}, r/'category/validations/0001')
with patch('autotqft.realization.study_handoff.export_category_input',return_value=CATEGORY), patch('autotqft.realization.category_handoff.select_category',return_value=category):
    result=run_loop(r/'loop', sources=dict(category_run=r/'category',validation=1,
        proposal_run=r/'proposal',revision='r0001',numerical_run=r/'numerical',
        comparison_run=r/'comparison',feedback_run=r/'feedback',checks=[r/'check.json']),
        policy={'max_dimension':16,'max_cells':4,'max_runs':1,'quality_tolerance':1e-9},
        max_rounds=1,launch=launch)
    result['initial_control']=run_loop(r/'initial-loop',sources=dict(category_run=r/'category',validation=1,
        proposal_run=r/'proposal',revision='r0001',checks=[]),
        policy={'max_dimension':16,'max_cells':4,'max_runs':1,'quality_tolerance':1e-9},
        max_rounds=0,initial=True,max_check_rounds=1,launch=launch)
print(json_text(result))
`, root, LAUNCH, FIXTURES], { env: { ...process.env, PYTHONPATH: join(ROOT, '../../prototype') }, encoding: 'utf8', timeout: SMOKE_TIMEOUT_MS - 10_000 })
      expect(loop.status, loop.stderr).toBe(0)
      const loopResult = JSON.parse(loop.stdout)
      expect(loopResult.status, loop.stdout).toBe('round_limit_reached')
      expect(loopResult.additional_rounds_completed).toBe(1)
      expect(loopResult.candidate_summary.summary.assessment.data_adequacy).toBe('INSUFFICIENT_DATA')
      expect(loopResult.initial_control.status).toBe('round_limit_reached')
      expect(loopResult.initial_control.initial_study_completed).toBe(true)
      expect(loopResult.initial_control.additional_rounds_completed).toBe(0)
      const generatedCheck = JSON.parse(readFileSync(join(root, 'initial-loop/lattice-0000/check-0001/check-run/checks/report.json'), 'utf8'))
      expect(generatedCheck.qualification).toBe('required_separately')
      expect(generatedCheck.checks[0].status).toBe('not_checked')
      const checkedDirectory = join(root, 'initial-loop/lattice-0000/check-0001')
      const evidence = JSON.parse(readFileSync(join(checkedDirectory, 'feedback-input/check-evidence.json'), 'utf8'))
      for (const [original, ref] of Object.entries(evidence.resources) as Array<[string, { resource: string }]>) {
        expect(readFileSync(join(checkedDirectory, 'feedback-run/lattice', ref.resource)))
          .toEqual(readFileSync(join(checkedDirectory, 'check-run/checks', original)))
      }
      const firstStudy = JSON.parse(readFileSync(join(root, 'initial-loop/step-0000/numerical-run/autotqft-dsh-run.json'), 'utf8')).body
      expect(firstStudy.terminal.state).toBe('completed')
      expect(firstStudy.numerical_study.input_bindings['history.json']).toBeUndefined()
      expect(firstStudy.numerical_study.input_bindings['research.json']).toBeUndefined()
      const firstLog = readFileSync(join(root, 'initial-loop/step-0000/numerical-run/session/session.jsonl'), 'utf8')
      expect(firstLog).not.toContain('RESTRICTED_TARGET_CHECK_CANARY')
      expect(firstLog).not.toContain('INSUFFICIENT_DATA')
      const loopNumerical = readFileSync(join(root, 'loop/step-0001/numerical-run/session/session.jsonl'), 'utf8')
      expect(loopNumerical).not.toContain('RESTRICTED_TARGET_CHECK_CANARY')
      expect(loopNumerical).not.toContain('INSUFFICIENT_DATA')
      expect(readFileSync(join(root, 'numerical/numerical/analysis.json'))).toEqual(blind)
    } finally { rmSync(root, { recursive: true, force: true }) }
  }, SMOKE_TIMEOUT_MS)

  it.each(['none', 'before_submission', 'after_computation'])('isolates numerical inputs, executes and freezes independently selected results (%s)', (boundary) => {
    const root = mkdtempSync(join(tmpdir(), 'autotqft-numerical-composition-'))
    const task = join(root, 'input')
    const runRoot = join(root, 'run')
    const canary = 'PRIVATE_TARGET_CONTENT_MUST_NOT_REACH_NUMERICS'
    const globalSkills = join(root, 'external-agents/skills/private-target-context')
    mkdirSync(globalSkills, { recursive: true })
    writeFileSync(join(globalSkills, 'SKILL.md'), `---\nname: private-target-context\ndescription: ${canary}\n---\n${canary}\n`)
    // Make the ancestor discoverable by the base host's project walk. The
    // scientific bundle must disable that ambient instruction/skill ingress.
    mkdirSync(join(root, '.git'))
    writeFileSync(join(root, 'AGENTS.md'), canary)
    writeFileSync(join(root, 'private-target.json'), JSON.stringify({ target: canary }))
    const source = JSON.parse(readFileSync(join(ROOT, '../../harness/contracts/examples/lattice-v2/binary-cell.json'), 'utf8'))
    source.id = canary
    source.source_map = { private_note: canary }
    writeFileSync(join(root, 'source.json'), JSON.stringify(source))
    try {
      const prepared = spawnSync(required('AUTOTQFT_PYTHON'), ['-B', '-m', 'autotqft.realization.numerical_program', '--model', join(root, 'source.json'), '--output', task, '--max-dimension', '16', '--max-cells', '4', '--max-runs', '2', '--quality-tolerance', '1e-9'], {
        env: { ...process.env, PYTHONPATH: join(ROOT, '../../prototype') }, encoding: 'utf8',
      })
      expect(prepared.status, prepared.stderr).toBe(0)
      const result = spawnSync(process.execPath, [LAUNCH, '--program', 'numerical-study', '--numerical-task', task, '--route', 'autotqft-mock', '--model', 'mock', '--effort', '', '--run-root', runRoot, '--dsh-patch', join(FIXTURES, 'mock-numerical.patch.yml'), '--keep-home', '--no-tmux-check'], {
        env: { ...process.env, AUTOTQFT_MOCK_RECOVERY_BOUNDARY: boundary, DSH_AGENTS_HOME: join(root, 'external-agents'), DSH_BUNDLED_SKILL_DIR: join(root, 'external-agents/skills'), AUTOTQFT_RETAINED_ROOTS: join(root, 'private-target.json'), AUTOTQFT_LATTICE_TASK: root }, encoding: 'utf8', timeout: SMOKE_TIMEOUT_MS - 10_000,
      })
      expect(result.status, result.stderr.slice(-2500)).toBe(0)
      const body = JSON.parse(readFileSync(join(runRoot, 'autotqft-dsh-run.json'), 'utf8')).body
      expect(body.terminal.state).toBe('completed')
      expect(body.run_kind).toBe('numerical')
      expect(body.firewall.program_class).toBe('prepared_context')
      expect(body.candidates).toEqual([])
      expect(body.validation_requests).toEqual([])
      expect(body.budget).toMatchObject({ slots: 0, proposal_slots_used: 0, max_validation_requests: 0 })
      expect(body.numerical_study.runs.map((r: { status: string }) => r.status)).toEqual(['computed'])
      expect(body.numerical_study.analysis.resource).toBe('analysis.json')
      expect(body.session.policy_denials).toBeGreaterThanOrEqual(3)
      expect(readdirSync(join(runRoot, 'dsh-home/skills'))).toEqual(['program-numerical-study'])
      expect(body.dsh.tool_roster.every((name: string) => !name.includes('lattice_proposal') && !name.includes('finite_symmetry'))).toBe(true)
      const log = readFileSync(join(runRoot, 'session/session.jsonl'), 'utf8')
      expect(log).not.toContain(canary)
      expect(log).not.toContain('RESTRICTED TARGET-AWARE')
      expect(log).toContain('Unknown or non-text resource')
      expect(log).toContain('Analysis is frozen')
      expect(log).not.toContain('A model request after numerical analysis froze is unnecessary')
      expect(JSON.parse(readFileSync(join(runRoot, 'autotqft-dsh-run.json'), 'utf8')).body.session.turn_end_kind).toBe('completed')
      expect(log).toContain('unknown or no longer available')
      expect(log).toContain('invalid skill name')
      expect(log).toContain('passed_finite_matrix_checks')
      if (boundary !== 'none') expect(log).toContain('previous inference turn failed')
      expect(existsSync(join(runRoot, 'numerical/runs/p0001/arrays.npz'))).toBe(true)
      expect(spawnSync('pgrep', ['-f', `autotqft.dshworker --run-root ${runRoot}`], { encoding: 'utf8' }).stdout.trim()).toBe('')
      // Qualify the detector: deliberately restoring native ambient loaders
      // must expose this synthetic marker. This is an unsafe test overlay,
      // not a supported blind deployment, and uses no real private content.
      const unsafePatch = join(root, 'ambient-control.patch.yml')
      writeFileSync(unsafePatch, `- insert:\n    - id: autotqft-mock-numerical\n      name: ${JSON.stringify(join(FIXTURES, 'mock-numerical.js'))}\n- id: agent-default-model\n  config: {provider: autotqft-mock, model: mock}\n- id: agent-instructions\n  disabled: false\n- id: skill-filesystem\n  config: {includeDefaultRoots: true, watch: false}\n`)
      const unsafeRoot = join(root, 'ambient-control')
      const control = spawnSync(process.execPath, [LAUNCH, '--program', 'numerical-study', '--numerical-task', task, '--route', 'autotqft-mock', '--model', 'mock', '--effort', '', '--run-root', unsafeRoot, '--dsh-patch', unsafePatch, '--keep-home', '--no-tmux-check'], {
        env: { ...process.env, DSH_AGENTS_HOME: join(root, 'external-agents'), DSH_BUNDLED_SKILL_DIR: join(root, 'external-agents/skills') }, encoding: 'utf8', timeout: SMOKE_TIMEOUT_MS - 10_000,
      })
      expect(control.status, control.stderr.slice(-1500)).toBe(0)
      expect(readFileSync(join(unsafeRoot, 'session/session.jsonl'), 'utf8')).toContain(canary)
      expect(spawnSync('pgrep', ['-f', `autotqft.dshworker --run-root ${unsafeRoot}`], { encoding: 'utf8' }).stdout.trim()).toBe('')
    } finally { rmSync(root, { recursive: true, force: true }) }
  }, SMOKE_TIMEOUT_MS)

  it('refuses an expired local Codex grant before inference without copying credentials or invoking refresh', () => {
    const root = mkdtempSync(join(tmpdir(), 'autotqft-codex-composition-'))
    const authHome = join(root, 'credentials')
    const runRoot = join(root, 'run')
    mkdirSync(authHome)
    const access = ['fixture', Buffer.from(JSON.stringify({ exp: 1, 'https://api.openai.com/auth': { chatgpt_account_id: 'fixture-account' } })).toString('base64url'), 'unsigned'].join('.')
    const refresh = 'fixture-refresh-never-export'
    const raw = JSON.stringify({ auth_mode: 'chatgpt', tokens: { access_token: access, refresh_token: refresh } })
    writeFileSync(join(authHome, 'auth.json'), raw)
    try {
      const result = spawnSync(process.execPath, [LAUNCH, '--program', 'finite-symmetry', '--route', 'openai-codex', '--model', 'gpt-5.3-codex', '--run-root', runRoot, '--no-tmux-check', '--keep-home', '--slots', '1', 'Local authentication failure test.'], {
        env: { ...process.env, AUTOTQFT_CODEX_HOME: authHome }, encoding: 'utf8', timeout: SMOKE_TIMEOUT_MS - 10_000,
      })
      expect(result.status, result.stderr.slice(-2500)).toBe(1)
      const manifest = JSON.parse(readFileSync(join(runRoot, 'autotqft-dsh-run.json'), 'utf8'))
      expect(manifest.body.terminal.state).not.toBe('completed')
      expect(manifest.body.candidates).toEqual([])
      expect(manifest.body.validation_requests).toEqual([])
      const collected: string[] = [result.stdout, result.stderr]
      function inspect(dir: string): void {
        for (const entry of readdirSync(dir, { withFileTypes: true })) {
          if (entry.name === 'node_modules' || entry.isSymbolicLink()) continue
          const path = join(dir, entry.name)
          if (entry.isDirectory()) inspect(path)
          else if (entry.isFile()) {
            expect(entry.name).not.toBe('auth.json')
            collected.push(readFileSync(path, 'utf8'))
          }
        }
      }
      inspect(runRoot)
      const retained = collected.join('\n')
      const endings = readFileSync(join(runRoot, 'session/session.jsonl'), 'utf8').trim().split('\n').map(line => JSON.parse(line)).filter(e => e.type === 'turn/end')
      expect(retained.includes('access token needs renewal'), JSON.stringify(endings)).toBe(true)
      for (const sensitive of [access, refresh, authHome]) expect(retained).not.toContain(sensitive)
      expect(readFileSync(join(authHome, 'auth.json'), 'utf8')).toBe(raw)
      expect(spawnSync('pgrep', ['-f', `autotqft.dshworker --run-root ${runRoot}`], { encoding: 'utf8' }).stdout.trim()).toBe('')
    } finally { rmSync(root, { recursive: true, force: true }) }
  }, SMOKE_TIMEOUT_MS)

  it('uses the default model and effort in actual requests without choosing a weaker fallback', () => {
    const run = launch('model-defaults', 'mock-llm.patch.yml', [], undefined, true)
    try {
      expect(run.status, run.stderr.slice(-2000)).toBe(0)
      expect(run.manifest?.body.dsh).toMatchObject({ model: 'gpt-6-astra', reasoning_effort: 'max' })
      const headers = readFileSync(join(run.runRoot, 'session/session.jsonl'), 'utf8').trim().split('\n')
        .map(line => JSON.parse(line)).filter(e => e.type === 'request/header')
      expect(headers.length).toBeGreaterThan(0)
      for (const event of headers) expect(event.data.header.config).toMatchObject({ model: 'gpt-6-astra', reasoningEffort: 'max' })
    } finally { cleanup(run.runRoot) }
    const refused = launch('unsupported-effort', 'mock-llm.patch.yml', ['--effort', 'unsupported-level'], undefined, true)
    try {
      expect(refused.manifest?.body.terminal.state).toBe('failed')
      expect(refused.manifest?.body.dsh).toMatchObject({ model: 'gpt-6-astra', reasoning_effort: 'unsupported-level' })
      expect(refused.manifest?.body.candidates).toEqual([])
      expect(readFileSync(join(refused.runRoot, 'session/session.jsonl'), 'utf8')).toContain('UNSUPPORTED_REASONING_EFFORT')
      expect(refused.workerAlive).toBe('')
    } finally { cleanup(refused.runRoot) }
  }, SMOKE_TIMEOUT_MS)

  it('loads the selected bundle despite an ambient module path from another checkout', () => {
    const modules = mkdtempSync(join(tmpdir(), 'autotqft-shadow-modules-'))
    const shadow = join(modules, '@autotqft/dsh-bundle')
    mkdirSync(shadow, { recursive: true })
    writeFileSync(join(shadow, 'package.json'), JSON.stringify({ name: '@autotqft/dsh-bundle', dsh: { bundle: { patch: 'cordis.patch.yml' } } }))
    // Selecting this shadow bundle must fail before inference.
    writeFileSync(join(shadow, 'cordis.patch.yml'), 'invalid: bundle patch must be a list\n')
    try {
      const run = launch('module-isolation', 'mock-llm.patch.yml', [], undefined, true, { NODE_PATH: modules })
      try {
        expect(run.status, run.stderr.slice(-2000)).toBe(0)
        expect(run.manifest?.body.terminal.state).toBe('completed')
        expect(run.workerAlive).toBe('')
      } finally { cleanup(run.runRoot) }
    } finally { rmSync(modules, { recursive: true, force: true }) }
  }, SMOKE_TIMEOUT_MS)

  it.each(['configured', 'PATH'])('runs one accounted turn to a conforming manifest and disposes the worker (%s interpreter)', mode => {
    const python = required('AUTOTQFT_PYTHON')
    const run = launch('ok-'+mode, 'mock-llm.patch.yml', [], undefined, false, mode === 'PATH'
      ? { AUTOTQFT_PYTHON: basename(python), PATH: dirname(python)+':'+(process.env.PATH ?? '/usr/bin:/bin') } : {})
    try {
      expect(run.status, run.stderr.slice(-2000)).toBe(0)
      expect(run.workerAlive).toBe('')
      const body = run.manifest?.body
      expect(body).toBeDefined()
      const checkout = resolve(ROOT, '../..')
      const branch = spawnSync('git', ['rev-parse', '--abbrev-ref', 'HEAD'], { cwd: checkout, encoding: 'utf8' })
      const expectedKind = branch.status !== 0 ? null : branch.stdout.trim() === 'HEAD' ? 'detached-worktree'
        : branch.stdout.trim() === 'main' ? 'main-worktree' : 'branch-worktree'
      expect(body!.source.checkout_kind).toBe(expectedKind)
      expect(body!.source.snapshot_root).toBeNull()
      expect(body!.terminal.state).toBe('completed')
      expect(body!.session.canary_denied).toBe(true)
      expect(body!.session.policy_denials).toBeGreaterThanOrEqual(2)
      expect(body!.budget).toMatchObject({ slots: 2, max_validation_requests: 2, proposal_slots_used: 2 })
      expect(body!.candidates.map((c: { outcome: string }) => c.outcome)).toEqual(['proposed', 'proposed'])
      expect(body!.candidates[0].ruleset).toBe('dsh-tools-on-v4-bicharacter-selection@v1')
      expect(body!.dsh.registered_tools).toContain('autotqft_finite_symmetry_propose')
      expect(body!.dsh.bundles.map((b: { name: string }) => b.name)).toEqual(['@deepseek-ai/dsh-base', '@autotqft/dsh-bundle', 'profile-patch:autotqft-run'])
      expect(body!.session.task_sha256).toBe(createHash('sha256').update(CATEGORY_TASK).digest('hex'))
      const log = readFileSync(join(run.runRoot, 'session', 'session.jsonl'), 'utf8')
      expect(log).toContain('canary: policy active')
      expect(existsSync(join(run.runRoot, 'session', 'contract-violations.json'))).toBe(false)
    } finally {
      cleanup(run.runRoot)
    }
  }, SMOKE_TIMEOUT_MS)

  it('preserves the session and checkpoint when an admitted Worker operation loses its process', () => {
    const setup = mkdtempSync(join(tmpdir(), 'autotqft-worker-exit-'))
    const interpreter = join(setup, 'python')
    writeFileSync(interpreter, `#!${required('AUTOTQFT_PYTHON')}
import os, sys
if 'autotqft.dshworker' in sys.argv and '--persistent' in sys.argv:
    from autotqft import dshworker
    original = dshworker.Worker.dispatch
    def dispatch(self, method, params):
        if method.endswith('.propose'):
            os._exit(27)
        return original(self, method, params)
    dshworker.Worker.dispatch = dispatch
    sys.exit(dshworker.main())
os.execv(sys.executable, [sys.executable, *sys.argv[1:]])
`, { mode: 0o755 })
    let run: ReturnType<typeof launch> | undefined
    try {
      run = launch('worker-exit', 'mock-llm.patch.yml', [], undefined, false, { AUTOTQFT_PYTHON: interpreter })
      expect(run.status, run.stderr).toBe(1)
      expect(run.workerAlive).toBe('')
      expect(run.manifest!.body.terminal.state).toBe('failed')
      expect(run.manifest!.body.dsh.worker.exit_state).toBe('crashed')
      expect(run.manifest!.body.candidates).toEqual([])
      expect(existsSync(join(run.runRoot, 'session/session.jsonl'))).toBe(true)
      expect(existsSync(join(run.runRoot, 'worker/active.json'))).toBe(true)
      expect(JSON.parse(readFileSync(join(run.runRoot, 'worker/ledger.json'), 'utf8')).validations).toEqual([])
    } finally {
      if (run !== undefined) cleanup(run.runRoot)
      rmSync(setup, { recursive: true, force: true })
    }
  }, SMOKE_TIMEOUT_MS)

  it.each(['initial', 'followup'])('observes a pending numerical tool before supervision (%s turn)', boundary => {
    const root = mkdtempSync(join(tmpdir(), 'autotqft-supervision-boundary-'))
    const interpreter = join(root, 'python')
    writeFileSync(interpreter, `#!${required('AUTOTQFT_PYTHON')}
import os, sys, time
if 'autotqft.dshworker' in sys.argv and '--persistent' in sys.argv:
    from autotqft import dshworker
    original = dshworker.Worker.dispatch
    def dispatch(self, method, params):
        if method == 'numerical-study.pause': time.sleep(2)
        return original(self, method, params)
    dshworker.Worker.dispatch = dispatch
    sys.exit(dshworker.main())
os.execv(sys.executable, [sys.executable, *sys.argv[1:]])
`, { mode: 0o755 })
    const prepare = spawnSync(required('AUTOTQFT_PYTHON'), ['-B', '-c', `
from pathlib import Path
import sys
from autotqft.realization.observables_test import two_spins
from autotqft.realization.numerical_program import prepare_task, encoded
r=Path(sys.argv[1]); (r/'model.json').write_bytes(encoded(two_spins()))
prepare_task(r/'model.json',r/'task',dict(max_dimension=16,max_cells=2,max_runs=1,quality_tolerance=1e-9))
`, root], { env: { ...process.env, PYTHONPATH: join(ROOT, '../../prototype') }, encoding: 'utf8' })
    const patch = join(root, 'pending.yml')
    writeFileSync(patch, readFileSync(join(FIXTURES, 'mock-numerical.patch.yml'), 'utf8')
      .replace('./mock-numerical.js', JSON.stringify(join(FIXTURES, 'mock-numerical.js')))
      + SHORT_OBSERVATION_PATCH)
    const runRoot = join(root, 'run')
    try {
      expect(prepare.status, prepare.stderr).toBe(0)
      const result = spawnSync(process.execPath, [LAUNCH, '--program', 'numerical-study',
        '--numerical-task', join(root, 'task'), '--run-root', runRoot, '--route', 'autotqft-mock',
        '--model', 'mock', '--effort', '', '--dsh-patch', patch, '--keep-home', '--no-tmux-check'],
      { env: { ...process.env, AUTOTQFT_PYTHON: interpreter, AUTOTQFT_MOCK_PENDING_PAUSE: boundary }, encoding: 'utf8', timeout: 90_000 })
      expect(result.status, result.stderr).toBe(0)
      const body = JSON.parse(readFileSync(join(runRoot, 'autotqft-dsh-run.json'), 'utf8')).body
      expect(body.terminal.state).toBe('completed')
      expect(body.dsh.worker.exit_state).toBe('disposed')
      expect(JSON.parse(readFileSync(join(runRoot, 'worker/owner.json'), 'utf8')).state).toBe('closed')
      const session = readFileSync(join(runRoot, 'session/session.jsonl'), 'utf8')
      expect(session).toContain('worker_operation')
      if (boundary === 'followup') expect(session).toContain('Numerical research review is due')
      const ledger = JSON.parse(readFileSync(join(runRoot, 'worker/ledger.json'), 'utf8'))
      expect(ledger.numerical_study.research_pause.reason).toContain('turn/supervision')
      expect(ledger.errors).toEqual([])
      expect(ledger.numerical_study.runs).toEqual([])
    } finally { cleanup(root) }
  }, SMOKE_TIMEOUT_MS)

  it.each(['observation-outage', 'idle-loss', 'cleanup-failure', 'delayed-exit', 'delayed-failed-exit'])('finalizes only a quiescent, truthfully classified Worker (%s)', mode => {
    const root = mkdtempSync(join(tmpdir(), 'autotqft-finalization-'))
    const interpreter = join(root, 'python')
    writeFileSync(interpreter, `#!${required('AUTOTQFT_PYTHON')}
import os, sys, time, signal
from pathlib import Path
mode = ${JSON.stringify(mode)}
if 'autotqft.dshworker' in sys.argv and '--persistent' in sys.argv:
    from autotqft import dshworker
    dispatch = dshworker.Worker.dispatch
    close = dshworker.Worker.close
    def controlled_dispatch(self, method, params):
        if mode == 'observation-outage' and method.endswith('.propose'):
            (self.run_root/'outage-until').write_text(str(time.time()+2))
            time.sleep(1.3)
        return dispatch(self, method, params)
    def controlled_close(self):
        close(self)
        if mode in {'cleanup-failure', 'delayed-failed-exit'}: raise RuntimeError('controlled cleanup failure')
    dshworker.Worker.dispatch = controlled_dispatch
    dshworker.Worker.close = controlled_close
    try:
        sys.exit(dshworker.main())
    finally:
        if mode in {'delayed-exit', 'delayed-failed-exit'}:
            time.sleep(.5)
if 'autotqft.worker_transport' in sys.argv:
    from autotqft import worker_transport as t
    control = t.control
    def controlled(root, request):
        outage = Path(root)/'outage-until'
        if mode == 'observation-outage' and request['action']=='status' and outage.exists() and time.time()<float(outage.read_text()):
            raise RuntimeError('controlled observation failure')
        if mode == 'idle-loss' and request['action']=='submit' and request['method']=='ledger':
            owner = t.read(Path(root)/'worker/owner.json')
            p = t.process(owner)
            if p is not None:
                p.kill()
                for _ in range(100):
                    if t.process(owner) is None: break
                    time.sleep(.01)
        return control(root, request)
    t.control = controlled
    sys.argv = [t.__file__, sys.argv[-1]]
    t.main()
    sys.exit(0)
os.execv(sys.executable, [sys.executable, *sys.argv[1:]])
`, { mode: 0o755 })
    const patch = join(root, 'bounded.yml')
    writeFileSync(patch, readFileSync(join(FIXTURES, 'mock-llm.patch.yml'), 'utf8')
      .replace('./mock-llm.js', JSON.stringify(join(FIXTURES, 'mock-llm.js')))
      + SHORT_OBSERVATION_PATCH)
    let result: ReturnType<typeof launch> | undefined
    try {
      result = launch('finalization-'+mode, patch, [], undefined, false, { AUTOTQFT_PYTHON: interpreter })
      const orderly = mode === 'observation-outage' || mode === 'delayed-exit'
      expect(result.status, result.stderr).toBe(orderly ? 0 : 1)
      expect(result.manifest!.body.terminal.state).toBe(orderly ? 'completed' : 'failed')
      expect(result.manifest!.body.dsh.worker.exit_state).toBe(orderly ? 'disposed' : 'crashed')
      expect(result.workerAlive).toBe('')
      expect(result.manifest!.body.candidates.length).toBeGreaterThan(0)
      const ledger = JSON.parse(readFileSync(join(result.runRoot, 'worker/ledger.json'), 'utf8'))
      expect(ledger.errors).toEqual([])
      expect(result.manifest!.body.budget.proposal_slots_used).toBe(ledger.candidates.length)
      expect(readFileSync(join(result.runRoot, 'session/session.jsonl'), 'utf8').length).toBeGreaterThan(0)
    } finally {
      if (result !== undefined) cleanup(result.runRoot)
      rmSync(root, { recursive: true, force: true })
    }
  }, SMOKE_TIMEOUT_MS)

  it('runs selected small category work while heavier construction tools are available', () => {
    const run = launch('free-exploration', 'mock-llm.patch.yml', [], undefined, false, {
      AUTOTQFT_PROGRAM: 'free-exploration', AUTOTQFT_MOCK_VALIDATE: '1',
    })
    try {
      expect(run.status, run.stderr.slice(-2000)).toBe(0)
      expect(run.workerAlive).toBe('')
      expect(run.manifest?.body.terminal.state).toBe('completed')
      expect(run.manifest?.body.program).toMatchObject({ name: 'free-exploration', heavy: true })
      expect(run.manifest?.body.source.checkout_kind).not.toBe('frozen-snapshot')
      expect(run.manifest?.body.source.snapshot_root).toBeNull()
      expect(run.manifest?.body.dsh.registered_tools).toContain('autotqft_gauging_validate')
      expect(run.manifest?.body.dsh.registered_tools).toContain('autotqft_method_development_run_method')
      expect(run.manifest?.body.candidates.map((c: { outcome: string }) => c.outcome))
        .toEqual(['verifier_positive', 'proposed'])
      expect(run.manifest?.body.validation_requests[0].complete_verification_root).toBe('verification/0001')
      expect(existsSync(join(run.runRoot, 'verification', '0001', 'CATEGORY.json'))).toBe(true)
      expect(existsSync(join(run.runRoot, 'verification', '0001', 'RECEIPT.json'))).toBe(false)
      expect(existsSync(join(run.runRoot, 'validations', '0001', 'RESULT.json'))).toBe(false)
      expect(run.manifest?.body.session.canary_denied).toBe(true)
      const worker = JSON.parse(readFileSync(join(run.runRoot, 'worker/ledger.json'), 'utf8'))
      expect(worker.validations).toHaveLength(1)
      expect(worker.candidates.map((row: { program: string }) => row.program)).toEqual(['finite-symmetry', 'finite-symmetry'])
    } finally { cleanup(run.runRoot) }
  }, SMOKE_TIMEOUT_MS)

  it('identifies an explicitly selected complete proof without another validation', () => {
    const run = launch('explicit-identity', 'mock-llm.patch.yml', [], undefined, false, {
      AUTOTQFT_MOCK_VALIDATE: '1', AUTOTQFT_MOCK_IDENTIFY: '1',
    })
    try {
      expect(run.status, run.stderr.slice(-2000)).toBe(0)
      expect(run.workerAlive).toBe('')
      expect(run.manifest?.body.terminal.state).toBe('completed')
      expect(run.manifest?.body.dsh.registered_tools).toContain('autotqft_finite_symmetry_identify')
      const worker = JSON.parse(readFileSync(join(run.runRoot, 'worker/ledger.json'), 'utf8'))
      expect(worker.validations).toHaveLength(1)
      expect(worker.validations[0]).toMatchObject({
        outcome: 'verifier_positive_identity_terminal', verification_proved: true,
        identification: { status: 'computed' }, retained_root: 'verification/0001',
      })
      expect(readdirSync(join(run.runRoot, 'verification'))).toEqual(['0001'])
      expect(readdirSync(join(run.runRoot, 'identities'))).toEqual(['0001.json'])
      const budget = JSON.parse(readFileSync(join(run.runRoot, 'policy/budget.json'), 'utf8'))
      expect(budget.validation_requests).toBe(2)
      expect(run.manifest?.body.validation_requests).toHaveLength(1)
      expect(run.manifest?.body.validation_requests[0].cpu_seconds)
        .toBe(worker.validations[0].cpu_seconds + worker.validations[0].verifier_cpu_seconds)
    } finally { cleanup(run.runRoot) }
  }, SMOKE_TIMEOUT_MS)

  it('still requires tmux unless a bounded local probe explicitly opts out', () => {
    const root = mkdtempSync(join(required('AUTOTQFT_WORK'), 'smoke-tmux-required-'))
    const runRoot = join(root, 'run')
    try {
      const run = spawnSync(process.execPath, [LAUNCH, '--program', 'free-exploration',
        '--run-root', runRoot, CATEGORY_TASK], {
        env: { ...process.env, TMUX: '' }, encoding: 'utf8', timeout: 10_000,
      })
      expect(run.status).toBe(2)
      expect(run.stderr).toContain('refusing to run outside a tmux session')
      expect(existsSync(runRoot)).toBe(false)
    } finally { cleanup(root) }
  })

  it('uses the named symmetry entry to retain a complete A1 result without a second constructor', () => {
    const run = launch('symmetry', 'mock-llm.patch.yml', [], undefined, false, {
      AUTOTQFT_PROGRAM: 'symmetry', AUTOTQFT_MOCK_VALIDATE: '1',
      AUTOTQFT_MOCK_PARAMETERS: JSON.stringify([{ level: 1 }, { level: 2 }]),
    })
    try {
      expect(run.status, run.stderr.slice(-2000)).toBe(0)
      expect(run.workerAlive).toBe('')
      expect(run.manifest?.body.terminal.state).toBe('completed')
      expect(run.manifest?.body.candidates.map((c: { outcome: string }) => c.outcome))
        .toEqual(['verifier_positive', 'proposed'])
      expect(run.manifest?.body.dsh.registered_tools).toContain('autotqft_symmetry_validate')
      expect(run.manifest?.body.dsh.registered_tools).not.toContain('autotqft_finite_symmetry_propose')
      expect(run.manifest?.body.validation_requests[0].complete_verification_root).toBe('verification/0001')
      expect(existsSync(join(run.runRoot, 'verification', '0001', 'CATEGORY.json'))).toBe(true)
      expect(existsSync(join(run.runRoot, 'verification', '0001', 'RECEIPT.json'))).toBe(false)
      expect(existsSync(join(run.runRoot, 'validations', '0001', 'RESULT.json'))).toBe(false)
      const requests = run.manifest!.body.validation_requests as { cpu_seconds: number }[]
      const total = requests.reduce((sum, row) => sum + row.cpu_seconds, 0)
      expect(total).toBeGreaterThan(0)
      expect(run.manifest?.body.terminal.validation_cpu_seconds).toBe(total)
    } finally { cleanup(run.runRoot) }
  }, SMOKE_TIMEOUT_MS)

  it('ends a deliberately drifted composition as profile_drift, never completed', () => {
    const run = launch('drift', 'drift.patch.yml')
    try {
      expect(run.status, run.stderr.slice(-2000)).toBe(1)
      expect(run.workerAlive).toBe('')
      expect(run.manifest?.body.terminal.state).toBe('profile_drift')
      expect(run.stderr).toMatch(/profile drift: registered tools \[.*"bash".*\] are outside the declared roster/)
    } finally {
      cleanup(run.runRoot)
    }
  }, SMOKE_TIMEOUT_MS)

  it.each(['proposal', 'response'])('continues lattice research after an interrupted %s through the real host', (kind) => {
    const root = mkdtempSync(join(tmpdir(), 'autotqft-lattice-recovery-'))
    const python = (source: string) => spawnSync(required('AUTOTQFT_PYTHON'), ['-B', '-c', source, root, kind],
      { env: { ...process.env, PYTHONPATH: join(ROOT, '../../prototype') }, encoding: 'utf8' })
    try {
      const prepared = python(`
from pathlib import Path
import sys
from autotqft.realization.lattice_task import freeze_task
from autotqft.realization import lattice_program
r=Path(sys.argv[1]); model=Path(lattice_program.__file__).parents[3]/'harness/contracts/examples/lattice-v2/binary-cell.json'
freeze_task(r/'task',role='lattice_proposer',files={
    'category.json':('category',b'{"fixture":"transport only, no category validity claim"}'),
    'brief.md':('brief',b'Scripted interruption and recovery control.'),
    'blind.json':('blind_feedback',b'{"fixture":"finite numerical feedback"}'),
    'aware.json':('target_aware_analysis',b'{"fixture":"separate target comparison"}'),
    'example-model.json':('reference',model.read_bytes())})
`)
      expect(prepared.status, prepared.stderr).toBe(0)
      const seed = spawnSync(process.execPath, [LAUNCH, '--program', 'lattice-proposal',
        '--lattice-task', join(root, 'task'), '--run-root', join(root, 'original'), '--route', 'autotqft-mock',
        '--model', 'mock', '--effort', '', '--dsh-patch', join(FIXTURES, 'mock-lattice.patch.yml'),
        '--keep-home', '--no-tmux-check', 'Exercise a scripted interrupted publication.'], {
        env: { ...process.env, AUTOTQFT_MOCK_LATTICE_CONTINUATION: 'seed' }, encoding: 'utf8', timeout: SMOKE_TIMEOUT_MS - 10_000,
      })
      expect(seed.status, seed.stderr).toBe(1)
      const first = JSON.parse(readFileSync(join(root, 'original/autotqft-dsh-run.json'), 'utf8')).body
      expect(first.terminal.state).toBe('failed')
      if (kind === 'proposal') {
        const rejected = join(root, 'rejected')
        const resource = 'lattice/revisions/r0001/proposal.json'
        const originalFile = fixtureFile(join(root, 'original', resource))
        const original = readFileSync(originalFile)
        const proposal = JSON.parse(original.toString())
        proposal.source.text = 'Changed explanation outside the original source.'
        proposal.assembly.notes = ['Changed claims outside the original record.']
        // Corrupt this fixture's actual product, not a second file beside its locator.
        writeFileSync(originalFile, JSON.stringify(proposal))
        const failure = spawnSync(process.execPath, [LAUNCH, '--program', 'lattice-proposal',
          '--resume-run', join(root, 'original'), '--run-root', rejected, '--route', 'autotqft-mock',
          '--model', 'mock', '--effort', '', '--dsh-patch', join(FIXTURES, 'mock-lattice.patch.yml'),
          '--no-tmux-check'], {
          env: { ...process.env, AUTOTQFT_MOCK_LATTICE_CONTINUATION: 'resume' }, encoding: 'utf8', timeout: SMOKE_TIMEOUT_MS - 10_000,
        })
        expect(failure.status).not.toBe(0)
        expect(readFileSync(join(rejected, 'worker.log'), 'utf8')).toMatch(/Changed research artifact: (revisions\/r0001\/)?proposal\.json/)
        expect(existsSync(join(rejected, 'lattice'))).toBe(false)
        writeFileSync(originalFile, original)
        expect(readFileSync(join(root, 'original', resource))).toEqual(original)
      }
      // Inject the unregistered files that a stopped publication can leave.
      // Python writer controls separately interrupt _store before registration.
      const interrupted = python(`
from pathlib import Path
import json,sys
from autotqft.lattice.materials_test import fixture_file
r=Path(sys.argv[1])/'original/lattice'
if sys.argv[2]=='proposal':
    target=r/'revisions/r0002'; target.mkdir()
    (target/'model.json').write_bytes(fixture_file(r/'revisions/r0001/model.json').read_bytes())
    (target/'record.json').write_text('{"uncommitted":true}')
else:
    target=r/'research/0002'; target.mkdir()
    (target/'record.json').write_text('{"uncommitted":true}')
`)
      expect(interrupted.status, interrupted.stderr).toBe(0)
      const original = readFileSync(join(root, 'original/worker/ledger.json'))
      const result = spawnSync(process.execPath, [LAUNCH, '--program', 'lattice-proposal',
        '--lattice-task', join(root, 'task'), '--resume-run', join(root, 'original'), '--run-root', join(root, 'resumed'),
        '--route', 'autotqft-mock', '--model', 'mock', '--effort', '', '--dsh-patch', join(FIXTURES, 'mock-lattice.patch.yml'),
        '--keep-home', '--no-tmux-check'], {
        env: { ...process.env, AUTOTQFT_MOCK_LATTICE_CONTINUATION: 'resume' }, encoding: 'utf8', timeout: SMOKE_TIMEOUT_MS - 10_000,
      })
      expect(result.status, result.stderr.slice(-2500)).toBe(0)
      expect(readFileSync(join(root, 'original/worker/ledger.json'))).toEqual(original)
      const manifest = JSON.parse(readFileSync(join(root, 'resumed/autotqft-dsh-run.json'), 'utf8')).body
      expect(manifest.terminal.state).toBe('completed')
      expect(manifest.session.session_id).toBe(first.session.session_id)
      const checked = python(`
from pathlib import Path
import sys
from autotqft.realization.study_handoff import reopen_lattice_run
r=Path(sys.argv[1]); view=reopen_lattice_run(r/'resumed')
assert len(view['revisions'])==2 and len(view['research'])==2
assert view['request_errors']==[]
assert view['decision']['revision']=='r0002'
`)
      expect(checked.status, checked.stderr).toBe(0)
    } finally { cleanup(root) }
  }, SMOKE_TIMEOUT_MS)

  it.each([false, true])('receives independent scientific files and both reports (fixed charge: %s)', (fixedNumber) => {
    const root = mkdtempSync(join(tmpdir(), 'autotqft-scientific-feedback-'))
    const prepared = spawnSync(required('AUTOTQFT_PYTHON'), ['-B', '-c', `
import json,sys
from pathlib import Path
from unittest.mock import patch
from autotqft.dshworker import Worker
from autotqft.realization.dense_reference import solve
from autotqft.realization import study_handoff as handoff
from autotqft.realization.lattice_task import freeze_task,json_text
from autotqft.lattice.numerical_input import prepare_numerical_input, prepare_numerical_study
root=Path(sys.argv[1]); repo=Path(sys.argv[2])
fixed=sys.argv[3]=='true'
category={'fixture':'category transport only; no positive proof'}
freeze_task(root/'input',role='lattice_proposer',files={
 'category.json':('category',json_text(category).encode()),'brief.md':('brief',b'Scientific feedback transport control.')})
model=json.loads((repo/'harness/contracts/examples/lattice-v2/binary-cell.json').read_text())
model['instance']['shape']=[1,1]
worker=Worker(root/'proposal','lattice-proposal',root/'input')
try:
 worker.dispatch('lattice-proposal.write',{'name':'model.json','text':json_text(model)})
 worker.dispatch('lattice-proposal.write',{'name':'source.md','text':'Finite density Hamiltonian; no phase claim.'})
 scope={}
 conditions={'charges':[{'sum':{'Q':'n'},'value':1}]}
 if fixed:
  worker.dispatch('lattice-proposal.write',{'name':'conditions.json','text':json_text(conditions)})
  scope={'physical_conditions':'conditions.json'}
 worker.dispatch('lattice-proposal.propose',{'model':'model.json','source':'source.md','assembly_notes':['Transport control.'],**scope})
 worker.checkpoint()
finally:
 worker.close()
evidence=root/'evidence'; evidence.mkdir()
physical=prepare_numerical_input(model)
(evidence/'model.json').write_text(json_text(physical))
(evidence/'question.md').write_text('Inspect the finite spectrum; no target data supplied.')
(evidence/'spectrum.json').write_text(json_text(solve(physical,max_dimension=16,tolerance=1e-9).summary()))
(evidence/'assessment.md').write_text('A complete four-dimensional spectrum, without a scaling or phase claim. Fixed-charge interpretation, when requested, needs the appropriate support selection.')
(evidence/'comparison.md').write_text('Finite spectral evidence alone does not identify the supplied target or exclude alternatives.')
conditions_file={}
if fixed:
 packet=prepare_numerical_study(model,conditions)
 (evidence/'conditions.json').write_text(json_text(packet['physical_conditions']))
 conditions_file={'physical_conditions':evidence/'conditions.json'}
with patch.object(handoff,'export_category_input',return_value=category), patch.object(handoff,'reopen_numerical',side_effect=AssertionError('No numerical study')):
 candidate=handoff.reopen_proposal(root/'proposal','r0001',root/'category')
 handoff.prepare_scientific_feedback(root/'feedback',candidate=candidate,
  model=evidence/'model.json',question=evidence/'question.md',assessment=evidence/'assessment.md',
  observations={'spectrum.json':evidence/'spectrum.json'},comparison=evidence/'comparison.md',**conditions_file)
`, root, resolve(ROOT, '../..'), String(fixedNumber)], {
      env: { ...process.env, PYTHONPATH: resolve(ROOT, '../../prototype') }, encoding: 'utf8', timeout: 30_000,
    })
    let run: ReturnType<typeof launch> | undefined
    try {
      expect(prepared.status, prepared.stderr).toBe(0)
      run = launch('scientific-feedback', 'mock-lattice.patch.yml', [], join(root, 'feedback'), false,
        { AUTOTQFT_MOCK_SCIENTIFIC_FEEDBACK: '1' })
      expect(run.status, run.stderr).toBe(0)
      expect(run.manifest!.body.terminal.state).toBe('completed')
      const ledger = JSON.parse(readFileSync(join(run.runRoot, 'worker/ledger.json'), 'utf8'))
      expect(ledger.errors).toEqual([])
      const guide = JSON.parse(readFileSync(join(run.runRoot, 'lattice/inputs/numerical-feedback.json'), 'utf8'))
      if (fixedNumber) {
        expect(readFileSync(join(run.runRoot, 'lattice', guide.physical_conditions.resource))).toEqual(readFileSync(join(root, 'evidence/conditions.json')))
      } else expect(guide.physical_conditions).toBeUndefined()
      const decision = JSON.parse(readFileSync(join(run.runRoot, 'lattice', ledger.lattice_proposal.decision.resource), 'utf8'))
      expect(decision.action).toBe('stop')
      expect(decision.stop_kind).toBe('complete_episode')
      expect(decision.sources.map((r: {resource: string}) => r.resource)).toEqual([guide.assessment.resource, guide.comparison.resource])
      expect(readFileSync(join(run.runRoot, 'lattice', guide.assessment.resource))).toEqual(readFileSync(join(root, 'evidence/assessment.md')))
      expect(readFileSync(join(run.runRoot, 'lattice', guide.observations['spectrum.json'].resource))).toEqual(readFileSync(join(root, 'evidence/spectrum.json')))
      expect(existsSync(join(root, 'states.npz'))).toBe(false)
      expect(existsSync(join(run.runRoot, 'numerical'))).toBe(false)
    } finally {
      if (run) cleanup(run.runRoot)
      rmSync(root, { recursive: true, force: true })
    }
  }, SMOKE_TIMEOUT_MS)

  it('runs lattice authoring and feedback separately from category validation', () => {
    const fixtureRoot = mkdtempSync(join(tmpdir(), 'autotqft-lattice-input-'))
    // Transport-only fixture, never a synthetic verifier-positive category.
    // A selected public-reader qualification can supply its actual task root.
    const inputs: Array<[string, string, Buffer]> = [
      ['category.json', 'category', Buffer.from('{"fixture":"transport only"}')],
      ['brief.md', 'brief', Buffer.from('Scripted interface qualification, not an LLM or phase result.')],
      ['example-model.json', 'reference', readFileSync(join(ROOT, '../../harness/contracts/examples/lattice-v2/square-fermion.json'))],
      ['example-formula.md', 'reference', readFileSync(join(ROOT, '../../docs/design/examples/square-lattice-coupling-definition.md'))],
      ['original.pdf', 'reference', Buffer.from([0x25, 0x50, 0x44, 0x46, 0xff, 0x00])],
      ['blind.json', 'blind_feedback', Buffer.from('{"fixture":"numerical feedback; no actual study"}')],
      ['aware.json', 'target_aware_analysis', Buffer.from('{"fixture":"separate target-aware analysis"}')],
    ]
    const manifest = { role: 'lattice_proposer', files: inputs.map(([name, kind, raw]) => {
      writeFileSync(join(fixtureRoot, name), raw)
      return { name, kind, sha256: createHash('sha256').update(raw).digest('hex'), byte_count: raw.length }
    }) }
    writeFileSync(join(fixtureRoot, 'inputs.json'), JSON.stringify(manifest))
    const input = process.env.AUTOTQFT_LATTICE_SMOKE_INPUT ?? fixtureRoot
    const run = launch('lattice', 'mock-lattice.patch.yml', [], input, false, { AUTOTQFT_EXECUTION_THREADS: '4' })
    try {
      expect(run.status, run.stderr.slice(-3000)).toBe(0)
      expect(run.workerAlive).toBe('')
      const body = run.manifest!.body
      expect(body.terminal.state).toBe('completed')
      expect(body.program.coordinate).toBe('lattice')
      expect(body.budget).toMatchObject({ slots: 0, proposal_slots_used: 0, max_validation_requests: 0 })
      expect(body.candidates).toEqual([])
      expect(body.validation_requests).toEqual([])
      expect(body.lattice_proposal.revisions.map((r: { status: string }) => r.status)).toEqual(['definition_invalid', 'definition_valid_proposal'])
      expect(body.lattice_proposal.response_count).toBe(1)
      expect(body.firewall.program_class).toBe('literature_informed')
      expect(body.dsh.tool_roster.every((name: string) => !name.includes('finite_symmetry') && !name.includes('numerical'))).toBe(true)
      expect(readdirSync(join(run.runRoot, 'dsh-home/skills'))).toEqual(['program-lattice-proposal'])
      const worker = JSON.parse(readFileSync(join(run.runRoot, 'worker/ledger.json'), 'utf8'))
      expect(worker.lattice_proposal.research).toHaveLength(6)
      const calculation = JSON.parse(readFileSync(join(run.runRoot, 'lattice', worker.lattice_proposal.research[0].resource), 'utf8'))
      expect(calculation.operation).toBe('proposal_calculation')
      expect(calculation.status).toBe(process.platform === 'darwin' ? 'completed' : 'unavailable')
      expect(calculation.execution.threads).toBe(4)
      expect(calculation.execution.thread_allocation_source).toBe('execution_grant')
      expect(calculation.research_authority).toContain('not_independent')
      const action = JSON.parse(readFileSync(join(run.runRoot, 'lattice', worker.lattice_proposal.research[1].resource), 'utf8'))
      expect(action.operation).toBe('model_action')
      expect(action.states_resource).toBe('drafts/states.json')
      expect(action.status).toBe(process.platform === 'darwin' ? 'completed' : 'unavailable')
      if (process.platform === 'darwin') {
        expect(action.action).toMatchObject({ status: 'computed', column_count: 1, entries_per_column: [0] })
        const states = action.files.find((f: { resource: string }) => f.resource.endsWith('/input-states.json'))
        expect(readFileSync(join(run.runRoot, 'lattice', states.resource), 'utf8')).toBe('\n[[0,0,0,0,0,0]]\n')
      }
      expect(action.action?.columns).toBeUndefined()
      const note = JSON.parse(readFileSync(join(run.runRoot, 'lattice', worker.lattice_proposal.research[3].resource), 'utf8'))
      expect(note.operation).toBe('research_note')
      expect(note.status).toBe('recorded')
      expect(readFileSync(join(run.runRoot, 'lattice', note.files[0].resource), 'utf8')).toBe('Scripted retained note; no scientific claim.')
      const principle = JSON.parse(readFileSync(join(run.runRoot, 'lattice', worker.lattice_proposal.research[4].resource), 'utf8'))
      expect(principle.operation).toBe('construction_principle')
      expect(principle.scientific_assessment).toBe('not_independently_established')
      expect(principle.phase_assessment).toBe('not_assessed')
      const decision = JSON.parse(readFileSync(join(run.runRoot, 'lattice', worker.lattice_proposal.decision.resource), 'utf8'))
      expect(decision.sources.map((r: { resource: string }) => r.resource)).toEqual(['inputs/blind.json', 'inputs/aware.json'])
      expect(readFileSync(join(run.runRoot, 'lattice/revisions/r0002/model.json'))).toEqual(readFileSync(join(input, 'example-model.json')))
      const log = readFileSync(join(run.runRoot, 'session/session.jsonl'), 'utf8')
      expect(log).toContain('Unknown resource')
      expect(log).toContain('Use a flat .json')
      if (input === fixtureRoot) expect(log).toContain('PDF viewing needs pdf_page')
      expect(body.session.policy_denials).toBeGreaterThanOrEqual(3)
      expect(existsSync(join(run.runRoot, 'session/contract-violations.json'))).toBe(false)
    } finally {
      cleanup(run.runRoot)
      rmSync(fixtureRoot, { recursive: true, force: true })
    }
  }, SMOKE_TIMEOUT_MS)
})
