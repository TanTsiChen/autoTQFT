/** Actual native DSH composition, ordinary C job and surviving scientific files. */
import { execFile, execFileSync } from 'node:child_process'
import { promisify } from 'node:util'
import { existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, realpathSync, rmSync, symlinkSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, relative, resolve } from 'node:path'
import { expect, it, vi } from 'vitest'
import { prepareFileGrants } from '../src/launch.js'
import { callFiles } from '../src/research-files.js'

it('refuses remote operator configuration writable by research before admitting a tool', async () => {
  const python = process.env.AUTOTQFT_PYTHON
  if (!python) throw new Error('Set the qualified local Python.')
  const checkout = resolve(import.meta.dirname, '../../../../..')
  const root = realpathSync(mkdtempSync(join(tmpdir(), 'remote-configuration-owner-')))
  try {
    const science = join(root, 'science'), receive = join(root, 'receive')
    mkdirSync(science); mkdirSync(receive)
    const owner = join(science, 'owner.json'), alias = join(root, 'owner-alias.json')
    writeFileSync(owner, JSON.stringify({ workspace: science, read_paths: [], runtime_paths: [],
      python, pool: join(root, 'unused-pool') }))
    symlinkSync(owner, alias)
    vi.stubEnv('AUTOTQFT_CHECKOUT', checkout)
    for (const [index, selected] of [owner, alias].entries()) {
      const config = join(root, `controller-${index}.json`)
      writeFileSync(config, JSON.stringify({ workspace: receive, read_paths: [], runtime_paths: [], python,
        remote: { workspace: science, read_paths: [], command: [python, '-B',
          join(checkout, 'integrations/dsh/research_files.py'), selected] } }))
      const grants = prepareFileGrants(config, join(root, `run-${index}`), join(root, `home-${index}`))
      vi.stubEnv('AUTOTQFT_FILE_CONFIG', grants.configFile)
      await expect(callFiles('write', { path: 'not-admitted.txt', text: 'not admitted' }))
        .rejects.toThrow('Operator configuration must be separate')
    }
    expect(existsSync(join(science, 'not-admitted.txt'))).toBe(false)
    expect(existsSync(join(receive, 'not-admitted.txt'))).toBe(false)
  } finally { vi.unstubAllEnvs(); rmSync(root, { recursive: true, force: true }) }
})

