import { spawnSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { existsSync, mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join, resolve } from 'node:path'
import { setImmediate } from 'node:timers/promises'
import { fileURLToPath } from 'node:url'
import { beforeEach, expect, it } from 'vitest'
import { readFileSync } from './material-fixture.js'

const HERE = dirname(fileURLToPath(import.meta.url))
const ROOT = resolve(HERE, '../../..')
const LAUNCH = join(ROOT, 'packages/bundle/lib/launch.js')
const PYTHON = process.env.AUTOTQFT_PYTHON ?? 'python'
beforeEach(async () => { await setImmediate() })

it.each(['ordinary', 'lost-calculation-ack', 'committed-report', 'retryable-websocket'])('recovers an independent check: %s', mode => {
  const root = mkdtempSync(join(tmpdir(), 'autotqft-check-resume-'))
  const task = join(root, 'task'), original = join(root, 'original'), resumed = join(root, 'resumed')
  const python = (code: string, args: string[]) => spawnSync(PYTHON, ['-B', '-c', code, ...args], {
    env: { ...process.env, PYTHONPATH: resolve(ROOT, '../../prototype') }, encoding: 'utf8', timeout: 30_000,
  })
  const invoke = (run: string, continued: boolean) => spawnSync(process.execPath, [LAUNCH,
    '--program', 'proposal-check', '--run-root', run, '--route', 'autotqft-mock', '--model', 'mock',
    '--effort', '', '--no-tmux-check', '--dsh-patch', join(HERE, 'fixtures/mock-check-resume.patch.yml'),
    ...continued ? ['--resume-run', original] : ['--check-task', task]], {
    env: { ...process.env, AUTOTQFT_MOCK_RESUME: continued ? '1' : '0',
      AUTOTQFT_MOCK_DROP_ACK: ['ordinary', 'retryable-websocket'].includes(mode) ? '0' : '1',
      AUTOTQFT_MOCK_FAILURE: mode === 'retryable-websocket' ? 'websocket' : '',
      AUTOTQFT_MOCK_FINAL_REPORT: mode === 'committed-report' ? '1' : '0' },
    encoding: 'utf8', timeout: 110_000,
  })
  try {
    const prepared = python('from autotqft.realization.proposal_check_program import prepare_check_task\n' +
      'import sys\nprepare_check_task(sys.argv[1], brief="Check this finite claim.", subjects={"claim": ("claim.json", b"{}")})', [task])
    expect(prepared.status, prepared.stderr).toBe(0)
    const first = invoke(original, false)
    expect(first.status, first.stderr.slice(-5000)).toBe(mode === 'committed-report' ? 0 : 1)
    const path = join(original, 'autotqft-dsh-run.json')
    const manifest = JSON.parse(readFileSync(path, 'utf8'))
    if (mode === 'retryable-websocket') {
      expect(manifest.body.terminal.state).toBe('failed')
      expect(manifest.body.session.inference_failure).toMatchObject({ code: 'PI_AI_ERROR', retryable: true,
        recovery: 'transient', cause: { kind: 'incomplete_response', transport: 'websocket', close_code: 1012 } })
      expect(existsSync(join(original, 'session/contract-violations.json'))).toBe(false)
      const pending = python('from autotqft.realization import research_invocation as inv, research_loop\n' +
        'import sys\nroot,task=sys.argv[1:]\n' +
        'value,outcome=inv.invoke(root,lambda:1,lambda:research_loop._check_delivery(root,task),.01)\n' +
        'assert value is None and outcome["status"]=="research_pending",outcome\n' +
        'assert outcome["failure"]["cause"]["close_code"]==1012,outcome', [original, task])
      expect(pending.status, pending.stderr).toBe(0)
    }
    if (mode === 'committed-report') {
      // The scientific commit survives an interrupted host finalization.
      manifest.body.terminal.state = 'failed'
      writeFileSync(path, JSON.stringify(manifest))
    }
    const ledgerBytes = readFileSync(join(original, 'worker/ledger.json'))
    expect(manifest.body.session.worker_ledger_sha256).toBe(createHash('sha256').update(ledgerBytes).digest('hex'))
    const ledger = JSON.parse(ledgerBytes.toString()).proposal_check
    const transcript = readFileSync(join(original, 'session/session.jsonl'))
    const partial = join(original, 'checks/calculations/0002')
    mkdirSync(partial)
    writeFileSync(join(partial, 'uncommitted.txt'), 'Interrupted operation, not accepted work.')
    const second = invoke(resumed, true)
    const workerLog = join(resumed, 'worker.log')
    expect(second.status, second.stderr.slice(-3000) +
      (existsSync(workerLog) ? readFileSync(workerLog, 'utf8').slice(-4000) : '')).toBe(0)
    const current = JSON.parse(readFileSync(join(resumed, 'autotqft-dsh-run.json'), 'utf8')).body
    const restored = JSON.parse(readFileSync(join(resumed, 'worker/ledger.json'), 'utf8')).proposal_check
    expect(current.terminal.state).toBe('completed')
    expect(current.session.session_id).toBe(manifest.body.session.session_id)
    expect(readFileSync(join(resumed, 'session/session.jsonl')).subarray(0, transcript.length)).toEqual(transcript)
    expect(restored.calculations).toEqual(ledger.calculations)
    expect(restored.calculations).toHaveLength(1)
    expect(restored.drafts['notes.md']).toBe('Original unfinished reasoning.')
    expect(restored.report.resource).toBe('report.json')
    expect(existsSync(join(resumed, 'checks/calculations/0002'))).toBe(false)
    expect(existsSync(join(resumed, 'unexpected-inference.txt'))).toBe(false)
    expect(readFileSync(join(original, 'worker/ledger.json'))).toEqual(ledgerBytes)
    const opened = python('from autotqft.realization.proposal_check_program import reopen_check_run\n' +
      'import sys\nassert len(reopen_check_run(sys.argv[1], sys.argv[2])["calculations"]) == 1', [resumed, task])
    expect(opened.status, opened.stderr).toBe(0)
  } finally { rmSync(root, { recursive: true, force: true }) }
}, 240_000)
