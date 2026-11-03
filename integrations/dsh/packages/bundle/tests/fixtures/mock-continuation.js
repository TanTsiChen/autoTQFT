/** Native host lifetime controls. Scripted tool choices make no physics claim. */
import { LlmAdapter, LlmError, ToolCallId } from '@deepseek-ai/dsh-llm'

class ContinuationMock extends LlmAdapter {
  step = 0
  async resolveModel(provider, model) { return { provider, id: model, name: model } }
  async *stream(options) {
    const values = options.messages.flatMap(m => m.content.filter(b => b.type === 'tool-result')
      .flatMap(b => b.content.filter(c => c.type === 'text').map(c => c.text)))
      .flatMap(text => { try { return [JSON.parse(text)] } catch { return [] } })
    const first = process.env.AUTOTQFT_MOCK_ATTEMPT === '1'
    const mode = process.env.AUTOTQFT_MOCK_RETURN
    const quiet = mode === 'quiet-review'
    const firstStep = quiet ? 1 : 0
    if (mode === 'repeated-failure' && !first && Number(process.env.AUTOTQFT_MOCK_ATTEMPT) <= 3) {
      throw new LlmError('Injected repeated provider unavailability.', 'SERVER')
    }
    let operation, args
    if (quiet && this.step === 0) {
      operation = 'read'; args = { path: process.env.AUTOTQFT_MOCK_QUESTION }
    } else if (first && this.step === firstStep) {
      operation = 'write'; args = { path: 'original.py', text:
        "from pathlib import Path\nimport time\nwith Path('executions.txt').open('a') as f:f.write('once\\n')\n" +
        (quiet ? "deadline=time.monotonic()+45\nwhile not Path('continue.txt').exists():\n if time.monotonic()>deadline: raise TimeoutError('control was never reviewed')\n time.sleep(.02)\n"
               : "time.sleep(9)\n") +
        "Path('observation.txt').write_text('original command completed')\n" }
    } else if (first && this.step === firstStep + 1) {
      operation = 'run'; args = { name: 'original', script: 'original.py', memory_bytes: 67108864, threads: 1 }
    } else if (first && mode === 'repeated-failure') {
      throw new LlmError('Injected repeated provider unavailability.', 'SERVER')
    } else if (first && mode === 'failure') {
      throw new LlmError('Injected connection loss, not a scientific failure.', 'TRANSPORT')
    } else if (first && mode === 'websocket') {
      throw new LlmError('WebSocket closed 1000', 'PI_AI_ERROR')
    } else if (first && mode === 'unavailable') {
      throw new LlmError('Injected account unavailability.', 'AUTH')
    } else if (first && mode === 'interrupted') {
      process.kill(process.pid, 'SIGTERM')
      await new Promise(() => {})
      return
    } else if (first && mode === 'return') {
      yield { type: 'finish', reason: { kind: 'stop' } }
      return
    } else if (first) {
      if (values.some(v => v.review_at)) throw new Error('Inference resumed after pause')
      operation = 'pause'; args = { reason: 'Inspect the existing quiet command on the next review.', review_after_seconds: .05 }
      if (mode === 'completion-review') {
        args.review_after_seconds = 120
        args.review_jobs = [values.find(v => typeof v.name === 'string' && v.requirements).name]
      }
    } else if (this.step === firstStep) {
      operation = 'job'; args = {} // Reconnect by observing, never resubmit.
    } else if (quiet && Number(process.env.AUTOTQFT_MOCK_ATTEMPT) >= 3 &&
               !values.some(v => v.file?.endsWith('continue.txt'))) {
      operation = 'write'; args = { path: 'continue.txt', text: 'A scripted decision after two quiet reviews.\n' }
    } else if (!values.some(v => v.jobs?.some(j => j.status === 'completed'))) {
      operation = 'pause'; args = { reason: 'Original command still running; review again.', review_after_seconds: .05 }
    } else if (!values.some(v => v.file?.endsWith('assessment.md'))) {
      operation = 'write'; args = { path: 'assessment.md', text:
        'Scripted operational control. Original observation.txt received; no physical claim.\n' }
    } else {
      operation = 'finish'; args = { report: 'assessment.md', files: ['observation.txt'] }
    }
    this.step++
    const id = ToolCallId(`continuation-${this.step}`), name = `research_${operation}`, text = JSON.stringify(args)
    yield { type: 'block-start', index: 0, blockType: 'tool-call' }
    yield { type: 'tool-call-delta', index: 0, id, name, argumentsDelta: text }
    yield { type: 'block-end', index: 0, block: { type: 'tool-call', id, name, arguments: text } }
    yield { type: 'usage', usage: { inputTokens: 1, outputTokens: 1 } }
    yield { type: 'finish', reason: { kind: 'tool-calls' } }
  }
}
export const name = 'autotqft-mock-continuation'
export const inject = ['llm']
export function apply(ctx) {
  ctx.llm.registerAdapter(['autotqft-mock'], new ContinuationMock())
}
