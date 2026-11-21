/**
 * Launcher for autoTQFT sessions on dsh. It prepares a fresh Harness home
 * with the selected profile (bundle installed, startup-only patches, a locally
 * selected model route), a fresh run root, and an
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
 *        [--route r] [--model m] [--effort e] [--input-modalities auto|text|text,image] [--method-roots a:b]
 *        [--transport t] [--port n] [--retained-roots a:b]
 *        [--identity-budget seconds] [--slots n] [--allocation f.json] [--dsh-patch f.yml]
 *        [--lattice-task prepared-root] (for --program lattice-proposal only)
 *        [--resume-run prior-run] (restore lattice/check context or continue file research)
 *        [--numerical-task original-input --numerical-context retained-run] (numerical recovery only)
 *        [--comparison-task prepared-root] (for --program target-comparison only)
 *        [--check-task prepared-root] (for --program proposal-check only)
 *        [--file-config local-grants.json] (for --program research-files only)
 *        [--research-products durable-root] (lattice/check/comparison outputs, outside invocation)
 *        [--keep-home] [--dsh-home d] [--no-tmux-check] "<task>"
 *
 * `--slots n` optionally bounds total category experiments; omission adds no total count limit.
 * `--dsh-patch` adds one startup overlay (a keyless scripted model for smokes,
 * or a deliberate drift probe). Category runs require an explicit question.
 * Lattice authoring uses its own profile and prepared resources, without
 * category slots/validation budgets or a numerical planning capability.
 * Numerical Study recovery uses original physical inputs and admitted jobs;
 * new numerical research uses the ordinary-file host. Category and proposer
 * context stays outside the numerical resource catalogue.
 * Environment (names only, from .autotqft/env.local): AUTOTQFT_PYTHON,
 * AUTOTQFT_WORK, AUTOTQFT_DSH_BIN / AUTOTQFT_DSH_TRANSPORT (optional), relay route variables named below,
 * AUTOTQFT_CODEX_HOME / CODEX_HOME (optional for the native Codex route).
 * @module @autotqft/dsh-bundle/launch
 */

import { spawnSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { accessSync, constants as fsConstants, cpSync, existsSync, mkdirSync, readFileSync, readdirSync, realpathSync, rmSync, statSync, writeFileSync } from 'node:fs'
import { basename, delimiter, dirname, join, resolve, sep } from 'node:path'
import { constants } from 'node:os'
import { fileURLToPath } from 'node:url'

interface Args {
  mode: 'run' | 'web'
  program: string
  runRoot: string
  route: string
  model: string
  effort: string
  inputModalities: string
  transport: string
  port: string
  retainedRoots: string
  methodRoots: string
  identityBudget: string
  keepHome: boolean
  dshHome: string
  task: string
  noTmuxCheck: boolean
  slots: string
  allocation: string
  dshPatch: string
  latticeTask: string
  researchProducts: string
  resumeRun: string
  numericalTask: string
  numericalContext: string
  comparisonTask: string
  checkTask: string
  operatorRoots: string
  operatorBriefs: string
  fileConfig: string
}

const DSH_VERSION = '0.1.2-rc.1'
const WEB_APP = `@deepseek-ai/dsh-web-app@${DSH_VERSION}`

/** Shared model selection for every scientific role: CLI, local environment, then project defaults. */
export function parse(argv: string[], env: NodeJS.ProcessEnv = process.env): Args {
  const out: Args = {
    mode: 'run', program: 'finite-symmetry', runRoot: '', route: env.AUTOTQFT_DSH_ROUTE ?? 'relay-anthropic',
    model: env.AUTOTQFT_DSH_MODEL ?? 'gpt-6-astra', effort: env.AUTOTQFT_DSH_EFFORT ?? 'max', port: '3080',
    inputModalities: env.AUTOTQFT_DSH_INPUT_MODALITIES ?? 'auto',
    transport: env.AUTOTQFT_DSH_TRANSPORT ?? '',
    retainedRoots: env.AUTOTQFT_RETAINED_ROOTS ?? '', methodRoots: env.AUTOTQFT_METHOD_ROOTS ?? '', identityBudget: env.AUTOTQFT_IDENTITY_WALL_SECONDS ?? '', keepHome: false, dshHome: '', task: '', noTmuxCheck: false,
    slots: env.AUTOTQFT_SLOTS ?? '', allocation: env.AUTOTQFT_ALLOCATION ?? '', dshPatch: '', latticeTask: '', researchProducts: env.AUTOTQFT_RESEARCH_PRODUCTS ?? '', resumeRun: '', numericalTask: '', numericalContext: '', comparisonTask: '', checkTask: '',
    operatorRoots: env.AUTOTQFT_OPERATOR_ROOTS ?? '', operatorBriefs: env.AUTOTQFT_OPERATOR_BRIEFS ?? '',
    fileConfig: '',
  }
  const rest: string[] = []
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i]
    const next = (): string => { const v = argv[++i]; if (v === undefined) throw new Error(`missing value for ${a}`); return v }
    if (a === '--mode') { const m = next(); if (m !== 'run' && m !== 'web') throw new Error('--mode must be run or web'); out.mode = m }
    else if (a === '--program') out.program = next()
    else if (a === '--file-config') out.fileConfig = next()
    else if (a === '--run-root') out.runRoot = next()
    else if (a === '--route') out.route = next()
    else if (a === '--model') out.model = next()
    else if (a === '--effort') out.effort = next()
    else if (a === '--input-modalities') out.inputModalities = next()
    else if (a === '--transport') out.transport = next()
    else if (a === '--port') out.port = next()
    else if (a === '--retained-roots') out.retainedRoots = next()
    else if (a === '--method-roots') out.methodRoots = next()
    else if (a === '--identity-budget') out.identityBudget = next()
    else if (a === '--keep-home') out.keepHome = true
    else if (a === '--dsh-home') out.dshHome = next()
    else if (a === '--no-tmux-check') out.noTmuxCheck = true
    else if (a === '--slots') out.slots = next()
    else if (a === '--allocation') out.allocation = next()
    else if (a === '--s1-task') throw new Error('--s1-task is retired; supply a new explicit category question')
    else if (a === '--dsh-patch') out.dshPatch = next()
    else if (a === '--lattice-task') out.latticeTask = next()
    else if (a === '--research-products') out.researchProducts = next()
    else if (a === '--resume-run') out.resumeRun = next()
    else if (a === '--numerical-task') out.numericalTask = next()
    else if (a === '--numerical-context') out.numericalContext = next()
    else if (a === '--comparison-task') out.comparisonTask = next()
    else if (a === '--check-task') out.checkTask = next()
    else if (a === '--operator-roots') out.operatorRoots = next()
    else if (a === '--operator-briefs') out.operatorBriefs = next()
    else rest.push(a)
  }
  out.task = rest.join(' ')
  if (!['', 'auto', 'sse', 'websocket', 'websocket-cached'].includes(out.transport)) {
    throw new Error('--transport / AUTOTQFT_DSH_TRANSPORT must be empty, auto, sse, websocket or websocket-cached')
  }
  if (!['auto', 'text', 'text,image'].includes(out.inputModalities)) {
    throw new Error('--input-modalities / AUTOTQFT_DSH_INPUT_MODALITIES must be auto, text or text,image')
  }
  return out
}

/** Reasoning levels a relay route advertises for a hand-declared model; the wire spelling equals the level. */
const REASONING_EFFORTS = { low: 'low', medium: 'medium', high: 'high' }

/**
 * Native Codex or relay routes selected locally. A hand-declared relay route
 * with an explicitly empty `models` list makes dsh refuse the whole
 * `llm-pi-ai` section without a diagnostic, so a route is emitted only when
 * it has at least one model: the selected model always joins its route, and
 * `AUTOTQFT_ANTHROPIC_MODEL` / `AUTOTQFT_CODEX_MODEL` seed the others.
 */
