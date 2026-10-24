import { execFileSync, spawn, type ChildProcess } from 'node:child_process'
import { createHash } from 'node:crypto'
import fs from 'node:fs'
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { syncBuiltinESMExports } from 'node:module'
import { tmpdir } from 'node:os'
import { basename, dirname, join, relative, resolve } from 'node:path'
import { setTimeout as sleep } from 'node:timers/promises'
import { Context } from '@deepseek-ai/cordis'
import SystemPrompt from '@deepseek-ai/dsh-system-prompt'
import ToolRuntime from '@deepseek-ai/dsh-tools'
import { brandString } from '@deepseek-ai/dsh-brand'
import { describe, expect, it, vi } from 'vitest'
import Worker, { isOperation, WorkerError, type Operation } from '../src/worker.js'
import * as tools from '../src/tools.js'
import * as policy from '../src/policy.js'

const checkout = resolve(import.meta.dirname, '../../../../..')
const python = process.env.AUTOTQFT_PYTHON ?? 'python3'
const script = `
import os, time
from pathlib import Path
from autotqft import dshworker, worker_transport
original = dshworker.Worker.dispatch
def dispatch(self, method, params):
    if method.endswith('.propose'):
        time.sleep(1.3)
    return original(self, method, params)
dshworker.Worker.dispatch = dispatch
worker_transport.serve(dshworker.configured_worker, Path(os.environ['AUTOTQFT_RUN_ROOT']))
`

async function waitFor(predicate: () => boolean): Promise<void> {
  for (let i = 0; i < 200; i++) { if (predicate()) return; await sleep(25) }
  throw new Error('Controlled Worker did not reach the expected boundary')
}

async function context(root: string, program = 'finite-symmetry'): Promise<Context> {
  const ctx = new Context()
  await ctx.plugin(Worker, { python, checkout, runRoot: root, program, requestTimeoutMs: 1000 })
  await ctx.autotqftWorker.ready
  await ctx.plugin(SystemPrompt)
  await ctx.plugin(ToolRuntime, {})
  await ctx.plugin(tools)
  await ctx.plugin(policy, { mode: 'deny', slots: 3, maxValidationRequests: 2, allocation: '' })
  return ctx
}

async function setup(program = 'finite-symmetry', methodRoot = ''): Promise<{ root: string; child: ChildProcess; ctx: Context }> {
  const root = mkdtempSync(join(tmpdir(), 'autotqft-lifetime-'))
  const child = spawn(python, ['-B', '-c', script], {
    cwd: checkout, detached: true, env: { ...process.env, PYTHONPATH: join(checkout, 'prototype'),
      AUTOTQFT_RUN_ROOT: root, AUTOTQFT_PROGRAM: program, AUTOTQFT_METHOD_ROOTS: methodRoot }, stdio: ['ignore', 'ignore', 'pipe'],
  })
  child.stderr?.resume()
  await waitFor(() => existsSync(join(root, 'worker/owner.json')))
  return { root, child, ctx: await context(root, program) }
}

async function cleanup(ctx: Context, child: ChildProcess, root: string): Promise<void> {
  await ctx.fiber.dispose()
  await waitFor(() => child.exitCode !== null || child.signalCode !== null)
  rmSync(root, { recursive: true, force: true })
}

const invoke = (ctx: Context, id: string, name: string, args: Record<string, unknown>) => ctx.tools.execute({
  callId: brandString(id), name, arguments: args, signal: new AbortController().signal,
})
const value = (result: Awaited<ReturnType<typeof invoke>>) => JSON.parse(result.content.filter(x => x.type === 'text').map(x => x.text).join(''))

const statement = {
  subject: 'Controlled method attempts', assumptions: ['No mathematical claim'],
  theorem_dependencies: ['No theorem is asserted'], intended_benefit: 'Check retained work through actual tools',
  output_profile: 'untrusted-research-report',
  input_domain: { description: 'An input and an optional delay', parameter_schema: {
    type: 'object', required: ['n'], additionalProperties: false,
    properties: { n: { type: 'integer' }, pause: { type: 'boolean' }, fail: { type: 'boolean' } },
  } },
}
const methodSource = 'import time\ndef construct(p):\n    if p.get("pause"):\n        time.sleep(10)\n    if p.get("fail"):\n        raise RuntimeError("controlled failed attempt")\n    return {"value": p["n"]}\n'