it.each([['local', 'absolute'], ['local', 'relative'], ['pbs', 'absolute'], ['remote', 'absolute'], ['remote-pbs', 'absolute']])('delivers an original report using %s / %s grants without a producer dependency', async (backend, form) => {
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
  const usesPBS = backend === 'pbs' || backend === 'remote-pbs'
  const isRemote = backend === 'remote' || backend === 'remote-pbs'
  const execution = !usesPBS ? { pool } : { pbs: JSON.parse(execFileSync(python,
    ['-B', '-c', 'import json,sys;from research_pbs_test import fixture;print(json.dumps(fixture(sys.argv[1])))', root],
    { env: { ...env, PYTHONPATH: `${join(checkout, 'prototype')}:${join(checkout, 'integrations/dsh')}` }, encoding: 'utf8' })) }
  if (!usesPBS) execFileSync(python, ['-B', '-c', 'import sys;from autotqft.execution.local import configure;configure(sys.argv[1],memory_bytes=536870912,threads=2)', pool], { env })
  if (backend === 'remote-pbs') {
    // The original confined command completes normally before the scripted
    // caller arms one stalled query. Test already retained evidence, not a
    // command that might finish after the observation has read its receipts.
    const siteQueries = execFileSync(python, ['-B', '-c',
      'from autotqft.execution.placement_test_support import native_code; print(native_code())'],
    { env, encoding: 'utf8' })
    writeFileSync(join(root, 'pbs-bin/qstat'), `#!${python}
import json, sys, time
from pathlib import Path
root = Path(__file__).parent.parent
name = 'qstat'
with (root/'calls.jsonl').open('a') as out: out.write(json.dumps(['qstat', *sys.argv[1:]])+'\\n')
${siteQueries}
marker = root/'stalled-once'
if (root/'science/request-scheduler-timeout').exists() and not marker.exists():
    marker.touch()
    time.sleep(31)
print('qstat: Unknown Job Id', file=sys.stderr)
sys.exit(153)
`)
  }
  const config = join(root, 'grants.json')
  const location = (path: string) => form === 'relative' ? relative(root, path) : path
  writeFileSync(config, JSON.stringify({ workspace: location(science), read_paths: [location(input)],
    runtime_paths: paths.map(location), ...execution, ...(backend === 'local' ? { pool: location(pool) } : {}), python: location(python),
    ...(usesPBS ? { pbs_destinations: { alternate: { compute_host: 'alternate.example.invalid' } } } : {}),
    environment: { PYTHONPATH: '', PATH: '/usr/bin:/bin' } }))
  if (isRemote) {
    const owner = join(root, 'owner-grants.json'), receive = join(root, 'received')
    writeFileSync(owner, readFileSync(config)); mkdirSync(receive)
    writeFileSync(config, JSON.stringify({ workspace: receive, read_paths: [], runtime_paths: [], python,
      remote: { workspace: science, read_paths: [input], command: [python, '-B',
        join(checkout, 'integrations/dsh/research_files.py'), owner] } }))
  }
  try {
    await promisify(execFile)(process.execPath, [join(checkout, 'integrations/dsh/packages/bundle/lib/launch.js'),
      '--program', 'research-files', '--file-config', config, '--run-root', run,
      '--route', 'autotqft-mock', '--model', 'mock', '--effort', '', '--no-tmux-check',
      '--dsh-patch', join(import.meta.dirname, 'fixtures/mock-files.patch.yml'), 'Exercise ordinary file delivery.'],
    { cwd: root, env: { ...env, AUTOTQFT_MOCK_FILES_INPUT: input,
      ...(usesPBS ? { AUTOTQFT_MOCK_FILES_ELIGIBLE: '["default"]', AUTOTQFT_MOCK_FILES_WALLTIME: '900' } : {}),
      ...(backend === 'remote-pbs' ? { AUTOTQFT_MOCK_FILES_CONTEXT: 'pbs-timeout' } : {}),
      AUTOTQFT_COMPARISON_TASK: '/unexposed/target' }, timeout: 120000 })
    // execFile requires a successful exit. A disposed host may exit before
    // the grace timer, so that timer's fallback diagnostic is not mandatory.
    expect(existsSync(join(run, 'worker'))).toBe(false)
    expect(existsSync(join(run, 'numerical'))).toBe(false)
    if (usesPBS) {
      const originals = readdirSync(join(root, 'pbs-jobs'))
      expect(originals).toHaveLength(1)
      const request = JSON.parse(readFileSync(join(root, 'pbs-jobs', originals[0], 'request.json'), 'utf8'))
      expect(request.compute_hosts).toEqual([request.compute_host.toLowerCase().split('.')[0]])
      expect(request.compute_hosts).not.toContain('alternate')
      expect(request.walltime_seconds).toBe(900)
      const calls = readFileSync(join(root, 'calls.jsonl'), 'utf8').trim().split('\n').map(line => JSON.parse(line) as string[])
      expect(calls.filter(args => args[0] === 'qsub')).toHaveLength(1)
      expect(calls.find(args => args[0] === 'qsub')).toContain('walltime=00:15:00')
    }
    const receipt = JSON.parse(readFileSync(join(run, 'delivered.json'), 'utf8'))
    if (isRemote) {
      expect(receipt.file.startsWith(join(root, 'received') + '/')).toBe(true)
      expect(receipt.remote_originals.file.startsWith(science + '/')).toBe(true)
      expect(readFileSync(receipt.file)).toEqual(readFileSync(receipt.remote_originals.file))
      expect(existsSync(join(root, 'received/observation.txt'))).toBe(false)
    }
    if (backend === 'remote-pbs') {
      const calls = readFileSync(join(root, 'calls.jsonl'), 'utf8').trim().split('\n').map(line => JSON.parse(line) as string[])
      expect(calls.filter(args => args[0] === 'qsub')).toHaveLength(1)
      expect(calls.filter(args => ['qdel', 'qalter'].includes(args[0]))).toHaveLength(0)
      expect(existsSync(join(root, 'stalled-once'))).toBe(true)
    }
    rmSync(run, { recursive: true }); rmSync(usesPBS ? join(root, 'pbs-jobs') : pool, { recursive: true })
    expect(readFileSync(receipt.file, 'utf8')).toContain('Scripted integration control only')
    expect(readFileSync(join(science, 'observation.txt'), 'utf8')).toContain('authentication absent')
    expect(readFileSync(input, 'utf8')).toBe('selected original')
  } finally { rmSync(root, { recursive: true, force: true }) }
}, 150000)

