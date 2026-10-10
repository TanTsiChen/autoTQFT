/**
 * Derives one `defineTool` registration per worker verb of the programs the
 * worker serves. Tool bodies forward to the worker and return its canonical
 * JSON text; a worker refusal becomes a typed tool error the model can read; the
 * dispatch's cancellation signal is forwarded so an aborted call settles.
 * @module @autotqft/dsh-bundle/tools
 */

import type { Context } from '@deepseek-ai/cordis'
import { createHash } from 'node:crypto'
import type { ContentBlock, ImageBlock } from '@deepseek-ai/dsh-llm'
import type { AttachmentStore } from '@deepseek-ai/dsh-attachment'
import { defineTool, parameterSchemaSpecToJsonSchema } from '@deepseek-ai/dsh-tools'
import type {} from '@deepseek-ai/dsh-tools'
import type {} from '@deepseek-ai/dsh-system-prompt'
import type { ValueSchemaSpec } from '@deepseek-ai/dsh-tools'
import { WorkerError, isOperation } from './worker.js'
import type {} from './worker.js'
import { toolName } from './protocol.js'
import type { WorkerVerb } from './protocol.js'
import { decodeToolArguments, EXACT_INPUT_GUIDANCE } from './exact-json.js'
import { imageExtensions, retainSessionImage } from './session-images.js'

export const name = 'autotqft-tools'
export const inject = ['autotqftWorker', 'tools', 'systemPrompt']

const DSL_KEYS = new Set(['type', 'description', 'title', 'enum', 'const', 'items', 'properties', 'additionalProperties', 'default', 'examples', 'oneOf'])
const WORKER_LIMITS = new Set(['minimum', 'maximum', 'exclusiveMinimum', 'exclusiveMaximum', 'multipleOf', 'minLength', 'maxLength', 'pattern', 'minItems', 'maxItems', 'uniqueItems', 'minProperties', 'maxProperties'])

/** DSH omits these validation keywords; describe their exact values while the worker enforces them. */
function projectNode(node: Record<string, unknown>): Record<string, unknown> {
  const out: Record<string, unknown> = {}
  for (const [key, value] of Object.entries(node)) {
    if (!DSL_KEYS.has(key)) continue
    if (key === 'items' && value !== null && typeof value === 'object') out.items = projectNode(value as Record<string, unknown>)
    else if (key === 'oneOf' && Array.isArray(value)) out.oneOf = value.map(v => projectNode(v as Record<string, unknown>))
    else if (key === 'properties' && value !== null && typeof value === 'object') {
      const required = new Set(Array.isArray(node.required) ? node.required : [])
      out.properties = Object.fromEntries(Object.entries(value as Record<string, Record<string, unknown>>).map(([k, v]) =>
        [k, { ...projectNode(v), ...required.has(k) ? { required: true } : {} }]))
    } else if (key === 'additionalProperties' && value !== null && typeof value === 'object') {
      // DSH accepts only a Boolean here; the worker checks map value schemas.
      out.additionalProperties = true
    } else out[key] = value
  }
  const limits = Object.fromEntries(Object.entries(node).filter(([key]) => WORKER_LIMITS.has(key)))
  if (Object.keys(limits).length > 0) {
    out.description = `${typeof out.description === 'string' ? out.description + ' ' : ''}Worker constraints: ${JSON.stringify(limits)}.`
  }
  if (out.type === 'object' && out.additionalProperties === undefined) out.additionalProperties = true
  return out
}

/** Project a verb's JSON-Schema parameters onto the dsh parameter DSL (object root, explicit required). */
function parameterSpec(verb: WorkerVerb): Record<string, ValueSchemaSpec & { required?: true }> {
  const properties = (verb.parameters.properties ?? {}) as Record<string, Record<string, unknown>>
  const required = new Set((verb.parameters.required ?? []) as string[])
  const spec: Record<string, ValueSchemaSpec & { required?: true }> = {}
  for (const [key, node] of Object.entries(properties)) {
    const projected = projectNode(node) as unknown as ValueSchemaSpec & { required?: true }
    if (required.has(key)) projected.required = true
    spec[key] = projected
  }
  return spec
}

