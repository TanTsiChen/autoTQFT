/**
 * The accounted one-shot surface: runs a canary denial, creates one Agent,
 * drives the task to quiescence, joins the accounting and worker ledgers,
 * copies the session log, writes `autotqft-dsh-run@v1` last, and exits.
 * @module @autotqft/dsh-bundle/run-surface
 */

import { createHash, randomUUID } from 'node:crypto'
import { copyFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { basename, join } from 'node:path'
import type { Context } from '@deepseek-ai/cordis'
import z from '@deepseek-ai/schemastery'
import { brandString } from '@deepseek-ai/dsh-brand'
import { installModelSelection } from '@deepseek-ai/dsh-agent'
import type { ModelSelectionRef } from '@deepseek-ai/dsh-agent'
import type {} from '@deepseek-ai/dsh-agent-default-model'
import { createUserMessage } from '@deepseek-ai/dsh-llm'
import type { ToolCallId } from '@deepseek-ai/dsh-llm'
import { SessionSeq } from '@deepseek-ai/dsh-session'
import type { SessionId } from '@deepseek-ai/dsh-session'
import type {} from '@deepseek-ai/dsh-session-persistence'
import type {} from '@deepseek-ai/cordis-plugin-loader'
import type {} from '@deepseek-ai/dsh-cmdline'
import { AUTHORITY } from './protocol.js'
import { CANARY_TOOL } from './policy.js'
import type {} from './policy.js'
import type {} from './accounting.js'
import type {} from './run-startup.js'

export const name = 'autotqft-run-surface'
export const inject = ['agentDefaultModel', 'agents', 'sessions', 'tools', 'autotqftWorker', 'autotqftPolicy', 'autotqftAccounting', 'autotqftRunStartup']

export interface Config {
  task: string
  /** Pinned dsh tag recorded into the manifest; the launcher checks it against pin.json. */
  pinnedTag: string
  dshVersion: string
  bundleVersion: string
  route: string
  model: string
  /** Empty string means none. */
  reasoningEffort: string
  /** Empty string means not inside tmux. */
  tmuxSession: string
}

export const Config: z<Config> = z.object({
  task: z.string().required(),
  pinnedTag: z.string().default('dsh-v0.1.2-rc.1'),
  dshVersion: z.string().default('0.1.2-rc.1'),
  bundleVersion: z.string().default('0.1.0'),
  route: z.string().default('relay-anthropic'),
  model: z.string().default(''),
  reasoningEffort: z.string().default(''),
  tmuxSession: z.string().default(''),
})

export const internals: { stdout: { write(chunk: string): unknown }; stderr: { write(chunk: string): unknown } } = {
  stdout: process.stdout,
  stderr: process.stderr,
}

function sha256(raw: string | Buffer): string {
  return createHash('sha256').update(raw).digest('hex')
}

async function run(ctx: Context, config: Config, exit: (code: number) => void): Promise<void> {
  await ctx.get('loader')?.await()
  const worker = ctx.autotqftWorker
  await worker.ready
  const policy = ctx.autotqftPolicy
  const ledger = ctx.autotqftAccounting
  const root = worker.config.runRoot
  if (root === '') throw new Error('autotqft-run requires AUTOTQFT_RUN_ROOT')
  mkdirSync(root, { recursive: true })
  const startedUtc = new Date().toISOString().replace(/\.\d{3}Z$/, 'Z')

  // Canary: a run without a working policy never starts.
  const canary = await ctx.tools.execute({
    callId: brandString<ToolCallId>('autotqft-canary'),
    name: CANARY_TOOL,
    arguments: {},
    signal: new AbortController().signal,
  })
  if (canary.isError !== true) throw new Error('autotqft policy canary was not denied; refusing to run')

  const selection = ctx.agentDefaultModel.currentSelection()
  const { agent } = await ctx.agents.create({
    sessionId: brandString<SessionId>(`autotqft-${randomUUID()}`),
    meta: { cwd: process.cwd() },
    agentOptions: { provider: selection.provider, model: selection.model },
    setup: agentCtx => {
      const selected: ModelSelectionRef = { current: selection, assembled: undefined }
      installModelSelection(agentCtx, selected)
    },
  })
  await agent.whenIdle()
  let terminal: 'completed' | 'failed' | 'interrupted' = 'failed'
  try {
    agent.followup(createUserMessage({ content: [{ type: 'text', text: config.task }], source: { kind: 'user' } }))
    await agent.whenIdle()
    terminal = ledger.turn_end_kind === 'completed' ? 'completed' : 'failed'
  } finally {
    // Export the durable in-memory session log as plain JSONL into the run
    // root (the backend's write-behind file may lag); keep the backend copy too.
    let logArtifact: string | null = null
    let logSha: string | null = null
    try {
      await ctx.sessions.flush(agent.session)
      mkdirSync(join(root, 'session'), { recursive: true })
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
    let workerLedger: unknown = null
    try {
      workerLedger = await worker.call('ledger', {}, 30_000)
    } catch (error) {
      internals.stderr.write(`autotqft-run: worker ledger unavailable: ${error instanceof Error ? error.message : String(error)}\n`)
    }
    const hello = worker.hello
    const body = {
      authority: AUTHORITY,
      run_kind: 'proposing',
      driver: { name: '@autotqft/dsh-bundle/run-surface', version: config.bundleVersion, started_utc: startedUtc, tmux_session: config.tmuxSession === '' ? null : config.tmuxSession },
      source: { commit: hello.checkout_commit, dirty_tree: hello.dirty_tree, checkout_kind: 'main-worktree', snapshot_root: null },
      dsh: {
        version: config.dshVersion, pinned_tag: config.pinnedTag, profile: 'autotqft-run', patch_reload: 'startup',
        bundles: [], program_manifest_sha256: hello.programs[0]?.manifest_sha256 ?? '', tool_roster: [...policy.allowed].sort(),
        route: selection.provider, model: selection.model, reasoning_effort: config.reasoningEffort === '' ? null : config.reasoningEffort,
        worker: { module: hello.module, module_sha256: hello.module_sha256, python_version: hello.python_version, exit_state: worker.workerExitState },
      },
      program: {
        name: worker.config.program, version: hello.programs[0]?.version ?? '0.0.0', digest: `sha256:${hello.programs[0]?.manifest_sha256 ?? ''}`,
        coordinate: hello.programs[0]?.coordinate ?? 'symmetry', heavy: hello.programs.some(p => p.heavy),
        method_label: { program: worker.config.program, route: selection.provider, model: selection.model, ruleset: `dsh-tools-on@${config.bundleVersion}`, feedback_round_count: policy.budget.validation_requests, configured_tools: [...policy.allowed].sort() },
      },
      firewall: { program_class: hello.programs[0]?.firewall_class ?? 'source_blind', workspace_kind: 'empty_scratch', loaded_classes: ['source_blind', 'none'], external_rows_loaded: false },
      budget: { slots: 0, max_model_calls: 0, max_output_tokens: 0, wall_seconds: 1, max_validation_requests: policy.maxValidations, max_verifier_cpu_seconds: 0 },
      session: { session_id: String(agent.session.header.id ?? agent.session.header), session_log_artifact: logArtifact, session_log_sha256: logSha, event_count: ledger.event_count, assistant_messages: ledger.assistant_messages, tool_calls: ledger.tool_calls.length, policy_denials: policy.budget.policy_denials, turn_end_kind: ledger.turn_end_kind, canary_denied: policy.budget.canary_denied },
      tool_ledger: ledger.tool_calls,
      worker_ledger: workerLedger,
      terminal: { state: terminal, seconds: 0, cpu_seconds: 0, peak_rss_bytes: null, written_last: true, verifier_cpu_seconds: 0 },
      scientific_authority: false, execution_authority: false, resume_authority: false, standalone_authority: false,
    }
    const manifest = { schema: 'autotqft-dsh-run@v1', run_record_id: `autotqft-dsh-run-sha256:${sha256(JSON.stringify(body))}`, body }
    writeFileSync(join(root, 'autotqft-dsh-run.json'), JSON.stringify(manifest, null, 1) + '\n')
    internals.stdout.write(`autotqft-run: ${terminal} ${join(root, 'autotqft-dsh-run.json')}\n`)
    exit(terminal === 'completed' ? 0 : 1)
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
