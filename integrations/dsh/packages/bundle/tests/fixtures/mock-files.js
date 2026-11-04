/** Scripted native host control; not scientific or LLM evidence. */
import { LlmAdapter, LlmError, ToolCallId } from '@deepseek-ai/dsh-llm'
import { appendFileSync } from 'node:fs'

class FileMock extends LlmAdapter {
  step = 0
  async resolveModel(provider, model) { return { provider, id: model, name: model } }
  async *stream(options) {
    if (process.env.AUTOTQFT_MOCK_FILES_RETURN === 'plain') {
      const text = 'I will review the calculation later.'
      yield { type: 'block-start', index: 0, blockType: 'text' }
      yield { type: 'text-delta', index: 0, text }
      yield { type: 'block-end', index: 0, block: { type: 'text', text } }
      yield { type: 'usage', usage: { inputTokens: 1, outputTokens: 1 } }
      yield { type: 'finish', reason: { kind: 'stop' } }
      return
    }
    const results = options.messages.flatMap(m => m.content.filter(b => b.type === 'tool-result')
      .flatMap(b => b.content.filter(c => c.type === 'text').map(c => c.text)))
      .flatMap(text => { try { return [JSON.parse(text)] } catch { return [] } })
    const completed = results.some(r => r.status === 'completed')
    const eligible = process.env.AUTOTQFT_MOCK_FILES_ELIGIBLE
      ? JSON.parse(process.env.AUTOTQFT_MOCK_FILES_ELIGIBLE) : undefined
    if (eligible && completed && !results.some(r => r.status === 'completed'
        && JSON.stringify(r.eligible_destinations) === JSON.stringify(eligible)))
      throw new Error('The original command lost its input-locality restriction')
    const priorCalls = options.messages.flatMap(m => m.content.filter(b => b.type === 'tool-call'))
    const inventory = results.filter(r => Array.isArray(r.jobs)).at(-1)
    const submittedName = results.find(r => typeof r.name === 'string' && r.requirements)?.name
    if (inventory && (inventory.jobs.length !== 1 || inventory.jobs[0].name !== submittedName
        || !inventory.jobs[0].status || !inventory.jobs[0].cost
        || inventory.jobs.some(job => 'output_tail' in job || !job.script || 'requirements' in job)))
      throw new Error('Compact discovery lost an original or included full detail')
    const inspected = priorCalls.some(call => call.name === 'research_job'
      && ['control', submittedName].includes(JSON.parse(call.arguments).name)
      && JSON.parse(call.arguments).name !== undefined)
    const compactInspected = priorCalls.some(call => call.name === 'research_job'
      && JSON.parse(call.arguments).name === submittedName && JSON.parse(call.arguments).details === false)
    if (compactInspected && priorCalls.at(-1)?.name === 'research_job') {
      const observed = results.at(-1)
      if (observed.name !== submittedName || !observed.status || !observed.cost
          || 'output_tail' in observed || !observed.script || 'requirements' in observed)
        throw new Error('Named compact observation lost state or returned full detail')
    }
    const accessLoss = process.env.AUTOTQFT_MOCK_FILES_CONTEXT === 'access-loss'
    if (accessLoss) appendFileSync(process.env.AUTOTQFT_MOCK_FILES_INFERENCE_COUNT, 'inference\n')
    if (process.env.AUTOTQFT_MOCK_FILES_RETURN === 'failure') {
      throw new LlmError('Injected provider unavailability between access-only waits.', 'SERVER')
    }
    const authorityOutage = process.env.AUTOTQFT_MOCK_FILES_CONTEXT === 'investment-outage'
    const working = process.env.AUTOTQFT_MOCK_FILES_CONTEXT === 'working' || authorityOutage
    const resumed = working && priorCalls.some(call => call.name === 'research_pause')
    const timeoutControl = process.env.AUTOTQFT_MOCK_FILES_CONTEXT === 'pbs-timeout'
    const timeoutRequested = results.some(r => r.file?.endsWith('request-scheduler-timeout'))
    const observed = results.find(r => r.status === 'observation_unavailable')
    if (timeoutControl && timeoutRequested && priorCalls.at(-1)?.name === 'research_job') {
      if (observed?.control_error?.error_type !== 'TimeoutExpired' ||
          observed.command_exit?.exit_code !== 0 || !observed.output_tail?.includes('COMPLETED_CONTROL'))
        throw new Error('The remote scheduler timeout lost the original command evidence')
    }
    let operation, args
    if (accessLoss) {
      if (process.env.AUTOTQFT_MOCK_FILES_EARLIER_PAUSE === '1') {
        operation = 'pause'; args = { reason: 'Earlier access outage; waiting two hours.', review_after_seconds: 7200 }
      } else if (!priorCalls.some(call => call.name === 'research_write' && JSON.parse(call.arguments).path === 'original.txt')) {
        operation = 'write'; args = { path: 'original.txt', text: 'Original acknowledged only by its file.' }
      } else if (!priorCalls.some(call => call.name === 'research_read')) {
        operation = 'read'; args = { path: 'original.txt' }
      } else if (!priorCalls.some(call => call.name === 'research_write' && JSON.parse(call.arguments).path === 'assessment.md')) {
        if (!results.some(result => result.text === 'Original acknowledged only by its file.'))
          throw new Error('Original operation was not reconciled after access recovery')
        operation = 'write'; args = { path: 'assessment.md', text: 'Original file received once. Scripted control; no scientific claim.' }
      } else {
        operation = 'finish'; args = { report: 'assessment.md' }
      }
    } else if (timeoutControl && completed && !timeoutRequested) {
      operation = 'write'; args = { path: 'request-scheduler-timeout', text: 'Scripted scheduler fixture only.' }
    } else if (timeoutControl && timeoutRequested && !observed) {
      operation = 'job'; args = { name: 'control' }
    } else if (working && !resumed && this.step === 2) {
      operation = 'pause'; args = { reason: 'The original control was submitted; inspect that job after review.', review_after_seconds: .08 }
    } else if (resumed && this.step === 0) {
      if (!priorCalls.some(call => call.name === 'research_run') || !priorCalls.some(call => call.name === 'research_write'))
        throw new Error('The original command and file creation are missing from native context')
      operation = 'job'; args = {}
    } else if (authorityOutage && resumed && !priorCalls.some(call => call.name === 'research_run'
        && JSON.parse(call.arguments).name === 'unaccepted')) {
      operation = 'run'; args = { name: 'unaccepted', script: 'check.py', memory_bytes: 67108864, threads: 1 }
    } else if (process.env.AUTOTQFT_MOCK_FILES_RETURN === 'pause') {
      if (this.step !== 0) throw new Error('Inference resumed after an accepted pause')
      operation = 'pause'; args = { reason: 'Initialization reviewed; inspect original output at next review.', review_after_seconds: .08 }
    } else if (!resumed && this.step === 0) {
      operation = 'write'; args = { path: 'check.py', text: `import os\nfrom pathlib import Path\nassert not any(k in os.environ for k in ('CODEX_HOME','AUTOTQFT_CODEX_HOME','OPENAI_API_KEY','AUTOTQFT_COMPARISON_TASK'))\nassert Path(${JSON.stringify(process.env.AUTOTQFT_MOCK_FILES_INPUT)}).read_text() == 'selected original'\nPath('observation.txt').write_text('read selected original; authentication absent')\nprint('COMPLETED_CONTROL')\n` }
      if (authorityOutage) args.text += 'with Path("executions.txt").open("a") as out: out.write("once\\n")\n'
    } else if (!resumed && this.step === 1) {
      operation = 'run'; args = { name: 'control', script: 'check.py', memory_bytes: 67108864, threads: 1 }
      if (eligible) args.eligible_destinations = eligible
      if (process.env.AUTOTQFT_MOCK_FILES_WALLTIME)
        args.walltime_seconds = JSON.parse(process.env.AUTOTQFT_MOCK_FILES_WALLTIME)
    } else if (!inventory) {
      operation = 'job'; args = {}
    } else if (!inspected) {
      operation = 'job'; args = { name: inventory.jobs[0].name }
    } else if (completed && !compactInspected && !timeoutControl && !accessLoss && !working) {
      operation = 'job'; args = { name: inventory.jobs[0].name, details: false }
    } else if (!completed) {
      const failure = results.find(r => ['failed', 'stopped', 'interrupted'].includes(r.status))
      if (failure) throw new Error(JSON.stringify(failure))
      await new Promise(resolve => setTimeout(resolve, 100))
      operation = 'job'; args = { name: 'control' }
    } else if (!results.some(r => r.file?.endsWith('assessment.md'))) {
      if (!results.some(r => r.output_tail?.includes('COMPLETED_CONTROL')))
        throw new Error('Named inspection did not expose the original output')
      operation = 'write'; args = { path: 'assessment.md', text: 'Scripted integration control only. See observation.txt. No phase assessment.\n' }
    } else {
      if (authorityOutage && !results.some(r => r.status === 'observation_unavailable' && r.control_operation === 'investment'))
        throw new Error('New computation was not refused during the authority outage')
      if (results.some(r => r.sha256)) throw new Error('Inference resumed after durable report delivery')
      operation = 'finish'; args = { report: 'assessment.md' }
    }
    this.step++
    const ordinal = options.messages.flatMap(m => m.content.filter(b => b.type === 'tool-call')).length + 1
    const id = ToolCallId(`files-${ordinal}`), name = `research_${operation}`, text = JSON.stringify(args)
    yield { type: 'block-start', index: 0, blockType: 'tool-call' }
    yield { type: 'tool-call-delta', index: 0, id, name, argumentsDelta: text }
    yield { type: 'block-end', index: 0, block: { type: 'tool-call', id, name, arguments: text } }
    yield { type: 'usage', usage: { inputTokens: 1, outputTokens: 1 } }
    yield { type: 'finish', reason: { kind: 'tool-calls' } }
  }
}
export const name = 'autotqft-mock-files'
export const inject = ['llm']
export function apply(ctx) {
  // Reproduce a provider keepalive left after the native runner has flushed
  // its session and disposed the application tree.
  setInterval(() => {}, 1000)
  ctx.llm.registerAdapter(['autotqft-mock'], new FileMock())
}
