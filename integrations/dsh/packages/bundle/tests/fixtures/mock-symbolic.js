/** Scripted context and RPC control; not an LLM research episode. */
import { LlmAdapter, ReasoningEffortId, ToolCallId } from '@deepseek-ai/dsh-llm'

const MAX = ReasoningEffortId('max')

class SymbolicMock extends LlmAdapter {
  step = 0
  async resolveModel(provider, model) {
    return { provider, id: model, name: model,
      reasoning: { efforts: [{ id: MAX, name: 'Max' }], defaultEffort: MAX } }
  }
  async *stream(options) {
    const values = options.messages.flatMap(m => m.content.filter(b => b.type === 'tool-result')
      .flatMap(b => b.content.filter(c => c.type === 'text').map(c => c.text)))
      .flatMap(text => { try { return [JSON.parse(text)] } catch { return [] } })
    const calls = []
    const call = (verb, args) => calls.push([`autotqft_symbolic_study_${verb}`, args])
    const step = this.step++
    if (step === 0) {
      call('describe', {})
      calls.push(['skill', { name: 'program-symbolic-study' }])
    } else if (step === 1) {
      const description = values.find(v => v.context_mode)
      if (!description) throw new Error('Missing prepared symbolic context')
      for (const ref of description.resources) call('read', { resource: ref.resource })
      call('write', { name: 'probe.txt', text: 'println("{\\"status\\":\\"relations_hold\\"}")' })
      calls.push(['autotqft_lattice_proposal_describe', {}], ['autotqft_finite_symmetry_describe', {}],
        ['bash', { command: 'true' }], ['skill', { name: 'program-lattice-proposal' }])
      call('read', { resource: '../target-context.md' })
    } else if (step === 2) {
      call('calculate', { code: 'probe.txt', input: {}, outputs: [] })
    } else if (step === 3) {
      const result = values.find(v => v.operation === 'symbolic_calculation')
      if (!result || result.execution.status !== 'completed') throw new Error('Missing actual confined Julia calculation')
      call('read', { resource: result.files.find(r => r.resource.endsWith('/stdout.txt')).resource })
      call('freeze', { notes: 'Scripted transport control; printed status is unverified research.', checks: [] })
    } else {
      if (!values.some(v => v.operation === 'symbolic_findings' && v.checked_propositions.length === 0)) {
        throw new Error('A printed status must not become a checked proposition')
      }
      yield { type: 'block-start', index: 0, blockType: 'text' }
      yield { type: 'text-delta', index: 0, text: 'Symbolic transport control complete.' }
      yield { type: 'block-end', index: 0, block: { type: 'text', text: 'Complete.' } }
      yield { type: 'usage', usage: { inputTokens: 1, outputTokens: 1 } }
      yield { type: 'finish', reason: { kind: 'stop' } }
      return
    }
    for (const [index, [name, args]] of calls.entries()) {
      const id = ToolCallId(`symbolic-${this.step}-${index}`); const text = JSON.stringify(args)
      yield { type: 'block-start', index, blockType: 'tool-call' }
      yield { type: 'tool-call-delta', index, id, name, argumentsDelta: text }
      yield { type: 'block-end', index, block: { type: 'tool-call', id, name, arguments: text } }
    }
    yield { type: 'usage', usage: { inputTokens: 1, outputTokens: 1 } }
    yield { type: 'finish', reason: { kind: 'tool-calls' } }
  }
}

export const name = 'autotqft-mock-symbolic'
export const inject = ['llm']
export function apply(ctx) { ctx.llm.registerAdapter(['autotqft-mock'], new SymbolicMock()) }