/** Compile the actual host parameter projection before a model allocation. */
export function checkParameterSchemas(programs: Array<{ verbs: WorkerVerb[] }>): void {
  for (const program of programs) {
    for (const verb of program.verbs) parameterSchemaSpecToJsonSchema(parameterSpec(verb))
  }
}

/** Keep renderer and normalized attachment bytes after home cleanup; providers may rescale again. */
async function attachPdfPage(ctx: Context, runRoot: string, value: unknown): Promise<unknown> {
  if (value === null || typeof value !== 'object' || !('pdf_image' in value)) return value
  const { pdf_image: image, ...metadata } = value as Record<string, unknown> & {
    pdf_image: { media_type: string; data: string; sha256: string; byte_count: number }
  }
  const raw = Buffer.from(image.data, 'base64')
  if (image.media_type !== 'image/png' || raw.toString('base64') !== image.data ||
      raw.length !== image.byte_count || createHash('sha256').update(raw).digest('hex') !== image.sha256)
    throw new Error('PDF renderer image differs from its byte binding')
  const renderedImage = retainSessionImage(runRoot, raw, 'png')
  const attachments = ctx.get('attachments') as AttachmentStore | undefined
  if (attachments === undefined) throw new Error('PDF page rendered; DSH image attachment service is unavailable')
  const attachment: ImageBlock['attachment'] = await attachments.saveImage({ data: raw, mediaType: 'image/png', name: 'pdf-page.png' })
  const stored = await attachments.readImage(attachment)
  const attachmentImage = retainSessionImage(runRoot, stored.data, imageExtensions[attachment.mediaType])
  return { ...metadata, rendered_image: renderedImage, attachment_image: attachmentImage, pdf_attachment: attachment }
}

/** Native image content accompanies source/page metadata; base64 is never a text prompt. */
function renderResult(value: unknown, sourceRead = false): ContentBlock[] {
  const blocks: ContentBlock[] = [{ type: 'text', text: JSON.stringify(value) }]
  if (sourceRead && value !== null && typeof value === 'object' && 'pdf_attachment' in value)
    blocks.push({ type: 'image', attachment: value.pdf_attachment as ImageBlock['attachment'] })
  return blocks
}

/** Apply the original operation's terminal semantics, including delayed delivery. */
function conclude(method: string, value: unknown, exec: { concludeTurn(): void }): void {
  if (isOperation(value)) return
  const [program, verb] = method.split('.')
  if (program === 'proposal-check' && verb === 'report') exec.concludeTurn()
  if (value === null || typeof value !== 'object' || !('status' in value)) return
  const frozen = value.status === 'frozen' && ((program === 'numerical-study' && verb === 'analyze') || (program === 'target-comparison' && verb === 'assess'))
  const paused = program === 'numerical-study' && verb === 'pause' && value.status === 'research_paused'
  const decided = program === 'lattice-proposal' && verb === 'decide' && value.status === 'decision_recorded'
  if (frozen || paused || decided) exec.concludeTurn()
}

export const OPERATION_TOOL = 'autotqft_operation'

/** Register every verb of every served program as a model-facing tool. */
export const LIST_PROGRAMS_TOOL = 'autotqft_list_programs'
export const SHARED_TOOLS = [LIST_PROGRAMS_TOOL, OPERATION_TOOL] as const

