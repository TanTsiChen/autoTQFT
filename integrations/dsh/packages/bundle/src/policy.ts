/**
 * Native firewall and budget: restricts the visible tool set to the served
 * programs' allowlists, denies everything else on `tools/pre-execute`, makes
 * the denial monotonic with `ctx.tools.guard()`, and charges `validate` calls
 * against a per-run budget checkpointed to the run root.
 * @module @autotqft/dsh-bundle/policy
 */

import { mkdirSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import type { Context } from '@deepseek-ai/cordis'
import z from '@deepseek-ai/schemastery'
import { defineTool } from '@deepseek-ai/dsh-tools'
import type { PreToolDecision, ToolExecution } from '@deepseek-ai/dsh-tools'
import type {} from '@deepseek-ai/dsh-tools'
import type {} from '@deepseek-ai/dsh-agent'
import type {} from './worker.js'
import { toolName } from './protocol.js'
import { LIST_PROGRAMS_TOOL } from './tools.js'

export const name = 'autotqft-policy'
export const inject = ['autotqftWorker', 'tools']

/** Plugin config. `deny` is the accounted-run posture; `ask` routes validation through approval (web profile). */
export interface Config {
  mode: 'deny' | 'ask'
  /** Validation requests allowed per run; `null` means one per proposal slot as the worker reports. */
  maxValidationRequests: number | null
}

export const Config: z<Config> = z.object({
  mode: z.union(['deny', 'ask']).default('deny'),
  maxValidationRequests: z.union([z.number().min(0), z.const(null)]).default(null),
})

/** One validation request the budget refused, kept so the manifest can list it. */
export interface DeniedValidation {
  tool: string
  candidate_record_id: string | null
}

/** Budget counters, checkpointed after every change; never resumed. */
export interface BudgetState {
  validation_requests: number
  validation_denials: number
  policy_denials: number
  canary_denied: boolean
  denied_validations: DeniedValidation[]
}

export const CANARY_TOOL = 'autotqft_policy_canary'

/** Firewall classes ordered from most to least restricted; a verb may not exceed its program. */
const FIREWALL_RANK: Record<string, number> = { none: 0, source_blind: 1, literature_informed: 2, external_rows: 3 }

/** Register restriction, guard, pre-execute policy, and budget checkpointing. */
export async function apply(ctx: Context, config: Config): Promise<void> {
  const worker = ctx.autotqftWorker
  await worker.ready
  const allowed = new Set<string>([LIST_PROGRAMS_TOOL])
  const validateTools = new Set<string>()
  const overClass = new Map<string, string>()
  let slots = 0
  for (const program of worker.programs) {
    for (const tool of program.allowed_dsh_tools) allowed.add(tool)
    for (const verb of program.verbs) {
      const tool = toolName(program.name, verb.name)
      // A verb whose firewall class exceeds its program's class is never visible
      // and always denied (PRD section 9); `none` is below every program class.
      if (FIREWALL_RANK[verb.firewall_class] > FIREWALL_RANK[program.firewall_class]) {
        overClass.set(tool, `verb ${verb.name} has firewall class ${verb.firewall_class} above program class ${program.firewall_class}`)
        continue
      }
      allowed.add(tool)
      if (verb.role === 'validate') validateTools.add(tool)
      if (verb.role === 'propose') {
        const max = (verb.parameters.properties as Record<string, { maximum?: number }> | undefined)?.slots?.maximum
        if (typeof max === 'number') slots = Math.max(slots, max)
      }
    }
  }
  const budget: BudgetState = { validation_requests: 0, validation_denials: 0, policy_denials: 0, canary_denied: false, denied_validations: [] }
  const maxValidations = config.maxValidationRequests ?? slots
  const checkpoint = (): void => {
    const root = worker.config.runRoot
    if (root === '') return
    mkdirSync(join(root, 'policy'), { recursive: true })
    writeFileSync(join(root, 'policy', 'budget.json'), JSON.stringify({ ...budget, max_validation_requests: maxValidations, slots }, null, 1) + '\n')
  }
  const reasonFor = (exec: Readonly<ToolExecution>): string | undefined => {
    if (exec.name === CANARY_TOOL) return 'canary: policy active'
    const over = overClass.get(exec.name)
    if (over !== undefined) return over
    if (!allowed.has(exec.name)) return `tool ${exec.name} is outside the program allowlist`
    return undefined
  }
  // The canary is a real registered tool that the guard always denies; the run
  // surface executes it before the task and refuses to start without a denial.
  ctx.tools.register(defineTool({
    name: CANARY_TOOL,
    description: 'autoTQFT policy canary: always denied; never call it.',
    parameters: {},
    output: { schema: { type: 'string' }, render: (_args, value) => [{ type: 'text', text: value }] },
    async execute() { return 'canary executed: policy is NOT active' },
  }))
  // A restriction is scope-local by design: apply it to every agent this
  // process creates, so the model never sees a tool outside the allowlist.
  ctx.on('agent/session-start', ({ agent }) => {
    agent.ctx.tools.restrict({ allow: [...allowed] })
  })
  ctx.tools.guard(exec => {
    const reason = reasonFor(exec)
    if (reason !== undefined) {
      budget.policy_denials += 1
      if (exec.name === CANARY_TOOL) budget.canary_denied = true
      checkpoint()
    }
    return reason
  })
  ctx.on('tools/pre-execute', async (exec, next): Promise<PreToolDecision> => {
    const reason = reasonFor(exec)
    if (reason !== undefined) {
      budget.policy_denials += 1
      if (exec.name === CANARY_TOOL) budget.canary_denied = true
      checkpoint()
      return { kind: 'deny', reason }
    }
    if (validateTools.has(exec.name)) {
      if (budget.validation_requests >= maxValidations) {
        budget.validation_denials += 1
        const candidate = (exec.arguments as { candidate_record_id?: unknown } | undefined)?.candidate_record_id
        budget.denied_validations.push({ tool: exec.name, candidate_record_id: typeof candidate === 'string' ? candidate : null })
        checkpoint()
        return { kind: 'deny', reason: `budget_exhausted: ${String(maxValidations)} validation requests allowed in this run` }
      }
      budget.validation_requests += 1
      checkpoint()
      if (config.mode === 'ask') return { kind: 'ask', reason: 'autoTQFT validation spends exact-verifier CPU' }
    }
    return next()
  })
  ctx.provide('autotqftPolicy', { budget, maxValidations, slots, allowed })
  checkpoint()
}

declare module '@deepseek-ai/cordis' {
  interface Context {
    autotqftPolicy: { budget: BudgetState; maxValidations: number; slots: number; allowed: ReadonlySet<string> }
  }
}
