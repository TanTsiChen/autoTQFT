# autoTQFT on DeepSeek Harness

This directory owns the integration of autoTQFT with
[DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness) (`dsh`),
the external, pinned agent harness that serves as autoTQFT's native AI
platform. It contains no harness code and no scientific owner. It is a
standalone TypeScript unit that belongs to autoTQFT; its Python worker
depends on a small named set of `autotqft` packages.

| Item | Location |
|---|---|
| operator guide (surfaces, programs, outcomes, run roots, e2e, cleanup) | [docs/OPERATOR_GUIDE.md](docs/OPERATOR_GUIDE.md) |
| developer guide (composition, worker protocol, programs, policy, manifest, adding a program) | [docs/DEVELOPER_GUIDE.md](docs/DEVELOPER_GUIDE.md) |
| troubleshooting (symptoms, causes, diagnostics) | [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) |
| dated evidence of the minimum viable state | [docs/reports/dsh-mvp-e2e-2026-09-06.md](../../docs/reports/dsh-mvp-e2e-2026-09-06.md) |
| requirements | [docs/PRD.md](docs/PRD.md) |
| decision log | [docs/DECISIONS.md](docs/DECISIONS.md) |
| repository decision | [ADR 0054](../../docs/decisions/0054-dsh-proposal-host-and-plugin-program-contracts.md) |
| dsh facts and pinned version | [`.agents/skills/deepseek-harness`](../../.agents/skills/deepseek-harness/SKILL.md) |
| contracts | [contracts/](contracts/): `autotqft-program@v1`, `autotqft-dsh-run@v1` |
| bundle | `packages/bundle` (`@autotqft/dsh-bundle`: worker, tools, policy, accounting, run-startup, run-surface, web-workspace, launch) |
| profiles | `profiles/autotqft-run.cordis.patch.yml`, `profiles/autotqft-web.cordis.patch.yml`, agent preset `profiles/agent-presets/autotqft` |
| Python worker | `prototype/autotqft/dshworker.py`, programs under `prototype/autotqft/search/programs/` |
| program skills | `.agents/skills/program-*` (copied into each run's `$DSH_HOME/skills`) |
| interactive end-to-end test | [e2e/dsh_e2e.py](e2e/dsh_e2e.py) |
| yield report | `scripts/dsh_yield_report.py` |

## Programs

| program | number | constructor | verbs |
|---|---|---|---|
| `rings` | 1 | proposal-only | `describe`, `propose` (returns `unsupported`) |
| `symmetry` | 2 | proposal-only | `describe`, `propose` (returns `unsupported`) |
| `finite-symmetry` | 3 | pointed-V4 sign bicharacters | `describe`, `stratum`, `propose`, `materialize`, `validate` |
| `gauging` | 4 | proposal-only | `describe`, `propose` (returns `unsupported`) |
| `extension` | 5 | quadratic forms on the abelian group `Z2 x Z4` (one split extension of `Z2` by `Z4`) | `describe`, `stratum`, `propose`, `materialize`, `validate` |
| `stacking` | 6 | Deligne product of two retained rational roots | `describe`, `list_retained`, `propose`, `materialize`, `validate` |
| `orbifold` | 7 | proposal-only | `describe`, `propose` (returns `unsupported`) |
| `free-exploration` | union | every constructor-backed program under one budget | `describe`, `propose_program` (quarantine) |

Every verb's canonical output is ids, run-root paths, typed outcomes, and
identity status; candidate bytes and exact presentations stay in the run
root. A proposal-only program's `propose` is the typed nonresult
`unsupported`; it is not a statement about any object. `validate` routes one
candidate through the public evidence owner, whose retained root is the only
positive terminal; the model never decides validity.

## Surfaces

- **`autotqft-run`** (accounted): `dsh --profile autotqft-run "<task>"` runs
  one agent turn over the selected program's tools with the policy in `deny`
  mode, then writes `autotqft-dsh-run.json` last and exits. The manifest
  conforms to `autotqft-dsh-run@v1`.
- **`autotqft-web`** (exploration): the dsh browser surface composed with the
  `autotqft` agent preset (skills and todo only), the scratch workspace
  pre-registered, and `validate` behind the UI's approval panel. Nothing is
  accounted and no manifest is written; the evidence owner still retains
  roots under the run root.

Both surfaces use one Python worker per process over stdio JSON-RPC, an
empty scratch workspace, relay routes from environment variable names only,
and `DSH_TELEMETRY_DISABLED=1`.

## Operate

Prerequisites: Node `^22.19 || >=24` with Corepack, the pinned `dsh` CLI
installed machine-locally (for example `npm install @deepseek-ai/dsh@0.1.2-rc.1`
under the work root) and named by `AUTOTQFT_DSH_BIN`, `tmux`, and the
ordinary autoTQFT environment (`source .autotqft/env.local`).

```sh
cd integrations/dsh
corepack pnpm install          # workspace dependencies, pinned dsh packages as devDependencies
./node_modules/.bin/tsc -b     # builds packages/bundle/lib
./node_modules/.bin/vitest run # keyless policy, tool, version-pin tests and the composition smoke (needs env.local sourced)
```

An accounted run, inside a named `tmux` session:

```sh
source .autotqft/env.local
export AUTOTQFT_DSH_BIN="$AUTOTQFT_WORK/../dsh-cli/node_modules/.bin/dsh"   # wherever the pinned CLI lives
cd integrations/dsh
node packages/bundle/lib/launch.js --mode run --program finite-symmetry \
  --route relay-openai --model <model-id> --effort high --slots 4 \
  --run-root "$AUTOTQFT_WORK/dsh-runs/$(date +%Y%m%d-%H%M%S)" \
  "Read the program skill, then propose two slots and validate the first one."
```

`--s1-task` replaces the task text with the frozen S1 calibration request
(the bytes the standalone tool-free runner sends; the manifest records the
digest), `--slots` sets the run's proposal budget (default 4), and
`--allocation <file>` applies an `autotqft-dsh-allocation@v1` split written
by `scripts/dsh_allocation_controller.py`.

The launcher creates a fresh `DSH_HOME` under the run root, installs the
bundle into the profile with startup-only patches, copies the `program-*`
skills into `$DSH_HOME/skills`, writes the relay routes into `settings.yaml`
(only routes with at least one model; `relay-openai` speaks the Responses
protocol and advertises `low`/`medium`/`high` reasoning efforts), creates an
empty workspace, and execs `dsh`. The run root receives `candidates/`,
`validations/<n>/` (retained roots written by the evidence owner),
`policy/budget.json`, `worker/ledger.json`, `worker.log`,
`session/session.jsonl`, `session/tool-ledger.json`, and
`autotqft-dsh-run.json` last; the per-run `DSH_HOME` is then deleted unless
`--keep-home` is given. A run root without the manifest is a failed attempt.

The browser surface:

```sh
node packages/bundle/lib/launch.js --mode web --port 3080 --program stacking \
  --route relay-openai --model <model-id> --effort high \
  --retained-roots "<dir of retained roots>:<another>" \
  --run-root "$AUTOTQFT_WORK/dsh-runs/web-$(date +%Y%m%d-%H%M%S)"
```

It prints the tokenized `dsh web:` URL; open it, start a session in the
`autoTQFT scratch` workspace, and talk to the `autoTQFT proposer` preset.
`--retained-roots` names directories whose immediate subdirectories are
retained roots (for `stacking` and `list_retained`); the current run's
`validations/` is always included.

Options shared by both modes: `--route relay-anthropic|relay-openai`,
`--model`, `--effort low|medium|high`, `--identity-budget <seconds>` (a
declared wall budget for the exact identity subprocess; exhaustion is the
typed nonresult `unresolved` at stage `identity`, never a verdict),
`--dsh-patch <file>` (one dsh `--patch` overlay; the composition smoke
mounts its keyless model this way), `--dsh-home`, `--no-tmux-check` (run
mode probes only; never for evidence runs).

Known limit: the rank-16 Deligne product of the V4 root with itself (the
smallest product the retained roots allow) is proved by the qualified exact
verifier in about 35 s and its canonical based-ring layout now takes under
a second, but the identity kernel's character-lattice stage does not yet
finish for it. Stacking therefore reaches `verification_proved: true` with
outcome `unresolved` at stage `identity` under a budget, and no positive
terminal until that stage scales.

## Interactive end-to-end test

`e2e/dsh_e2e.py` is the acceptance run for the whole integration. For each
program in order (`finite-symmetry`, `extension`, `stacking`,
`free-exploration`, `rings`, `symmetry`, `gauging`, `orbifold`) it:

1. starts the web surface in tmux session `autotqft-dsh-e2e-<program>` with
   `compute` and `progress` windows;
2. opens the printed URL in Chromium through Playwright and behaves like an
   operator: checks the workspace, preset, and model labels, types the
   request into the composer, sends it, and clicks `Allow once` whenever the
   approval panel asks for a validation;
3. waits for the worker ledger to show the expected typed outcome
   (`verifier_positive_identity_terminal` for `finite-symmetry`, `extension`,
   and free exploration, plus one quarantined proposal for free exploration;
   `verification_proved` with the identity stage `unresolved` under a 240 s
   budget for `stacking`; `unsupported` for the proposal-only programs), for
   the model to stop, and for the typed outcome to be visible in the
   assistant transcript; a model that goes idle without the outcome fails
   the program fast;
4. asks the evidence owner to reopen the retained root
   (`TERMINAL_COMPLETE_VERIFIED_IDENTITY`), keeps screenshots and the worker
   ledger under the report root, copies retained roots that later programs
   stack, and
5. closes the browser, kills the tmux session, and deletes the run root.

```sh
source .autotqft/env.local
export AUTOTQFT_DSH_BIN="..."             # pinned CLI
conda activate instrMCPdev                # or any interpreter with playwright and Chromium installed
python integrations/dsh/e2e/dsh_e2e.py --model <model-id> --effort high --route relay-openai \
  [--programs finite-symmetry,stacking] [--headed --slow-ms 50] [--keep] [--report-root DIR]
```

The report root (default `$AUTOTQFT_WORK/dsh-runs/e2e-reports/<timestamp>`)
holds `e2e-report.json`, `screenshots/<program>/*.png`, and
`ledgers/<program>.json`. The test is claim-scoped and runs outside the
ordinary gate because it spends real model calls and verifier CPU.

## Checks

```sh
"$AUTOTQFT_PYTHON" -B prototype/autotqft/dshworker_test.py       # G1 entry of the ordinary gate
(cd prototype && "$AUTOTQFT_PYTHON" -B autotqft/search/finite_symmetry_task_control_test.py)  # G1: S1 byte-equality control
"$AUTOTQFT_PYTHON" -B scripts/dsh_yield_report_test.py           # G0 entry of the ordinary gate
"$AUTOTQFT_PYTHON" -B scripts/dsh_allocation_controller_test.py  # G0 entry of the ordinary gate
./scripts/dsh_bundle_vitest.sh                                   # G2 selector: bundle tests, version pin, composition smoke
python3 scripts/dsh_yield_report.py "$AUTOTQFT_WORK/dsh-runs"    # yield by the whole method label
python3 scripts/dsh_allocation_controller.py --program finite-symmetry "$AUTOTQFT_WORK/dsh-runs"   # allocation per ADR 0051 D3
```

Nothing here grants scientific, execution, resume, writer, or product
authority.