it('retains a native pause without contacting an unavailable remote file owner', async () => {
  const python = process.env.AUTOTQFT_PYTHON
  if (!python || !process.env.AUTOTQFT_DSH_BIN) throw new Error('Set the qualified local Python and pinned DSH runtime.')
  const checkout = resolve(import.meta.dirname, '../../../../..')
  const root = realpathSync(mkdtempSync(join(tmpdir(), 'remote-owner-pause-')))
  const science = join(root, 'science'), run = join(root, 'invocation'), calls = join(root, 'calls')
  mkdirSync(science)
  const config = join(root, 'grants.json')
  writeFileSync(config, JSON.stringify({ workspace: science, read_paths: [], runtime_paths: [], python,
    remote: { workspace: '/shared/example/science', read_paths: [], command: [python, '-B', '-c',
      `from pathlib import Path; import sys; Path(${JSON.stringify(calls)}).open('a').write('x'); sys.stderr.write('Permission denied starting file owner'); sys.exit(255)`] } }))
  try {
    vi.stubEnv('AUTOTQFT_CHECKOUT', checkout)
    vi.stubEnv('AUTOTQFT_FILE_CONFIG', config)
    await expect(callFiles('job', {})).rejects.toThrow('Permission denied starting file owner')
    const env = { ...process.env, AUTOTQFT_WORK: root, PYTHONDONTWRITEBYTECODE: '1',
      AUTOTQFT_MOCK_FILES_RETURN: 'pause' }
    await promisify(execFile)(process.execPath, [join(checkout, 'integrations/dsh/packages/bundle/lib/launch.js'),
      '--program', 'research-files', '--file-config', config, '--run-root', run,
      '--route', 'autotqft-mock', '--model', 'mock', '--effort', '', '--no-tmux-check',
      '--dsh-patch', join(import.meta.dirname, 'fixtures/mock-files.patch.yml'), 'Preserve the next review.'],
    { env, timeout: 120000 })
    expect(JSON.parse(readFileSync(join(run, 'pending.json'), 'utf8')).reason).toContain('next review')
    expect(existsSync(join(run, 'delivered.json'))).toBe(false)
    expect(readFileSync(calls, 'utf8')).toBe('x')
  } finally { vi.unstubAllEnvs(); rmSync(root, { recursive: true, force: true }) }
}, 150000)

