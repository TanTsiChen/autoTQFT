/** Native session recovery control; no scientific assertion. */
import { LlmAdapter, ToolCallId } from '@deepseek-ai/dsh-llm'

class ResumeMock extends LlmAdapter {
  step = 0
  async resolveModel(provider, model) { return { provider, id: model, name: model } }
  async *stream(options) {
    const values = options.messages.flatMap(m => m.content.filter(b => b.type === 'tool-result')
      .flatMap(b => b.content.filter(c => c.type === 'text').map(c => c.text)))
      .flatMap(text => { try { return [JSON.parse(text)] } catch { return [] } })
    const calls = []
    const call = (verb, args) => calls.push([`autotqft_lattice_proposal_${verb}`, args])
    const continued = process.env.AUTOTQFT_MOCK_RESUME === '1'
    const step = this.step++
    if (!continued) {
      if (step === 0) {
        call('write', { name: 'unfinished.md', text: 'Original unfinished reasoning.', freeze: true })
        call('write', { name: 'calculation.txt', text: 'print("retained calculation, execute once")' })
      } else if (step === 1) call('calculate', { code: 'calculation.txt', seconds: 5 })
      else throw new Error('Simulated connection interruption after completed tool calls')
    } else if (step === 0) {
      if (!values.some(v => v.operation === 'proposal_calculation' && v.status === 'completed'))
        throw new Error('Native recovery lost the prior calculation in model context')
      call('read', { resource: 'drafts/unfinished.md' })
      call('read', { resource: 'research/0002/record.json' })
    } else if (step === 1) {
      if (!values.some(v => v.resource === 'drafts/unfinished.md' && v.text === 'Original unfinished reasoning.'))
        throw new Error('Native recovery lost the original draft')
      call('research_decision', { decision: 'complete_episode', reason: 'Recovered original context and completed tools.',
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
export const inject = ['llm']
export function apply(ctx) { ctx.llm.registerAdapter(['autotqft-mock'], new ResumeMock()) }
