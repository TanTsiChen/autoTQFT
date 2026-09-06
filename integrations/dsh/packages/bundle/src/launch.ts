/**
 * Launcher for autoTQFT sessions on dsh. It prepares a fresh Harness home
 * with the selected profile (bundle installed, startup-only patches, relay
 * routes from environment variable names only), a fresh run root, and an
 * empty scratch workspace, then execs `dsh`.
 *
 * Modes:
 * - `run` (default): `dsh --profile autotqft-run "<task>"`, the accounted
 *   one-shot surface; refuses outside `tmux` unless `--no-tmux-check`.
 * - `web`: `dsh --profile autotqft-web --no-open --port N`, the browser
 *   surface with the `autotqft` agent preset, the scratch workspace
 *   pre-registered, and validation behind approval; nothing is accounted.
 *
 * Usage: node lib/launch.js [--mode run|web] --program <name> --run-root <dir>
 *        [--route r] [--model m] [--effort e] [--port n] [--retained-roots a:b]
 *        [--identity-budget seconds] [--slots n] [--allocation f.json] [--s1-task] [--dsh-patch f.yml]
 *        [--keep-home] [--dsh-home d] [--no-tmux-check] "<task>"
 *
 * `--slots n` is the run's proposal budget (default 4 in run mode, the S1
 * calibration count); `--s1-task` sends the frozen S1 request bytes owned by
 * `autotqft.search.finite_symmetry_task` as the task (the byte-equality
 * control, FR-7); `--dsh-patch` adds one dsh `--patch` overlay (a keyless
 * scripted model for smokes, or a deliberate drift probe).
 * Environment (names only, from .autotqft/env.local): AUTOTQFT_PYTHON,
 * AUTOTQFT_WORK, AUTOTQFT_DSH_BIN (optional), relay route variables named below.
 * @module @autotqft/dsh-bundle/launch
 */

import { spawnSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { cpSync, existsSync, mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

interface Args {
  mode: 'run' | 'web'
  program: string
  runRoot: string
  route: string
  model: string
  effort: string
  port: string
  retainedRoots: string
  identityBudget: string
  keepHome: boolean
  dshHome: string
  task: string
  noTmuxCheck: boolean
  slots: string
  allocation: string
  s1Task: boolean
  dshPatch: string
}

const DSH_VERSION = '0.1.2-rc.1'
const WEB_APP = `@deepseek-ai/dsh-web-app@${DSH_VERSION}`

function parse(argv: string[]): Args {
  const out: Args = {
    mode: 'run', program: 'finite-symmetry', runRoot: '', route: process.env.AUTOTQFT_DSH_ROUTE ?? 'relay-anthropic',
    model: process.env.AUTOTQFT_DSH_MODEL ?? '', effort: process.env.AUTOTQFT_DSH_EFFORT ?? '', port: '3080',
    retainedRoots: process.env.AUTOTQFT_RETAINED_ROOTS ?? '', identityBudget: process.env.AUTOTQFT_IDENTITY_WALL_SECONDS ?? '', keepHome: false, dshHome: '', task: '', noTmuxCheck: false,
    slots: process.env.AUTOTQFT_SLOTS ?? '', allocation: process.env.AUTOTQFT_ALLOCATION ?? '', s1Task: false, dshPatch: '',
  }
  const rest: string[] = []
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i]
    const next = (): string => { const v = argv[++i]; if (v === undefined) throw new Error(`missing value for ${a}`); return v }
    if (a === '--mode') { const m = next(); if (m !== 'run' && m !== 'web') throw new Error('--mode must be run or web'); out.mode = m }
    else if (a === '--program') out.program = next()
    else if (a === '--run-root') out.runRoot = next()
    else if (a === '--route') out.route = next()
    else if (a === '--model') out.model = next()
    else if (a === '--effort') out.effort = next()
    else if (a === '--port') out.port = next()
    else if (a === '--retained-roots') out.retainedRoots = next()
    else if (a === '--identity-budget') out.identityBudget = next()
    else if (a === '--keep-home') out.keepHome = true
    else if (a === '--dsh-home') out.dshHome = next()
    else if (a === '--no-tmux-check') out.noTmuxCheck = true
    else if (a === '--slots') out.slots = next()
    else if (a === '--allocation') out.allocation = next()
    else if (a === '--s1-task') out.s1Task = true
    else if (a === '--dsh-patch') out.dshPatch = next()
    else rest.push(a)
  }
  out.task = rest.join(' ')
  return out
}

/** Reasoning levels a relay route advertises for a hand-declared model; the wire spelling equals the level. */
const REASONING_EFFORTS = { low: 'low', medium: 'medium', high: 'high' }

