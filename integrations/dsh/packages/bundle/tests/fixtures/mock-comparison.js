/** Comparison and proposer-continuation transport control; no actual LLM claim. */
import { LlmAdapter, ToolCallId } from '@deepseek-ai/dsh-llm'

class ComparisonMock extends LlmAdapter {
  step = 0
  // A provider handle that survives normal plugin disposal must not stall a
  // completed CLI role or its next research stage. No network is involved.
  keepalive = process.env.AUTOTQFT_MOCK_KEEPALIVE === '1' ? setInterval(() => {}, 1000) : null
  async resolveModel(provider, model) { return { provider, id: model, name: model } }
  async *stream(options) {
    const values = options.messages.flatMap(m => m.content.filter(b => b.type === 'tool-result')
      .flatMap(b => b.content.filter(c => c.type === 'text').map(c => c.text)))
      .flatMap(text => { try { return [JSON.parse(text)] } catch { return [] } })
    const comparison = process.env.AUTOTQFT_PROGRAM === 'target-comparison'
    const previous = values.find(v => v.predecessor)?.predecessor
    const resources = values.find(v => Array.isArray(v.resources))?.resources ?? []
    const numericalAnalysis = resources.find(v => ['inputs/numerical-analysis.json', 'inputs/blind-analysis.json'].includes(v.resource))?.resource
    const calls = []
    const call = (verb, args) => calls.push([`autotqft_${comparison ? 'target_comparison' : 'lattice_proposal'}_${verb}`, args])
    const assessment = { summary: { hypothesis: 'The candidate realizes the proposed TQFT.',
      scope: 'One tiny finite instance; scripted interface control only.',
      assessment: { direction: 'NO_DIRECTIONAL_EVIDENCE', discrimination: 'NO_VALID_COMPARISON',
        robustness: 'NOT_ASSESSED', data_adequacy: 'INSUFFICIENT_DATA' },
      evidence_strength: 'Insufficient: tiny spectrum and one unavailable attempt.',
      reasoning: 'No thermodynamic or discrimination evidence.', limitations: 'No scientific classification.' },
      comparisons: [{ claim: 'Thermodynamic identification remains unresolved.',
      assumptions: 'A finite spectrum and an unavailable attempt do not identify a phase.', relation: 'unresolved',
      reasoning: 'All original numerical outcomes remain visible.', limitations: 'Scripted interface control only.',
      target_resources: ['inputs/interpretation.json'], evidence_resources: [numericalAnalysis] }],
      alternatives: 'Not resolved by this fixture.', missing_evidence: 'Scaling and discriminators.', feedback: 'Keep both original analysis and this separate assessment.' }
    const step = this.step++
    if (step === 0) {
      call('describe', {})
      calls.push(['skill', { name: comparison ? 'program-target-comparison' : 'program-lattice-proposal' }])
      for (const resource of comparison ? ['inputs/category.json', 'inputs/handoff.json', 'inputs/interpretation.json', 'inputs/blind-analysis.json']
        : ['inputs/predecessor.json', 'inputs/blind-analysis.json', 'inputs/comparison.json', 'inputs/check-0001.json']) call('read', { resource })
    } else if (step === 1) {
      if (numericalAnalysis) call('read', { resource: numericalAnalysis, ...(comparison ? { json_path: ['observations'] } : {}) })
      if (comparison) {
        if (!values.some(v => Array.isArray(v.registered_analysis_resources))) throw new Error('Missing original analysis catalogue')
        calls.push(['autotqft_numerical_study_run', { experiment_id: 'p0001' }], ['autotqft_lattice_proposal_write', { name: 'model.json', text: '{}' }], ['bash', { command: 'true' }])
        call('read', { resource: '../numerical/analysis.json' })
        const bad = structuredClone(assessment); bad.comparisons[0].evidence_resources = ['inputs/interpretation.json']
        call('assess', bad)
      } else {
        if (!values.some(v => v.predecessor?.revision === 'previous')) throw new Error('Missing bound predecessor')
        call('respond', { revision: 'previous', decision: 'continue', reason: 'Incomplete citation must fail.', feedback_resources: ['inputs/comparison.json'] })
      }
    } else if (step === 2) {
      if (comparison) {
        if (!values.some(v => v.json_path?.[0] === 'observations' && typeof JSON.parse(v.text) === 'string')) throw new Error('Missing selected original analysis')
        call('assess', assessment)
        // A same-batch call already submitted before the successful freeze
        // must still encounter the owner's immutable-assessment check.
        call('assess', assessment)
      }
      else call('respond', { revision: 'previous', decision: 'continue', reason: 'Retain both original outcomes and the distinct comparison without reauthoring the model.',
        feedback_resources: previous.required_feedback })
    } else if (step === 3 && comparison) {
      throw new Error('A model request after comparison assessment froze is unnecessary')
    } else {
      if (!comparison && !values.some(v => v.revision === 'previous' && v.subject && v.decision === 'continue')) throw new Error('Missing predecessor response')
      yield { type: 'block-start', index: 0, blockType: 'text' }
      yield { type: 'text-delta', index: 0, text: 'Separate comparison/feedback transport control complete.' }
      yield { type: 'block-end', index: 0, block: { type: 'text', text: 'Complete.' } }
      yield { type: 'usage', usage: { inputTokens: 1, outputTokens: 1 } }
      yield { type: 'finish', reason: { kind: 'stop' } }
      return
    }
    for (const [index, [name, args]] of calls.entries()) {
      const id = ToolCallId(`comparison-${this.step}-${index}`); const text = JSON.stringify(args)
      yield { type: 'block-start', index, blockType: 'tool-call' }
      yield { type: 'tool-call-delta', index, id, name, argumentsDelta: text }
      yield { type: 'block-end', index, block: { type: 'tool-call', id, name, arguments: text } }
    }
    yield { type: 'usage', usage: { inputTokens: 1, outputTokens: 1 } }
    yield { type: 'finish', reason: { kind: 'tool-calls' } }
  }
}

export const name = 'autotqft-mock-comparison'
export const inject = ['llm']
export function apply(ctx) { ctx.llm.registerAdapter(['autotqft-mock'], new ComparisonMock()) }
