/**
 * Keyless scripted model for the composition smoke (NFR-5): a `LlmAdapter`
 * that answers one accounted finite-symmetry turn with fixed tool calls.
 * Step 1 calls the always-denied policy canary (a model-visible denial the
 * session log keeps) and `autotqft_finite_symmetry_propose` for two slots;
 * step 2 optionally validates the first record (`AUTOTQFT_MOCK_VALIDATE=1`);
 * the last step answers with the tool text. Test infrastructure only.
 */
import { LlmAdapter, ReasoningEffortId, ToolCallId } from '@deepseek-ai/dsh-llm'

const HIGH = ReasoningEffortId('high')
const MAX = ReasoningEffortId('max')
const CODES = (process.env.AUTOTQFT_MOCK_CODES ?? '0010,1101').split(',')
const PARAMETERS = process.env.AUTOTQFT_MOCK_PARAMETERS ? JSON.parse(process.env.AUTOTQFT_MOCK_PARAMETERS) : null
const PREFIX = process.env.AUTOTQFT_PROGRAM === 'symmetry' ? 'autotqft_symmetry' : 'autotqft_finite_symmetry'

function toolCall(id, name, args) {
  if (name === 'autotqft_method_development_apply_method') args = { ...args, parameters: JSON.stringify(args.parameters) }
  const text = JSON.stringify(args)
  return { id: ToolCallId(id), name, text }
}

function* callBlocks(calls, first) {
  let index = first
  for (const call of calls) {
    yield { type: 'block-start', index, blockType: 'tool-call' }
    yield { type: 'tool-call-delta', index, id: call.id, name: call.name, argumentsDelta: call.text }
    yield { type: 'block-end', index, block: { type: 'tool-call', id: call.id, name: call.name, arguments: call.text } }
    index += 1
  }
  yield { type: 'usage', usage: { inputTokens: 10, outputTokens: 5 } }
  yield { type: 'finish', reason: { kind: 'tool-calls' } }
}

function* textBlocks(text) {
  yield { type: 'block-start', index: 0, blockType: 'text' }
  yield { type: 'text-delta', index: 0, text }
  yield { type: 'block-end', index: 0, block: { type: 'text', text } }
  yield { type: 'usage', usage: { inputTokens: 7, outputTokens: 5 } }
  yield { type: 'finish', reason: { kind: 'stop' } }
}

class AutotqftMockAdapter extends LlmAdapter {
  async resolveModel(provider, model) {
    return { provider, id: model, name: model, reasoning: { efforts: [{ id: HIGH, name: 'High' }, { id: MAX, name: 'Max' }], defaultEffort: HIGH } }
  }

  async * stream(options) {
    const results = options.messages.flatMap(message => message.content.filter(block => block.type === 'tool-result'))
    const text = results.map(block => block.content.filter(b => b.type === 'text').map(b => b.text).join('')).join('\n')
    const record = /theory-candidate-sha256:[0-9a-f]{64}/.exec(text)
    const needsValidation = process.env.AUTOTQFT_MOCK_VALIDATE === '1' && record !== null && !/"outcome": ?"(verifier_positive_identity_terminal|unresolved|verifier_rejection|unsupported)"/.test(text)
    if (process.env.AUTOTQFT_PROGRAM === 'method-development') {
      if (process.env.AUTOTQFT_MOCK_EXACT_JSON) {
        const name = 'exact-transport'
        const calls = [
          ['propose_method', { name, statement: {
            subject: 'Exact-data transport control', assumptions: ['No category or theorem claim'],
            theorem_dependencies: [], input_domain: { description: 'Exact JSON payload', parameter_schema: { type: 'object' } },
            output_profile: 'untrusted-research-report', intended_benefit: 'Exercise exact data delivery',
          }, python_source: 'def construct(parameters):\n    return {"echo": parameters, "approximate": 1.25}\n', rationale: 'A disclosed transport fixture.' }],
          ['run_method', { name, slots: 1, parameters: '[{"duplicate": 1, "duplicate": 2}]' }],
          ['run_method', { name, slots: 1, parameters: process.env.AUTOTQFT_MOCK_EXACT_JSON }],
          ['feedback', { name, report_reference: 'v0001/0001' }],
          ['read_method', { name, report_reference: 'v0001/0001' }],
        ]
        if (results.length < calls.length) {
          const [verb, args] = calls[results.length]
          yield* callBlocks([toolCall(`exact-${results.length}`, `autotqft_method_development_${verb}`, args)], 0)
        } else yield* textBlocks('Exact transport fixture completed; no scientific verdict.')
        return
      }
      if (results.length === 0) yield* callBlocks([toolCall('method-description', 'autotqft_method_development_describe', {})], 0)
      else if (results.length === 1 && process.env.AUTOTQFT_MOCK_METHOD_REUSE) {
        yield* callBlocks([toolCall('method-reuse', 'autotqft_method_development_apply_method',
          JSON.parse(process.env.AUTOTQFT_MOCK_METHOD_REUSE))], 0)
      }
      else if (results.length === 1 && process.env.AUTOTQFT_MOCK_METHOD_PROPOSE === '1') {
        yield* callBlocks([toolCall('method-proposal', 'autotqft_method_development_propose_method', {
          name: 'scripted-research',
          statement: {
            subject: 'A scripted untrusted report for the launch contract test',
            assumptions: ['No scientific claim'], theorem_dependencies: [],
            input_domain: { description: 'An empty test input', parameter_schema: { type: 'object' } },
            output_profile: 'untrusted-research-report', intended_benefit: 'Exercise method reporting without certification',
          },
          python_source: 'def construct(parameters):\n    return {"untrusted": True}\n',
          rationale: 'A disclosed interface control, not a research result.',
        })], 0)
      }
      else if (needsValidation) yield* callBlocks([toolCall('method-validate', 'autotqft_method_development_validate', { candidate_record_id: record[0] })], 0)
      else yield* textBlocks(`Scripted category proposer inspected its execution grant: ${text.slice(0, 400)}`)
      return
    }
    if (results.length === 0) {
      yield* callBlocks([
        toolCall('mock-canary', 'autotqft_policy_canary', {}),
        toolCall('mock-propose', PREFIX + '_propose', PARAMETERS
          ? { slots: PARAMETERS.length, parameters: PARAMETERS } : { slots: CODES.length, matrix_codes: CODES }),
      ], 0)
      return
    }
    if (needsValidation) {
      yield* callBlocks([toolCall('mock-validate', PREFIX + '_validate', { candidate_record_id: record[0] })], 0)
      return
    }
    yield* textBlocks(`mock proposer done: ${text.slice(0, 400)}`)
  }
}

export const name = 'autotqft-mock-llm'
export const inject = ['llm']

export function apply(ctx) {
  ctx.llm.registerAdapter(['autotqft-mock'], new AutotqftMockAdapter())
}
