/**
 * `ctx.autotqftWorker`: one Python worker per session, spawned through
 * `ctx.subprocess`, speaking newline-delimited JSON-RPC 2.0 on stdio. The
 * service exposes exact `callText()`, host-control `call()` and `hello`; it
 * owns process lifetime and disposes the child to quiescence with the plugin. The child's
 * stderr (progress events, tracebacks) goes to `<run root>/worker.log`, never
 * to the terminal that may be rendering a user interface.
 * @module @autotqft/dsh-bundle/worker
 */

import { createWriteStream, mkdirSync } from 'node:fs'
import { join } from 'node:path'
import { createInterface } from 'node:readline'
import { Context, Service } from '@deepseek-ai/cordis'
import z from '@deepseek-ai/schemastery'
import type { SubprocessHandle } from '@deepseek-ai/dsh-subprocess'
import type {} from '@deepseek-ai/dsh-subprocess'
import type { WorkerErrorData, WorkerHello, WorkerProgram } from './protocol.js'

declare module '@deepseek-ai/cordis' {
  interface Context {
    autotqftWorker: AutotqftWorker
  }
}

/** Plugin config: interpreter, checkout, run root, and selected program. */
export interface Config {
  /** Python interpreter able to import `autotqft` (the `AUTOTQFT_PYTHON` value). */
  python: string
  /** Repository checkout whose `prototype/` is put on `PYTHONPATH`. */
  checkout: string
  /** Fresh run root outside the checkout; empty string means the worker refuses to write. */
  runRoot: string
  /** Program selected for this session (`free-exploration` unions constructor-backed programs). */
  program: string
  /** Per-call deadline in milliseconds; validation may take the whole budget. */
  requestTimeoutMs: number
}

export const Config: z<Config> = z.object({
  python: z.string().required(),
  checkout: z.string().required(),
  runRoot: z.string().default(''),
  program: z.string().default('finite-symmetry'),
  requestTimeoutMs: z.number().min(1000).default(3_600_000),
})

/** A worker refusal or failure surfaced to the caller with its typed class. */
export class WorkerError extends Error {
  constructor(readonly data: WorkerErrorData, readonly code: number) {
    super(data.reason)
    this.name = 'WorkerError'
  }
}

interface Pending {
  resolve: (value: string) => void
  reject: (error: Error) => void
  timer: NodeJS.Timeout
  release: () => void
}

/** Host-only control views retain opaque exact integer tokens when reserialized.
 * Model tools snapshot JSON text, never these parsed control views.
 */
export function parseWorkerJSON(text: string): unknown {
  const json = JSON as typeof JSON & { rawJSON(source: string): unknown }
  return JSON.parse(text, (_key: string, value: unknown, context?: { source?: string }) => {
    const source = context?.source
    return typeof value === 'number' && !Number.isSafeInteger(value) &&
      source !== undefined && /^-?\d+$/.test(source) ? json.rawJSON(source) : value
  })
}

/** The worker bridge service. */
export default class AutotqftWorker extends Service {
  static readonly inject = ['subprocess']
  static readonly Config = Config

  private handle: SubprocessHandle | undefined
  private readonly pending = new Map<number, Pending>()
  private nextId = 1
  private helloFacts: WorkerHello | undefined
  private exitState: 'running' | 'disposed' | 'crashed' | 'killed' = 'running'
  private readonly abort = new AbortController()
  /** Resolves once the child answered `hello`; dependent plugins await it before reading programs. */
  readonly ready: Promise<WorkerHello>
  /** Where the child's stderr is appended, or `null` when there is no run root. */
  readonly logPath: string | null

  constructor(ctx: Context, readonly config: Config) {
    super(ctx, 'autotqftWorker')
    this.logPath = config.runRoot === '' ? null : join(config.runRoot, 'worker.log')
    this.ready = this.launch()
    ctx.effect(() => () => this.shutdown())
  }

