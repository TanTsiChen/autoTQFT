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

For a bounded scientific regression without all-source qualification, use the
[targeted FP comparison](../sources/README.md#targeted-fp-scientific-comparison)
with an explicitly checked AnyonWiki snapshot. This does not require the Kac
runtime or a complete external-union campaign. Keep that environment separate
from source-blind search.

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
"$AUTOTQFT_PYTHON" -B -m autotqft.search.metaplectic_test
"$AUTOTQFT_PYTHON" -B -m autotqft.search.braided_ty_v4_test
"$AUTOTQFT_PYTHON" -B -m autotqft.search.pointed_quadratic_test
"$AUTOTQFT_PYTHON" -B -m autotqft.search.pointed_bicharacter_proposer_test
"$AUTOTQFT_PYTHON" -B -m autotqft.search.pointed_bicharacter_calibration_test
"$AUTOTQFT_PYTHON" -B -m autotqft.search.pointed_bicharacter_experiment_test
"$AUTOTQFT_PYTHON" -B -m autotqft.search.finite_symmetry_campaign_test
```

For development S1, put one local Codex command per line in the ignored
`.autotqft/local-codex-commands`, in preferred order. Each command owns its own
local Codex home and authentication; autoTQFT never reads either. A candidate
is skipped only when it is absent or returns an explicit credit/quota failure.
All other failures stop the run. Invoke the local contract with the exact model
name shared by those commands and one fresh output root outside the repository:

```sh
PROPOSER_OUTPUT="${AUTOTQFT_WORK}/v4-s1-proposal"
"$AUTOTQFT_PYTHON" -B -m autotqft.search.pointed_bicharacter_proposer \
  --contract development-local \
  --model "<local-codex-model-id>" \
  --output "$PROPOSER_OUTPUT"
```

The command writes `response.json`, the exact raw model output, and
`agent-run.json` last. It uses an ephemeral empty workspace and rejects any
observed tool call. Invocation-only overrides suppress project/global
`AGENTS.md`, memory injection/generation, local skill descriptions, plugins,
hooks, agents and web search; strict configuration rejects unsupported
settings. Ordinary Codex runtime instructions still exist: this is not a bare
API prompt or a claim that no runtime tools exist. Requalify the actual local
prompt-construction diagnostic after a CLI upgrade. No global configuration
or authentication is copied or edited. Credit-only command selection is local execution fallback,
not proposal retry. With a real accepted response and matching manifest, run the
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
New member results use `finite-symmetry-verified-category@v3-candidate`.
Keep their entire directory, including the content-addressed `.bin` files:
reopen validates the saved proposal bytes, complete spec, receipt and identity
without calling the constructor or native algebra. Removing a `.bin` file is
corruption, not a request to recompute it. Historical v2 members remain readable
through their original constructor-dependent check; no in-place upgrade or
completed-database rewrite occurs.

At a later product/release node, configure `AUTOTQFT_AGENT_ENDPOINT`,
`AUTOTQFT_AGENT_MODEL`, and any required `AUTOTQFT_AGENT_API_KEY` only in the
ignored local environment and rerun the same fixed proposal using
`--contract release-api`. Never copy a Codex auth file into these variables or
into the repository.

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

The `Z/2 x Z/4` pointed-quadratic constructor is not a campaign key. Its first
held-out S2 plan reserves the observed four-point control orbit and exposes 29
eligible orbit representatives. To generate the single four-slot model
response from its reviewed frozen safe copy, provide only the machine-local
command-name configuration to that process and use a fresh external output:

```sh
S2_PROPOSAL_OUTPUT="${AUTOTQFT_WORK}/pointed-z2-z4-s2-proposal"
"$AUTOTQFT_PYTHON" -B -m autotqft.search.pointed_quadratic_s2 \
  --run-local-codex --model "<local-codex-model-id>" \
  --output "$S2_PROPOSAL_OUTPUT"
```

The command validates and retains proposal/accounting bytes only. It does not
run the four model or four deterministic category slots, open a full-family
campaign, or authorize execution of all remaining source parameters. Never
copy a Codex authentication file into the safe copy or output.

After the response is frozen and the exact terminal-consumer commit is
qualified, run the matched denominator into another fresh external root:

```sh
S2_TRIAL_OUTPUT="${AUTOTQFT_WORK}/pointed-z2-z4-s2-trial"
"$AUTOTQFT_PYTHON" -B -m autotqft.search.pointed_quadratic_s2 \
  --run-trial --proposal "$S2_PROPOSAL_OUTPUT" \
  --output "$S2_TRIAL_OUTPUT"

"$AUTOTQFT_PYTHON" -B -m autotqft.search.pointed_quadratic_s2 \
  --reopen-trial --output "$S2_TRIAL_OUTPUT"
```

Each slot uses the public complete `N/F/R`/verifier/SP2/retention bridge.
`TRIAL.json` appears only after all eight retained member roots reopen. A
partial output root is diagnostic and cannot be resumed by this command.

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

The fixed constrained-phase Z14 survivor has a strict persisted
exact-invariant artifact, not a category or slot checkpoint. The exact
completion of the fixed `z14-plus-14-p1-q27-c1` source branch is available
through the existing CLI:

```sh
"$JULIA_BIN" --startup-file=no --history-file=no --threads=1 \
  --project="$JULIA_VERIFY_PROJECT" \
  prototype/jl/cyclic_near_group_z14_constrained_survivor.jl \
  complete FRESH-SOURCE-DIRECTORY
```

The destination must not already exist. The command retains both sign strata
in its exact proof and writes `root-1.json` and `root-2.json`, each with all
239 source equations checked. These are the two complete source inputs for
this fixed branch, not two category or novelty verdicts. Historical `build`
and `reopen` operations and completed artifacts are unchanged. This is a
from-zero computation, not resume; a partially written directory does not
establish completion of the two-root operation.

The existing
claim-scoped constructor consumes that artifact and emits only a complete
fusion-only proposal, after full source/context/path checks:

```sh
"$JULIA_BIN" --startup-file=no --history-file=no --threads=1 \
  --project="$JULIA_VERIFY_PROJECT" \
  prototype/jl/cyclic_near_group_cuntz_category_generate.jl \
  EXACT-INVARIANTS.json COMPLETE-NF.json relative_field
```

The optional `relative_field` argument applies to the full source equations
as well as compiler coefficients; it reuses only the field constructed in
that invocation. Omitting it retains ordinary QQBar arithmetic. The Julia
source-orbit function accepts the same `coefficient_arithmetic=:relative_field`
option, with complete source validation on every call. Neither option is a
resume mode or permission to accept an unchecked category.

The general closed-object Python owner can then verify and retain exactly
those complete bytes. Use a fresh external root; retain stderr outside it:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.verification.closed_object \
  verify COMPLETE-NF.json FRESH-VERIFICATION-ROOT --profile fusion_category
"$AUTOTQFT_PYTHON" -B -m autotqft.verification.closed_object \
  reopen FRESH-VERIFICATION-ROOT
```

These commands use the shared scalar/matrix execution owner. A complete heavy
workload remains a claim-selected run, not an ordinary development-gate command.
Run heavy cases from a qualified frozen safe copy in tmux under a declared
whole-process budget. The Python verifier launches a native child: a bounded
launcher must account for the whole process group, not leave an orphan after
timing out only the Python parent. The retired Cuntz replay wrapper is not an
alternative entrypoint.

`RECEIPT.json` is published last and binds every retained artifact. Reopening
checks the recorded complete closure without new algebra or comparison with
today's implementation fingerprint. A non-PROVED outcome remains non-PROVED;
an interrupted root is not resumable. Neither command computes category
identity or novelty. Exact source-orbit identity still needs its complete
parent-F and positive verification join; the roadmap owns trial execution order.

For an already PROVED complete multiplicity-free N/F presentation, use
`autotqft.identity.complete_scalar.compute_complete_scalar_fusion_identity`
on those exact canonical bytes. Its braided counterpart still requires
complete N/F/R. The shared native entrypoint accepts the explicit final
argument `fusion_category` for F-only identity; omitting it retains the
braided profile. Identity does not repeat coherence verification, and its
stored-envelope validator is not an independent invariant-value evaluator.
The former Atlas-F wrapper/driver is not a supported entrypoint.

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

### Lattice definition interpretation

The v2 format and public functions are documented in the
[lattice contract](design/lattice-model-contract-draft.md). With the environment
above loaded, inspect the same input through the individual components or
the unified entry point:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.lattice validate harness/contracts/examples/lattice-v2/square-fermion.json
"$AUTOTQFT_PYTHON" -B -m autotqft.lattice geometry harness/contracts/examples/lattice-v2/square-fermion.json
"$AUTOTQFT_PYTHON" -B -m autotqft.lattice local harness/contracts/examples/lattice-v2/square-fermion.json
"$AUTOTQFT_PYTHON" -B -m autotqft.lattice couplings harness/contracts/examples/lattice-v2/square-fermion.json
"$AUTOTQFT_PYTHON" -B -m autotqft.lattice model harness/contracts/examples/lattice-v2/square-fermion.json --render --resolved
"$AUTOTQFT_PYTHON" -B -m unittest autotqft.lattice.interpretation_test autotqft.lattice.release_test
```

`geometry` and `local` can inspect their own definitions without interpreting
H. `couplings` resolves their dependencies and prints contribution placements;
its `coefficient_display` strings are for inspection. Python consumers use
the exact scalar objects returned by `resolve_terms` or `interpret`.
`model` without `--render` prints counts. Definition errors exit with status 2.
The entry point constructs no eigenproblem and does not assess a phase.
Runtime uses SymPy 1.14.0 with Python 3.12; the v2 grammar checks in
`release_test` additionally use jsonschema 4.26.0. The
[release guide](design/lattice-model-v2-release.md) describes the accepted
profile and consumer obligations. The old candidate inputs below remain
readable under their own marker; their historical views are not regenerated.

Regenerate a checked view by redirecting `model INPUT.json --render` to the
corresponding Markdown file. The independent source-action tests, not the
renderer, check fidelity to the selected formulas. Package-specific numerical
adapters and their qualification remain separate work.

The claim-scoped hu handoff probe executes a pinned existing Julia worker:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.lattice.hu_worker_conformance \
  --hu-repository "$AUTOTQFT_HU_SOURCE" \
  --output "$AUTOTQFT_WORK/hu-worker-conformance"
```

Set `AUTOTQFT_HU_SOURCE` to a local repository containing commit
`7c6329ed45817c318da4cd6b2d04760374198028` from
`https://github.com/liangdonghu/autoTQFT`; the probe reads that Git object and
does not fetch or alter its checkout. It uses `JULIA_BIN` and
`JULIA_VERIFY_PROJECT` from the local environment, or explicit `--julia` and
`--project` arguments. The existing Julia project must have a readable manifest;
no package installation is performed. The output directory must be new and
outside this checkout.

Three cases of dimension 4 or 16 run with diagonal/dense representations and
original/diagnostic workers, for 12 executions, each with one thread. This is a
fixed conformance workload, not an ED size limit. `summary.json` binds source,
candidate, derived input, basis map and runtime hashes; its sibling files keep
raw results, matrix observations and logs. See the
[scoped result](reports/lattice-ed-input-conformance-2026-09-07.md) before treating
the command as evidence for a broader numerical claim.

Export the selected category-to-proposal/request example through the public
retained-result reader:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.lattice.target_handoff_example \
  --members-root "$AUTOTQFT_S1_MEMBERS" \
  --output "$AUTOTQFT_WORK/target-handoff-example"
"$AUTOTQFT_PYTHON" -B -m unittest autotqft.lattice.target_handoff_example_test
```

Set `AUTOTQFT_S1_MEMBERS` to the immutable S1 collection's member directory
containing the previously reviewed `deterministic-01` and `llm-guided-04`
records. The exporter pins their complete-spec hashes, calls public `reopen`
and `inspect_retained_result`, and performs the bounded interpretation and
source-action checks. The output must be a fresh directory outside the
checkout. It contains the generated target input, walkthrough, physical model,
staged request and exporter source. Compare the generated files to
`docs/design/examples/` when reviewing reproducibility. This command performs
no eigensolve or new category search. See the
[handoff review](reports/category-target-lattice-handoff-2026-09-07.md) for the
selected data, assumptions and missing observations.

## Category input for realization proposals

Export one supported immutable retained category, using the configured
environment and `PYTHONPATH=prototype`:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.category_input \
  "$AUTOTQFT_RETAINED_CATEGORY" --output "$AUTOTQFT_WORK/category-input.json"
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.category_input \
  "$AUTOTQFT_RETAINED_CATEGORY" --format markdown \
  --output "$AUTOTQFT_WORK/category-input.md"
```

Set `AUTOTQFT_RETAINED_CATEGORY` to one finite-symmetry retained-result
directory supported by the public reader, not a campaign parent, arbitrary
N/F/R file or external database record. Output parents must already exist and
output files must be fresh. The CLI rejects output inside the retained root,
including through a directory symlink. Omitting `--output` writes to stdout.
Keep outputs outside the checkout and retain the original evidence root. Both
views carry the full category input; the exporter does not perform a physical TQFT
interpretation or eigensolve. See the
[input boundary](design/category-proposal-input.md) for scope and next consumers.

The focused test generates three small complete categories through the real
writer/verifier, so it requires the configured native exact runtime:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest -v autotqft.realization.category_input_test
```

This test also checks read-only export, preserved origin and algebraic-root
values, corrupt/missing evidence, matching human/JSON views and fresh-output
behavior. Exporting an already retained v3 result starts no native process.

## Known-category realization reference study

This bounded control reuses the normal category writer, the existing pointed
interpretation and lattice v2 example, NumPy's complete dense eigensolver, and
hu's original spectrum diagnostics. It does not require a production ED worker
or modify the physical contract. See the
[design and measured results](reports/full-chain-reference-study-2026-09-08.md).

Use the configured Python/Julia environment, including the existing Julia
`JSON` dependency. Ensure the pinned hu object is available; this fetch adds
objects without checking out or modifying hu's branch:

```sh
git fetch --no-tags https://github.com/liangdonghu/autoTQFT.git \
  refs/heads/hu/lattice-numerics-architecture
export JULIA_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.reference_study \
  --output "$AUTOTQFT_WORK/known-category-reference" \
  --hu-git-repo . --max-dimension 256
```

The runner binds source commit `7c6329ed45817c318da4cd6b2d04760374198028`
and checks the module bytes; it does not silently follow a moved branch tip.
Output must be a fresh directory outside the checkout. This particular 2 by 2
control has eight qubits and dimension 256; the command's budget covers that
control only and establishes no typical production size or hard test limit.
No implicit boson cutoff, sector restriction or production dimension cap is
introduced by the reference solver.

To consume the two already completed category roots from an earlier run, add
`--retained-controls "$AUTOTQFT_WORK/earlier-reference"` and choose a fresh
output directory. The public reader checks those roots without rerunning
category computation. This is downstream use of complete inputs, not partial
solver resume. Output inside either retained category is rejected, including
through a symlink. A failed study keeps completed inputs and diagnostics and
writes `incomplete.json`; it does not become a physical refutation.

Review `report.md` and `report.json`, then `targets.json`, construction choices,
the precomputed study request and each point's proposal, model, conformance,
numerics and local-probe files. `states.npz` retains H, all energies and all
state columns in the declared full product basis; read it with
`numpy.load(path, allow_pickle=False)`. The original hu source, bridge, spectrum
inputs, complete prefix outputs and process log are retained separately.

Focused semantics and failure controls need no native runtime:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest -v autotqft.realization.reference_study_test
```

## Cyclic-double construction review

The [construction review](design/examples/cyclic-double-proposal-review.md)
provides a claim-scoped generator and an independent finite-action oracle.
With the configured Python environment and `PYTHONPATH=prototype`:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest -v autotqft.realization.cyclic_double_example_test
```

The sample's Python entry `model_definition(3)` in
`autotqft.realization.cyclic_double_example` returns the complete physical
document without loading a model template. Interpret or render it through the
existing lattice API. `check_all_columns(document, 3, (2, 2))` compares all
6561 columns against the independent integer-group formula; it builds no dense
matrix and performs no eigensolve. These extents and dimension describe the
selected control, not a default size or production limit.

`match_output(spec, coordinates, 3)` requires an explicit label-to-(flux,charge)
witness and complete scalar data. It checks the declared construction relation,
not category validity or physical realization. Read a completed category through
`category_input.export_category_input` first and retain its evidence root.
The tested known parameter is `pointed_quadratic_z3_z3.CONSTRUCTOR.build_parameter([0,0],1)`;
the existing category writer owns its verification and retention. Use fresh
external output directories for generated views and proposal files. This sample
has no live proposer CLI, discovery campaign or selected new numerical study.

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

The frozen category cohorts use one current command:

```sh
"$AUTOTQFT_PYTHON" prototype/causal_discovery_bounded_multi_n_runner_core.py \
  --rank 2 run --output-dir <fresh-output-outside-repo>
```

`--rank 2` selects all three released rank-one/two rings; `3` all four rank-three
rings and `4` all ten rank-four rings. This selects a frozen target, not an
operational rank cap or census claim. Rank3/rank4 are known-long routes: follow
the safe-copy, observation and admission rules below before running them.
Use `validate <result-file>` instead of `run --output-dir ...` to reopen a result
under its producing source context. The separate rank-two runner is retired;
historical results and recipes remain unchanged.

## DeepSeek Harness surface

The proposal host is the external DeepSeek Harness (`dsh`), pinned by
`.agents/skills/deepseek-harness/references/pin.json`. Everything about
building, launching, and testing it is owned by
[integrations/dsh/README.md](../integrations/dsh/README.md) and its
[operator guide](../integrations/dsh/docs/OPERATOR_GUIDE.md). In short:

```sh
source .autotqft/env.local
export AUTOTQFT_DSH_BIN="$AUTOTQFT_WORK/../dsh-cli/node_modules/.bin/dsh"   # the pinned CLI, machine-local
(cd integrations/dsh && corepack pnpm install --frozen-lockfile && ./node_modules/.bin/tsc -b)
node integrations/dsh/packages/bundle/lib/launch.js --mode run --program finite-symmetry \
  --route relay-openai --model <model> --effort high --slots 4 \
  --run-root "$AUTOTQFT_WORK/dsh-runs/$(date +%Y%m%d-%H%M%S)" "<task>"     # accounted run, inside tmux (--s1-task for the frozen S1 request)
node integrations/dsh/packages/bundle/lib/launch.js --mode web --port 3080 --program stacking \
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

After loading machine-local configuration inside a safe copy, resolve and
check `AUTOTQFT_DATA`, `AUTOTQFT_WORK`, `JULIA_DEPOT_PATH`, and
`JULIA_VERIFY_PROJECT` explicitly. Each must name the intended existing
external directory or that safe copy's Julia project; a path derived from the
primary worktree's current directory is not a valid binding.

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

### Memory budget and host safety

Use approximately **32 GB** as the current design budget for one complete
heavy task and its worker tree. The **8 GiB** toy-machine profile is a
preferred lightweight diagnostic, not an admission or automatic-stop limit.
Small controlled overruns of the design budget are acceptable when memory
growth and measured host headroom remain safe. Do not replace the old threshold
with a mechanical kill at exactly 32 GB, or treat the budget as unlimited.

Within that budget, prioritize time complexity and complete-workload elapsed
time over a smaller RSS peak. Use additional memory when a fixed-workload
comparison demonstrates a net time benefit, including preparation, verification
and cleanup. Prefer mathematical reduction and removal of repeated work;
do not add speculative caches or trade substantial time for already-safe space.
Track memory growth so a faster small case does not hide infeasible scaling.

Record bytes and units explicitly: GB is decimal and GiB is binary. Distinguish
the design budget, a comparison's optional performance target, and any actual
host-protection stop. A stop needs a task-specific safety reason; a benchmark
target does not supply one. Review the aggregate of concurrent task trees,
OS/development needs, RSS trend and compression/swap pressure, not only one
worker's peak. Reduce concurrency before proliferating memory-saving machinery.

Old 3/8/12-GiB experiments keep their original cost outcomes and immutable
outputs. Those targets do not block current complete-chain qualification.
Do not reuse a stopped experiment's launcher unchanged if it embeds such a
limit; prepare the selected next run with its current explicit budget instead.
The retained ring/campaign CLIs default optional memory stops to zero (off);
leave that contract intact rather than installing a new global watchdog.
New bounded comparisons still declare their time budget and terminal question;
changing memory policy does not authorize unlimited retries or old-job restarts.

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
