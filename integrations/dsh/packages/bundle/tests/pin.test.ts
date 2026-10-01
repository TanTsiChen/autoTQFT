/**
 * Pin control: every dsh package this workspace compiles against, the
 * launcher's install spec, and the run surface's manifest defaults name the
 * one pinned dsh version recorded in the project skill's pin.json.
 */
import { readFileSync, realpathSync } from 'node:fs'
import { createRequire } from 'node:module'
import { join, resolve } from 'node:path'
import { describe, expect, it } from 'vitest'

const ROOT = resolve(import.meta.dirname, '..', '..', '..')
const REPO = resolve(ROOT, '..', '..')
const pin = JSON.parse(readFileSync(join(REPO, '.agents', 'skills', 'deepseek-harness', 'references', 'pin.json'), 'utf8')) as { git_tag: string; npm: Record<string, string> }
const pinned = pin.npm['@deepseek-ai/dsh']

describe('dsh version pin', () => {
  it('pin.json names one tag and one npm version', () => {
    expect(pin.git_tag).toMatch(/^dsh-v\d/)
    expect(pinned).toMatch(/^\d+\.\d+\.\d+/)
    expect(pin.git_tag).toBe(`dsh-v${pinned}`)
  })

  it('workspace devDependencies on dsh packages are exactly the pinned version', () => {
    const manifest = JSON.parse(readFileSync(join(ROOT, 'package.json'), 'utf8')) as { devDependencies: Record<string, string> }
    const dsh = Object.entries(manifest.devDependencies).filter(([name]) => name.startsWith('@deepseek-ai/dsh-'))
    expect(dsh.length).toBeGreaterThan(0)
    for (const [name, version] of dsh) expect({ name, version }).toEqual({ name, version: pinned })
  })

  it('launcher install spec and run-surface manifest defaults match the pin', () => {
    const launch = readFileSync(join(ROOT, 'packages', 'bundle', 'src', 'launch.ts'), 'utf8')
    expect(launch).toContain(`const DSH_VERSION = '${pinned}'`)
    const surface = readFileSync(join(ROOT, 'packages', 'bundle', 'src', 'run-surface.ts'), 'utf8')
    expect(surface).toContain(`pinnedTag: z.string().default('${pin.git_tag}')`)
    expect(surface).toContain(`dshVersion: z.string().default('${pinned}')`)
  })

  it.each(['configured', 'resolved'])('the named dsh CLI is the pinned version (%s path)', spelling => {
    const bin = process.env.AUTOTQFT_DSH_BIN
    if (bin === undefined || bin === '') return
    const executable = spelling === 'resolved' ? realpathSync(bin) : bin
    const pkg = createRequire(realpathSync(executable)).resolve('@deepseek-ai/dsh/package.json')
    expect((JSON.parse(readFileSync(pkg, 'utf8')) as { version: string }).version).toBe(pinned)
  })
})
