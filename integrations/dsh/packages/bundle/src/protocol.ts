/**
 * Language-neutral vocabulary shared by the TypeScript plugins and the Python
 * worker (`autotqft.dshworker`). Mirrors `integrations/dsh/contracts/`.
 * Nothing here carries scientific authority.
 * @module @autotqft/dsh-bundle/protocol
 */

/** The literal every autoTQFT proposal-side artifact must carry. */
export const AUTHORITY = 'untrusted_proposal_only_no_verdict_no_writer'

/** Verb roles from `autotqft-program@v1`. */
export type VerbRole = 'describe' | 'propose' | 'materialize' | 'validate' | 'knowledge' | 'propose_program' | 'author' | 'check' | 'plan' | 'execute' | 'analyze' | 'assess' | 'dispatch'

/** Firewall classes from `autotqft-program@v1`. */
export type FirewallClass = 'source_blind' | 'target_blind' | 'target_aware' | 'prepared_context' | 'literature_informed' | 'external_rows' | 'none'

/** One verb as the worker advertises it (a projection of the program manifest). */
export interface WorkerVerb {
  readonly name: string
  readonly role: VerbRole
  readonly firewall_class: FirewallClass
  readonly description: string
  /** JSON Schema (object root) for the verb arguments; the tools plugin projects it. */
  readonly parameters: Record<string, unknown>
  readonly output_schema: Record<string, unknown>
}

/** One program as the worker advertises it. */
export interface WorkerProgram {
  readonly name: string
  readonly version: string
  readonly coordinate: 'category' | 'symmetry' | 'lattice' | 'numerical' | 'comparison' | 'check' | 'symbolic' | 'operator'
  readonly firewall_class: 'source_blind' | 'target_blind' | 'target_aware' | 'literature_informed' | 'prepared_context'
  readonly constructor_state: 'exists' | 'proposal_only'
  readonly heavy: boolean
  readonly allowed_dsh_tools: readonly string[]
  readonly verbs: readonly WorkerVerb[]
}

/** `hello` result: worker identity bound into the run manifest. */
export interface WorkerHello {
  readonly selected_program?: string
  readonly module: string
  readonly python_version: string
  readonly checkout_commit: string | null
  readonly dirty_tree: boolean | null
  readonly checkout_kind: 'main-worktree' | 'branch-worktree' | 'detached-worktree' | null
  readonly programs: readonly WorkerProgram[]
}

/** Typed scientific and operational nonresults the worker may return instead of a value. */
export type WorkerErrorClass = 'unsupported' | 'unresolved' | 'implementation_failure' | 'budget_exhausted' | 'invalid_request' | 'investment_required'

/** JSON-RPC error `data` shape from the worker. */
export interface WorkerErrorData {
  readonly class: WorkerErrorClass
  readonly reason: string
}

/** Model-facing tool name for a program verb. */
export function toolName(program: string, verb: string): string {
  return `autotqft_${program.replace(/-/g, '_')}_${verb}`
}