describe('shared Worker lifetime at the actual DSH tool adapter', () => {
  it.each([false, true])('settles a stopped method prefix once across reuse and reconnect (reuse=%s)', async reused => {
    const producer = await setup('method-development')
    let selected = producer
    let receiver: Context | undefined
    try {
      const proposed = await invoke(producer.ctx, 'method', 'autotqft_method_development_propose_method', {
        name: 'partial-accounting', statement, python_source: methodSource, rationale: 'Controlled partial-batch receiving',
      })
      expect(proposed.isError).not.toBe(true)
      if (reused) selected = await setup('method-development', producer.root)
      const verb = reused ? 'apply_method' : 'run_method'
      const args = { name: 'partial-accounting', slots: 2, parameters: [{ n: 1 }, { n: 2, pause: true }], seconds: 20,
        ...reused ? { method_root: basename(producer.root), version: 1 } : {} }
      const refused = await invoke(selected.ctx, 'refused', `autotqft_method_development_${verb}`, { ...args, name: 'missing' })
      expect(refused.isError).toBe(true)
      expect(selected.ctx.autotqftPolicy.budget.proposal_slots_used).toBe(0)
      const submitted = await invoke(selected.ctx, 'batch', `autotqft_method_development_${verb}`, args)
      expect(submitted.isError).not.toBe(true)
      const pending = value(submitted) as Operation
      expect(isOperation(pending)).toBe(true)
      const ledger = () => JSON.parse(readFileSync(join(selected.root, 'worker/ledger.json'), 'utf8'))
      expect(ledger().method_development.experiments).toHaveLength(1)
      const report = join(selected.root, ledger().method_development.experiments[0].path, 'report.json')
      const original = readFileSync(report)
      await invoke(selected.ctx, 'stop', 'autotqft_operation', { operation: pending.operation, action: 'stop' })
      await selected.ctx.fiber.dispose()
      await waitFor(() => selected.child.exitCode !== null)
      receiver = await context(selected.root, 'method-development')
      for (const id of ['receive', 'again']) {
        const result = await invoke(receiver, id, 'autotqft_operation', { operation: pending.operation, action: 'status' })
        expect(result.isError).toBe(true)
        expect(receiver.autotqftPolicy.budget).toMatchObject({ proposal_slots_used: 1, model_slots_used: 1, deterministic_slots_used: 0 })
      }
      const replay = await invoke(receiver, 'batch', `autotqft_method_development_${verb}`, args)
      expect(replay.isError).toBe(true)
      expect(receiver.autotqftPolicy.budget.proposal_slots_used).toBe(1)
      expect(ledger().method_development.experiments).toHaveLength(1)
      expect(readFileSync(report)).toEqual(original)
      expect(JSON.parse(readFileSync(join(selected.root, 'policy/budget.json'), 'utf8')).pending_proposals).toEqual([])
      const over = await invoke(receiver, 'over', `autotqft_method_development_${verb}`, { ...args, slots: 3, parameters: [{ n: 1 }, { n: 2 }, { n: 3 }] })
      expect(over.isError).toBe(true)
      expect(receiver.autotqftPolicy.budget.proposal_denials).toBe(1)
    } finally {
      await cleanup(receiver ?? selected.ctx, selected.child, selected.root)
      if (selected !== producer) await cleanup(producer.ctx, producer.child, producer.root)
    }
  }, 30_000)

  it('charges a retained failed method attempt while the unfinished remainder stays uncharged', async () => {
    const { root, child, ctx } = await setup('method-development')
    try {
      await invoke(ctx, 'method', 'autotqft_method_development_propose_method', {
        name: 'partial-accounting', statement, python_source: methodSource, rationale: 'Typed nonresult accounting',
      })
      const pending = value(await invoke(ctx, 'batch', 'autotqft_method_development_run_method', {
        name: 'partial-accounting', slots: 2, parameters: [{ n: 1, fail: true }, { n: 2, pause: true }], seconds: 20,
      })) as Operation
      expect(isOperation(pending)).toBe(true)
      await invoke(ctx, 'stop', 'autotqft_operation', { operation: pending.operation, action: 'stop' })
      const result = await invoke(ctx, 'finish', 'autotqft_operation', { operation: pending.operation, action: 'wait', wait_ms: 5000 })
      expect(result.isError).toBe(true)
      const ledger = JSON.parse(readFileSync(join(root, 'worker/ledger.json'), 'utf8'))
      expect(ledger.method_development.experiments).toHaveLength(1)
      expect(ledger.method_development.experiments[0].classification).toBe('implementation_failure')
      expect(ledger.candidates).toEqual([])
      expect(ctx.autotqftPolicy.budget.proposal_slots_used).toBe(1)
    } finally { await cleanup(ctx, child, root) }
  }, 20_000)

  it('does not charge an acknowledgement, reject science on wait expiry, or submit a hidden duplicate', async () => {
    const { root, child, ctx } = await setup()
    try {
      const first = await invoke(ctx, 'proposal', 'autotqft_finite_symmetry_propose', { slots: 1 })
      expect(first.isError).not.toBe(true)
      const pending = value(first) as Operation
      expect(isOperation(pending)).toBe(true)
      expect(ctx.autotqftPolicy.budget.proposal_slots_used).toBe(0)
      const busy = await invoke(ctx, 'duplicate', 'autotqft_finite_symmetry_propose', { slots: 1 })
      expect(busy.isError).toBe(true)
      expect(ctx.autotqftWorker.wasAdmitted(ctx.autotqftWorker.operationId('duplicate'))).toBe(false)
      const result = await invoke(ctx, 'observe', 'autotqft_operation', { operation: pending.operation, action: 'wait', wait_ms: 5000 })
      const candidate = value(result).candidates[0].candidate_record_id
      expect(ctx.autotqftPolicy.budget.proposal_slots_used).toBe(1)
      await invoke(ctx, 'observe-again', 'autotqft_operation', { operation: pending.operation, action: 'status' })
      expect(ctx.autotqftPolicy.budget.proposal_slots_used).toBe(1)
      let proof = value(await invoke(ctx, 'proof', 'autotqft_finite_symmetry_validate', { candidate_record_id: candidate }))
      if (isOperation(proof)) proof = value(await invoke(ctx, 'proof-observe', 'autotqft_operation', { operation: proof.operation, action: 'wait', wait_ms: 15000 }))
      expect(proof.verification_proved).toBe(true)
      expect(ctx.autotqftPolicy.budget.validation_requests).toBe(1)
      const ledger = JSON.parse(readFileSync(join(root, 'worker/ledger.json'), 'utf8'))
      expect(ledger.candidates).toHaveLength(1)
      expect(ledger.validations).toHaveLength(1)
    } finally { await cleanup(ctx, child, root) }
  }, 30_000)

  it('preserves completion and allocation across host disposal and later connection', async () => {
    const { root, child, ctx } = await setup()
    let receiver: Context | undefined
    try {
      const pending = value(await invoke(ctx, 'proposal', 'autotqft_finite_symmetry_propose', { slots: 1 })) as Operation
      expect(isOperation(pending)).toBe(true)
      await ctx.fiber.dispose()
      await waitFor(() => child.exitCode !== null)
      const closure = JSON.parse(readFileSync(join(root, 'worker/owner.json'), 'utf8')).closure
      expect(closure.reason).toBe('connection_released')
      expect(closure.connection.released).toBe(true)
      receiver = await context(root)
      const result = await invoke(receiver, 'later', 'autotqft_operation', { operation: pending.operation, action: 'wait' })
      expect(value(result).candidates).toHaveLength(1)
      expect(receiver.autotqftPolicy.budget.proposal_slots_used).toBe(1)
      await invoke(receiver, 'again', 'autotqft_operation', { operation: pending.operation, action: 'status' })
      expect(receiver.autotqftPolicy.budget.proposal_slots_used).toBe(1)
      expect(JSON.parse(readFileSync(join(root, 'worker/owner.json'), 'utf8')).closure).toEqual(closure)
    } finally { await cleanup(receiver ?? ctx, child, root) }
  }, 15_000)

  it('cancels observation without stopping the actual operation', async () => {
    const { root, child, ctx } = await setup()
    try {
      const abort = new AbortController()
      const result = ctx.autotqftWorker.invoke('finite-symmetry.propose', { slots: 1 }, abort.signal)
      setTimeout(() => abort.abort(), 100)
      const pending = await result
      expect(isOperation(pending)).toBe(true)
      const completed = await ctx.autotqftWorker.observe((pending as Operation).operation, 5000)
      expect(completed.state).toBe('completed')
      expect(completed.reply?.error).toBeUndefined()
      expect(JSON.parse(readFileSync(join(root, 'worker/owner.json'), 'utf8'))).toMatchObject({ state: 'running' })
      expect(JSON.parse(readFileSync(join(root, 'worker/owner.json'), 'utf8')).closure).toBeUndefined()
    } finally { await cleanup(ctx, child, root) }
  }, 15_000)

  it.each(['wait', 'cancel', 'current'])('releases the actual status subprocess when observation ends (%s)', async mode => {
    const { root, child, ctx } = await setup()
    let holder: ChildProcess | undefined
    try {
      const pending = await ctx.autotqftWorker.invoke('finite-symmetry.propose', { slots: 1 }) as Operation
      expect(isOperation(pending)).toBe(true)
      holder = spawn(python, ['-B', '-c', `import fcntl, sys, time
from pathlib import Path
root = Path(sys.argv[1])
with (root/'worker/control.lock').open('a') as lease:
    fcntl.flock(lease, fcntl.LOCK_EX)
    (root/'held').touch()
    time.sleep(2.5)
`, root], { stdio: 'ignore' })
      await waitFor(() => existsSync(join(root, 'held')))
      const abort = new AbortController()
      const timer = mode === 'wait' ? undefined : setTimeout(() => abort.abort(), 50)
      const began = Date.now()
      const result = await ctx.tools.execute({ callId: brandString('contended-observation'), name: 'autotqft_operation',
        arguments: mode === 'current' ? { action: 'status' }
          : { action: 'wait', operation: pending.operation, wait_ms: 1000 }, signal: abort.signal })
      if (timer !== undefined) clearTimeout(timer)
      expect(Date.now() - began).toBeLessThan(2000)
      expect(holder.exitCode).toBeNull()
      expect(child.exitCode).toBeNull()
      if (mode === 'wait') expect(value(result).state).toBe('unavailable')
      else expect(result.isError).toBe(true)
      await waitFor(() => holder!.exitCode !== null)
      const completed = await ctx.autotqftWorker.observe(pending.operation, 5000)
      expect(completed.state).toBe('completed')
      expect(completed.reply?.error).toBeUndefined()
      const ledger = await ctx.autotqftWorker.call('ledger', {}) as { candidates: unknown[] }
      expect(ledger.candidates).toHaveLength(1)
    } finally {
      if (holder !== undefined && holder.exitCode === null && holder.signalCode === null) {
        holder.kill()
        await waitFor(() => holder!.exitCode !== null || holder!.signalCode !== null)
      }
      await cleanup(ctx, child, root)
    }
  }, 15_000)

  it('settles pending results before final accounting without another model call', async () => {
    const { root, child, ctx } = await setup()
    try {
      const pending = value(await invoke(ctx, 'pending', 'autotqft_finite_symmetry_propose', { slots: 1 }))
      expect(isOperation(pending)).toBe(true)
      await ctx.autotqftWorker.drain()
      expect(ctx.autotqftPolicy.budget.proposal_slots_used).toBe(1)
      const ledger = await ctx.autotqftWorker.call('ledger', {}) as { candidates: unknown[] }
      expect(ledger.candidates).toHaveLength(1)
    } finally { await cleanup(ctx, child, root) }
  }, 15_000)

  it.each(['untyped', 'typed'])('recovers bound admission when the reply to submission is lost (%s)', async failure => {
    const { root, child, ctx } = await setup()
    try {
      const worker = ctx.autotqftWorker as any
      const control = worker.control.bind(worker)
      worker.control = async (request: Record<string, unknown>) => {
        const reply = await control(request)
        if (request.action === 'submit') {
          worker.control = control
          throw failure === 'typed'
            ? new WorkerError({ class: 'implementation_failure', reason: 'Controlled post-admission failure' }, -32010)
            : new Error('controlled reply loss')
        }
        return reply
      }
      const delivered = await invoke(ctx, 'lost-reply', 'autotqft_finite_symmetry_propose', { slots: 1 })
      expect(delivered.isError).not.toBe(true)
      const pending = value(delivered)
      expect(isOperation(pending)).toBe(true)
      expect(worker.busy).toBe(true)
      const completed = await worker.observe(pending.operation, 5000)
      expect(completed.reply.result.candidates).toHaveLength(1)
      const repeated = await invoke(ctx, 'lost-reply', 'autotqft_finite_symmetry_propose', { slots: 1 })
      expect(value(repeated).candidates).toHaveLength(1)
      const changed = await invoke(ctx, 'lost-reply', 'autotqft_finite_symmetry_propose', { slots: 2 })
      expect(changed.isError).toBe(true)
      expect(changed.error?.message).toContain('different request')
      const ledger = await worker.call('ledger', {})
      expect(ledger.candidates).toHaveLength(1)
      expect(ctx.autotqftPolicy.budget.proposal_slots_used).toBe(1)
      expect(JSON.parse(readFileSync(join(root, 'policy/budget.json'), 'utf8')).pending_proposals).toEqual([])
    } finally { await cleanup(ctx, child, root) }
  }, 15_000)

  it('distinguishes unavailable observation from actual Worker loss', async () => {
    const { root, child, ctx } = await setup()
    try {
      const pending = await ctx.autotqftWorker.invoke('finite-symmetry.propose', { slots: 1 }) as Operation
      const worker = ctx.autotqftWorker as any
      const control = worker.control.bind(worker)
      worker.control = async () => { throw new Error('controlled observation failure') }
      expect((await worker.observe(pending.operation)).state).toBe('unavailable')
      expect(worker.workerExitState).not.toBe('crashed')
      worker.control = control
      child.kill('SIGKILL')
      await waitFor(() => child.signalCode !== null)
      expect((await worker.observe(pending.operation)).state).toBe('interrupted')
      expect(worker.workerExitState).toBe('crashed')
      await expect(worker.drain()).rejects.toThrow('interrupted')
    } finally { await cleanup(ctx, child, root) }
  }, 15_000)

  it('keeps the allocation reservation when DSH cancels delivery and recovers the operation without its id', async () => {
    const { root, child, ctx } = await setup()
    try {
      const abort = new AbortController()
      const request = ctx.tools.execute({ callId: brandString('cancelled-tool'), name: 'autotqft_finite_symmetry_propose',
        arguments: { slots: 1 }, signal: abort.signal })
      await waitFor(() => ctx.autotqftWorker.wasAdmitted(ctx.autotqftWorker.operationId('cancelled-tool')))
      abort.abort()
      await request
      const current = value(await invoke(ctx, 'find-current', 'autotqft_operation', { action: 'status' })) as Operation
      expect(isOperation(current)).toBe(true)
      await invoke(ctx, 'recover-result', 'autotqft_operation', { operation: current.operation, action: 'wait', wait_ms: 5000 })
      expect(ctx.autotqftPolicy.budget.proposal_slots_used).toBe(1)
    } finally { await cleanup(ctx, child, root) }
  }, 15_000)

  it('keeps synchronous return types honest while exposing the original operation on wait expiry', async () => {
    const { root, child, ctx } = await setup()
    try {
      let pending: Operation | undefined
      try { await ctx.autotqftWorker.call('finite-symmetry.propose', { slots: 1 }, 10) }
      catch (error) { pending = (error as { operation?: Operation }).operation }
      expect(pending?.kind).toBe('worker_operation')
      const completed = await ctx.autotqftWorker.observe(pending!.operation, 5000)
      expect(completed.reply?.error).toBeUndefined()
      expect(completed.state).toBe('completed')
    } finally { await cleanup(ctx, child, root) }
  }, 15_000)

  it('keeps operation access inside the selected role root', async () => {
    const { root, child, ctx } = await setup()
    try {
      const outside = await invoke(ctx, 'outside', 'autotqft_operation', { operation: '../other', action: 'status' })
      expect(outside.isError).toBe(true)
      expect(ctx.autotqftPolicy.allowed.has('jobs')).toBe(false)
    } finally { await cleanup(ctx, child, root) }
  }, 10_000)

  it('keeps finalization pending through an observation outage and joins the writer', async () => {
    const { root, child, ctx } = await setup()
    const worker = ctx.autotqftWorker as any
    const control = worker.control.bind(worker)
    let drain: Promise<void> | undefined
    let finished = false
    try {
      const pending = value(await invoke(ctx, 'pending-outage', 'autotqft_finite_symmetry_propose', { slots: 1 }))
      expect(isOperation(pending)).toBe(true)
      worker.control = async (request: Record<string, unknown>) => {
        if (request.action === 'status') throw new Error('controlled temporary observation outage')
        return control(request)
      }
      drain = worker.drain(true).finally(() => { finished = true })
      await sleep(600) // the operation itself can finish while observation is unavailable
      expect(finished).toBe(false)
      worker.control = control
      await drain
      expect(ctx.autotqftPolicy.budget.proposal_slots_used).toBe(1)
      expect(JSON.parse(readFileSync(join(root, 'worker/owner.json'), 'utf8')).state).toBe('closed')
      const original = readFileSync(join(root, 'worker/ledger.json'))
      await sleep(200)
      expect(readFileSync(join(root, 'worker/ledger.json'))).toEqual(original)
      expect((await worker.observe(pending.operation)).reply.result.candidates).toHaveLength(1)
    } finally {
      worker.control = control
      await drain
      await cleanup(ctx, child, root)
    }
  }, 15_000)

  it('detects idle process loss without discarding the completed result', async () => {
    const { root, child, ctx } = await setup()
    try {
      const pending = value(await invoke(ctx, 'idle-loss', 'autotqft_finite_symmetry_propose', { slots: 1 })) as Operation
      const original = await ctx.autotqftWorker.observe(pending.operation, 5000)
      expect(original.state).toBe('completed')
      child.kill('SIGKILL')
      await waitFor(() => child.signalCode !== null)
      await expect(ctx.autotqftWorker.drain()).rejects.toThrow('exited unexpectedly')
      expect(ctx.autotqftWorker.workerExitState).toBe('crashed')
      expect((await ctx.autotqftWorker.observe(pending.operation)).reply).toEqual(original.reply)
      expect(ctx.autotqftPolicy.budget.proposal_slots_used).toBe(1)
    } finally { await cleanup(ctx, child, root) }
  }, 15_000)

  it('keeps an unbounded synchronous read attached to its original accepted operation', async () => {
    const { root, child, ctx } = await setup()
    const worker = ctx.autotqftWorker as any
    const control = worker.control.bind(worker)
    let request: Promise<unknown> | undefined
    try {
      let statuses = 0
      worker.control = async (input: Record<string, unknown>) => {
        if (input.action === 'status' && statuses++ < 2) throw new Error('controlled transient observation failure')
        return control(input)
      }
      request = worker.call('finite-symmetry.propose', { slots: 1 })
      expect(await request).toHaveProperty('candidates')
      expect((await worker.call('ledger', {})).candidates).toHaveLength(1)
    } finally {
      worker.control = control
      await request
      await cleanup(ctx, child, root)
    }
  }, 15_000)

  it('cancels the observation retry wait without stopping or resubmitting the method', async () => {
    const { root, child, ctx } = await setup('method-development')
    const worker = ctx.autotqftWorker as any
    const control = worker.control.bind(worker)
    const abort = new AbortController()
    let timer: ReturnType<typeof setTimeout> | undefined
    let cancelledAt = 0
    try {
      await worker.call('method-development.propose_method', {
        name: 'partial-accounting', statement, python_source: methodSource, rationale: 'Observation cancellation control',
      })
      let statuses = 0
      worker.control = async (...args: Parameters<typeof control>) => {
        if (args[0].action === 'status') {
          if (++statuses === 6) timer = setTimeout(() => { cancelledAt = Date.now(); abort.abort() }, 50)
          throw new Error('controlled observation outage during retry')
        }
        return control(...args)
      }
      const error = await worker.call('method-development.run_method', {
        name: 'partial-accounting', slots: 1, parameters: [{ n: 1, pause: true }], seconds: 20,
      }, undefined, abort.signal).then(() => undefined, (error: unknown) => error)
      expect(cancelledAt).toBeGreaterThan(0)
      expect(Date.now() - cancelledAt).toBeLessThan(1000)
      expect(error).toBeInstanceOf(WorkerError)
      expect(error.data.class).toBe('unresolved')
      worker.control = control
      const pending = await worker.current()
      expect(pending.operation).toBe(error.operation.operation)
      expect(pending.state).toBe('running')
      expect(child.exitCode).toBeNull()
      await worker.stop(pending.operation)
      expect((await worker.observe(pending.operation, 5000)).state).toBe('completed')
    } finally {
      clearTimeout(timer)
      worker.control = control
      const current = await worker.current()
      if (isOperation(current) && current.state === 'running') await worker.stop(current.operation)
      await cleanup(ctx, child, root)
    }
  }, 25_000)

  it('keeps one observation deadline through outages and reads completion without healthy status', async () => {
    const { root, child, ctx } = await setup()
    const worker = ctx.autotqftWorker as any
    const control = worker.control.bind(worker)
    try {
      const pending = await worker.call('finite-symmetry.propose', { slots: 1 }, 1)
        .catch((error: WorkerError) => error.operation)
      expect(isOperation(pending)).toBe(true)
      let statuses = 0
      worker.control = async (...args: Parameters<typeof control>) => {
        if (args[0].action === 'status') { statuses++; throw new Error('controlled observation outage') }
        return control(...args)
      }
      const began = Date.now()
      expect((await worker.observe(pending.operation, 500)).state).toBe('unavailable')
      expect(Date.now() - began).toBeGreaterThanOrEqual(450)
      expect(Date.now() - began).toBeLessThan(1000)
      expect(statuses).toBeGreaterThan(1)
      const completed = await worker.observe(pending.operation, 5000)
      expect(completed.state).toBe('completed')
      expect(completed.reply.result.candidates).toHaveLength(1)
      expect(worker.workerExitState).not.toBe('crashed')
      worker.control = control
      expect((await worker.call('ledger', {})).candidates).toHaveLength(1)
    } finally {
      worker.control = control
      await cleanup(ctx, child, root)
    }
  }, 10_000)

  it.each(['role', 'interpreter', 'occupied'])('disposes refused startup without releasing the existing connection (%s)', async failure => {
    const { root, child, ctx } = await setup()
    const rejected = new Context()
    try {
      const original = readFileSync(join(root, 'worker/connection.json'))
      await rejected.plugin(Worker, {
        python: failure === 'interpreter' ? 'autotqft-missing-python-command' : python, checkout, runRoot: root,
        program: failure === 'role' ? 'method-development' : 'finite-symmetry', requestTimeoutMs: 1000,
      })
      await expect(rejected.autotqftWorker.ready).rejects.toThrow(failure === 'role' ? 'Worker role differs'
        : failure === 'interpreter' ? 'Configured Python command is unavailable' : 'Worker already has a connection')
      await rejected.fiber.dispose()
      expect(readFileSync(join(root, 'worker/connection.json'))).toEqual(original)
      expect(await ctx.autotqftWorker.call('ledger', {})).toHaveProperty('candidates')
    } finally {
      await rejected.fiber.dispose()
      await cleanup(ctx, child, root)
    }
  }, 10_000)

  it('releases its connection when an attach acknowledgement is lost after the effect', async () => {
    const { root, child, ctx } = await setup()
    const worker = ctx.autotqftWorker
    const receiver = new Context()
    const control = (Worker.prototype as any).control
    let spy: ReturnType<typeof vi.spyOn> | undefined
    try {
      const pending = await worker.call('finite-symmetry.propose', { slots: 1 }, 1)
        .catch((error: WorkerError) => error.operation) as Operation
      expect(isOperation(pending)).toBe(true)
      await worker.shutdown()
      spy = vi.spyOn(Worker.prototype as any, 'control').mockImplementation(async function (this: Worker, ...args: any[]) {
        const result = await control.apply(this, args)
        if (args[0].action === 'attach') throw new Error('controlled lost attach acknowledgement')
        return result
      })
      await receiver.plugin(Worker, { python, checkout, runRoot: root, program: 'finite-symmetry', requestTimeoutMs: 1000 })
      await expect(receiver.autotqftWorker.ready).rejects.toThrow('controlled lost attach acknowledgement')
      spy.mockRestore()
      await receiver.fiber.dispose()
      expect(JSON.parse(readFileSync(join(root, 'worker/connection.json'), 'utf8')).released).toBe(true)
      const completed = await worker.observe(pending.operation, 5000)
      expect(completed.state).toBe('completed')
      expect(completed.reply?.result).toHaveProperty('candidates')
    } finally {
      spy?.mockRestore()
      await receiver.fiber.dispose()
      await cleanup(ctx, child, root)
    }
  }, 15_000)

  it.each(['before', 'after'])('retains release responsibility when detach delivery fails %s its effect', async failure => {
    const { root, child, ctx } = await setup()
    const worker = ctx.autotqftWorker as any
    const control = worker.control.bind(worker)
    let detaches = 0
    try {
      worker.control = async (...args: Parameters<typeof control>) => {
        if (args[0].action === 'detach' && ++detaches === 1) {
          if (failure === 'after') await control(...args)
          throw new Error('controlled transient detach delivery failure')
        }
        return control(...args)
      }
      await ctx.fiber.dispose()
      expect(JSON.parse(readFileSync(join(root, 'worker/connection.json'), 'utf8')).released).toBe(true)
      // Disposal, explicit release and terminal joining share one release owner.
      await Promise.all([worker.shutdown(), worker.drain(true)])
      expect(detaches).toBe(2)
      expect(JSON.parse(readFileSync(join(root, 'worker/owner.json'), 'utf8')).state).toBe('closed')
    } finally {
      worker.control = control
      await control({ action: 'detach', pid: process.pid })
      await cleanup(ctx, child, root)
    }
  }, 15_000)

  it('does not release a successor when retrying a lost detach acknowledgement', async () => {
    const { root, child, ctx } = await setup()
    const worker = ctx.autotqftWorker as any
    const control = worker.control.bind(worker)
    let receiver: Context | undefined
    let detaches = 0
    try {
      worker.control = async (...args: Parameters<typeof control>) => {
        const reply = await control(...args)
        if (args[0].action === 'detach' && ++detaches === 1) {
          receiver = await context(root)
          throw new Error('controlled detach acknowledgement loss after a successor attached')
        }
        return reply
      }
      await worker.shutdown()
      expect(detaches).toBe(2)
      const original = readFileSync(join(root, 'worker/connection.json'))
      expect(JSON.parse(original.toString()).released).toBe(false)
      await ctx.fiber.dispose()
      expect(readFileSync(join(root, 'worker/connection.json'))).toEqual(original)
      expect(receiver!.autotqftWorker.hello.selected_program).toBe('finite-symmetry')
    } finally {
      worker.control = control
      await receiver?.fiber.dispose()
      await cleanup(ctx, child, root)
    }
  }, 10_000)

  it.each(['before readiness', 'after readiness timeout'])('retains startup ownership when disposed %s', async timing => {
    const root = mkdtempSync(join(tmpdir(), 'autotqft-late-start-'))
    const runRoot = join(root, 'run')
    const command = join(root, 'slow-python')
    const name = 'autotqft-worker-' + createHash('sha256').update(runRoot).digest('hex').slice(0, 16)
    const executable = execFileSync(python, ['-B', '-c', 'import sys; print(sys.executable)'], { encoding: 'utf8' }).trim()
    writeFileSync(command, `#!${executable}
import os, sys, time
if 'autotqft.dshworker' in sys.argv:
    time.sleep(${timing === 'before readiness' ? 0.5 : 32})
os.execv(sys.executable, [sys.executable, *sys.argv[1:]])
`, { mode: 0o755 })
    const ctx = new Context()
    let worker: any
    let receiver: Context | undefined
    try {
      await ctx.plugin(Worker, { python: command, checkout, runRoot, program: 'finite-symmetry', requestTimeoutMs: 1000 })
      worker = ctx.autotqftWorker
      if (timing === 'after readiness timeout') await expect(worker.ready).rejects.toThrow('Worker startup unavailable')
      let released = false
      const disposing = ctx.fiber.dispose().then(() => { released = true })
      await sleep(100)
      expect(released).toBe(false)
      await disposing
      if (timing === 'before readiness') await worker.ready
      expect(JSON.parse(readFileSync(join(runRoot, 'worker/connection.json'), 'utf8')).released).toBe(true)
      await waitFor(() => JSON.parse(readFileSync(join(runRoot, 'worker/owner.json'), 'utf8')).state === 'closed')
      receiver = await context(runRoot)
      expect(receiver.autotqftWorker.hello.selected_program).toBe('finite-symmetry')
    } finally {
      await receiver?.fiber.dispose()
      // Even a failing regression releases only this fixture's own connection.
      if (worker !== undefined) {
        await waitFor(() => existsSync(join(runRoot, 'worker/owner.json'))).catch(() => undefined)
        if (existsSync(join(runRoot, 'worker/owner.json'))) await worker.control({ action: 'detach', pid: process.pid })
      }
      await ctx.fiber.dispose()
      try { execFileSync('tmux', ['kill-session', '-t', name], { stdio: 'ignore' }) } catch { /* already exited */ }
      rmSync(root, { recursive: true, force: true })
    }
  }, 45_000)

  it.each(['drain', 'reconnect'])('survives completion racing an active-file check (%s)', async boundary => {
    const { root, child, ctx } = await setup()
    let receiver: Context | undefined
    const originalExists = fs.existsSync
    try {
      const pending = value(await invoke(ctx, 'racing-proposal', 'autotqft_finite_symmetry_propose', { slots: 1 })) as Operation
      const spy = vi.spyOn(fs, 'existsSync').mockImplementation(path => {
        const present = originalExists(path)
        if (String(path) === join(root, 'worker/active.json') && present)
          Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 1500)
        return present
      })
      syncBuiltinESMExports()
      try {
        if (boundary === 'reconnect') {
          await ctx.autotqftWorker.shutdown()
          receiver = await context(root)
        }
        const selected = receiver ?? ctx
        await selected.autotqftWorker.drain()
        expect((await selected.autotqftWorker.observe(pending.operation)).reply).toHaveProperty('result.candidates')
        expect(selected.autotqftPolicy.budget.proposal_slots_used).toBe(1)
      } finally { spy.mockRestore(); syncBuiltinESMExports() }
    } finally { await cleanup(receiver ?? ctx, child, root) }
  }, 15_000)

  it('keeps inherited environment values out of tmux commands and launch errors', async () => {
    const root = mkdtempSync(join(tmpdir(), 'autotqft-private-launch-'))
    const name = 'autotqft-worker-' + createHash('sha256').update(root).digest('hex').slice(0, 16)
    const previous = process.env.HTTPS_PROXY
    const sentinel = 'synthetic-proxy-password-not-a-real-credential'
    let ctx: Context | undefined
    let rejected: Context | undefined
    try {
      process.env.HTTPS_PROXY = `http://test:${sentinel}@127.0.0.1:9`
      ctx = await context(root)
      const command = execFileSync('tmux', ['display-message', '-p', '-t', name, '#{pane_start_command}'], { encoding: 'utf8' })
      expect(command).not.toContain(sentinel)
      expect(command).not.toContain('HTTPS_PROXY=')
      await ctx.autotqftWorker.drain(true)
      await ctx.fiber.dispose()
      // A controlled tmux name collision exercises execFile's error text.
      await waitFor(() => {
        try { execFileSync('tmux', ['has-session', '-t', name], { stdio: 'ignore' }); return false }
        catch { return true }
      })
      rmSync(join(root, 'worker'), { recursive: true, force: true })
      execFileSync('tmux', ['new-session', '-d', '-s', name, 'sleep', '30'])
      rejected = new Context()
      await rejected.plugin(Worker, { python, checkout, runRoot: root, program: 'finite-symmetry', requestTimeoutMs: 1000 })
      await expect(rejected.autotqftWorker.ready).rejects.toThrow('duplicate session')
      await expect(rejected.autotqftWorker.ready).rejects.not.toThrow(sentinel)
    } finally {
      if (previous === undefined) delete process.env.HTTPS_PROXY
      else process.env.HTTPS_PROXY = previous
      await rejected?.fiber.dispose()
      await ctx?.fiber.dispose()
      try { execFileSync('tmux', ['kill-session', '-t', name], { stdio: 'ignore' }) } catch { /* already exited */ }
      rmSync(root, { recursive: true, force: true })
    }
  }, 20_000)

  it.each(['PATH', 'PATH-default', 'relative', 'absolute'])('uses one configured interpreter throughout actual startup and control (%s)', async form => {
    const root = mkdtempSync(join(tmpdir(), 'autotqft-interpreter-'))
    const command = join(root, form === 'PATH-default' ? 'python' : 'selected python')
    const runRoot = join(root, 'run')
    const calls = join(root, 'interpreter-calls.jsonl')
    const name = 'autotqft-worker-' + createHash('sha256').update(runRoot).digest('hex').slice(0, 16)
    const previousPath = process.env.PATH
    const previousThreads = process.env.AUTOTQFT_EXECUTION_THREADS
    const ctx = new Context()
    const originalKill = process.kill.bind(process)
    let unavailable = 0
    const observation = form === 'PATH' ? vi.spyOn(process, 'kill').mockImplementation((pid, signal) => {
      if (signal === 0) { unavailable++; throw Object.assign(new Error('Controlled unavailable startup observation'), { code: 'EPERM' }) }
      return originalKill(pid, signal)
    }) : undefined
    const executable = execFileSync(python, ['-B', '-c', 'import sys; print(sys.executable)'], { encoding: 'utf8' }).trim()
    writeFileSync(command, `#!${executable}
import json, os, sys
phase = 'bootstrap' if '-c' in sys.argv else 'worker' if 'autotqft.dshworker' in sys.argv else 'control'
with open(${JSON.stringify(calls)}, 'a') as log:
    log.write(json.dumps(dict(phase=phase, cwd=os.getcwd(), threads=os.environ.get('OMP_NUM_THREADS'))) + '\\n')
os.execv(sys.executable, [sys.executable, *sys.argv[1:]])
`, { mode: 0o755 })
    try {
      process.env.PATH = dirname(command) + ':' + (previousPath ?? '/usr/bin:/bin')
      process.env.AUTOTQFT_EXECUTION_THREADS = '2'
      const selected = form.startsWith('PATH') ? basename(command) : form === 'relative' ? relative(checkout, command) : command
      await ctx.plugin(Worker, { python: selected, checkout, runRoot, program: 'finite-symmetry', requestTimeoutMs: 1000 })
      await ctx.autotqftWorker.ready
      observation?.mockRestore()
      if (form === 'PATH') expect(unavailable).toBeGreaterThan(0)
      // Later PATH changes must not switch the command used for control calls.
      if (previousPath === undefined) delete process.env.PATH
      else process.env.PATH = previousPath
      expect(await ctx.autotqftWorker.call('ledger', {})).toHaveProperty('candidates')
      await ctx.autotqftWorker.drain(true)
      const seen = readFileSync(calls, 'utf8').trim().split('\n').map(line => JSON.parse(line))
      expect(seen.map(row => row.phase)).toEqual(expect.arrayContaining(['bootstrap', 'worker', 'control']))
      expect(seen.every(row => row.cwd === checkout)).toBe(true)
      expect(seen.find(row => row.phase === 'worker').threads).toBe('2')
      expect(JSON.parse(readFileSync(join(runRoot, 'worker/owner.json'), 'utf8')).state).toBe('closed')
    } finally {
      observation?.mockRestore()
      if (previousPath === undefined) delete process.env.PATH
      else process.env.PATH = previousPath
      if (previousThreads === undefined) delete process.env.AUTOTQFT_EXECUTION_THREADS
      else process.env.AUTOTQFT_EXECUTION_THREADS = previousThreads
      await ctx.fiber.dispose()
      try { execFileSync('tmux', ['kill-session', '-t', name], { stdio: 'ignore' }) } catch { /* already exited */ }
      rmSync(root, { recursive: true, force: true })
    }
  }, 40_000)

  it.each(['missing-command', 'module-load'])('reports actual startup failure before the observation timeout (%s)', async failure => {
    const root = mkdtempSync(join(tmpdir(), 'autotqft-startup-failure-'))
    const name = 'autotqft-worker-' + createHash('sha256').update(root).digest('hex').slice(0, 16)
    const ctx = new Context()
    try {
      const began = Date.now()
      await ctx.plugin(Worker, { python: failure === 'missing-command' ? 'autotqft-missing-python-command' : python,
        checkout: failure === 'module-load' ? root : checkout, runRoot: root,
        program: 'finite-symmetry', requestTimeoutMs: 1000 })
      await expect(ctx.autotqftWorker.ready).rejects.toThrow(failure === 'missing-command'
        ? 'Configured Python command is unavailable' : 'Worker exited before startup completed')
      expect(Date.now() - began).toBeLessThan(10_000)
      expect(existsSync(join(root, 'worker/owner.json'))).toBe(false)
      if (failure === 'module-load') expect(readFileSync(join(root, 'worker.log'), 'utf8')).toContain('autotqft.dshworker')
    } finally {
      await ctx.fiber.dispose()
      try { execFileSync('tmux', ['kill-session', '-t', name], { stdio: 'ignore' }) } catch { /* already exited */ }
      rmSync(root, { recursive: true, force: true })
    }
  }, 40_000)
})
