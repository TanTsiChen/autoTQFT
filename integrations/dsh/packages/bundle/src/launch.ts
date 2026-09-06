/**
 * Launcher for accounted runs: prepares a fresh Harness home with the
 * `autotqft-run` profile (bundle installed, startup-only patches, relay
 * routes), a fresh run root, and an empty workspace; refuses to run outside
 * `tmux`; then execs `dsh --profile autotqft-run "<task>"`.
 *
 * Usage: node lib/launch.js --program <name> --run-root <dir> [--route r] [--model m] [--dsh-home d] "<task>"
 * Environment (names only, from .autotqft/env.local): AUTOTQFT_PYTHON,
 * AUTOTQFT_WORK, AUTOTQFT_DSH_BIN (optional), relay route variables named below.
 * @module @autotqft/dsh-bundle/launch
 */

import { spawnSync } from 'node:child_process'
import { cpSync, existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

interface Args { program: string; runRoot: string; route: string; model: string; dshHome: string; task: string; noTmuxCheck: boolean }

function parse(argv: string[]): Args {
  const out: Args = { program: 'finite-symmetry', runRoot: '', route: process.env.AUTOTQFT_DSH_ROUTE ?? 'relay-anthropic', model: process.env.AUTOTQFT_DSH_MODEL ?? '', dshHome: '', task: '', noTmuxCheck: false }
  const rest: string[] = []
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i]
    const next = (): string => { const v = argv[++i]; if (v === undefined) throw new Error(`missing value for ${a}`); return v }
    if (a === '--program') out.program = next()
    else if (a === '--run-root') out.runRoot = next()
    else if (a === '--route') out.route = next()
    else if (a === '--model') out.model = next()
    else if (a === '--dsh-home') out.dshHome = next()
    else if (a === '--no-tmux-check') out.noTmuxCheck = true
    else rest.push(a)
  }
  out.task = rest.join(' ')
  return out
}

function routes(): Record<string, unknown> {
  const providers: Record<string, unknown> = {}
  const anthropicBase = process.env.ANTHROPIC_BASE_URL
  if (anthropicBase !== undefined && anthropicBase !== '') {
    providers['relay-anthropic'] = { displayName: 'Relay (Anthropic protocol)', apiKeyEnv: 'ANTHROPIC_AUTH_TOKEN', api: 'anthropic-messages', baseURL: anthropicBase, models: [] as unknown[] }
  }
  const openaiBase = process.env.AUTOTQFT_CODEX_BASE_URL ?? process.env.OPENAI_BASE_URL
  const openaiModel = process.env.AUTOTQFT_CODEX_MODEL ?? ''
  if (openaiBase !== undefined && openaiBase !== '' && openaiModel !== '') {
    // A hand-declared route needs a non-empty model list or the adapter refuses the whole section.
    providers['relay-openai'] = { displayName: 'Relay (OpenAI completions)', apiKeyEnv: 'OPENAI_API_KEY', api: 'openai-completions', baseURL: openaiBase, models: [{ id: openaiModel }] as unknown[] }
  }
  return providers
}

