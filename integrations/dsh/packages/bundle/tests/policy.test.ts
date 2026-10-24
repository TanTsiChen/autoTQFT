import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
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
import { CANARY_TOOL, proposalMethod, readAllocation } from '../src/policy.js'
import { fakeWorker, PROGRAM } from './fake-worker.js'
import { parseExactJson } from '../src/exact-json.js'

function allocationFile(runRoot: string, program: string, deterministic: number, model: number): string {
  const path = join(runRoot, 'allocation.json')
  writeFileSync(path, JSON.stringify({ schema: 'autotqft-dsh-allocation@v1', controller: 'dsh-allocation-controller@v1', program, slots_per_run: deterministic + model, changed: true, allocation: { deterministic_slots: deterministic, model_slots: model } }))
  return path
}

async function compose(mode: 'deny' | 'ask' = 'deny', budget: { slots?: number | null; maxValidationRequests?: number | null; allocation?: (runRoot: string) => string } = { maxValidationRequests: 1 }) {
  const runRoot = mkdtempSync(join(tmpdir(), 'autotqft-policy-'))
  const ctx = new Context()
  const { calls, service } = fakeWorker(runRoot)
  ctx.provide('autotqftWorker', service)
  await ctx.plugin(SystemPrompt)
  await ctx.plugin(ToolRuntime, {})
  await ctx.plugin(tools)
  await ctx.plugin(policy, { mode, slots: budget.slots ?? null, maxValidationRequests: budget.maxValidationRequests ?? null, allocation: budget.allocation === undefined ? '' : budget.allocation(runRoot) })
  const execute = (name: string, args: Record<string, unknown>) => ctx.tools.execute({
    callId: brandString<ToolCallId>(`call-${name}-${String(Math.random())}`),
    name, arguments: args, signal: new AbortController().signal,
  })
  return { ctx, calls, execute, runRoot }
}

const text = (r: { content: Array<{ type: string; text?: string }> }) => r.content.map(b => (b.type === 'text' ? b.text ?? '' : '')).join('')