export function routes(selectedRoute: string, selectedModel: string, effort = '', transport = '', inputModalities = 'auto'): Record<string, { models: Array<Record<string, unknown>> } & Record<string, unknown>> {
  // A hand-declared model missing from the installed catalogue otherwise
  // defaults to text-only in pi-ai and DSH omits image attachments. Declare the
  // project model's capability; other models inherit their catalogue unless
  // the operator explicitly supplies the selected model's modalities.
  const modalities = inputModalities === 'auto' ? selectedModel === 'gpt-6-astra' ? 'text,image' : '' : inputModalities
  const input = modalities === '' ? {} : { input: modalities.split(',') }
  // Keep the installed provider's official endpoint, protocol and OAuth. Model
  // selection remains local; no relay settings or credential values are copied.
  if (selectedRoute === 'openai-codex') return {
    'openai-codex': { ...transport === '' ? {} : { transport }, models: [{ id: selectedModel, ...input, ...effort === '' ? {} : { reasoningEfforts: { [effort]: effort } } }] },
  }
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
  if (selected !== undefined && transport !== '') selected.transport = transport
  if (selected !== undefined && !selected.models.some(m => m.id === selectedModel)) {
    selected.models.push(selectedRoute === 'relay-openai' ? { id: selectedModel, reasoningEfforts: REASONING_EFFORTS } : { id: selectedModel })
  }
  if (selected !== undefined) Object.assign(selected.models.find(m => m.id === selectedModel)!, input)
  if (selectedRoute === 'relay-openai' && effort !== '' && selected !== undefined) {
    // Preserve the requested wire value, including a local model's additional
    // levels. Provider rejection is an error, never a request to lower effort.
    selected.models.find(m => m.id === selectedModel)!.reasoningEfforts = { ...REASONING_EFFORTS, [effort]: effort }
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

export function copySkills(checkout: string, dshHome: string, program: string): void {
  // Program skills live in the repository's .agents/skills; the scratch
  // workspace cannot see them. Copy only the selected role; category free
  // exploration retains its category skills, not realization or operator instructions.
  const skillsSource = resolve(checkout, '.agents', 'skills')
  const skillsTarget = join(dshHome, 'skills')
  mkdirSync(skillsTarget, { recursive: true })
  for (const entry of readdirSync(skillsSource, { withFileTypes: true })) {
    const selected = program === 'free-exploration'
      ? entry.name.startsWith('program-') && !['program-lattice-proposal', 'program-numerical-study', 'program-target-comparison', 'program-proposal-check', 'program-operator'].includes(entry.name)
      : entry.name === `program-${program}`
    if (entry.isDirectory() && selected) cpSync(join(skillsSource, entry.name), join(skillsTarget, entry.name), { recursive: true })
  }
}

function main(): number {
  const args = parse(process.argv.slice(2))
  const lattice = args.program === 'lattice-proposal'
  const numerical = args.program === 'numerical-study'
  const comparison = args.program === 'target-comparison'
  const checking = args.program === 'proposal-check'
  const operating = args.program === 'operator'
  const files = args.program === 'research-files'
  if (files && (args.mode !== 'run' || args.fileConfig === '' || args.task.trim() === '' || args.slots !== '' || args.allocation !== '')) {
    console.error('research-files needs --mode run, --file-config and an explicit research task; category controls do not apply'); return 2
  }
  if (!files && args.fileConfig !== '') { console.error('--file-config is only for research-files'); return 2 }
  if (operating && (args.mode !== 'web' || args.operatorRoots === '' || args.task.trim() !== '' || args.slots !== '' || args.allocation !== '' || args.retainedRoots !== '')) {
    console.error('operator needs --mode web and --operator-roots (or AUTOTQFT_OPERATOR_ROOTS); task text, category slots, allocation and retained roots do not apply'); return 2
  }
  // An inherited AUTOTQFT_OPERATOR_ROOTS is ignored by other roles; an explicit flag is a mistake.
  if (!operating && args.operatorRoots !== '' && process.env.AUTOTQFT_OPERATOR_ROOTS !== args.operatorRoots) { console.error('--operator-roots is only for --program operator'); return 2 }
  const separateRole = lattice || numerical || comparison || checking || files
  if (args.resumeRun !== '') {
    if (!files && ((!lattice && !checking) || args.mode !== 'run' || args.task.trim() !== '')) {
      console.error('--resume-run restores an interrupted lattice-proposal or proposal-check task; do not supply a new task message'); return 2
    }
    if (lattice && args.latticeTask === '') args.latticeTask = join(resolve(args.resumeRun), 'lattice', 'inputs')
    if (checking && args.checkTask === '') args.checkTask = join(resolve(args.resumeRun), 'checks', 'inputs')
    if (!files) args.task = 'Continue the unfinished task after the connection interruption. Your original conversation, tool records, resource identifiers and drafts are restored. Completed calculations and checks remain available; do not repeat them solely because the connection failed. The original scientific scope and remaining allocation are unchanged.'
  }
  if (checking && (args.mode !== 'run' || args.checkTask === '' || (args.resumeRun === '' && args.task.trim() !== '') || args.slots !== '' || args.allocation !== '')) {
    console.error('proposal-check needs --mode run and --check-task; free-form task text and category controls are not accepted'); return 2
  }
  if (!checking && args.checkTask !== '') { console.error('--check-task is only for proposal-check'); return 2 }
  if (checking && args.resumeRun === '') args.task = 'Read the program-proposal-check skill and the bound check request. Independently select and develop checks for the actual claims, run useful controls, retain failures and limitations, and freeze a scoped report. Your report and generated checker require separate qualification.'
  if (lattice && (args.mode !== 'run' || args.latticeTask === '' || args.slots !== '' || args.allocation !== '')) {
    console.error('lattice-proposal needs --mode run and --lattice-task; category slots and allocation do not apply'); return 2
  }
  if (!lattice && args.latticeTask !== '') { console.error('--lattice-task is only for lattice-proposal'); return 2 }
  if (numerical && (args.mode !== 'run' || args.numericalTask === '' || args.numericalContext === '' || args.task.trim() !== '' || args.slots !== '' || args.allocation !== '')) {
    console.error('Fresh Study research is retired. numerical-study requires --mode run, the original --numerical-task and --numerical-context for recovery; new research uses ordinary physical files.'); return 2
  }
  if (!numerical && args.numericalTask !== '') { console.error('--numerical-task is only for numerical-study'); return 2 }
  if (!numerical && args.numericalContext !== '') { console.error('--numerical-context is only for numerical-study'); return 2 }
  if (comparison && (args.mode !== 'run' || args.comparisonTask === '' || args.task.trim() !== '' || args.slots !== '' || args.allocation !== '')) {
    console.error('target-comparison needs --mode run and --comparison-task; free-form task text and category controls are not accepted'); return 2
  }
  if (!comparison && args.comparisonTask !== '') { console.error('--comparison-task is only for target-comparison'); return 2 }
  if (numerical) args.task = 'Follow the program-numerical-study recovery skill. Inspect and collect the original admitted jobs, preserve their scientific evidence and operational nonresults, and retain an analysis or pause. Do not create a new Study or prescribe new computations through this recovery entry.'
  if (comparison) args.task = 'Read the program-target-comparison skill and prepared resources. Compare the frozen numerical evidence with the target under explicit assumptions, preserve alternatives and limitations, and freeze a separate assessment.'
  if (args.mode === 'run' && args.task.trim() === '') { console.error('autotqft-run: an explicit task is required'); return 2 }
  if (args.slots !== '' && !/^[1-9][0-9]*$/.test(args.slots)) { console.error('autotqft-run: --slots must be a positive integer'); return 2 }
  if (args.dshPatch !== '' && !existsSync(args.dshPatch)) { console.error(`autotqft-run: --dsh-patch file not found: ${args.dshPatch}`); return 2 }
  if (args.allocation !== '' && !existsSync(args.allocation)) { console.error(`autotqft-run: --allocation file not found: ${args.allocation}`); return 2 }
  if (args.runRoot === '') { console.error('autotqft-run: --run-root is required'); return 2 }
  if (args.model.trim() === '') { console.error('autotqft-run: selected model must be nonempty; set --model or remove an empty local override'); return 2 }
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
  const requestedResume = args.resumeRun === '' ? null : resolve(args.resumeRun)
  if (requestedResume !== null && !files) {
    const selected = spawnSync(python, ['-B', '-c',
      'import sys\nfrom autotqft.realization.research_host import worker_resume_context\n' +
      'print(worker_resume_context(sys.argv[1], sys.argv[2], extra_outputs=[sys.argv[3]] if sys.argv[3] else []))',
      requestedResume, runRoot, args.dshHome === '' ? '' : resolve(args.dshHome)], {
      cwd: checkout, env: { ...process.env, PYTHONPATH: join(checkout, 'prototype') }, encoding: 'utf8',
    })
    if (selected.status !== 0) { console.error(selected.error?.message ?? selected.stderr); return 2 }
    args.resumeRun = selected.stdout.trim()
  }
  const slots = separateRole ? '' : args.slots
  const dshPatch = args.dshPatch === '' ? '' : resolve(args.dshPatch)
  const fileContext = files && args.resumeRun !== '' ? fileResume(args.resumeRun) : undefined
  const dshHome = args.dshHome !== '' ? resolve(args.dshHome) : fileContext?.home ?? join(runRoot, 'dsh-home')
  if (fileContext && realpathSync(dshHome) !== fileContext.home) {
    console.error('Continue file research in its original native home.'); return 2
  }
  if (separateRole && !fileContext && existsSync(dshHome)) { console.error('separate roles require a fresh DSH home'); return 2 }
  if (args.resumeRun !== '') {
    const check = spawnSync(python, ['-B', '-c',
      'import sys\nfrom autotqft.realization.research_invocation import check_invocation_root\n' +
      'check_invocation_root(sys.argv[1], context=sys.argv[2], extra_outputs=[sys.argv[3]] if sys.argv[3] else [])',
      runRoot, resolve(args.resumeRun), files ? '' : dshHome], {
      cwd: checkout, env: { ...process.env, PYTHONPATH: join(checkout, 'prototype') }, encoding: 'utf8',
    })
    if (check.status !== 0) { console.error(check.error?.message ?? check.stderr); return 2 }
  }
  if (numerical) {
    // The host writes workspace/home files before starting its worker. Use the
    // same owner check here, without loading states or duplicating it in JS.
    const check = spawnSync(python, ['-B', '-c',
      'import sys\nfrom autotqft.realization.numerical_program import check_invocation_root\n' +
      'check_invocation_root(sys.argv[1], sys.argv[2], execution=sys.argv[3] or None, context=sys.argv[4] or None, extra_outputs=[sys.argv[5]])',
      runRoot, resolve(args.numericalTask), process.env.AUTOTQFT_NUMERICAL_EXECUTION ?? '',
      args.numericalContext === '' ? '' : resolve(args.numericalContext), dshHome], {
      cwd: checkout, env: { ...process.env, PYTHONPATH: join(checkout, 'prototype') }, encoding: 'utf8',
    })
    if (check.status !== 0) { console.error(check.error?.message ?? check.stderr); return 2 }
  }
  // Scientific work survives a host invocation. Its existing directory and
  // read grants are operator configuration, not another scientific contract.
  const fileGrants = files ? prepareFileGrants(args.fileConfig, runRoot, dshHome) : undefined
  if (fileContext) {
    // The common execution owner also checks episode-level runtime continuity.
    // Transport authorization is operator configuration, never a model tool.
    const check = spawnSync(python, ['-B', '-m', 'autotqft.execution.grants'], {
      cwd: checkout, env: { ...process.env, PYTHONPATH: join(checkout, 'prototype') }, encoding: 'utf8',
      input: JSON.stringify([fileContext.grants, JSON.parse(readFileSync(fileGrants!.configFile, 'utf8'))]),
    })
    if (check.status !== 0 || check.stdout.trim() !== 'true') {
      console.error('Native file context can continue only with the same workspace and execution/read grants; a transport change needs an explicit operator handoff.')
      if (check.status !== 0) console.error(check.error?.message ?? check.stderr)
      return 2
    }
  }
  const workspace = fileGrants?.workspace ?? join(runRoot, 'workspace')
  mkdirSync(workspace, { recursive: true })
  mkdirSync(dshHome, { recursive: true })
  const profile = files ? 'autotqft-files' : operating ? 'autotqft-operator' : checking ? 'autotqft-check' : comparison ? 'autotqft-comparison' : numerical ? 'autotqft-numerical' : lattice ? 'autotqft-lattice' : args.mode === 'web' ? 'autotqft-web' : 'autotqft-run'
  const preset = operating ? 'autotqft-operator' : 'autotqft'
  const env: NodeJS.ProcessEnv = {
    ...process.env, DSH_HOME: dshHome, DSH_TELEMETRY_DISABLED: '1', AUTOTQFT_CHECKOUT: checkout, AUTOTQFT_RUN_ROOT: runRoot,
    AUTOTQFT_PROGRAM: args.program, AUTOTQFT_DSH_ROUTE: args.route, AUTOTQFT_DSH_MODEL: args.model, AUTOTQFT_DSH_EFFORT: args.effort,
    AUTOTQFT_DSH_PROFILE: profile, AUTOTQFT_WORKSPACE: workspace, AUTOTQFT_TMUX_SESSION: tmuxSessionName(),
    AUTOTQFT_POLICY_MODE: args.mode === 'web' ? 'ask' : 'deny',
  }
  // DSH resolves installation packages before profile packages. A package
  // manager's inherited NODE_PATH can otherwise select another checkout's
  // bundle even though this profile explicitly installs the current one.
  delete env.NODE_PATH
  if (fileGrants) env.AUTOTQFT_FILE_CONFIG = fileGrants.configFile
  else delete env.AUTOTQFT_FILE_CONFIG
  if ((lattice || checking || comparison) && args.researchProducts !== '') env.AUTOTQFT_RESEARCH_PRODUCTS = resolve(args.researchProducts)
  else delete env.AUTOTQFT_RESEARCH_PRODUCTS
  if (lattice) env.AUTOTQFT_LATTICE_TASK = resolve(args.latticeTask)
  else delete env.AUTOTQFT_LATTICE_TASK
  if (args.resumeRun !== '') env.AUTOTQFT_RESUME_RUN = resolve(args.resumeRun)
  else delete env.AUTOTQFT_RESUME_RUN
  if (numerical) env.AUTOTQFT_NUMERICAL_TASK = resolve(args.numericalTask)
  else delete env.AUTOTQFT_NUMERICAL_TASK
  if (!numerical) delete env.AUTOTQFT_NUMERICAL_EXECUTION
  if (numerical && args.numericalContext !== '') env.AUTOTQFT_NUMERICAL_CONTEXT = resolve(args.numericalContext)
  else delete env.AUTOTQFT_NUMERICAL_CONTEXT
  if (checking) env.AUTOTQFT_CHECK_TASK = resolve(args.checkTask)
  else delete env.AUTOTQFT_CHECK_TASK
  if (comparison) env.AUTOTQFT_COMPARISON_TASK = resolve(args.comparisonTask)
  else delete env.AUTOTQFT_COMPARISON_TASK
  // The operator scans colon-separated absolute roots and optional catalogues;
  // the worker confines every model-supplied path to these roots.
  if (operating) {
    env.AUTOTQFT_OPERATOR_ROOTS = args.operatorRoots.split(':').filter(r => r !== '').map(r => resolve(r)).join(':')
    // Dispatched roles inherit this launch's model selection and, when one is
    // mounted, its --patch overlay (a keyless scripted route needs it too).
    if (dshPatch !== '') env.AUTOTQFT_DSH_PATCH = dshPatch; else delete env.AUTOTQFT_DSH_PATCH
    if (args.operatorBriefs !== '') env.AUTOTQFT_OPERATOR_BRIEFS = resolve(args.operatorBriefs); else delete env.AUTOTQFT_OPERATOR_BRIEFS
  } else {
    delete env.AUTOTQFT_OPERATOR_ROOTS; delete env.AUTOTQFT_OPERATOR_BRIEFS; delete env.AUTOTQFT_OPERATOR_POLICIES
  }
  if (slots !== '') env.AUTOTQFT_SLOTS = slots
  else delete env.AUTOTQFT_SLOTS
  if (args.allocation !== '') env.AUTOTQFT_ALLOCATION = resolve(args.allocation)
  else delete env.AUTOTQFT_ALLOCATION
  if (!separateRole && args.retainedRoots !== '') env.AUTOTQFT_RETAINED_ROOTS = args.retainedRoots
  else delete env.AUTOTQFT_RETAINED_ROOTS
  // Authorized method roots: earlier run roots whose untrusted generated methods
  // the method-development program may reuse; every reused output is validated again.
  if (!separateRole && args.methodRoots !== '') env.AUTOTQFT_METHOD_ROOTS = args.methodRoots
  else delete env.AUTOTQFT_METHOD_ROOTS
  // A declared identity wall budget (seconds) is an operational stop typed as
  // `unresolved` by the worker; unset means no limit.
  if (!separateRole && args.identityBudget !== '') env.AUTOTQFT_IDENTITY_WALL_SECONDS = args.identityBudget
  else delete env.AUTOTQFT_IDENTITY_WALL_SECONDS

  try {
    const packages = args.mode === 'web' ? [WEB_APP, bundleDir] : [bundleDir]
    installProfile(dsh, profile, packages, env, runRoot, dshHome, resolve(integration, 'profiles', `${profile}.cordis.patch.yml`))
  } catch (error) {
    console.error(error instanceof Error ? error.message : String(error))
    return 1
  }
  copySkills(checkout, dshHome, args.program)
  if (args.mode === 'web') {
    // The agent preset the browser sessions compose from: tools are the
    // process-wide autotqft_* registrations plus skills and todo; no shell,
    // filesystem, web, or delegation rows exist in it.
    cpSync(resolve(integration, 'profiles', 'agent-presets', preset), join(dshHome, '.agent-presets', preset), { recursive: true })
  }
  const providers = routes(args.route, args.model, args.effort, args.transport, args.inputModalities)
  if (!(args.route in providers)) {
    // A --patch overlay may register the route's adapter itself (a keyless scripted model); otherwise the route must come from the environment.
    if (dshPatch === '') { console.error(`autotqft-run: route ${args.route} has no base URL in the environment`); return 2 }
    console.error(`autotqft-run: route ${args.route} is not an environment relay; expecting the --dsh-patch overlay to register it`)
  }
  const settings: Record<string, unknown> = {
    ...Object.keys(providers).length === 0 ? {} : { 'llm-pi-ai': { providers } },
    'agent-default-model': { provider: args.route, model: args.model, ...args.effort === '' ? {} : { reasoningEffort: args.effort } },
  }
  if (args.mode === 'web') settings['agent-presets'] = { default: preset }
  writeFileSync(join(dshHome, 'settings.yaml'), toYaml(settings))
  writeFileSync(join(runRoot, 'launch.json'), JSON.stringify({
    mode: args.mode, profile, program: args.program, route: args.route, model: args.model, reasoning_effort: args.effort === '' ? null : args.effort,
    declared_input_modalities: providers[args.route]?.models.find(m => m.id === args.model)?.input ?? null,
    transport: args.transport === '' ? null : args.transport,
    dsh_home: dshHome, workspace, retained_roots: separateRole || args.retainedRoots === '' ? null : args.retainedRoots.split(':'),
    method_roots: separateRole || args.methodRoots === '' ? null : args.methodRoots.split(':'),
    port: args.mode === 'web' ? Number(args.port) : null, identity_wall_budget_seconds: separateRole || args.identityBudget === '' ? null : Number(args.identityBudget), started_utc: new Date().toISOString(), tmux_session: tmuxSessionName() === '' ? null : tmuxSessionName(),
    slots: slots === '' ? null : Number(slots), allocation: args.allocation === '' ? null : resolve(args.allocation), task_sha256: args.mode === 'run' ? createHash('sha256').update(args.task).digest('hex') : null,
    dsh_patch: dshPatch === '' ? null : { path: dshPatch, sha256: createHash('sha256').update(readFileSync(dshPatch)).digest('hex') },
    numerical_context: args.numericalContext === '' ? null : resolve(args.numericalContext),
    resume_run: args.resumeRun === '' ? null : resolve(args.resumeRun),
    resume_requested_run: requestedResume,
    operator_roots: operating ? env.AUTOTQFT_OPERATOR_ROOTS!.split(':') : null,
    operator_briefs: operating && args.operatorBriefs !== '' ? resolve(args.operatorBriefs) : null,
  }, null, 1) + '\n')
  const overlay = [
    ...args.route === 'openai-codex' ? ['--patch', resolve(integration, 'profiles', 'codex-home-auth.cordis.patch.yml')] : [],
    ...dshPatch === '' ? [] : ['--patch', dshPatch],
  ]
  const dshArgs = args.mode === 'web'
    ? ['--profile', profile, ...overlay, '--no-open', '--port', args.port]
    : ['--profile', profile, ...overlay, args.task]
  // The ordinary-file caller's lock outlives its Python process when the native
  // inference child survives. Never pass this descriptor into scientific jobs.
  const lock = Number(env.AUTOTQFT_RESEARCH_LOCK_FD)
  const stdio: Array<'inherit' | 'ignore' | number> = ['inherit', 'inherit', 'inherit']
  if (Number.isInteger(lock) && lock >= 3) {
    while (stdio.length < lock) stdio.push('ignore')
    stdio.push(lock)
  }
  const run = spawnSync(dsh, dshArgs, { env, stdio, cwd: workspace })
  const status = run.status ?? (run.signal ? 128 + constants.signals[run.signal] : 1)
  // The per-run Harness home is scaffolding: once the accounted manifest
  // exists it is deleted so the retained run root holds evidence only.
  if (args.mode === 'run' && !args.keepHome && existsSync(join(runRoot, 'autotqft-dsh-run.json')) && disposableHome(runRoot, dshHome)) {
    rmSync(dshHome, { recursive: true, force: true })
  }
  return status
}

/** Native context is operational and same-role only; scientific files stay independent. */
export function fileResume(previous: string): { home: string; grants: unknown } {
  const root = resolve(previous)
  const launch = JSON.parse(readFileSync(join(root, 'launch.json'), 'utf8'))
  const session = JSON.parse(readFileSync(join(root, 'native-session.json'), 'utf8'))
  if (launch.program !== 'research-files' || launch.mode !== 'run' ||
      typeof session.session_id !== 'string' || session.session_id === '' ||
      existsSync(join(root, 'delivered.json')))
    throw new Error('Native file continuation needs an unfinished research-files invocation.')
  return { home: realpathSync(launch.dsh_home), grants: JSON.parse(readFileSync(join(root, 'file-grants.json'), 'utf8')) }
}

/** Freeze operator grants outside writable research files before starting DSH. */
export function prepareFileGrants(configPath: string, runRoot: string, dshHome: string): { workspace: string; configFile: string } {
  const config = JSON.parse(readFileSync(configPath, 'utf8')) as {
    workspace: string; read_paths: string[]; runtime_paths: string[]; pool?: string; python: string
    pbs?: Record<string, unknown>; bubblewrap?: string | null; working_root?: string
  }
  const workspace = realpathSync(resolve(config.workspace))
  const physical = (path: string): string => existsSync(path)
    ? realpathSync(path) : join(physical(dirname(path)), basename(path))
  const writable = [workspace, ...(config.working_root === undefined ? [] : [physical(resolve(config.working_root))])]
  for (const path of [configPath, runRoot, dshHome].map(path => physical(resolve(path)))) {
    if (writable.some(root => path === root || path.startsWith(root + sep) || root.startsWith(path + sep))) {
      throw new Error('Scientific workspace and working data must be separate from operator configuration, the host run root and DSH home.')
    }
  }
  // Resolve local configuration before DSH changes cwd. Preserve the selected
  // virtual-environment executable spelling rather than dereferencing its link.
  let bubblewrap: string | null | undefined
  if (process.platform === 'linux' || config.bubblewrap !== undefined) {
    const selected = config.bubblewrap === undefined ? 'bwrap' : config.bubblewrap
    const launcher = selected === null ? null : selected.includes(sep) ? resolve(selected)
      : (process.env.PATH ?? '/bin:/usr/bin').split(delimiter).map(path => resolve(path, selected))
        .find(path => {
          try { accessSync(path, fsConstants.X_OK); return statSync(path).isFile() }
          catch { return false }
        })
    // Absence is frozen too. Reads and report reuse need no launcher; a later
    // run must not search again under the writable research directory.
    bubblewrap = launcher ? physical(resolve(launcher)) : null
  }
  const grants = { ...config, workspace, python: resolve(config.python),
    ...(bubblewrap === undefined ? {} : { bubblewrap }),
    ...(config.pool === undefined ? {} : { pool: physical(resolve(config.pool)) }),
    read_paths: config.read_paths.map(path => physical(resolve(path))),
    runtime_paths: config.runtime_paths.map(path => physical(resolve(path))),
  }
  mkdirSync(runRoot, { recursive: true })
  const configFile = join(runRoot, 'file-grants.json')
  writeFileSync(configFile, JSON.stringify(grants), { flag: 'wx', mode: 0o600 })
  return { workspace, configFile }
}

/** A completed run may remove only its strict descendant home, never a sibling, symlink escape or the run itself. */
export function disposableHome(runRoot: string, dshHome: string): boolean {
  try {
    return realpathSync(dshHome).startsWith(realpathSync(runRoot) + sep)
  } catch {
    return false
  }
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

if (process.argv[1] !== undefined && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) process.exitCode = main()
