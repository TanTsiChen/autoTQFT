import { describe, expect, it, vi } from 'vitest'
import { apply, runtimeEnvironment } from '../src/research-files.js'
import { fileResume, parse, prepareFileGrants } from '../src/launch.js'
import { chmodSync, mkdirSync, mkdtempSync, readFileSync, realpathSync, rmSync, symlinkSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, relative } from 'node:path'

describe('ordinary file research host', () => {
  it('exposes compute-local storage and publication through the ordinary role entrypoint', () => {
    const root = realpathSync(mkdtempSync(join(tmpdir(), 'files-storage-guidance-')))
    try {
      const config = join(root, 'grants.json')
      writeFileSync(config, JSON.stringify({ workspace: '/receive', read_paths: [],
        remote: { workspace: '/shared/science', read_paths: ['/shared/inputs'] } }))
      vi.stubEnv('AUTOTQFT_FILE_CONFIG', config)
      const section = vi.fn()
      apply({ effect: vi.fn(), on: vi.fn(), systemPrompt: { section },
        tools: { register: vi.fn() } } as unknown as Parameters<typeof apply>[0])
      const text = section.mock.calls[0][0].text as string
      expect(text).toContain('Research workspace: /shared/science')
      expect(text).toContain('AUTOTQFT_WORKDIR')
      expect(text).toContain('AUTOTQFT_WORKSPACE')
      expect(text).toContain('eligible_destinations')
      expect(text).toContain('same pathname on another node')
      expect(text).not.toContain('Research workspace: /receive')
    } finally { vi.unstubAllEnvs(); rmSync(root, { recursive: true, force: true }) }
  })
  it('reuses only an unfinished file-role native home', () => {
    const root = realpathSync(mkdtempSync(join(tmpdir(), 'files-native-context-')))
    try {
      const home = join(root, 'home'); mkdirSync(home)
      const launch = { program: 'research-files', mode: 'run', dsh_home: home }
      const grants = { workspace: '/science', read_paths: ['/original'] }
      writeFileSync(join(root, 'launch.json'), JSON.stringify(launch))
      writeFileSync(join(root, 'file-grants.json'), JSON.stringify(grants))
      writeFileSync(join(root, 'native-session.json'), JSON.stringify({ session_id: 'file-session', start_seq: 0 }))
      expect(fileResume(root)).toEqual({ home, grants })
      writeFileSync(join(root, 'launch.json'), JSON.stringify({ ...launch, program: 'lattice-proposal' }))
      expect(() => fileResume(root)).toThrow('unfinished research-files')
      writeFileSync(join(root, 'launch.json'), JSON.stringify(launch))
      writeFileSync(join(root, 'delivered.json'), '{}')
      expect(() => fileResume(root)).toThrow('unfinished research-files')
    } finally { rmSync(root, { recursive: true, force: true }) }
  })
  it('keeps remote scientific paths separate from local receiving paths', () => {
    const root = realpathSync(mkdtempSync(join(tmpdir(), 'research-remote-grants-')))
    try {
      const receive = join(root, 'received'); mkdirSync(receive)
      const config = join(root, 'local.json')
      const remote = { workspace: '/unmounted/research', read_paths: ['/unmounted/inputs'],
        command: ['/usr/bin/ssh', 'operator.example.invalid', 'selected-file-control'] }
      writeFileSync(config, JSON.stringify({ workspace: receive, read_paths: [], runtime_paths: [],
        python: '/control/python', remote }))
      const accepted = prepareFileGrants(config, join(root, 'run'), join(root, 'home'))
      expect(accepted.workspace).toBe(receive)
      expect(JSON.parse(readFileSync(accepted.configFile, 'utf8')).remote).toEqual(remote)
    } finally { rmSync(root, { recursive: true, force: true }) }
  })
  it('freezes authorized PBS destinations and observations without a local pool', () => {
    const root = realpathSync(mkdtempSync(join(tmpdir(), 'research-pbs-grants-')))
    try {
      const science = join(root, 'science'); mkdirSync(science)
      const config = join(root, 'local.json')
      const selected = { work_root: '/shared/example/jobs',
        compute_host: 'compute.example.invalid', login_hosts: ['login.example.invalid'],
        ssh_hops: [], walltime_seconds: 3600 }
      writeFileSync(config, JSON.stringify({ workspace: science, read_paths: [], runtime_paths: [],
        python: '/runtime/python', pbs: selected,
        pbs_destinations: { secondary: { compute_host: 'secondary.example.invalid' } }, pbs_observer: '/control/observe' }))
      const accepted = prepareFileGrants(config, join(root, 'run'), join(root, 'home'))
      writeFileSync(config, '{}')
      const frozen = JSON.parse(readFileSync(accepted.configFile, 'utf8'))
      expect(frozen.pbs).toEqual(selected)
      expect(frozen.pbs_destinations).toEqual({ secondary: { compute_host: 'secondary.example.invalid' } })
      expect(frozen.pbs_observer).toBe('/control/observe')
      expect(frozen.pool).toBeUndefined()
      const home = join(root, 'home'); mkdirSync(home)
      writeFileSync(join(root, 'run', 'launch.json'), JSON.stringify({
        program: 'research-files', mode: 'run', dsh_home: home }))
      writeFileSync(join(root, 'run', 'native-session.json'), JSON.stringify({
        session_id: 'pbs-file-session', start_seq: 0 }))
      expect(fileResume(join(root, 'run'))).toEqual({ home, grants: frozen })
    } finally { rmSync(root, { recursive: true, force: true }) }
  })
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
      const config = join(root, 'local.json')
      const grants = { workspace: science, read_paths: ['/selected'], runtime_paths: [],
        python: '/runtime/python', pool: join(root, 'pool') }
      writeFileSync(config, JSON.stringify(grants))
      const exposed = join(science, 'exposed.json')
      writeFileSync(exposed, JSON.stringify(grants))
      expect(() => prepareFileGrants(exposed, join(root, 'invocation'), join(root, 'home'))).toThrow('separate')
      rmSync(exposed)
      expect(() => prepareFileGrants(config, join(alias, 'invocation'), join(root, 'home'))).toThrow('separate')
      expect(() => prepareFileGrants(config, join(root, 'invocation'), join(alias, 'home'))).toThrow('separate')
      const data = join(root, 'node-data'); mkdirSync(data)
      writeFileSync(config, JSON.stringify({ ...grants, working_root: data }))
      expect(() => prepareFileGrants(config, join(data, 'invocation'), join(root, 'home'))).toThrow('separate')
      writeFileSync(config, JSON.stringify(grants))
      const accepted = prepareFileGrants(config, join(root, 'invocation'), join(root, 'home'))
      writeFileSync(config, JSON.stringify({ ...grants, read_paths: ['/unexposed'] }))
      expect(JSON.parse(readFileSync(accepted.configFile, 'utf8')).read_paths).toEqual(['/selected'])
    } finally { rmSync(root, { recursive: true, force: true }) }
  })
  it('freezes every relative grant while preserving the selected interpreter entry', () => {
    const root = mkdtempSync(join(tmpdir(), 'research-relative-grants-'))
    try {
      const science = join(root, 'science'), runtime = join(root, 'runtime')
      mkdirSync(science); mkdirSync(runtime)
      const python = join(runtime, 'python'), system = join(runtime, 'system-python')
      writeFileSync(system, 'interpreter control'); symlinkSync(system, python)
      const input = join(root, 'input.txt'); writeFileSync(input, 'selected original')
      const relativePath = (path: string) => relative(process.cwd(), path)
      const config = join(root, 'grants.json'), pool = join(root, 'future-pool')
      writeFileSync(config, JSON.stringify({ workspace: relativePath(science),
        read_paths: [relativePath(input)], runtime_paths: [relativePath(runtime)],
        python: relativePath(python), pool: relativePath(pool), environment: { NOTE: 'unchanged' } }))
      const accepted = prepareFileGrants(config, join(root, 'invocation'), join(root, 'home'))
      const actual = JSON.parse(readFileSync(accepted.configFile, 'utf8'))
      // Host directory aliases are canonicalized; the Python entry is not.
      const physicalRoot = realpathSync(root)
      expect(actual).toEqual({ workspace: accepted.workspace, read_paths: [join(physicalRoot, 'input.txt')],
        runtime_paths: [join(physicalRoot, 'runtime')], pool: join(physicalRoot, 'future-pool'),
        python, environment: { NOTE: 'unchanged' } })
      expect(readFileSync(actual.read_paths[0], 'utf8')).toBe('selected original')
    } finally { rmSync(root, { recursive: true, force: true }) }
  })
  it('binds confinement paths before DSH changes directory or PATH', () => {
    const root = realpathSync(mkdtempSync(join(tmpdir(), 'research-confinement-grants-')))
    try {
      const science = join(root, 'science'), runtime = join(root, 'runtime')
      mkdirSync(science); mkdirSync(runtime)
      const launcher = join(runtime, 'selected'), alias = join(runtime, 'bwrap')
      writeFileSync(launcher, '#!/bin/sh\nexit 0\n'); chmodSync(launcher, 0o700); symlinkSync(launcher, alias)
      const config = join(root, 'grants.json')
      for (const [index, selected] of [relative(process.cwd(), alias), 'bwrap', launcher].entries()) {
        vi.stubEnv('PATH', relative(process.cwd(), runtime))
        writeFileSync(config, JSON.stringify({ workspace: science, read_paths: [], runtime_paths: [],
          python: '/runtime/python', pool: join(root, 'pool'), bubblewrap: selected }))
        const accepted = prepareFileGrants(config, join(root, 'run-'+index), join(root, 'home-'+index))
        vi.stubEnv('PATH', science)
        expect(JSON.parse(readFileSync(accepted.configFile, 'utf8')).bubblewrap).toBe(launcher)
      }
      // A missing executable does not prevent read/report-only invocations,
      // but its absence must not trigger discovery in a later writable cwd.
      for (const [index, selected] of ['not-installed', null, join(root, 'retired-launcher')].entries()) {
        writeFileSync(config, JSON.stringify({ workspace: science, read_paths: [], runtime_paths: [],
          python: '/retired/python', pool: join(root, 'retired-pool'), bubblewrap: selected }))
        const accepted = prepareFileGrants(config, join(root, 'absent-'+index), join(root, 'absent-home-'+index))
        expect(JSON.parse(readFileSync(accepted.configFile, 'utf8')).bubblewrap)
          .toBe(index === 2 ? selected : null)
      }
    } finally { vi.unstubAllEnvs(); rmSync(root, { recursive: true, force: true }) }
  })
})