  /** Identity facts returned by the worker's `hello`, bound into run manifests. */
  get hello(): WorkerHello {
    if (this.helloFacts === undefined) throw new Error('autotqft worker has not completed hello')
    return this.helloFacts
  }

  /** Programs the worker serves, already filtered to the selected program or union. */
  get programs(): readonly WorkerProgram[] {
    return this.hello.programs
  }

  /** How the child ended, for the run manifest. */
  get workerExitState(): 'disposed' | 'crashed' | 'killed' {
    return this.exitState === 'running' ? 'disposed' : this.exitState
  }

  private async launch(): Promise<WorkerHello> {
    const executionThreads = process.env.AUTOTQFT_EXECUTION_THREADS
    if (executionThreads !== undefined &&
      (!/^[1-9][0-9]*$/.test(executionThreads) || !Number.isSafeInteger(Number(executionThreads)))) {
      throw new Error('AUTOTQFT_EXECUTION_THREADS must be a positive integer')
    }
    const env: NodeJS.ProcessEnv = {
      PYTHONPATH: `${this.config.checkout}/prototype`,
      AUTOTQFT_RUN_ROOT: this.config.runRoot,
      AUTOTQFT_PROGRAM: this.config.program,
      PYTHONDONTWRITEBYTECODE: '1',
      ...executionThreads === undefined ? {} : {
        AUTOTQFT_EXECUTION_THREADS: executionThreads,
        ...Object.fromEntries(['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
          'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'].map(key => [key, executionThreads])),
      },
      ...this.config.program !== 'lattice-proposal' || process.env.AUTOTQFT_LATTICE_TASK === undefined ? {} : { AUTOTQFT_LATTICE_TASK: process.env.AUTOTQFT_LATTICE_TASK },
      ...this.config.program !== 'numerical-study' || process.env.AUTOTQFT_NUMERICAL_TASK === undefined ? {} : { AUTOTQFT_NUMERICAL_TASK: process.env.AUTOTQFT_NUMERICAL_TASK },
      ...this.config.program !== 'numerical-study' || process.env.AUTOTQFT_NUMERICAL_EXECUTION === undefined ? {} : { AUTOTQFT_NUMERICAL_EXECUTION: process.env.AUTOTQFT_NUMERICAL_EXECUTION },
      ...this.config.program !== 'numerical-study' || process.env.AUTOTQFT_NUMERICAL_CONTEXT === undefined ? {} : { AUTOTQFT_NUMERICAL_CONTEXT: process.env.AUTOTQFT_NUMERICAL_CONTEXT },
      ...this.config.program !== 'proposal-check' || process.env.AUTOTQFT_CHECK_TASK === undefined ? {} : { AUTOTQFT_CHECK_TASK: process.env.AUTOTQFT_CHECK_TASK },
      ...this.config.program !== 'target-comparison' || process.env.AUTOTQFT_COMPARISON_TASK === undefined ? {} : { AUTOTQFT_COMPARISON_TASK: process.env.AUTOTQFT_COMPARISON_TASK },
      // The operator reads scanned roots and catalogues, and dispatches with the
      // launch's own model selection; provider credentials are not forwarded here
      // (the dispatched tmux command sources the machine-local environment itself).
      ...this.config.program !== 'operator' ? {} : Object.fromEntries(
        ['AUTOTQFT_OPERATOR_ROOTS', 'AUTOTQFT_OPERATOR_BRIEFS', 'AUTOTQFT_OPERATOR_POLICIES',
          'AUTOTQFT_DSH_ROUTE', 'AUTOTQFT_DSH_MODEL', 'AUTOTQFT_DSH_EFFORT', 'AUTOTQFT_DSH_BIN', 'AUTOTQFT_DSH_PATCH',
          'AUTOTQFT_NUMERICAL_POOL', 'AUTOTQFT_JOB_THREADS', 'AUTOTQFT_JOB_MEMORY_BYTES', 'AUTOTQFT_JOB_REVIEW_SECONDS']
          .filter(key => process.env[key] !== undefined).map(key => [key, process.env[key] as string])),
      ...process.env.AUTOTQFT_IDENTITY_WALL_SECONDS === undefined ? {} : { AUTOTQFT_IDENTITY_WALL_SECONDS: process.env.AUTOTQFT_IDENTITY_WALL_SECONDS },
      ...process.env.AUTOTQFT_RETAINED_ROOTS === undefined ? {} : { AUTOTQFT_RETAINED_ROOTS: process.env.AUTOTQFT_RETAINED_ROOTS },
      ...process.env.AUTOTQFT_METHOD_ROOTS === undefined ? {} : { AUTOTQFT_METHOD_ROOTS: process.env.AUTOTQFT_METHOD_ROOTS },
      // This launch-owned grant applies only to category method research. The
      // generated process receives neither it nor these host configuration paths.
      ...!['method-development', 'free-exploration'].includes(this.config.program) ? {} : Object.fromEntries(
        ['AUTOTQFT_METHOD_EXECUTION', 'JULIA_BIN', 'JULIA_VERIFY_PROJECT', 'JULIA_DEPOT_PATH', 'JULIAUP_DEPOT_PATH']
          .filter(key => process.env[key] !== undefined).map(key => [key, process.env[key] as string])),
      // The selected route, model and effort are not secrets; the worker records them as a proposal's origin.
      ...Object.fromEntries(['AUTOTQFT_DSH_ROUTE', 'AUTOTQFT_DSH_MODEL', 'AUTOTQFT_DSH_EFFORT'].filter(key => process.env[key] !== undefined).map(key => [key, process.env[key]])),
    }
    // The trailing marker is ignored by the worker; it lets an operator find
    // and stop this run's process tree by run root (`pgrep -f`).
    this.handle = this.ctx.subprocess.spawn({
      argv: [this.config.python, '-B', '-m', 'autotqft.dshworker', '--run-root', this.config.runRoot === '' ? '-' : this.config.runRoot],
      cwd: this.config.checkout,
      stdio: { stdin: 'pipe', stdout: 'pipe', stderr: 'pipe' },
      graceMs: 5000,
      signal: this.abort.signal,
      env,
    })
    const stdout = this.handle.stdout
    if (stdout === undefined || this.handle.stdin === undefined) {
      throw new Error('autotqft worker spawn returned no stdio pipes')
    }
    const stderr = this.handle.stderr
    if (stderr !== undefined) {
      if (this.logPath === null) stderr.pipe(process.stderr, { end: false })
      else {
        mkdirSync(this.config.runRoot, { recursive: true })
        stderr.pipe(createWriteStream(this.logPath, { flags: 'a' }))
      }
    }
    const lines = createInterface({ input: stdout, crlfDelay: Infinity })
    lines.on('line', line => this.onLine(line))
    const settle = (reason: string): void => {
      for (const [id, entry] of this.pending) {
        clearTimeout(entry.timer)
        entry.release()
        entry.reject(new WorkerError({ class: 'implementation_failure', reason: `${reason} before answering request ${String(id)}` }, -32000))
      }
      this.pending.clear()
    }
    this.handle.done.then(outcome => {
      if (this.exitState === 'running') this.exitState = outcome.signal === null ? 'crashed' : 'killed'
      settle('worker exited')
    }, (error: unknown) => {
      // Spawn-level failure (missing interpreter, EACCES): fail loud, never hang behind the request timer.
      if (this.exitState === 'running') this.exitState = 'crashed'
      settle(`worker could not be spawned (${error instanceof Error ? error.message : String(error)})`)
    })
    this.helloFacts = (await this.call('hello', {})) as WorkerHello
    return this.helloFacts
  }

