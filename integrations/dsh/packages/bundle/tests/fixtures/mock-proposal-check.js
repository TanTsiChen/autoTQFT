/** Scripted independent-check revision transport, not an actual LLM claim. */
import { LlmAdapter, ToolCallId } from '@deepseek-ai/dsh-llm'

class ProposalCheckMock extends LlmAdapter {
  step = 0
  async resolveModel(provider, model) { return { provider, id: model, name: model } }
  async *stream(options) {
    const values = options.messages.flatMap(m => m.content.filter(b => b.type === 'tool-result')
      .flatMap(b => b.content.filter(c => c.type === 'text').map(c => c.text)))
      .flatMap(text => { try { return [JSON.parse(text)] } catch { return [] } })
    const read = resource => values.find(v => v.resource === resource && typeof v.text === 'string')?.text
    const calls = []
    const call = (verb, args) => calls.push([`autotqft_lattice_proposal_${verb}`, args])
    const previous = values.find(v => v.predecessor)?.predecessor
    switch (this.step++) {
      case 0:
        call('describe', {})
        calls.push(['skill', { name: 'program-lattice-proposal' }])
        for (const resource of ['inputs/proposal-model.json', 'inputs/proposal-source.md', 'inputs/check-0001.json'])
          call('read', { resource, characters: 200000 })
        break
      case 1:
        if (previous?.feedback_stage !== 'proposal_checks') throw new Error('Missing proposal-check predecessor')
        if (JSON.parse(read('inputs/check-0001.json')).checks[0].status !== 'failed') throw new Error('Missing action failure')
        call('respond', { revision: 'previous', decision: 'continue', reason: 'Missing check citation must fail.', feedback_resources: [] })
        calls.push(['autotqft_numerical_study_run', { experiment_id: 'p0001' }], ['autotqft_target_comparison_assess', {}])
        break
      case 2: {
        const model = JSON.parse(read('inputs/proposal-model.json'))
        model.terms.at(-1).coefficient = 3
        call('write', { name: 'corrected.json', text: JSON.stringify(model) })
        call('check', { model: 'corrected.json' })
        break
      }
      case 3:
        if (!values.some(v => v.status === 'definition_valid')) throw new Error('Missing repaired definition')
        call('propose', { model: 'corrected.json', source: previous.source_resource, predecessor: 'previous',
          change_reason: 'Repair the independently detected transcription error against the unchanged formula.',
          assembly_notes: ['Scripted transport control; a fresh independent action check is still required.'] })
        break
      case 4:
        if (!values.some(v => v.revision === 'r0001' && v.status === 'definition_valid_proposal')) throw new Error('Missing retained revision')
        call('respond', { revision: 'previous', decision: 'revise', successor_revision: 'r0001',
          reason: 'Restore the density coefficient to 3 in the explicitly selected successor; fresh checking is required.',
          feedback_resources: previous.required_feedback })
        call('respond', { revision: 'r0001', decision: 'continue', reason: 'The old check must not apply to changed model bytes.',
          feedback_resources: previous.required_feedback })
        break
      default:
        yield { type: 'block-start', index: 0, blockType: 'text' }
        yield { type: 'text-delta', index: 0, text: 'Retained revision needs a fresh independent check; no phase assessment.' }
        yield { type: 'block-end', index: 0, block: { type: 'text', text: 'Scripted control complete.' } }
        yield { type: 'usage', usage: { inputTokens: 1, outputTokens: 1 } }
        yield { type: 'finish', reason: { kind: 'stop' } }
        return
    }
    for (const [index, [name, args]] of calls.entries()) {
      const id = ToolCallId(`proposal-check-${this.step}-${index}`); const text = JSON.stringify(args)
      yield { type: 'block-start', index, blockType: 'tool-call' }
      yield { type: 'tool-call-delta', index, id, name, argumentsDelta: text }
      yield { type: 'block-end', index, block: { type: 'tool-call', id, name, arguments: text } }
    }
    yield { type: 'usage', usage: { inputTokens: 1, outputTokens: 1 } }
    yield { type: 'finish', reason: { kind: 'tool-calls' } }
  }
}

export const name = 'autotqft-mock-proposal-check'
export const inject = ['llm']
export function apply(ctx) { ctx.llm.registerAdapter(['autotqft-mock'], new ProposalCheckMock()) }
