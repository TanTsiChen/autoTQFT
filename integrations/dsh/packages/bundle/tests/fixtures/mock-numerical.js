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
        || (boundary === 'after_computation' && values.some(v => v.status === 'computed')))) {
      this.boundaryFailure = true
      throw new LlmError('Transient inference at an unoccupied research boundary', 'TRANSPORT')
    }
    const calls = []
    const call = (verb, args) => calls.push([`autotqft_numerical_study_${verb}`, args])
    const direct = values.find(v => v.persistent_experiments)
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
          call('create_experiment', { shape: [1, 1], reason: 'Small public-worker control after a complete structured read.' })
          break
        }
        case 2: call('run', { experiment_id: 'p0001' }); break
        case 3:
          call('analyze', { observations: 'The complete requested record, including its middle error_bound=0.25, reached the model.',
            limitations: 'Scripted tool-delivery control; no autonomous scientific interpretation.',
            next_questions: 'Retain explicit resource pagination and ordinary history summarization.' })
          break
      }
    } else if (process.env.AUTOTQFT_MOCK_RETAINED_JOB === '1') {
      const request = JSON.parse(process.env.AUTOTQFT_MOCK_MEASUREMENT_REQUEST ??
        '{"experiment_id":"history/s0001/p0001","kind":"entanglement","qs":[1],"regions":[[0]],"reason":"Saved-state execution/manifest control; no new eigensolve or phase inference."}')
      if (this.step === 0) call('describe', {})
      else if (this.step === 1) call('estimate_measurement', request)
      else if (this.step === 2) call('submit', { measurement: request })
      else if (values.some(v => v.computation_collected && v.measurement)) {
        call('analyze', { observations: 'A saved-state measurement completed through the existing C lifecycle.',
          limitations: 'Scripted execution and manifest qualification, not an autonomous scientific interpretation.',
          next_questions: 'Retain the original scientific study and assess further research separately.' })
      } else {
        const selected = values.findLast(v => v.job && v.last_observation)
        if (!selected) throw new Error('The original measurement job was not returned')
        if (selected.last_observation.state === 'SUCCEEDED') call('collect', { job: selected.job })
        else {
          await new Promise(resolve => setTimeout(resolve, 100))
          call('inspect', { job: selected.job })
        }
      }
      this.step++
    } else if (process.env.AUTOTQFT_MOCK_REMEASURE === '1') {
      switch (this.step++) {
        case 0: call('describe', {}); break
        case 1:
          if (!history[0]?.frames.every(frame => frame.states_available)) throw new Error('Original states were not supplied')
          call('measure', { experiment_id: 'history/s0001/p0001', kind: 'local_regions', qs: [1, 2],
            regions: [[0]], memory_bytes: 256 * 1024 ** 2, reason: 'New observation on the original archived states.' }); break
        case 2:
          if (values.at(-1)?.status !== 'computed') throw new Error('Historical measurement did not compute')
          call('compare_sizes', { experiment_ids: ['history/s0001/p0001', 'history/s0001/p0002'], qs: [1, 2],
            reason: 'Retain both original finite sizes without a new solver or fit.' }); break
        case 3:
          call('analyze', { observations: 'Original states were measured in a fresh blind study with zero ED allocation.',
            limitations: 'Scripted archive-interface control; no independent producer qualification or phase.',
            next_questions: 'Choose subsequent physical research separately.' }); break
      }
    } else if (process.env.AUTOTQFT_MOCK_SECTOR_UNION === '1') {
      switch (this.step++) {
        case 0: call('describe', {}); break
        case 1:
          for (let label = 0; label < 4; label++) call('create_experiment', {
            memory_bytes: 256 * 1024 ** 2,
            quality_tolerance: 1e-10,
            sector: { charges: [{ kind: 'sum', local_values: [[0, 1], [0, 1], [0, 1]] }], label: [label] },
            reason: 'Complete disjoint charge sectors in this scripted interface control.' })
          break
        case 2:
          for (let i = 1; i <= 4; i++) call('run', { experiment_id: `p000${i}` })
          break
        case 3:
          call('compare_sectors', { experiment_ids: ['p0002', 'p0003', 'p0004'], qs: [1, 2], memory_bytes: 512 * 1024 ** 2,
            reason: 'The omitted sector must remain unresolved.' }); break
        case 4:
          if (values.at(-1)?.lowest_indices_checked !== false) throw new Error('Missing sector acquired global coverage')
          call('compare_sectors', { experiment_ids: ['p0001', 'p0002', 'p0003', 'p0004'], qs: [1, 2, 8], memory_bytes: 512 * 1024 ** 2,
            reason: 'Combine every complete original sector without another solve.' }); break
        case 5:
          if (values.at(-1)?.lowest_indices_checked !== true) throw new Error('Complete partition was not accounted')
          call('read', { resource: values.at(-1).resource }); break
        case 6:
          call('analyze', { observations: 'Original sector spectra, incomplete union and complete union are retained.',
            limitations: 'Scripted interface qualification, not autonomous science or a phase.',
            next_questions: 'Independent physical comparisons.' }); break
      }
    } else if (direct && this.step > 0) {
      const partial = Boolean(direct.policy.low_energy)
      const selectedShape = partial ? [4, 1] : [1, 2]
      const memory = (partial ? 512 : 256) * 1024 ** 2
      const resumed = Object.keys(direct.jobs).length > 0 || this.recovering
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
        if (this.step === 1) call('create_experiment', { shape: selectedShape, method: partial ? 'matrix_free' : 'dense', reason: 'Select an experiment after reading the physical task.' })
        if (this.step === 2) call('submit', { experiment_id: 'p0001', threads: 2, memory_bytes: memory, review_after_seconds: .05 })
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
          call('measure', { experiment_id: 'p0001', kind: 'local', qs: [1, 2], factor_indices: [0], pairs: [], memory_bytes: 256 * 1024 ** 2, reason: 'Measure selected returned prefixes without diagonalizing again.' }); break
        case 3:
          if (last?.status !== 'computed') throw new Error('Expected retained-state measurements')
          call('read', { resource: last.resource, characters: 200000 }); break
        case 4: call('create_experiment', { shape: [1, 1], method: 'dense', reason: 'A separate small-size control chosen after inspecting the first result.' }); break
        case 5: call('run', { experiment_id: 'p0002' }); break
        case 6: call('compare_sizes', { experiment_ids: ['p0001', 'p0002'], qs: [1, 2],
          finite_size: { coordinates: [{ shape: selectedShape, length: { rational: [partial ? 4 : 2, 1] } }, { shape: [1, 1], length: 1 }],
            models: [{ id: 'constant-control', powers: [], remainder_amplitude: 0, remainder_power: 1 }], minimum_points: 2, drop_smallest: [0] },
          reason: 'Exercise explicit conditional assumptions on two finite sizes; no thermodynamic claim.' }); break
        case 7:
          call('analyze', { observations: 'Two finite spectra, selected retained-state observations and their size comparison are retained.', limitations: 'No complete ground-manifold or phase identification from these controls.', next_questions: 'Further physically motivated sizes and supports.' })
          call('create_experiment', { reason: 'An already submitted same-batch request must still be refused after analysis freezes.' }); break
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
        call('create_experiment', { shape: history.length ? [2, 1] : [1, 1], reason: 'Complete finite spectrum for the scripted interface control; a continuation uses a distinct tiny instance.' })
        break
      case 2:
        call('run', { experiment_id: 'p0001' })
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
        call('create_experiment', { reason: 'An already submitted same-batch request must still be refused after analysis freezes.' })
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
