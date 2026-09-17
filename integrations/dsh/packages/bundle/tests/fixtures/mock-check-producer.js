/** Check-role transport control, not independent mathematical qualification. */
import { LlmAdapter, ToolCallId } from '@deepseek-ai/dsh-llm'

class CheckMock extends LlmAdapter {
  step = 0
  async resolveModel(provider, model) { return { provider, id: model, name: model, inputModalities: ['text', 'image'] } }
  async *stream(options) {
    const values = options.messages.flatMap(m => m.content.filter(b => b.type === 'tool-result')
      .flatMap(b => b.content.filter(c => c.type === 'text').map(c => c.text)))
      .flatMap(text => { try { return [JSON.parse(text)] } catch { return [] } })
    const subject = values.find(v => v.subject)?.subject
    const input = subject?.model_binding ? 'model.json' : 'claim.json'
    const calls = []
    const call = (verb, args) => calls.push([`autotqft_proposal_check_${verb}`, args])
    switch (this.step++) {
      case 0:
        call('describe', {})
        calls.push(['skill', { name: 'program-proposal-check' }])
        call('read', { resource: 'inputs/subject.json' })
        call('read', { resource: 'inputs/category.json' })
        calls.push(['autotqft_numerical_study_describe', {}], ['autotqft_lattice_proposal_describe', {}])
        break
      case 1:
        if (values.some(v => v.resources?.some(r => r.resource === 'inputs/diagram.pdf'))) {
          call('read', { resource: 'inputs/diagram.pdf', pdf_page: 0, dpi: 72 })
          call('read', { resource: 'inputs/diagram.pdf', pdf_page: 1, dpi: 72 })
        }
        call('write', { name: 'checker.txt', text: 'print("bounded transport control")' })
        break
      case 2:
        if (values.some(v => v.resources?.some(r => r.resource === 'inputs/diagram.pdf'))) {
          const images = options.messages.flatMap(m => m.content.flatMap(b => b.type === 'tool-result' ? b.content : [b]))
            .filter(b => b.type === 'image')
          const pages = values.filter(v => v.resource === 'inputs/diagram.pdf')
          if (images.length !== 2 || pages.length !== 2 || pages.some(v => v.status !== 'rendered' || v.pdf_image ||
              !v.rendered_image?.sha256 || !v.attachment_image?.sha256 || !v.pdf_attachment?.attachmentId))
            throw new Error('Original PDF pages did not reach the model as bound native images')
        }
        call('calculate', { code: 'checker.txt', inputs: [{ name: input, resource: `inputs/${input}` }] })
        break
      case 3:
        call('write', { name: 'report.json', text: JSON.stringify({ checks: [{
          id: 'fixture', role: 'subject_claim', area: 'mechanism', status: 'not_checked', claim: 'No mathematical claim in this transport fixture.',
          scope: 'Role isolation and report transport only.', findings: 'Generated checker qualification is outside this fixture.',
        }], phase_assessment: 'not_assessed' }) })
        break
      case 4:
        if (!values.find(v => v.resource === 'drafts/report.json')) throw new Error('Missing written report resource')
        call('report', { report: values.find(v => v.resource === 'drafts/report.json').resource, checker: 'calculations/0001/code.txt',
          evidence: ['calculations/0001/record.json', `inputs/${input}`] })
        break
      case 5:
        call('write', { name: 'after.txt', text: 'Must be refused after report freeze.' })
        break
      default:
        yield { type: 'block-start', index: 0, blockType: 'text' }
        yield { type: 'text-delta', index: 0, text: 'Check-role transport complete; no scientific qualification.' }
        yield { type: 'block-end', index: 0, block: { type: 'text', text: 'Complete.' } }
        yield { type: 'usage', usage: { inputTokens: 1, outputTokens: 1 } }
        yield { type: 'finish', reason: { kind: 'stop' } }
        return
    }
    for (const [index, [name, args]] of calls.entries()) {
      const id = ToolCallId(`check-producer-${this.step}-${index}`); const text = JSON.stringify(args)
      yield { type: 'block-start', index, blockType: 'tool-call' }
      yield { type: 'tool-call-delta', index, id, name, argumentsDelta: text }
      yield { type: 'block-end', index, block: { type: 'tool-call', id, name, arguments: text } }
    }
    yield { type: 'usage', usage: { inputTokens: 1, outputTokens: 1 } }
    yield { type: 'finish', reason: { kind: 'tool-calls' } }
  }
}

export const name = 'autotqft-mock-check-producer'
export const inject = ['llm']
export function apply(ctx) { ctx.llm.registerAdapter(['autotqft-mock'], new CheckMock()) }
