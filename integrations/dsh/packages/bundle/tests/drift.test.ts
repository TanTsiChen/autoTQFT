/** Profile drift: the accounted surface refuses to call a run `completed` when the installed bundle or the tool roster differs from what the checkout and the program manifests declare. */
import { createHash } from 'node:crypto'
import { execFileSync } from 'node:child_process'
import { existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, symlinkSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { describe, expect, it } from 'vitest'
import { profileDrift } from '../src/run-surface.js'
import { PROGRAM } from './fake-worker.js'
import { copySkills, disposableHome } from '../src/launch.js'
import { checkParameterSchemas } from '../src/tools.js'

const patch = Buffer.from('- id: system-prompt\n')
const digest = `sha256:${createHash('sha256').update(patch).digest('hex')}`
const declared = new Set(['autotqft_list_programs', 'autotqft_operation', 'skill', 'autotqft_finite_symmetry_describe', 'autotqft_finite_symmetry_propose', 'autotqft_finite_symmetry_run_method', 'autotqft_finite_symmetry_validate'])
const REPO = fileURLToPath(new URL('../../../../../', import.meta.url))

describe('profile drift', () => {
  it('mounts only category skills in free exploration, including existing and generated methods', () => {
    const home = mkdtempSync(join(tmpdir(), 'autotqft-category-skills-'))
    const programs = resolve(REPO, 'prototype/autotqft/search/programs')
    const categorySkills = readdirSync(programs, { withFileTypes: true })
      .filter(entry => entry.isDirectory() && existsSync(join(programs, entry.name, 'program.json')))
      .map(entry => `program-${JSON.parse(readFileSync(join(programs, entry.name, 'program.json'), 'utf8')).name}`)
      .filter(name => existsSync(join(REPO, '.agents/skills', name)))
      .sort()
    try {
      copySkills(REPO, home, 'free-exploration')
      const mounted = readdirSync(join(home, 'skills')).sort()
      expect(mounted).toEqual(categorySkills)
      expect(mounted).toContain('program-method-development')
      expect(mounted).toContain('program-symmetry')
    } finally {
      rmSync(home, { recursive: true, force: true })
    }
  })
  it.each(['lattice-proposal', 'numerical-study', 'target-comparison', 'proposal-check', 'operator', 'method-development', 'symmetry'])
    ('mounts only the selected %s role skill', program => {
      const home = mkdtempSync(join(tmpdir(), 'autotqft-role-skills-'))
      try {
        copySkills(REPO, home, program)
        expect(readdirSync(join(home, 'skills'))).toEqual([`program-${program}`])
      } finally {
        rmSync(home, { recursive: true, force: true })
      }
    })
  it('preflights the actual host grammar before model use', () => {
    const program = structuredClone(PROGRAM)
    program.verbs[0].parameters = { type: 'object', properties: { result: { enum: ['unresolved'] } } }
    expect(() => checkParameterSchemas([program])).toThrow(/type/)
    program.verbs[0].parameters = { type: 'object', properties: { result: { type: 'string', enum: ['unresolved'] } } }
    expect(() => checkParameterSchemas([program])).not.toThrow()
  })
  it('compiles the real comparison verb schemas before model allocation', () => {
    const raw = execFileSync(process.env.AUTOTQFT_PYTHON ?? 'python3', ['-B', '-c',
      'import json\nfrom autotqft.realization import comparison_program as owner\n' +
      'print(json.dumps({"verbs": [{"parameters": value.parameters} for value in vars(owner).values() if hasattr(value, "parameters")]}))'], {
      cwd: REPO, env: { ...process.env, PYTHONPATH: join(REPO, 'prototype') }, encoding: 'utf8',
    })
    const program = JSON.parse(raw)
    expect(program.verbs.length).toBeGreaterThan(0)
    expect(() => checkParameterSchemas([program])).not.toThrow()
  })
  it('is null when the installed patch and the roster match the checkout and the manifests', () => {
    expect(profileDrift({ installedBundleDigest: digest, checkoutBundlePatch: patch, allowed: declared, programs: [PROGRAM] })).toBeNull()
  })
  it('names a changed bundle patch', () => {
    const drift = profileDrift({ installedBundleDigest: digest, checkoutBundlePatch: Buffer.from('- id: system-prompt\n- { id: tool-bash, disabled: false }\n'), allowed: declared, programs: [PROGRAM] })
    expect(drift).toContain('differs from the checkout')
  })
  it('names an extra tool in the roster (a re-enabled base tool)', () => {
    const drift = profileDrift({ installedBundleDigest: digest, checkoutBundlePatch: patch, allowed: new Set([...declared, 'bash']), programs: [PROGRAM] })
    expect(drift).toContain('"bash"')
  })
  it('names a missing declared tool', () => {
    const drift = profileDrift({ installedBundleDigest: digest, checkoutBundlePatch: patch, allowed: new Set(['autotqft_list_programs', 'skill']), programs: [PROGRAM] })
    expect(drift).toContain('differs from the declared roster')
  })
  it('treats an undigested install as drift', () => {
    expect(profileDrift({ installedBundleDigest: null, checkoutBundlePatch: patch, allowed: declared, programs: [PROGRAM] })).toContain('unavailable')
  })
  it('limits disposable-home cleanup to a strict real descendant of the run', () => {
    const parent = mkdtempSync(join(tmpdir(), 'autotqft-home-boundary-'))
    const root = join(parent, 'run')
    const home = join(root, 'dsh-home')
    const sibling = join(parent, 'run-unrelated')
    mkdirSync(home, { recursive: true })
    mkdirSync(sibling)
    symlinkSync(sibling, join(root, 'escape'))
    try {
      expect(disposableHome(root, home)).toBe(true)
      expect(disposableHome(root, root)).toBe(false)
      expect(disposableHome(root, sibling)).toBe(false)
      expect(disposableHome(root, parent)).toBe(false)
      expect(disposableHome(root, join(root, 'escape'))).toBe(false)
      expect(disposableHome(root, join(root, 'missing'))).toBe(false)
    } finally {
      rmSync(parent, { recursive: true, force: true })
    }
  })
})