export async function apply(ctx: Context): Promise<void> {
  const worker = ctx.autotqftWorker
  await worker.ready
  ctx.systemPrompt.section({ name: 'autotqft:exact-json', order: 4900, text: EXACT_INPUT_GUIDANCE })
  ctx.systemPrompt.section({ name: 'autotqft:operations', order: 4901, text:
    'A tool may return an operation identifier while computation continues. Use autotqft_operation to observe or wait for that SAME operation; do not resubmit the calculation. A wait timeout or cancelled wait does not stop computation. The stop action explicitly interrupts computation and yields no mathematical conclusion. Operations are scoped to this research Worker.' })
  ctx.tools.register(defineTool({
    name: OPERATION_TOOL,
    description: 'Observe, wait for, or explicitly stop an already admitted operation of this research Worker. Observation neither repeats computation nor spends another proposal/verification attempt.',
    parameters: {
      operation: { type: 'string', description: 'Operation identifier; omit only for status to recover the current or latest operation after a lost reply.' },
      action: { type: 'string', enum: ['status', 'wait', 'stop'], required: true },
      wait_ms: { type: 'integer', description: 'Observation wait only, in milliseconds; default 60000.' },
    },
    output: { schema: { type: 'json' }, render: (_args, value) => value as unknown as ContentBlock[] },
    async execute(args, exec) {
      const wait = args.wait_ms ?? 60000
      if (!Number.isSafeInteger(wait) || wait < 0) throw new Error('wait_ms must be a nonnegative safe integer')
      let operation
      if (args.operation === undefined) {
        if (args.action !== 'status') throw new Error('wait and stop require an explicit operation identifier')
        const current = await worker.current(exec.signal)
        if (!isOperation(current)) return renderResult(current) as never
        operation = current
      } else {
        operation = args.action === 'stop' ? await worker.stop(args.operation)
          : await worker.observe(args.operation, args.action === 'wait' ? wait : 0, exec.signal)
      }
      if (operation.state !== 'completed') return renderResult(operation) as never
      if (operation.reply?.error !== undefined) throw new Error(`${operation.reply.error.data.class}: ${operation.reply.error.data.reason}`)
      const value = operation.reply?.result
      conclude(operation.method, value, exec)
      const sourceRead = ['lattice-proposal.read', 'proposal-check.read'].includes(operation.method)
      return renderResult(sourceRead ? await attachPdfPage(ctx, worker.config.runRoot, value) : value, sourceRead) as never
    },
  }))
  ctx.tools.register(defineTool({
    name: LIST_PROGRAMS_TOOL,
    description: 'List the programs in this role with their coordinate, firewall class, constructor state, verbs, and whether each is served in this session. Category construction, lattice authoring and numerical study have separate capabilities. [no scientific validity authority]',
    parameters: {},
    output: { schema: { type: 'json' }, render: (_args, value) => value as unknown as ContentBlock[] },
    async execute(_args, exec) {
      return renderResult(await worker.call('list_programs', {}, undefined, exec.signal)) as never
    },
  }))
  for (const program of worker.programs) {
    for (const verb of program.verbs) {
      const tool = toolName(program.name, verb.name)
      const sourceRead = verb.name === 'read' && ['lattice-proposal', 'proposal-check'].includes(program.name)
      ctx.tools.register(defineTool({
        name: tool,
        description: `${verb.description} [program ${program.name}, role ${verb.role}, firewall ${verb.firewall_class}; untrusted proposal method, no validity authority]`,
        parameters: parameterSpec(verb),
        output: {
          schema: { type: 'json' },
          render: (_args, value) => value as unknown as ContentBlock[],
        },
        async execute(args, exec) {
          try {
            const value = await worker.invoke(`${program.name}.${verb.name}`, decodeToolArguments(args) as Record<string, unknown>, exec.signal, String(exec.callId))
            conclude(`${program.name}.${verb.name}`, value, exec)
            // Render exact numbers before DSH snapshots the canonical tool value.
            // Only strings and ordinary attachment metadata cross that boundary.
            return renderResult(sourceRead
              ? await attachPdfPage(ctx, worker.config.runRoot, value) : value, sourceRead) as never
          } catch (error) {
            if (error instanceof WorkerError) {
              throw new Error(`${error.data.class}: ${error.data.reason}`)
            }
            throw error
          }
        },
      }))
    }
  }
}
