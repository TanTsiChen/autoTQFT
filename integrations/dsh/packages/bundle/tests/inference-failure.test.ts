import type { Context } from '@deepseek-ai/cordis'
import type { LlmFailure } from '@deepseek-ai/dsh-llm'
import { execFileSync } from 'node:child_process'
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { afterEach, expect, it, vi } from 'vitest'
import { inferenceFailure } from '../src/inference-failure.js'
import { apply } from '../src/research-files.js'
import { numericalTurnOutcome, reviewNumericalJobs } from '../src/run-surface.js'

afterEach(() => vi.unstubAllEnvs())

const overload = 'Codex error: Our servers are currently overloaded. Please try again later.'

it.each(['UNKNOWN', 'AUTH', 'QUOTA_EXCEEDED', 'INVALID_REQUEST', 'PI_AI_ERROR'])(
  'keeps structured %s failures non-transient despite legacy-looking diagnostics', code => {
    for (const message of [overload, 'WebSocket closed 1000']) {
      const failure = { code, message, providerCode: 'unrecognized_code', requestId: 'req-fixture' }
      expect(inferenceFailure(failure)).toMatchObject({ code, retryable: false,
        provider_code: 'unrecognized_code', request_id: 'req-fixture' })
      expect(inferenceFailure(failure).cause).toBeUndefined()
      expect(numericalTurnOutcome('error', failure)).toBe('unavailable')
    }
  },
)

it.each([undefined, null, '', 'private diagnostic', 'code\n', 'code\r', 'bad\u0000code', 'x'.repeat(129), 503])(
  'does not use malformed provider codes as permission for text fallback: %j', providerCode => {
    const failure = { code: 'PI_AI_ERROR', message: overload, providerCode }
    const retained = inferenceFailure(failure)
    expect(retained.retryable).toBe(false)
    expect(retained.cause).toBeUndefined()
    expect(retained).not.toHaveProperty('provider_code')
  },
)

it('retains bounded identifiers without making them retry authority', () => {
  const failure = { code: 'SERVER', message: 'PRIVATE_BODY_CANARY',
    providerCode: 'a'.repeat(128), requestId: 'b'.repeat(256), status: 503 }
  expect(inferenceFailure(failure)).toMatchObject({ retryable: true,
    provider_code: failure.providerCode, request_id: failure.requestId })
  for (const requestId of ['', 'private data', 'req\n', 'req\r', 'bad\u0000id', 'x'.repeat(257)]) {
    const retained = inferenceFailure({ ...failure, requestId })
    expect(retained).not.toHaveProperty('request_id')
    expect(JSON.stringify(retained)).not.toContain(failure.message)
  }
})

it.each([
  { code: 'SERVER', providerCode: 'server_error', retryable: true },
  { code: 'AUTH', providerCode: 'authentication_error', retryable: false },
  { code: 'UNKNOWN', providerCode: 'unrecognized_code', retryable: false },
  { code: 'PI_AI_ERROR', providerCode: 'unrecognized_code', retryable: false },
])('receives $code provider facts through file events, Worker manifests and Python', facts => {
  const python = process.env.AUTOTQFT_PYTHON
  if (!python) throw new Error('Set the qualified Python for both receiving contracts.')
  const root = mkdtempSync(join(tmpdir(), 'provider-failure-'))
  const config = join(root, 'grants.json')
  writeFileSync(config, JSON.stringify({ workspace: root, read_paths: [] }))
  vi.stubEnv('AUTOTQFT_RUN_ROOT', root)
  vi.stubEnv('AUTOTQFT_FILE_CONFIG', config)
  let onEvent: (session: unknown, event: unknown) => void
  const ctx = { effect: vi.fn(), on: (_name: string, fn: typeof onEvent) => { onEvent = fn },
    tools: { register: vi.fn() }, systemPrompt: { section: vi.fn() } }
  const failure = { code: facts.code, providerCode: facts.providerCode, requestId: 'req-fixture', message: overload }
  const retained = inferenceFailure(failure)
  expect(retained.retryable).toBe(facts.retryable)
  expect(numericalTurnOutcome('error', failure)).toBe(facts.retryable ? 'failed' : 'unavailable')
  try {
    apply(ctx as unknown as Context)
    onEvent!(null, { type: 'turn/end', data: { reason: { kind: 'error', error: failure } } })
    expect(JSON.parse(readFileSync(join(root, 'turn.json'), 'utf8'))).toEqual({ kind: 'error', ...retained })
    execFileSync(python, ['-B', '-c', `
import json,sys
from pathlib import Path
from autotqft.dshworker import Worker
from autotqft.realization import research_invocation as inv
from autotqft.search import programs
root=Path(sys.argv[1]); record=json.loads(sys.argv[2])
expected='research_pending' if record['retryable'] else 'host_unavailable'
received=inv.returned(root,1,.05)
assert received['status']==expected,received
assert received['failure']=={'kind':'error',**record},received
source=Path(programs.__file__).resolve().parents[4]
manifest=json.loads((source/'integrations/dsh/contracts/examples/v4_s1_fake_provider.autotqft-dsh-run.json').read_bytes())
record['recovery']='transient' if record['retryable'] else 'operator_action_required'
manifest['body']['session'].update(turn_end_kind='error',inference_failure=record)
manifest['body']['terminal']['state']='failed'
worker=Worker('', 'finite-symmetry')
validation=worker.dispatch('validate_run_manifest', {'manifest':manifest})
assert validation['conforms'],validation
(root/'turn.json').unlink()
(root/'autotqft-dsh-run.json').write_text(json.dumps(manifest))
received=inv.returned(root,1,.05)
assert received['status']==expected,received
assert received['failure']=={'kind':'error',**record},received
for key,limit in [('provider_code',128),('request_id',256)]:
 original=record[key]
 for invalid in ['', 'private data', 'code'+chr(10), 'code'+chr(13), 'x'*(limit+1)]:
  record[key]=invalid
  assert not worker.dispatch('validate_run_manifest', {'manifest':manifest})['conforms'],(key,invalid)
 record[key]=original
`, root, JSON.stringify(retained)], { env: { ...process.env,
      PYTHONPATH: resolve(import.meta.dirname, '../../../../../prototype') } })
  } finally { rmSync(root, { recursive: true, force: true }) }
})

