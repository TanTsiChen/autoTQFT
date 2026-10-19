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
  return { ...actual, writeFileSync: vi.fn(actual.writeFileSync), fsyncSync: vi.fn(actual.fsyncSync), rmSync: vi.fn(actual.rmSync) }
})
afterEach(() => { vi.clearAllMocks(); vi.restoreAllMocks(); vi.unstubAllEnvs() })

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

it.each(['delivered.json', 'pending.json', 'access-failure.json', 'native-session.json', 'turn.json'])(
  'keeps the committed %s when staging cleanup fails', name => {
    const root = fs.mkdtempSync(join(tmpdir(), 'research-cleanup-'))
    const target = join(root, name), exclusive = !['native-session.json', 'turn.json'].includes(name)
    const warning = vi.spyOn(console, 'warn').mockImplementation(() => {})
    try {
      if (!exclusive) writeRecord(target, '{"prior":true}\n')
      vi.mocked(fs.rmSync).mockImplementationOnce(() => {
        throw Object.assign(new Error('Injected cleanup failure'), { code: 'EIO' })
      })
      writeRecord(target, '{"committed":true}\n', exclusive)
      expect(JSON.parse(fs.readFileSync(target, 'utf8'))).toEqual({ committed: true })
      expect(warning).toHaveBeenCalledWith('Research record staging cleanup failed (%s).', 'EIO')
      if (exclusive) expect(() => writeRecord(target, '{}\n', true)).toThrow(/EEXIST/)
    } finally { fs.rmSync(root, { recursive: true, force: true }) }
  },
)

it.each([true, false])('preserves the write failure when cleanup also fails (exclusive=%s)', exclusive => {
  const root = fs.mkdtempSync(join(tmpdir(), 'research-cleanup-'))
  const target = join(root, 'record.json')
  vi.spyOn(console, 'warn').mockImplementation(() => {})
  try {
    if (!exclusive) writeRecord(target, '{"prior":true}\n')
    const failure = Object.assign(new Error('Injected write failure'), { code: 'ENOSPC' })
    vi.mocked(fs.writeFileSync).mockImplementationOnce(() => { throw failure })
    vi.mocked(fs.rmSync).mockImplementationOnce(() => {
      throw Object.assign(new Error('Injected cleanup failure'), { code: 'EIO' })
    })
    expect(() => writeRecord(target, '{}\n', exclusive)).toThrow(failure)
    if (exclusive) expect(fs.existsSync(target)).toBe(false)
    else expect(JSON.parse(fs.readFileSync(target, 'utf8'))).toEqual({ prior: true })
  } finally { fs.rmSync(root, { recursive: true, force: true }) }
})

it.each(['finish', 'pause'])('preserves the actual %s outcome across write and cleanup failures', async operation => {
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
    const finish = tools.get('research_' + operation)!
    const args = operation === 'finish' ? { report: 'report.md' }
      : { reason: 'Original research is waiting for review.', review_after_seconds: 30 }
    const target = join(host, operation === 'finish' ? 'delivered.json' : 'pending.json')
    const exec = { concludeTurn: vi.fn() }
    vi.mocked(fs.writeFileSync).mockImplementationOnce((file, data) => {
      actual.writeFileSync(file, String(data).slice(0, 9))
      throw Object.assign(new Error('Injected full disk'), { code: 'ENOSPC' })
    })
    await expect(finish.execute(args, exec)).rejects.toThrow('full disk')
    expect(fs.existsSync(target)).toBe(false)
    expect(exec.concludeTurn).not.toHaveBeenCalled()
    const warning = vi.spyOn(console, 'warn').mockImplementation(() => {})
    vi.mocked(fs.rmSync).mockImplementationOnce(() => {
      throw Object.assign(new Error('Injected cleanup failure'), { code: 'EIO' })
    })
    await finish.execute(args, exec)
    const receipt = JSON.parse(fs.readFileSync(target, 'utf8'))
    if (operation === 'finish') {
      expect(receipt.file).toBe(report)
      expect(receipt.bytes).toBe(original.length)
    } else {
      expect(receipt.reason).toBe(args.reason)
      expect(Number.isFinite(receipt.review_at)).toBe(true)
    }
    expect(warning).toHaveBeenCalledWith('Research record staging cleanup failed (%s).', 'EIO')
    expect(fs.readFileSync(report)).toEqual(original)
    expect(exec.concludeTurn).toHaveBeenCalledTimes(1)
    expect(fs.existsSync(join(root, 'unused-pool'))).toBe(false)
    await expect(finish.execute(args, exec)).rejects.toThrow('already returned')
    await expect(tools.get('research_read')!.execute({ path: 'report.md' }, exec)).rejects.toThrow('already returned')
  } finally { fs.rmSync(root, { recursive: true, force: true }) }
})