it.each(['plain', 'pause', 'working', 'remote-handoff', 'remote-handoff-after-access', 'time-renewal', 'time-expiry'])('re-enters actual native file research after a %s return', async (mode) => {
  const python = process.env.AUTOTQFT_PYTHON
  if (!python || !process.env.AUTOTQFT_DSH_BIN) throw new Error('Set the qualified local Python and pinned DSH runtime.')
  const checkout = resolve(import.meta.dirname, '../../../../..')
  const root = realpathSync(mkdtempSync(join(tmpdir(), 'autotqft-files-reentry-')))
  const input = join(root, 'input.txt'); writeFileSync(input, 'selected original')
  const env = { ...process.env, AUTOTQFT_PYTHON: python, AUTOTQFT_WORK: root,
    AUTOTQFT_MOCK_FILES_INPUT: input, PYTHONPATH: join(checkout, 'prototype'), PYTHONDONTWRITEBYTECODE: '1' }
  const script = `
import json, os, pathlib, subprocess, sys, time
from unittest.mock import patch
from autotqft.execution import local
from autotqft.realization import research_host, research_invocation
root, node, launcher, overlay, mode = sys.argv[1:]
root = pathlib.Path(root)
after_access_failure = mode == 'remote-handoff-after-access'
remote_handoff = mode.startswith('remote-handoff')
time_expiry = mode == 'time-expiry'
time_renewal = mode in ('time-renewal', 'time-expiry')
resumed_ordinal = 3 if after_access_failure else 2
if remote_handoff or time_renewal: mode = 'working'
pool = local.configure(root/'execution', memory_bytes=536870912, threads=2)
visits, outcomes, preparations = [], [], {}
def launch(program, grants, run, **options):
    visits.append(time.time())
    env = dict(os.environ)
    if mode == 'working':
        env['AUTOTQFT_MOCK_FILES_CONTEXT'] = 'working'
    if len(visits) == 1:
        env['AUTOTQFT_MOCK_FILES_RETURN'] = mode
    else:
        env.pop('AUTOTQFT_MOCK_FILES_RETURN', None)
    command = [node, launcher, '--program', program, '--file-config', str(grants),
        '--run-root', str(run), '--route', 'autotqft-mock', '--model', 'mock',
        '--effort', '', '--no-tmux-check', '--dsh-patch', overlay, options['prompt']]
    if options.get('resume'):
        command += ['--resume-run', str(options['resume'])]
    with (root/(run.name+'.log')).open('w') as log:
        return subprocess.run(command, env=env, stdout=log, stderr=log, check=False).returncode
runtime = {'read_paths': [str(root/'input.txt')],
    'runtime_paths': [sys.prefix, sys.base_prefix], 'python': sys.executable, 'pool': str(pool),
    'environment': {'PYTHONPATH': '', 'PATH': '/usr/bin:/bin'}, 'review_interval_seconds': .02}
if remote_handoff:
    workspace = root/'remote-science'; workspace.mkdir()
    owner = root/'owner.json'
    owner.write_text(json.dumps(dict(runtime, workspace=str(workspace))))
    route = [sys.executable, '-B', str(research_host.REPO/'integrations/dsh/research_files.py'), str(owner)]
    if after_access_failure:
        transport = root/'transport.py'
        transport.write_text('import os, pathlib, sys\\n'
            'if pathlib.Path(__file__).with_name("route-unavailable").exists():\\n'
            '    print("Transport unavailable", file=sys.stderr); sys.exit(255)\\n'
            'os.execv(sys.executable, [sys.executable, *sys.argv[1:]])\\n')
        route.insert(2, str(transport))
    runtime['remote'] = dict(workspace=str(workspace), read_paths=[str(root/'input.txt')], command=route)
host = research_host.Host(runtime, launch=launch)
if time_renewal:
    allocation = dict(started_at=time.time(), deadline=time.time()+3600, previous_deadlines=[])
    host.time_allocation = allocation
    clock = [time.time()]
def step():
    if time_renewal and len(outcomes) == 1:
        host.time_allocation = dict(allocation, deadline=allocation['deadline']+3600,
                                    previous_deadlines=[allocation['deadline']])
    if remote_handoff and len(outcomes) == 1:
        previous = root/'hosts/numerical-0001'
        if after_access_failure:
            marker = root/'route-unavailable'; marker.touch()
            try:
                failed = host._files_role(root, 'numerical', [], 'Continue original research.')
            finally:
                marker.unlink()
            assert failed['status'] == 'research_pending' and not failed['inference_attempted'], failed
            assert failed['host'] == str(previous) and len(visits) == 1, (failed, visits)
            assert not (root/'hosts/numerical-0002').exists()
            preparations['failed'] = (root/'numerical-0002-grants.json').read_bytes()
        original_path = root/'numerical-0001-grants.json'
        original = original_path.read_bytes()
        grants = json.loads(original)
        changed_route = [route[0], '-u', *route[1:]]
        grants['remote']['command'] = changed_route
        for reason in ('unapproved-route', 'changed-inputs'):
            if reason == 'changed-inputs':
                grants['remote']['previous_commands'] = [route]
                grants['remote']['read_paths'] = []
            config = root/(reason+'.json'); config.write_text(json.dumps(grants))
            refused = subprocess.run([node, launcher, '--program', 'research-files',
                '--file-config', str(config), '--run-root', str(root/reason),
                '--resume-run', str(previous), '--route', 'autotqft-mock', '--model', 'mock',
                '--effort', '', '--no-tmux-check', '--dsh-patch', overlay, 'Continue current research.'],
                env=os.environ, capture_output=True, text=True)
            assert refused.returncode == 2 and 'same workspace and execution/read grants' in refused.stderr, refused.stderr
            assert not (root/reason/'native-session.json').exists()
        host.runtime['remote'] = dict(runtime['remote'], command=changed_route, previous_commands=[route])
        assert original_path.read_bytes() == original
    result = host._files_role(root, 'numerical', [], 'Exercise ordinary file continuation.')
    outcomes.append(result)
    if time_expiry and len(outcomes) == 1:
        clock[0] = allocation['deadline']
    return result
with research_invocation.exclusive(root):
    if time_expiry:
        with patch.object(research_invocation.time, 'time', side_effect=lambda: clock[0]):
            expired = research_invocation.supervise(step, root/'continuation.json',
                                                    admit_before=allocation['deadline'])
            assert expired['status'] == 'research_allocation_expired', expired
            assert expired['stage'] == 'numerical' and expired['pending'] == outcomes[0], expired
            assert len(visits) == 1, visits
            result = research_invocation.supervise(step, root/'continuation.json',
                                                   admit_before=allocation['deadline']+3600)
    else:
        result = research_invocation.supervise(step, root/'continuation.json')
assert result['status'] == 'delivered', (result, [(p.name, p.read_text()[-8000:]) for p in root.glob('*.log')])
assert len(visits) == 2, visits
assert outcomes[0]['status'] == 'research_pending', outcomes
assert visits[1] >= outcomes[0]['review_at']
assert len([p for p in (pool/'jobs').iterdir() if p.is_dir()]) == 1
assert (root/('remote-science' if remote_handoff else 'numerical')/'observation.txt').read_text() == 'read selected original; authentication absent'
assert not (root/'hosts/numerical-0001/delivered.json').exists()
if mode == 'plain':
    assert 'I will review the calculation later.' in (root/'numerical-0001.log').read_text()
first, second = [json.loads((root/f'hosts/numerical-{i:04d}/native-session.json').read_text()) for i in (1,resumed_ordinal)]
assert first['session_id'] == second['session_id']
assert second['start_seq'] >= first['end_seq'] > 0
homes = [json.loads((root/f'hosts/numerical-{i:04d}/launch.json').read_text())['dsh_home'] for i in (1,resumed_ordinal)]
assert homes[0] == homes[1]
assert not (root/f'hosts/numerical-{resumed_ordinal:04d}/dsh-home').exists()
if time_renewal:
    first_grants = json.loads((root/'numerical-0001-grants.json').read_bytes())
    second_grants = json.loads((root/'numerical-0002-grants.json').read_bytes())
    assert first_grants['time_allocation'] == allocation
    assert second_grants['time_allocation'] == host.time_allocation
if remote_handoff:
    first_grants = json.loads((root/'numerical-0001-grants.json').read_bytes())
    second_grants = json.loads((root/f'numerical-{resumed_ordinal:04d}-grants.json').read_bytes())
    assert first_grants['remote']['command'] == route
    assert 'previous_commands' not in first_grants['remote']
    assert second_grants['remote']['previous_commands'] == [route]
    assert json.loads(owner.read_bytes())['workspace'] == str(workspace)
    if after_access_failure:
        assert (root/'numerical-0002-grants.json').read_bytes() == preparations['failed']
        assert not (root/'hosts/numerical-0002').exists()
if mode == 'working':
    # A new read grant must not smuggle prior role context across an input change.
    grants = json.loads((root/f'numerical-{resumed_ordinal:04d}-grants.json').read_text())
    grants['read_paths'] = []
    changed = root/'changed-grants.json'; changed.write_text(json.dumps(grants))
    invalid = subprocess.run([node, launcher, '--program', 'research-files', '--file-config', str(changed),
        '--run-root', str(root/'refused'), '--resume-run', str(root/'hosts/numerical-0001'),
        '--route', 'autotqft-mock', '--model', 'mock', '--effort', '', '--no-tmux-check',
        '--dsh-patch', overlay, 'Continue current research.'], env=os.environ, capture_output=True, text=True)
    assert invalid.returncode == 2 and 'same workspace and execution/read grants' in invalid.stderr, invalid.stderr
    assert not (root/'refused/native-session.json').exists()
print(json.dumps({'statuses': [r['status'] for r in outcomes], 'native_return':
    json.loads((root/'hosts/numerical-0001/turn.json').read_text())['kind']}))
`
  try {
    const { stdout } = await promisify(execFile)(python, ['-B', '-c', script, root, process.execPath,
      join(checkout, 'integrations/dsh/packages/bundle/lib/launch.js'),
      join(import.meta.dirname, 'fixtures/mock-files.patch.yml'), mode], { env, timeout: 120000 })
    expect(JSON.parse(stdout).statuses).toEqual(['research_pending', 'delivered'])
  } finally { rmSync(root, { recursive: true, force: true }) }
}, 150000)