it('retains an explicit unclassified service overload without inventing a status', () => {
  const failure = { code: 'PI_AI_ERROR', message: overload, providerRetryAfterMs: 120000 }
  expect(inferenceFailure(failure)).toEqual({ code: 'PI_AI_ERROR', status: undefined, retryable: true,
    retry_after_ms: 120000, cause: { kind: 'service_overload' } })
  expect(numericalTurnOutcome('error', failure)).toBe('failed')
  expect(numericalTurnOutcome('completed', failure)).toBe('completed')
  expect(numericalTurnOutcome('aborted', failure)).toBe('interrupted')
  expect(numericalTurnOutcome('error', failure, true)).toBe('unavailable')
  expect(numericalTurnOutcome('completed', failure, true)).toBe('completed')
  expect(numericalTurnOutcome('aborted', failure, true)).toBe('interrupted')
  expect(JSON.stringify(inferenceFailure(failure))).not.toContain(overload)
})

it.each([1000, 1001, 1005, 1006, 1011, 1012, 1013, 1014])('retains unfinished response closure %i', closeCode => {
  const failure = { code: 'PI_AI_ERROR', message: `WebSocket closed ${closeCode}`, providerRetryAfterMs: 120000 }
  expect(inferenceFailure(failure)).toEqual({ code: 'PI_AI_ERROR', status: undefined, retryable: true,
    retry_after_ms: 120000, cause: { kind: 'incomplete_response', transport: 'websocket', close_code: closeCode } })
  expect(numericalTurnOutcome('error', failure)).toBe('failed')
  expect(numericalTurnOutcome('completed', failure)).toBe('completed')
  expect(numericalTurnOutcome('aborted', failure)).toBe('interrupted')
})

it.each([1002, 1003, 1007, 1008, 1009, 1010, 1015, 3000, 3003, 4000])('preserves actionable closure %i', closeCode => {
  const failure = { code: 'PI_AI_ERROR', message: `WebSocket closed ${closeCode}` }
  expect(inferenceFailure(failure).retryable).toBe(false)
  expect(inferenceFailure(failure).cause).toEqual({
    kind: 'incomplete_response', transport: 'websocket', close_code: closeCode,
  })
  expect(numericalTurnOutcome('error', failure)).toBe('unavailable')
})

