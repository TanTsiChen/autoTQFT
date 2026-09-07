/**
 * Web-surface glue: registers the run's empty scratch workspace with the
 * workspace registry at boot so a browser session can start without a
 * directory picker. Invisible to the model; no scientific authority.
 * @module @autotqft/dsh-bundle/web-workspace
 */

import { mkdirSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import type { Context } from '@deepseek-ai/cordis'
import z from '@deepseek-ai/schemastery'
import type {} from '@deepseek-ai/dsh-workspace'
import type {} from './worker.js'

export const name = 'autotqft-web-workspace'
export const inject = ['workspaceRegistry', 'autotqftWorker']

export interface Config {
  /** Absolute path of the scratch workspace the launcher created. */
  path: string
  title: string
}

export const Config: z<Config> = z.object({
  path: z.string().required(),
  title: z.string().default('autoTQFT scratch'),
})

export async function apply(ctx: Context, config: Config): Promise<void> {
  await ctx.autotqftWorker.ready
  const workspace = await ctx.workspaceRegistry.create(config.path, config.title)
  const root = ctx.autotqftWorker.config.runRoot
  if (root !== '') {
    mkdirSync(root, { recursive: true })
    writeFileSync(join(root, 'web.json'), JSON.stringify({ workspace_id: String(workspace.id), workspace_path: config.path, program: ctx.autotqftWorker.config.program }, null, 1) + '\n')
  }
}
