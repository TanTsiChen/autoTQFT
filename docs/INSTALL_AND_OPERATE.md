# Install and operate autoTQFT

This document owns the supported local environment and operating rules. It
does not enumerate every historical experiment in `prototype/`; a
claim-scoped command belongs with its test, task, or dated report.

autoTQFT is research software. Environment success proves that dependencies
run; it grants no scientific, release, database, or product authority.

## Supported layout

Use one primary Git worktree for core development and an external data root:

```text
parent/
  autoTQFT/       primary development worktree
  data/           generated work and retained local data
```

`AUTOTQFT_DATA`, `AUTOTQFT_WORK`, and the Julia depot must be outside the Git
checkout. Heavy computations use additional frozen safe copies and fresh
external output roots; they never write run artifacts into the repository.

## Prerequisites

The current checked environment expects:

- Git;
- CPython 3.12;
- Julia matching `prototype/jl/Manifest.toml`; and
- the exact Python packages in `requirements.txt`.

GAP, msolve, PARI/GP, LRAT tools, Lean, and a Julia sysimage are optional and
claim-scoped. Their absence is an unavailable capability, not a mathematical
failure.

## First installation

From the repository root, create the local Python environment:

```sh
python3.12 -m venv .autotqft/venv
.autotqft/venv/bin/python -m pip install -r requirements.txt
cp .autotqft/env.local.example .autotqft/env.local
```

Review `.autotqft/env.local`. It is ignored machine-local configuration; do
not commit it. Then initialize external storage and the Julia environment:

```sh
source .autotqft/env.local
mkdir -p "$AUTOTQFT_DATA" "$AUTOTQFT_WORK" "$JULIA_DEPOT_PATH"
mkdir -p "$AUTOTQFT_WORK/sysimages"
"$JULIA_BIN" --project="$JULIA_VERIFY_PROJECT" \
  -e 'using Pkg; Pkg.instantiate()'
```

Install the repository-owned local Git hooks once:

```sh
./scripts/install_githooks.sh
```

Check the environment:

```sh
"$AUTOTQFT_PYTHON" scripts/check_environment.py core
"$AUTOTQFT_PYTHON" scripts/check_environment.py theory
```

The theory check runs the pinned exact Julia stack and may take materially
longer than the core check.

## Environment profiles

`scripts/check_environment.py` accepts five explicit profiles:

| Profile | Checks |
|---|---|
| `core` | Python version/pins, Git root, external storage |
| `theory` | core plus Julia project/runtime/exact gate |
| `production` | theory plus absence of external-source variables |
| `external` | theory plus all configured pinned external snapshots |
| `formal` | core plus the pinned Lean build |

Source `.autotqft/env.local` for ordinary and blind work. That file clears
external-source variables. Enable external validation only through a separate
machine-local environment whose inputs match `sources/manifest.json`; see
[the source guide](../sources/README.md).

Optional tool variables are documented in `.autotqft/env.local.example`:

- `GAP_BIN`
- `MSOLVE_BIN`
- `PARI_GP_BIN`
- `AUTOTQFT_CADICAL_LRAT_PRODUCER_BIN`
- `AUTOTQFT_LRAT_REFERENCE_CHECKER_BIN`

Never convert a missing optional executable, timeout, or resource exit into a
negative category or source verdict.

## Ordinary development

Load the environment and active Python package:

```sh
source .autotqft/env.local
export PYTHONPATH=prototype
```

Run focused tests for the proposition changed. The active finite-symmetry
vertical can be checked with:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.backends.julia_process_test
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.finite_symmetry_test
"$AUTOTQFT_PYTHON" -B -m autotqft.search.braided_ty_v4_test
"$AUTOTQFT_PYTHON" -B -m autotqft.search.pointed_quadratic_test
"$AUTOTQFT_PYTHON" -B -m autotqft.search.pointed_bicharacter_proposer_test
"$AUTOTQFT_PYTHON" -B -m autotqft.search.pointed_bicharacter_calibration_test
"$AUTOTQFT_PYTHON" -B -m autotqft.search.pointed_bicharacter_experiment_test
"$AUTOTQFT_PYTHON" -B -m autotqft.search.finite_symmetry_campaign_test
```

Configure `AUTOTQFT_AGENT_ENDPOINT`, `AUTOTQFT_AGENT_MODEL`, and any required
`AUTOTQFT_AGENT_API_KEY` only in `.autotqft/env.local`. Then make the single
tool-free request into one fresh output root outside the repository:

```sh
PROPOSER_OUTPUT="${AUTOTQFT_WORK}/v4-s1-proposal"
"$AUTOTQFT_PYTHON" -B -m autotqft.search.pointed_bicharacter_proposer \
  --output "$PROPOSER_OUTPUT"