it.each([
  { code: 'AUTH', message: 'WebSocket closed 1000' },
  { code: 'QUOTA_EXCEEDED', message: 'WebSocket closed 1000' },
  { code: 'INVALID_REQUEST', message: 'WebSocket closed 1000' },
  { code: 'PI_AI_ERROR', message: 'WebSocket closed 1000', status: 403 },
  { code: 'PI_AI_ERROR', message: 'WebSocket closed 1000 account unavailable' },
  { code: 'PI_AI_ERROR', message: 'WebSocket closed 1009 message too big' },
  { code: 'PI_AI_ERROR', message: 'Other error: WebSocket closed 1000' },
  { code: 'PI_AI_ERROR', message: 'pi-ai deferred response is not supported' },
  { code: 'AUTH', message: overload },
  { code: 'QUOTA_EXCEEDED', message: overload },
  { code: 'INVALID_REQUEST', message: overload },
  { code: 'PI_AI_ERROR', message: overload, status: 403 },
  { code: 'PI_AI_ERROR', message: 'Other error: ' + overload },
  { code: 'PI_AI_ERROR', message: overload + ' Account unavailable.' },
  { code: 'PI_AI_ERROR', message: 'The researcher says the servers are overloaded.' },
])('does not invent retry authority for $code / $message', failure => {
  expect(inferenceFailure(failure).retryable).toBe(false)
  expect(inferenceFailure(failure).cause).toBeUndefined()
  expect(JSON.stringify(inferenceFailure(failure))).not.toContain(failure.message)
})

it.each([
  { failure: { code: 'PI_AI_ERROR', message: 'WebSocket closed 1000' },
    cause: { kind: 'incomplete_response', transport: 'websocket', close_code: 1000 } },
  { failure: { code: 'PI_AI_ERROR', message: overload }, cause: { kind: 'service_overload' } },
])('uses $cause.kind in bounded continuation while preserving durable decisions', ({ failure, cause }) => {
  const python = process.env.AUTOTQFT_PYTHON
  if (!python) throw new Error('Set the qualified Python for the continuation consumer.')
  const root = mkdtempSync(join(tmpdir(), 'inference-event-'))
  const config = join(root, 'grants.json')
  writeFileSync(config, JSON.stringify({ workspace: root, read_paths: [] }))
  vi.stubEnv('AUTOTQFT_RUN_ROOT', root)
  vi.stubEnv('AUTOTQFT_FILE_CONFIG', config)
  let onEvent: (session: unknown, event: unknown) => void
  const ctx = { effect: vi.fn(), on: (_name: string, fn: typeof onEvent) => { onEvent = fn },
    tools: { register: vi.fn() }, systemPrompt: { section: vi.fn() } }
  try {
    apply(ctx as unknown as Context)
    onEvent!(null, { type: 'turn/end', data: { reason: { kind: 'error', error: failure } } })
    expect(JSON.parse(readFileSync(join(root, 'turn.json'), 'utf8'))).toEqual({ kind: 'error', ...inferenceFailure(failure) })
    const script = `
from pathlib import Path
import json,signal,sys,time
from autotqft.realization import research_invocation as owner
root=Path(sys.argv[1]); result=owner.returned(root,1,.05)
assert result['status']=='research_pending',result
assert result['failure']['cause']==json.loads(sys.argv[2]),result
assert result['retry_delay_seconds']==.05,result
assert owner.returned(root,1,delivered=True)['status']=='delivered'
assert owner.returned(root,-signal.SIGTERM,delivered=True)['status']=='host_interrupted'
(root/'pending.json').write_text(json.dumps({'reason':'Original job is progressing','review_at':time.time()+1}))
assert owner.returned(root,1)['status']=='research_pending'
assert 'failure' not in owner.returned(root,1)
(root/'pending.json').unlink()
previous={}
for i in range(3):
 previous=owner.inference_backoff(owner.returned(root,1,.05),previous,max_retries=2,max_delay_seconds=1)
assert previous['status']=='host_unavailable',previous
assert previous['inference_retry']['failures']==3
assert previous['failure']['cause']==json.loads(sys.argv[2])
`
    execFileSync(python, ['-B', '-c', script, root, JSON.stringify(cause)], { env: { ...process.env,
      PYTHONPATH: resolve(import.meta.dirname, '../../../../../prototype') } })
  } finally { rmSync(root, { recursive: true, force: true }) }
})