it.each(['local', 'remote'])('does not conclude the %s role with an invalid UTF-8 report', async backend => {
  const python = process.env.AUTOTQFT_PYTHON
  if (!python) throw new Error('Set the qualified Python for the original file owner.')
  const checkout = resolve(import.meta.dirname, '../../../../..')
  const root = fs.realpathSync(fs.mkdtempSync(join(tmpdir(), 'research-text-finish-')))
  const science = join(root, 'science'), host = join(root, 'host'), receive = join(root, 'receive')
  for (const path of [science, host, receive]) fs.mkdirSync(path)
  try {
    const invalid = Buffer.concat([Buffer.from([0xff, 0xfe]), Buffer.from('Final assessment.', 'utf16le')])
    fs.writeFileSync(join(science, 'report.md'), invalid)
    fs.writeFileSync(join(receive, 'report.md'), invalid)
    const owner = join(root, 'owner.json'), config = join(root, 'grants.json')
    const grants = { workspace: science, read_paths: [], runtime_paths: [], python, pool: join(root, 'unused-pool') }
    fs.writeFileSync(owner, JSON.stringify(grants))
    fs.writeFileSync(config, JSON.stringify(backend === 'local' ? grants : {
      workspace: receive, read_paths: [], runtime_paths: [], python,
      remote: { workspace: science, read_paths: [], command: [python, '-B',
        join(checkout, 'integrations/dsh/research_files.py'), owner] },
    }))
    vi.stubEnv('AUTOTQFT_CHECKOUT', checkout)
    vi.stubEnv('AUTOTQFT_FILE_CONFIG', config)
    vi.stubEnv('AUTOTQFT_RUN_ROOT', host)
    const tools = new Map<string, { execute: (args: unknown, exec: unknown) => Promise<unknown> }>()
    const ctx = { effect: vi.fn(), on: vi.fn(), systemPrompt: { section: vi.fn() },
      tools: { register: (tool: { name: string; execute: (args: unknown, exec: unknown) => Promise<unknown> }) => tools.set(tool.name, tool) } }
    apply(ctx as unknown as Context)
    const finish = tools.get('research_finish')!, exec = { concludeTurn: vi.fn() }
    await expect(finish.execute({ report: 'report.md' }, exec)).rejects.toThrow('utf-8')
    expect(fs.readdirSync(host)).toEqual([])
    expect(exec.concludeTurn).not.toHaveBeenCalled()

    // Correct the research output with a new file, not an overwrite or a new role.
    const valid = 'Scoped assessment αβ; no scientific acceptance claim.\r\n'
    fs.writeFileSync(join(science, 'corrected.md'), valid)
    fs.writeFileSync(join(receive, 'corrected.md'), valid)
    await finish.execute({ report: 'corrected.md' }, exec)
    const receipt = JSON.parse(fs.readFileSync(join(host, 'delivered.json'), 'utf8'))
    expect(fs.readFileSync(receipt.file, 'utf8')).toBe(valid)
    expect(exec.concludeTurn).toHaveBeenCalledTimes(1)
    expect(fs.readFileSync(join(science, 'report.md'))).toEqual(invalid)
    expect(fs.readFileSync(join(receive, 'report.md'))).toEqual(invalid)
    expect(fs.existsSync(join(root, 'unused-pool'))).toBe(false)
  } finally { fs.rmSync(root, { recursive: true, force: true }) }
})