/**
 * Relay routes from environment variable names only. A hand-declared route
 * with an explicitly empty `models` list makes dsh refuse the whole
 * `llm-pi-ai` section without a diagnostic, so a route is emitted only when
 * it has at least one model: the selected model always joins its route, and
 * `AUTOTQFT_ANTHROPIC_MODEL` / `AUTOTQFT_CODEX_MODEL` seed the others.
 */
function routes(selectedRoute: string, selectedModel: string): Record<string, { models: Array<Record<string, unknown>> } & Record<string, unknown>> {
  const providers: Record<string, { models: Array<Record<string, unknown>> } & Record<string, unknown>> = {}
  const anthropicBase = process.env.ANTHROPIC_BASE_URL
  const anthropicModel = process.env.AUTOTQFT_ANTHROPIC_MODEL ?? ''
  if (anthropicBase !== undefined && anthropicBase !== '') {
    const models: Array<Record<string, unknown>> = anthropicModel === '' ? [] : [{ id: anthropicModel }]
    providers['relay-anthropic'] = { displayName: 'Relay (Anthropic protocol)', apiKeyEnv: 'ANTHROPIC_AUTH_TOKEN', api: 'anthropic-messages', baseURL: anthropicBase, models }
  }
  // The OpenAI-compatible relay speaks the Responses protocol at <base>/responses.
  const openaiBase = process.env.AUTOTQFT_CODEX_BASE_URL ?? process.env.OPENAI_BASE_URL
  const openaiModel = process.env.AUTOTQFT_CODEX_MODEL ?? ''
  if (openaiBase !== undefined && openaiBase !== '') {
    const models: Array<Record<string, unknown>> = openaiModel === '' ? [] : [{ id: openaiModel, reasoningEfforts: REASONING_EFFORTS }]
    providers['relay-openai'] = { displayName: 'Relay (OpenAI Responses)', apiKeyEnv: 'OPENAI_API_KEY', api: 'openai-responses', baseURL: openaiBase, models }
  }
  const selected = providers[selectedRoute]
  if (selected !== undefined && !selected.models.some(m => m.id === selectedModel)) {
    selected.models.push(selectedRoute === 'relay-openai' ? { id: selectedModel, reasoningEfforts: REASONING_EFFORTS } : { id: selectedModel })
  }
  for (const [route, provider] of Object.entries(providers)) {
    if (provider.models.length === 0) delete providers[route]
  }
  return providers
}

function installProfile(dsh: string, profile: string, packages: string[], env: NodeJS.ProcessEnv, cwd: string, dshHome: string, patchSource: string): string {
  const profileDir = join(dshHome, 'profiles', profile)
  const add = spawnSync(dsh, ['plugin', '--profile', profile, 'add', ...packages], { env, stdio: 'inherit', cwd })
  if (add.status !== 0) throw new Error(`autotqft: dsh plugin add failed for profile ${profile}`)
  const manifestPath = join(profileDir, 'package.json')
  const manifest = JSON.parse(readFileSync(manifestPath, 'utf8')) as { dsh: { profile: { bundles: string[]; patchReload?: string } } }
  manifest.dsh.profile.patchReload = 'startup'
  // Patch order: base, then the web surface when present, then ours; the
  // profile patch comes last by construction.
  const order = ['@deepseek-ai/dsh-base', '@deepseek-ai/dsh-web-app', '@autotqft/dsh-bundle']
  manifest.dsh.profile.bundles = [...manifest.dsh.profile.bundles].sort((a, b) => order.indexOf(a) - order.indexOf(b))
  writeFileSync(manifestPath, JSON.stringify(manifest, null, 2) + '\n')
  writeFileSync(join(profileDir, 'cordis.patch.yml'), readFileSync(patchSource))
  return profileDir
}

function copySkills(checkout: string, dshHome: string): void {
  // Program skills live in the repository's .agents/skills; the scratch
  // workspace cannot see them, so copy the program-* skills into the home's
  // user skill root (rank 400). Never link the repository itself.
  const skillsSource = resolve(checkout, '.agents', 'skills')
  const skillsTarget = join(dshHome, 'skills')
  mkdirSync(skillsTarget, { recursive: true })
  for (const entry of readdirSync(skillsSource, { withFileTypes: true })) {
    if (entry.isDirectory() && entry.name.startsWith('program-')) cpSync(join(skillsSource, entry.name), join(skillsTarget, entry.name), { recursive: true })
  }
}

/** The frozen S1 request bytes, printed by the live-core task module of the checkout. */
function frozenS1Task(python: string, checkout: string): string {
  const printed = spawnSync(python, ['-B', '-m', 'autotqft.search.finite_symmetry_task'], {
    env: { ...process.env, PYTHONPATH: join(checkout, 'prototype'), PYTHONDONTWRITEBYTECODE: '1' }, cwd: checkout, encoding: 'utf8',
  })
  if (printed.status !== 0 || printed.stdout === '') throw new Error(`autotqft-run: the frozen S1 task could not be read: ${printed.stderr.trim()}`)
  return printed.stdout
}

