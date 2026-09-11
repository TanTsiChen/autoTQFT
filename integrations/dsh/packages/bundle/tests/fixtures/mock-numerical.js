/** Real numerical execution with a scripted agent; no autonomous research claim. */
import { LlmAdapter, ToolCallId } from '@deepseek-ai/dsh-llm'

class NumericalMock extends LlmAdapter {
  step = 0
  frozenProbe = false
  async resolveModel(provider, model) { return { provider, id: model, name: model } }
  async *stream(options) {
    if (this.step > 50) throw new Error('Scripted numerical guide did not make progress')
    const values = options.messages.flatMap(m => m.content.filter(b => b.type === 'tool-result')
      .flatMap(b => b.content.filter(c => c.type === 'text').map(c => c.text)))
      .flatMap(text => { try { return [JSON.parse(text)] } catch { return [] } })
    const calls = []
    const call = (verb, args) => calls.push([`autotqft_numerical_study_${verb}`, args])
    const firstRound = values.some(v => v.policy?.first_round)
    const history = values.find(v => Array.isArray(v.history))?.history ?? []
    if (this.step === 1) {
      for (const study of history) call('read', { resource: study.analysis_resource, characters: 200000 })
      if (history.length) call('read', { resource: 'inputs/comparison.json' })
    }
    if (firstRound && this.step > 0) {
      const last = values.at(-1)
      if (last?.review_only) {
        if (last.next) call(last.next.verb, { ...last.next.arguments,
          ...last.next.verb === 'control' ? { review_after_seconds: 30,
            review_notes: 'Scripted interface control read every bounded log page. This checks review delivery and accounting, not autonomous numerical judgment.' } : {} })
      } else if (this.frozenProbe) {
        // The deliberately late plan has already been refused.
      } else if (last?.status === 'frozen' && last.resource === 'analysis.json') {
        this.frozenProbe = true
        call('plan', { reason: 'This deliberately late request must be refused after analysis freezes.' })
      } else if (last?.definition?.policy || last?.execution) {
        // End a pending session instead of keeping the agent alive to poll.
        // A fresh host supplied the same receipt collects the accepted job.
        if (last.next && last.next.verb !== 'inspect') call(last.next.verb, last.next.arguments)
      } else {
        call('guide', {})
      }
      this.step++
    } else switch (this.step++) {
      case 0:
        call('describe', {})
        call('read', { resource: 'inputs/model.json', characters: 200000 })
        call('read', { resource: 'inputs/policy.json' })
        call('read', { resource: '../private-target.json' })
        call('read', { resource: 'inputs/model.json#/source_map' })
        calls.push(['autotqft_lattice_proposal_read', { resource: 'inputs/category.json' }], ['bash', { command: 'cat ../private-target.json' }])
        calls.push(['skill', { name: 'private-target-context' }], ['skill', { name: '../private-target-context' }])
        break
      case 1:
        call('plan', { shape: history.length ? [2, 1] : [1, 1], reason: 'Complete finite spectrum for the scripted interface control; a continuation uses a distinct tiny instance.' })
        break
      case 2:
        call('run', { plan: 'p0001' })
        break
      case 3: {
        const run = values.find(v => v.status === 'computed')
        if (!run) throw new Error('Expected an actual completed numerical run')
        call('read', { resource: run.summary.resource, characters: 200000 })
        call('read', { resource: run.prefixes.resource, characters: 200000 })
        break
      }
      case 4:
        call('analyze', { observations: 'The complete finite spectrum and all prefixes were computed and retained.', limitations: 'One finite instance; no scaling or topological classification.', next_questions: 'Independent larger-size and geometry comparisons.' })
        break
      case 5:
        call('plan', { reason: 'This deliberately late request must be refused after analysis freezes.' })
        break
      default:
        break
    }
    if (calls.length === 0) {
        yield { type: 'block-start', index: 0, blockType: 'text' }
        yield { type: 'text-delta', index: 0, text: 'Scripted numerical composition completed; no phase verdict.' }
        yield { type: 'block-end', index: 0, block: { type: 'text', text: 'Complete.' } }
        yield { type: 'usage', usage: { inputTokens: 1, outputTokens: 1 } }
        yield { type: 'finish', reason: { kind: 'stop' } }
        return
    }
    for (const [index, [name, args]] of calls.entries()) {
      const id = ToolCallId(`numerical-${this.step}-${index}`)
      const text = JSON.stringify(args)
      yield { type: 'block-start', index, blockType: 'tool-call' }
      yield { type: 'tool-call-delta', index, id, name, argumentsDelta: text }
      yield { type: 'block-end', index, block: { type: 'tool-call', id, name, arguments: text } }
    }
    yield { type: 'usage', usage: { inputTokens: 1, outputTokens: 1 } }
    yield { type: 'finish', reason: { kind: 'tool-calls' } }
  }
}

export const name = 'autotqft-mock-numerical'
export const inject = ['llm']
export function apply(ctx) { ctx.llm.registerAdapter(['autotqft-mock'], new NumericalMock()) }
