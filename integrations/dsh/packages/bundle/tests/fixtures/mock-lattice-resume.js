/** Native session recovery control; no scientific assertion. */
import { LlmAdapter, ToolCallId } from '@deepseek-ai/dsh-llm'
import { readFileSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'

class ResumeMock extends LlmAdapter {
  step = 0
  async resolveModel(provider, model) { return { provider, id: model, name: model } }
  async *stream(options) {
    const texts = options.messages.flatMap(m => m.content.filter(b => b.type === 'tool-result')
      .flatMap(b => b.content.filter(c => c.type === 'text').map(c => c.text)))
    const values = texts.flatMap(text => { try { return [JSON.parse(text)] } catch { return [] } })
    const calls = []
    const call = (verb, args) => calls.push([`autotqft_lattice_proposal_${verb}`, args])
    const continued = process.env.AUTOTQFT_MOCK_RESUME === '1'
    const step = this.step++
    if (process.env.AUTOTQFT_MOCK_FINAL_DECISION === '1') {
      if (continued) writeFileSync(join(process.env.AUTOTQFT_RUN_ROOT, 'unexpected-inference.txt'), 'Unexpected resumed model call')
      if (continued || step > 0) throw new Error('No model inference is needed after the committed decision')
      call('decide', { action: 'stop', stop_kind: 'complete_episode', reason: 'Completed original analytical episode.', sources: ['inputs/brief.md'] })
    } else if (!continued) {
      if (step === 0) {
        call('write', { name: 'unfinished.md', text: 'Original unfinished reasoning.', freeze: true })
        call('write', { name: 'calculation.txt', text: 'print("retained calculation, execute once")' })
      } else if (step === 1) {
        writeFileSync(join(process.env.AUTOTQFT_RUN_ROOT, 'early-checkpoint.json'),
          readFileSync(join(process.env.AUTOTQFT_RUN_ROOT, 'worker/ledger.json')))
        call('calculate', { code: 'calculation.txt', seconds: 5 })
      } else if (step === 2) call('describe', { count: 6 })
      else throw new Error('Simulated connection interruption after completed tool calls')
    } else if (step === 0) {
      if (!values.some(v => v.operation === 'proposal_calculation' && v.status === 'completed') &&
          !texts.some(text => text.includes('Controlled loss of tool acknowledgement')))
        throw new Error('Native recovery lost the prior calculation in model context')
      const firstPage = values.find(v => v.offset === 0 && v.total_resources)
      if (firstPage?.next_offset == null) throw new Error('Control needs an unfinished resource page')
      call('describe', { offset: firstPage.next_offset, count: 50 })
      call('read', { resource: 'drafts/unfinished.md' })
      call('read', { resource: 'research/0002/record.json' })
    } else if (step === 1) {
      const pages = values.filter(v => v.total_resources)
      const catalogue = pages.flatMap(page => page.resources.map(ref => ref.resource))
      if (pages.at(-1).next_offset !== null || new Set(catalogue).size !== pages[0].total_resources ||
          catalogue.length !== pages[0].total_resources)
        throw new Error('Native recovery changed the resource order and lost catalogue entries')
      if (!values.some(v => v.resource === 'drafts/unfinished.md' && v.text === 'Original unfinished reasoning.'))
        throw new Error('Native recovery lost the original draft')
      call('decide', { action: 'stop', stop_kind: 'complete_episode', reason: 'Recovered original context and completed tools.',
        sources: ['research/0001/record.json', 'research/0002/record.json'] })
    } else {
      yield { type: 'block-start', index: 0, blockType: 'text' }
      yield { type: 'text-delta', index: 0, text: 'Recovery control complete.' }
      yield { type: 'block-end', index: 0, block: { type: 'text', text: 'Recovery control complete.' } }
      yield { type: 'finish', reason: { kind: 'stop' } }
      return
    }
    for (const [index, [name, args]] of calls.entries()) {
      const id = ToolCallId(`resume-${continued}-${step}-${index}`), text = JSON.stringify(args)
      yield { type: 'block-start', index, blockType: 'tool-call' }
      yield { type: 'tool-call-delta', index, id, name, argumentsDelta: text }
      yield { type: 'block-end', index, block: { type: 'tool-call', id, name, arguments: text } }
    }
    yield { type: 'finish', reason: { kind: 'tool-calls' } }
  }
}
export const name = 'autotqft-mock-lattice-resume'
export const inject = ['llm', 'autotqftWorker']
export async function apply(ctx) {
  await ctx.autotqftWorker.ready
  if (process.env.AUTOTQFT_MOCK_DROP_ACK === '1' && process.env.AUTOTQFT_MOCK_RESUME !== '1') {
    const invoke = ctx.autotqftWorker.invoke.bind(ctx.autotqftWorker)
    ctx.autotqftWorker.invoke = async (...args) => {
      const result = await invoke(...args)
      if (args[0] === (process.env.AUTOTQFT_MOCK_FINAL_DECISION === '1' ? 'lattice-proposal.decide' : 'lattice-proposal.calculate'))
        throw new Error('Controlled loss of tool acknowledgement after the worker committed its result')
      return result
    }
  }
  ctx.llm.registerAdapter(['autotqft-mock'], new ResumeMock())
}
