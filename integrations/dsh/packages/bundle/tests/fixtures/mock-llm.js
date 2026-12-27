/**
 * Keyless scripted model for the composition smoke (NFR-5): a `LlmAdapter`
 * that answers one accounted finite-symmetry turn with fixed tool calls.
 * Step 1 calls the always-denied policy canary (a model-visible denial the
 * session log keeps) and `autotqft_finite_symmetry_propose` for two slots;
 * step 2 optionally validates the first record (`AUTOTQFT_MOCK_VALIDATE=1`);
 * step 3 can explicitly identify its retained proof (`AUTOTQFT_MOCK_IDENTIFY=1`);
 * the last step answers with the tool text. Test infrastructure only.
 */
import { LlmAdapter, ReasoningEffortId, ToolCallId } from '@deepseek-ai/dsh-llm'

const HIGH = ReasoningEffortId('high')
const MAX = ReasoningEffortId('max')
const CODES = (process.env.AUTOTQFT_MOCK_CODES ?? '0010,1101').split(',')
const PARAMETERS = process.env.AUTOTQFT_MOCK_PARAMETERS ? JSON.parse(process.env.AUTOTQFT_MOCK_PARAMETERS) : null
const PREFIX = process.env.AUTOTQFT_PROGRAM === 'symmetry' ? 'autotqft_symmetry' : 'autotqft_finite_symmetry'

function toolCall(id, name, args) {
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
    const record = /"candidate_record_id"\s*:\s*("(?:\\.|[^"\\])*")/.exec(text)
    const needsValidation = process.env.AUTOTQFT_MOCK_VALIDATE === '1' && record !== null && !/"outcome": ?"(verifier_positive_identity_terminal|verifier_positive|unresolved|verifier_rejection|unsupported)"/.test(text)
    if (process.env.AUTOTQFT_PROGRAM === 'method-development') {
      if (process.env.AUTOTQFT_MOCK_EXACT_TRANSPORT && !options.system?.includes('autoTQFT transport:'))
        throw new Error('Exact input guidance missing from the actual model prompt')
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
          python_source: process.env.AUTOTQFT_MOCK_EXACT_TRANSPORT
            ? 'def construct(parameters):\n    return {"received": parameters["n"], "constant": 59604644775390625}\n'
            : 'def construct(parameters):\n    return {"untrusted": True}\n',
          rationale: 'A disclosed interface control, not a research result.',
        })], 0)
      }
      else if (process.env.AUTOTQFT_MOCK_METHOD_ROUNDS && results.length >= 2
          && results.length < 2 + Number(process.env.AUTOTQFT_MOCK_METHOD_ROUNDS)) {
        yield* callBlocks([toolCall(`report-${results.length - 1}`, 'autotqft_method_development_run_method',
          { name: 'scripted-research', version: 1, slots: 1, parameters: [{}] })], 0)
      }
      else if (results.length === 2 && process.env.AUTOTQFT_MOCK_EXACT_TRANSPORT && !process.env.AUTOTQFT_MOCK_METHOD_REUSE) {
        const exact = process.env.AUTOTQFT_MOCK_EXACT_TRANSPORT === 'bare'
          ? { id: ToolCallId('exact-run'), name: 'autotqft_method_development_run_method',
            text: '{"name":"scripted-research","version":1,"slots":2,"parameters":[{"n":9007199254740993},{"n":59604644775390625}]}' }
          : toolCall('exact-run', 'autotqft_method_development_run_method', { name: 'scripted-research', version: 1, slots: 2,
            parameters: [{ n: { $integer: process.env.AUTOTQFT_MOCK_EXACT_TRANSPORT === 'runtime-limit'
              ? '1'.repeat(641) : '9007199254740993' } }, { n: { $integer: '59604644775390625' } }] })
        yield* callBlocks([exact], 0)
      }
      else if (process.env.AUTOTQFT_MOCK_EXACT_TRANSPORT === 'encoded'
        && results.length === (process.env.AUTOTQFT_MOCK_METHOD_REUSE ? 2 : 3)) {
        const reuse = process.env.AUTOTQFT_MOCK_METHOD_REUSE ? JSON.parse(process.env.AUTOTQFT_MOCK_METHOD_REUSE) : null
        yield* callBlocks([toolCall('exact-feedback', 'autotqft_method_development_feedback', {
          name: 'scripted-research', version: 1, report_reference: 'v0001/0001',
          ...(reuse ? { method_root: reuse.method_root } : {}),
        })], 0)
      }
      else if (needsValidation) yield* callBlocks([toolCall('method-validate', 'autotqft_method_development_validate', { candidate_record_id: JSON.parse(record[1]) })], 0)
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
      yield* callBlocks([toolCall('mock-validate', PREFIX + '_validate', { candidate_record_id: JSON.parse(record[1]) })], 0)
      return
    }
    const validation = /"validation_ordinal"\s*:\s*(\d+)/.exec(text)
    if (process.env.AUTOTQFT_MOCK_TQFT === '1' && validation) {
      const last = JSON.parse(results.at(-1).content.find(block => block.type === 'text').text)
      if (last.kind === 'worker_operation') {
        yield* callBlocks([toolCall('mock-wait-' + results.length, 'autotqft_operation', {
          action: 'wait', operation: last.operation,
        })], 0)
      } else if (last.verification_proved) {
        yield* callBlocks([toolCall('mock-qualify', 'autotqft_method_development_qualify_tqft', {
          result_id: last.retained_root_reference,
        })], 0)
      } else if (last.index?.branches?.bosonic_modular?.unitary) {
        yield* callBlocks([toolCall('mock-read', 'autotqft_method_development_read_tqft', {
          ordinal: last.ordinal, json_path: [...last.index.branches.bosonic_modular.data_path, 'normalized_S', 0],
        })], 0)
      } else {
        const row = JSON.parse(last.text)
        if (row.length !== 4 || !row.every(x => x.rat[0] === 1 && x.rat[1] === 2)) throw new Error('Expected the exact vacuum row')
        yield* textBlocks('Read the exact modular S vacuum row from the retained prediction.')
      }
      return
    }
    if (process.env.AUTOTQFT_MOCK_IDENTIFY === '1' && validation
      && !/"identification"\s*:/.test(text) && !/budget_exhausted.*validation/.test(text)) {
      yield* callBlocks([toolCall('mock-identify', PREFIX + '_identify', { validation_ordinal: Number(validation[1]) })], 0)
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
