/** Keyless operator-role control: the real worker's advertised verbs compile through the actual dsh parameter projection. */
import { spawn } from 'node:child_process'
import { mkdtempSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { expect, it } from 'vitest'
import { checkParameterSchemas } from '../src/tools.js'
import type { WorkerHello } from '../src/protocol.js'

const HERE = dirname(fileURLToPath(import.meta.url))
const ROOT = resolve(HERE, '../../..')
const python = process.env.AUTOTQFT_PYTHON ?? 'python'

function hello(program: string, env: Record<string, string>): Promise<WorkerHello> {
  return new Promise((resolveHello, reject) => {
    const child = spawn(python, ['-B', '-m', 'autotqft.dshworker', '--run-root', env.AUTOTQFT_RUN_ROOT], {
      env: { ...process.env, PYTHONPATH: resolve(ROOT, '../../prototype'), AUTOTQFT_PROGRAM: program, ...env },
      stdio: ['pipe', 'pipe', 'pipe'],
    })
    let out = ''
    let err = ''
    child.stdout.on('data', (chunk: Buffer) => {
      out += chunk.toString('utf8')
      const line = out.split('\n').find(l => l.startsWith('{"id": 1') || l.startsWith('{"error"') || l.includes('"id": 1'))
      if (line !== undefined) {
        child.stdin.write(JSON.stringify({ jsonrpc: '2.0', id: 2, method: 'shutdown', params: {} }) + '\n')
        const frame = JSON.parse(line) as { result?: string; error?: { message: string } }
        if (frame.result === undefined) reject(new Error(frame.error?.message ?? 'no hello'))
        else resolveHello(JSON.parse(frame.result) as WorkerHello)
      }
    })
    child.stderr.on('data', (chunk: Buffer) => { err += chunk.toString('utf8') })
    child.on('exit', code => { if (out === '') reject(new Error(`worker exited ${String(code)}: ${err.slice(-2000)}`)) })
    child.stdin.write(JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'hello', params: {} }) + '\n')
  })
}

it('advertises operator verbs whose parameters compile through the dsh tool projection', async () => {
  const root = mkdtempSync(join(tmpdir(), 'autotqft-operator-role-'))
  try {
    const facts = await hello('operator', { AUTOTQFT_RUN_ROOT: join(root, 'run'), AUTOTQFT_OPERATOR_ROOTS: join(root, 'roots') })
    expect(facts.programs.map(p => p.name)).toEqual(['operator'])
    const verbs = facts.programs[0]!.verbs
    expect(verbs.map(v => v.name)).toEqual(['describe', 'inventory', 'inspect', 'prepare', 'dispatch', 'status'])
    expect(verbs.find(v => v.name === 'dispatch')?.role).toBe('dispatch')
    // The boot-time failure mode this guards: an enum without a declared type is refused by defineTool.
    expect(() => checkParameterSchemas(facts.programs as never)).not.toThrow()
  } finally {
    rmSync(root, { recursive: true, force: true })
  }
}, 60_000)
