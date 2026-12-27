/** DSH adapter to one independent serial Worker; waiting never cancels science. */
import { createHash, randomUUID } from 'node:crypto'
import { accessSync, constants, existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, statSync } from 'node:fs'
import { createServer } from 'node:net'
import { delimiter, join, resolve } from 'node:path'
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
  owner_state?: OwnerState
  owner_alive?: boolean
  slots_charged?: number
  reply?: { result?: unknown; error?: { data: WorkerErrorData; code: number } }
}

type OwnerState = 'running' | 'closing' | 'closed' | 'failed'
type Status = (Operation | { state: 'idle' }) & { owner_state: OwnerState; owner_alive: boolean }

export function isOperation(value: unknown): value is Operation {
  return value !== null && typeof value === 'object' && 'kind' in value && value.kind === 'worker_operation'
}

type Settlement = (id: string, slotsCharged: number) => void

/** Select once in the caller's execution environment, including relative PATH entries.
 * Keep symlink spelling: resolving a virtualenv's interpreter to its target can
 * change which environment Python loads. tmux's server PATH is not authoritative.
 */
function interpreter(config: Config, environment: NodeJS.ProcessEnv): string {
  const candidates = config.python.includes('/') ? [config.python]
    : (environment.PATH ?? '/usr/bin:/bin').split(delimiter).map(directory => join(directory, config.python))
  for (const candidate of candidates) {
    const path = resolve(config.checkout, candidate)
    try {
      accessSync(path, constants.X_OK)
      if (statSync(path).isFile()) return path
    } catch { /* Try the next PATH entry. Actual execution reports later failures. */ }
  }
  throw new Error('Configured Python command is unavailable; check the interpreter and PATH.')
}

/** A private one-use launch channel: environment values never enter tmux argv. */
async function startWorker(name: string, config: Config, environment: NodeJS.ProcessEnv): Promise<void> {
  // AF_UNIX paths are short on macOS; an operator's TMPDIR can exceed that
  // limit. This private (0700) Unix temporary directory contains no data file.
  const directory = mkdtempSync('/tmp/autotqft-worker-')
  const socket = join(directory, 'env')
  const server = createServer(client => {
    server.close()
    client.on('error', () => undefined)
    client.end(JSON.stringify(environment))
  })
  const bootstrap = `import os, sys
with open(os.path.join(sys.argv[3], 'worker.log'), 'a') as log:
    os.dup2(log.fileno(), sys.stdout.fileno())
    os.dup2(log.fileno(), sys.stderr.fileno())
import json, socket
with socket.socket(socket.AF_UNIX) as channel:
    channel.connect(sys.argv[1])
    environment = json.load(channel.makefile())
os.execve(sys.argv[2], [sys.argv[2], '-B', '-m', 'autotqft.dshworker', '--run-root', sys.argv[3], '--persistent'], environment)
`
  try {
    await new Promise<void>((resolve, reject) => {
      server.once('error', reject)
      server.listen(socket, resolve)
    })
    const { stdout } = await promisify(execFile)('tmux', ['new-session', '-d', '-P', '-F', '#{pane_pid}', '-s', name, '-n', 'compute', '-c', config.checkout,
      config.python, '-I', '-B', '-c', bootstrap, socket,
      config.python, config.runRoot])
    const pid = Number(stdout.trim())
    if (!Number.isSafeInteger(pid) || pid <= 0) throw new Error('Worker startup did not return a process identifier')
    while (!existsSync(join(config.runRoot, 'worker/owner.json'))) {
      // Only confirmed process disappearance ends startup early. An unavailable
      // observation is not an exit; the owner's handshake still decides readiness.
      try { process.kill(pid, 0) }
      catch (error) {
        if ((error as NodeJS.ErrnoException).code === 'ESRCH') {
          if (existsSync(join(config.runRoot, 'worker/owner.json'))) break
          const detail = existsSync(join(config.runRoot, 'worker.log')) ? 'inspect worker.log'
            : 'check the configured Python command and checkout'
          throw new Error(`Worker exited before startup completed; ${detail}.`)
        }
      }
      await sleep(100)
    }
  } finally {
    if (server.listening) server.close()
    rmSync(directory, { recursive: true, force: true })
  }
}

