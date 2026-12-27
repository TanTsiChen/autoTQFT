# Operator guide: autoTQFT on DeepSeek Harness

This guide is for a person who runs the integration: it explains the two
surfaces, what to type for each program, what the typed outcomes mean, where
results land, and how to clean up. Design and rationale live in
[PRD.md](PRD.md) and [DECISIONS.md](DECISIONS.md); internals live in
[DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md); failures in
[TROUBLESHOOTING.md](TROUBLESHOOTING.md).

Nothing you do here grants scientific authority. The model proposes; the
exact completion, verification, identity, and evidence owners decide; you
watch and approve.

A person, script or external agent can use the headless research run in
section 3; the browser in section 2 supports interactive conversation and
approval. The separate operator surface is an optional operations helper,
not a required agent supervising every research run. The shared launcher
selects one role: `free-exploration` and `method-development` expose category
research, not a union of category, lattice and numerical contexts. See the
[method-research operating instructions](../../../docs/INSTALL_AND_OPERATE.md#generated-category-method-research)
for allowed inputs, execution grants and independent scientific products.
This documents the current integration, not a mandatory successor launcher or
search policy. The [deferred entry design](../../../docs/design/theory-development-execution-plan.md#research-entry-and-route-choice)
keeps mathematical route choice separate and leaves entry placement open.

## 1. Prerequisites

| Need | Where it comes from |
|---|---|
| repository environment | `source .autotqft/env.local` (`AUTOTQFT_PYTHON`, `AUTOTQFT_WORK`, Julia variables, relay variables) |
| pinned dsh CLI | installed machine-locally (for example `npm install @deepseek-ai/dsh@0.1.2-rc.1` under the work root); export its path as `AUTOTQFT_DSH_BIN` |
| built bundle | `cd integrations/dsh && corepack pnpm install && ./node_modules/.bin/tsc -b` |
| `tmux` | required for accounted runs and by the end-to-end test |
| a relay route | `ANTHROPIC_BASE_URL` + `ANTHROPIC_AUTH_TOKEN` (route `relay-anthropic`) or `AUTOTQFT_CODEX_BASE_URL` + `OPENAI_API_KEY` (route `relay-openai`, Responses protocol) |
| browser automation (e2e only) | a Python interpreter with `playwright` and its Chromium (the repository uses the `instrMCPdev` conda environment) |

Every command below runs from the repository root unless stated.

## 2. The browser surface (`--mode web`)

Start it inside a named tmux session so it survives your terminal:

```sh
tmux new-session -d -s autotqft-dsh-web -n compute \
  "source .autotqft/env.local && export AUTOTQFT_DSH_BIN=<path to dsh> && \
   cd integrations/dsh && node packages/bundle/lib/launch.js --mode web --port 3080 \
   --program free-exploration --route relay-openai --model <model-id> --effort high \
   --identity-budget 240 --run-root \"$AUTOTQFT_WORK/dsh-runs/web-$(date +%Y%m%d-%H%M%S)\" \
   2>&1 | tee \"$AUTOTQFT_WORK/dsh-runs/logs/web.log\"; sleep 86400"
```

The launcher prints one `dsh web:` line holding the loopback URL with a
one-time token; open that URL once (the token becomes a cookie). The page shows:

- the **autoTQFT scratch** workspace already selected (an empty directory
  under the run root);
- the **autoTQFT proposer** agent preset (skills and todo only; no shell,
  filesystem, web, or delegation tools);
- the model and reasoning effort you launched with;
- the composer, "Message or run a task...".

Type a request and press the send arrow. When the model calls a `validate`
tool, an orange **Waiting for approval** panel appears with the reason
"autoTQFT validation spends exact-verifier CPU"; click **Allow once** to let
the exact verifier run, or **Reject**. Tool calls, the skill load, and the
assistant's report render in the transcript; **Session log** downloads the
dsh session JSONL.

Watch progress in the tmux session: `tmux attach -t autotqft-dsh-web`. The
`compute` window shows the server; open a second window with
`tail -F <run root>/worker.log` to see the owners' progress events
(`AUTOTQFT_PROGRESS ...` lines for completion, verification, identity, and
publication).

Stop the surface with `tmux kill-session -t autotqft-dsh-web`. The run root
stays; delete it yourself when it is no longer evidence you want.

### 2.1 Programs and what to ask

`--program` selects which program's tools the session serves;
`free-exploration` serves every constructor-backed program at once.

| program | constructor | ask for | typical outcome |
|---|---|---|---|
| `finite-symmetry` | V4 bicharacters, quadratic V4/Z2 x Z4/Z3 x Z3, braided TY V4/E3, dihedral rotation orders 3–12, A1 levels 1–4, fixed SO(5)₂, untwisted S3 double and two S4-ring tensor constructions | "Read the program-finite-symmetry skill, choose a supported family and exact natural parameters, propose one slot, validate it, and report the typed outcome and retained references." | complete N/F/R plus applicable identity, or an explicit nonresult; V4's default domain admits 8 of the 16 binary matrix codes |
| `symmetry` | the same A1 levels 1–4 and fixed SO(5)₂, without a second implementation | "Read program-symmetry, describe, propose one a1-wzw slot with parameters [{level: 1}], validate, and report the typed outcome and retained reference." | complete N/F/R plus applicable identity or explicit nonresult; general root data/global forms remain unsupported |
| `extension` | quadratic forms on `Z2 x Z4` (64 codes) | same shape, "propose one slot on Z2 x Z4" | complete rank-eight proof; identity requires a separate request |
| `stacking` | complete scalar/matrix Deligne products and full subcategories; default pairs remain scalar braided | "List the retained roots, select the intended parents and complete output profile, propose and validate, then report verification and identity separately." | explicit matrix or N/F parents are supported; an N/F factor gives an N/F product, while two braided factors give N/F/R. Full product/child verification is separate from unresolved identity. Review known complete-path cost before a long selection |
| `free-exploration` | supported constructors plus method-development | "List the programs, choose a suitable constructor or propose and test an exact generated method, validate every candidate and use the feedback." | complete verified evidence with scoped identity, or a typed rejection/nonresult; no new tool installation |
| `method-development` | a generated Python or explicitly granted Julia method in the confined backend; complete scalar/matrix N/F or N/F/R, or an untrusted research report | "Read program-method-development and describe. Inspect authorized prior methods and feedback when relevant; develop a justified method or derivative, run it and verify every category output." | Complete proof may be retained with unresolved identity. `read_method` exposes source, rationale and feedback; a changed derivative names its predecessor without inheriting authority. `compare_matrix` checks a selected pair, not global identity or novelty. |
| `gauging` | original-parent A4 quotient construction with an explicit transposition section and a supported `cyclic_cocycle` | "Read program-gauging and describe. List the supplied roots, select the original-gauge D(A4) parent, propose an explicit section and cocycle, validate, and report verification and identity separately." | Complete N/F/R may be proved with unknown identity. The operation checks the original parent's complete data and the selected construction lineage; unsupported parents are not refuted categories. |
| `rings`, `orbifold` | none in this version | "Read the skill, call describe, propose one slot with a short sketch, report the typed outcome verbatim." | `propose` returns the typed nonresult `unsupported`; nothing is written |

For `dihedral-representation`, use `parameters: [{rotation_order: 3}]` or
another integer through 12. The group order is twice the rotation order.
The output has symmetric braiding, not modular TQFT data or a physical
on-site group action. Its ten-parameter window is not a finite-group census.

For `s3-drinfeld-double`, use `parameters: [{}]` and one slot, or select its
only point ordinal, 1. This is the existing fixed complete `Rep(D(S3))`
construction, not arbitrary groups or cocycles. Repeating it tests accounting
and exact deduplication, not novelty. Its complete N/F/R and optional exact
double-braiding summary are category input, not ribbon or physical symmetry
qualification. `a1-wzw` accepts `parameters: [{level: 1}]` through level 4;
`odd-metaplectic-so5` accepts `parameters: [{}]`.

For `s4-tensor-constructions`, choose
`parameters: [{construction: "representation"}]` or
`parameters: [{construction: "three-fermion-equivariantization"}]`.
Both have rank five and the same fusion ring, but different complete tensor
constructions and F. This is not a choice of R alone. Both have nontrivial
transparent sectors; neither supplies modular or physical symmetry data.

Stacking needs retained roots to stack. Pass `--retained-roots <dir>[:<dir>]`
naming directories whose immediate subdirectories are retained roots (for
example an earlier run's `verification/`, or `validations/` for original
archives); both locations in the current run are included, so a free-exploration
session can validate a finite-symmetry slot and then stack it with itself.

### 2.2 Reading a typed outcome

`validate` returns one of:

| outcome | meaning |
|---|---|
| `verifier_positive_identity_terminal` | complete verification and a supported exact identity are retained; follow the returned `retained_root` rather than assuming an archive type |
| `verifier_positive` | the complete category/proof is retained; identity is not computed, so no distinctness or novelty follows |
| `verifier_rejection` | a typed parameter/contract refusal or a bound verifier rejection; only a recorded `DISPROVED` mathematical check is a counterexample |
| `unresolved` | a runtime, resource, budget or incomplete-input stop; read `stage_reached`, `verification_outcome` and any separately retained proof. New attempts with a successfully retained complete positive proof remain `verifier_positive` after an optional identity failure; older recorded outcomes are not rewritten |
| `unsupported` | an explicit construction-domain stop or a bound verifier `UNSUPPORTED` record; `stage_reached` distinguishes them, and neither refutes the category |

The redundant unverified `materialize` tool is retired. `validate` invokes
completion only when data must be constructed. Complete method outputs go
directly to verification and independent proof retention; identity is separate.
`propose` returns
`proposed` slots or `malformed_or_off_stratum` for a code outside the
stratum. A retained root is evidence owned by autoTQFT; it is not novelty and
not a census entry. A typed nonresult is not a statement about the object.

Finite-symmetry and extension proposals accept exact constructor
`parameters`, or their existing codes/point ordinals, never both. For example,
`{"slots":1,"parameters":[{"matrix":[[0,0],[1,0]]}]}` selects one V4
bicharacter. `stratum` returns an explicitly partial view: one-based `start`,
default `limit:16`, maximum 32, unchanged full source metadata and
`next_start`. Do not confuse a returned page with the full denominator or read
all parameter points when direct mathematical input suffices. The closed S1
`task` verb is retired; a run's supplied question is not a tool result.

`complete_verification_root`, when present, identifies this attempt's whole
reopenable proof under `verification/NNNN`. It can survive a later identity
failure; validity alone is not a discovery or distinct-category search yield.
An identity stage label by itself never establishes `verification_proved`.
Method feedback names a complete positive proof with unknown identity
`complete_verified_identity_unresolved`; it remains usable category input.
Inspect the original typed verification record, not the reason text, to distinguish
`mathematical_counterexample` from `contract_rejection`.

### 2.3 The identity budget

`--identity-budget <seconds>` (environment `AUTOTQFT_IDENTITY_WALL_SECONDS`)
bounds Python canonical-N preparation and native exact identity execution
under one process deadline, not completion, verification or all later Python
result checks. A retained complete category remains `verifier_positive` when
identity is uncomputed. Direct complete-method validation also preserves this
positive on an identity configuration/runtime/write failure, recording the
reason separately; that failure cannot discard its independent proof. Older
records may say `unresolved` at stage `identity`; read the original proof and do
not promote it to distinctness.
The selected rank-16 V4 product has completed in a qualified roughly
thirteen-minute run; the older 240-second probe remains unresolved at its
own budget. This is not a prediction for every product. Unset means no limit;
use the known-long frozen-copy/tmux procedure and a declared experiment budget.

### 2.4 The operator surface

The operator is an operations helper over a directory of existing run roots.
It shows what each run reached, prepares the next role's input through the
repository's existing writers, and starts that role only after you approve.
It is not a scientific role: nothing it says or prepares is evidence.

```sh
tmux new-session -d -s autotqft-dsh-operator -n compute \
  "source .autotqft/env.local && cd integrations/dsh && \
   node packages/bundle/lib/launch.js --mode web --port 3081 --program operator \
   --operator-roots \"$AUTOTQFT_WORK/dsh-runs\" \
   --run-root \"$AUTOTQFT_WORK/dsh-runs/operator-$(date +%Y%m%d-%H%M%S)\" \
   2>&1 | tee \"$AUTOTQFT_WORK/dsh-runs/logs/operator.log\"; sleep 86400"
```

Open the printed URL. The session uses the **autoTQFT operator** preset. Ask
for the inventory; the model calls `autotqft_operator_inventory` and reports
rows: dsh run roots with program, mode, terminal state and recorded stage,
prepared tasks, numerical tasks, execution receipts, retained categories, supplied
physical targets and `unreadable` entries (older formats, foreign directories, damaged files) with
their reason. Rows sharing the original target input share a `thread`.

Ask it to prepare a step. `autotqft_operator_prepare` takes a transition name
and paths under the scanned roots, a revision id, or a catalogue name, with
the transition's advertised profile and numeric options. Briefs come from the
repository example plus `--operator-briefs`. Fresh numerical preparation and
dispatch are retired from this surface; historical numerical tasks and execution
receipts remain readable. New numerical research uses the ordinary-file host.
There is no free-text argument. The prepared input lands under `<run root>/operator/tasks/`
and appears in the inventory.

For a [supplied physical target](../../../docs/INSTALL_AND_OPERATE.md#selecting-a-lattice-target),
inspect the `supplied_target` entry. Prepare `lattice_task` with the original
JSON file in `category_root` and a matching catalogued brief. This path needs
no retained category or TQFT calculation.

For a retained category that needs topological predictions, match the validation's `retained_root_reference` to the
`result_id` in the theory run's `tqft_reports`. Supply the listed paths as
`tqft_reports` to preserve the original reports. To compute a new report
instead, select `qualify=true` for the category or specify both
`spin_extension_root` and `spin_selection` for a selected spin refinement.
The optional `qualification_seconds` and `spin_seconds` apply separately.
Paths must be inside the operator inventory. See the
[selection and evidence requirements](../../../docs/INSTALL_AND_OPERATE.md#category-level-topological-qualification).

For a profile-specific calculation, select `interpretation_profile`.
The general profile saves the same single qualification result as `qualify`.
An `interpretation` file supplies research notes, not computed predictions.
The matrix profile also
takes `interpretation_witness` and `interpretation_seconds`. File paths are
confined to the scanned roots. Follow the existing
[supplied-witness instructions](../../../docs/INSTALL_AND_OPERATE.md#category-program-handoff)
for the exact input and scope. An unavailable optional interpretation does not
invalidate the complete category or confer a physical claim.

Ask it to dispatch. `autotqft_operator_dispatch` stops at the orange
**Waiting for approval** panel with the reason "autoTQFT dispatch starts a role
session in tmux with real model and compute spend". **Allow once** starts the
role: a tmux session `autotqft-<program>-<stamp>-NNNN` with a `compute` window
running `launch.js` (run mode, the launch's own route/model/effort, a fixed task
sentence) and a `progress` window tailing the role's `worker.log`. The role's
run root is `<run root>/operator/runs/NNNN-<program>/`. **Reject** records
nothing and starts nothing. Closing the operator page or its tmux session does
not stop a dispatched role. When the role exits, its `compute` window prints
`autotqft dispatch <session> finished` and the session stays open for
inspection; close it yourself with `tmux kill-session -t <session>` after
reading the pane and the run root.

`autotqft_operator_status` reports whether the dispatched tmux session is still
alive, whether its run root has `launch.json` and `autotqft-dsh-run.json`, the
terminal state and a bounded log tail. Attach with `tmux attach -t <session>`
to watch or intervene yourself; the operator has no stop, retry or resume tool.

Records: `<run root>/operator/tasks/NNNN-<transition>.json` (what was prepared
from which inputs), `<run root>/operator/dispatches/NNNN.json` (the exact argv,
environment keys, tmux session and spawn observation), and the `operator` field
of `worker/ledger.json`. The approval itself is in the dsh session log. No run
manifest is written for the operator session.

Numerical dispatches connect to the shared local pool when
`AUTOTQFT_NUMERICAL_POOL` is set. Optional `AUTOTQFT_JOB_MEMORY_BYTES` and
`AUTOTQFT_JOB_THREADS` supply explicit per-job ceilings; omission preserves
their absence. `AUTOTQFT_JOB_REVIEW_SECONDS` sets the review interval. The
receipt is written next to the prepared task and passed as
`AUTOTQFT_NUMERICAL_EXECUTION`.
Without a pool the numerical role runs its in-process dense pilots only.

## 3. Accounted runs (`--mode run`)

An accounted run is one agent turn over one program with the policy in
`deny` mode and a run manifest written last. Run it inside tmux:

```sh
tmux new-session -s autotqft-dsh-run
source .autotqft/env.local; export AUTOTQFT_DSH_BIN=<path to dsh>
cd integrations/dsh
node packages/bundle/lib/launch.js --mode run --program finite-symmetry \
  --route relay-openai --model <model-id> --effort high \
  --run-root "$AUTOTQFT_WORK/dsh-runs/$(date +%Y%m%d-%H%M%S)" \
  "Read the program-finite-symmetry skill. Propose four slots with distinct codes and validate the first. Report the typed outcomes verbatim."
```

The process exits 0 when the manifest's terminal state is `completed` and
1 otherwise. `--no-tmux-check` allows a bounded local probe outside tmux
(never an evidence run); `--keep-home` keeps the per-run `DSH_HOME` (it is
deleted after the manifest by default). `--slots N` is the run's proposal
allowance when explicitly selected; omission imposes no total count limit.
`propose` calls are charged for
the candidates actually written, or every admitted experiment when the verb
declares `slots_charged` (`method-development`). The policy's optional
`maxValidationRequests` independently bounds verification/comparison requests.
Neither total is derived from a per-call maximum. A call beyond an explicit
allowance is denied as `budget_exhausted`; omitted limits are recorded as `null`.
Execution grants and per-call argument bounds still apply. Category runs use
an explicit question, recorded by `session.task_sha256`; the closed-S1
`--s1-task` flag is rejected. `--allocation <file>` applies
an `autotqft-dsh-allocation@v1` split, requiring an explicit total `--slots`, between deterministic and
model-selected proposals. `--method-roots a:b` names external research roots whose
untrusted generated methods the `method-development` program may list, inspect
and apply, or use as explicit predecessors of changed local methods.
It also permits explicitly selected original report data as method inputs or
supplied matrix witnesses; the linked method guide defines the common selector.
Confined method inputs may also select ordinary JSON using `input_path` within
the current or an authorized root; no category or finding wrapper is required.
A run uses `run_method` for its own methods; repeated inputs are allowed.
Historical outcomes are feedback, not method certification; every reused category
is validated again. Explicit withdrawal blocks unchanged application, not
inspection and reasoned derivation. For symmetry plus generated high-rank/matrix
research, follow the existing
[method launch instructions](../../../docs/INSTALL_AND_OPERATE.md#generated-category-method-research):
selected inputs, confined Python/Julia grants, the separate request deadline,
complete N/F versus N/F/R and downstream handoff.

Read the manifest with any JSON tool, or summarize many runs:

```sh
PYTHONPATH=prototype "$AUTOTQFT_PYTHON" scripts/dsh_yield_report.py "$AUTOTQFT_WORK/dsh-runs"
```

The report groups by program, route, model, ruleset, and effort and counts
runs, candidates, allowed and denied validations, terminal positives,
verifier rejections, unresolved stops, distinct identities among the scanned
runs, and complete validation CPU per terminal positive.
Parent directories are scanned recursively up to each manifest/launch boundary;
overlapping or aliased roots do not multiply counts. An actual nested run must
be selected explicitly. Web-mode launches are not accounted one-shot runs.
The JSON/text reports disclose missing or invalid terminal manifests rather
than silently omitting them: `selected_run_count` includes those boundaries,
`manifest_intake_complete` records whether every selected terminal was readable,
and `unaccounted_runs` identifies the gaps. Missing accounting means unknown
attempts and cost, not zero or proof of interruption; the run may still be live.
Such a launch prevents allocation changes unless it names a different program.
No terminal is reconstructed from launch/worker data. Starts without either
record and unavailable provider/research costs remain outside this accounting.
Non-directory input roots are rejected; copied run trees are not deduplicated.

`candidates` counts emitted artifacts. `proposal_occurrences` additionally
counts failed parameter/composition/read attempts recorded in the existing
worker ledger, with deterministic, model-selected and unattributed subtotals.
Missing or contradictory accounting is unknown, not zero. Keep the ledger;
do not rewrite old runs to fill missing labels. The allocation controller
includes these recorded failures in its per-slot attempt denominator, never
as verified terminal evidence. It also retains available attempts and costs
from failed, interrupted or otherwise non-completed selected runs; dropping
those runs cannot justify a favorable allocation. Any such run, unreadable
selected manifest, incomplete accounting or incomparable method label keeps
the calibration split. This is a limit on automatic reallocation, not a veto
on further proposals or earlier proofs. Unrelated programs stay outside the
comparison. The policy's emitted-candidate budget is unchanged.

Validation CPU includes both the worker process and its children for every
allowed request, including failed/repeated validations. The old `verifier_cpu`
fields remain child-process-only diagnostics; they cannot compare native and
Python validation cost fairly on their own. Equal-yield allocation uses
`validation_cpu_per_distinct_identity`; absent measurements provide no
tie-break. Allocation preserves every proposal occurrence and final recorded
disposition, but charges each actual validation request once even if several
occurrences share a candidate. The report counts all requests and retained positives. Historical
proofs are not revoked or rewritten by these accounting views. A candidate's
summary follows its current validation attempt: a retry starts unresolved
without borrowing an earlier terminal reference or identity. Every earlier
validation and retained result stays separately readable and selectable for
handoff. This measures
validation CPU, not model/provider cost or whole research latency.

## 4. Run root layout

```text
<run root>/
  launch.json                 launch parameters (mode, program, route, model, effort, budget, tmux session name)
  candidates/                 structured parameters/envelopes or complete method/stacking inputs; follow each ledger artifact
  verification/NNNN/          independent closed proof; inspect its outcome, not just directory presence
    CONSTRUCTION.json         optional subject-bound construction information, not additional proof authority
  identities/NNNN.json        separately recorded exact identity where computed
  worker/ledger.json          the worker's ledger, checkpointed after every request and before each validation
  worker.log                  the owners' progress events and any traceback
  policy/budget.json          proposal, validation, and denial counters (and the allocation, when one applies)
  session/contract-violations.json   present only when the manifest violated its contract (terminal accounting_mismatch)
  session/session.jsonl       the dsh session log (accounted runs); session/tool-ledger.json
  autotqft-dsh-run.json       the run manifest, written last (accounted runs only)
  web.json                    workspace registration (browser surface only)
  method-experiments/         <name>/v000k/{STATEMENT.json, method.py.txt or method.jl.txt, kit.py.txt (Python), RATIONALE.md, experiments/NNNN/}, <name>/CONCLUSION.md, reused/<root>/<name>/v000k/
  workspace/                  the empty scratch workspace
  dsh-home/                   the per-run harness home (browser surface; accounted runs delete it unless --keep-home)
```

Older runs may contain `validations/NNNN/RESULT.json` archives. Their scoped
original reader remains available; new runs do not emit a second category copy
there. A retained complete positive proof survives a later optional identity
failure. Use the selected validation when an operation also needs its recorded
identity or research provenance.

`worker/ledger.json` is the quickest place to see what happened: candidates
with their outcomes, validations with stage, seconds, verifier CPU, and
identity id, program proposals, and typed errors. It also owns method/version
operational state, lineage, recorded failure diagnoses and conclusions; no
separate version/index/diagnosis metadata copies are written. Sources,
statements and experiment evidence remain under
`method-experiments/`; no qualification or source-hash lifecycle is produced.
`read_method` also returns `conclusion_rationale` from a stopped method's
existing `CONCLUSION.md`. Missing explanatory text is reported separately;
the method's recorded stop and withdrawal restrictions remain in force.

## 5. The interactive end-to-end test

```sh
source .autotqft/env.local; export AUTOTQFT_DSH_BIN=<path to dsh>
conda activate instrMCPdev        # or any interpreter with playwright + Chromium
python integrations/dsh/e2e/dsh_e2e.py --model <model-id> --route relay-openai --effort high
```

The browser interpreter needs Playwright and Chromium. Repository outcome
classification and retained-evidence reads use `--python` (default:
`AUTOTQFT_PYTHON`), with the repository import path supplied by the driver.
The browser interpreter does not need the repository's Python dependencies.

The driver's executable `PLAN` defines the selected requests and expected
outcomes, including method research, revision and reuse. Each entry
starts a web surface in its own tmux session `autotqft-dsh-e2e-<program>-<unique suffix>`, opens the
URL in Chromium, checks the workspace, preset, and model labels, types the
request from section 2.1, clicks **Allow once** whenever asked, waits for the
expected typed outcome in the worker ledger and for the model to stop, checks
that the assistant transcript shows the outcome, reopens any retained root
through the evidence owner, and then closes the browser, kills the tmux
session and the worker's process group. The stopped original run stays
readable for later entries until the whole chain ends.

Useful flags: `--programs a,b` to select, `--headed --slow-ms 50` to watch
the browser, `--keep` to retain original run roots and logs, `--report-root DIR`
to select a fresh output separate from supplied inputs,
`--timeout` (default 1200 s per program), `--idle-grace` (default 90 s: the
driver fails a program fast when the model stops without the outcome).

The parent-consuming `gauging` entry is opt-in: use
`--programs gauging --retained-roots <parent-directory>` containing a complete
original-gauge D(A4) parent root. The driver reads supplied roots in place and
does not delete them. Its complete-verification check reopens the actual
proof even when category identity is unsupported or unresolved; that check
does not establish identity, novelty or a physical phase. Other category
research remains independent of this scoped construction.

The report root (`$AUTOTQFT_WORK/dsh-runs/e2e-reports/<stamp>-<unique suffix>`
by default) holds `e2e-report.json`, `screenshots/<ordinal>-<program>/*.png`
(landing, typed, sent, approval, outcome, final), and
`ledgers/<ordinal>-<program>.json`. Original runs and their server logs live
under `runs/`, which is removed after all entries finish unless `--keep` is
set. Later entries use those original roots directly, without copied proof
containers or moved method files. Prior reports are never reused as output:
select a new report directory when consuming their retained inputs.
Exit code 0 means every program passed.

## 6. Cleanup

- Browser surface: `tmux kill-session -t <session>`; the run root stays.
- Accounted run: nothing to stop; the run root is the evidence.
- End-to-end test: the driver removes only its newly created
  `<report root>/runs` after the chain finishes, including failure exits.
  With `--keep`, that directory retains the original outputs and server logs
  (which carry tokenized URLs). Remove it only after all consumers finish;
  supplied parent directories never belong to this cleanup.
- If a session was killed mid-validation, check `pgrep -f autotqft.dshworker`
  and the Julia processes it spawned; the driver kills the worker's process
  group, a manual `tmux kill-session` does not.

## 7. Environment variable reference

| variable | who sets it | meaning |
|---|---|---|
| `AUTOTQFT_PYTHON`, `AUTOTQFT_WORK` | `.autotqft/env.local` | repository interpreter; writable work root for run roots |
| `AUTOTQFT_DSH_BIN`, `AUTOTQFT_DSH_CHECKOUT` | `.autotqft/env.local` | the pinned `dsh` CLI executable; the pinned source clone |
| `AUTOTQFT_SLOTS`, `AUTOTQFT_ALLOCATION` | operator (`--slots`, `--allocation`) | proposal budget; allocation document path |
| `ANTHROPIC_BASE_URL`, `ANTHROPIC_AUTH_TOKEN`, `AUTOTQFT_ANTHROPIC_MODEL` | shell / env.local | route `relay-anthropic` (a model name is needed unless it is the selected route) |
| `AUTOTQFT_CODEX_BASE_URL`, `OPENAI_API_KEY`, `AUTOTQFT_CODEX_MODEL` | env.local | route `relay-openai` (Responses protocol at the base URL) |
| `AUTOTQFT_DSH_ROUTE`, `AUTOTQFT_DSH_MODEL`, `AUTOTQFT_DSH_EFFORT` | operator (or launcher flags) | selected route, model, reasoning effort |
| `AUTOTQFT_RETAINED_ROOTS` | operator (`--retained-roots`) | path-separated original retained roots for parent-consuming programs, including stacking and gauging |
| `AUTOTQFT_METHOD_ROOTS` | operator (`--method-roots`) | colon-separated research roots for untrusted method inspection/reuse and explicitly selected report or ordinary JSON inputs; no additional method/version quota |
| `AUTOTQFT_METHOD_EXECUTION` | category research launch owner; local environment | Optional JSON with `backends`, `seconds`, `memory_bytes`, `output_bytes`, optionally `max_literal_degree` and `max_literal_bits`; explicit Python/Julia allocation and exact-input bounds. See the [method launch contract](../../../docs/INSTALL_AND_OPERATE.md#generated-category-method-research) for defaults and scope. No shared diagnostic default, source-writing, network or child-process expansion. Destination reuse needs its own grant. |
| `AUTOTQFT_IDENTITY_WALL_SECONDS` | operator (`--identity-budget`) | declared identity wall budget |
| `AUTOTQFT_OPERATOR_ROOTS`, `AUTOTQFT_OPERATOR_BRIEFS` | operator (`--operator-roots`, `--operator-briefs`) | colon-separated directories the operator surface scans; optional brief catalogue |
| `AUTOTQFT_NUMERICAL_POOL`, `AUTOTQFT_JOB_THREADS`, `AUTOTQFT_JOB_MEMORY_BYTES`, `AUTOTQFT_JOB_REVIEW_SECONDS` | env.local / shell | shared local numerical pool, optional per-job ceilings and review interval passed to `numerical_jobs.prepare` |
| `AUTOTQFT_CHECKOUT`, `AUTOTQFT_RUN_ROOT`, `AUTOTQFT_PROGRAM`, `AUTOTQFT_DSH_PROFILE`, `AUTOTQFT_WORKSPACE`, `AUTOTQFT_POLICY_MODE`, `AUTOTQFT_TMUX_SESSION` | launcher | consumed by the bundle patches and the worker |
| `DSH_HOME`, `DSH_TELEMETRY_DISABLED=1` | launcher | per-run harness home under the run root; telemetry off |

Never commit any of their values; the repository holds names only.