describe('autotqft policy and tools', () => {
  it('renders exact worker data before the real DSH snapshot and does not interpret ordinary fields as image grants', async () => {
    const runRoot = mkdtempSync(join(tmpdir(), 'autotqft-exact-tool-'))
    const ctx = new Context()
    const original = '{"nested":{"coeffs":[59604644775390625]},"pdf_attachment":{"not":"an attachment"}}'
    const { service } = fakeWorker(runRoot)
    service.call = async () => parseExactJson(original)
    try {
      ctx.provide('autotqftWorker', service)
      await ctx.plugin(SystemPrompt)
      await ctx.plugin(ToolRuntime, {})
      await ctx.plugin(tools)
      const result = await ctx.tools.execute({ callId: brandString<ToolCallId>('exact-result'),
        name: 'autotqft_finite_symmetry_describe', arguments: {}, signal: new AbortController().signal })
      expect(result.isError).not.toBe(true)
      expect(result.content).toEqual([{ type: 'text', text: original }])
    } finally { rmSync(runRoot, { recursive: true, force: true }) }
  })

  it.each([
    ['proposal-check.report', {}],
    ['lattice-proposal.decide', { status: 'decision_recorded' }],
    ['numerical-study.pause', { status: 'research_paused' }],
    ['numerical-study.analyze', { status: 'frozen' }],
    ['target-comparison.assess', { status: 'frozen' }],
  ])('preserves terminal-turn semantics when %s is delivered later', async (method, result) => {
    const root = mkdtempSync(join(tmpdir(), 'autotqft-later-result-'))
    const ctx = new Context()
    const { service } = fakeWorker(root)
    service.observe = async () => ({ kind: 'worker_operation', operation: 'original', method, state: 'completed', reply: { result } })
    try {
      ctx.provide('autotqftWorker', service)
      await ctx.plugin(SystemPrompt)
      await ctx.plugin(ToolRuntime, {})
      await ctx.plugin(tools)
      const response = await ctx.tools.execute({ callId: brandString<ToolCallId>('later'), name: 'autotqft_operation',
        arguments: { operation: 'original', action: 'wait' }, signal: new AbortController().signal })
      expect(response.isError).not.toBe(true)
      expect(response.concludesTurn).toBe(true)
      expect(JSON.parse(text(response))).toEqual(result)
    } finally { await ctx.fiber.dispose(); rmSync(root, { recursive: true, force: true }) }
  })

  it('shows worker range and nested collection limits in the model-facing schema', async () => {
    const root = mkdtempSync(join(tmpdir(), 'autotqft-tool-limits-'))
    const ctx = new Context()
    const parameters = {
      type: 'object', required: ['characters'], properties: {
        characters: { type: 'integer', description: 'Characters to read.', minimum: 1, maximum: 16000 },
        selected: { type: 'array', minItems: 1, maxItems: 3, uniqueItems: true,
          items: { type: 'object', required: ['resource'], properties: {
            resource: { type: 'string', minLength: 1, pattern: '^inputs/' },
          } } },
      },
    }
    const original = JSON.stringify(parameters)
    try {
      const { service, calls } = fakeWorker(root, { ...PROGRAM, verbs: [{ ...PROGRAM.verbs[0]!, name: 'read', parameters }] })
      ctx.provide('autotqftWorker', service)
      await ctx.plugin(SystemPrompt)
      await ctx.plugin(ToolRuntime, {})
      await ctx.plugin(tools)
      const schema = ctx.tools.schemas().find(s => s.name === 'autotqft_finite_symmetry_read')
      const exposed = JSON.parse(JSON.stringify(schema?.parameters))
      expect(exposed.required).toContain('characters')
      expect(exposed.properties.characters.description).toContain('Characters to read.')
      expect(exposed.properties.characters.description).toContain('"minimum":1,"maximum":16000')
      expect(exposed.properties.selected.description).toContain('"minItems":1,"maxItems":3,"uniqueItems":true')
      expect(exposed.properties.selected.items.required).toContain('resource')
      expect(exposed.properties.selected.items.properties.resource.description).toContain('"minLength":1,"pattern":"^inputs/"')
      expect(JSON.stringify(parameters)).toBe(original)
      const args = { characters: 16000, selected: [{ resource: 'inputs/a.txt' }] }
      const result = await ctx.tools.execute({ callId: brandString<ToolCallId>('limits-read'),
        name: 'autotqft_finite_symmetry_read', arguments: args, signal: new AbortController().signal })
      expect(result.isError).not.toBe(true)
      expect(calls).toEqual([['finite-symmetry.read', args]])
    } finally {
      rmSync(root, { recursive: true, force: true })
    }
  })

  it('registers one tool per verb and forwards to the worker', async () => {
    const { ctx, calls, execute } = await compose()
    const names = ctx.tools.schemas().map(s => s.name).filter(n => n !== CANARY_TOOL).sort()
    expect(names).toEqual(['autotqft_finite_symmetry_describe', 'autotqft_finite_symmetry_lookup', 'autotqft_finite_symmetry_propose', 'autotqft_finite_symmetry_run_method', 'autotqft_finite_symmetry_validate', 'autotqft_list_programs', 'autotqft_operation'])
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

  it('charges explicit experiment slots without deriving a validation cap', async () => {
    const { ctx, execute, calls, runRoot } = await compose('deny', { slots: 3 })
    expect(ctx.autotqftPolicy.slots).toBe(3)
    expect(ctx.autotqftPolicy.maxValidations).toBeNull()
    expect((await execute('autotqft_finite_symmetry_propose', { slots: 2 })).isError).not.toBe(true)
    const over = await execute('autotqft_finite_symmetry_propose', { slots: 2 })
    expect(over.isError).toBe(true)
    expect(text(over)).toContain('budget_exhausted: 3 proposal slots allowed in this run, 1 left')
    expect((await execute('autotqft_finite_symmetry_propose', { slots: 1 })).isError).not.toBe(true)
    expect(calls.filter(c => c[0] === 'finite-symmetry.propose')).toHaveLength(2)
    const budget = JSON.parse(readFileSync(join(runRoot, 'policy', 'budget.json'), 'utf8'))
    expect(budget).toMatchObject({ slots: 3, proposal_slots_used: 3, proposal_denials: 1, max_validation_requests: null })
    for (let i = 0; i < 5; i++) expect((await execute('autotqft_finite_symmetry_validate', { candidate_record_id: 'theory-candidate-sha256:' + '1'.repeat(64) })).isError).not.toBe(true)
  })

  it('does not derive total limits from a per-call maximum or report-only experiments', async () => {
    const { ctx, execute, runRoot } = await compose('deny', {})
    for (let i = 0; i < 6; i++) {
      expect((await execute('autotqft_finite_symmetry_run_method', { slots: 1 })).isError).not.toBe(true)
      expect((await execute('autotqft_finite_symmetry_validate', { candidate_record_id: 'theory-candidate-sha256:' + '1'.repeat(64) })).isError).not.toBe(true)
    }
    expect(ctx.autotqftPolicy.slots).toBeNull()
    expect(ctx.autotqftPolicy.maxValidations).toBeNull()
    expect(JSON.parse(readFileSync(join(runRoot, 'policy', 'budget.json'), 'utf8')))
      .toMatchObject({ slots: null, max_validation_requests: null, proposal_slots_used: 6, validation_requests: 6, proposal_denials: 0, validation_denials: 0 })
  })

  it('charges the Worker settlement for retained experiments even without candidates', async () => {
    const { ctx, execute, runRoot } = await compose('deny', { slots: 3 })
    const failed = await execute('autotqft_finite_symmetry_run_method', { slots: 2 })
    expect(failed.isError).not.toBe(true)
    expect(JSON.parse(text(failed)).candidates).toEqual([])
    expect(ctx.autotqftPolicy.budget.proposal_slots_used).toBe(2)
    const over = await execute('autotqft_finite_symmetry_run_method', { slots: 2 })
    expect(over.isError).toBe(true)
    expect(text(over)).toContain('budget_exhausted: 3 proposal slots allowed in this run, 1 left')
    expect((await execute('autotqft_finite_symmetry_run_method', { slots: 1 })).isError).not.toBe(true)
    const budget = JSON.parse(readFileSync(join(runRoot, 'policy', 'budget.json'), 'utf8')) as { proposal_slots_used: number; proposal_denials: number }
    expect(budget).toMatchObject({ proposal_slots_used: 3, proposal_denials: 1 })
  })

  it('requires a finite caller allowance for a finite allocation', async () => {
    await expect(compose('deny', { allocation: root => allocationFile(root, 'finite-symmetry', 1, 3) }))
      .rejects.toThrow('allocation requires an explicit total slots allowance')
  })

  it('enforces an allocation document as per-method proposal caps above the deterministic floor', async () => {
    const { ctx, execute, runRoot } = await compose('deny', { slots: 4, allocation: root => allocationFile(root, 'finite-symmetry', 1, 3) })
    expect(ctx.autotqftPolicy.allocation).toMatchObject({ deterministic_slots: 1, model_slots: 3, changed: true, controller: 'dsh-allocation-controller@v1' })
    expect(proposalMethod({ slots: 2, matrix_codes: ['0010', '1101'] })).toBe('model')
    expect(proposalMethod({ slots: 2 })).toBe('deterministic')
    expect(proposalMethod({ slots: 2, matrix_codes: [] })).toBe('deterministic')
    expect((await execute('autotqft_finite_symmetry_propose', { slots: 1 })).isError).not.toBe(true)
    const secondDeterministic = await execute('autotqft_finite_symmetry_propose', { slots: 1 })
    expect(secondDeterministic.isError).toBe(true)
    expect(text(secondDeterministic)).toContain('the allocation gives deterministic proposals 1 of 4 slots in this run, 0 left')
    expect((await execute('autotqft_finite_symmetry_propose', { slots: 3, matrix_codes: ['0010', '1101', '0100'] })).isError).not.toBe(true)
    const budget = JSON.parse(readFileSync(join(runRoot, 'policy', 'budget.json'), 'utf8')) as { deterministic_slots_used: number; model_slots_used: number; proposal_denials: number }
    expect(budget).toMatchObject({ deterministic_slots_used: 1, model_slots_used: 3, proposal_denials: 1 })
    expect(() => readAllocation(allocationFile(runRoot, 'stacking', 1, 3), 'finite-symmetry', 4)).toThrow('allocation is for program stacking')
    expect(() => readAllocation(allocationFile(runRoot, 'finite-symmetry', 1, 2), 'finite-symmetry', 4)).toThrow('splits 3 slots but this run has 4')
  })

  it('turns a worker refusal into a typed tool error without a traceback, and charges no slots for it', async () => {
    const { ctx, execute } = await compose('deny', { slots: 100, maxValidationRequests: 1 })
    const result = await execute('autotqft_finite_symmetry_propose', { slots: 99 })
    expect(result.isError).toBe(true)
    expect(text(result)).toContain('invalid_request: slots out of range')
    expect(text(result)).not.toContain('Traceback')
    expect(ctx.autotqftPolicy.budget.proposal_slots_used).toBe(0)
    expect((await execute('autotqft_finite_symmetry_propose', { slots: 100 })).isError).not.toBe(true)
    expect(ctx.autotqftPolicy.budget.proposal_slots_used).toBe(100)
  })

  it('validates model arguments before reaching the worker', async () => {
    const { execute, calls } = await compose()
    const result = await execute('autotqft_finite_symmetry_propose', { slots: 'four' })
    expect(result.isError).toBe(true)
    expect(calls.filter(c => c[0] === 'finite-symmetry.propose')).toHaveLength(0)
  })

  it('allows iterative lattice definition checks without category slot or verifier budgets', async () => {
    const root = mkdtempSync(join(tmpdir(), 'autotqft-lattice-policy-'))
    const ctx = new Context()
    const { service, calls } = fakeWorker(root, {
      ...PROGRAM, name: 'lattice-proposal', coordinate: 'lattice', firewall_class: 'literature_informed',
      constructor_state: 'proposal_only', verbs: [
        { ...PROGRAM.verbs[0]!, name: 'propose', role: 'propose' },
        { ...PROGRAM.verbs[0]!, name: 'check', role: 'check' },
      ],
    })
    ctx.provide('autotqftWorker', service)
    await ctx.plugin(SystemPrompt)
    await ctx.plugin(ToolRuntime, {})
    await ctx.plugin(tools)
    await policy.apply(ctx, { mode: 'deny', slots: null, maxValidationRequests: null, allocation: '' })
    for (let i = 0; i < 7; i++) {
      for (const verb of ['propose', 'check']) {
        const result = await ctx.tools.execute({ callId: brandString<ToolCallId>(`lattice-${String(i)}-${verb}`), name: `autotqft_lattice_proposal_${verb}`, arguments: {}, signal: new AbortController().signal })
        expect(result.isError).not.toBe(true)
      }
    }
    expect(calls).toHaveLength(14)
    expect(ctx.autotqftPolicy.budget).toMatchObject({ proposal_slots_used: 0, validation_requests: 0 })
    await expect(policy.apply(ctx, { mode: 'deny', slots: 4, maxValidationRequests: null, allocation: '' })).rejects.toThrow('do not apply to lattice authoring')
    rmSync(root, { recursive: true, force: true })
  })

  it('composes the operator only in ask mode and routes every dispatch through approval', async () => {
    const operator = {
      ...PROGRAM, name: 'operator', coordinate: 'operator' as const, firewall_class: 'literature_informed' as const,
      constructor_state: 'proposal_only' as const, verbs: [
        { ...PROGRAM.verbs[0]!, name: 'inventory', role: 'knowledge' as const, firewall_class: 'literature_informed' as const },
        { ...PROGRAM.verbs[0]!, name: 'prepare', role: 'author' as const, firewall_class: 'literature_informed' as const },
        { ...PROGRAM.verbs[0]!, name: 'dispatch', role: 'dispatch' as const, firewall_class: 'literature_informed' as const },
      ],
    }
    const denied = mkdtempSync(join(tmpdir(), 'autotqft-operator-deny-'))
    const deniedCtx = new Context()
    deniedCtx.provide('autotqftWorker', fakeWorker(denied, operator).service)
    await deniedCtx.plugin(SystemPrompt)
    await deniedCtx.plugin(ToolRuntime, {})
    await deniedCtx.plugin(tools)
    await expect(policy.apply(deniedCtx, { mode: 'deny', slots: null, maxValidationRequests: null, allocation: '' })).rejects.toThrow('only in ask mode')
    await expect(policy.apply(deniedCtx, { mode: 'ask', slots: 2, maxValidationRequests: null, allocation: '' })).rejects.toThrow('do not apply')
    rmSync(denied, { recursive: true, force: true })

    const root = mkdtempSync(join(tmpdir(), 'autotqft-operator-ask-'))
    const ctx = new Context()
    const { service, calls } = fakeWorker(root, operator)
    ctx.provide('autotqftWorker', service)
    await ctx.plugin(SystemPrompt)
    await ctx.plugin(ToolRuntime, {})
    await ctx.plugin(tools)
    await policy.apply(ctx, { mode: 'ask', slots: null, maxValidationRequests: null, allocation: '' })
    const execute = (name: string) => ctx.tools.execute({ callId: brandString<ToolCallId>(`operator-${name}-${String(Math.random())}`), name, arguments: {}, signal: new AbortController().signal })
    for (const verb of ['inventory', 'prepare']) {
      expect((await execute(`autotqft_operator_${verb}`)).isError).not.toBe(true)
    }
    // Without an approval service the runtime turns `ask` into a denial carrying our reason: the worker is never reached.
    const dispatch = await execute('autotqft_operator_dispatch')
    expect(dispatch.isError).toBe(true)
    expect(text(dispatch)).toContain('autoTQFT dispatch starts a role session')
    expect(calls.map(c => c[0])).toEqual(['operator.inventory', 'operator.prepare'])
    expect(ctx.autotqftPolicy.budget).toMatchObject({ proposal_slots_used: 0, validation_requests: 0 })
    rmSync(root, { recursive: true, force: true })
  })
})
