/** Native DSH tools over ordinary files and C, independent of scientific Workers. */
import type { Context } from '@deepseek-ai/cordis'
import { defineTool, type ValueSchemaSpec } from '@deepseek-ai/dsh-tools'
import type {} from '@deepseek-ai/dsh-system-prompt'
import type {} from '@deepseek-ai/dsh-session'
import { spawn } from 'node:child_process'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'
import { inferenceFailure } from './inference-failure.js'
import { writeRecord } from './research-records.js'

export const name = 'autotqft-research-files'
export const inject = ['tools', 'systemPrompt', 'sessions']

export class RemoteControlUnavailable extends Error {}

// Host authentication is never inherited by generated research code or C.
export function runtimeEnvironment(env: NodeJS.ProcessEnv): NodeJS.ProcessEnv {
  const names = ['PATH', 'LANG', 'LC_ALL', 'SDKROOT', 'CPATH', 'LIBRARY_PATH',
    'DYLD_LIBRARY_PATH', 'PETSC_DIR', 'SLEPC_DIR', 'PETSC_ARCH',
    'AUTOTQFT_PETSC_REAL_ARCH', 'AUTOTQFT_PETSC_COMPLEX_ARCH']
  return Object.fromEntries(names.filter(key => env[key] !== undefined).map(key => [key, env[key]]))
}

export async function callFiles(operation: string, args: unknown): Promise<unknown> {
  const checkout = process.env.AUTOTQFT_CHECKOUT!
  const config = process.env.AUTOTQFT_FILE_CONFIG!
  // Only the PBS control client may use the operator's SSH agent. Scientific
  // commands receive neither its socket nor the host's inference credentials.
  const grants = JSON.parse(readFileSync(config, 'utf8'))
  const controlSSH = grants.pbs !== undefined || grants.remote !== undefined
  return await new Promise((resolve, reject) => {
    const child = spawn(process.env.AUTOTQFT_PYTHON!, ['-B', join(checkout, 'integrations/dsh/research_files.py'), config], {
      env: { ...runtimeEnvironment(process.env),
        ...(controlSSH && process.env.SSH_AUTH_SOCK ? { SSH_AUTH_SOCK: process.env.SSH_AUTH_SOCK } : {}),
        PYTHONPATH: join(checkout, 'prototype'), PYTHONDONTWRITEBYTECODE: '1' },
      stdio: ['pipe', 'pipe', 'pipe'],
    })
    let stdout = '', stderr = ''
    child.stdout.setEncoding('utf8').on('data', data => { stdout += data })
    child.stderr.setEncoding('utf8').on('data', data => { stderr += data })
    child.on('error', reject)
    child.on('close', code => {
      try {
        const answer = JSON.parse(stdout) as { result?: unknown; error?: string; remote_control_unavailable?: boolean }
        if (answer.remote_control_unavailable === true) {
          reject(new RemoteControlUnavailable(answer.error)); return
        }
        if (code !== 0 || answer.error !== undefined) reject(new Error(answer.error ?? stderr))
        else resolve(answer.result)
      } catch (error) { reject(new Error(`File operation failed: ${stderr || String(error)}`)) }
    })
    child.stdin.end(JSON.stringify({ operation, arguments: args }))
  })
}

