/** Restricted native entry and external owner withdrawal; no scientific claim. */
import { LlmAdapter, LlmError, ToolCallId } from '@deepseek-ai/dsh-llm'
import { execFileSync } from 'node:child_process'

class InvestmentMock extends LlmAdapter {
  step = 0
  async resolveModel(provider, model) { return { provider, id: model, name: model } }
  async *stream() {
    if (process.env.AUTOTQFT_MOCK_INVESTMENT_UNAVAILABLE === '1') {
      throw new LlmError('Injected provider unavailability before any investment tool call.', 'SERVER')
    }
    const steps = [
      ['bash', { command: 'touch shell-bypass' }],
      ['read', { resource: `${process.env.AUTOTQFT_MOCK_PROGRAM_ROOT}/investment.sqlite` }],
      ['write', { name: 'checker.txt', text: 'print(3 * 7)' }],
      ['calculate', { code: 'checker.txt', seconds: 5 }],
      ['calculate', { code: 'checker.txt', seconds: 5 }],
      ['write', { name: 'report.json', text: JSON.stringify({
        checks: [{ id: 'finite', role: 'subject_claim', area: 'mechanism', status: 'unresolved',
          claim: 'The selected finite premise.', scope: 'Execution control only.',
          findings: 'Original calculation retained; no independent scientific qualification.' }],
        phase_assessment: 'not_assessed',
      }) }],
      ['report', { report: 'report.json', checker: 'calculations/0001/code.txt',
        evidence: ['calculations/0001/record.json', 'inputs/inputs.json'] }],
    ]
    const step = this.step++
    if (step >= steps.length) { yield { type: 'finish', reason: { kind: 'stop' } }; return }
    const [verb, args] = steps[step], id = ToolCallId(`investment-${step}`)
    const name = verb === 'bash' ? verb : `autotqft_proposal_check_${verb}`, text = JSON.stringify(args)
    yield { type: 'block-start', index: 0, blockType: 'tool-call' }
    yield { type: 'tool-call-delta', index: 0, id, name, argumentsDelta: text }
    yield { type: 'block-end', index: 0, block: { type: 'tool-call', id, name, arguments: text } }
    yield { type: 'finish', reason: { kind: 'tool-calls' } }
  }
}

export const name = 'autotqft-mock-investment'
export const inject = ['llm', 'autotqftWorker']
export async function apply(ctx) {
  await ctx.autotqftWorker.ready
  const invoke = ctx.autotqftWorker.invoke.bind(ctx.autotqftWorker)
  let withdrew = false
  ctx.autotqftWorker.invoke = async (...args) => {
    const result = await invoke(...args)
    if (args[0] === 'proposal-check.calculate' && !withdrew) {
      // This fixture is the external owner. This operation is not available to
      // the simulated researcher or its confined Python program.
      execFileSync(process.env.AUTOTQFT_PYTHON, ['-B', '-m',
        'autotqft.realization.research_investment', '--root', process.env.AUTOTQFT_MOCK_PROGRAM_ROOT,
        'dispose', process.env.AUTOTQFT_MOCK_WORK, 'ended', '--reason', 'External owner closes additional investment.'],
      { env: { ...process.env, PYTHONPATH: `${process.env.AUTOTQFT_CHECKOUT}/prototype` } })
      withdrew = true
    }
    return result
  }
  ctx.llm.registerAdapter(['autotqft-mock'], new InvestmentMock())
}
