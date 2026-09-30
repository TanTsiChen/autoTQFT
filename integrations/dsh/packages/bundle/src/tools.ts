/**
 * Derives one `defineTool` registration per worker verb of the programs the
 * worker serves. Tool bodies retain the worker's canonical JSON text before
 * the host snapshots it; a worker refusal becomes a typed tool error; the
 * dispatch's cancellation signal is forwarded so an aborted call settles.
 * @module @autotqft/dsh-bundle/tools
 */

import type { Context } from '@deepseek-ai/cordis'
import { createHash } from 'node:crypto'
import { existsSync, lstatSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import type { ContentBlock, ImageBlock } from '@deepseek-ai/dsh-llm'
import type { AttachmentStore } from '@deepseek-ai/dsh-attachment'
import { defineTool, parameterSchemaSpecToJsonSchema } from '@deepseek-ai/dsh-tools'
import type {} from '@deepseek-ai/dsh-tools'
import type { ValueSchemaSpec } from '@deepseek-ai/dsh-tools'
import { parseWorkerJSON, WorkerError } from './worker.js'
import type {} from './worker.js'
import { toolName } from './protocol.js'
import type { WorkerVerb } from './protocol.js'

export const name = 'autotqft-tools'
export const inject = ['autotqftWorker', 'tools']

const DSL_KEYS = new Set(['type', 'description', 'title', 'enum', 'const', 'items', 'properties', 'additionalProperties', 'default', 'examples', 'oneOf'])
const WORKER_LIMITS = new Set(['minimum', 'maximum', 'exclusiveMinimum', 'exclusiveMaximum', 'multipleOf', 'minLength', 'maxLength', 'pattern', 'minItems', 'maxItems', 'uniqueItems', 'minProperties', 'maxProperties'])

/** DSH omits these validation keywords; describe their exact values while the worker enforces them. */
function projectNode(node: Record<string, unknown>): Record<string, unknown> {
  if (node['x-exact-json'] === true) return {
    type: 'string',
    description: `${String(node.description ?? '')} Supply JSON text encoding the ${String(node.type)}; Python parses exact integers. Do not submit a JavaScript object/array.`,
  }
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

/** Catch already-rounded integer arguments before a request can change state.
 * Declared approximate numbers retain their ordinary binary64 semantics.
 */
function checkIntegers(value: unknown, schema: Record<string, unknown>): void {
  const choices = [schema]
  for (const choice of choices) choices.push(...(choice.oneOf ?? []) as Array<Record<string, unknown>>)
  if (typeof value === 'number' && Number.isInteger(value) && !Number.isSafeInteger(value) &&
      !choices.some(choice => choice.type === 'number')) {
    throw new Error('invalid_request: integer exceeds JavaScript exact precision; use an exact JSON text payload or an existing input file')
  }
  if (Array.isArray(value)) {
    const items = choices.flatMap(choice => typeof choice.items === 'object' ? [choice.items] : [])
    for (const item of value) checkIntegers(item, { oneOf: items })
  } else if (value !== null && typeof value === 'object') {
    const properties = Object.assign({}, ...choices.map(choice => choice.properties)) as Record<string, Record<string, unknown>>
    const additional = choices.flatMap(choice => typeof choice.additionalProperties === 'object' ? [choice.additionalProperties] : [])
    for (const [key, item] of Object.entries(value)) checkIntegers(item, properties[key] ?? { oneOf: additional })
  }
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
  const retain = (bytes: Uint8Array, extension: string) => {
    const digest = createHash('sha256').update(bytes).digest('hex')
    const resource = `session/images/${digest}.${extension}`
    const path = join(runRoot, resource)
    mkdirSync(join(runRoot, 'session/images'), { recursive: true })
    if (existsSync(path)) {
      if (!lstatSync(path).isFile() || lstatSync(path).nlink !== 1 || !readFileSync(path).equals(Buffer.from(bytes)))
        throw new Error('Retained PDF view bytes changed')
    } else writeFileSync(path, bytes, { flag: 'wx' })
    return { resource, sha256: digest, byte_count: bytes.length }
  }
  const renderedImage = retain(raw, 'png')
  const attachments = ctx.get('attachments') as AttachmentStore | undefined
  if (attachments === undefined) throw new Error('PDF page rendered; DSH image attachment service is unavailable')
  const attachment: ImageBlock['attachment'] = await attachments.saveImage({ data: raw, mediaType: 'image/png', name: 'pdf-page.png' })
  const stored = await attachments.readImage(attachment)
  const extensions = { 'image/png': 'png', 'image/jpeg': 'jpg', 'image/webp': 'webp', 'image/gif': 'gif' }
  const attachmentImage = retain(stored.data, extensions[attachment.mediaType])
  return { ...metadata, rendered_image: renderedImage, attachment_image: attachmentImage, pdf_attachment: attachment }
}

/** Native image content accompanies source/page metadata; base64 is never a text prompt. */
function renderResult(value: { text: string; pdf_attachment?: ImageBlock['attachment'] }): ContentBlock[] {
  const blocks: ContentBlock[] = [{ type: 'text', text: value.text }]
  if (value.pdf_attachment !== undefined) blocks.push({ type: 'image', attachment: value.pdf_attachment })
  return blocks
}

/** Register every verb of every served program as a model-facing tool. */
export const LIST_PROGRAMS_TOOL = 'autotqft_list_programs'

export async function apply(ctx: Context): Promise<void> {
  const worker = ctx.autotqftWorker
  await worker.ready
  ctx.tools.register(defineTool({
    name: LIST_PROGRAMS_TOOL,
    description: 'List the programs in this role with their coordinate, firewall class, constructor state, verbs, and whether each is served in this session. Category construction, lattice authoring and numerical study have separate capabilities. [no scientific validity authority]',
    parameters: {},
    output: { schema: { type: 'json' }, render: (_args, value) => renderResult(value as { text: string }) },
    async execute(_args, exec) {
      return { text: await worker.callText('list_programs', {}, undefined, exec.signal) } as never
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
          render: (_args, value) => renderResult(value as { text: string }),
        },
        async execute(args, exec) {
          try {
            checkIntegers(args, verb.parameters)
            const text = await worker.callText(`${program.name}.${verb.name}`, args as Record<string, unknown>, undefined, exec.signal)
            // A retained terminal decision ends this invocation. In particular,
            // pausing ends the agent turn, not its independent numerical jobs.
            // A refused tool call must still allow the model to correct it.
            if ((program.name === 'numerical-study' && ['analyze', 'pause'].includes(verb.name)) ||
                (program.name === 'target-comparison' && verb.name === 'assess')) {
              const value = parseWorkerJSON(text) as { status?: string }
              const frozen = value.status === 'frozen' && (
                (program.name === 'numerical-study' && verb.name === 'analyze') ||
                (program.name === 'target-comparison' && verb.name === 'assess'))
              const paused = program.name === 'numerical-study' && verb.name === 'pause'
                && value.status === 'research_paused'
              if (frozen || paused) exec.concludeTurn()
            }
            if (sourceRead) {
              const value = await attachPdfPage(ctx, worker.config.runRoot, parseWorkerJSON(text)) as { pdf_attachment?: ImageBlock['attachment'] }
              return { text: JSON.stringify(value), ...value.pdf_attachment === undefined ? {} : { pdf_attachment: value.pdf_attachment } } as never
            }
            return { text } as never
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