export default class AutotqftWorker extends Service {
  static readonly Config = Config
  private helloFacts: WorkerHello | undefined
  private readonly settled = new Set<string>()
  private readonly observers = new Set<Settlement>()
  private active: string | undefined
  private exitState: 'disposed' | 'crashed' = 'disposed'
  private python: string
  private readonly connection = randomUUID()
  private connectionAttempted = false
  private readonly startup: Promise<WorkerHello>
  private release: Promise<void> | undefined
  readonly ready: Promise<WorkerHello>
  readonly logPath: string

  constructor(ctx: Context, readonly config: Config) {
    super(ctx, 'autotqftWorker')
    this.python = config.python
    this.logPath = join(config.runRoot, 'worker.log')
    // The caller may stop waiting, but disposal still owns eventual startup
    // and release of this connection. A readiness timeout cannot abandon it.
    this.startup = this.launch()
    this.ready = new Promise((resolve, reject) => {
      const timer = setTimeout(() => reject(new Error('Worker startup unavailable; inspect worker.log')), 30_000)
      this.startup.then(resolve, reject).finally(() => clearTimeout(timer))
    })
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
      ...process.env.AUTOTQFT_INVESTMENT === undefined ? {} : { AUTOTQFT_INVESTMENT: process.env.AUTOTQFT_INVESTMENT },
      ...executionThreads === undefined ? {} : {
        AUTOTQFT_EXECUTION_THREADS: executionThreads,
        ...Object.fromEntries(['OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
          'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'].map(key => [key, executionThreads])),
      },
      ...this.config.program !== 'lattice-proposal' || process.env.AUTOTQFT_LATTICE_TASK === undefined ? {} : { AUTOTQFT_LATTICE_TASK: process.env.AUTOTQFT_LATTICE_TASK },
      ...this.config.program !== 'lattice-proposal' || process.env.AUTOTQFT_RESUME_RUN === undefined ? {} : { AUTOTQFT_LATTICE_CONTEXT: process.env.AUTOTQFT_RESUME_RUN },
      ...this.config.program !== 'proposal-check' || process.env.AUTOTQFT_RESUME_RUN === undefined ? {} : { AUTOTQFT_CHECK_CONTEXT: process.env.AUTOTQFT_RESUME_RUN },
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
      // The operator can qualify a selected category while preparing a lattice task.
      // It does not receive the grant to execute generated category methods.
      ...!['method-development', 'free-exploration'].includes(this.config.program) || process.env.AUTOTQFT_METHOD_EXECUTION === undefined
        ? {} : { AUTOTQFT_METHOD_EXECUTION: process.env.AUTOTQFT_METHOD_EXECUTION },
      ...!['method-development', 'free-exploration', 'operator'].includes(this.config.program) ? {} : Object.fromEntries(
        ['JULIA_BIN', 'JULIA_VERIFY_PROJECT', 'JULIA_DEPOT_PATH', 'JULIAUP_DEPOT_PATH']
          .filter(key => process.env[key] !== undefined).map(key => [key, process.env[key] as string])),
      // The selected route, model and effort are not secrets; the worker records them as a proposal's origin.
      ...Object.fromEntries(['AUTOTQFT_DSH_ROUTE', 'AUTOTQFT_DSH_MODEL', 'AUTOTQFT_DSH_EFFORT'].filter(key => process.env[key] !== undefined).map(key => [key, process.env[key]])),
    }

