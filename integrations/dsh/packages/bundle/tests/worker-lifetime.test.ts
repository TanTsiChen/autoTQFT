import { spawn, type ChildProcess } from 'node:child_process'
import { existsSync, mkdtempSync, readFileSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { setTimeout as sleep } from 'node:timers/promises'
import { Context } from '@deepseek-ai/cordis'
import SystemPrompt from '@deepseek-ai/dsh-system-prompt'
import ToolRuntime from '@deepseek-ai/dsh-tools'
import { brandString } from '@deepseek-ai/dsh-brand'
import { describe, expect, it } from 'vitest'
import Worker, { isOperation, type Operation } from '../src/worker.js'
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

async function context(root: string): Promise<Context> {
  const ctx = new Context()
  await ctx.plugin(Worker, { python, checkout, runRoot: root, program: 'finite-symmetry', requestTimeoutMs: 1000 })
  await ctx.autotqftWorker.ready
  await ctx.plugin(SystemPrompt)
  await ctx.plugin(ToolRuntime, {})
  await ctx.plugin(tools)
  await ctx.plugin(policy, { mode: 'deny', slots: 3, maxValidationRequests: 2, allocation: '' })
  return ctx
}

async function setup(): Promise<{ root: string; child: ChildProcess; ctx: Context }> {
  const root = mkdtempSync(join(tmpdir(), 'autotqft-lifetime-'))
  const child = spawn(python, ['-B', '-c', script], {
    cwd: checkout, detached: true, env: { ...process.env, PYTHONPATH: join(checkout, 'prototype'),
      AUTOTQFT_RUN_ROOT: root, AUTOTQFT_PROGRAM: 'finite-symmetry' }, stdio: ['ignore', 'ignore', 'pipe'],
  })
  child.stderr?.resume()
  await waitFor(() => existsSync(join(root, 'worker/owner.json')))
  return { root, child, ctx: await context(root) }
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

describe('shared Worker lifetime at the actual DSH tool adapter', () => {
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
      receiver = await context(root)
      const result = await invoke(receiver, 'later', 'autotqft_operation', { operation: pending.operation, action: 'wait' })
      expect(value(result).candidates).toHaveLength(1)
      expect(receiver.autotqftPolicy.budget.proposal_slots_used).toBe(1)
      await invoke(receiver, 'again', 'autotqft_operation', { operation: pending.operation, action: 'status' })
      expect(receiver.autotqftPolicy.budget.proposal_slots_used).toBe(1)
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
    } finally { await cleanup(ctx, child, root) }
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

  it('recovers admission when the reply to submission is lost', async () => {
    const { root, child, ctx } = await setup()
    try {
      const worker = ctx.autotqftWorker as any
      const control = worker.control.bind(worker)
      worker.control = async (request: Record<string, unknown>) => {
        const reply = await control(request)
        if (request.action === 'submit') { worker.control = control; throw new Error('controlled reply loss') }
        return reply
      }
      const pending = await worker.invoke('finite-symmetry.propose', { slots: 1 })
      expect(isOperation(pending)).toBe(true)
      const completed = await worker.observe(pending.operation, 5000)
      expect(completed.reply.result.candidates).toHaveLength(1)
      const ledger = await worker.call('ledger', {})
      expect(ledger.candidates).toHaveLength(1)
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
})
