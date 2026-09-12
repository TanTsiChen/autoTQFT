/**
 * Derives one `defineTool` registration per worker verb of the programs the
 * worker serves. Tool bodies forward to the worker and return its canonical
 * value; a worker refusal becomes a typed tool error the model can read; the
 * dispatch's cancellation signal is forwarded so an aborted call settles.
 * @module @autotqft/dsh-bundle/tools
 */

import type { Context } from '@deepseek-ai/cordis'
import { defineTool } from '@deepseek-ai/dsh-tools'
import type {} from '@deepseek-ai/dsh-tools'
import type { ValueSchemaSpec } from '@deepseek-ai/dsh-tools'
import { WorkerError } from './worker.js'
import type {} from './worker.js'
import { toolName } from './protocol.js'
import type { WorkerVerb } from './protocol.js'

export const name = 'autotqft-tools'
export const inject = ['autotqftWorker', 'tools']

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

/** Register every verb of every served program as a model-facing tool. */
export const LIST_PROGRAMS_TOOL = 'autotqft_list_programs'

export async function apply(ctx: Context): Promise<void> {
  const worker = ctx.autotqftWorker
  await worker.ready
  ctx.tools.register(defineTool({
    name: LIST_PROGRAMS_TOOL,
    description: 'List the programs in this role with their coordinate, firewall class, constructor state, verbs, and whether each is served in this session. Category construction, lattice authoring and numerical study have separate capabilities. [no scientific validity authority]',
    parameters: {},
    output: { schema: { type: 'json' }, render: (_args, value) => [{ type: 'text', text: JSON.stringify(value) }] },
    async execute(_args, exec) {
      return await worker.call('list_programs', {}, undefined, exec.signal) as never
    },
  }))
  for (const program of worker.programs) {
    for (const verb of program.verbs) {
      const tool = toolName(program.name, verb.name)
      ctx.tools.register(defineTool({
        name: tool,
        description: `${verb.description} [program ${program.name}, role ${verb.role}, firewall ${verb.firewall_class}; untrusted proposal method, no validity authority]`,
        parameters: parameterSpec(verb),
        output: {
          schema: { type: 'json' },
          render: (_args, value) => [{ type: 'text', text: JSON.stringify(value) }],
        },
        async execute(args, exec) {
          try {
            return await worker.call(`${program.name}.${verb.name}`, args as Record<string, unknown>, undefined, exec.signal) as never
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
