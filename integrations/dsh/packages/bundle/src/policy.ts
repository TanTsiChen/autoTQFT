/**
 * Native firewall and budget: restricts the visible tool set to the served
 * programs' allowlists, denies everything else on `tools/pre-execute`, makes
 * the denial monotonic with `ctx.tools.guard()`, and charges `validate` calls
 * against a per-run budget checkpointed to the run root.
 * @module @autotqft/dsh-bundle/policy
 */

import { createHash } from 'node:crypto'
import { existsSync, mkdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs'
import { basename, join } from 'node:path'
import type { Context } from '@deepseek-ai/cordis'
import z from '@deepseek-ai/schemastery'
import { defineTool } from '@deepseek-ai/dsh-tools'
import type { PreToolDecision, ToolExecution, ToolResult } from '@deepseek-ai/dsh-tools'
import type {} from '@deepseek-ai/dsh-tools'
import type {} from '@deepseek-ai/dsh-agent'
import type {} from './worker.js'
import { toolName } from './protocol.js'
import { SHARED_TOOLS, OPERATION_TOOL } from './tools.js'
import { isOperation } from './worker.js'

export const name = 'autotqft-policy'
export const inject = ['autotqftWorker', 'tools']

/** Plugin config. `deny` is the accounted-run posture; `ask` routes validation through approval (web profile). */
export interface Config {
  mode: 'deny' | 'ask'
  /** Proposal slots this run may fill (the task's slot count); `null` falls back to the largest `slots` maximum a propose verb declares. */
  slots: number | null
  /** Validation requests allowed per run; `null` means one per proposal slot (PRD section 9). */
  maxValidationRequests: number | null
  /** Path of an `autotqft-dsh-allocation@v1` document splitting the slots between deterministic enumeration and model selection; empty means no split. */
  allocation: string
}

export const Config: z<Config> = z.object({
  mode: z.union(['deny', 'ask']).default('deny'),
  slots: z.union([z.number().min(1), z.const(null)]).default(null),
  maxValidationRequests: z.union([z.number().min(0), z.const(null)]).default(null),
  allocation: z.string().default(''),
})

/** The per-method proposal split an allocation controller wrote (ADR 0051 D3); the policy only enforces it. */
export interface Allocation {
  file: string
  sha256: string
  controller: string
  program: string
  deterministic_slots: number
  model_slots: number
  changed: boolean
}

/** Read and check one allocation document; a malformed document fails the composition loud. */
export function readAllocation(path: string, program: string, slots: number): Allocation {
  const raw = readFileSync(path)
  const document = JSON.parse(raw.toString('utf8')) as { schema?: unknown; controller?: unknown; program?: unknown; slots_per_run?: unknown; changed?: unknown; allocation?: { deterministic_slots?: unknown; model_slots?: unknown } }
  const split = document.allocation ?? {}
  const deterministic = split.deterministic_slots
  const model = split.model_slots
  if (document.schema !== 'autotqft-dsh-allocation@v1' || typeof document.controller !== 'string') throw new Error(`autotqft policy: ${path} is not an autotqft-dsh-allocation@v1 document`)
  if (document.program !== program) throw new Error(`autotqft policy: allocation is for program ${String(document.program)}, this session serves ${program}`)
  if (typeof deterministic !== 'number' || typeof model !== 'number' || !Number.isInteger(deterministic) || !Number.isInteger(model) || deterministic < 1 || model < 0) throw new Error('autotqft policy: allocation slots must be integers with a deterministic floor of at least one')
  if (deterministic + model !== slots) throw new Error(`autotqft policy: allocation splits ${String(deterministic + model)} slots but this run has ${String(slots)}`)
  return { file: basename(path), sha256: createHash('sha256').update(raw).digest('hex'), controller: document.controller, program, deterministic_slots: deterministic, model_slots: model, changed: document.changed === true }
}

/** A propose call is model selection when any argument is a non-empty array (matrix codes, parameter codes, pairs); an omitted or empty list is deterministic enumeration, as the worker reads it. */
export function proposalMethod(args: unknown): 'deterministic' | 'model' {
  if (args === null || typeof args !== 'object') return 'deterministic'
  return Object.values(args as Record<string, unknown>).some(value => Array.isArray(value) && value.length > 0) ? 'model' : 'deterministic'
}

/** One validation request the budget refused, kept so the manifest can list it. */
export interface DeniedValidation {
  tool: string
  candidate_record_id: string | null
}

/** Budget counters, checkpointed after every change; never resumed. */
export interface BudgetState {
  proposal_slots_used: number
  proposal_denials: number
  deterministic_slots_used: number
  model_slots_used: number
  validation_requests: number
  validation_denials: number
  policy_denials: number
  canary_denied: boolean
  denied_validations: DeniedValidation[]
}

export const CANARY_TOOL = 'autotqft_policy_canary'

/** Firewall classes ordered from most to least restricted; a verb may not exceed its program. */
const FIREWALL_RANK: Record<string, number> = { none: 0, source_blind: 1, target_blind: 1, prepared_context: 1, literature_informed: 2, target_aware: 2, external_rows: 3 }

/** Register restriction, guard, pre-execute policy, and budget checkpointing. */
export async function apply(ctx: Context, config: Config): Promise<void> {
  const worker = ctx.autotqftWorker
  await worker.ready
  const lattice = worker.programs.some(p => p.coordinate === 'lattice')
  const numerical = worker.programs.some(p => p.coordinate === 'numerical')
  const comparison = worker.programs.some(p => p.coordinate === 'comparison')
  const checking = worker.programs.some(p => p.coordinate === 'check')
  const operating = worker.programs.some(p => p.coordinate === 'operator')
  if (checking && (worker.programs.length !== 1 || worker.config.program !== 'proposal-check')) {
    throw new Error('proposal checks must run as their own role, never in a program union')
  }
  if (operating && (worker.programs.length !== 1 || worker.config.program !== 'operator')) {
    throw new Error('the operator must run as its own role, never in a program union')
  }
  // Dispatch starts a role session; only the approval panel may allow it, so the
  // operator never composes in the accounted deny-mode surface.
  if (operating && config.mode !== 'ask') {
    throw new Error('the operator composes only in ask mode: every dispatch needs a human approval')
  }
  if (lattice && (worker.programs.length !== 1 || worker.config.program !== 'lattice-proposal')) {
    throw new Error('lattice proposal must run as its own role, never in a program union')
  }
  if (numerical && (worker.programs.length !== 1 || worker.config.program !== 'numerical-study')) {
    throw new Error('numerical study must run as its own role, never in a program union')
  }
  if (comparison && (worker.programs.length !== 1 || worker.config.program !== 'target-comparison')) {
    throw new Error('target comparison must run as its own role, never in a program union')
  }
  if ((lattice || numerical || comparison || checking || operating) && (config.slots != null || config.maxValidationRequests != null || (config.allocation ?? '') !== '')) {
    throw new Error('category proposal slots, validation budgets and allocations do not apply to lattice authoring, numerical study, target comparison or the operator')
  }
  const allowed = new Set<string>(SHARED_TOOLS)
  const validateTools = new Set<string>()
  const dispatchTools = new Set<string>()
  const proposeTools = new Set<string>()
  const overClass = new Map<string, string>()
  let verbMax = 0
  for (const program of worker.programs) {
    for (const tool of program.allowed_dsh_tools) allowed.add(tool)
    for (const verb of program.verbs) {
      const tool = toolName(program.name, verb.name)
      // A verb whose firewall class exceeds its program's class is never visible
      // and always denied (PRD section 9); `none` is below every program class.
      if (FIREWALL_RANK[verb.firewall_class] > FIREWALL_RANK[program.firewall_class] ||
          (numerical && !['none', 'target_blind', 'prepared_context'].includes(verb.firewall_class)) ||
          (comparison && !['none', 'target_aware'].includes(verb.firewall_class))) {
        overClass.set(tool, `verb ${verb.name} has firewall class ${verb.firewall_class} above program class ${program.firewall_class}`)
        continue
      }
      allowed.add(tool)
      if (verb.role === 'validate') validateTools.add(tool)
      if (verb.role === 'dispatch') dispatchTools.add(tool)
      if (verb.role === 'propose' && !lattice && !numerical && !comparison && !checking && !operating) {
        proposeTools.add(tool)
        const max = (verb.parameters.properties as Record<string, { maximum?: number }> | undefined)?.slots?.maximum
        if (typeof max === 'number') verbMax = Math.max(verbMax, max)
      }
    }
  }
  // The run's proposal budget is the task's slot count; a propose call may
  // not exceed what is left, and validation defaults to one per slot.
  const slots = config.slots ?? verbMax
  const allocation = config.allocation === '' ? null : readAllocation(config.allocation, worker.config.program, slots)
  const budget: BudgetState = { proposal_slots_used: 0, proposal_denials: 0, deterministic_slots_used: 0, model_slots_used: 0, validation_requests: 0, validation_denials: 0, policy_denials: 0, canary_denied: false, denied_validations: [] }
  const maxValidations = config.maxValidationRequests ?? slots
  const budgetPath = join(worker.config.runRoot, 'policy/budget.json')
  const restored = worker.config.runRoot !== '' && existsSync(budgetPath) ? JSON.parse(readFileSync(budgetPath, 'utf8')) : null
  if (restored !== null) {
    if (restored.max_validation_requests !== maxValidations || restored.slots !== slots || JSON.stringify(restored.allocation) !== JSON.stringify(allocation))
      throw new Error('Reconnecting policy must preserve the existing allocation')
    for (const key of Object.keys(budget) as Array<keyof BudgetState>) {
      Object.assign(budget, { [key]: restored[key] })
    }
  }
  const admitted = new Map<string, { method: 'deterministic' | 'model'; requested: number }>(restored?.pending_proposals ?? [])
  const admittedValidations = new Set<string>(restored?.pending_validations ?? [])
  // A prior connection can reserve allocation and exit before admission.
  // The new connection fences that caller before clearing unsubmitted work.
  for (const id of admitted.keys()) if (worker.wasAdmitted?.(id) === false) admitted.delete(id)
  for (const id of admittedValidations) if (worker.wasAdmitted?.(id) === false) admittedValidations.delete(id)
  const checkpoint = (): void => {
    const root = worker.config.runRoot
    if (root === '') return
    mkdirSync(join(root, 'policy'), { recursive: true })
    writeFileSync(join(root, 'policy', 'budget.json.tmp'), JSON.stringify({ ...budget, pending_proposals: [...admitted], pending_validations: [...admittedValidations], max_validation_requests: maxValidations, slots, verb_slot_maximum: verbMax, allocation }, null, 1) + '\n')
    renameSync(join(root, 'policy', 'budget.json.tmp'), join(root, 'policy', 'budget.json'))
  }
  // A propose call is admitted against the remaining budget before it runs
  // and charged after it returns for the candidates the worker actually
  // wrote; a refused or failed call charges nothing, so a malformed attempt
  // never spends the run's slots.
  // Slots charged by one admitted propose call: a verb that declares
  // `slots_charged` (method-development experiments, whatever their class)
  // is charged that count; otherwise the written candidates are charged.
  const candidatesIn = (result: ToolResult): number | null => {
    const text = result.content.map(block => (block.type === 'text' ? block.text : '')).join('')
    try {
      const parsed = JSON.parse(text) as { slots_charged?: unknown; candidates?: Array<{ candidate_record_id?: unknown }> }
      if (typeof parsed.slots_charged === 'number' && Number.isInteger(parsed.slots_charged) && parsed.slots_charged >= 0) return parsed.slots_charged
      return Array.isArray(parsed.candidates) ? parsed.candidates.filter(c => typeof c.candidate_record_id === 'string').length : null
    } catch {
      return null
    }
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
  const key = (id: string): string => worker.operationId?.(id) ?? id
  ctx.on('tools/pre-execute', async (exec, next): Promise<PreToolDecision> => {
    const reason = reasonFor(exec)
    if (reason !== undefined) {
      budget.policy_denials += 1
      if (exec.name === CANARY_TOOL) budget.canary_denied = true
      checkpoint()
      return { kind: 'deny', reason }
    }
    if (worker.busy && exec.name !== OPERATION_TOOL) return { kind: 'deny', reason: 'unresolved: Worker is busy; observe the existing operation. No new computation was admitted.' }
    if (proposeTools.has(exec.name)) {
      const requested = (exec.arguments as { slots?: unknown } | undefined)?.slots
      const count = typeof requested === 'number' && Number.isInteger(requested) && requested > 0 ? requested : 1
      if (budget.proposal_slots_used + [...admitted.values()].reduce((sum, entry) => sum + entry.requested, 0) + count > slots) {
        budget.proposal_denials += 1
        checkpoint()
        return { kind: 'deny', reason: `budget_exhausted: ${String(slots)} proposal slots allowed in this run, ${String(slots - budget.proposal_slots_used)} left` }
      }
      const method = proposalMethod(exec.arguments)
      if (allocation !== null) {
        const share = method === 'model' ? allocation.model_slots : allocation.deterministic_slots
        const reserved = [...admitted.values()].filter(entry => entry.method === method).reduce((sum, entry) => sum + entry.requested, 0)
        const used = method === 'model' ? budget.model_slots_used : budget.deterministic_slots_used
        if (used + reserved + count > share) {
          budget.proposal_denials += 1
          checkpoint()
          return { kind: 'deny', reason: `budget_exhausted: the allocation gives ${method} proposals ${String(share)} of ${String(slots)} slots in this run, ${String(share - used)} left` }
        }
      }
      admitted.set(key(String(exec.callId)), { method, requested: count })
      checkpoint()
    }
    if (validateTools.has(exec.name)) {
      if (budget.validation_requests + admittedValidations.size >= maxValidations) {
        budget.validation_denials += 1
        const candidate = (exec.arguments as { candidate_record_id?: unknown } | undefined)?.candidate_record_id
        budget.denied_validations.push({ tool: exec.name, candidate_record_id: typeof candidate === 'string' ? candidate : null })
        checkpoint()
        return { kind: 'deny', reason: `budget_exhausted: ${String(maxValidations)} validation requests allowed in this run` }
      }
      admittedValidations.add(key(String(exec.callId)))
      checkpoint()
      if (config.mode === 'ask') return { kind: 'ask', reason: 'autoTQFT validation spends exact-verifier CPU' }
    }
    // A dispatch is never admitted silently: the human's Allow is the decision.
    if (dispatchTools.has(exec.name)) {
      if (config.mode !== 'ask') return { kind: 'deny', reason: 'autoTQFT dispatch requires the approval panel (ask mode)' }
      return { kind: 'ask', reason: 'autoTQFT dispatch starts a role session in tmux with real model and compute spend' }
    }
    return next()
  })
  const settle = (id: string, value: unknown, error: boolean): void => {
    if (admittedValidations.delete(id)) {
      if (worker.wasAdmitted?.(id) !== false) budget.validation_requests += 1
      checkpoint()
    }
    const charge = admitted.get(id)
    if (charge === undefined) return
    admitted.delete(id)
    if (error) { checkpoint(); return }
    const written = candidatesIn({ content: [{ type: 'text', text: JSON.stringify(value) }] } as ToolResult)
    const count = Math.min(charge.requested, written ?? charge.requested)
    budget.proposal_slots_used += count
    if (charge.method === 'model') budget.model_slots_used += count
    else budget.deterministic_slots_used += count
    checkpoint()
  }
  const unsubscribe = worker.onSettled?.(settle)
  if (unsubscribe !== undefined) ctx.effect(() => unsubscribe)
  ctx.on('tools/result', (exec, result) => {
    const id = key(String(exec.callId))
    let value: unknown
    try { value = JSON.parse(result.content.filter(block => block.type === 'text').map(block => block.text).join('')) } catch { value = undefined }
    if (isOperation(value) || worker.hasPendingOperation?.(id)) return // Actual completion, not acknowledgement, settles the allocation.
    settle(id, value, result.isError === true)
  })
  ctx.provide('autotqftPolicy', { budget, maxValidations, slots, allowed, allocation })
  checkpoint()
}

declare module '@deepseek-ai/cordis' {
  interface Context {
    autotqftPolicy: { budget: BudgetState; maxValidations: number; slots: number; allowed: ReadonlySet<string>; allocation: Allocation | null }
  }
}