type Parameters = Record<string, ValueSchemaSpec & { required?: true }>
const string = (description: string): ValueSchemaSpec & { required: true } => ({ type: 'string', required: true, description })
const tools: Array<{ operation: string; description: string; parameters: Parameters }> = [
  { operation: 'read', description: 'Read a selected original or research text file, or list a granted directory. Paths may be absolute or relative to the research workspace. Large arrays stay on disk; analyze them with Python.', parameters: {
    path: string('Selected file or directory.'), offset: { type: 'integer', description: 'Byte offset, or directory entry offset; default 0.' }, length: { type: 'integer', description: 'Page length, 1..64000; default 16000.' },
  } },
  { operation: 'write', description: 'Create a research code, data or report text file in the workspace. Use a new name for a revision; existing files are preserved. Code and scientific JSON remain exact text.', parameters: {
    path: string('New workspace-relative file.'), text: string('Complete file text.'),
  } },
  { operation: 'run', description: 'Submit a ready Python script through the independent command runner. Submission order does not establish dependencies: inspect prerequisite jobs and their required outputs before submitting dependent work. Work outlives inference and network interruptions. Name identifies one submission; repeating it observes the same job. Estimate the whole command peak (sequential phases do not add), with runtime allowance. Memory and CPU requirements describe occupation, not a scientific rejection or memory kill threshold. No currently eligible node returns not_submitted without creating a job; a later attempt observes again. Waiting original jobs can be revisited without resubmission. A caller-selected time allocation can return allocation_expired for new commands; inspect originals and deliver available evidence, or request explicit renewal. Accepted jobs keep their execution limits; expiry is not a physical verdict.', parameters: {
    name: string('Single submission label, unique within this research workspace. Repeating it reuses the original. Once the original is known, its stable execution identifier is returned as name; an unavailable lookup or absent original retains the supplied name. Keep it for inspection or reentry. Other workspaces may use the same label.'), script: string('Existing Python script in the research workspace.'),
    memory_bytes: { type: 'integer', required: true, description: 'Estimated whole-command peak memory including runtime and outputs. A PBS profile may reserve more for isolation; returned reservation is separate from these requirements and actual use.' },
    threads: { type: 'integer', required: true, description: 'Requested CPU occupation and per-library thread setting before imports; aggregate enforcement is site-dependent.' },
    walltime_seconds: { type: 'integer', description: 'Optional positive PBS execution limit for this command; omission uses the operator profile. Choose a generous duration from the operation and site policy. This is enforceable walltime, not a scientific budget, cost estimate or review interval; never shorten it automatically to fit a queue. Repeat the same chosen duration on reentry; changing it does not modify the original job. PBS only.' },
    destination: { type: 'string', description: 'Optional authorized PBS destination from research_site; omission freshly observes all eligible destinations and chooses one for this command. An explicit destination still requires a fresh actual-node check.' },
    sharing: { type: 'string', description: 'Optional execution policy: exclusive or shared, only if permitted by the operator profile. This does not classify or change the scientific task.' },
    eligible_destinations: { type: 'array', items: { type: 'string' }, description: 'Optional nonempty subset of research_site destinations where this command\'s exact inputs, workspace and runtime are available; include the selected destination. For node-local states, restrict to their owner unless availability elsewhere is established. Recorded once for this job and enforced on later placement changes. Omission retains all granted destinations; equal paths on different hosts do not prove input availability. PBS only.' },
    read_paths: { type: 'array', items: { type: 'string' }, description: 'Optional read-only files/directories needed by this command, within the role\'s granted originals. Omission includes all read grants; [] uses only the workspace and configured runtime. Other history remains available through research_read. This narrows command access, never copies inputs or widens destinations. Ensure selected inputs are available at each eligible destination; repeat the same selection on original-job reentry.' },
  } },
  { operation: 'site', description: 'List authorized PBS destinations, or inspect one destination\'s queue, individual vnodes and compute-origin CPU, process, memory and pressure observations through the common PBS implementation. These are dated observations, not a scheduling or scientific decision. PBS free alone does not establish physical idleness. Native diagnostics and site identities are private operational data, not scientific report content.', parameters: {
    destination: { type: 'string', description: 'Destination from the returned list. Omit to discover choices; inspect selected choices to diagnose waiting and plan placement.' },
  } },
  { operation: 'job', description: 'Discover all authorized original jobs with fresh status, diagnostics and cost in a compact view. Discovery keeps script locators but omits resource descriptions, successful startup detail, duplicate telemetry and output tails. Select a returned name for full detail and output, including after reconnecting; use details:false for routine named status checks. Unknown costs remain unknown. An unavailable scheduler observation may still include a validated command_exit and original output; it does not establish allocation release. Process success is not scientific acceptance. Stop only when research or execution evidence justifies it.', parameters: {
    names: { type: 'array', items: { type: 'string' }, description: 'Optional nonempty subset of returned original execution names for one read-only batch. Cannot combine with name, stop or destination. It reads no output tails and does not enumerate other jobs.' },
    name: { type: 'string', description: 'Returned original execution name, or its submission label in this workspace. Omit to list this workspace\'s jobs, including after interruption.' }, stop: { type: 'boolean', description: 'Request termination of this job; default false.' },
    details: { type: 'boolean', description: 'Default false for discovery, true for a selected name. False returns compact observations without reading output; true retains full metadata (output tails only for a selected name). Use named detail when diagnostics, requirements, placement eligibility or changed output are needed. Stop and destination changes require detailed inspection.' },
    destination: { type: 'string', description: 'Optional authorized destination for this original unstarted queued PBS job. Confirm input availability first; the common PBS layer freshly checks native eligibility and actual occupancy. Changes placement through native qalter; keeps the same job and command. Do not stop or resubmit it. After a lost reply, inspect this same name.' },
  } },
  { operation: 'pause', description: 'Return control for later scientific review, including observing running work or waiting for resources before submission. Save the current observation and next research decision. Remote-access recovery is handled automatically by the runtime, without an agent-selected delay. This handoff schedules another research review even if command output is unchanged. It does not deliver a scientific assessment or stop any job.', parameters: {
    reason: string('Concise handoff: latest observation, original jobs/files, next decision and why this review interval fits the observed stage.'),
    review_after_seconds: { type: 'number', description: 'Positive attention interval in seconds, chosen from observed progress and the next decision or possible intervention. The host interval is a fallback when timing is unknown, not a fixed cadence or computation timeout.' },
    review_jobs: { type: 'array', items: { type: 'string' }, description: 'Optional returned original execution names whose completion or failure warrants earlier review. The existing caller pulls their status without inference, tolerates unavailable observations and preserves the scheduled review. Choose useful pending result dependencies, not already-consumed results or peers. Omit or [] for timer-only review.' },
  } },
  { operation: 'usage', description: 'Observe retained command running cost in this research workspace, including failed work. CPU-slot seconds mean declared threads times observed running time. Native scheduler CPU accounting can omit confined payloads: scheduler_cpu_seconds is a raw observation, while unqualified whole-command measured CPU remains unknown. Do not use that scheduler value to calibrate payload cost. Queue/access waiting and requested walltime are not cost. Completeness concerns retained slot-time observations, not payload CPU or RSS coverage. Partial or unavailable observations must not be treated as zero. Repeated observations refer to the same jobs and must not be added together. This read-only observation imposes no computation limit and supplies no physical verdict. Site paths are private operational context.', parameters: {} },
  { operation: 'finish', description: 'Deliver the final scoped research assessment and end this research role. Scientific uncertainty may remain; final means no further work is being scheduled in this role. Use pause if research must continue later. Cite original observations, assumptions, limitations and useful future work. This receipt is not automatic scientific acceptance. Pending commands are not stopped.', parameters: {
    report: string('Workspace-relative completed UTF-8 report filename; no filename extension is required.'),
    files: { type: 'array', items: { type: 'string' }, description: 'Optional workspace-relative completed UTF-8 text records cited by the report, including tabular text such as TSV. Filename extensions do not determine eligibility. Exclude mutable progress, scratch and state arrays; arrays stay at their original numerical paths.' },
  } },
]