```

The command writes `response.json`, the exact raw model output, and
`agent-run.json` last. It does not retry, construct category data, or enter
any generic scheduler. With a real accepted response and matching manifest, run the
fixed calibration into another fresh output root outside the repository:

```sh
RESPONSE_JSON="${PROPOSER_OUTPUT}/response.json"
AGENT_RUN_JSON="${PROPOSER_OUTPUT}/agent-run.json"
CALIBRATION_OUTPUT="${AUTOTQFT_WORK}/v4-s1-calibration"
"$AUTOTQFT_PYTHON" -B -m autotqft.search.pointed_bicharacter_calibration \
  --response "$RESPONSE_JSON" \
  --manifest "$AGENT_RUN_JSON" \
  --output "$CALIBRATION_OUTPUT"

"$AUTOTQFT_PYTHON" -B -m autotqft.search.pointed_bicharacter_calibration \
  --reopen --output "$CALIBRATION_OUTPUT"
```

The output is complete only when root-level `OBSERVATION.json` exists. A
partial root from a failed attempt is diagnostic output, not resume input.

Run a fixed supported finite-symmetry denominator only from a clean frozen
safe copy, with a fresh external output root. A small review boundary can be
used before continuing the identical campaign:

```sh
CAMPAIGN_OUTPUT="${AUTOTQFT_WORK}/braided-ty-v4-terminal"
"$AUTOTQFT_PYTHON" -B -m autotqft.search.finite_symmetry_campaign \
  --run-real --family braided-ty-v4 --output "$CAMPAIGN_OUTPUT" \
  --review-after-fresh-members 1

"$AUTOTQFT_PYTHON" -B -m autotqft.search.finite_symmetry_campaign \
  --run-real --family braided-ty-v4 --output "$CAMPAIGN_OUTPUT"
```

The second command may reuse only whole publicly reopened members under the
unchanged plan, commit/tree, pinned dependency contract, and exact inputs.
Partial member staging is orphaned and recomputed. Root-level `COMPLETE.json`
is written last; after it exists the campaign is terminal and `reopen()` is
the module's read path, not another run or resume operation. The supported
family keys are `pointed-quadratic-v4` and `braided-ty-v4`.

The `Z/2 x Z/4` pointed-quadratic constructor is currently a pre-S2
development surface, not a campaign key. Its focused test qualifies one
designated control and one selected automorphism-orbit mate; the finite audit
finds 30 parameter orbits but does not run their full SP2 partition. Operators
must not infer permission to run the remaining 62 parameters or label that
activity source-blind search.

The first bounded Z14 feasibility run is one mechanical slot, not the full
144-slot denominator. Run it only from the reviewed frozen commit in a visible
`tmux` session, with `JULIA_VERIFY_PROJECT` pointing to that safe copy and a
fresh external output directory:

```sh
Z14_SLOT_OUTPUT="${AUTOTQFT_WORK}/z14-mechanical-slot-001"
"$AUTOTQFT_PYTHON" -B -m autotqft.search.cyclic_near_group_z14_slot \
  start "$Z14_SLOT_OUTPUT" 1
```

After an interruption, the identical commit, Julia runtime binding, inputs,
ordinal, and output directory may use `resume` in place of `start`. Only an
already complete checkpoint is skipped, and only after current Julia deep
validation; partial numerical state is recomputed. `REQUEST.json` and
`progress.log` are operational state. `CHECKPOINT.json`, when present, is one
complete seed-to-exact slot and is still neither a complete category nor a
database result.

The selected next feasibility denominator is only the four mechanical
directions of the first exact branch. Use a new external root and two serial
invocations from one reviewed frozen commit:

```sh
Z14_SAMPLE_OUTPUT="${AUTOTQFT_WORK}/z14-first-branch-sample"
"$AUTOTQFT_PYTHON" -B -m autotqft.search.cyclic_near_group_z14_slot \
  sample-start "$Z14_SAMPLE_OUTPUT"
"$AUTOTQFT_PYTHON" -B -m autotqft.search.cyclic_near_group_z14_slot \
  sample-resume "$Z14_SAMPLE_OUTPUT"
