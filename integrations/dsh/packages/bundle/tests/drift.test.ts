/** Profile drift: the accounted surface refuses to call a run `completed` when the installed bundle or the tool roster differs from what the checkout and the program manifests declare. */
import { createHash } from 'node:crypto'
import { describe, expect, it } from 'vitest'
import { profileDrift } from '../src/run-surface.js'
import { PROGRAM } from './fake-worker.js'

const patch = Buffer.from('- id: system-prompt\n')
const digest = `sha256:${createHash('sha256').update(patch).digest('hex')}`
const declared = new Set(['autotqft_list_programs', 'skill', 'autotqft_finite_symmetry_describe', 'autotqft_finite_symmetry_propose', 'autotqft_finite_symmetry_validate'])

describe('profile drift', () => {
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
})