    const environment = { ...scrubbedParentEnv(), ...env }
    this.python = interpreter(this.config, environment)
    const endpoint = join(this.config.runRoot, 'worker/owner.json')
    if (!existsSync(endpoint)) {
      const name = 'autotqft-worker-' + createHash('sha256').update(this.config.runRoot).digest('hex').slice(0, 16)
      mkdirSync(this.config.runRoot, { recursive: true })
      this.connectionAttempted = true
      await startWorker(name, { ...this.config, python: this.python }, environment)
    }
    const owner = JSON.parse(readFileSync(endpoint, 'utf8')) as { hello: WorkerHello }
    if (owner.hello.selected_program !== this.config.program) throw new Error('Worker role differs from this connection')
    // An attach reply can fail after its effect, just like a submission reply.
    this.connectionAttempted = true
    this.helloFacts = await this.control({ action: 'attach', pid: process.pid }) as WorkerHello
    // One locked snapshot; completion may remove active.json during reconnect.
    // Do not settle before policy subscribers have restored their reservations.
    const status = await this.control({ action: 'status' }) as Status
    this.health(status)
    if (isOperation(status) && status.state !== 'completed') this.active = status.operation
    return this.helloFacts
  }

  private control(request: Record<string, unknown>, signal?: AbortSignal, waitMs = this.config.requestTimeoutMs): Promise<unknown> {
    return new Promise((resolve, reject) => {
      // This process only reads/writes transport records. Scientific execution
      // stays with the independent owner, even if this connection disappears.
      const child = spawn(this.python, ['-B', '-m', 'autotqft.worker_transport', this.config.runRoot], {
        cwd: this.config.checkout, env: { ...scrubbedParentEnv(), PYTHONPATH: `${this.config.checkout}/prototype`, PYTHONDONTWRITEBYTECODE: '1' },
        stdio: ['pipe', 'pipe', 'pipe'],
        // Only read-only observation can be abandoned. A mutation must return
        // or reconcile its durable effect before its caller releases ownership.
        ...request.action === 'status' ? { signal, timeout: Math.max(1, Math.min(waitMs, 2_147_483_647)), killSignal: 'SIGKILL' as const } : {},
      })
      let text = ''
      child.stdout.setEncoding('utf8').on('data', chunk => { text += chunk })
      child.stderr.resume()
      child.on('error', reject)
      child.on('close', (_code, stopped) => {
        try {
          if (request.action === 'status' && stopped !== null)
            throw new WorkerError({ class: 'unresolved', reason: 'Worker status observation unavailable; the original computation is unchanged.' }, -32001)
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

  private health(status: { owner_state?: OwnerState }): void {
    if (status.owner_state === 'failed') this.exitState = 'crashed'
  }

  async current(signal?: AbortSignal): Promise<Status> {
    const value = await this.control({ action: 'status' }, signal) as Status
    this.health(value)
    if (isOperation(value)) {
      if (value.state !== 'completed') this.active = value.operation
      this.settle(value)
    }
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
    this.health(operation)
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
    let unavailable = false
    let retryDelay = 250
    while (true) {
      let operation = this.retained(id)
      if (operation.state !== 'completed' && !signal?.aborted && Date.now() >= nextHealth) {
        // A zero wait requests one bounded status sample, without polling.
        const sampleMs = waitMs === 0 ? this.config.requestTimeoutMs : Math.min(this.config.requestTimeoutMs, Math.max(1, until - Date.now()))
        try {
          operation = await this.control({ action: 'status', operation: id }, signal, sampleMs) as Operation
          unavailable = false
          retryDelay = 250
          nextHealth = Date.now() + 5000
        }
        catch {
          operation = this.retained(id)
          unavailable = true
          nextHealth = Date.now() + retryDelay
          retryDelay = Math.min(5000, retryDelay * 2)
        }
      }
      if (unavailable && operation.state !== 'completed') operation = { ...operation, state: 'unavailable' }
      this.settle(operation)
      if (operation.state === 'completed' || operation.state === 'interrupted' || signal?.aborted === true || Date.now() >= until) return operation
      // Back off status subprocesses, not retained completion or cancellation.
      // Every consumer uses this one wait and its original deadline.
      await sleep(Math.min(100, Math.max(1, until - Date.now())), undefined, signal === undefined ? {} : { signal }).catch(() => undefined)
    }
  }

  async stop(id: string): Promise<Operation> {
    const result = await this.control({ action: 'stop', operation: id }) as Operation
    this.settle(result)
    return result
  }

  /** Disposal releases the connection; the independent owner finishes accepted work. */
  shutdown(): Promise<void> {
    return this.release ??= this.releaseConnection()
  }

  private async releaseConnection(): Promise<void> {
    await this.startup.catch(() => undefined)
    // Startup has now either handed over a connection or definitively failed.
    // Preflight failures must not attempt controls using an invalid interpreter.
    if (!this.connectionAttempted || !existsSync(join(this.config.runRoot, 'worker/owner.json'))) return
    let delay = 250
    while (true) {
      try {
        // Idempotent and connection-scoped: a lost reply can be retried without
        // releasing a successor, stopping science or adding another registry.
        await this.control({ action: 'detach', pid: process.pid })
        return
      } catch {
        if (delay === 250)
          process.stderr.write('autotqft-worker: release unavailable; retaining responsibility for this connection.\n')
        await sleep(delay)
        delay = Math.min(5000, delay * 2)
      }
    }
  }

  /** Observe accepted work; finalization also releases and joins its sole writer. */
  async drain(close = false): Promise<void> {
    if (close) await this.shutdown()
    let status: Status
    let observationDelay = 250
    while (true) {
      try {
        status = await this.control({ action: 'status' }) as Status
      } catch {
        // Observation failure is not execution failure. Never freeze a ledger
        // whose writer may still be changing it, nor resubmit accepted work.
        if (observationDelay === 250)
          process.stderr.write('autotqft-worker: status unavailable; waiting without resubmission or finalizing the ledger.\n')
        await sleep(observationDelay)
        observationDelay = Math.min(5000, observationDelay * 2)
        continue
      }
      this.health(status)
      if (isOperation(status)) this.settle(status)
      if (status.owner_state === 'closing') { await sleep(100); continue }
      if (isOperation(status) && ['running', 'stopping'].includes(status.state)) {
        await this.observe(status.operation, 5000)
        continue
      }
      if (close && status.owner_alive) { await sleep(100); continue }
      break
    }
    for (const file of readdirSync(join(this.config.runRoot, 'worker/operations'))) {
      if (!file.endsWith('.json')) continue
      const id = file.slice(0, -5)
      if (!this.settled.has(id)) this.settle(this.retained(id))
    }
    if (status.owner_state === 'failed' || (isOperation(status) && status.state === 'interrupted'))
      throw new Error('Worker owner exited unexpectedly; operation may be interrupted; inspect original evidence')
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
      if (!this.wasAdmitted(id)) {
        await this.current().catch(() => undefined)
        throw error
      }
      try {
        // The transport owns request identity. A structured post-admission
        // error is still a lost acknowledgement, not refusal of accepted work.
        operation = await this.control({ action: 'status', operation: id, method, params }) as Operation
      } catch (recovery) {
        if (recovery instanceof WorkerError && recovery.data.class === 'invalid_request') throw recovery
        throw new WorkerError({ class: 'unresolved', reason:
          `Submission acknowledgement unavailable; inspect operation ${id} and its original request before resubmitting.` }, -32001)
      }
    }
    if (operation.state !== 'completed') this.active = id
    return this.result(await this.observe(id, timeoutMs, signal))
  }

  private result(completed: Operation): unknown {
    if (completed.state !== 'completed') return completed
    if (completed.reply?.error !== undefined) throw new WorkerError(completed.reply.error.data, completed.reply.error.code)
    return completed.reply?.result
  }
}
