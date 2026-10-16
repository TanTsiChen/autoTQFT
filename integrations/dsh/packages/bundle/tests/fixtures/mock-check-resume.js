/** Native check recovery control; no scientific qualification. */
import { LlmAdapter, LlmError, ToolCallId } from '@deepseek-ai/dsh-llm'
import { writeFileSync } from 'node:fs'
import { join } from 'node:path'

const report = { checks: [{ id: 'retention', role: 'subject_claim', area: 'mechanism',
  status: 'unresolved', claim: 'The selected finite claim.', scope: 'Transport control only.',
  findings: 'Recovered calculation is retained; no mathematical qualification is claimed.' }],
  phase_assessment: 'not_assessed' }

class CheckResumeMock extends LlmAdapter {
  step = 0
  async resolveModel(provider, model) { return { provider, id: model, name: model } }
  async *stream(options) {
    const continued = process.env.AUTOTQFT_MOCK_RESUME === '1'
    const final = process.env.AUTOTQFT_MOCK_FINAL_REPORT === '1'
    if (continued && final) {
      writeFileSync(join(process.env.AUTOTQFT_RUN_ROOT, 'unexpected-inference.txt'), 'Unexpected model call')
      throw new Error('The committed report needs no additional inference')
    }
    const texts = options.messages.flatMap(m => m.content.filter(b => b.type === 'tool-result')
      .flatMap(b => b.content.filter(c => c.type === 'text').map(c => c.text)))
    const values = texts.flatMap(text => { try { return [JSON.parse(text)] } catch { return [] } })
    const calls = [], step = this.step++
    const call = (verb, args) => calls.push([`autotqft_proposal_check_${verb}`, args])
    if (!continued && step === 0) {
      call('write', { name: 'checker.txt', text: 'print(3 * 7)' })
      call('write', { name: 'notes.md', text: 'Original unfinished reasoning.' })
    } else if (!continued && step === 1) {
      call('calculate', { code: 'checker.txt', seconds: 5 })
    } else if (!continued && step === 2 && !final) {
      call('describe', { count: 2 })
    } else if (!continued && !final) {
      if (process.env.AUTOTQFT_MOCK_FAILURE === 'websocket')
        throw new LlmError('WebSocket closed 1012', 'PI_AI_ERROR')
      throw new Error('Simulated connection interruption after completed check calls')
    } else if (continued && step === 0) {
      const page = values.find(v => v.total_resources)
      if (page?.next_offset == null) throw new Error('The original resource cursor is missing')
      call('describe', { offset: page.next_offset, count: 50 })
      call('read', { resource: 'drafts/notes.md' })
      call('read', { resource: 'calculations/0001/stdout.txt' })
    } else if ((!continued && step === 2) || (continued && step === 1)) {
      if (continued) {
        const pages = values.filter(v => v.total_resources)
        const resources = pages.flatMap(page => page.resources.map(ref => ref.resource))
        if (new Set(resources).size !== pages[0].total_resources || resources.length !== pages[0].total_resources)
          throw new Error('Recovery changed catalogue order')
        if (!values.some(v => v.resource === 'drafts/notes.md' && v.text === 'Original unfinished reasoning.') ||
            !values.some(v => v.resource === 'calculations/0001/stdout.txt' && v.text.trim() === '21'))
          throw new Error('Recovery lost original draft or calculation bytes')
      }
      call('write', { name: 'report.json', text: JSON.stringify(report) })
    } else if ((!continued && step === 3) || (continued && step === 2)) {
      call('report', { report: 'report.json', checker: 'calculations/0001/code.txt',
        evidence: ['calculations/0001/record.json', 'drafts/notes.md', 'inputs/inputs.json'] })
    } else {
      yield { type: 'finish', reason: { kind: 'stop' } }
      return
    }
    for (const [index, [name, args]] of calls.entries()) {
      const id = ToolCallId(`check-${continued}-${step}-${index}`), text = JSON.stringify(args)
      yield { type: 'block-start', index, blockType: 'tool-call' }
      yield { type: 'tool-call-delta', index, id, name, argumentsDelta: text }
      yield { type: 'block-end', index, block: { type: 'tool-call', id, name, arguments: text } }
    }
    yield { type: 'finish', reason: { kind: 'tool-calls' } }
  }
}

export const name = 'autotqft-mock-check-resume'
export const inject = ['llm', 'autotqftWorker']
export async function apply(ctx) {
  await ctx.autotqftWorker.ready
  if (process.env.AUTOTQFT_MOCK_DROP_ACK === '1' && process.env.AUTOTQFT_MOCK_RESUME !== '1') {
    const invoke = ctx.autotqftWorker.invoke.bind(ctx.autotqftWorker)
    ctx.autotqftWorker.invoke = async (...args) => {
      const result = await invoke(...args)
      if (args[0] === (process.env.AUTOTQFT_MOCK_FINAL_REPORT === '1' ? 'proposal-check.report' : 'proposal-check.calculate'))
        throw new Error('Controlled loss of acknowledgement after committed check operation')
      return result
    }
  }
  ctx.llm.registerAdapter(['autotqft-mock'], new CheckResumeMock())
}
