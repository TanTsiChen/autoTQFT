/** One ordinary-file turn over native DSH creation or continuation.
 * Scientific products and commands have separate owners. Native persistence
 * owns one growing conversation; invocation receipts contain offsets only.
 */
import type { Context } from '@deepseek-ai/cordis'
import { brandString } from '@deepseek-ai/dsh-brand'
import { installModelSelection } from '@deepseek-ai/dsh-agent'
import type {} from '@deepseek-ai/dsh-agent-default-model'
import { createUserMessage } from '@deepseek-ai/dsh-llm'
import { SessionSeq } from '@deepseek-ai/dsh-session'
import type { SessionId } from '@deepseek-ai/dsh-session'
import type {} from '@deepseek-ai/dsh-cmdline'
import type {} from '@deepseek-ai/cordis-plugin-loader'
import type {} from './run-startup.js'
import { randomUUID } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { writeRecord } from './research-records.js'

export const name = 'autotqft-files-run'
export const inject = ['agentDefaultModel', 'agents', 'sessions', 'autotqftRunStartup']

async function run(ctx: Context): Promise<number> {
  await ctx.get('loader')?.await()
  const selection = ctx.agentDefaultModel.currentSelection()
  const options = {
    agentOptions: { provider: selection.provider, model: selection.model },
    setup: (agentCtx: Context) => { installModelSelection(agentCtx, { current: selection, assembled: undefined }) },
  }
  const prior = process.env.AUTOTQFT_RESUME_RUN
  const { agent } = prior === undefined
    ? await ctx.agents.create({ ...options, sessionId: brandString<SessionId>(`files-${randomUUID()}`), meta: { cwd: process.cwd() } })
    : await ctx.agents.resume({ ...options, resumeSessionId: brandString<SessionId>(
      JSON.parse(readFileSync(join(prior, 'native-session.json'), 'utf8')).session_id) })
  await agent.whenIdle()
  const firstSeq = agent.session.seq
  const receipt = { session_id: agent.session.id, start_seq: firstSeq }
  const path = join(process.env.AUTOTQFT_RUN_ROOT!, 'native-session.json')
  writeRecord(path, JSON.stringify(receipt) + '\n', true)
  agent.followup(createUserMessage({ content: [{ type: 'text', text: ctx.autotqftRunStartup.task }], source: { kind: 'user' } }))
  await agent.whenIdle()
  await ctx.sessions.flush(agent.session)
  writeRecord(path, JSON.stringify({ ...receipt, end_seq: agent.session.seq }) + '\n')
  let completed = false, finalText = ''
  for (let seq = firstSeq; seq < agent.session.seq; seq++) {
    const event = agent.session.eventAt(SessionSeq(seq))
    if (event?.type === 'assistant/message') {
      const text = event.data.message.content.filter(block => block.type === 'text').map(block => block.text).join('')
      if (text !== '') finalText = text
    }
    if (event?.type === 'turn/end') {
      completed = event.data.reason.kind === 'completed'
      if (event.data.reason.kind === 'error')
        process.stderr.write(`dsh: ${event.data.reason.error.code}: ${event.data.reason.error.message}\n`)
    }
  }
  process.stdout.write(finalText + '\n')
  return completed ? 0 : 1
}

export function apply(ctx: Context): void {
  const exit = ctx.get('appExit')
  if (exit === undefined) throw new Error('File research requires the native launcher exit service.')
  void run(ctx).then(exit, error => {
    process.stderr.write(`File research invocation failed: ${String(error)}\n`)
    exit(1)
  })
}
