/**
 * Folds durable session events and tool results into a run ledger. The run
 * surface joins this ledger with the worker's own ledger and writes the
 * manifest last. Nothing here has scientific authority.
 * @module @autotqft/dsh-bundle/accounting
 */

import type { Context } from '@deepseek-ai/cordis'
import type { LlmFailure } from '@deepseek-ai/dsh-llm'
import type {} from '@deepseek-ai/dsh-session'
import type {} from '@deepseek-ai/dsh-tools'
import type {} from './worker.js'

export const name = 'autotqft-accounting'
export const inject = ['autotqftWorker', 'sessions', 'tools']

/** One tool call and its outcome as observed on the immutable result. */
export interface LedgerToolCall {
  ordinal: number
  tool: string
  is_error: boolean
  seconds: number
  policy_decision: 'allow' | 'deny'
}

/** Process-local ledger for the root session of this run. */
export interface RunLedger {
  assistant_messages: number
  tool_calls: LedgerToolCall[]
  turn_end_kind: string | null
  turn_end_failure?: LlmFailure | null
  event_count: number
}

declare module '@deepseek-ai/cordis' {
  interface Context {
    autotqftAccounting: RunLedger
  }
}

/** Register the listeners and provide the ledger. */
export async function apply(ctx: Context): Promise<void> {
  await ctx.autotqftWorker.ready
  const ledger: RunLedger = { assistant_messages: 0, tool_calls: [], turn_end_kind: null, event_count: 0 }
  const started = new Map<string, number>()
  ctx.on('session/event', (_session, event) => {
    ledger.event_count += 1
    if (event.type === 'assistant/message') ledger.assistant_messages += 1
    if (event.type === 'tool/call') started.set(String(event.data.callId), Date.now())
    if (event.type === 'turn/end') {
      ledger.turn_end_kind = event.data.reason.kind
      ledger.turn_end_failure = event.data.reason.kind === 'error' ? event.data.reason.error : null
    }
  })
  ctx.on('tools/result', (exec, result) => {
    const begin = started.get(String(exec.callId)) ?? Date.now()
    const text = result.content.map(block => (block.type === 'text' ? block.text : '')).join('')
    ledger.tool_calls.push({
      ordinal: ledger.tool_calls.length + 1,
      tool: exec.name,
      is_error: result.isError === true,
      seconds: (Date.now() - begin) / 1000,
      policy_decision: result.isError === true && /outside the program allowlist|budget_exhausted|investment_required|canary/.test(text) ? 'deny' : 'allow',
    })
  })
  ctx.provide('autotqftAccounting', ledger)
}