  /** Ask the child to exit, then escalate through the abort signal; awaits process close. */
  async shutdown(): Promise<void> {
    if (this.handle === undefined) return
    if (this.exitState === 'running') {
      // Issue the request while still `running`, then mark disposal before the
      // exit is observed so a clean exit is never recorded as a crash.
      const farewell = this.call('shutdown', {}, 5000)
      this.exitState = 'disposed'
      try {
        await farewell
      } catch {
        // The child may already be gone; escalation below covers it.
      }
    }
    this.abort.abort()
    await this.handle.done.catch(() => undefined)
    this.handle = undefined
  }

  /**
   * Call one worker verb.
   * @param method - verb name (`hello`, `list_programs`, `<program>.<verb>`, `shutdown`).
   * @param params - JSON arguments already validated by the tool schema.
   * @param timeoutMs - optional per-call override.
   * @param signal - the caller's cancellation; an abort rejects the call as `unresolved`
   *   (the child finishes or refuses on its own; a late reply is dropped).
   * @returns a host control view; opaque large integers can be reserialized,
   * not used as JS numbers or passed to DSH snapshots. Tools use callText().
   */
  call(method: string, params: Record<string, unknown>, timeoutMs = this.config.requestTimeoutMs, signal?: AbortSignal): Promise<unknown> {
    return this.callText(method, params, timeoutMs, signal).then(parseWorkerJSON)
  }

