import { readFileSync } from './material-fixture.js'
/** Actual isolated host/worker transport; generated science is not qualified here. */
import { spawnSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { existsSync, mkdirSync, mkdtempSync, readdirSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { expect, it } from 'vitest'

const HERE = dirname(fileURLToPath(import.meta.url))
const ROOT = resolve(HERE, '../../..')
const LAUNCH = join(ROOT, 'packages/bundle/lib/launch.js')
const limit = 120_000
const hash = (raw: Buffer) => ({ sha256: createHash('sha256').update(raw).digest('hex'), byte_count: raw.length })
const python = process.env.AUTOTQFT_PYTHON ?? 'python'
const pdfAvailable = spawnSync(python, ['-B', '-c', 'import pymupdf'], { encoding: 'utf8' }).status === 0

it.skipIf(!pdfAvailable)('delivers graphical PDF pages as native images and retains bytes after home cleanup', () => {
  const root = mkdtempSync(join(tmpdir(), 'autotqft-pdf-role-'))
  const task = join(root, 'task'); const run = join(root, 'run')
  const prepare = spawnSync(python, ['-B', '-c',
    'from pathlib import Path\nimport sys\n' +
    'from autotqft.realization.lattice_research_test import diagram_pdf\n' +
    'from autotqft.realization.proposal_check_program import prepare_check_task\n' +
    'prepare_check_task(Path(sys.argv[1]),brief="Graphical transport only.",subjects={"principle_binding":("claim.json",b"{}")},references=[("diagram.pdf",diagram_pdf())])\n', task],
  { env: { ...process.env, PYTHONPATH: resolve(ROOT, '../../prototype') }, encoding: 'utf8' })
  try {
    expect(prepare.status, prepare.stderr).toBe(0)
    const source = readFileSync(join(task, 'diagram.pdf'))
    const args = [LAUNCH, '--program', 'proposal-check', '--check-task', task, '--run-root', run,
      '--route', 'autotqft-mock', '--model', 'mock', '--effort', '', '--no-tmux-check',
      '--dsh-patch', join(HERE, 'fixtures/mock-check-producer.patch.yml')]
    const result = spawnSync(process.execPath, args, { env: process.env, encoding: 'utf8', timeout: limit - 10000 })
    expect(result.status, result.stderr.slice(-4000)).toBe(0)
    const body = JSON.parse(readFileSync(join(run, 'autotqft-dsh-run.json'), 'utf8')).body
    expect(body.terminal.state).toBe('completed')
    expect(existsSync(join(run, 'dsh-home'))).toBe(false)
    const results = readFileSync(join(run, 'session/session.jsonl'), 'utf8').split('\n')
      .filter(line => line.startsWith('{"type":"tool/result",')).map(line => JSON.parse(line))
    const pages = results.flatMap(row => row.data.message.content.flatMap((block: { type: string; content?: unknown[] }) =>
      block.type === 'tool-result' ? block.content ?? [] : [block]).filter((block: { type: string }) => block.type === 'text')
      .flatMap((block: { text: string }) => { try { return [JSON.parse(block.text)] } catch { return [] } }))
      .filter(page => page.resource === 'inputs/diagram.pdf')
    expect(pages).toHaveLength(2)
    for (const [index, page] of pages.entries()) {
      expect(page).toMatchObject({ ...hash(source), pdf_page: index, total_pages: 2, width: 240, height: 180, status: 'rendered' })
      expect(page.pdf_image).toBeUndefined()
      for (const image of [page.rendered_image, page.attachment_image])
        expect(hash(readFileSync(join(run, image.resource)))).toEqual({ sha256: image.sha256, byte_count: image.byte_count })
    }
    expect(pages[0].rendered_image.sha256).not.toBe(pages[1].rendered_image.sha256)
    expect(readFileSync(join(task, 'diagram.pdf'))).toEqual(source)
  } finally {
    rmSync(root, { recursive: true, force: true })
  }
}, limit)

it('isolates check production and binds its unqualified report through the actual CLI', () => {
  const root = mkdtempSync(join(tmpdir(), 'autotqft-check-role-'))
  const task = join(root, 'task'); const run = join(root, 'run')
  mkdirSync(task)
  mkdirSync(join(root, '.git'))
  writeFileSync(join(root, 'AGENTS.md'), 'AMBIENT_CHECK_ROLE_CANARY')
  const claim = Buffer.from('{"claim":"fixture only"}')
  const files: Array<[string, string, Buffer]> = [
    ['brief.md', 'brief', Buffer.from('Run the role transport fixture.')],
    ['claim.json', 'check_subject', claim],
    ['subject.json', 'check_subject', Buffer.from(JSON.stringify({ principle_binding: { name: 'claim.json', ...hash(claim) } }))],
  ]
  for (const [name, , raw] of files) writeFileSync(join(task, name), raw)
  writeFileSync(join(task, 'inputs.json'), JSON.stringify({ role: 'proposal_check',
    files: files.map(([name, kind, raw]) => ({ name, kind, ...hash(raw) })) }))
  const args = [LAUNCH, '--program', 'proposal-check', '--check-task', task, '--run-root', run,
    '--research-products', join(root, 'products'),
    '--route', 'autotqft-mock', '--model', 'mock', '--effort', '', '--keep-home', '--no-tmux-check',
    '--dsh-patch', join(HERE, 'fixtures/mock-check-producer.patch.yml')]
  const env = { ...process.env, AUTOTQFT_LATTICE_TASK: join(root, 'unavailable-lattice'),
    AUTOTQFT_NUMERICAL_TASK: join(root, 'unavailable-numerical'), AUTOTQFT_RETAINED_ROOTS: join(root, 'unavailable-category') }
  try {
    for (const extra of [['unexpected free-form task'], ['--slots', '1']]) {
      const refused = spawnSync(process.execPath, [...args, ...extra], { env, encoding: 'utf8', timeout: 10000 })
      expect(refused.status).toBe(2)
      expect(existsSync(run)).toBe(false)
    }
    const result = spawnSync(process.execPath, args, { env, encoding: 'utf8', timeout: limit - 10000 })
    expect(result.status, result.stderr.slice(-4000)).toBe(0)
    const body = JSON.parse(readFileSync(join(run, 'autotqft-dsh-run.json'), 'utf8')).body
    expect(body.terminal.state).toBe('completed')
    expect(body.run_kind).toBe('check')
    expect(body.program.coordinate).toBe('check')
    expect(body.candidates).toEqual([])
    expect(body.validation_requests).toEqual([])
    expect(body.budget).toMatchObject({ slots: 0, proposal_slots_used: 0, max_validation_requests: 0 })
    expect(body.proposal_check.report.resource).toBe('report.json')
    expect(existsSync(join(root, 'products/checks/report.json'))).toBe(true)
    expect(existsSync(join(run, 'checks/report.json'))).toBe(false)
    expect(body.dsh.worker.exit_state).toBe('disposed')
    expect(readdirSync(join(run, 'dsh-home/skills'))).toEqual(['program-proposal-check'])
    expect(body.session.policy_denials).toBeGreaterThanOrEqual(2)
    const report = JSON.parse(readFileSync(join(run, 'checks/report.json'), 'utf8'))
    expect(report.subject).toEqual({ principle_binding: hash(claim) })
    expect(report.qualification).toBe('required_separately')
    expect(report.phase_assessment).toBe('not_assessed')
    const log = readFileSync(join(run, 'session/session.jsonl'), 'utf8')
    expect(log).toContain('Unknown resource')
    expect(log).toContain('already frozen')
    expect(log).not.toContain('AMBIENT_CHECK_ROLE_CANARY')
    expect(existsSync(join(run, 'session/contract-violations.json'))).toBe(false)
  } finally {
    rmSync(root, { recursive: true, force: true })
  }
}, limit)