export function apply(ctx: Context): void {
  // Native turn failure facts, not substrings from scientific reports or logs.
  let interrupted = false
  ctx.effect(() => {
    // The pinned native launcher handles SIGTERM as a clean exit (code 0)
    // and can dispose before turn/end. Preserve the cause without taking over
    // shutdown or cancelling any C command.
    const observe = () => {
      interrupted = true
      writeRecord(join(process.env.AUTOTQFT_RUN_ROOT!, 'turn.json'), '{"kind":"interrupted"}\n')
    }
    process.on('SIGINT', observe)
    process.on('SIGTERM', observe)
    return () => {
      process.off('SIGINT', observe)
      process.off('SIGTERM', observe)
    }
  })
  ctx.on('session/event', (_session, event) => {
    if (event.type !== 'turn/end' || interrupted) return
    const reason = event.data.reason
    const failure = reason.kind === 'error' ? reason.error : null
    const terminal = { kind: reason.kind, ...failure === null ? {} : inferenceFailure(failure) }
    writeRecord(join(process.env.AUTOTQFT_RUN_ROOT!, 'turn.json'), JSON.stringify(terminal)+'\n')
  })
  // The pinned native runner flushes the session before disposing the host.
  // Its shutdown controller can leave provider keepalives alive after disposal.
  // Bound that final CLI exit only; C commands have their own process lifetime.
  ctx.effect(() => () => {
    setTimeout(() => {
      // A plugin reload alone is not a request to terminate the CLI.
      if (process.exitCode === undefined) return
      process.stderr.write('research-files: exiting disposed host after shutdown grace\n')
      process.exit(process.exitCode)
    }, 6000).unref()
  })
  const config = JSON.parse(readFileSync(process.env.AUTOTQFT_FILE_CONFIG!, 'utf8')) as {
    workspace: string; read_paths: string[]; pbs?: unknown
    remote?: { workspace: string; read_paths: string[] }
  }
  const scientificFiles = config.remote ?? config
  const destination = config.remote ? 'remote file owner and its explicitly configured computation backend; state arrays remain remote'
    : config.pbs === undefined ? 'local command pool' : 'explicitly assigned PBS allocation; shared files retain their original paths'
  const storage = `\nWhen the operator configures node-local working storage, each command starts in its own directory supplied as AUTOTQFT_WORKDIR; HOME and TMPDIR are local too. Keep wavefunctions, solver scratch and large retained states there. AUTOTQFT_WORKSPACE names the shared workspace for scripts, small progress records and final text reports. Without these variables the working directory remains the research workspace. Job details expose working_directory when configured; retain that path with the actual execution host. To reuse a previous local state from this research workspace, select its path in research_run read_paths and restrict eligible_destinations to its owner. Data from another workspace or role require an explicit read grant; a shared storage base does not grant access to all research data. research_read inspects shared text, not an unmounted compute-node directory. The same pathname on another node does not supply the same state.`
  ctx.systemPrompt.section({ name: 'autotqft:selected-files', order: 4900,
    text: `Research workspace: ${scientificFiles.workspace}\nSelected read-only originals and API documentation:\n${scientificFiles.read_paths.join('\n')}\nExecution destination: ${destination}. Use research_* tools. Python runs without network or credentials and can read only selected files and its configured runtime. Scientific results remain ordinary files, independent of host sessions and execution records. The task supplies the scientific question and role; these tools impose no research method or phase verdict. Unavailable control observations do not mean failed computation. Inspect original jobs after re-entry; do not duplicate an uncertain submission.${storage}` })
  let returned = false
  let accessFailed = false
  for (const tool of tools) ctx.tools.register(defineTool({
    name: `research_${tool.operation}`, description: tool.description, parameters: tool.parameters,
    output: { schema: { type: 'string' }, render: (_args, value) => [{ type: 'text', text: value }] },
    async execute(args, exec) {
      if (returned) throw new Error('This invocation has already returned control.')
      let value: unknown
      try { value = await callFiles(tool.operation, args) }
      catch (error) {
        if (!(error instanceof RemoteControlUnavailable)) throw error
        // Do not ask the model to repeatedly diagnose an unavailable file
        // owner. No operation is replayed, especially a possibly accepted run.
        // Its original arguments remain in the native conversation.
        const failure = { operation: tool.operation, error: error.message, observed_at: Date.now() / 1000 }
        if (!accessFailed) {
          writeRecord(join(process.env.AUTOTQFT_RUN_ROOT!, 'access-failure.json'), JSON.stringify(failure) + '\n', true)
          accessFailed = true
        }
        returned = true
        exec.concludeTurn()
        return JSON.stringify({ status: 'remote_access_unavailable', operation: tool.operation,
          message: 'The runtime will probe access without inference and resume this conversation. '
            + 'The operation may have completed: inspect original jobs/files before retrying. Do not use research_pause for access recovery.' })
      }
      if (tool.operation === 'finish' || tool.operation === 'pause') {
        if (returned) throw new Error('This invocation has already returned control.')
        const file = tool.operation === 'finish' ? 'delivered.json' : 'pending.json'
        writeRecord(join(process.env.AUTOTQFT_RUN_ROOT!, file), JSON.stringify(value, null, 2)+'\n', true)
        returned = true
        exec.concludeTurn()
      }
      return JSON.stringify(value)
    },
  }))
}
