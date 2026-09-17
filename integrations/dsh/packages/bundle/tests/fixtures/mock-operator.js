/** Keyless operator transport control: inventory, one prepared transition, one approval-gated dispatch. Not a research decision. */
import { LlmAdapter, ToolCallId } from '@deepseek-ai/dsh-llm'

class OperatorMock extends LlmAdapter {
  step = 0

  async resolveModel(provider, model) { return { provider, id: model, name: model } }

  async *stream(options) {
    const values = options.messages.flatMap(message => message.content
      .filter(block => block.type === 'tool-result')
      .flatMap(block => block.content.filter(b => b.type === 'text').map(b => b.text)))
      .flatMap(text => { try { return [JSON.parse(text)] } catch { return [] } })
    const calls = []
    const call = (verb, args) => calls.push([`autotqft_operator_${verb}`, args])
    const names = new Set((options.tools ?? []).map(tool => tool.name))
    if (!names.has('autotqft_operator_describe') && names.has('autotqft_finite_symmetry_propose')) {
      // The same keyless adapter serves the role the operator dispatched: one
      // proposal and one validation request, then a final report. Transport only.
      const candidate = values.flatMap(v => v.candidates ?? []).find(c => typeof c.candidate_record_id === 'string')
      const step = this.step++
      if (step === 0) calls.push(['autotqft_finite_symmetry_propose', { slots: 1 }])
      else if (step === 1 && candidate) calls.push(['autotqft_finite_symmetry_validate', { candidate_record_id: candidate.candidate_record_id }])
      else {
        yield { type: 'block-start', index: 0, blockType: 'text' }
        yield { type: 'text-delta', index: 0, text: 'DISPATCHED_ROLE_SMOKE complete; typed outcomes are in the worker ledger.' }
        yield { type: 'block-end', index: 0, block: { type: 'text', text: 'Dispatched role transport complete.' } }
        yield { type: 'usage', usage: { inputTokens: 1, outputTokens: 1 } }
        yield { type: 'finish', reason: { kind: 'stop' } }
        return
      }
      for (const [index, [name, args]] of calls.entries()) {
        const id = ToolCallId(`dispatched-${this.step}-${index}`)
        const text = JSON.stringify(args)
        yield { type: 'block-start', index, blockType: 'tool-call' }
        yield { type: 'tool-call-delta', index, id, name, argumentsDelta: text }
        yield { type: 'block-end', index, block: { type: 'tool-call', id, name, arguments: text } }
      }
      yield { type: 'usage', usage: { inputTokens: 1, outputTokens: 1 } }
      yield { type: 'finish', reason: { kind: 'tool-calls' } }
      return
    }
    switch (this.step++) {
      case 0:
        call('describe', {})
        call('inventory', { count: 50 })
        calls.push(['autotqft_finite_symmetry_propose', { slots: 1 }])
        break
      case 1:
        if (!values.some(v => v.role === 'operator' && Array.isArray(v.briefs))) throw new Error('Missing operator description')
        if (!values.some(v => Array.isArray(v.rows))) throw new Error('Missing inventory page')
        call('prepare', { transition: 'category_search', program: 'finite-symmetry', slots: 1 })
        break
      case 2:
        if (!values.some(v => v.prepared?.ordinal === 1 && v.prepared?.transition === 'category_search')) throw new Error('Missing prepared record')
        call('dispatch', { prepared: 1 })
        break
      case 3: {
        const dispatched = values.find(v => v.dispatch?.ordinal === 1)
        if (dispatched) call('status', { dispatch: 1 })
        break
      }
      default:
        yield { type: 'block-start', index: 0, blockType: 'text' }
        yield { type: 'text-delta', index: 0, text: values.some(v => v.dispatch?.ordinal === 1)
          ? 'OPERATOR_SMOKE dispatched=1 ' + JSON.stringify(values.find(v => v.status?.dispatch === 1)?.status ?? null)
          : 'OPERATOR_SMOKE dispatch_not_allowed' }
        yield { type: 'block-end', index: 0, block: { type: 'text', text: 'Operator transport control complete.' } }
        yield { type: 'usage', usage: { inputTokens: 1, outputTokens: 1 } }
        yield { type: 'finish', reason: { kind: 'stop' } }
        return
    }
    for (const [index, [name, args]] of calls.entries()) {
      const id = ToolCallId(`operator-${this.step}-${index}`)
      const text = JSON.stringify(args)
      yield { type: 'block-start', index, blockType: 'tool-call' }
      yield { type: 'tool-call-delta', index, id, name, argumentsDelta: text }
      yield { type: 'block-end', index, block: { type: 'tool-call', id, name, arguments: text } }
    }
    yield { type: 'usage', usage: { inputTokens: 1, outputTokens: 1 } }
    yield { type: 'finish', reason: { kind: 'tool-calls' } }
  }
}

export const name = 'autotqft-mock-operator'
export const inject = ['llm']
export function apply(ctx) { ctx.llm.registerAdapter(['autotqft-mock'], new OperatorMock()) }
