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
import { spawnSync } from 'node:child_process'
import { existsSync, mkdirSync, readFileSync, rmSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { describe, expect, it } from 'vitest'

const ROOT = resolve(import.meta.dirname, '..', '..', '..')
const LAUNCH = join(ROOT, 'packages', 'bundle', 'lib', 'launch.js')
const FIXTURES = resolve(import.meta.dirname, 'fixtures')
const SMOKE_TIMEOUT_MS = 240_000

function required(name: string): string {
  const value = process.env[name]
  if (value === undefined || value === '') throw new Error(`composition smoke needs ${name} (source .autotqft/env.local and export AUTOTQFT_DSH_BIN)`)
  return value
}

function launch(label: string, patch: string, extra: string[] = []) {
  const python = required('AUTOTQFT_PYTHON')
  const work = required('AUTOTQFT_WORK')
  required('AUTOTQFT_DSH_BIN')
  const runs = join(work, 'dsh-runs')
  mkdirSync(runs, { recursive: true })
  const runRoot = join(runs, `smoke-${label}-${new Date().toISOString().replace(/[-:.TZ]/g, '').slice(0, 14)}-${String(process.pid)}`)
  const result = spawnSync(process.execPath, [
    LAUNCH, '--mode', 'run', '--program', 'finite-symmetry', '--route', 'autotqft-mock', '--model', 'mock',
    '--run-root', runRoot, '--slots', '2', '--s1-task', '--dsh-patch', join(FIXTURES, patch), '--keep-home', '--no-tmux-check', ...extra,
  ], { env: { ...process.env, AUTOTQFT_PYTHON: python }, encoding: 'utf8', timeout: SMOKE_TIMEOUT_MS - 10_000 })
  const workerAlive = spawnSync('pgrep', ['-f', `autotqft.dshworker --run-root ${runRoot}`], { encoding: 'utf8' }).stdout.trim()
  const manifestPath = join(runRoot, 'autotqft-dsh-run.json')
  const manifest = existsSync(manifestPath) ? JSON.parse(readFileSync(manifestPath, 'utf8')) as { body: Record<string, any> } : null
  return { runRoot, status: result.status, stdout: result.stdout, stderr: result.stderr, workerAlive, manifest }
}

function cleanup(runRoot: string): void {
  if (process.env.AUTOTQFT_DSH_SMOKE_KEEP === '1') return
  rmSync(runRoot, { recursive: true, force: true })
}

describe('autotqft-run composition smoke (real dsh, real bundle, real worker, scripted model)', () => {
  it('runs one accounted turn to a conforming manifest and disposes the worker', () => {
    const run = launch('ok', 'mock-llm.patch.yml')
    try {
      expect(run.status, run.stderr.slice(-2000)).toBe(0)
      expect(run.workerAlive).toBe('')
      const body = run.manifest?.body
      expect(body).toBeDefined()
      expect(body!.terminal.state).toBe('completed')
      expect(body!.session.canary_denied).toBe(true)
      expect(body!.session.policy_denials).toBeGreaterThanOrEqual(2)
      expect(body!.budget).toMatchObject({ slots: 2, max_validation_requests: 2, proposal_slots_used: 2 })
      expect(body!.candidates.map((c: { outcome: string }) => c.outcome)).toEqual(['proposed', 'proposed'])
      expect(body!.candidates[0].ruleset).toBe('dsh-tools-on-v4-bicharacter-selection@v1')
      expect(body!.dsh.registered_tools).toContain('autotqft_finite_symmetry_propose')
      expect(body!.dsh.bundles.map((b: { name: string }) => b.name)).toEqual(['@deepseek-ai/dsh-base', '@autotqft/dsh-bundle', 'profile-patch:autotqft-run'])
      const digests = JSON.parse(spawnSync(required('AUTOTQFT_PYTHON'), ['-B', '-m', 'autotqft.search.finite_symmetry_task', '--digests'], {
        env: { ...process.env, PYTHONPATH: join(ROOT, '..', '..', 'prototype') }, encoding: 'utf8',
      }).stdout) as { task_prompt_sha256: string }
      expect(body!.session.task_sha256).toBe(digests.task_prompt_sha256)
      const log = readFileSync(join(run.runRoot, 'session', 'session.jsonl'), 'utf8')
      expect(log).toContain('canary: policy active')
      expect(existsSync(join(run.runRoot, 'session', 'contract-violations.json'))).toBe(false)
    } finally {
      cleanup(run.runRoot)
    }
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
})
