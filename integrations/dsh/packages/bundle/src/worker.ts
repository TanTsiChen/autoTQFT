/** DSH adapter to one independent serial Worker; waiting never cancels science. */
import { createHash, randomUUID } from 'node:crypto'
import { existsSync, mkdirSync, readFileSync, readdirSync } from 'node:fs'
import { join } from 'node:path'
import { execFile, spawn } from 'node:child_process'
import { promisify } from 'node:util'
import { setTimeout as sleep } from 'node:timers/promises'
import { Context, Service } from '@deepseek-ai/cordis'
import z from '@deepseek-ai/schemastery'
import { scrubbedParentEnv } from '@deepseek-ai/dsh-subprocess'
import type { WorkerErrorData, WorkerHello, WorkerProgram } from './protocol.js'
import { parseExactJson } from './exact-json.js'

declare module '@deepseek-ai/cordis' {
  interface Context { autotqftWorker: AutotqftWorker }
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
  /** Observation wait in milliseconds; never a computation deadline. */
  requestTimeoutMs: number
}

export const Config: z<Config> = z.object({
  python: z.string().required(),
  checkout: z.string().required(),
  runRoot: z.string().default(''),
  program: z.string().default('finite-symmetry'),
  requestTimeoutMs: z.number().min(1000).default(30_000),
})

/** A worker refusal or failure surfaced to the caller with its typed class. */
export class WorkerError extends Error {
  constructor(readonly data: WorkerErrorData, readonly code: number, readonly operation?: Operation) {
    super(data.reason)
    this.name = 'WorkerError'
  }
}


export interface Operation {
  kind: 'worker_operation'
  operation: string
  method: string
  state: 'running' | 'stopping' | 'completed' | 'interrupted' | 'unavailable'
  slots_charged?: number
  reply?: { result?: unknown; error?: { data: WorkerErrorData; code: number } }
}

export function isOperation(value: unknown): value is Operation {
  return value !== null && typeof value === 'object' && 'kind' in value && value.kind === 'worker_operation'
}

type Settlement = (id: string, slotsCharged: number) => void

export default class AutotqftWorker extends Service {
  static readonly Config = Config
  private helloFacts: WorkerHello | undefined
  private readonly settled = new Set<string>()
  private readonly observers = new Set<Settlement>()
  private active: string | undefined
  private exitState: 'disposed' | 'crashed' = 'disposed'
  private readonly connection = randomUUID()
  readonly ready: Promise<WorkerHello>
  readonly logPath: string

  constructor(ctx: Context, readonly config: Config) {
    super(ctx, 'autotqftWorker')
    this.logPath = join(config.runRoot, 'worker.log')
    this.ready = this.launch()
    ctx.effect(() => () => this.shutdown())
  }

  get hello(): WorkerHello {
    if (this.helloFacts === undefined) throw new Error('Worker has not completed hello')
    return this.helloFacts
  }
  get programs(): readonly WorkerProgram[] { return this.hello.programs }
  get workerExitState(): 'disposed' | 'crashed' { return this.exitState }
  get busy(): boolean { return this.active !== undefined }
  onSettled(callback: Settlement): () => void {
    this.observers.add(callback)
    return () => { this.observers.delete(callback) }
  }
  operationId(callId: string): string { return createHash('sha256').update(callId).digest('hex') }

