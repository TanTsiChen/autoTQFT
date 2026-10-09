import { readFileSync } from './material-fixture.js'
/** A failed real DSH invocation resumes its native session and original tool state. */
import { spawnSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { cpSync, existsSync, mkdirSync, mkdtempSync, readdirSync, renameSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join, resolve } from 'node:path'
import { setImmediate } from 'node:timers/promises'
import { fileURLToPath } from 'node:url'
import { beforeEach, expect, it } from 'vitest'

const HERE = dirname(fileURLToPath(import.meta.url))
const ROOT = resolve(HERE, '../../..')
const LAUNCH = join(ROOT, 'packages/bundle/lib/launch.js')
const hash = (raw: Buffer) => ({ sha256: createHash('sha256').update(raw).digest('hex'), byte_count: raw.length })

// Let Vitest process earlier task acknowledgements between synchronous CLI
// cases. Keep the recovery assertions and both process/test timeouts intact.
beforeEach(async () => { await setImmediate() })

it.each([false, true])('continues the original session and resource cursor without repeating work (lost acknowledgement: %s)', dropAcknowledgement => {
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
    [...args, '--run-root', run, ...extra, ...continued ? [] : ['Exercise operational recovery only.']], { env: { ...process.env,
      AUTOTQFT_MOCK_RESUME: continued ? '1' : '0', AUTOTQFT_MOCK_DROP_ACK: dropAcknowledgement ? '1' : '0' },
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
    expect(prior.session.worker_ledger_sha256).toBe(hash(worker).sha256)
    expect(transcript.toString().includes('Controlled loss of tool acknowledgement')).toBe(dropAcknowledgement)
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
    expect(records.at(-1).action).toBe('stop')
    expect(records.at(-1).stop_kind).toBe('complete_episode')
    expect(readFileSync(join(original, 'autotqft-dsh-run.json'))).toEqual(raw)
    expect(readFileSync(join(original, 'worker/ledger.json'))).toEqual(worker)
    expect(readFileSync(join(original, 'session/session.jsonl'))).toEqual(transcript)
    const stale = join(root, 'stale'), staleResumed = join(root, 'stale-resumed')
    cpSync(original, stale, { recursive: true })
    writeFileSync(join(stale, 'worker/ledger.json'), readFileSync(join(original, 'early-checkpoint.json')))
    const mixed = invoke(staleResumed, ['--resume-run', stale], true)
    expect(mixed.status).not.toBe(0)
    expect(readFileSync(join(staleResumed, 'worker.log'), 'utf8')).toContain('checkpoint differs from its retained invocation')
    expect(existsSync(join(staleResumed, 'lattice'))).toBe(false)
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

const python = process.env.AUTOTQFT_PYTHON ?? 'python'
const pdfAvailable = spawnSync(python, ['-B', '-c', 'import pymupdf'], { encoding: 'utf8' }).status === 0

it.skipIf(!pdfAvailable).each(['pixels', 'bytes'])('restores exact PDF image bytes through successive resumptions (%s limit)', limit => {
  const root = mkdtempSync(join(tmpdir(), 'autotqft-image-resume-'))
  const task = join(root, 'task'), original = join(root, 'original'), resumed = join(root, 'resumed')
  const prepare = spawnSync(python, ['-B', '-c',
    'from pathlib import Path\nimport sys\n' +
    'from autotqft.realization.lattice_research_test import diagram_pdf\n' +
    'from autotqft.realization.lattice_task import freeze_task\n' +
    'pdf=diagram_pdf()\n' +
    'if sys.argv[2] == "bytes":\n' +
    ' import numpy as np, pymupdf\n' +
    ' doc=pymupdf.open()\n' +
    ' for seed in (1,2):\n' +
    '  samples=np.random.default_rng(seed).integers(0,256,size=(768,768,3),dtype=np.uint8).tobytes()\n' +
    '  pix=pymupdf.Pixmap(pymupdf.csRGB,768,768,samples,False)\n' +
    '  page=doc.new_page(width=768,height=768); page.insert_image(page.rect,pixmap=pix)\n' +
    ' pdf=doc.tobytes(); doc.close()\n' +
    'freeze_task(Path(sys.argv[1]),role="lattice_proposer",files={"category.json":("category",b"{}"),"brief.md":("brief",b"Image recovery control."),"diagram.pdf":("reference",pdf)})\n', task, limit],
  { env: { ...process.env, PYTHONPATH: resolve(ROOT, '../../prototype') }, encoding: 'utf8' })
  const patch = join(root, 'image.patch.yml')
  writeFileSync(patch, readFileSync(join(HERE, 'fixtures/mock-image-resume.patch.yml'), 'utf8')
    .replace('./mock-image-resume.js', join(HERE, 'fixtures/mock-image-resume.js'))
    .replace('normalizedImageMaxPixels: 4096', limit === 'bytes' ? 'normalizedImageMaxBytes: 131072' : 'normalizedImageMaxPixels: 4096'))
  const args = [LAUNCH, '--program', 'lattice-proposal', '--lattice-task', task,
    '--route', 'autotqft-mock', '--model', 'mock', '--effort', '', '--input-modalities', 'text,image', '--no-tmux-check',
    '--dsh-patch', patch]
  const invoke = (run: string, stage: string, prior?: string) => spawnSync(process.execPath,
    [...args, '--run-root', run, ...prior === undefined ? ['Image recovery control.'] : ['--resume-run', prior]],
    { env: { ...process.env, AUTOTQFT_MOCK_IMAGE_RESUME: stage, AUTOTQFT_MOCK_IMAGE_LIMIT: limit }, encoding: 'utf8', timeout: 110_000 })
  const body = (run: string) => JSON.parse(readFileSync(join(run, 'autotqft-dsh-run.json'), 'utf8')).body
  const transcript = (run: string) => readFileSync(join(run, 'session/session.jsonl'))
  const imageBytes = (run: string) => Object.fromEntries(readdirSync(join(run, 'session/images')).sort()
    .map(name => [name, readFileSync(join(run, 'session/images', name))]))
  try {
    expect(prepare.status, prepare.stderr).toBe(0)
    const first = invoke(original, 'original')
    expect(first.status, first.stderr).toBe(1)
    const log = transcript(original), record = readFileSync(join(original, 'autotqft-dsh-run.json'))
    expect(log.toString()).toContain('Controlled interruption after native image reads')
    expect(existsSync(join(original, 'dsh-home'))).toBe(false)
    const images = imageBytes(original)
    expect(Object.keys(images)).toHaveLength(4) // Two original rasters and two normalized objects.
    writeFileSync(join(original, 'session/images/unregistered.png'), 'Partial, unreferenced material.')

    const second = invoke(resumed, 'interrupted', original)
    expect(second.status, second.stderr).toBe(1)
    expect(transcript(resumed).toString()).toContain('Controlled interruption after native image reads')
    expect(transcript(resumed).toString()).not.toContain('Attachment object is missing')
    expect(imageBytes(resumed)).toEqual(images)
    expect(body(resumed).session.session_id).toBe(body(original).session.session_id)
    expect(transcript(resumed).subarray(0, log.length)).toEqual(log)
    expect(readFileSync(join(original, 'autotqft-dsh-run.json'))).toEqual(record)
    expect(transcript(original)).toEqual(log)

    // Retiring the first invocation must not break recovery from its successor.
    renameSync(original, join(root, 'retired-original'))
    const finished = join(root, 'finished'), priorLog = transcript(resumed)
    const third = invoke(finished, 'completed', resumed)
    expect(third.status, third.stderr).toBe(0)
    expect(body(finished).terminal.state).toBe('completed')
    expect(body(finished).session.session_id).toBe(body(resumed).session.session_id)
    expect(transcript(finished).subarray(0, priorLog.length)).toEqual(priorLog)
    expect(imageBytes(finished)).toEqual(images)
    expect(transcript(finished).toString()).toContain('Original image context recovered twice.')
    expect(existsSync(join(finished, 'dsh-home'))).toBe(false)
    const pdfCalls = transcript(finished).toString().trim().split('\n').map(line => JSON.parse(line))
      .filter(event => event.type === 'tool/call' && JSON.parse(event.data.arguments).pdf_page !== undefined)
    expect(pdfCalls).toHaveLength(3)

    const events = priorLog.toString().trim().split('\n').map(line => JSON.parse(line))
    const values = events.filter(event => event.type === 'tool/result').flatMap(event => event.data.message.content)
      .flatMap(block => block.type === 'tool-result' ? block.content : [block]).filter(block => block.type === 'text')
      .flatMap(block => { try { return [JSON.parse(block.text)] } catch { return [] } })
    const page = values.find(value => value.attachment_image)
    for (const [kind, resource] of [['missing', page.rendered_image.resource], ['corrupt', page.attachment_image.resource]]) {
      const damaged = join(root, kind), rejected = join(root, `${kind}-rejected`)
      cpSync(resumed, damaged, { recursive: true })
      if (kind === 'missing') rmSync(join(damaged, resource))
      else writeFileSync(join(damaged, resource), 'Corrupt retained image.')
      const failure = invoke(rejected, 'completed', damaged)
      expect(failure.status).not.toBe(0)
      expect(failure.stderr).toContain('Retained session image')
      expect(existsSync(join(rejected, 'autotqft-dsh-run.json'))).toBe(false)
    }
    expect(transcript(resumed)).toEqual(priorLog)
    expect(imageBytes(resumed)).toEqual(images)
  } finally {
    rmSync(root, { recursive: true, force: true })
  }
}, 240_000)


it('delivers a committed analytical decision despite lost acknowledgement and restores it without inference', () => {
  const root = mkdtempSync(join(tmpdir(), 'autotqft-lattice-delivery-'))
  const task = join(root, 'task'), original = join(root, 'original'), resumed = join(root, 'resumed')
  mkdirSync(task)
  const files: Array<[string, string, Buffer]> = [
    ['category.json', 'category', Buffer.from('{"fixture":"transport only"}')],
    ['brief.md', 'brief', Buffer.from('Exercise durable decision delivery, not a scientific claim.')],
  ]
  for (const [name, , raw] of files) writeFileSync(join(task, name), raw)
  writeFileSync(join(task, 'inputs.json'), JSON.stringify({ role: 'lattice_proposer',
    files: files.map(([name, kind, raw]) => ({ name, kind, ...hash(raw) })) }))
  const args = [LAUNCH, '--program', 'lattice-proposal', '--lattice-task', task,
    '--route', 'autotqft-mock', '--model', 'mock', '--effort', '', '--no-tmux-check',
    '--dsh-patch', join(HERE, 'fixtures/mock-lattice-resume.patch.yml')]
  const invoke = (run: string, continued = false) => spawnSync(process.execPath,
    [...args, '--run-root', run, ...continued ? ['--resume-run', original] : ['Deliver the final analytical decision.']],
    { env: { ...process.env, AUTOTQFT_MOCK_FINAL_DECISION: '1', AUTOTQFT_MOCK_DROP_ACK: '1',
      AUTOTQFT_MOCK_RESUME: continued ? '1' : '0' }, encoding: 'utf8', timeout: 110_000 })
  try {
    const first = invoke(original)
    expect(first.status, first.stderr.slice(-5000)).toBe(0)
    const worker = readFileSync(join(original, 'worker/ledger.json'))
    const decision = JSON.parse(worker.toString()).lattice_proposal.decision
    const raw = readFileSync(join(original, 'lattice', decision.resource))
    const transcript = readFileSync(join(original, 'session/session.jsonl'))
    expect(transcript.toString()).toContain('Controlled loss of tool acknowledgement')
    // Emulate interruption of final host accounting after the owning Worker
    // committed. The actual checkpoint and native transcript remain unchanged.
    const recordPath = join(original, 'autotqft-dsh-run.json')
    const record = JSON.parse(readFileSync(recordPath, 'utf8'))
    record.body.terminal.state = 'failed'
    writeFileSync(recordPath, JSON.stringify(record))
    const second = invoke(resumed, true)
    expect(second.status, second.stderr.slice(-5000)).toBe(0)
    const restored = JSON.parse(readFileSync(join(resumed, 'worker/ledger.json'), 'utf8')).lattice_proposal
    expect(restored.research).toEqual([decision])
    expect(restored.decision).toEqual(decision)
    expect(readFileSync(join(resumed, 'lattice', decision.resource))).toEqual(raw)
    expect(readFileSync(join(resumed, 'session/session.jsonl')).subarray(0, transcript.length)).toEqual(transcript)
    expect(existsSync(join(resumed, 'unexpected-inference.txt'))).toBe(false)
    expect(readFileSync(join(original, 'worker/ledger.json'))).toEqual(worker)
  } finally { rmSync(root, { recursive: true, force: true }) }
}, 240_000)
