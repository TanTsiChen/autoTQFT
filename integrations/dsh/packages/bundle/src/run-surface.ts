/**
 * The accounted one-shot surface: runs a canary denial, creates one Agent,
 * drives the task and due numerical reviews, joins the accounting and worker ledgers,
 * copies the session log, writes `autotqft-dsh-run@v1` last, and exits.
 * @module @autotqft/dsh-bundle/run-surface
 */

import { SHARED_TOOLS } from './tools.js'
import { createHash, randomUUID } from 'node:crypto'
import { copyFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { basename, dirname, join } from 'node:path'
import { zstdDecompressSync } from 'node:zlib'
import type { Context } from '@deepseek-ai/cordis'
import z from '@deepseek-ai/schemastery'
import { brandString } from '@deepseek-ai/dsh-brand'
import { installModelSelection } from '@deepseek-ai/dsh-agent'
import type { ModelSelectionRef } from '@deepseek-ai/dsh-agent'
import type {} from '@deepseek-ai/dsh-agent-default-model'
import { createUserMessage } from '@deepseek-ai/dsh-llm'
import { inferenceFailure } from './inference-failure.js'
import type { LlmFailure } from '@deepseek-ai/dsh-llm'
import type { ToolCallId } from '@deepseek-ai/dsh-llm'
import { SessionSeq } from '@deepseek-ai/dsh-session'
import type { SessionHeader, SessionId } from '@deepseek-ai/dsh-session'
import type {} from '@deepseek-ai/dsh-session-persistence'
import type {} from '@deepseek-ai/cordis-plugin-loader'
import type {} from '@deepseek-ai/dsh-cmdline'
import { AUTHORITY } from './protocol.js'
import { CANARY_TOOL } from './policy.js'
import type {} from './policy.js'
import type {} from './accounting.js'
import type {} from './run-startup.js'
import { WorkerError } from './worker.js'
import { parseExactJson } from './exact-json.js'
import { restoreSessionImages } from './session-images.js'

export const name = 'autotqft-run-surface'
export const inject = ['agentDefaultModel', 'agents', 'sessions', 'tools', 'autotqftWorker', 'autotqftPolicy', 'autotqftAccounting', 'autotqftRunStartup']

export interface Config {
  task: string
  /** Pinned dsh tag recorded into the manifest; the vitest pin test checks it against pin.json. */
  pinnedTag: string
  dshVersion: string
  bundleVersion: string
  /** Profile name recorded into the manifest; the launcher sets it. */
  profile: string
  /** `$DSH_HOME` of this run, where the installed bundle patches are digested from. */
  dshHome: string
  /** Optional caller-declared wall allowance (seconds), informational, not enforced here. */
  wallSeconds: number | null
  /** Empty string means not inside tmux. */
  tmuxSession: string
  /** Base dsh tools that may stay registered (hidden by `restrict()`) without counting as profile drift. */
  permittedBaseTools: string[]
}

export const Config: z<Config> = z.object({
  task: z.string().required(),
  pinnedTag: z.string().default('dsh-v0.1.2-rc.1'),
  dshVersion: z.string().default('0.1.2-rc.1'),
  bundleVersion: z.string().default('0.1.0'),
  profile: z.string().default('autotqft-run'),
  dshHome: z.string().default(''),
  wallSeconds: z.union([z.number().min(1), z.const(null)]).default(null),
  tmuxSession: z.string().default(''),
  permittedBaseTools: z.array(z.string()).default([]),
})

export const internals: { stdout: { write(chunk: string): unknown }; stderr: { write(chunk: string): unknown } } = {
  stdout: process.stdout,
  stderr: process.stderr,
}

function sha256(raw: string | Buffer): string {
  return createHash('sha256').update(raw).digest('hex')
}

interface WorkerLedger {
  candidates?: Array<Record<string, unknown>>
  validations?: Array<Record<string, unknown>>
  errors?: Array<Record<string, unknown>>
  lattice_proposal?: {
    input_binding: { sha256: string; byte_count: number }
    revisions: Array<{ revision: string; status: string; artifact: string; model_binding: { sha256: string; byte_count: number } }>
    responses: unknown[]
    decision?: { resource: string; sha256: string; byte_count: number } | null
  }
  numerical_study?: {
    input_bindings: Record<string, { sha256: string; byte_count: number }>
    plans: unknown[]
    runs: Array<{ plan: string; status: string; resource: string; sha256: string; byte_count: number }>
    analysis: { resource: string; sha256: string; byte_count: number } | null
    research_pause?: { reason: string; evidence: unknown[] }
    execution?: { job: string; request: { sha256: string; byte_count: number }; state: string; collection: { sha256: string; byte_count: number } | null }
    jobs?: Record<string, unknown>
    measurements?: Array<{ resource: string; sha256: string; byte_count: number }>
    size_analyses?: Array<{ resource: string; sha256: string; byte_count: number }>
    sector_analyses?: Array<{ resource: string; sha256: string; byte_count: number }>
  }
  proposal_check?: {
    input_binding: { sha256: string; byte_count: number }
    calculations: Array<{ resource: string; sha256: string; byte_count: number }>
    report: { resource: string; sha256: string; byte_count: number } | null
  }
  target_comparison?: {
    input_binding: { sha256: string; byte_count: number }
    assessment: { resource: string; sha256: string; byte_count: number } | null
    quantity_comparisons?: Array<{ resource: string; sha256: string; byte_count: number }>
  }
  symbolic_study?: {
    input_binding: { sha256: string; byte_count: number }
    context_mode: 'physical-only' | 'target-aware'
    research: Array<{ resource: string; sha256: string; byte_count: number }>
  }
  method_development?: {
    methods: Array<{ name: string; latest_version: number; concluded: { outcome: string } | null }>
    versions: Array<{ name: string; version: number }>
    experiments: Array<{ name: string; version: number; classification: string | null; reuse_of: string | null; candidate_record_id: string | null }>
    reuses: Array<{ method_root: string; name: string; version: number; inputs: number }>
    conclusions: Array<{ name: string; outcome: string }>
  }
}

const STAGES = new Set(['completion', 'verification', 'identity', 'retention'])
const RULESET_KINDS = new Set(['deterministic_enumerator', 'untrusted_worker'])

/** Digest the installed patch of one bundle; `null` when it is not where the launcher installs it. */
function bundleDigest(dshHome: string, profile: string, pkg: string): { name: string; version: string; digest: string } | null {
  if (dshHome === '') return null
  const candidates = [join(dshHome, 'profiles', profile, 'node_modules', pkg), join(dshHome, 'profiles', 'node_modules', pkg)]
  for (const dir of candidates) {
    const patch = join(dir, 'cordis.patch.yml')
    const manifest = join(dir, 'package.json')
    if (!existsSync(patch) || !existsSync(manifest)) continue
    try {
      const version = (JSON.parse(readFileSync(manifest, 'utf8')) as { version?: string }).version ?? '0.0.0'
      return { name: pkg, version, digest: `sha256:${sha256(readFileSync(patch))}` }
    } catch {
      return null
    }
  }
  return null
}

/** Digest of the profile patch copy the launcher installed into `$DSH_HOME/profiles/<profile>/`. */
function profilePatchDigest(dshHome: string, profile: string): string | null {
  if (dshHome === '') return null
  const patch = join(dshHome, 'profiles', profile, 'cordis.patch.yml')
  if (!existsSync(patch)) return null
  return `sha256:${sha256(readFileSync(patch))}`
}

/**
 * Profile drift: the installed bundle patch and the installed profile patch
 * must be byte-identical to the checkout's; the tool roster the policy
 * allowed must equal the roster the served program manifests declare (their
 * verbs plus allowed dsh tools plus the listing tool); and every tool the
 * dsh registry actually holds must be either in that roster or one of the
 * base tools the profile declares as permitted-but-restricted. A base tool
 * re-enabled by any patch layer therefore ends the run as the typed
 * terminal `profile_drift` even though `restrict()` hides it from the model.
 */
export function profileDrift(input: {
  installedBundleDigest: string | null
  checkoutBundlePatch: Buffer | null
  installedProfileDigest?: string | null
  checkoutProfilePatch?: Buffer | null
  allowed: ReadonlySet<string>
  registered?: readonly string[]
  permittedBaseTools?: readonly string[]
  programs: ReadonlyArray<{ name: string; allowed_dsh_tools: readonly string[]; verbs: ReadonlyArray<{ name: string; firewall_class: string }>; firewall_class: string }>
}): string | null {
  if (input.installedBundleDigest === null || input.checkoutBundlePatch === null) return 'bundle patch digest unavailable'
  const expectedDigest = `sha256:${sha256(input.checkoutBundlePatch)}`
  if (expectedDigest !== input.installedBundleDigest) return `installed bundle patch ${input.installedBundleDigest} differs from the checkout's ${expectedDigest}`
  if (input.checkoutProfilePatch !== undefined) {
    if (input.installedProfileDigest === null || input.installedProfileDigest === undefined || input.checkoutProfilePatch === null) return 'profile patch digest unavailable'
    const expectedProfile = `sha256:${sha256(input.checkoutProfilePatch)}`
    if (expectedProfile !== input.installedProfileDigest) return `installed profile patch ${input.installedProfileDigest} differs from the checkout's ${expectedProfile}`
  }
  const rank: Record<string, number> = { none: 0, source_blind: 1, target_blind: 1, prepared_context: 1, literature_informed: 2, target_aware: 2, external_rows: 3 }
  const expected = new Set<string>(SHARED_TOOLS)
  for (const program of input.programs) {
    for (const tool of program.allowed_dsh_tools) expected.add(tool)
    for (const verb of program.verbs) {
      if ((rank[verb.firewall_class] ?? 0) > (rank[program.firewall_class] ?? 0)) continue
      expected.add(`autotqft_${program.name.replace(/-/g, '_')}_${verb.name}`)
    }
  }
  const allowed = [...input.allowed].sort()
  const declared = [...expected].sort()
  if (allowed.length !== declared.length || allowed.some((tool, i) => tool !== declared[i])) return `tool roster ${JSON.stringify(allowed)} differs from the declared roster ${JSON.stringify(declared)}`
  if (input.registered !== undefined) {
    const permitted = new Set<string>([...allowed, CANARY_TOOL, ...input.permittedBaseTools ?? []])
    const stray = input.registered.filter(tool => !permitted.has(tool)).sort()
    if (stray.length > 0) return `registered tools ${JSON.stringify(stray)} are outside the declared roster and the profile's permitted base tools`
  }
  return null
}

const CANDIDATE_OUTCOMES = new Set(['proposed', 'malformed_or_off_stratum', 'exact_parameter_rejection', 'complete_materialization_only', 'unsupported', 'verifier_rejection', 'unresolved', 'verifier_positive', 'verifier_positive_identity_terminal'])

type NumericalTurnOutcome = 'completed' | 'failed' | 'interrupted' | 'unavailable'

/** Retry the native transient classes; credentials/quota need operator action. */
export function numericalTurnOutcome(kind: string | null, failure?: LlmFailure | null, retryExhausted = false): NumericalTurnOutcome {
  if (kind === 'error' && (retryExhausted || failure && !inferenceFailure(failure).retryable)) return 'unavailable'
  return kind === 'completed' ? 'completed' : kind === 'error' ? 'failed' : 'interrupted'
}

/** C supplies attention times; only the existing numerical agent interprets outputs.
 * The harness retries unchanged waiting requests; it never selects new work,
 * changes scientific settings, reviews, collects, cancels or freezes results.
 * Failed inference backs off while execution/retry remains supervised. An
 * explicit interruption returns with accepted jobs unchanged.
 */
export async function reviewNumericalJobs(
  call: (method: string, params: Record<string, unknown>) => Promise<unknown>,
  followup: (message: string) => Promise<NumericalTurnOutcome>,
  sleep: (ms: number) => Promise<void> = ms => new Promise(resolve => setTimeout(resolve, ms)),
  now: () => number = Date.now,
  initialOutcome: NumericalTurnOutcome = 'completed',
): Promise<'inference_retries_exhausted' | undefined> {
  // If a model ignores a due review, remind it at the declared cadence rather
  // than issuing consecutive inference turns against the same observation.
  const reminded = new Map<string, { token: string; at: number }>()
  const refused = new Map<string, { reason: string; retryAt: number }>()
  const maxInferenceRetries = 5
  if (initialOutcome === 'interrupted' || initialOutcome === 'unavailable') return
  let retryAt: number | null = initialOutcome === 'failed' ? now()+30_000 : null
  let failures = initialOutcome === 'failed' ? 1 : 0
  for (;;) {
    const ledger = await call('ledger', {}) as WorkerLedger
    const study = ledger.numerical_study
    if (study === undefined || study.analysis !== null || study.research_pause !== undefined) return
    // Bound consecutive failed inference, not scientific turns or job lifetime.
    // A committed analysis/pause takes precedence. Accepted C jobs keep their
    // own lifetime after this caller returns for explicit operator recovery.
    if (failures > maxInferenceRetries) {
      internals.stderr.write('autotqft-run: automatic numerical inference retries exhausted; inspect the retained failure and original jobs before explicitly resuming. Accepted jobs are unchanged.\n')
      return 'inference_retries_exhausted'
    }
    const hasPending = Object.values(study.jobs ?? {}).some(job => (job as { collection: unknown }).collection === null)
    if (!hasPending && retryAt === null) return
    const view = (hasPending ? await call('numerical-study.inspect', {}) : { jobs: {} }) as { jobs: Record<string, {
      computation_collected: boolean
      job?: string
      last_observation: { state: string; reason?: string }
      review: { next_review_at: number | null; interval_seconds: number; kind: string | null }
    }> }
    const temporarilyWaiting = (job: (typeof view.jobs)[string]) =>
      job.last_observation.state === 'PREPARED'
      && ['waiting_for_resources', 'host_observation_unavailable'].includes(job.last_observation.reason ?? '')
    // Retry the already-authorized frozen request independently of agent reviews.
    // C remains a job tool; it does not gain a queue or scientific policy.
    for (const [key, job] of Object.entries(view.jobs)) {
      if (!job.computation_collected && temporarilyWaiting(job)) {
        if (now() < (refused.get(key)?.retryAt ?? 0)) continue
        try {
          view.jobs[key] = await call('numerical-study.submit', job.job ? { job: job.job } : { experiment_id: key }) as typeof job
          refused.delete(key)
        } catch (error) {
          if (!(error instanceof WorkerError) || !['invalid_request', 'unsupported', 'unresolved'].includes(error.data.class)) throw error
          // A refused request remains refused. Other jobs still need attention,
          // and retrying this same identity must not require successful inference.
          refused.set(key, { reason: error.data.reason,
            retryAt: now() + Math.max(30_000, job.review.interval_seconds * 1000) })
        }
      } else {
        refused.delete(key)
      }
    }
    const pending = Object.entries(view.jobs).filter(([, job]) => !job.computation_collected)
    if (pending.length === 0 && retryAt === null) return
    const due: string[] = []
    let delay = 30_000 // Observe terminal transitions even before a long review interval expires.
    for (const [key, job] of pending) {
      // Elapsed waiting or computation time merits review even without new
      // output. The same durable review clock covers every pending request.
      const refusal = refused.get(key)
      const kind = refusal ? 'submission_refused' : job.review.kind ?? job.last_observation.state
      const token = refusal ? `${kind}:${refusal.reason}` : `${kind}:${String(job.review.next_review_at)}`
      const previous = reminded.get(key)
      const at = Math.max(refusal ? 0 : (job.review.next_review_at ?? 0) * 1000, previous?.token === token ? previous.at : 0)
      if (refusal) delay = Math.min(delay, Math.max(1, refusal.retryAt - now()))
      if (at <= now()) {
        due.push(`${key} (${kind})`)
        reminded.set(key, { token, at: now() + job.review.interval_seconds * 1000 })
      } else delay = Math.min(delay, at - now())
    }
    if (retryAt !== null) delay = Math.min(delay, Math.max(1, retryAt - now()))
    if ((due.length > 0 || retryAt !== null) && now() >= (retryAt ?? 0)) {
      const recovery = retryAt === null ? '' : 'The previous inference turn failed. Re-read retained job and evidence state before continuing; do not duplicate already accepted work. '
      const refusals = [...refused].map(([key, error]) => `${key}: ${error.reason}`).join('\n')
      const outcome = await followup(`${recovery}Numerical ${pending.length ? 'job' : 'research'} review is due${pending.length ? ': '+(due.length ? due.join(', ') : pending.map(([key]) => key).join(', ')) : ' after an interrupted inference turn'}. Read the current execution_authorization; an explicitly authorized update supersedes historical resource notes without changing the physical evidence. Review the study even if job state or output has not changed. Inspect relevant execution evidence, elapsed waiting/computation time, resource estimates and the remaining scientific questions. For PREPARED work, compare requirements, authorized capacity, current contention and completed comparable costs. This harness retries temporary resource waits. Revise memory_bytes only when cost evidence justifies it, preserving scientific settings and spare capacity; an estimate above observed headroom does not prove physical infeasibility. Continued waiting should identify a plausible release condition or useful independent work, not just a longer review interval. If no productive next step remains, explicitly review whether to seek resources or defer the unstarted attempt. Deferral uses stop with explanatory review_notes, then collect its operational nonresult; retain the missing evidence and continuation in analysis. Collection is evidence completeness, not an obligation to wait indefinitely. Do not abandon a feasible necessary calculation because its estimate needs correction. For running work, assess initialization, numerical progress and whether continued computation remains justified. Record the evidence, decision and next review interval; use a short interval until numerical initialization is confirmed. For terminal jobs, collect and assess the original output. Scientific correctness and accuracy come first; elapsed time, estimate overruns or silence alone do not justify cancellation or a physical conclusion. Choose subsequent work or a supported stopping decision yourself.${refusals ? '\nAutomatic submission refusals (original jobs and execution checks are unchanged; these are operational issues, not scientific results):\n'+refusals : ''}`)
      if (outcome === 'interrupted' || outcome === 'unavailable') return
      if (outcome === 'failed') {
        const backoff = Math.min(300_000, 30_000 * 2 ** Math.min(failures++, 4))
        retryAt = now() + backoff
        if (failures <= maxInferenceRetries)
          internals.stderr.write(`autotqft-run: numerical inference unavailable; retry in ${backoff / 1000}s. Accepted jobs remain supervised.\n`)
      } else {
        retryAt = null
        failures = 0
      }
    } else await sleep(delay)
  }
}

async function run(ctx: Context, config: Config, exit: (code: number) => void): Promise<void> {
  await ctx.get('loader')?.await()
  const worker = ctx.autotqftWorker
  await worker.ready
  const policy = ctx.autotqftPolicy
  const ledger = ctx.autotqftAccounting
  const root = worker.config.runRoot
  if (root === '') throw new Error('autotqft-run requires AUTOTQFT_RUN_ROOT')
  mkdirSync(join(root, 'session'), { recursive: true })
  const hello = worker.hello
  const startedUtc = new Date().toISOString().replace(/\.\d{3}Z$/, 'Z')
  const startedAt = Date.now()
  const cpuStart = process.cpuUsage()

  // Canary: a run without a working policy never starts.
  const canary = await ctx.tools.execute({
    callId: brandString<ToolCallId>('autotqft-canary'),
    name: CANARY_TOOL,
    arguments: {},
    signal: new AbortController().signal,
  })
  if (canary.isError !== true) throw new Error('autotqft policy canary was not denied; refusing to run')
  const registeredTools = ctx.tools.schemas().map(schema => schema.name).sort()

  const selection = ctx.agentDefaultModel.currentSelection()
  const resumeRoot = process.env.AUTOTQFT_RESUME_RUN
  let resumeId: SessionId | undefined
  if (resumeRoot !== undefined) {
    const prior = JSON.parse(readFileSync(join(resumeRoot, 'autotqft-dsh-run.json'), 'utf8'))
    const body = prior.body
    const log = readFileSync(join(resumeRoot, 'session/session.jsonl'))
    if (!['lattice-proposal', 'proposal-check'].includes(worker.config.program) || body.program.name !== worker.config.program ||
        !['failed', 'interrupted'].includes(body.terminal.state) || body.dsh.profile !== config.profile ||
        body.dsh.route !== selection.provider || body.dsh.model !== selection.model ||
        body.dsh.reasoning_effort !== (selection.reasoningEffort ?? null) ||
        body.session.session_log_sha256 !== sha256(log) ||
        JSON.stringify(body.dsh.tool_roster) !== JSON.stringify([...policy.allowed].sort())) {
      throw new Error('Session recovery requires an intact interrupted run with the same role, tools and model selection')
    }
    // Import the original native session into this invocation's private home.
    // DSH validates/reconstructs its transcript; the original run stays frozen.
    const backend = readFileSync(join(resumeRoot, 'session/backend-session.jsonl.zstd'))
    const header = JSON.parse(zstdDecompressSync(backend).toString('utf8').split('\n')[0]!)
    if (header.type !== 'session' || header.id !== body.session.session_id)
      throw new Error('Native session identity differs from its retained manifest')
    const { type: _type, ...meta } = header
    const persistence = ctx.get('sessionPersistence')
    if (persistence === undefined) throw new Error('Native session persistence is unavailable')
    const location = persistence.locate({ ...meta, isSeeded: meta.isSeeded ?? false } as SessionHeader)
    if (location === undefined || existsSync(location.path)) throw new Error('Session recovery needs fresh private persistence')
    mkdirSync(dirname(location.path), { recursive: true })
    writeFileSync(location.path, backend)
    resumeId = brandString<SessionId>(header.id)
    const inspection = await persistence.inspect(resumeId)
    if (inspection.events.map(event => JSON.stringify(event)).join('\n') + '\n' !== log.toString('utf8'))
      throw new Error('Native session differs from its recorded event transcript')
    await restoreSessionImages(ctx.get('attachments'), resumeRoot, root, inspection.events)
    const previous = JSON.parse(readFileSync(join(resumeRoot, 'session/tool-ledger.json'), 'utf8'))
    ledger.tool_calls = [...previous.tool_calls, ...ledger.tool_calls].map((call, i) => ({ ...call, ordinal: i + 1 }))
    ledger.assistant_messages = body.session.assistant_messages
    ledger.event_count = body.session.event_count
    policy.budget.policy_denials += body.session.policy_denials
    writeFileSync(join(root, 'session/resume.json'), JSON.stringify({
      source_run_record_id: prior.run_record_id, source_commit: body.source.commit,
      session_id: resumeId, prior_event_count: inspection.events.length,
      prior_session_log_sha256: sha256(log), prior_task_sha256: body.session.task_sha256,
    }, null, 1) + '\n')
  }
  const options = {
    agentOptions: { provider: selection.provider, model: selection.model, ...selection.reasoningEffort === undefined ? {} : { reasoningEffort: selection.reasoningEffort } },
    setup: (agentCtx: Context) => {
      const selected: ModelSelectionRef = { current: selection, assembled: undefined }
      installModelSelection(agentCtx, selected)
    },
  }
  const { agent } = resumeId === undefined
    ? await ctx.agents.create({ ...options, sessionId: brandString<SessionId>(`autotqft-${randomUUID()}`), meta: { cwd: process.cwd() } })
    : await ctx.agents.resume({ ...options, resumeSessionId: resumeId })
  await agent.whenIdle()
  let terminal: 'completed' | 'failed' | 'interrupted' | 'accounting_mismatch' | 'profile_drift' = 'failed'
  let inferenceRetriesExhausted = false
  try {
    // The owning Worker has already validated a restored checkpoint. A committed
    // scientific delivery needs no further model request or re-execution.
    const restored = resumeId === undefined ? undefined : await worker.call('ledger', {}) as WorkerLedger
    const restoredDelivery = (worker.config.program === 'lattice-proposal' && restored?.lattice_proposal?.decision != null)
      || (worker.config.program === 'proposal-check' && restored?.proposal_check?.report != null)
    if (!restoredDelivery) {
      agent.followup(createUserMessage({ content: [{ type: 'text', text: config.task }], source: { kind: 'user' } }))
      await agent.whenIdle()
    }
    if (worker.config.program === 'numerical-study' && numericalTurnOutcome(ledger.turn_end_kind, ledger.turn_end_failure) !== 'interrupted') {
      await worker.drain()
      inferenceRetriesExhausted = (await reviewNumericalJobs((method, params) => worker.call(method, params), async message => {
        agent.followup(createUserMessage({ content: [{ type: 'text', text: message }], source: { kind: 'user' } }))
        await agent.whenIdle()
        await worker.drain()
        return numericalTurnOutcome(ledger.turn_end_kind, ledger.turn_end_failure)
      }, undefined, undefined, numericalTurnOutcome(ledger.turn_end_kind, ledger.turn_end_failure))) === 'inference_retries_exhausted'
    }
    const numericalOutcome = numericalTurnOutcome(ledger.turn_end_kind, ledger.turn_end_failure, inferenceRetriesExhausted)
    if (worker.config.program === 'numerical-study' && numericalOutcome === 'unavailable')
      internals.stderr.write(`autotqft-run: inference requires operator action (${ledger.turn_end_failure?.code}); research is resumable and accepted numerical jobs are unchanged.\n`)
    terminal = worker.config.program === 'numerical-study' ? (numericalOutcome === 'unavailable' ? 'failed' : numericalOutcome)
      : ledger.turn_end_kind === 'completed' ? 'completed' : ledger.turn_end_kind === 'interrupted' ? 'interrupted' : 'failed'
  } finally {
    // Finish accounting from accepted operations without another model request.
    // Closing this host elsewhere never kills their independent execution.
    try { await worker.drain() }
    catch (error) {
      if (worker.workerExitState !== 'crashed') throw error
      terminal = 'failed'
      internals.stderr.write(`autotqft-run: accepted operation unavailable; preserving session and original evidence: ${error instanceof Error ? error.message : String(error)}\n`)
    }
    // Export the durable in-memory session log as plain JSONL into the run
    // root (the backend's write-behind file may lag); keep the backend copy too.
    let logArtifact: string | null = null
    let logSha: string | null = null
    try {
      await ctx.sessions.flush(agent.session)
      const lines: string[] = []
      const length = agent.session.seq
      for (let seq = 0; seq < length; seq++) {
        const event = agent.session.eventAt(SessionSeq(seq))
        if (event !== undefined) lines.push(JSON.stringify(event))
      }
      logArtifact = 'session/session.jsonl'
      writeFileSync(join(root, logArtifact), lines.join('\n') + '\n')
      logSha = sha256(readFileSync(join(root, logArtifact)))
      const persistence = ctx.get('sessionPersistence')
      const located = persistence?.locate(agent.session.header)
      const path = typeof located === 'string' ? located : (located as { path?: string } | undefined)?.path
      if (path !== undefined && existsSync(path)) copyFileSync(path, join(root, 'session', `backend-${basename(path)}`))
    } catch (error) {
      internals.stderr.write(`autotqft-run: session log export failed: ${error instanceof Error ? error.message : String(error)}\n`)
    }
    writeFileSync(join(root, 'session', 'tool-ledger.json'), JSON.stringify({ authority: AUTHORITY, tool_calls: ledger.tool_calls }, null, 1) + '\n')
    // The worker's ledger: over the protocol while the child lives, else its
    // own on-disk checkpoint written after every request.
    let workerLedger: WorkerLedger = {}
    let ledgerSource: 'rpc' | 'disk' | 'none' = 'none'
    try {
      workerLedger = await worker.call('ledger', {}) as WorkerLedger
      ledgerSource = 'rpc'
    } catch (error) {
      internals.stderr.write(`autotqft-run: worker ledger unavailable over the protocol: ${error instanceof Error ? error.message : String(error)}\n`)
      const onDisk = join(root, 'worker', 'ledger.json')
      if (existsSync(onDisk)) {
        try {
          workerLedger = parseExactJson(readFileSync(onDisk, 'utf8')) as WorkerLedger
          ledgerSource = 'disk'
        } catch {
          ledgerSource = 'none'
        }
      }
    }
    if (ledgerSource === 'none') terminal = 'accounting_mismatch'
    const program = hello.programs.find(p => p.name === worker.config.program) ?? hello.programs[0]
    const lattice = program?.coordinate === 'lattice'
    const numerical = program?.coordinate === 'numerical'
    const comparison = program?.coordinate === 'comparison'
    const checking = program?.coordinate === 'check'
    if (checking && workerLedger.proposal_check === undefined) terminal = 'accounting_mismatch'
    else if (checking && workerLedger.proposal_check?.report != null) terminal = 'completed'
    const symbolic = program?.coordinate === 'symbolic'
    if (lattice && workerLedger.lattice_proposal === undefined) terminal = 'accounting_mismatch'
    else if (lattice && workerLedger.lattice_proposal?.decision != null) terminal = 'completed'
    if (numerical && workerLedger.numerical_study === undefined) terminal = 'accounting_mismatch'
    if (comparison && workerLedger.target_comparison === undefined) terminal = 'accounting_mismatch'
    if (symbolic && workerLedger.symbolic_study === undefined) terminal = 'accounting_mismatch'
    const validations = (workerLedger.validations ?? []).filter(v => typeof v.candidate_record_id === 'string')
    const verifierCpu = validations.reduce((sum, v) => sum + (typeof v.verifier_cpu_seconds === 'number' ? v.verifier_cpu_seconds : 0), 0)
    const seenIdentity = new Set<string>()
    const candidates = (workerLedger.candidates ?? [])
      .filter(c => typeof c.candidate_record_id === 'string' && typeof c.artifact === 'string')
      .map(c => {
        const identity = typeof c.identity_id === 'string' ? c.identity_id : null
        let status: 'not_computed' | 'distinct' | 'duplicate' = 'not_computed'
        if (identity !== null) {
          status = seenIdentity.has(identity) ? 'duplicate' : 'distinct'
          seenIdentity.add(identity)
        }
        const outcome = typeof c.outcome === 'string' && CANDIDATE_OUTCOMES.has(c.outcome) ? c.outcome : 'unresolved'
        return {
          ordinal: c.ordinal as number, candidate_record_id: c.candidate_record_id as string, artifact: c.artifact as string, outcome,
          ...typeof c.program === 'string' ? { program: c.program } : {},
          ...typeof c.ruleset === 'string' && c.ruleset !== '' ? { ruleset: c.ruleset } : {},
          ...typeof c.producer_kind === 'string' && RULESET_KINDS.has(c.producer_kind) ? { producer_kind: c.producer_kind } : {},
          identity: { status, retained_root_reference: typeof c.retained_root_reference === 'string' ? c.retained_root_reference : null },
        }
      })
    const droppedSlots = (workerLedger.candidates ?? []).length - candidates.length
    if (droppedSlots > 0) internals.stderr.write(`autotqft-run: ${String(droppedSlots)} malformed or off-stratum slot(s) have no record id and are counted in the worker ledger only\n`)
    const validationRequests = [
      ...validations.map(v => ({
        ordinal: v.ordinal as number, candidate_record_id: v.candidate_record_id as string, requested_by: 'model',
        stage: typeof v.stage === 'string' && STAGES.has(v.stage) ? v.stage : 'completion',
        outcome: v.outcome as string, seconds: v.seconds as number, cpu_seconds: (v.cpu_seconds as number) + (typeof v.verifier_cpu_seconds === 'number' ? v.verifier_cpu_seconds : 0), policy_decision: 'allow',
        verification_proved: v.verification_proved === true,
        ...typeof v.complete_verification_root === 'string' ? { complete_verification_root: v.complete_verification_root } : {},
      })),
      ...policy.budget.denied_validations.filter(d => d.candidate_record_id !== null).map((d, i) => ({
        ordinal: validations.length + i + 1, candidate_record_id: d.candidate_record_id as string, requested_by: 'model', stage: 'verification',
        outcome: 'budget_exhausted', seconds: 0, cpu_seconds: 0, policy_decision: 'deny',
      })),
    ]
    const installedProfileDigest = profilePatchDigest(config.dshHome, config.profile)
    const bundles = [
      bundleDigest(config.dshHome, config.profile, '@deepseek-ai/dsh-base'),
      bundleDigest(config.dshHome, config.profile, '@autotqft/dsh-bundle'),
      installedProfileDigest === null ? null : { name: `profile-patch:${config.profile}`, version: config.bundleVersion, digest: installedProfileDigest },
    ]
    if (bundles.some(b => b === null)) {
      internals.stderr.write('autotqft-run: an installed bundle or profile patch could not be digested; recording accounting_mismatch\n')
      terminal = 'accounting_mismatch'
    }
    const readOrNull = (path: string): Buffer | null => {
      try {
        return readFileSync(path)
      } catch {
        return null
      }
    }
    const checkoutPatch = readOrNull(join(worker.config.checkout, 'integrations', 'dsh', 'packages', 'bundle', 'cordis.patch.yml'))
    const checkoutProfilePatch = readOrNull(join(worker.config.checkout, 'integrations', 'dsh', 'profiles', `${config.profile}.cordis.patch.yml`))
    const drift = profileDrift({
      installedBundleDigest: bundles[1]?.digest ?? null, checkoutBundlePatch: checkoutPatch,
      installedProfileDigest, checkoutProfilePatch,
      allowed: policy.allowed, registered: registeredTools, permittedBaseTools: config.permittedBaseTools, programs: hello.programs,
    })
    if (drift !== null && terminal !== 'accounting_mismatch') {
      internals.stderr.write(`autotqft-run: profile drift: ${drift}\n`)
      terminal = 'profile_drift'
    }
    const cpu = process.cpuUsage(cpuStart)
    const body = {
      authority: AUTHORITY,
      run_kind: symbolic ? 'symbolic' : checking ? 'check' : comparison ? 'comparison' : numerical ? 'numerical' : 'proposing',
      driver: { name: '@autotqft/dsh-run-surface', version: config.bundleVersion, started_utc: startedUtc, tmux_session: config.tmuxSession === '' ? null : config.tmuxSession },
      source: { commit: hello.checkout_commit, dirty_tree: hello.dirty_tree, checkout_kind: hello.checkout_kind, snapshot_root: null },
      dsh: {
        version: config.dshVersion, pinned_tag: config.pinnedTag, profile: config.profile, patch_reload: 'startup',
        bundles: bundles.map(b => b ?? { name: 'unavailable', version: '0.0.0', digest: `sha256:${'0'.repeat(64)}` }),
        tool_roster: [...policy.allowed].sort(), registered_tools: registeredTools,
        route: selection.provider, model: selection.model, reasoning_effort: selection.reasoningEffort === undefined ? null : String(selection.reasoningEffort),
        worker: { module: hello.module, python_version: hello.python_version, exit_state: worker.workerExitState },
      },
      program: {
        name: worker.config.program, version: program?.version ?? '0.0.0',
        coordinate: program?.coordinate ?? 'symmetry', heavy: hello.programs.some(p => p.heavy),
        method_label: { program: worker.config.program, route: selection.provider, model: selection.model, ruleset: `dsh-tools-on@${config.bundleVersion}`, feedback_round_count: lattice ? (workerLedger.lattice_proposal?.responses.length ?? 0) + Number(workerLedger.lattice_proposal?.decision != null) : policy.budget.validation_requests, configured_tools: [...policy.allowed].sort() },
      },
      firewall: { program_class: program?.firewall_class ?? 'source_blind', workspace_kind: 'empty_scratch', loaded_classes: [program?.firewall_class ?? 'source_blind', 'none'], external_rows_loaded: false },
      budget: {
        slots: lattice || numerical || comparison || checking || symbolic ? 0 : policy.slots, max_model_calls: 0, max_output_tokens: 0, wall_seconds: config.wallSeconds == null ? null : Math.max(1, Math.round(config.wallSeconds)), max_validation_requests: lattice || numerical || comparison || checking || symbolic ? 0 : policy.maxValidations, max_verifier_cpu_seconds: 0,
        proposal_slots_used: policy.budget.proposal_slots_used, proposal_denials: policy.budget.proposal_denials,
        ...policy.allocation === null ? {} : {
          allocation: {
            file: policy.allocation.file, sha256: policy.allocation.sha256, controller: policy.allocation.controller, changed: policy.allocation.changed,
            deterministic_slots: policy.allocation.deterministic_slots, model_slots: policy.allocation.model_slots,
            deterministic_slots_used: policy.budget.deterministic_slots_used, model_slots_used: policy.budget.model_slots_used,
          },
        },
      },
      session: {
        session_id: String(agent.session.header.id ?? agent.session.header), session_log_artifact: logArtifact, session_log_sha256: logSha, event_count: agent.session.seq, assistant_messages: ledger.assistant_messages,
        ...(['lattice-proposal', 'proposal-check'].includes(worker.config.program) && existsSync(join(root, 'worker/ledger.json'))
          ? { worker_ledger_sha256: sha256(readFileSync(join(root, 'worker/ledger.json'))) } : {}),
        tool_calls: ledger.tool_calls.length, policy_denials: policy.budget.policy_denials, turn_end_kind: ledger.turn_end_kind,
        ...(ledger.turn_end_failure ? { inference_failure: { ...inferenceFailure(ledger.turn_end_failure), recovery: numericalTurnOutcome(ledger.turn_end_kind, ledger.turn_end_failure, inferenceRetriesExhausted) === 'unavailable' ? 'operator_action_required' : 'transient' } } : {}),
        canary_denied: policy.budget.canary_denied, task_sha256: sha256(config.task),
      },
      validation_requests: validationRequests,
      candidates,
      ...!lattice || workerLedger.lattice_proposal === undefined ? {} : {
        lattice_proposal: {
          input_binding: workerLedger.lattice_proposal.input_binding,
          ledger_artifact: 'worker/ledger.json',
          response_count: workerLedger.lattice_proposal.responses.length + Number(workerLedger.lattice_proposal.decision != null),
          revisions: workerLedger.lattice_proposal.revisions.map(({ revision, status, artifact, model_binding }) => ({ revision, status, artifact, model_binding })),
        },
      },
      ...!numerical || workerLedger.numerical_study === undefined ? {} : {
        numerical_study: {
          input_bindings: workerLedger.numerical_study.input_bindings,
          ledger_artifact: 'worker/ledger.json', plan_count: workerLedger.numerical_study.plans.length,
          runs: workerLedger.numerical_study.runs.map(({ plan, status, resource, sha256, byte_count }) => ({ plan, status, resource, sha256, byte_count })),
          analysis: workerLedger.numerical_study.analysis,
          ...workerLedger.numerical_study.execution === undefined ? {} : { execution: workerLedger.numerical_study.execution },
          ...workerLedger.numerical_study.jobs === undefined ? {} : { jobs: workerLedger.numerical_study.jobs },
          ...workerLedger.numerical_study.measurements === undefined ? {} : { measurements: workerLedger.numerical_study.measurements },
          ...workerLedger.numerical_study.size_analyses === undefined ? {} : { size_analyses: workerLedger.numerical_study.size_analyses },
          ...workerLedger.numerical_study.sector_analyses === undefined ? {} : { sector_analyses: workerLedger.numerical_study.sector_analyses },
        },
      },
      ...!checking || workerLedger.proposal_check === undefined ? {} : {
        proposal_check: { input_binding: workerLedger.proposal_check.input_binding,
          report: workerLedger.proposal_check.report, ledger_artifact: 'worker/ledger.json' },
      },
      ...!comparison || workerLedger.target_comparison === undefined ? {} : {
        target_comparison: { ...workerLedger.target_comparison, ledger_artifact: 'worker/ledger.json' },
      },
      ...!symbolic || workerLedger.symbolic_study === undefined ? {} : {
        symbolic_study: { ...workerLedger.symbolic_study, ledger_artifact: 'worker/ledger.json' },
      },
      // Method development: a summary of the worker's method ledger (the full record
      // stays in worker/ledger.json and under method-experiments/); no validity follows.
      ...lattice || numerical || comparison || checking || symbolic || workerLedger.method_development === undefined ? {} : {
        method_development: {
          ledger_artifact: 'worker/ledger.json',
          method_count: workerLedger.method_development.methods.length,
          version_count: workerLedger.method_development.versions.length,
          experiment_count: workerLedger.method_development.experiments.length,
          experiment_classes: workerLedger.method_development.experiments.reduce<Record<string, number>>((acc, e) => {
            const key = typeof e.classification === 'string' ? e.classification : 'unclassified'
            acc[key] = (acc[key] ?? 0) + 1
            return acc
          }, {}),
          // One row per frozen version: its ruleset label, experiments by
          // class and candidates written, so yield and failures attribute to
          // the exact generated method version (ADR 0057 D6).
          versions: workerLedger.method_development.versions.map(v => {
            const own = workerLedger.method_development!.experiments.filter(e => e.name === v.name && e.version === v.version && e.reuse_of === null)
            return {
              name: v.name, version: v.version,
              ruleset: `dsh-generated-method@v1:${v.name}@v${String(v.version)}`,
              experiment_classes: own.reduce<Record<string, number>>((acc, e) => {
                const key = typeof e.classification === 'string' ? e.classification : 'unclassified'
                acc[key] = (acc[key] ?? 0) + 1
                return acc
              }, {}),
              candidates: own.filter(e => typeof e.candidate_record_id === 'string').length,
            }
          }),
          reuses: workerLedger.method_development.reuses.map(({ method_root, name, version, inputs }) => ({ method_root, name, version, inputs })),
          concluded: workerLedger.method_development.conclusions.map(({ name, outcome }) => ({ name, outcome })),
        },
      },
      terminal: {
        state: terminal, seconds: (Date.now() - startedAt) / 1000, cpu_seconds: (cpu.user + cpu.system) / 1e6,
        peak_rss_bytes: process.resourceUsage().maxRSS * 1024, written_last: true, verifier_cpu_seconds: verifierCpu,
        validation_cpu_seconds: validationRequests.reduce((sum, v) => sum + v.cpu_seconds, 0),
      },
      scientific_authority: false, execution_authority: false, resume_authority: false, standalone_authority: false,
    }
    // The worker checks the manifest against the committed contract before it
    // is written; a non-conforming manifest is the typed terminal
    // accounting_mismatch and the violations stay beside it.
    if (ledgerSource === 'rpc') {
      try {
        const verdict = await worker.call('validate_run_manifest', { manifest: { schema: 'autotqft-dsh-run@v1', run_record_id: `autotqft-dsh-run-sha256:${'0'.repeat(64)}`, body } }) as { conforms: boolean; errors: string[] }
        if (!verdict.conforms) {
          internals.stderr.write(`autotqft-run: manifest violates autotqft-dsh-run@v1: ${verdict.errors.join('; ')}\n`)
          writeFileSync(join(root, 'session', 'contract-violations.json'), JSON.stringify({ authority: AUTHORITY, errors: verdict.errors }, null, 1) + '\n')
          body.terminal.state = 'accounting_mismatch'
          terminal = 'accounting_mismatch'
        }
      } catch (error) {
        internals.stderr.write(`autotqft-run: manifest contract check unavailable: ${error instanceof Error ? error.message : String(error)}\n`)
        body.terminal.state = 'accounting_mismatch'
        terminal = 'accounting_mismatch'
      }
    }
    // Join the writer, including cleanup and late accounting calls, before
    // sealing its checkpoint. Observation outages leave finalization pending.
    try { await worker.drain(true) }
    catch (error) {
      if (worker.workerExitState !== 'crashed') throw error
      body.terminal.state = terminal = 'failed'
    }
    body.dsh.worker.exit_state = worker.workerExitState
    if (body.session.worker_ledger_sha256 !== undefined)
      body.session.worker_ledger_sha256 = sha256(readFileSync(join(root, 'worker/ledger.json')))
    const manifest = { schema: 'autotqft-dsh-run@v1', run_record_id: `autotqft-dsh-run-sha256:${sha256(JSON.stringify(body))}`, body }
    writeFileSync(join(root, 'autotqft-dsh-run.json'), JSON.stringify(manifest, null, 1) + '\n')
    internals.stdout.write(`autotqft-run: ${terminal} (worker ledger from ${ledgerSource}) ${join(root, 'autotqft-dsh-run.json')}\n`)
    const code = terminal === 'completed' ? 0 : 1
    // The pinned host clears its shutdown timer once disposers return, even
    // when a provider leaves a live socket/interval. Bound only this accounted
    // CLI host's final exit; numerical jobs belong to their separate backend.
    setTimeout(() => {
      internals.stderr.write('autotqft-run: exiting accounted host after shutdown grace\n')
      process.exit(process.exitCode ?? code)
    }, 6000).unref()
    exit(code)
  }
}

export function apply(ctx: Context, config: Config): void {
  const exit = ctx.get('appExit')
  if (exit === undefined) throw new Error('autotqft-run-surface: the launcher must provide ctx.appExit before the tree mounts')
  void run(ctx, config, exit).catch((error: unknown) => {
    internals.stderr.write(`autotqft-run: ${error instanceof Error ? error.message : String(error)}\n`)
    exit(1)
  })
}