it('validates shared failure fields at the actual Worker manifest boundary', () => {
  const python = process.env.AUTOTQFT_PYTHON
  if (!python) throw new Error('Set the qualified Python for the Worker contract.')
  const failures: LlmFailure[] = [
    { code: 'PI_AI_ERROR', message: 'WebSocket closed 1012', providerRetryAfterMs: 80 },
    { code: 'PI_AI_ERROR', message: overload, providerRetryAfterMs: 80 },
    { code: 'SERVER', status: 503, message: 'Provider unavailable' },
    { code: 'AUTH', status: 401, message: 'Private provider diagnostic' },
    { code: 'QUOTA_EXCEEDED', message: 'Private provider diagnostic' },
    { code: 'PI_AI_ERROR', message: 'Unknown provider cause' },
  ]
  const records = failures.map(failure => ({ ...inferenceFailure(failure),
    recovery: inferenceFailure(failure).retryable ? 'transient' : 'operator_action_required' }))
  const exhausted = { code: 'PI_AI_ERROR', message: overload }
  expect(numericalTurnOutcome('error', exhausted, true)).toBe('unavailable')
  records.push({ ...inferenceFailure(exhausted), recovery: 'operator_action_required' })
  execFileSync(python, ['-B', '-c', `
import json,sys
from pathlib import Path
from autotqft.dshworker import Worker
from autotqft.search import programs
root=Path(programs.__file__).resolve().parents[4]
manifest=json.loads((root/'integrations/dsh/contracts/examples/v4_s1_fake_provider.autotqft-dsh-run.json').read_bytes())
worker=Worker('', 'finite-symmetry')
for record in json.loads(sys.argv[1]):
 manifest['body']['session']['inference_failure']=record
 result=worker.dispatch('validate_run_manifest', {'manifest':manifest})
 assert result['conforms'],result
 if 'cause' in record:
  original=record['cause']
  record['cause']={**original,'raw_message':'Private diagnostic must not be retained'}
  assert not worker.dispatch('validate_run_manifest', {'manifest':manifest})['conforms']
  record['cause']=original
 record['raw_message']='Private diagnostic must not be retained'
 assert not worker.dispatch('validate_run_manifest', {'manifest':manifest})['conforms']
`, JSON.stringify(records)], { env: { ...process.env,
    PYTHONPATH: resolve(import.meta.dirname, '../../../../../prototype') } })
})

it.each([false, true])('bounds actual Worker overload retries with pending jobs = %s', async pending => {
  const failure = { code: 'PI_AI_ERROR', message: overload }
  const job = { computation_collected: false, last_observation: { state: 'RUNNING' },
    review: { next_review_at: 0, interval_seconds: 300, kind: 'periodic' } }
  const original = JSON.stringify(job)
  let clock = 0, turns = 0
  const disposition = await reviewNumericalJobs(async method => {
    if (method === 'ledger') return { numerical_study: { analysis: null,
      jobs: pending ? { retained: { collection: null } } : {} } }
    expect(method).toBe('numerical-study.inspect')
    return { jobs: { retained: job } }
  }, async message => {
    expect(message).toContain('Re-read retained job and evidence state')
    if (++turns > 5) throw new Error('Repeated provider overload must exhaust without an external cutoff')
    return numericalTurnOutcome('error', failure)
  }, async ms => { expect(ms).toBeLessThanOrEqual(30_000); clock += ms }, () => clock,
  numericalTurnOutcome('error', failure))
  expect(disposition).toBe('inference_retries_exhausted')
  expect(turns).toBe(5)
  expect(clock).toBe(750_000)
  expect(JSON.stringify(job)).toBe(original)
})

