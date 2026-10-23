import type { Context } from '@deepseek-ai/cordis'
import type { LlmFailure } from '@deepseek-ai/dsh-llm'
import { execFileSync } from 'node:child_process'
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { afterEach, expect, it, vi } from 'vitest'
import { inferenceFailure } from '../src/inference-failure.js'
import { apply } from '../src/research-files.js'
import { numericalTurnOutcome } from '../src/run-surface.js'

afterEach(() => vi.unstubAllEnvs())

const overload = 'Codex error: Our servers are currently overloaded. Please try again later.'

it('retains an explicit unclassified service overload without inventing a status', () => {
  const failure = { code: 'PI_AI_ERROR', message: overload, providerRetryAfterMs: 120000 }
  expect(inferenceFailure(failure)).toEqual({ code: 'PI_AI_ERROR', status: undefined, retryable: true,
    retry_after_ms: 120000, cause: { kind: 'service_overload' } })
  expect(numericalTurnOutcome('error', failure)).toBe('failed')
  expect(numericalTurnOutcome('completed', failure)).toBe('completed')
  expect(numericalTurnOutcome('aborted', failure)).toBe('interrupted')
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
