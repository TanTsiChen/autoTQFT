/**
 * `ctx.autotqftWorker`: one Python worker per session, spawned through
 * `ctx.subprocess`, speaking newline-delimited JSON-RPC 2.0 on stdio. The
 * service exposes typed `call()` plus the `hello` facts; it owns process
 * lifetime and disposes the child to quiescence with the plugin.
 * @module @autotqft/dsh-bundle/worker
 */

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
  resolve: (value: unknown) => void
  reject: (error: Error) => void
  timer: NodeJS.Timeout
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

  constructor(ctx: Context, readonly config: Config) {
    super(ctx, 'autotqftWorker')
    this.ready = this.launch()
    ctx.effect(() => () => { void this.shutdown() })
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
    const env: NodeJS.ProcessEnv = {
      PYTHONPATH: `${this.config.checkout}/prototype`,
      AUTOTQFT_RUN_ROOT: this.config.runRoot,
      AUTOTQFT_PROGRAM: this.config.program,
      PYTHONDONTWRITEBYTECODE: '1',
    }
    this.handle = this.ctx.subprocess.spawn({
      argv: [this.config.python, '-B', '-m', 'autotqft.dshworker'],
      cwd: this.config.checkout,
      stdio: { stdin: 'pipe', stdout: 'pipe', stderr: 'inherit' },
      graceMs: 5000,
      signal: this.abort.signal,
      env,
    })
    const stdout = this.handle.stdout
    if (stdout === undefined || this.handle.stdin === undefined) {
      throw new Error('autotqft worker spawn returned no stdio pipes')
    }
    const lines = createInterface({ input: stdout, crlfDelay: Infinity })
    lines.on('line', line => this.onLine(line))
    void this.handle.done.then(outcome => {
      if (this.exitState === 'running') this.exitState = outcome.signal === null ? 'crashed' : 'killed'
      for (const [id, entry] of this.pending) {
        clearTimeout(entry.timer)
        entry.reject(new WorkerError({ class: 'implementation_failure', reason: `worker exited before answering request ${String(id)}` }, -32000))
      }
      this.pending.clear()
    })
    this.helloFacts = (await this.call('hello', {})) as WorkerHello
    return this.helloFacts
  }

  /** Ask the child to exit, then escalate through the abort signal; awaits process close. */
  async shutdown(): Promise<void> {
    if (this.handle === undefined) return
    if (this.exitState === 'running') {
      try {
        await this.call('shutdown', {}, 5000)
      } catch {
        // The child may already be gone; escalation below covers it.
      }
      this.exitState = 'disposed'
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
   * @returns the worker's canonical JSON result.
   */
  call(method: string, params: Record<string, unknown>, timeoutMs = this.config.requestTimeoutMs): Promise<unknown> {
    const stdin = this.handle?.stdin
    if (stdin === undefined || this.exitState !== 'running') {
      return Promise.reject(new WorkerError({ class: 'implementation_failure', reason: 'autotqft worker is not running' }, -32000))
    }
    const id = this.nextId++
    return new Promise<unknown>((resolve, reject) => {
      const timer = setTimeout(() => {
        this.pending.delete(id)
        reject(new WorkerError({ class: 'unresolved', reason: `worker request ${method} exceeded ${String(timeoutMs)} ms` }, -32001))
      }, timeoutMs)
      this.pending.set(id, { resolve, reject, timer })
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
    if (frame.error !== undefined) {
      const data = frame.error.data as Partial<WorkerErrorData> | undefined
      entry.reject(new WorkerError({
        class: data?.class ?? 'implementation_failure',
        reason: data?.reason ?? (typeof frame.error.message === 'string' ? frame.error.message : 'worker error'),
      }, typeof frame.error.code === 'number' ? frame.error.code : -32603))
      return
    }
    entry.resolve(frame.result)
  }
}
