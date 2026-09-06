import { mkdtempSync, readFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { describe, expect, it } from 'vitest'
import { Context } from '@deepseek-ai/cordis'
import { brandString } from '@deepseek-ai/dsh-brand'
import type { ToolCallId } from '@deepseek-ai/dsh-llm'
import SystemPrompt from '@deepseek-ai/dsh-system-prompt'
import ToolRuntime from '@deepseek-ai/dsh-tools'
import * as tools from '../src/tools.js'
import * as policy from '../src/policy.js'
import { CANARY_TOOL } from '../src/policy.js'
import { fakeWorker } from './fake-worker.js'

async function compose(mode: 'deny' | 'ask' = 'deny') {
  const runRoot = mkdtempSync(join(tmpdir(), 'autotqft-policy-'))
  const ctx = new Context()
  const { calls, service } = fakeWorker(runRoot)
  ctx.provide('autotqftWorker', service)
  await ctx.plugin(SystemPrompt)
  await ctx.plugin(ToolRuntime, {})
  await ctx.plugin(tools)
  await ctx.plugin(policy, { mode, maxValidationRequests: 1 })
  const execute = (name: string, args: Record<string, unknown>) => ctx.tools.execute({
    callId: brandString<ToolCallId>(`call-${name}-${String(Math.random())}`),
    name, arguments: args, signal: new AbortController().signal,
  })
  return { ctx, calls, execute, runRoot }
}

const text = (r: { content: Array<{ type: string; text?: string }> }) => r.content.map(b => (b.type === 'text' ? b.text ?? '' : '')).join('')

describe('autotqft policy and tools', () => {
  it('registers one tool per verb and forwards to the worker', async () => {
    const { ctx, calls, execute } = await compose()
    const names = ctx.tools.schemas().map(s => s.name).filter(n => n !== CANARY_TOOL).sort()
    expect(names).toEqual(['autotqft_finite_symmetry_describe', 'autotqft_finite_symmetry_lookup', 'autotqft_finite_symmetry_propose', 'autotqft_finite_symmetry_validate', 'autotqft_list_programs'])
    const result = await execute('autotqft_finite_symmetry_propose', { slots: 2 })
    expect(result.isError).not.toBe(true)
    expect(calls).toContainEqual(['finite-symmetry.propose', { slots: 2 }])
    expect(text(result)).toContain('theory-candidate-sha256:')
  })

  it('denies a verb whose firewall class exceeds the program class', async () => {
    const { ctx, execute, calls } = await compose()
    expect(ctx.autotqftPolicy.allowed.has('autotqft_finite_symmetry_lookup')).toBe(false)
    const result = await execute('autotqft_finite_symmetry_lookup', {})
    expect(result.isError).toBe(true)
    expect(text(result)).toContain('firewall class external_rows above program class source_blind')
    expect(calls.filter(c => c[0] === 'finite-symmetry.lookup')).toHaveLength(0)
  })

  it('denies the canary and any tool outside the allowlist', async () => {
    const { execute, runRoot } = await compose()
    const canary = await execute(CANARY_TOOL, {})
    expect(canary.isError).toBe(true)
    const budget = JSON.parse(readFileSync(join(runRoot, 'policy', 'budget.json'), 'utf8')) as { canary_denied: boolean; policy_denials: number }
    expect(budget.canary_denied).toBe(true)
    expect(budget.policy_denials).toBeGreaterThanOrEqual(1)
  })

  it('charges validate against the budget and denies beyond it', async () => {
    const { execute, calls } = await compose()
    const first = await execute('autotqft_finite_symmetry_validate', { candidate_record_id: 'theory-candidate-sha256:' + '1'.repeat(64) })
    expect(first.isError).not.toBe(true)
    const second = await execute('autotqft_finite_symmetry_validate', { candidate_record_id: 'theory-candidate-sha256:' + '1'.repeat(64) })
    expect(second.isError).toBe(true)
    expect(text(second)).toContain('budget_exhausted')
    expect(calls.filter(c => c[0] === 'finite-symmetry.validate')).toHaveLength(1)
  })

  it('turns a worker refusal into a typed tool error without a traceback', async () => {
    const { execute } = await compose()
    const result = await execute('autotqft_finite_symmetry_propose', { slots: 99 })
    expect(result.isError).toBe(true)
    expect(text(result)).toContain('invalid_request: slots out of range')
    expect(text(result)).not.toContain('Traceback')
  })

  it('validates model arguments before reaching the worker', async () => {
    const { execute, calls } = await compose()
    const result = await execute('autotqft_finite_symmetry_propose', { slots: 'four' })
    expect(result.isError).toBe(true)
    expect(calls.filter(c => c[0] === 'finite-symmetry.propose')).toHaveLength(0)
  })
})
