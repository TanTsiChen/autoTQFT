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
    if (process.env.AUTOTQFT_MOCK_SCIENTIFIC_FEEDBACK === '1') {
      switch (this.step++) {
        case 0:
          call('describe', {})
          call('read', { resource: 'inputs/numerical-feedback.json' })
          break
        case 1: {
          const guide = JSON.parse(read('inputs/numerical-feedback.json'))
          for (const ref of [guide.assessment, guide.comparison, ...(guide.physical_conditions ? [guide.physical_conditions] : []), ...Object.values(guide.observations)])
            call('read', { resource: ref.resource })
          break
        }
        case 2: {
          const previous = values.find(v => v.predecessor)?.predecessor
          if (previous?.feedback_stage !== 'numerical_comparison' ||
              !previous.required_feedback.every(key => read(key)))
            throw new Error('Both original scientific reports must reach the actual conversation')
          call('decide', { action: 'stop', stop_kind: 'complete_episode',
            reason: 'Complete this scripted receiving control with both original reports preserved; no phase claim.',
            sources: previous.required_feedback })
          break
        }
        default: throw new Error('A model request after the scientific feedback decision is unnecessary')
      }
    } else if (process.env.AUTOTQFT_MOCK_LATTICE_CONTINUATION === 'seed') {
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
          call('write', { name: 'progress.md', text: 'Retain both feedback inputs before choosing the next action.', freeze: true })
          break
        default: throw new Error('Synthetic connection interruption after checkpointed work')
      }
    } else if (process.env.AUTOTQFT_MOCK_LATTICE_CONTINUATION === 'resume') {
      switch (this.step++) {
        case 0:
          call('read', { resource: 'revisions/r0001/record.json' })
          call('read', { resource: 'research/0001/progress.md' })
          break
        case 1:
          if (!read('revisions/r0001/record.json') || !read('research/0001/progress.md'))
            throw new Error('The original accepted units were not restored')
          call('propose', { model: 'revisions/r0001/model.json', source: 'revisions/r0001/source.md',
            assembly_notes: ['Scripted continuation, not independent scientific evidence.'] })
          break
        case 2:
          if (!values.some(v => v.status === 'definition_valid_proposal' && v.revision === 'r0002'))
            throw new Error('The next complete proposal did not use the recovered ordinal')
          call('decide', { candidate: 'revisions/r0002/record.json', action: 'study', reason: 'Preserve the original independent feedback.',
            sources: ['inputs/blind.json', 'inputs/aware.json'] })
          break
        default: throw new Error('A model request after the resumed decision is unnecessary')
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
        call('write', { name: 'repair.md', text: 'Repair the reported format error.', freeze: true })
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
        call('read', { resource: 'revisions/r0001/record.json' })
        call('read', { resource: 'revisions/r0002/model.md' })
        break
      case 5:
        call('principle', { title: 'Scripted research transport', note: 'research-note.md',
          claims: [{ id: 'fixture', statement: 'No mathematical assertion.', assumptions: [], scope: 'Tool transport only.' }],
          decision: 'propose', reason: 'Retain a research object without promoting it to a phase claim.',
          sources: [values.find(v => v.retained?.files?.some(f => f.resource.endsWith('/research-note.md'))).retained.files[0].resource], feedback: [] })
        break
      case 6:
        if (!values.some(v => v.operation === 'construction_principle' && v.phase_assessment === 'not_assessed'))
          throw new Error('Missing retained construction principle')
        call('decide', { candidate: 'revisions/r0002/record.json', action: 'study', reason: 'Keep both supplied fixture analyses as separate feedback; this control establishes no phase.', sources: ['inputs/blind.json', 'inputs/aware.json'] })
        break
      default: throw new Error('A model request after the final lattice decision is unnecessary')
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