it.each([
  { code: 'PI_AI_ERROR', message: overload },
  { code: 'PI_AI_ERROR', message: 'WebSocket closed 1012' },
  { code: 'SERVER', status: 503, message: 'Service failure' },
])('receives exhausted $code Worker manifests without renewing retries after restart', async failure => {
  const python = process.env.AUTOTQFT_PYTHON
  if (!python) throw new Error('Set the qualified Python for the continuation consumer.')
  let clock = 0, turns = 0
  const disposition = await reviewNumericalJobs(async method => {
    expect(method).toBe('ledger')
    return { numerical_study: { analysis: null, jobs: {} } }
  }, async () => {
    if (++turns > 5) throw new Error('Worker retries must exhaust before receiving')
    return numericalTurnOutcome('error', failure)
  }, async ms => { clock += ms }, () => clock, numericalTurnOutcome('error', failure))
  expect(turns).toBe(5)
  expect(disposition).toBe('inference_retries_exhausted')
  const record = { ...inferenceFailure(failure), recovery:
    numericalTurnOutcome('error', failure, disposition === 'inference_retries_exhausted') === 'unavailable'
      ? 'operator_action_required' : 'transient' }
  expect(record.retryable).toBe(true)
  execFileSync(python, ['-B', '-c', `
import json,subprocess,sys,tempfile
from pathlib import Path
from autotqft.dshworker import Worker
from autotqft.realization import research_invocation as inv
from autotqft.search import programs
source=Path(programs.__file__).resolve().parents[4]
manifest=json.loads((source/'integrations/dsh/contracts/examples/v4_s1_fake_provider.autotqft-dsh-run.json').read_bytes())
record=json.loads(sys.argv[1])
manifest['body']['session'].update(turn_end_kind='error',inference_failure=record)
manifest['body']['terminal']['state']='failed'
validation=Worker('', 'finite-symmetry').dispatch('validate_run_manifest', {'manifest':manifest})
assert validation['conforms'],validation
with tempfile.TemporaryDirectory() as tmp:
 root=Path(tmp); run=root/'run'; run.mkdir()
 original=json.dumps(manifest).encode()
 (run/'autotqft-dsh-run.json').write_bytes(original)
 received=inv.returned(run,1)
 assert received['status']=='host_unavailable',received
 assert received['failure']=={**record,'kind':'error'},received
 assert 'review_at' not in received
 calls=[]
 def step():
  calls.append(1)
  assert len(calls)==1,'Receiving renewed an exhausted Worker allowance'
  return inv.returned(run,1)
 state=root/'continuation.json'
 assert inv.supervise(step,state)==received
 assert calls==[1]
 saved=state.read_bytes()
 # A separate Python process must honor the retained stop for follow and once.
 subprocess.run([sys.executable,'-B','-c', '''
import json,sys
from pathlib import Path
from autotqft.realization import research_invocation as inv
state=Path(sys.argv[1]); saved=state.read_bytes()
def forbidden():
 raise AssertionError('Restart must not invoke an exhausted Worker')
for follow in (True,False):
 assert inv.supervise(forbidden,state,follow=follow)==json.loads(saved)
 assert state.read_bytes()==saved
''',str(state)],check=True)
 assert state.read_bytes()==saved
 def resume():
  calls.append(1)
  return {'status':'delivered'}
 assert inv.supervise(resume,state,retry_inference=True)=={'status':'delivered'}
 assert calls==[1,1]
 assert (run/'autotqft-dsh-run.json').read_bytes()==original
 # The same failure before exhaustion still receives bounded automatic retry.
 manifest['body']['session']['inference_failure']={**record,'recovery':'transient'}
 (run/'autotqft-dsh-run.json').write_text(json.dumps(manifest))
 pending=inv.supervise(lambda:inv.returned(run,1),root/'transient.json',follow=False)
 assert pending['status']=='research_pending',pending
 assert pending['inference_retry']['failures']==1,pending
`, JSON.stringify(record)], { env: { ...process.env,
    PYTHONPATH: resolve(import.meta.dirname, '../../../../../prototype') } })
})

it('resets the Worker failure streak only after successful inference, not a changed error class', async () => {
  let clock = 0, turns = 0
  const failures = [{ code: 'PI_AI_ERROR', message: overload },
    { code: 'SERVER', message: 'Service failure' },
    { code: 'PI_AI_ERROR', message: 'WebSocket closed 1012' }]
  const disposition = await reviewNumericalJobs(async method => method === 'ledger'
    ? { numerical_study: { analysis: null, jobs: { retained: { collection: null } } } }
    : { jobs: { retained: { computation_collected: false, last_observation: { state: 'RUNNING' },
      review: { next_review_at: 0, interval_seconds: 1, kind: 'periodic' } } } }, async () => {
    if (++turns > 11) throw new Error('Different error codes must not renew the allowance')
    return turns === 5 ? 'completed' : numericalTurnOutcome('error', failures[turns % failures.length])
  }, async ms => { clock += ms }, () => clock, numericalTurnOutcome('error', failures[0]))
  expect(disposition).toBe('inference_retries_exhausted')
  expect(turns).toBe(11)
})

it.each(['analysis', 'research_pause'])('preserves committed %s at the Worker retry boundary', async field => {
  let clock = 0, turns = 0
  const study: { analysis: unknown; jobs: Record<string, unknown>; research_pause?: unknown } = { analysis: null, jobs: {} }
  const failure = { code: 'PI_AI_ERROR', message: overload }
  const disposition = await reviewNumericalJobs(async method => {
    expect(method).toBe('ledger')
    return { numerical_study: study }
  }, async () => {
    if (++turns === 5) study[field as 'analysis' | 'research_pause'] = { retained: true }
    if (turns > 5) throw new Error('Committed research result must not be repeated')
    return numericalTurnOutcome('error', failure)
  }, async ms => { clock += ms }, () => clock, numericalTurnOutcome('error', failure))
  expect(disposition).toBeUndefined()
  expect(turns).toBe(5)
  expect(study[field as 'analysis' | 'research_pause']).toEqual({ retained: true })
})