```

`sample-start` evaluates only ordinal 1. `sample-resume` deeply reopens every
complete contiguous slot and may recompute an interrupted whole slot before
filling the suffix through ordinal 4. A later identical `sample-resume` is a
zero-new-work deep-reopen check. The sample root contains only its four slot
directories; keep terminal transcripts outside it. This is not a campaign or
a persistent aggregate result. Do not use either command to open the other
140 mechanical slots or an LLM arm.

The later constrained phase/linear-first Z14 survivor is currently a
claim-scoped route diagnostic, not another supported command. Do not copy its
interactive output into a checkpoint or database. Its first formal execution
must use the minimum reviewed extension of the existing slot/exact-artifact
owner from a clean committed safe copy; the roadmap owns that opening order.

Run repository structure and policy checks with:

```sh
"$AUTOTQFT_PYTHON" -B scripts/source_lifecycle_inventory.py --check
"$AUTOTQFT_PYTHON" -B scripts/development_gate_entry_inventory.py --check
"$AUTOTQFT_PYTHON" -B scripts/validation_gate_policy.py --check
```

The ordinary pre-push proposition is:

```sh
./scripts/prepush_suites.sh
```

It proves only the fixed development gate at the checked tree. It does not run
every claim-scoped experiment or mint a scientific milestone. Stronger G2--G6
checks are selected explicitly by the claim being changed or released.

## Running claim-scoped science

Before invoking a flat `prototype/*.py` or non-live Julia driver:

1. identify its named claim in a test, ADR, task, or dated report;
2. verify its source lifecycle and transitive source closure;
3. freeze exact inputs, output root, commit/tree, runtime, and expected terminal
   artifact;
4. distinguish a control from a real scientific observation; and
5. choose the applicable validation level from
   `scripts/validation_gate_policy.py`.

Do not infer a current command from a historical README paragraph. Git and
dated reports preserve old execution recipes; they are not necessarily
supported now.

## DeepSeek Harness surface

The proposal host is the external DeepSeek Harness (`dsh`), pinned by
`.agents/skills/deepseek-harness/references/pin.json`. Everything about
building, launching, and testing it is owned by
[integrations/dsh/README.md](../integrations/dsh/README.md) and its
[operator guide](../integrations/dsh/docs/OPERATOR_GUIDE.md). In short:

```sh
source .autotqft/env.local
export AUTOTQFT_DSH_BIN="$HOME/<work>/dsh-cli/node_modules/.bin/dsh"   # the pinned CLI, machine-local
cd integrations/dsh && corepack pnpm install && ./node_modules/.bin/tsc -b
node packages/bundle/lib/launch.js --mode run --program finite-symmetry \
  --route relay-openai --model <model> --effort high --slots 4 \
  --run-root "$AUTOTQFT_WORK/dsh-runs/$(date +%Y%m%d-%H%M%S)" "<task>"     # accounted run, inside tmux (--s1-task for the frozen S1 request)
node packages/bundle/lib/launch.js --mode web --port 3080 --program stacking \
  --route relay-openai --model <model> --run-root "$AUTOTQFT_WORK/dsh-runs/web-$(date +%s)"   # browser surface
python integrations/dsh/e2e/dsh_e2e.py --model <model> --route relay-openai --effort high   # interactive end-to-end test
python3 scripts/dsh_yield_report.py "$AUTOTQFT_WORK/dsh-runs"                   # yield by method label
python3 scripts/dsh_allocation_controller.py --program finite-symmetry "$AUTOTQFT_WORK/dsh-runs"   # allocation per ADR 0051 D3
```

`--identity-budget <seconds>` (or `AUTOTQFT_IDENTITY_WALL_SECONDS`) declares a
wall budget for the exact identity subprocess; exhaustion is reported as the
typed nonresult `unresolved`, never as a verdict. `--slots` is the run's
proposal budget, `--allocation` applies a controller-written split, and
`--dsh-patch` mounts one overlay (the composition smoke's keyless model).
`AUTOTQFT_DSH_BIN` (the pinned CLI) and `AUTOTQFT_DSH_CHECKOUT` (the pinned
source clone) belong in `.autotqft/env.local`.
Relay routes come from environment variable names only (`ANTHROPIC_BASE_URL`,
`ANTHROPIC_AUTH_TOKEN`, `AUTOTQFT_ANTHROPIC_MODEL`, `AUTOTQFT_CODEX_BASE_URL`,
`AUTOTQFT_CODEX_MODEL`, `OPENAI_API_KEY`); `DSH_HOME` always lives under the
run root outside the checkout; telemetry is disabled by the launcher. A run
root without `autotqft-dsh-run.json` is a failed attempt. Nothing produced on
this surface carries scientific, execution, resume, writer, or product
authority.

## Heavy computations

A route is known-long when prior runs reached long wall time, it enters an
opaque or unbounded algebra stage, or it covers a large exact denominator.
Roughly thirty minutes is an escalation reference, not a timeout. Inspect prior
logs and the transitive backend before launch; a renamed wrapper does not make
the same heavy stage new or cheap.

### Safe-copy rule

Run a known-long task from one clean, immutable checkout or equivalent frozen
snapshot. Keep its output outside the checkout and keep the primary `main`
worktree available for development. One checkout per heavy task is preferred.
Store the sole frozen snapshot under persistent local work storage, for example
`$AUTOTQFT_WORK/checkouts/<task>-<commit>`. Do not use a system temporary
directory for the only copy of a known-long task's checkout; temporary
checkouts are reserved for bounded disposable gates and probes.

Before launch, record:

- exact commit and clean tree;
- task name and complete command;
- frozen inputs and fresh output root;
- expected result/root artifact;
- progress source and watcher command;
- local resume boundary, if one exists; and
- measured CPU/memory concurrency budget.

Do not remove the checkout until all worker, verifier, replay, and terminal
assembly consumers have finished. Check process commands, working directories,
and `tmux` panes before cleanup.

### Visible process durability

Run the computation itself in a descriptively named `tmux` session. Use one
session per task and name its windows or panes `compute` and `progress`.
Running only the controlling client in `tmux` is insufficient.

The repository intentionally has no generic durable-supervisor service.
`tmux` supplies process lifetime and visibility; scientific recovery remains a
separate local contract. It survives a client disconnect but not a host reboot.
After a host interruption, first inspect the expected terminal artifact and
the task's declared whole-unit resume boundary; never infer resumability from a
live-looking progress log.

### Observability-before-launch

Before starting a known-long real run, exercise its progress path on the
smallest representative exact input and on a fake failure. Require:

- immediate entry and terminal events around every known expensive phase;
- an exact completed/total counter for finite loops;
- meaningful basis, queue, degree, protocol, or subphase movement for opaque
  symbolic algebra when available;
- elapsed time and exact input/output sizes on return; and
- byte-identical scientific output when the observation sink fails.

Never publish a percentage or ETA without a defensible denominator or measured
history. A watcher may show liveness and resource movement but cannot repair an
internally opaque phase.

The read-only progress renderer is:

```sh
"$AUTOTQFT_PYTHON" scripts/watch_operational_progress.py --help
```

Use its exact options recorded by the owning task. One watcher observes one
worker; it does not launch, supervise, resume, stop, or validate that worker.

### Minimal resume boundary

Resume may reuse only a whole independently closed unit when all relevant
scientific inputs, source bytes, environment/runtime bindings, rules, and
denominators match. Reopen the unit before skipping it.

Do not persist or reuse partial Newton iterations, partial Singular bases,
incomplete compiler output, or interrupted verifier state. Complete compiler
artifacts may be immutable inputs to a later verifier, and completed retained
results/databases may be immutable inputs to later stages, but neither is
attempt-resume state. Invalidated code or data are never retained merely to
save computation.

## Controlled concurrency

Heavy tasks may run concurrently only when their checkouts and writable roots
are independent and measured CPU/memory headroom is adequate. Decide in
advance which task yields at a natural local checkpoint if pressure rises.

Do not launch background work merely to occupy idle cores. Every process must
have a named scientific or validation purpose, one visible owner, and one
progress surface. Core development continues in the primary worktree while
the admitted long tasks run.

## External and formal lanes

External-source validation is a benchmark/evidence lane, not a prerequisite
for rapid search development. After configuring all pinned source inputs in a
separate local environment, run:

```sh
"$AUTOTQFT_PYTHON" scripts/check_environment.py external
```

The checker authenticates the configured source snapshots and the derived Kac
artifact. Individual reproductions remain owned by their tests and reports.

For the optional Lean lane:

```sh
"$AUTOTQFT_PYTHON" scripts/check_environment.py formal
```

Formal success applies only to the encoded theorem surface.

## Moving or repairing an installation

After moving a checkout or external data root:

1. update `.autotqft/env.local`;
2. recreate external directories;
3. re-instantiate and precompile the pinned Julia project;
4. discard or rebuild machine-bound sysimages and caches; and
5. rerun `core`, `theory`, and the focused changed-surface tests.

When a check fails, rerun the named command directly and preserve its complete
stderr. Report the profile, exact commit, command, exit status, and first
failing proposition. Do not “repair” a scientific artifact, frozen database,
or source snapshot in place to make a new implementation pass.
