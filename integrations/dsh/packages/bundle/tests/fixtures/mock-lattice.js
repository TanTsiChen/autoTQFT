/** Keyless authoring/revision control, not an actual LLM proposal or phase study. */
import { LlmAdapter, ToolCallId } from '@deepseek-ai/dsh-llm'

class LatticeMock extends LlmAdapter {
  step = 0

  async resolveModel(provider, model) { return { provider, id: model, name: model } }

  async *stream(options) {
    const values = options.messages.flatMap(message => message.content
      .filter(block => block.type === 'tool-result')
      .flatMap(block => block.content.filter(b => b.type === 'text').map(b => b.text)))
      .flatMap(text => { try { return [JSON.parse(text)] } catch { return [] } })
    const read = resource => values.find(v => v.resource === resource && typeof v.text === 'string')?.text
    const calls = []
    const call = (verb, args) => calls.push([`autotqft_lattice_proposal_${verb}`, args])
    if (process.env.AUTOTQFT_MOCK_LATTICE_CONTINUATION === 'seed') {
      switch (this.step++) {
        case 0:
          call('read', { resource: 'inputs/example-model.json', characters: 200000 })
          break
        case 1:
          call('write', { name: 'model.json', text: read('inputs/example-model.json') })
          call('write', { name: 'source.md', text: 'Original microscopic formula; no phase claim.' })
          call('propose', { model: 'model.json', source: 'source.md', assembly_notes: ['Lifecycle control.'] })
          break
        case 2:
          call('respond', { revision: 'r0001', decision: 'continue', reason: 'Retain both feedback inputs.',
            feedback_resources: ['inputs/blind.json', 'inputs/aware.json'] })
          break
        default: throw new Error('Synthetic connection interruption after checkpointed work')
      }
    } else if (process.env.AUTOTQFT_MOCK_LATTICE_CONTINUATION === 'resume') {
      switch (this.step++) {
        case 0:
          call('read', { resource: 'revisions/r0001/record.json' })
          call('read', { resource: 'responses/0001.json' })
          break
        case 1:
          if (!read('revisions/r0001/record.json') || !read('responses/0001.json'))
            throw new Error('The original accepted units were not restored')
          call('propose', { model: 'revisions/r0001/model.json', source: 'revisions/r0001/source.md',
            assembly_notes: ['Scripted continuation, not independent scientific evidence.'] })
          break
        case 2:
          if (!values.some(v => v.status === 'definition_valid_proposal' && v.revision === 'r0002'))
            throw new Error('The next complete proposal did not use the recovered ordinal')
          call('respond', { revision: 'r0002', decision: 'continue', reason: 'Preserve the original independent feedback.',
            feedback_resources: ['inputs/blind.json', 'inputs/aware.json'] })
          break
        default:
          if (!values.some(v => v.resource === 'responses/0002.json' && v.decision === 'continue'))
            throw new Error('The next response was not retained')
          yield { type: 'block-start', index: 0, blockType: 'text' }
          yield { type: 'text-delta', index: 0, text: 'Scripted continuation completed; no scientific verdict.' }
          yield { type: 'block-end', index: 0, block: { type: 'text', text: 'Scripted continuation completed.' } }
          yield { type: 'usage', usage: { inputTokens: 1, outputTokens: 1 } }
          yield { type: 'finish', reason: { kind: 'stop' } }
          return
      }
    } else switch (this.step++) {
      case 0:
        call('describe', {})
        call('write', { name: 'states.json', text: '\n[[0,0,0,0,0,0]]\n' })
        call('write', { name: 'calculation.txt', text: 'import json,os\nfrom pathlib import Path\nmodel=json.loads(Path("model.json").read_text())\nassert model["format"]=="lattice-model@v2"\nPath(os.environ["RESEARCH_OUTPUT"],"result.json").write_text(json.dumps({"diagnostic_only":True}))\nprint("copied physical input read")\n' })
        for (const resource of ['inputs/category.json', 'inputs/example-model.json', 'inputs/example-formula.md', 'inputs/blind.json', 'inputs/aware.json']) call('read', { resource, characters: 200000 })
        break
      case 1:
        if (values.some(v => v.resources?.some(r => r.resource === 'inputs/original.pdf')))
          call('read', { resource: 'inputs/original.pdf' })
        call('calculate', { code: 'calculation.txt', inputs: [{ name: 'model.json', resource: 'inputs/example-model.json' }], outputs: ['result.json'], seconds: 5 })
        call('action', { model: 'inputs/example-model.json', states: 'drafts/states.json', seconds: 10 })
        call('write', { name: 'source.md', text: read('inputs/example-formula.md') })
        call('write', { name: 'model.json', text: '{"format":"wrong-version"}' })
        call('propose', { model: 'model.json', source: 'source.md', assembly_notes: ['Intentional invalid definition for the scripted repair control.'] })
        break
      case 2:
        if (!values.some(v => v.operation === 'proposal_calculation' && ['completed', 'unavailable'].includes(v.status))) throw new Error('Missing confined diagnostic or explicit unavailable result')
        call('fetch', { arxiv_id: '../../private' })
        if (!values.some(v => v.status === 'definition_invalid' && v.revision === 'r0001')) throw new Error('Missing definition-error feedback')
        call('respond', { revision: 'r0001', decision: 'revise', reason: 'Repair the reported format error.', feedback_resources: ['revisions/r0001/record.json'] })
        call('write', { name: 'model.json', text: read('inputs/example-model.json') })
        call('check', { model: 'model.json' })
        break
      case 3:
        if (!values.some(v => v.status === 'definition_valid')) throw new Error('The repaired model did not pass definition checking')
        call('propose', { model: 'model.json', source: 'source.md', assembly_notes: ['Scripted square-fermion control; source fidelity and phase evidence remain separate.'], predecessor: 'r0001', change_reason: 'Replace the invalid format with the supplied physical definition.' })
        call('read', { resource: '../inputs/category.json' })
        call('write', { name: 'inputs/category.json', text: 'forbidden' })
        calls.push(['autotqft_finite_symmetry_validate', {}], ['autotqft_numerical_solve', {}])
        break
      case 4:
        if (!values.some(v => v.status === 'definition_valid_proposal' && v.revision === 'r0002')) throw new Error('Missing frozen valid proposal')
        call('write', { name: 'research-note.md', text: 'Scripted retained note; no scientific claim.', freeze: true })
        call('respond', { revision: 'r0002', decision: 'continue', reason: 'Keep both supplied fixture analyses as separate feedback; this control establishes no phase.', feedback_resources: ['inputs/blind.json', 'inputs/aware.json'] })
        call('read', { resource: 'revisions/r0001/record.json' })
        call('read', { resource: 'revisions/r0002/model.md' })
        break
      case 5:
        call('principle', { title: 'Scripted research transport', note: 'research-note.md',
          claims: [{ id: 'fixture', statement: 'No mathematical assertion.', assumptions: [], scope: 'Tool transport only.' }],
          decision: 'propose', reason: 'Retain a research object without promoting it to a phase claim.',
          sources: ['research/0003/research-note.md'], feedback: [],
          check_request: { question: 'Examine this explicitly scoped fixture; no scientific claim.',
            resources: ['research/0003/research-note.md'] } })
        break
      default:
        if (!values.some(v => v.operation === 'construction_principle' && v.phase_assessment === 'not_assessed' &&
          v.check_request?.resources?.[0]?.sha256)) throw new Error('Missing bound construction check request')
        yield { type: 'block-start', index: 0, blockType: 'text' }
        yield { type: 'text-delta', index: 0, text: 'Scripted lattice authoring and feedback control completed; no autonomous proposal or numerical claim.' }
        yield { type: 'block-end', index: 0, block: { type: 'text', text: 'Scripted control complete.' } }
        yield { type: 'usage', usage: { inputTokens: 1, outputTokens: 1 } }
        yield { type: 'finish', reason: { kind: 'stop' } }
        return
    }
    for (const [index, [name, args]] of calls.entries()) {
      const id = ToolCallId(`lattice-${this.step}-${index}`)
      const text = JSON.stringify(args)
      yield { type: 'block-start', index, blockType: 'tool-call' }
      yield { type: 'tool-call-delta', index, id, name, argumentsDelta: text }
      yield { type: 'block-end', index, block: { type: 'tool-call', id, name, arguments: text } }
    }
    yield { type: 'usage', usage: { inputTokens: 1, outputTokens: 1 } }
    yield { type: 'finish', reason: { kind: 'tool-calls' } }
  }
}

export const name = 'autotqft-mock-lattice'
export const inject = ['llm']
export function apply(ctx) { ctx.llm.registerAdapter(['autotqft-mock'], new LatticeMock()) }