function main(): number {
  const args = parse(process.argv.slice(2))
  if (args.task.trim() === '') { console.error('autotqft-run: a task is required'); return 2 }
  if (args.runRoot === '') { console.error('autotqft-run: --run-root is required'); return 2 }
  if (args.model === '') { console.error('autotqft-run: --model or AUTOTQFT_DSH_MODEL is required'); return 2 }
  if (!args.noTmuxCheck && (process.env.TMUX ?? '') === '') { console.error('autotqft-run: refusing to run outside a tmux session (pass --no-tmux-check for a bounded local probe)'); return 2 }
  const python = process.env.AUTOTQFT_PYTHON ?? ''
  const work = process.env.AUTOTQFT_WORK ?? ''
  if (python === '' || work === '') { console.error('autotqft-run: AUTOTQFT_PYTHON and AUTOTQFT_WORK must be set (source .autotqft/env.local)'); return 2 }
  const here = dirname(fileURLToPath(import.meta.url))
  const bundleDir = resolve(here, '..')
  const checkout = resolve(bundleDir, '..', '..', '..', '..')
  const dsh = process.env.AUTOTQFT_DSH_BIN ?? resolve(checkout, 'integrations', 'dsh', 'node_modules', '.bin', 'dsh')
  if (!existsSync(dsh)) { console.error(`autotqft-run: dsh executable not found at ${dsh}`); return 2 }
  const runRoot = resolve(args.runRoot)
  if (existsSync(runRoot)) { console.error(`autotqft-run: run root must be fresh: ${runRoot}`); return 2 }
  const dshHome = args.dshHome !== '' ? resolve(args.dshHome) : join(runRoot, 'dsh-home')
  const workspace = join(runRoot, 'workspace')
  mkdirSync(workspace, { recursive: true })
  mkdirSync(dshHome, { recursive: true })
  const env = { ...process.env, DSH_HOME: dshHome, DSH_TELEMETRY_DISABLED: '1', AUTOTQFT_CHECKOUT: checkout, AUTOTQFT_RUN_ROOT: runRoot, AUTOTQFT_PROGRAM: args.program, AUTOTQFT_DSH_ROUTE: args.route, AUTOTQFT_DSH_MODEL: args.model, AUTOTQFT_TMUX_SESSION: process.env.TMUX ?? '' }

  const profileDir = join(dshHome, 'profiles', 'autotqft-run')
  const add = spawnSync(dsh, ['plugin', '--profile', 'autotqft-run', 'add', bundleDir], { env, stdio: 'inherit', cwd: runRoot })
  if (add.status !== 0) { console.error('autotqft-run: dsh plugin add failed'); return 1 }
  const manifestPath = join(profileDir, 'package.json')
  const manifest = JSON.parse(readFileSync(manifestPath, 'utf8')) as { dsh: { profile: { bundles: string[]; patchReload?: string } } }
  manifest.dsh.profile.patchReload = 'startup'
  writeFileSync(manifestPath, JSON.stringify(manifest, null, 2) + '\n')
  writeFileSync(join(profileDir, 'cordis.patch.yml'), readFileSync(resolve(checkout, 'integrations', 'dsh', 'profiles', 'autotqft-run.cordis.patch.yml')))
  // Program skills live in the repository's .agents/skills; the scratch
  // workspace cannot see them, so copy the program-* skills into the home's
  // user skill root (rank 400). Never link the repository itself.
  const skillsSource = resolve(checkout, '.agents', 'skills')
  const skillsTarget = join(dshHome, 'skills')
  mkdirSync(skillsTarget, { recursive: true })
  for (const entry of readdirSync(skillsSource, { withFileTypes: true })) {
    if (entry.isDirectory() && entry.name.startsWith('program-')) cpSync(join(skillsSource, entry.name), join(skillsTarget, entry.name), { recursive: true })
  }
  const providers = routes()
  if (!(args.route in providers)) { console.error(`autotqft-run: route ${args.route} has no base URL in the environment`); return 2 }
  const models = (providers[args.route] as { models: Array<{ id: string }> }).models
  if (!models.some(m => m.id === args.model)) models.push({ id: args.model })
  const settings = { 'llm-pi-ai': { providers }, 'agent-default-model': { provider: args.route, model: args.model } }
  writeFileSync(join(dshHome, 'settings.yaml'), toYaml(settings))
  writeFileSync(join(runRoot, 'launch.json'), JSON.stringify({ program: args.program, route: args.route, model: args.model, dsh_home: dshHome, workspace, started_utc: new Date().toISOString(), tmux: process.env.TMUX ?? null }, null, 1) + '\n')
  const run = spawnSync(dsh, ['--profile', 'autotqft-run', args.task], { env, stdio: 'inherit', cwd: workspace })
  return run.status ?? 1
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