  /** The canonical Python JSON text, safe for DSH snapshots and model rendering. */
  callText(method: string, params: Record<string, unknown>, timeoutMs = this.config.requestTimeoutMs, signal?: AbortSignal): Promise<string> {
    const stdin = this.handle?.stdin
    if (stdin === undefined || this.exitState !== 'running') {
      return Promise.reject(new WorkerError({ class: 'implementation_failure', reason: 'autotqft worker is not running' }, -32000))
    }
    if (signal?.aborted === true) {
      return Promise.reject(new WorkerError({ class: 'unresolved', reason: `worker request ${method} was cancelled before dispatch` }, -32002))
    }
    const id = this.nextId++
    return new Promise<string>((resolve, reject) => {
      const onAbort = (): void => {
        this.pending.delete(id)
        clearTimeout(timer)
        reject(new WorkerError({ class: 'unresolved', reason: `worker request ${method} was cancelled by the caller` }, -32002))
      }
      const release = (): void => { signal?.removeEventListener('abort', onAbort) }
      const timer = setTimeout(() => {
        this.pending.delete(id)
        release()
        reject(new WorkerError({ class: 'unresolved', reason: `worker request ${method} exceeded ${String(timeoutMs)} ms` }, -32001))
      }, timeoutMs)
      signal?.addEventListener('abort', onAbort, { once: true })
      this.pending.set(id, { resolve, reject, timer, release })
      stdin.write(JSON.stringify({ jsonrpc: '2.0', id, method, params }) + '\n')
    })
  }

  private onLine(line: string): void {
    if (line.trim() === '') return
    let frame: { id?: unknown; result?: unknown; error?: { code?: unknown; message?: unknown; data?: unknown } }
    try {
      frame = JSON.parse(line) as typeof frame
    } catch {
      return
    }
    if (typeof frame.id !== 'number') return
    const entry = this.pending.get(frame.id)
    if (entry === undefined) return
    this.pending.delete(frame.id)
    clearTimeout(entry.timer)
    entry.release()
    if (frame.error !== undefined) {
      const data = frame.error.data as Partial<WorkerErrorData> | undefined
      entry.reject(new WorkerError({
        class: data?.class ?? 'implementation_failure',
        reason: data?.reason ?? (typeof frame.error.message === 'string' ? frame.error.message : 'worker error'),
      }, typeof frame.error.code === 'number' ? frame.error.code : -32603))
      return
    }
    if (typeof frame.result !== 'string') {
      entry.reject(new WorkerError({ class: 'implementation_failure', reason: 'worker result must be JSON text' }, -32011))
    } else entry.resolve(frame.result)
  }
}
