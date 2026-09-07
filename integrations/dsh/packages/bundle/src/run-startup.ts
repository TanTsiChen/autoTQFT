/**
 * Command-line provider for `dsh --profile autotqft-run "<task>"`: parses the
 * task positional and `--help`, then provides `autotqftRunStartup`.
 * @module @autotqft/dsh-bundle/run-startup
 */

import { Command } from 'commander'
import type { Context } from '@deepseek-ai/cordis'
import { parseCmdline } from '@deepseek-ai/dsh-cmdline'

export const name = 'autotqft-run-startup'
export const inject = ['cmdlineArgs']
export const RUN_STARTUP_SERVICE = 'autotqftRunStartup'

export interface RunStartupValues {
  task: string
}

declare module '@deepseek-ai/cordis' {
  interface Context {
    autotqftRunStartup: RunStartupValues
  }
}

export function apply(ctx: Context): void {
  const program = new Command()
    .name('dsh --profile autotqft-run')
    .description('Run one accounted autoTQFT proposal task, write the run manifest last, and exit.')
    .helpOption('-h, --help', 'show this help')
    .argument('[task...]', 'the task text; multiple words are joined by spaces')
  program.action(() => {
    const task = program.args.join(' ')
    if (task.trim() === '') program.error('error: a task is required, for example: dsh --profile autotqft-run "propose four slots"')
    ctx.provide(RUN_STARTUP_SERVICE, { task } satisfies RunStartupValues)
  })
  parseCmdline(ctx, program)
}
