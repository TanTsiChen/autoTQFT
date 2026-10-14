/** Real numerical execution with a scripted agent; no autonomous research claim. */
import { randomUUID } from 'node:crypto'
import { LlmAdapter, LlmError, ToolCallId, resolveRetryPolicy } from '@deepseek-ai/dsh-llm'

class NumericalMock extends LlmAdapter {
  step = 0
  frozenProbe = false
  recovering = false
  boundaryFailure = false
  providerRetryPolicy() {
    // All outages injected by this fixture exercise the research-loop owner,
    // including failures while a durable C job is pending. Native provider
    // retries would consume the one-shot fault before that owner sees it.
    return resolveRetryPolicy({ mode: 'normal', maxRetries: 0 }, 'scripted research-loop outage')
  }
  async resolveModel(provider, model) { return { provider, id: model, name: model } }
  async *stream(options) {
    if (this.step > 50) throw new Error('Scripted numerical guide did not make progress')
    const values = options.messages.flatMap(m => m.content.filter(b => b.type === 'tool-result')
      .flatMap(b => b.content.filter(c => c.type === 'text').map(c => c.text)))
      .flatMap(text => { try { return [JSON.parse(text)] } catch { return [] } })
    if (values.some(v => v.status === 'frozen' && v.resource === 'analysis.json')) {
      throw new Error('A model request after numerical analysis froze is unnecessary')
    }
    if (values.some(v => v.status === 'research_paused')) {
      throw new Error('A model request after research paused is unnecessary')
    }
    if (process.env.AUTOTQFT_MOCK_PENDING_PAUSE === 'followup' && this.step === 0) {
      this.step++
      throw new LlmError('Controlled initial turn failure before a pending follow-up tool', 'TRANSPORT')
    }
    const boundary = process.env.AUTOTQFT_MOCK_RECOVERY_BOUNDARY
    if (!this.boundaryFailure && ((boundary === 'before_submission' && this.step === 0)
        || (boundary === 'after_computation' && values.some(v => v.resource === 'runs/p0001/record.json')))) {
      this.boundaryFailure = true
      throw new LlmError('Transient inference at an unoccupied research boundary', 'TRANSPORT')
    }
    const calls = []
    const call = (verb, args) => calls.push([`autotqft_numerical_study_${verb}`, args])
    const direct = values.find(v => v.role === 'numerical_recovery')
    const history = values.find(v => Array.isArray(v.history))?.history ?? []
    if (this.step === 1) {
      const research = values.find(v => v.research)?.research
      if (research?.current) call('read', { resource: research.current.resource })
      if (research?.current && history.length) call('read', {
        resource: research.current.resource, json_path: ['resources', 'previous-assessment.json'],
      })
      for (const study of history) call('read', { resource: study.analysis_resource, characters: 200000 })
      if (history.length) call('read', { resource: 'inputs/comparison.json' })
    }
    if (process.env.AUTOTQFT_MOCK_PENDING_PAUSE) {
      this.step++
      if (!values.some(v => v.kind === 'worker_operation'))
        call('pause', { reason: 'Controlled pending operation at the turn/supervision boundary.' })
      // Finish the inference turn with accepted work still running.
    } else if (process.env.AUTOTQFT_MOCK_PAUSE === '1') {
      switch (this.step++) {
        case 0: call('pause', { reason: '' }); break // A rejected pause must not end the turn.
        case 1: call('pause', { reason: 'Keep the original calculation for an explicit research continuation.',
          resources: ['inputs/model.json'] }); break
        default: throw new Error('The accepted pause must conclude this invocation')
      }
    } else if (process.env.AUTOTQFT_MOCK_ARCHIVED_REVIEW === '1') {
      const pending = Object.values(direct?.jobs ?? {}).find(job => job.collection === null)
      switch (this.step++) {
        case 0: call('describe', {}); break
        case 1: break // Yield to the actual host's periodic review, without inspecting first.
        case 2:
          if (!pending || !options.messages.some(m => m.content.some(b =>
            b.type === 'text' && b.text.includes('Numerical job review is due')))) {
            throw new Error('The host did not request review of the remaining execution')
          }
          call('inspect', {}); break
        case 3:
          if (values.at(-1)?.jobs.p0001.observation !== 'retained_collection') {
            throw new Error('The retired producer was not represented by its retained collection')
          }
          call('collect', { job: pending.job }); break
        case 4:
          if (values.at(-1)?.status !== 'computed') throw new Error('The original pending measurement did not collect')
          call('read', { resource: values.at(-1).measurement.resource }); break
        case 5:
          call('analyze', { observations: 'The remaining measurement was collected after a host-initiated review.',
            limitations: 'Scripted storage and execution qualification, not autonomous scientific interpretation.',
            next_questions: 'Further physics is selected separately.' }); break
      }
    } else if (process.env.AUTOTQFT_MOCK_LONG_RESULT === '1') {
      switch (this.step++) {
        case 0:
          call('read', { resource: 'inputs/research.json', json_path: ['resources', 'precision.json'], characters: 8000 })
          break
        case 1: {
          const entry = values.find(v => v.resource === 'inputs/research.json' && typeof v.text === 'string')
          if (!entry) throw new Error('The requested complete numerical record was cut before the model could read it')
          if (entry.next_offset !== null) throw new Error('This complete-page fixture unexpectedly needs another page')
          const record = JSON.parse(JSON.parse(entry.text).text)
          if (record.error_bound !== .25 || record.before !== 'a"'.repeat(600) || record.after !== 'b"'.repeat(600))
            throw new Error('The middle or endpoints of the numerical record changed')
          call('read', { resource: 'runs/p0001/record.json' })
          break
        }
        case 2:
          call('analyze', { observations: 'The complete requested record, including its middle error_bound=0.25, reached the model.',
            limitations: 'Scripted tool-delivery control; no autonomous scientific interpretation.',
            next_questions: 'Retain explicit resource pagination and ordinary history summarization.' })
          break
      }
    } else if (process.env.AUTOTQFT_MOCK_RETAINED_JOB === '1') {
      const selected = Object.values(direct?.jobs ?? {})[0]
      if (this.step === 0) call('describe', {})
      else if (this.step === 1) call('submit', { job: selected.job })
      else if (values.some(v => v.computation_collected && v.measurement)) {
        call('analyze', { observations: 'The originally admitted saved-state measurement completed.',
          limitations: 'Scripted execution and manifest qualification, not autonomous physics.',
          next_questions: 'Further research uses ordinary physical files.' })
      } else {
        const view = values.findLast(v => v.job && v.last_observation)
        if (!view) throw new Error('The original measurement job was not returned')
        if (view.last_observation.state === 'SUCCEEDED') call('collect', { job: selected.job })
        else {
          await new Promise(resolve => setTimeout(resolve, 100))
          call('inspect', { job: selected.job })
        }
      }
      this.step++
    } else if (process.env.AUTOTQFT_MOCK_REMEASURE === '1' || process.env.AUTOTQFT_MOCK_SECTOR_UNION === '1') {
      switch (this.step++) {
        case 0: call('describe', {}); break
        case 1:
          for (const item of direct.resources.filter(v => /^(measurements|sector-analyses|size-analyses)\//.test(v.resource)))
            call('read', { resource: item.resource, characters: 200000 })
          break
        case 2:
          call('analyze', { observations: 'Original finite measurements and their coverage are retained.',
            limitations: 'Scripted recovery qualification; no new measurement or phase claim.',
            next_questions: 'Further research uses ordinary physical files.' })
          break
      }
    } else if (direct && Object.keys(direct.jobs).length && this.step > 0) {
      const resumed = this.recovering
      const last = values.at(-1)
      const review = () => {
        if (!last?.at_eof) {
          call('progress', { experiment_id: 'p0001', stage: 0, offset: last.next_offset })
          this.step-- // Read all pages before recording the scripted assessment.
          return
        }
        const view = values.findLast(v => v.last_observation && v.job)
        call('control', { experiment_id: 'p0001', action: 'review', observed_at: view.last_observation.observed_at,
          review_after_seconds: .05,
          review_notes: `Read stage 0 through byte ${last.next_offset}; last page has ${last.events.length} numerical events and ${last.unparsed_line_count} unparsed lines. Scripted interface control; missing output leaves numerical initialization unconfirmed. No convergence or coverage assertion; continue the accepted calculation.` })
      }
      if (!resumed) {
        if (this.step === 1) call('inspect', { experiment_id: 'p0001' })
        if (this.step === 2) call('submit', { job: direct.jobs.p0001.job })
        if ([4, 8].includes(this.step)) call('inspect', { experiment_id: 'p0001' })
        if ([5, 9].includes(this.step)) call('progress', { experiment_id: 'p0001', stage: 0, offset: 0 })
        if ([6, 10].includes(this.step)) review()
        // Fail once after two real reviews; the same host must retry without
        // recreating the accepted numerical request.
        if (this.step >= 12) {
          this.recovering = true
          this.step = 1
          throw new LlmError('Scripted transient provider failure during a numerical review', 'TRANSPORT')
        }
      } else if (this.step <= 3) {
        if (this.step === 1) call('inspect', { experiment_id: 'p0001' })
        if (this.step === 2) call('progress', { experiment_id: 'p0001', stage: 0, offset: 0 })
        if (this.step === 3) review()
      } else switch (this.step - 3) {
        case 1: call('collect', { experiment_id: 'p0001' }); break
        case 2:
          if (!last?.computation_collected) {
            // A return can precede final process/reservation release. Yield
            // and re-inspect instead of treating collect readiness as a result.
            this.step = 0
            break
          }
          call('analyze', { observations: 'The original finite spectrum and its original execution are retained.',
            limitations: 'No complete ground-manifold or phase identification from this control.',
            next_questions: 'Further physical research uses ordinary files.' })
          call('pause', { reason: 'This already emitted operation must be refused after analysis freezes.' }); break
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
        call('analyze', { observations: '', limitations: 'Invalid analysis must not finish the turn.', next_questions: 'Execute the selected finite control.' })
        call('read', { resource: 'runs/p0001/record.json' })
        break
      case 2:
        call('read', { resource: 'runs/p0001/spectrum.json', characters: 200000 })
        call('read', { resource: 'runs/p0001/prefixes.json', characters: 200000 })
        break
      case 3:
        call('analyze', { observations: 'The complete finite spectrum and all prefixes were computed and retained.', limitations: 'One finite instance; no scaling or topological classification.', next_questions: 'Independent larger-size and geometry comparisons.' })
        call('pause', { reason: 'An already emitted request must still be refused after analysis freezes.' })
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
      // Script steps can rewind during pagination, retries and continuation.
      // A newly emitted call is a new request; only redelivery keeps its ID.
      const id = ToolCallId(`numerical-${randomUUID()}`)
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
export function apply(ctx) {
  ctx.llm.registerAdapter(['autotqft-mock'], new NumericalMock())
  if (process.env.AUTOTQFT_MOCK_LONG_RESULT === '1') {
    // Exercise the installed pressure-pruning pass at the real pre-step seam,
    // without paying for an LLM summarizer or fabricating a context window.
    ctx.on('agent/pre-step', async ({ agent }, next) => {
      if (!ctx.get('compaction')?.config.auto) throw new Error('Ordinary history compaction must remain enabled')
      ctx.get('toolResultPruner')?.pruneSession(agent.session)
      return next()
    })
  }
}
