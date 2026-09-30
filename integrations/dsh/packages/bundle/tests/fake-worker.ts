/** A fake `ctx.autotqftWorker` for keyless tests: serves one program, records calls, never touches Python. */
import type { WorkerHello, WorkerProgram } from '../src/protocol.js'
import { WorkerError } from '../src/worker.js'

export const PROGRAM: WorkerProgram = {
  name: 'finite-symmetry',
  version: '0.1.0',
  coordinate: 'symmetry',
  firewall_class: 'source_blind',
  constructor_state: 'exists',
  heavy: false,
  allowed_dsh_tools: ['skill'],
  verbs: [
    { name: 'describe', role: 'describe', firewall_class: 'none', description: 'Describe the program.', parameters: { type: 'object', properties: {} }, output_schema: { type: 'object' } },
    { name: 'propose', role: 'propose', firewall_class: 'source_blind', description: 'Propose slots.', parameters: { type: 'object', properties: { slots: { type: 'integer', minimum: 1, maximum: 4 } }, required: ['slots'] }, output_schema: { type: 'object' } },
    // A propose verb that declares how many admitted experiments it charged, like method-development's run_method.
    { name: 'run_method', role: 'propose', firewall_class: 'source_blind', description: 'Run experiments.', parameters: { type: 'object', properties: { slots: { type: 'integer', minimum: 1, maximum: 4 } }, required: ['slots'] }, output_schema: { type: 'object' } },
    { name: 'validate', role: 'validate', firewall_class: 'none', description: 'Validate one candidate.', parameters: { type: 'object', properties: { candidate_record_id: { type: 'string' } }, required: ['candidate_record_id'] }, output_schema: { type: 'object' } },
    // A verb above its program's firewall class: registered by the tools plugin but never allowed by the policy.
    { name: 'lookup', role: 'knowledge', firewall_class: 'external_rows', description: 'Read external rows.', parameters: { type: 'object', properties: {} }, output_schema: { type: 'object' } },
  ],
}

export function fakeWorker(runRoot: string, program: WorkerProgram = PROGRAM): { calls: Array<[string, Record<string, unknown>]>; service: Record<string, unknown> } {
  const calls: Array<[string, Record<string, unknown>]> = []
  const hello: WorkerHello = { module: 'autotqft.dshworker', python_version: '3.12.3', checkout_commit: 'c'.repeat(40), dirty_tree: false, checkout_kind: 'main-worktree', programs: [program] }
  const service = {
    config: { python: 'python', checkout: '/checkout', runRoot, program: program.name, requestTimeoutMs: 1000 },
    ready: Promise.resolve(hello),
    hello,
    programs: [program],
    workerExitState: 'disposed',
    async callText(method: string, params: Record<string, unknown>): Promise<string> {
      return JSON.stringify(await this.call(method, params))
    },
    async call(method: string, params: Record<string, unknown>): Promise<unknown> {
      calls.push([method, params])
      if (method === 'finite-symmetry.propose') {
        if (params.slots === 99) throw new WorkerError({ class: 'invalid_request', reason: 'slots out of range' }, -32010)
        const slots = typeof params.slots === 'number' ? params.slots : 1
        return { authority: 'untrusted_proposal_only_no_verdict_no_writer', candidates: Array.from({ length: slots }, (_, i) => ({ ordinal: i + 1, candidate_record_id: 'theory-candidate-sha256:' + String(i + 1).repeat(64), outcome: 'proposed' })) }
      }
      if (method === 'finite-symmetry.run_method') {
        // Every admitted experiment is charged, even when none writes a candidate.
        const slots = typeof params.slots === 'number' ? params.slots : 1
        return { authority: 'untrusted_proposal_only_no_verdict_no_writer', slots_charged: slots, candidates: [], experiments: Array.from({ length: slots }, (_, i) => ({ reference: `v0001/${String(i + 1).padStart(4, '0')}`, classification: 'implementation_failure' })) }
      }
      if (method === 'finite-symmetry.validate') return { authority: 'untrusted_proposal_only_no_verdict_no_writer', outcome: 'verifier_rejection' }
      return { authority: 'untrusted_proposal_only_no_verdict_no_writer', ok: true }
    },
  }
  return { calls, service }
}
