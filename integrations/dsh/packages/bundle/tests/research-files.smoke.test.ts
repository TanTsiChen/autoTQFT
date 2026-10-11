/** Actual native DSH composition, ordinary C job and surviving scientific files. */
import { execFile, execFileSync } from 'node:child_process'
import { promisify } from 'node:util'
import { existsSync, mkdirSync, mkdtempSync, readFileSync, realpathSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, relative, resolve } from 'node:path'
import { expect, it } from 'vitest'

it.each(['absolute', 'relative'])('delivers an original report using %s grants without a producer dependency', async (form) => {
  const python = process.env.AUTOTQFT_PYTHON
  if (!python || !process.env.AUTOTQFT_DSH_BIN) throw new Error('Set the qualified local Python and pinned DSH runtime.')
  const checkout = resolve(import.meta.dirname, '../../../../..')
  const root = realpathSync(mkdtempSync(join(tmpdir(), 'autotqft-files-host-')))
  const science = join(root, 'science'), run = join(root, 'invocation'), pool = join(root, 'execution')
  mkdirSync(science)
  const input = join(root, 'input.txt'); writeFileSync(input, 'selected original')
  const env = { ...process.env, AUTOTQFT_PYTHON: python, AUTOTQFT_WORK: root,
    PYTHONPATH: join(checkout, 'prototype'), PYTHONDONTWRITEBYTECODE: '1' }
  const paths = JSON.parse(execFileSync(python, ['-B', '-c', 'import sys,json;print(json.dumps([sys.prefix,sys.base_prefix]))'], { env, encoding: 'utf8' })) as string[]
  execFileSync(python, ['-B', '-c', 'import sys;from autotqft.execution.local import configure;configure(sys.argv[1],memory_bytes=536870912,threads=2)', pool], { env })
  const config = join(root, 'grants.json')
  const location = (path: string) => form === 'relative' ? relative(root, path) : path
  writeFileSync(config, JSON.stringify({ workspace: location(science), read_paths: [location(input)],
    runtime_paths: paths.map(location), pool: location(pool), python: location(python),
    environment: { PYTHONPATH: '', PATH: '/usr/bin:/bin' } }))
  try {
    const result = await promisify(execFile)(process.execPath, [join(checkout, 'integrations/dsh/packages/bundle/lib/launch.js'),
      '--program', 'research-files', '--file-config', config, '--run-root', run,
      '--route', 'autotqft-mock', '--model', 'mock', '--effort', '', '--no-tmux-check',
      '--dsh-patch', join(import.meta.dirname, 'fixtures/mock-files.patch.yml'), 'Exercise ordinary file delivery.'],
    { cwd: root, env: { ...env, AUTOTQFT_MOCK_FILES_INPUT: input,
      AUTOTQFT_COMPARISON_TASK: '/unexposed/target' }, timeout: 120000 })
    expect(result.stderr).toContain('exiting disposed host after shutdown grace')
    expect(existsSync(join(run, 'worker'))).toBe(false)
    expect(existsSync(join(run, 'numerical'))).toBe(false)
    const receipt = JSON.parse(readFileSync(join(run, 'delivered.json'), 'utf8'))
    rmSync(run, { recursive: true }); rmSync(pool, { recursive: true })
    expect(readFileSync(receipt.file, 'utf8')).toContain('Scripted integration control only')
    expect(readFileSync(join(science, 'observation.txt'), 'utf8')).toContain('authentication absent')
    expect(readFileSync(input, 'utf8')).toBe('selected original')
  } finally { rmSync(root, { recursive: true, force: true }) }
}, 150000)