  private async launch(): Promise<WorkerHello> {
    if (this.config.runRoot === '') throw new Error('Independent Worker requires an external run root')
    const executionThreads = process.env.AUTOTQFT_EXECUTION_THREADS
    if (executionThreads !== undefined &&
      (!/^[1-9][0-9]*$/.test(executionThreads) || !Number.isSafeInteger(Number(executionThreads)))) {
      throw new Error('AUTOTQFT_EXECUTION_THREADS must be a positive integer')
    }
    const env: NodeJS.ProcessEnv = {
      PYTHONPATH: `${this.config.checkout}/prototype`,
      AUTOTQFT_RUN_ROOT: this.config.runRoot,
      AUTOTQFT_PROGRAM: this.config.program,
      AUTOTQFT_WORKER_CLIENT_PID: String(process.pid),
      AUTOTQFT_WORKER_CONNECTION: this.connection,
      PYTHONDONTWRITEBYTECODE: '1',
      ...executionThreads === undefined ? {} : {
        AUTOTQFT_EXECUTION_THREADS: executionThreads,
        ...Object.fromEntries(['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
          'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'].map(key => [key, executionThreads])),
      },
      ...this.config.program !== 'lattice-proposal' || process.env.AUTOTQFT_LATTICE_TASK === undefined ? {} : { AUTOTQFT_LATTICE_TASK: process.env.AUTOTQFT_LATTICE_TASK },
      ...this.config.program !== 'lattice-proposal' || process.env.AUTOTQFT_RESUME_RUN === undefined ? {} : { AUTOTQFT_LATTICE_CONTEXT: process.env.AUTOTQFT_RESUME_RUN },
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

    const endpoint = join(this.config.runRoot, 'worker/owner.json')
    if (!existsSync(endpoint)) {
      const name = 'autotqft-worker-' + createHash('sha256').update(this.config.runRoot).digest('hex').slice(0, 16)
      mkdirSync(this.config.runRoot, { recursive: true })
      // tmux is the existing local execution owner. The short launch command
      // owns no calculation and does not serialize environment/credentials.
      const environment = { ...scrubbedParentEnv(), ...env }
      await promisify(execFile)('tmux', ['new-session', '-d', '-s', name, '-n', 'compute', '-c', this.config.checkout,
        '/usr/bin/env', '-i', ...Object.entries(environment).filter((entry): entry is [string, string] => entry[1] !== undefined)
          .map(([key, value]) => `${key}=${value}`),
        this.config.python, '-B', '-m', 'autotqft.dshworker', '--run-root', this.config.runRoot, '--persistent'])
      const limit = Date.now() + 30_000
      while (!existsSync(endpoint)) {
        if (Date.now() >= limit) throw new Error('Worker startup unavailable; inspect worker.log')
        await sleep(25)
      }
    }
    const owner = JSON.parse(readFileSync(endpoint, 'utf8')) as { hello: WorkerHello }
    if (owner.hello.selected_program !== this.config.program) throw new Error('Worker role differs from this connection')
    this.helloFacts = await this.control({ action: 'attach', pid: process.pid }) as WorkerHello
    const activePath = join(this.config.runRoot, 'worker/active.json')
    if (existsSync(activePath)) this.active = (parseExactJson(readFileSync(activePath, 'utf8')) as Operation).operation
    for (const file of readdirSync(join(this.config.runRoot, 'worker/operations'))) {
      if (!file.endsWith('.json')) continue
      const operation = this.retained(file.slice(0, -5))
      if (operation.state !== 'completed') this.active = operation.operation
    }
    return this.helloFacts
  }

  private control(request: Record<string, unknown>): Promise<unknown> {
    return new Promise((resolve, reject) => {
      // This process only reads/writes transport records. Scientific execution
      // stays with the independent owner, even if this connection disappears.
      const child = spawn(this.config.python, ['-B', '-m', 'autotqft.worker_transport', this.config.runRoot], {
        cwd: this.config.checkout, env: { ...scrubbedParentEnv(), PYTHONPATH: `${this.config.checkout}/prototype`, PYTHONDONTWRITEBYTECODE: '1' },
        stdio: ['pipe', 'pipe', 'pipe'],
      })
      let text = ''
      child.stdout.setEncoding('utf8').on('data', chunk => { text += chunk })
      child.stderr.resume()
      child.on('error', reject)
      child.on('close', () => {
        try {
          const response = parseExactJson(text.trim()) as { result?: unknown; error?: { data: WorkerErrorData; code: number } }
          if (response.error !== undefined) reject(new WorkerError(response.error.data, response.error.code))
          else resolve(response.result)
        } catch (error) { reject(error) }
      })
      child.stdin.on('error', reject)
      child.stdin.end(JSON.stringify({ ...request, connection: this.connection }))
    })
  }

  wasAdmitted(id: string): boolean {
    try { this.retained(id); return true } catch { return false }
  }

  async current(): Promise<Operation | { state: 'idle' }> {
    const value = await this.control({ action: 'status' }) as Operation | { state: 'idle' }
    if (isOperation(value)) this.settle(value)
    return value
  }

  private retained(id: string): Operation {
    if (!/^[a-zA-Z0-9_-]+$/.test(id)) throw new Error('Invalid operation identifier')
    const path = join(this.config.runRoot, 'worker/operations', `${id}.json`)
    if (existsSync(path)) return parseExactJson(readFileSync(path, 'utf8')) as Operation
    try {
      const active = parseExactJson(readFileSync(join(this.config.runRoot, 'worker/active.json'), 'utf8')) as Operation & { params?: unknown }
      if (active.operation === id) {
        const { params: _params, ...metadata } = active
        return metadata
      }
    } catch { /* Completion can atomically publish the reply and remove active. */ }
    try { return parseExactJson(readFileSync(path, 'utf8')) as Operation }
    catch { throw new WorkerError({ class: 'unresolved', reason: 'Operation is unavailable in this research run; inspect its retained transport records.' }, -32010) }
  }

  private settle(operation: Operation): void {
    if (operation.state === 'interrupted') this.exitState = 'crashed'
    if (operation.state !== 'completed') return
    if (this.active === operation.operation) this.active = undefined
    if (this.settled.has(operation.operation)) return
    if (!Number.isSafeInteger(operation.slots_charged) || operation.slots_charged! < 0)
      throw new WorkerError({ class: 'unresolved', reason: 'Operation has no retained accounting; read it with its producing adapter.' }, -32010)
    this.settled.add(operation.operation)
    for (const callback of this.observers) callback(operation.operation, operation.slots_charged!)
  }

  async observe(id: string, waitMs = 0, signal?: AbortSignal): Promise<Operation> {
    const until = Date.now() + waitMs
    let nextHealth = 0
    while (true) {
      let operation = this.retained(id)
      if (operation.state !== 'completed' && Date.now() >= nextHealth) {
        nextHealth = Date.now() + 5000
        try { operation = await this.control({ action: 'status', operation: id }) as Operation }
        catch { operation = { ...operation, state: 'unavailable' } }
      }
      this.settle(operation)
      if (operation.state === 'completed' || operation.state === 'interrupted' || operation.state === 'unavailable' || signal?.aborted === true || Date.now() >= until) return operation
      await sleep(Math.min(100, Math.max(1, until - Date.now())), undefined, signal === undefined ? {} : { signal }).catch(() => undefined)
    }
  }

  async stop(id: string): Promise<Operation> {
    const result = await this.control({ action: 'stop', operation: id }) as Operation
    this.settle(result)
    return result
  }

  /** Disposal releases the connection; the independent owner finishes accepted work. */
  async shutdown(): Promise<void> {
    await this.ready.catch(() => undefined)
    await this.control({ action: 'detach', pid: process.pid }).catch(() => undefined)
    if (this.active === undefined) await sleep(100)
  }

  /** Accounting observes all accepted results before freezing a final manifest. */
  async drain(): Promise<void> {
    const active = join(this.config.runRoot, 'worker/active.json')
    if (existsSync(active)) {
      const id = (parseExactJson(readFileSync(active, 'utf8')) as Operation).operation
      const operation = await this.observe(id, Number.MAX_SAFE_INTEGER)
      if (operation.state !== 'completed') throw new Error('Worker operation interrupted; inspect original evidence')
    }
    for (const file of readdirSync(join(this.config.runRoot, 'worker/operations'))) {
      if (!file.endsWith('.json')) continue
      const operation = await this.observe(file.slice(0, -5), Number.MAX_SAFE_INTEGER)
      if (operation.state !== 'completed') throw new Error('Worker operation remains interrupted; inspect original evidence')
    }
  }

  /** Synchronous consumers receive a result or a typed nonresult, never a handle disguised as data. */
  async call(method: string, params: Record<string, unknown>, timeoutMs = Number.MAX_SAFE_INTEGER, signal?: AbortSignal): Promise<unknown> {
    const value = await this.dispatch(method, params, timeoutMs, signal)
    if (isOperation(value)) throw new WorkerError({ class: 'unresolved', reason:
      `Operation ${value.operation} is ${value.state}; observe that operation instead of resubmitting.` }, -32001, value)
    return value
  }

  /** Agent tools can release their wait and explicitly receive an operation handle. */
  invoke(method: string, params: Record<string, unknown>, signal?: AbortSignal, callId?: string): Promise<unknown> {
    return this.dispatch(method, params, this.config.requestTimeoutMs, signal, callId)
  }

  private async dispatch(method: string, params: Record<string, unknown>, timeoutMs = this.config.requestTimeoutMs, signal?: AbortSignal, callId?: string): Promise<unknown> {
    if (signal?.aborted === true) throw new WorkerError({ class: 'unresolved', reason: 'Wait cancelled before admission; no operation submitted' }, -32002)
    if (method === 'hello') return this.hello
    if (method === 'shutdown') { await this.shutdown(); return { ok: true } }
    const id = callId === undefined ? randomUUID() : this.operationId(callId)
    // Record an identifiable operation before waiting. Never enqueue another
    // mutation behind a busy scientific Worker.
    let operation: Operation
    try { operation = await this.control({ action: 'submit', operation: id, method, params }) as Operation }
    catch (error) {
      // A failed delivery after atomic admission must retrieve the original
      // operation, not tell the caller to submit a replacement.
      if (error instanceof WorkerError || !this.wasAdmitted(id)) throw error
      operation = this.retained(id)
    }
    if (operation.state !== 'completed') this.active = id
    const completed = await this.observe(id, timeoutMs, signal)
    if (completed.state !== 'completed') return completed
    if (completed.reply?.error !== undefined) throw new WorkerError(completed.reply.error.data, completed.reply.error.code)
    return completed.reply?.result
  }
}
