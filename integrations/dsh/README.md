# autoTQFT on DeepSeek Harness

This directory owns the integration of autoTQFT with
[DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness) (`dsh`),
the external, pinned agent harness that serves as autoTQFT's native AI
platform. It contains no harness code and no scientific owner. It is a
standalone TypeScript unit that belongs to autoTQFT; its Python worker
depends on a small named set of `autotqft` packages.

| Item | Location |
|---|---|
| requirements | [docs/PRD.md](docs/PRD.md) |
| decision log | [docs/DECISIONS.md](docs/DECISIONS.md) |
| repository decision | [ADR 0054](../../docs/decisions/0054-dsh-proposal-host-and-plugin-program-contracts.md) |
| dsh facts and pinned version | [`.agents/skills/deepseek-harness`](../../.agents/skills/deepseek-harness/SKILL.md) |
| contracts | [contracts/](contracts/) — `autotqft-program@v1`, `autotqft-dsh-run@v1` |
| TypeScript workspace | `packages/{bundle,worker,tools,policy,accounting,run-surface}` (Phase 1) |
| Python worker | `prototype/autotqft/dshworker.py` (Phase 1), fronting public scientific owners only |

Status: ADR 0054 accepted 2026-09-06; Phases 1 through 3 authorized.
Phase 1 is implemented on branch `dsh-support` and one accounted real relay
run completed end to end; the stacking program and constructor exist. Open
defects and the remaining MVP scope are in [PRD section 16](docs/PRD.md#16-implementation-status-and-handoff-2026-09-06).

## Operate

Prerequisites: Node `^22.19 || >=24` with Corepack, the pinned `dsh` CLI
installed machine-locally (for example `npm install @deepseek-ai/dsh@0.1.2-rc.1`
under the work root) and named by `AUTOTQFT_DSH_BIN`, and the ordinary
autoTQFT environment (`source .autotqft/env.local`).

```sh
cd integrations/dsh
corepack pnpm install          # workspace dependencies, pinned dsh packages as devDependencies
./node_modules/.bin/tsc -b     # builds packages/bundle/lib
./node_modules/.bin/vitest run # keyless policy and tool tests
```

An accounted run, inside a named `tmux` session:

```sh
source .autotqft/env.local
export AUTOTQFT_DSH_BIN="$AUTOTQFT_WORK/../dsh-cli/node_modules/.bin/dsh"   # wherever the pinned CLI lives
cd integrations/dsh
node packages/bundle/lib/launch.js --program finite-symmetry \
  --route relay-anthropic --model <model-id> \
  --run-root "$AUTOTQFT_WORK/dsh-runs/$(date +%Y%m%d-%H%M%S)" \
  "Read the program skill, then propose four slots and validate the first one."
```

The launcher creates a fresh `DSH_HOME` under the run root, installs the
bundle into the `autotqft-run` profile with startup-only patches, writes the
relay routes into `settings.yaml` from the machine-local variable names,
creates an empty workspace, and execs `dsh --profile autotqft-run`. The run
root receives `candidates/`, `validations/<n>/` (retained roots written by
the evidence owner), `policy/budget.json`, `session/session.jsonl`, and
`autotqft-dsh-run.json` last. A run root without the manifest is a failed
attempt.

Python-side checks:

```sh
"$AUTOTQFT_PYTHON" -B prototype/autotqft/dshworker_test.py
``` Nothing here grants scientific, execution, resume,
writer, or product authority.
