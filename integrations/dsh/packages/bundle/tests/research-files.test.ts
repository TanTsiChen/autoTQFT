import { describe, expect, it } from 'vitest'
import { runtimeEnvironment } from '../src/research-files.js'
import { parse, prepareFileGrants } from '../src/launch.js'
import { mkdirSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

describe('ordinary file research host', () => {
  it('keeps authentication and unrelated role configuration out of command execution', () => {
    expect(runtimeEnvironment({ PATH: '/runtime/bin', LANG: 'en_US.UTF-8', HOME: '/personal',
      CODEX_HOME: '/account', OPENAI_API_KEY: 'test-only-secret', AUTOTQFT_COMPARISON_TASK: '/target',
      AUTOTQFT_PETSC_REAL_ARCH: 'real-double' })).toEqual({ PATH: '/runtime/bin', LANG: 'en_US.UTF-8',
        AUTOTQFT_PETSC_REAL_ARCH: 'real-double' })
  })
  it('uses the shared model selection without scientific mode controls', () => {
    const args = parse(['--program', 'research-files', '--file-config', '/local/grants.json',
      '--run-root', '/invocation', 'Investigate the physical question.'], {})
    expect(args.fileConfig).toBe('/local/grants.json')
    expect(args.model).toBe('gpt-6-astra')
    expect(args.effort).toBe('max')
    expect(args.task).toBe('Investigate the physical question.')
  })
  it('freezes local grants outside the scientific workspace, including through aliases', () => {
    const root = mkdtempSync(join(tmpdir(), 'research-grants-'))
    try {
      const science = join(root, 'science'), alias = join(root, 'alias')
      mkdirSync(science); symlinkSync(science, alias)
      const config = join(science, 'local.json')
      writeFileSync(config, JSON.stringify({ workspace: science, read_paths: ['/selected'] }))
      expect(() => prepareFileGrants(config, join(alias, 'invocation'), join(root, 'home'))).toThrow('separate')
      expect(() => prepareFileGrants(config, join(root, 'invocation'), join(alias, 'home'))).toThrow('separate')
      const accepted = prepareFileGrants(config, join(root, 'invocation'), join(root, 'home'))
      writeFileSync(config, JSON.stringify({ workspace: science, read_paths: ['/unexposed'] }))
      expect(JSON.parse(readFileSync(accepted.configFile, 'utf8')).read_paths).toEqual(['/selected'])
    } finally { rmSync(root, { recursive: true, force: true }) }
  })
})
