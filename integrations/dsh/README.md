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
| profiles | `profiles/autotqft-run.cordis.patch.yml`, `profiles/autotqft-web.cordis.patch.yml`, `profiles/autotqft-lattice.cordis.patch.yml`, agent preset `profiles/agent-presets/autotqft` |
| Python worker | `prototype/autotqft/dshworker.py`; category programs under `prototype/autotqft/search/programs/`, separate lattice/numerical/comparison tools under `prototype/autotqft/realization/` |
| program skills | `.agents/skills/program-*` (only the selected role is copied into each run's `$DSH_HOME/skills`) |
| interactive end-to-end test | [e2e/dsh_e2e.py](e2e/dsh_e2e.py) |
| yield report | `scripts/dsh_yield_report.py` |

## Programs

| program | number | constructor | verbs |
|---|---|---|---|
| `rings` | 1 | proposal-only | `describe`, `propose` (returns `unsupported`) |
| `symmetry` | 2 | A1 levels 1–4 and fixed SO(5)₂, through the existing shared constructor path | `describe`, `stratum`, `propose`, `validate` |
| `finite-symmetry` | 3 | scoped pointed, TY, representation and quantum-group constructors; `describe` lists the current domains | `describe`, `stratum`, `parameter_orbits`, `propose`, `validate` |
| `gauging` | 4 | selected original-parent A4 quotient construction with an explicit section and supported cocycle | `describe`, `list_retained`, `propose`, `validate` |
| `extension` | 5 | quadratic forms on the abelian group `Z2 x Z4` (one split extension of `Z2` by `Z4`) | `describe`, `stratum`, `propose`, `validate` |
| `stacking` | 6 | complete scalar/matrix Deligne products and full subcategories; default pairs remain scalar braided | `describe`, `list_retained`, `list_subcategories`, `propose`, `validate` |
| `orbifold` | 7 | proposal-only | `describe`, `propose` (returns `unsupported`) |
| `free-exploration` | union | category constructors and method-development under one budget | `describe`; served programs retain their own verbs |
| `method-development` | loop | confined Python or explicitly granted Julia method; complete scalar/matrix N/F or N/F/R; proof and scoped identity separate (ADR 0057) | `describe`, `propose_method`, `run_method`, `validate`, `feedback`, `revise_method`, `conclude_method`, `list_methods`, `read_method`, `apply_method`, `compare_matrix` |
| `lattice-proposal` | separate role | general formula/v2 authoring and scoped research; no fixed constructor | `describe`, `read`, `write`, `check`, `propose`, `respond`, `recall`, `principle`, `search`, `fetch`, `calculate`, optional `algebra_expand` / `algebra_check` / `algebra_solve` |
| `operator` | separate web-only role | operations helper: inventory of run roots, fixed transitions through the existing prepared-task writers, human-approved tmux dispatch; no constructor, no science | `describe`, `inventory`, `inspect`, `prepare`, `dispatch` (approval-gated), `status` |

The `heavy` program flag describes a possible workload, not the computation
selected in a session. It remains visible in run accounting without preventing
small calls or free exploration. Before executing known-long work, use the
existing frozen-source and compute-lifetime requirements in
[AGENTS.md](../../AGENTS.md#long-computations); the launcher retains its tmux check.

The theory [case-study policy](../../docs/design/agentic-theory-control-and-proposal-experiments.md#candidate-specific-method-research)
targets generated matrix data and isolated mathematical program research.
The current worker accepts complete matrix outputs and runs confined Python or
explicitly launch-granted Julia methods. Generated code cannot spawn children
or write shared source. Complete positive proofs remain available to public
category/lattice consumers when identity is unresolved. Authorized methods
can be reused as untrusted source without a separate qualification or hash
gate; every generated category is independently verified. Neither receiving
nor reuse asserts distinctness, novelty or a method theorem. The
[method inspection and derivation entrypoints](../../docs/INSTALL_AND_OPERATE.md#generated-category-method-research)
expose authorized prior source, helpers, rationale and recorded feedback.
A local derivative names its predecessor without inheriting its grant
or verdict. Reuse is optional input access, not a required memory framework or
separate model-continuation milestone. Scientific usefulness and independent
receiving remain separately qualified claims. The
[receiving report](../../docs/reports/theory-matrix-fullchain-receiving-2026-09-21.md)
records actual downstream checks and the remaining physical-interpretation gap.

The normal category path is `propose → validate`: validation constructs only
missing data, verifies the complete presentation and retains its independent
proof. Complete method outputs need no construction. Identity is an optional
later `identify` or scoped matrix-comparison call, not part of validation.
It reads the original proof without construction or reverification; failure
does not invalidate a retained positive proof. The separate unverified
`materialize` verb is retired; historical run records are unchanged. A proof
alone establishes neither identity nor novelty. It is not automatic resume,
and existing outputs are never adopted or overwritten.

Category verbs' canonical output is ids, run-root paths, typed outcomes, and
identity status; candidate bytes and exact presentations stay in the run
root. An unsupported category program's `propose` is the typed nonresult
`unsupported`; it is not a statement about any object. `validate` routes one
candidate through the public evidence owner, whose retained root is the only
positive terminal; the model never decides validity.

`lattice-proposal` uses the same worker/tools/policy/accounting integration in
its own fresh session. It reads prepared complete category and research inputs,
authors drafts, checks/renders physical definitions, freezes versions and records
feedback decisions. It serves no category-verifier or numerical-study tool.
Its manifest is `programs/lattice-proposal/program.json`; the physical contract
is unchanged. See the [design](../../docs/design/lattice-proposer.md#executable-authoring-connection)
and [operating commands](../../docs/INSTALL_AND_OPERATE.md#lattice-proposer-session).
The `principle` verb retains construction hypotheses and reasoned revisions in
the existing research ledger. A fresh session can receive selected history,
exact-version checks and a new application brief through the
[construction research handoff](../../docs/design/lattice-proposer.md#construction-principles-and-scientific-self-evolution).
Importing research grants no program-installation or scientific-admission authority.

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
- **`autotqft-lattice`** (accounted authoring): selected by `--program
  lattice-proposal --lattice-task <prepared-root>` in run mode. The run manifest
  records proposal versions and responses separately from category candidates.
  Category slots, allocation and validation budgets do not apply. The current
  tool set offers prepared-text retrieval, draft authoring, public arXiv
  search/fetch and confined proposal calculations. The first execution backend
  is macOS Seatbelt; other platforms return unavailable. Research records and
  their nonresults remain distinct from independent evidence. An
  [actual-model pilot](../../docs/reports/local-codex-auth-lattice-pilot-2026-09-08.md)
  exercised one submission and feedback correction. Formula conformance and
  numerical results retain separate scientific checks.
- **`autotqft-numerical`** (accounted recovery): `--mode run --program
  numerical-study --numerical-task <original-root> --numerical-context
  <original-checkpoint>` reads and collects already admitted Study work. It
  can retry the same job identity, inspect/review, analyze or pause. Fresh Study
  research, experiments and measurements are retired. New numerical research
  uses ordinary physical files and the independent numerical package. Original
  scientific archives and the compute entry for already bound C stages remain
  readable/executable without recreating their producing agent.
- **`autotqft-comparison`** (accounted target-aware interpretation): selected by
  `--program target-comparison --comparison-task <prepared-root>`. It reads
  bound target/proposal and frozen numerical text, then freezes one separate
  assessment. There is no numerical execution or upstream-write tool. The
  [handoff](../../docs/design/lattice-proposer.md#frozen-comparison-and-proposer-continuation)
  checks original model/study correspondence and gives a fresh lattice proposer both
  the unchanged numerical analysis and comparison. Phase admission is separate.
- **`autotqft-operator`** (browser, unaccounted): selected by `--mode web --program
  operator --operator-roots <dir:dir>`. The `autoTQFT operator` preset sees the
  `autotqft_operator_*` tools only. `inventory` and `inspect` read run roots,
  prepared tasks, numerical tasks, execution receipts and retained categories in
  their current formats and list everything else as `unreadable`; `prepare`
  writes the next role's input under `<run root>/operator/tasks/` through the
  existing `lattice_task`, `proposal_check_program` and `study_handoff` writers
  from catalogued briefs (`--operator-briefs`); `dispatch` always stops at the approval panel and,
  once a human clicks **Allow once**, starts `launch.js` for that role in a fresh
  tmux session (`compute` and `progress` windows) whose run root lies under
  `<run root>/operator/runs/`. Records live in `<run root>/operator/` and the
  worker ledger; no run manifest is written and no free text reaches a role.
  The policy refuses to compose the operator outside `ask` mode. See the
  [operator guide](docs/OPERATOR_GUIDE.md#24-the-operator-surface).

The optional **`autotqft-files`** profile is selected with
`--program research-files --file-config <local-grants.json>` and an explicit
research task. It reads/writes granted ordinary files and submits detached
commands through C, without a scientific Worker. `pause` and `finish` end the
native turn with different meanings. See the
[ordinary-file operating guide](../../docs/INSTALL_AND_OPERATE.md#ordinary-file-numerical-research).
`research_job({})` discovers every authorized original with its status and
available costs, without reading command output. Select a returned `name` to
inspect its output tail; original logs and failure diagnostics remain available.
See the [compact-discovery receiving scope](../../docs/reports/compact-job-discovery-2026-10-20.md).
Submission names are local to the canonical research workspace. Two workspaces
may both submit `baseline12` in one execution pool. Once the original is known,
the adapter returns its stable execution name as `name`; use it to inspect,
stop or revisit the original. Repeating the workspace label also finds the
same job after reconnection. A changed command still requires a new label.
If lookup is unavailable or finds no original, the reply retains the supplied name so
recovery resolves the same original instead of creating another identity.
Local lookup shares the executor's request-publication lock; a genuinely
incomplete original still fails rather than authorizing another submission.
Existing unqualified originals keep their names and remain reusable; no jobs
are renamed. Local and PBS submissions use the same naming boundary, while C
retains global execution identities and shared resource accounting. A new
invocation or an alias for the same workspace does not create a new owner.

On Linux, the file launcher joins its own namespace cleanup before returning
bubblewrap's native exit status. An isolated, operator-owned bootstrap uses
kernel child adoption and waits for its children; unavailable adoption prevents
launch. This keeps bubblewrap's remaining init process inside the submitted
foreground lifetime. File/network grants and parent-death behavior are preserved.
Research scripts still need to wait for their scientific children. C retains
the original admission, occupation and cancellation rules, including its checks
for actual surviving computation. The
[Linux consumer qualification](../../docs/reports/fullchain-confinement-lifetime-2026-10-25.txt)
records the reproduced failure, selected boundary and validation limits.

The other role surfaces use one serial Python Worker per research run, independently
owned by tmux. Short file-based control calls admit and observe operations;
waiting or releasing the DSH connection does not cancel accepted computation.
A pending tool result supplies its operation identifier for `autotqft_operation`.
The direct stdio entry remains available to synchronous callers. See the
[shared lifetime boundary](../../docs/reports/shared-host-lifetime-2026-10-09.md).
Roles retain an empty scratch workspace, locally selected model routes and
`DSH_TELEMETRY_DISABLED=1`.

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

Category runs require an explicit question; the closed calibration's
`--s1-task` switch is rejected. `--slots` optionally sets a total experiment
allowance; omission imposes no total count limit. The policy's optional
`maxValidationRequests` setting independently limits verification/comparison
requests, not one request per proposal. Per-call bounds and execution grants
still apply. Both omitted limits are recorded as `null`, not as a zero budget
or a scientific denominator. `--allocation <file>` selects an
`autotqft-dsh-allocation@v1` split written by
`scripts/dsh_allocation_controller.py` and requires an explicit total `--slots`.

This category profile retains its source-blind, programme-tool exposure; it is
not a universal research entrance. Ordinary-file research or an external host
can directly use the independent theory package with selected inputs/runtimes.
Literature-informed research needs an authorized literature-capable host or
supplied sources; a missing search tool is not evidence of novelty. Do not
silently open a source-blind profile or funnel every method through its catalogue.

The launcher creates a fresh `DSH_HOME` under the run root, installs the
bundle into the profile with startup-only patches, copies the selected program
skill into `$DSH_HOME/skills` (category skills for category free exploration),
writes model routing into `settings.yaml`
(only routes with at least one model; `relay-openai` speaks the Responses
protocol and advertises `low`/`medium`/`high` reasoning efforts), creates an
empty workspace, and execs `dsh`. The run root receives `candidates/`,
`validations/<n>/` (retained roots written by the evidence owner),
`policy/budget.json`, `worker/ledger.json`, `worker.log`,
`session/session.jsonl`, `session/tool-ledger.json`, and
`autotqft-dsh-run.json` last; the per-run `DSH_HOME` is then deleted unless
`--keep-home` is given. An absent manifest leaves one-shot accounting unknown,
not necessarily failed: inspect the live process and launch mode. Web launches
write no such manifest. Existing complete proofs retain their own meaning.

The browser surface:

```sh
node packages/bundle/lib/launch.js --mode web --port 3080 --program stacking \
  --route relay-openai --model <model-id> --effort high \
  --retained-roots "<dir of retained roots>:<another>" \
  --run-root "$AUTOTQFT_WORK/dsh-runs/web-$(date +%Y%m%d-%H%M%S)"
```

The operator surface over an existing directory of run roots:

```sh
node packages/bundle/lib/launch.js --mode web --port 3081 --program operator \
  --operator-roots "$AUTOTQFT_WORK/dsh-runs" \
  --run-root "$AUTOTQFT_WORK/dsh-runs/operator-$(date +%Y%m%d-%H%M%S)"
```

Its dispatches inherit the launch's route, model and effort; the tmux command
sources `.autotqft/env.local` itself, so credentials never pass through the
worker. `AUTOTQFT_NUMERICAL_POOL` connects numerical dispatches to the shared
local pool through `numerical_jobs.prepare`. Optional `AUTOTQFT_JOB_MEMORY_BYTES`
and `AUTOTQFT_JOB_THREADS` supply additional per-job ceilings;
`AUTOTQFT_JOB_REVIEW_SECONDS` sets the review interval.

It prints the tokenized `dsh web:` URL; open it, start a session in the
`autoTQFT scratch` workspace, and talk to the `autoTQFT proposer` preset.
`--retained-roots` names directories whose immediate subdirectories are
retained roots (for `stacking` and `list_retained`); the current run's
`verification/` and original `validations/` roots are also included.
New stacking products supply complete data directly to the shared verifier;
their parent selections and construction origin remain in the research ledger,
not a second category envelope.

Options shared by both modes: `--route relay-anthropic|relay-openai|openai-codex`,
`--model`, `--effort <supported-effort>`, `--identity-budget <seconds>` (a
declared wall budget for the exact identity subprocess; exhaustion is the
typed nonresult `unresolved` at stage `identity`, never a verdict),
`--dsh-patch <file>` (one dsh `--patch` overlay; the composition smoke
mounts its keyless model this way), `--dsh-home`, `--no-tmux-check` (run
mode probes only; never for evidence runs).

For local tests, `--route openai-codex` reads the operator's existing ChatGPT
login through the optional read-only credential plugin and uses DSH's native
Codex transport. `AUTOTQFT_CODEX_HOME` selects the home; otherwise the existing
`CODEX_HOME` or `~/.codex` applies. It copies no auth file into DSH, imports no
Codex context/settings and uses no API-key fallback. Token renewal remains with
Codex. Every scientific role defaults to `gpt-6-astra` with effort `max` through
the shared launcher. CLI options override local environment model/effort values,
which override these defaults. Other models remain explicitly selectable;
there is no automatic weaker fallback. Account selection, model overrides and
backup-account order stay local. The browser E2E driver resolves its options
through the same launcher parser; see the
[operating instructions](../../docs/INSTALL_AND_OPERATE.md#local-codex-login-for-model-tests).

`--input-modalities` or local `AUTOTQFT_DSH_INPUT_MODALITIES` selects `auto`,
`text` or `text,image`. Automatic selection declares text/image input for the
project model; other models inherit their installed catalogue. Declare the
actual modalities for an uncatalogued replacement and qualify image delivery.
A text-only declaration makes DSH omit attachments before model inference.
The launch record preserves this declaration separately from image rendering.

The optional `--transport` (or local `AUTOTQFT_DSH_TRANSPORT`) passes the installed
provider's `auto`, `sse`, `websocket` or `websocket-cached` choice to the selected
route. Omission or an explicit empty value preserves the provider default;
support remains provider-specific. The choice is recorded in `launch.json`.
For a fresh native Codex run, `sse` can avoid a problematic WebSocket connection
without changing the model or login. This adds no retry of a partially emitted
response, account fallback or continuation of an incomplete tool write.

For numerical studies with pending jobs, the run host preserves review and
admission retry after an inference error. It retries reasoning after 30 seconds,
then backs off up to five minutes while continuing operational checks. Recovery
uses the same agent session, worker and accepted job identities; the next turn
re-reads evidence instead of replaying tool writes. Explicit interruption,
abort or a blocked/unclassified ending is not automatically retried. Detached
C work remains independent. If the host itself exits, resume an unfinished
study explicitly through its existing context and connection. This is neither
provider/account fallback nor a new durable supervisor, and retrying inference
does not mean numerical output has been scientifically reviewed.

When the selected adapter supplies them, both file hosts and Worker manifests
retain bounded provider error codes and request identifiers as `provider_code`
and `request_id`. These diagnostic fields do not grant retry authority: recovery
uses the adapter's classified failure code. An explicit provider code, including
an unknown or malformed value, disables the old runtime's exact-message fallback.
Raw messages, response bodies and headers are not copied into these records.
This receiver support does not upgrade the pinned runtime or recover facts lost
by an earlier adapter.

Role tools return structured results and own explicit resource pagination.
The launcher discards inherited `NODE_PATH` to prevent ambient module roots
from overriding the explicitly installed bundle. The bundle disables generic
spill previews and the pressure-triggered tool-result pruner. Both can break
structured results; the pruner can remove the middle of a just-requested page
before the next model call. Role tools retain explicit pagination, and ordinary
history summarization remains enabled. Complete delivery does not establish
model retention or understanding. This changes delivery, not the retained
scientific result or its authority.

Historical rank-16 stacking measurements combined complete verification with
the identity kernel's expensive automorphism census. They are not a timing or
mandatory budget for the current proof-only validation. Request identity only
when the question needs it; an identity timeout remains a separate nonresult
and does not discard the complete positive proof.

## Interactive end-to-end test

`e2e/dsh_e2e.py` exercises selected category programs through the browser.
The executable `PLAN` defines each request and its expected outcome, including
method research, revision and reuse controls. For each selected entry it:

1. starts the web surface in its own tmux session `autotqft-dsh-e2e-<program>-<unique suffix>` with
   `compute` and `progress` windows;
2. opens the printed URL in Chromium through Playwright and behaves like an
   operator: checks the workspace, preset, and model labels, types the
   request into the composer, sends it, and clicks `Allow once` whenever the
   approval panel asks for a validation;
3. waits for the worker ledger to show the expected typed outcome
   (`verifier_positive_identity_terminal` for `finite-symmetry`, `extension`,
   and the corresponding free-exploration controls; complete verification for
   `stacking` and `gauging`, with identity reported separately; `unsupported`
   for the proposal-only programs), for
   the model to stop, and for the typed outcome to be visible in the
   assistant transcript; a model that goes idle without the outcome fails
   the program fast;
4. reopens the actual evidence through the public category-input reader,
   requiring an identity only for entries that claim one; keeps screenshots,
   the worker ledger and the outputs needed by subsequent entries, and
5. closes the browser and its own tmux/worker processes. Stopped original runs
   remain readable by later entries; the driver removes its `runs/` directory
   after the complete chain unless `--keep` was selected.

```sh
source .autotqft/env.local
export AUTOTQFT_DSH_BIN="..."             # pinned CLI
conda activate instrMCPdev                # or any interpreter with playwright and Chromium installed
python integrations/dsh/e2e/dsh_e2e.py --model <model-id> --effort high --route relay-openai \
  [--programs finite-symmetry,stacking] [--headed --slow-ms 50] [--keep] [--report-root DIR]
```

The `gauging` entry needs an original-gauge D(A4) parent and is opt-in:
select `--programs gauging --retained-roots <parent-directory>`, where that
directory contains the original retained roots. Supplied roots
are read in place and are never removed by the driver. The scoped operation
checks the selected parent's complete data; a name or matching fusion ring
does not establish eligibility. Other research can use supplied categories
or method-development without this construction. A positive complete proof
with unknown identity remains usable input, without proving novelty or a
physical TQFT realization.

The report root must be fresh and separate from every supplied input. Its
default is `$AUTOTQFT_WORK/dsh-runs/e2e-reports/<timestamp>-<unique suffix>`.
It holds `e2e-report.json`, `screenshots/<ordinal>-<program>/*.png`, and
`ledgers/<ordinal>-<program>.json`. Original run outputs and server logs are
under `runs/`; no retained-proof copies or method transfers are made. To reuse
an earlier kept report, supply its parent directories as inputs and choose a
new report output. The test is claim-scoped and runs outside the
ordinary gate because it spends real model calls and verifier CPU.

## Checks

```sh
"$AUTOTQFT_PYTHON" -B prototype/autotqft/dshworker_test.py       # G1 entry of the ordinary gate
"$AUTOTQFT_PYTHON" -B -m autotqft.backends.proposal_test      # focused generic local/API transport, with PYTHONPATH=prototype
(cd prototype && "$AUTOTQFT_PYTHON" -B autotqft/realization/operator_program_test.py)  # G1: operator inventory, confinement, dispatch argv
"$AUTOTQFT_PYTHON" -B scripts/dsh_yield_report_test.py           # G0 entry of the ordinary gate
"$AUTOTQFT_PYTHON" -B scripts/dsh_allocation_controller_test.py  # G0 entry of the ordinary gate
./scripts/dsh_bundle_vitest.sh                                   # G2 selector: bundle tests, version pin, composition smoke
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" scripts/dsh_yield_report.py "$AUTOTQFT_WORK/dsh-runs"    # yield by the whole method label
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" scripts/dsh_allocation_controller.py --program finite-symmetry "$AUTOTQFT_WORK/dsh-runs"   # allocation per ADR 0051 D3
```

The host and agent do not decide validity or grant release authority. They
invoke the qualified scientific owners and report their original evidence;
host completion, complete verification, identity and product release remain
separate claims.
