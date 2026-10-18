import { afterEach, expect, it, vi } from 'vitest'
import * as fs from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import type { Context } from '@deepseek-ai/cordis'
import { writeRecord } from '../src/research-records.js'
import { fileResume } from '../src/launch.js'
import { apply } from '../src/research-files.js'

vi.mock('node:fs', async importOriginal => {
  const actual = await importOriginal<typeof import('node:fs')>()
  return { ...actual, writeFileSync: vi.fn(actual.writeFileSync), fsyncSync: vi.fn(actual.fsyncSync) }
})
afterEach(() => { vi.clearAllMocks(); vi.unstubAllEnvs() })

it.each(['delivered.json', 'pending.json', 'access-failure.json'])('never publishes partial %s', async name => {
  const actual = await vi.importActual<typeof import('node:fs')>('node:fs')
  const root = fs.mkdtempSync(join(tmpdir(), 'research-record-'))
  const target = join(root, name)
  try {
    vi.mocked(fs.writeFileSync).mockImplementationOnce((file, data) => {
      actual.writeFileSync(file, String(data).slice(0, 9))
      throw Object.assign(new Error('Injected full disk'), { code: 'ENOSPC' })
    })
    expect(() => writeRecord(target, '{"original":true}\n', true)).toThrow('full disk')
    expect(fs.existsSync(target)).toBe(false)
    expect(fs.readdirSync(root)).toEqual([])
    writeRecord(target, '{"original":true}\n', true)
    expect(JSON.parse(fs.readFileSync(target, 'utf8'))).toEqual({ original: true })
    expect(() => writeRecord(target, '{"changed":true}\n', true)).toThrow()
    expect(JSON.parse(fs.readFileSync(target, 'utf8'))).toEqual({ original: true })
    expect(fs.readdirSync(root)).toEqual([name])
  } finally { fs.rmSync(root, { recursive: true, force: true }) }
})

it.each(['native-session.json', 'turn.json'])('retains the prior %s when updating it fails', async name => {
  const actual = await vi.importActual<typeof import('node:fs')>('node:fs')
  const root = fs.realpathSync(fs.mkdtempSync(join(tmpdir(), 'research-context-')))
  const home = join(root, 'home'); fs.mkdirSync(home)
  const target = join(root, name)
  try {
    const session = { session_id: 'original-session', start_seq: 3 }
    const turn = { kind: 'error', code: 'PI_AI_ERROR' }
    fs.writeFileSync(join(root, 'launch.json'), JSON.stringify({ program: 'research-files', mode: 'run', dsh_home: home }))
    fs.writeFileSync(join(root, 'file-grants.json'), '{"workspace":"/original"}')
    writeRecord(join(root, 'native-session.json'), JSON.stringify(session), true)
    writeRecord(join(root, 'turn.json'), JSON.stringify(turn))
    const prior = fs.readFileSync(target)
    vi.mocked(fs.writeFileSync).mockImplementationOnce((file, data) => {
      actual.writeFileSync(file, String(data).slice(0, 9))
      throw Object.assign(new Error('Injected full disk'), { code: 'ENOSPC' })
    })
    expect(() => writeRecord(target, '{"updated":true}\n')).toThrow('full disk')
    expect(fs.readFileSync(target)).toEqual(prior)
    expect(fileResume(root)).toEqual({ home, grants: { workspace: '/original' } })
    vi.mocked(fs.fsyncSync).mockImplementationOnce(() => { throw new Error('Injected flush failure') })
    expect(() => writeRecord(target, '{"updated":true}\n')).toThrow('flush failure')
    expect(fs.readFileSync(target)).toEqual(prior)
    writeRecord(target, '{"updated":true}\n')
    expect(JSON.parse(fs.readFileSync(target, 'utf8'))).toEqual({ updated: true })
    expect(fs.readdirSync(root).filter(p => p.startsWith('.'))).toEqual([])
  } finally { fs.rmSync(root, { recursive: true, force: true }) }
})

it('allows the actual finish tool to retry failed local publication without a new command', async () => {
  const actual = await vi.importActual<typeof import('node:fs')>('node:fs')
  const python = process.env.AUTOTQFT_PYTHON
  if (!python) throw new Error('Set the qualified Python for the original file owner.')
  const root = fs.realpathSync(fs.mkdtempSync(join(tmpdir(), 'research-finish-')))
  const science = join(root, 'science'), host = join(root, 'host')
  fs.mkdirSync(science); fs.mkdirSync(host)
  try {
    const report = join(science, 'report.md'), config = join(root, 'grants.json')
    fs.writeFileSync(report, 'Original scoped report; transport control only.\n')
    const original = fs.readFileSync(report)
    fs.writeFileSync(config, JSON.stringify({ workspace: science, read_paths: [], runtime_paths: [],
      python, pool: join(root, 'unused-pool'), environment: {} }))
    vi.stubEnv('AUTOTQFT_CHECKOUT', resolve(import.meta.dirname, '../../../../..'))
    vi.stubEnv('AUTOTQFT_FILE_CONFIG', config)
    vi.stubEnv('AUTOTQFT_RUN_ROOT', host)
    const tools = new Map<string, { execute: (args: unknown, exec: unknown) => Promise<unknown> }>()
    const ctx = { effect: vi.fn(), on: vi.fn(), systemPrompt: { section: vi.fn() },
      tools: { register: (tool: { name: string; execute: (args: unknown, exec: unknown) => Promise<unknown> }) => tools.set(tool.name, tool) } }
    apply(ctx as unknown as Context)
    const finish = tools.get('research_finish')!
    const exec = { concludeTurn: vi.fn() }
    vi.mocked(fs.writeFileSync).mockImplementationOnce((file, data) => {
      actual.writeFileSync(file, String(data).slice(0, 9))
      throw Object.assign(new Error('Injected full disk'), { code: 'ENOSPC' })
    })
    await expect(finish.execute({ report: 'report.md' }, exec)).rejects.toThrow('full disk')
    expect(fs.existsSync(join(host, 'delivered.json'))).toBe(false)
    expect(exec.concludeTurn).not.toHaveBeenCalled()
    await finish.execute({ report: 'report.md' }, exec)
    const receipt = JSON.parse(fs.readFileSync(join(host, 'delivered.json'), 'utf8'))
    expect(receipt.file).toBe(report)
    expect(receipt.bytes).toBe(original.length)
    expect(fs.readFileSync(report)).toEqual(original)
    expect(exec.concludeTurn).toHaveBeenCalledTimes(1)
    expect(fs.existsSync(join(root, 'unused-pool'))).toBe(false)
    await expect(finish.execute({ report: 'report.md' }, exec)).rejects.toThrow('already returned')
  } finally { fs.rmSync(root, { recursive: true, force: true }) }
})