function main(): number {
  const args = parse(process.argv.slice(2))
  if (args.mode === 'run' && args.s1Task && args.task.trim() !== '') { console.error('autotqft-run: --s1-task replaces the task text; pass one or the other'); return 2 }
  if (args.mode === 'run' && args.task.trim() === '' && !args.s1Task) { console.error('autotqft-run: a task is required (or --s1-task)'); return 2 }
  if (args.slots !== '' && !/^[1-9][0-9]*$/.test(args.slots)) { console.error('autotqft-run: --slots must be a positive integer'); return 2 }
  if (args.dshPatch !== '' && !existsSync(args.dshPatch)) { console.error(`autotqft-run: --dsh-patch file not found: ${args.dshPatch}`); return 2 }
  if (args.allocation !== '' && !existsSync(args.allocation)) { console.error(`autotqft-run: --allocation file not found: ${args.allocation}`); return 2 }
  if (args.runRoot === '') { console.error('autotqft-run: --run-root is required'); return 2 }
  if (args.model === '') { console.error('autotqft-run: --model or AUTOTQFT_DSH_MODEL is required'); return 2 }
  if (args.mode === 'run' && !args.noTmuxCheck && (process.env.TMUX ?? '') === '') { console.error('autotqft-run: refusing to run outside a tmux session (pass --no-tmux-check for a bounded local probe)'); return 2 }
  const python = process.env.AUTOTQFT_PYTHON ?? ''
  const work = process.env.AUTOTQFT_WORK ?? ''
  if (python === '' || work === '') { console.error('autotqft-run: AUTOTQFT_PYTHON and AUTOTQFT_WORK must be set (source .autotqft/env.local)'); return 2 }
  const here = dirname(fileURLToPath(import.meta.url))
  const bundleDir = resolve(here, '..')
  const checkout = resolve(bundleDir, '..', '..', '..', '..')
  const integration = resolve(checkout, 'integrations', 'dsh')
  const dsh = process.env.AUTOTQFT_DSH_BIN ?? resolve(integration, 'node_modules', '.bin', 'dsh')
  if (!existsSync(dsh)) { console.error(`autotqft-run: dsh executable not found at ${dsh}`); return 2 }
  const runRoot = resolve(args.runRoot)
  if (existsSync(runRoot)) { console.error(`autotqft-run: run root must be fresh: ${runRoot}`); return 2 }
  if (args.mode === 'run' && args.s1Task) {
    if (args.program !== 'finite-symmetry') { console.error('autotqft-run: --s1-task is the finite-symmetry calibration request'); return 2 }
    try {
      args.task = frozenS1Task(python, checkout)
    } catch (error) {
      console.error(error instanceof Error ? error.message : String(error))
      return 1
    }
  }
  const slots = args.slots !== '' ? args.slots : args.mode === 'run' ? '4' : ''
  const dshPatch = args.dshPatch === '' ? '' : resolve(args.dshPatch)
  const dshHome = args.dshHome !== '' ? resolve(args.dshHome) : join(runRoot, 'dsh-home')
  const workspace = join(runRoot, 'workspace')
  mkdirSync(workspace, { recursive: true })
  mkdirSync(dshHome, { recursive: true })
  const profile = args.mode === 'web' ? 'autotqft-web' : 'autotqft-run'
  const env: NodeJS.ProcessEnv = {
    ...process.env, DSH_HOME: dshHome, DSH_TELEMETRY_DISABLED: '1', AUTOTQFT_CHECKOUT: checkout, AUTOTQFT_RUN_ROOT: runRoot,
    AUTOTQFT_PROGRAM: args.program, AUTOTQFT_DSH_ROUTE: args.route, AUTOTQFT_DSH_MODEL: args.model, AUTOTQFT_DSH_EFFORT: args.effort,
    AUTOTQFT_DSH_PROFILE: profile, AUTOTQFT_WORKSPACE: workspace, AUTOTQFT_TMUX_SESSION: tmuxSessionName(),
    AUTOTQFT_POLICY_MODE: args.mode === 'web' ? 'ask' : 'deny',
  }
  if (slots !== '') env.AUTOTQFT_SLOTS = slots
  else delete env.AUTOTQFT_SLOTS
  if (args.allocation !== '') env.AUTOTQFT_ALLOCATION = resolve(args.allocation)
  else delete env.AUTOTQFT_ALLOCATION
  if (args.retainedRoots !== '') env.AUTOTQFT_RETAINED_ROOTS = args.retainedRoots
  else delete env.AUTOTQFT_RETAINED_ROOTS
  // A declared identity wall budget (seconds) is an operational stop typed as
  // `unresolved` by the worker; unset means no limit.
  if (args.identityBudget !== '') env.AUTOTQFT_IDENTITY_WALL_SECONDS = args.identityBudget
  else delete env.AUTOTQFT_IDENTITY_WALL_SECONDS

  try {
    const packages = args.mode === 'web' ? [WEB_APP, bundleDir] : [bundleDir]
    installProfile(dsh, profile, packages, env, runRoot, dshHome, resolve(integration, 'profiles', `${profile}.cordis.patch.yml`))
  } catch (error) {
    console.error(error instanceof Error ? error.message : String(error))
    return 1
  }
  copySkills(checkout, dshHome)
  if (args.mode === 'web') {
    // The agent preset the browser sessions compose from: tools are the
    // process-wide autotqft_* registrations plus skills and todo; no shell,
    // filesystem, web, or delegation rows exist in it.
    cpSync(resolve(integration, 'profiles', 'agent-presets', 'autotqft'), join(dshHome, '.agent-presets', 'autotqft'), { recursive: true })
  }
  const providers = routes(args.route, args.model)
  if (!(args.route in providers)) {
    // A --patch overlay may register the route's adapter itself (a keyless scripted model); otherwise the route must come from the environment.
    if (dshPatch === '') { console.error(`autotqft-run: route ${args.route} has no base URL in the environment`); return 2 }
    console.error(`autotqft-run: route ${args.route} is not an environment relay; expecting the --dsh-patch overlay to register it`)
  }
  const settings: Record<string, unknown> = {
    ...Object.keys(providers).length === 0 ? {} : { 'llm-pi-ai': { providers } },
    'agent-default-model': { provider: args.route, model: args.model, ...args.effort === '' ? {} : { reasoningEffort: args.effort } },
  }
  if (args.mode === 'web') settings['agent-presets'] = { default: 'autotqft' }
  writeFileSync(join(dshHome, 'settings.yaml'), toYaml(settings))
  writeFileSync(join(runRoot, 'launch.json'), JSON.stringify({
    mode: args.mode, profile, program: args.program, route: args.route, model: args.model, reasoning_effort: args.effort === '' ? null : args.effort,
    dsh_home: dshHome, workspace, retained_roots: args.retainedRoots === '' ? null : args.retainedRoots.split(':'),
    port: args.mode === 'web' ? Number(args.port) : null, identity_wall_budget_seconds: args.identityBudget === '' ? null : Number(args.identityBudget), started_utc: new Date().toISOString(), tmux_session: tmuxSessionName() === '' ? null : tmuxSessionName(),
    slots: slots === '' ? null : Number(slots), allocation: args.allocation === '' ? null : resolve(args.allocation), s1_task: args.s1Task, task_sha256: args.mode === 'run' ? createHash('sha256').update(args.task).digest('hex') : null,
    dsh_patch: dshPatch === '' ? null : { path: dshPatch, sha256: createHash('sha256').update(readFileSync(dshPatch)).digest('hex') },
  }, null, 1) + '\n')
  const overlay = dshPatch === '' ? [] : ['--patch', dshPatch]
  const dshArgs = args.mode === 'web'
    ? ['--profile', profile, ...overlay, '--no-open', '--port', args.port]
    : ['--profile', profile, ...overlay, args.task]
  const run = spawnSync(dsh, dshArgs, { env, stdio: 'inherit', cwd: workspace })
  const status = run.status ?? 1
  // The per-run Harness home is scaffolding: once the accounted manifest
  // exists it is deleted so the retained run root holds evidence only.
  if (args.mode === 'run' && !args.keepHome && existsSync(join(runRoot, 'autotqft-dsh-run.json')) && dshHome.startsWith(runRoot)) {
    rmSync(dshHome, { recursive: true, force: true })
  }
  return status
}

/** The enclosing tmux session's name (not the raw `$TMUX` socket path), or '' outside tmux. */
function tmuxSessionName(): string {
  if ((process.env.TMUX ?? '') === '') return ''
  const shown = spawnSync('tmux', ['display-message', '-p', '#S'], { encoding: 'utf8' })
  return shown.status === 0 ? shown.stdout.trim() : 'tmux'
}

function toYaml(value: unknown, indent = 0): string {
  const pad = ' '.repeat(indent)
  if (Array.isArray(value)) {
    if (value.length === 0) return '[]\n'
    return value.map(item => `${pad}- ${toYaml(item, indent + 2).replace(/^\s+/, '')}`).join('')
  }
  if (value !== null && typeof value === 'object') {
    return Object.entries(value as Record<string, unknown>).map(([k, v]) => {
      if (v !== null && typeof v === 'object' && !(Array.isArray(v) && v.length === 0)) return `${pad}${k}:\n${toYaml(v, indent + 2)}`
      return `${pad}${k}: ${toYaml(v, 0)}`
    }).join('')
  }
  return `${JSON.stringify(value)}\n`
}

process.exitCode = main()
