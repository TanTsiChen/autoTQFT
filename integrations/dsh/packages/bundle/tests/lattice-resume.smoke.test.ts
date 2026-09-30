/** A failed real DSH invocation resumes its native session and original tool state. */
import { spawnSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { expect, it } from 'vitest'

const HERE = dirname(fileURLToPath(import.meta.url))
const ROOT = resolve(HERE, '../../..')
const LAUNCH = join(ROOT, 'packages/bundle/lib/launch.js')
const hash = (raw: Buffer) => ({ sha256: createHash('sha256').update(raw).digest('hex'), byte_count: raw.length })

it('continues the original session after transport failure without repeating its completed calculation', () => {
  const root = mkdtempSync(join(tmpdir(), 'autotqft-lattice-resume-'))
  const task = join(root, 'task'), original = join(root, 'original'), resumed = join(root, 'resumed')
  mkdirSync(task)
  const files: Array<[string, string, Buffer]> = [
    ['category.json', 'category', Buffer.from('{"fixture":"transport only"}')],
    ['brief.md', 'brief', Buffer.from('Exercise operational recovery only.')],
  ]
  for (const [name, , raw] of files) writeFileSync(join(task, name), raw)
  writeFileSync(join(task, 'inputs.json'), JSON.stringify({ role: 'lattice_proposer',
    files: files.map(([name, kind, raw]) => ({ name, kind, ...hash(raw) })) }))
  const args = [LAUNCH, '--program', 'lattice-proposal', '--lattice-task', task,
    '--route', 'autotqft-mock', '--model', 'mock', '--effort', '', '--no-tmux-check',
    '--dsh-patch', join(HERE, 'fixtures/mock-lattice-resume.patch.yml')]
  const invoke = (run: string, extra: string[], continued: boolean) => spawnSync(process.execPath,
    [...args, '--run-root', run, ...extra, ...continued ? [] : ['Exercise operational recovery only.']], { env: { ...process.env, AUTOTQFT_MOCK_RESUME: continued ? '1' : '0' },
      encoding: 'utf8', timeout: 110_000 })
  try {
    const first = invoke(original, [], false)
    expect(first.status, first.stderr.slice(-5000)).toBe(1)
    expect(existsSync(join(original, 'autotqft-dsh-run.json')), existsSync(join(original, 'worker.log'))
      ? readFileSync(join(original, 'worker.log'), 'utf8') : first.stderr.slice(-7000)).toBe(true)
    const raw = readFileSync(join(original, 'autotqft-dsh-run.json'))
    const prior = JSON.parse(raw.toString()).body
    expect(prior.terminal.state).toBe('failed')
    expect(existsSync(join(original, 'dsh-home'))).toBe(false)
    const transcript = readFileSync(join(original, 'session/session.jsonl'))
    const worker = readFileSync(join(original, 'worker/ledger.json'))
    const result = invoke(resumed, ['--resume-run', original], true)
    expect(result.status, result.stderr.slice(-8000)).toBe(0)
    const body = JSON.parse(readFileSync(join(resumed, 'autotqft-dsh-run.json'), 'utf8')).body
    expect(body.terminal.state).toBe('completed')
    expect(body.session.session_id).toBe(prior.session.session_id)
    expect(body.session.event_count).toBe(readFileSync(join(resumed, 'session/session.jsonl'), 'utf8').trim().split('\n').length)
    expect(readFileSync(join(resumed, 'session/session.jsonl')).subarray(0, transcript.length)).toEqual(transcript)
    const ledger = JSON.parse(readFileSync(join(resumed, 'worker/ledger.json'), 'utf8')).lattice_proposal
    expect(ledger.research.map((r: { resource: string }) => r.resource)).toEqual([
      'research/0001/record.json', 'research/0002/record.json', 'research/0003/record.json'])
    const records = ledger.research.map((r: { resource: string }) =>
      JSON.parse(readFileSync(join(resumed, 'lattice', r.resource), 'utf8')))
    expect(records.filter((r: { operation: string }) => r.operation === 'proposal_calculation')).toHaveLength(1)
    expect(records.at(-1).decision).toBe('complete_episode')
    expect(readFileSync(join(original, 'autotqft-dsh-run.json'))).toEqual(raw)
    expect(readFileSync(join(original, 'worker/ledger.json'))).toEqual(worker)
    expect(readFileSync(join(original, 'session/session.jsonl'))).toEqual(transcript)
    const reopened = spawnSync(process.env.AUTOTQFT_PYTHON ?? 'python', ['-B', '-c',
      'from autotqft.realization.study_handoff import reopen_lattice_run; import sys; assert len(reopen_lattice_run(sys.argv[1])["research"]) == 3', resumed],
    { env: { ...process.env, PYTHONPATH: resolve(ROOT, '../../prototype') }, encoding: 'utf8' })
    expect(reopened.status, reopened.stderr).toBe(0)
    const corrupted = join(root, 'corrupted')
    writeFileSync(join(original, 'session/session.jsonl'), Buffer.concat([transcript, Buffer.from('\n')]))
    const refused = invoke(corrupted, ['--resume-run', original], true)
    expect(refused.status).not.toBe(0)
    expect(refused.stderr).toContain('intact interrupted run')
  } finally {
    rmSync(root, { recursive: true, force: true })
  }
}, 240_000)
