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

The closed three-group GAP trial replays at the preserved qualification source
named in the [control-owner report](reports/theory-control-owner-contraction-2026-09-11.md).
From that checkout, its historical
`prototype/gap_rep_character_fusion_trial_candidate_test.py RETAINED_TRIAL.json`
checks the complete character/full-N record without GAP or a new producer.
This is not a command in the current checkout and never rewrites the record.
Current complete representation-category construction uses the shared Python
owner. For example, after loading the local environment, write a **fresh**
untrusted output outside the checkout:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.completion.representations dicyclic OUTPUT.json --parameter 5
"$AUTOTQFT_PYTHON" -B -m autotqft.completion.representations affine OUTPUT.json --parameter 5
"$AUTOTQFT_PYTHON" -B -m autotqft.completion.representations a4 OUTPUT.json
```

Use a distinct new output for each command. `dihedral` also accepts an integer
parameter; `--name` changes only descriptive metadata. Each result still needs
the ordinary closed-object verifier and applicable identity owner. Construction
does not invoke a verifier or admit a category. Full native verification and
known-minute-scale regression run from a fixed copy with the configured Julia
runtime; broader parameter costs require their own preflight. The consolidated
native consumer is `prototype/jl/finite_group_matrix_rep_category_test.jl`,
including the original scalar and matrix equations, negatives and progress
controls. The old native producer and thin generation/replay commands are
retired; their completed records and producing sources remain unchanged.
No replacement GAP exporter is added, and A4 matrix identity remains separate.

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
```

For a complete scalar braided proposal, the existing writer can also retain
the full verification from its single execution:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.finite_symmetry \
  --run-real --source-root "$AUTOTQFT_PROPOSAL_ROOT" \
  --source-candidate candidate.json --output "$AUTOTQFT_WORK/category" \
  --verification-output "$AUTOTQFT_WORK/complete-verification"
```

Set `AUTOTQFT_PROPOSAL_ROOT` to the existing method-labelled proposal and its
referenced artifacts. Both output roots must be fresh, separate, outside the
checkout, and have existing parents. Omit `--verification-output` for the
unchanged compact result. The API keyword is `verification_output_directory`;
`autotqft.verification.closed_object.reopen_closed_execution(path)` reads that
complete proof without a process. This option retains actual input, source,
runtime and proof bytes through the existing writer, not a second verification
or a new archive schema. A completed proof may remain if later identity fails:
it proves validity, not successful search completion or automatic resume. It
does not backfill missing attachments in historical compact results. Known-long
constructors/tests still require a frozen safe copy and monitored `tmux` task.

For a reviewed development-local proposal, put one local Codex command per
line in the ignored
`.autotqft/local-codex-commands`, in preferred order. Each command owns its own
local Codex home and authentication; autoTQFT never reads either. A candidate
is skipped only when it is absent or returns an explicit credit/quota failure.
All other failures stop the run. Invoke the local contract with the exact model
name shared by those commands and one fresh output root outside the repository.
The following V4 command remains a transport control, not an unsaturated search
question; new questions use the existing `run_local_contract` with their own
reviewed prompt and response validator:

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
not proposal retry. The fixed S1 aggregate producer is retired; do not launch a
new four-plus-four calibration to test a code refactor. New candidate inputs
use the public finite-symmetry bridge above. The closed S1 aggregate reader and
its exclusive accounting layer are also retired from current main. Read an
original completed S1 aggregate with its producing checkout (`e3e5edf3`) and
that checkout's recorded command. Current code continues to construct, verify,
identify and retain every individual V4 candidate; it does not recreate the
old aggregate or fill in missing historical attachments.

An original aggregate is complete only with root-level `OBSERVATION.json` and
all of its publicly checked members. A partial root from a failed attempt is
diagnostic output, not resume input.
New member results use `finite-symmetry-verified-category@v3-candidate`.
Keep their entire directory, including the content-addressed `.bin` files:
reopen validates the saved proposal bytes, complete spec, receipt and identity
without calling the constructor or native algebra. Removing a `.bin` file is
corruption, not a request to recompute it. Historical v2 members retain their
original constructor-dependent check and may need the exact producing checkout
to resolve missing construction bytes. A current-code hash mismatch does not
refute their categories. Fresh current N/F/R reproduction is a separate check;
no in-place upgrade or completed-database rewrite occurs.

At a later product/release node, configure `AUTOTQFT_AGENT_ENDPOINT`,
`AUTOTQFT_AGENT_MODEL`, and any required `AUTOTQFT_AGENT_API_KEY` only in the
ignored local environment and rerun the same fixed proposal using
`--contract release-api`. Never copy a Codex auth file into these variables or
into the repository.

The closed two-family finite-symmetry campaign is retired. Current proposals
use the common worker and complete-category bridge, not another aggregate
campaign. Preserve the original 32-point V4 and 64-point TY-V4 results in place.
TY-V4's original aggregate reader runs from producing source `ef03ebaa`;
it reopens all 64 members and their 20-class partition. The earlier V4 source
`785b4611` has a reader that reruns native F-validity algebra: classify that
route as a computation, not a cheap no-process read. Neither completed result
is resume input, and current code must not remint its old plan or code binding.

The `Z/2 x Z/4` pointed-quadratic recorded S2 plan retains the
64-point/30-orbit denominator and 29 eligible representatives.
The fixed S2 prompt, model launcher, aggregate reader and eight-slot producer
are retired without a replacement wrapper. The general local proposer and
complete constructor remain available. The following is a historical command:
run it from the preserved producing source (`ddeefe30`), not current main.

```sh
S2_TRIAL_OUTPUT="${AUTOTQFT_WORK}/pointed-z2-z4-s2-trial"
"$AUTOTQFT_PYTHON" -B -m autotqft.search.pointed_quadratic_s2 \
  --reopen-trial --output "$S2_TRIAL_OUTPUT"
```

The reader checks every retained member, not just `TRIAL.json`. Its original
response schema binds the original constructor-dependent plan; rebuilding a
plan with today's source does not recreate that historical observation. Current
complete-input reproduction uses the ordinary bridge and a fresh output root,
not patched plan identifiers or an in-place result upgrade. A partial old root
remains diagnostic and cannot be resumed by the reader.

The closed S2 three-database comparison likewise uses producing source
`38b5f858` or `91aeaafa` for its corresponding original result. Its bound
reference scope and every invariant file must match that result; a similarly
named derived-data directory is not necessarily the same input. Current
selected comparisons use the existing reference-input and exact fibre owners,
not a recreated S2 aggregate.

The fixed scope's fresh `freeze_reference_scope` producer is also retired.
Use `solver_verifier_three_database_reference_scope.prepare_reference_inputs`
with the original scope and
its exact invariant roots for a selected current rank/N comparison. Scope
reading validates recorded provenance and the bound frozen policy, not current
producer hashes; it does not rerun or authenticate native source extraction.
The full invariant and complete-fibre checks still apply. Reexecuting the old
fixed producer requires its preserved source, not a wrapper on current main.

The historical Z14 first-branch mechanical sample is closed. Its dedicated
trial/slot CLI is retired, with no replacement campaign or compatibility
wrapper. The [trial record](reports/z14-seed-trial-readiness-2026-09-01.md)
identifies producing commits `0b0e0753` and `88a08b57`, frozen inputs and
complete diagnostic outcomes. A selected historical replay uses that source
and the original data read-only; do not resume it against current code, remint
its checkpoints, or reopen the other 140 old slots as current search.
This retirement does not remove the generic numerical/exactification kernels
or change another workflow's conservative resume boundary. Current selected
Z14 work uses exact source completion and the public complete-category consumer
below, not the obsolete mechanical trial.

The fixed constrained-phase Z14 survivor has a strict persisted
exact-invariant artifact, not a category or slot checkpoint. The exact
completion of a selected source branch is available through the existing CLI;
omitting the branch key selects `z14-plus-14-p1-q27-c1`:

```sh
"$JULIA_BIN" --startup-file=no --history-file=no --threads=1 \
  --project="$JULIA_VERIFY_PROJECT" \
  prototype/jl/cyclic_near_group_z14_constrained_survivor.jl \
  complete FRESH-SOURCE-DIRECTORY
```

Append a key such as `z14-plus-14-p1-q27-c2` to select another exact base.
The destination must not already exist. The command retains both sign strata
in its exact proof and writes `root-1.json` and `root-2.json`, each with all
239 source equations checked for each surviving root. An exactly excluded
branch writes no roots. Source vectors are not category or novelty verdicts.
The default branch retains its original provenance and root ordering. The
obsolete fixed numerical `build` and summary-only `reopen` modes are retired;
the strict `CyclicNearGroupInvariantArtifact.load_exact_invariant_artifact`
reader and general refinement/exactification kernels remain. A selected replay
of that old producer uses its historical source, not restored wrappers or
rewritten artifacts. This is a
from-zero computation, not resume; a partially written directory does not
establish completion of the two-root operation.

Before allocating proposals to other Z14 branches, use the existing native
`CyclicNearGroupInvariantTarget.screen_z14_branch(branch)` over representatives
from `cyclic_branch_automorphism_orbits`. It returns both signs as exact
necessary-condition exclusions or `UNRESOLVED`; screen survival alone is not
a solution. `complete_z14_branch` now completes the representative source
systems by certified linear/quadratic elimination. The complete denominator and original fixed-branch
controls run together in `prototype/jl/cyclic_near_group_invariant_target_test.jl`.
Run that known-minute-scale qualification in a frozen copy, not the development
worktree. No partial matrix or basis is a resume unit.

The existing native constructor consumes that artifact and emits only a complete
fusion-only proposal, after full source/context/path checks:

```sh
"$JULIA_BIN" --startup-file=no --history-file=no --threads=1 \
  --project="$JULIA_VERIFY_PROJECT" \
  prototype/jl/cyclic_near_group_cuntz_category_generate.jl \
  EXACT-INVARIANTS.json COMPLETE-NF.json relative_field
```

The optional `relative_field` argument applies to the full source equations
as well as compiler coefficients; it reuses only the field constructed or
exactly reconstructed in that invocation. Omitting it retains ordinary QQBar
arithmetic. The Julia source-orbit function accepts the same `coefficient_arithmetic=:relative_field`
option, with complete source validation on every call. Neither option is a
resume mode or permission to accept an unchecked category.

For a complete source with already proposed field coordinates, the constructor
accepts the same code-free coordinate format described below:

```sh
"$JULIA_BIN" --startup-file=no --history-file=no --threads=1 \
  --project="$JULIA_VERIFY_PROJECT" \
  prototype/jl/cyclic_near_group_cuntz_category_generate.jl \
  EXACT-INVARIANTS.json COMPLETE-NF.json relative_field \
  --coefficient-coordinates-stdin < SOURCE-COORDINATES.json
```

The public `autotqft.completion.cyclic_near_group.complete` API accepts these
canonical bytes as `coefficient_home_raw`. Every use checks the field embedding,
all actual source/conjugate images and every original source equation before
complete Cuntz/F construction. The source and generation formats are unchanged;
coordinates are an optional arithmetic proposal, not a cached validation or
partial-state resume. Keep that proposal with local experiment inputs when
measuring or reproducing arithmetic cost.

The endomorphism progress count is the number of directly evaluated predicates,
not an overall category percentage. After complete action/U/rho premises, the
constructor checks covariance on each group-factor generator and emits
`RHO_COVARIANCE_DERIVED_BY_GROUP_LAW` with separate `direct_relations` and
`covered_relations` counts. Whole-group coverage here follows by composition,
not sampling. Older frozen workers retain their original literal denominators;
do not reinterpret their counts or hot-patch them to match current code.
The rho Gram check similarly emits `RHO_ORTHOGONALITY_DERIVED_BY_ADJOINT`:
all image norms and one triangle are directly checked, the opposite triangle
follows by the actual adjoint operation, and the full range sum remains a
separate check. Its direct count is not a change to the covered equations.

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
For a matrix input with an already proposed complete exact coefficient home,
the same `verify` command accepts `--coefficient-coordinates COORDINATES.json`.
The native `CoefficientFields.coefficient_home_coordinates(home;
encode_scalar=Verify.Exact.serialize_qqbar)` exports those arithmetic data;
use an ordinary JSON writer. The Python API accepts their frozen bytes as
`coefficient_home_raw`. The coordinate document contains only `fields` and
`values`: base-first monic polynomials and exact roots, then exact scalar/value
coordinate pairs in complete recursive power bases. Rational coordinates are
canonical `p/q` strings. It contains no executable code, saved solver state or
validity assertion.

This optional route avoids rediscovering a supplied field and its coordinates;
it does not skip field/embedding, coefficient/conjugate or category checks.
The verifier's existing receipt stores and binds the original coordinate bytes.
Bad arithmetic proposals remain operational nonresults. Reopen uses those retained
bytes without algebra or today's source, as before. Exporting coordinates or
reading an old native log does not produce a new closed-object receipt.

Run heavy cases from a qualified frozen safe copy in tmux under a declared
whole-process budget. The Python verifier launches a native child: a bounded
launcher must account for the whole process group, not leave an orphan after
timing out only the Python parent. The retired Cuntz replay wrapper is not an
alternative entrypoint.

The Z5-only verification, compilation and legacy bundle readers are retired
from current execution. Original Z5 verification/equivalence envelopes reopen
at their preserved producing or qualified pre-cut source; no completed data
is migrated or subjected to current-code resume rules. Use the public cyclic
result command below for a new source, and the existing closed-object reader
for ordinary retained complete parent proofs.

Supply the full declared parent selection to
`solver_verifier_category_v2_candidate.plan_selected_partition(subjects, pairs)`.
It returns one `next_pair` or a terminal selected `partition`; only qualified
terminal pair dispositions are inputs. A caller-selected family is not proof
of an external inventory or entire mathematical domain. The dedicated Z5
planner remains retired, without an alias.

The Z5-specific fresh pair CLI is also retired. Build the proved-parent family
with the existing family owner, call
`solver_verifier_matrix_equivalence_executor.execute_exact_matrix_presentation_pair`,
then pass its execution and the complete parent artifact bytes to
`cyclic_near_group_seed_survivor_category_v2_handoff.adapt_matrix_pair_execution`.
The existing partition/archive functions consume that result. The closed
historical pair-envelope adapter remains available at its preserved source,
not as another current producer or reader.
The existing `build_terminal_partition_closure`,
`archive_terminal_partition_closure` and `reopen_terminal_partition_archive`
APIs take an explicit `subject_schemas` tuple. Omit it only for the unchanged
historical `complete-exact-nf-presentation@v1` registry. For modern complete
matrix parents, supply `subject_schemas=("spec@v3",)`. For an actual mixed pair,
use `subject_schemas=("complete-exact-nf-presentation@v1", "spec@v3")` on both
archive and reopen. Other profiles, mixed inputs under a single-profile
registry and reopening with a different registry are rejected. These are
selected fusion-category partitions, not braiding, general GL identity or
family-coverage claims. The old registry and completed bytes are not rewritten.

For complete cyclic C*-normal forms, the same handoff owner provides
`archive_cyclic_theorem_partition(selected_scope, source_parents, output_directory)`.
Fix the entire scope with `build_selected_scope` before execution. Its members
must use `CYCLIC_THEOREM_RULESET`, complete fusion presentations and their exact
positive receipt references; do not reuse historical `equivalence@v2` subjects
under a different name. Supply one `(source_bytes, ClosedObjectExecution)` per
member, resolving completed parents through the shared closed-object reader.
The fresh entrypoint checks every source/Cuntz/F/metric join once and constructs
the complete theorem partition. Saved premise reports are not execution inputs.
Reopen its result with `reopen_terminal_partition_archive(..., theorem_pairs=True)`
and the same explicit `subject_schemas`. This is a recorded dependency and
theorem-graph check, not new algebra or authentication. The
[qualification report](reports/z5-theorem-partition-2026-09-10.md) defines the
selected complex-linear fusion-equivalence scope and adverse controls.

`RECEIPT.json` is published last and binds every retained artifact. Reopening
checks the recorded complete closure without new algebra or comparison with
today's implementation fingerprint. A non-PROVED outcome remains non-PROVED;
an interrupted root is not resumable. Neither command computes category
identity or novelty. Exact source-orbit identity still needs its complete
parent-F and positive verification join. The historically named cyclic entrypoint
supplies that join for either existing cyclic or explicit noncyclic finite-abelian
exact-invariant input. Both use the same complete constructor:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.cyclic_near_group \
  run EXACT-INVARIANTS.json FRESH-NEAR-GROUP-RESULT
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.cyclic_near_group \
  retain COMPLETE-CONSTRUCTION-ROOT COMPLETE-PROOF-ROOT FRESH-RETAINED-RESULT
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.cyclic_near_group \
  reopen FRESH-NEAR-GROUP-RESULT
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.cyclic_near_group \
  inspect FRESH-NEAR-GROUP-RESULT
```

It uses relative-field arithmetic by default (`--arithmetic qqbar` selects the
qualified alternative), performs full construction/verification, and writes
`IDENTITY.json` last. An interrupted root is incomplete and is never resumed.
`retain` is the alternative when complete `source.json`, `spec.json` and
`generation.json` already exist and the proof root has a matching positive
`RECEIPT.json` with all its artifacts. It writes fresh evidence without changing
those inputs or rerunning construction/verification; incomplete or mismatched
components are rejected. Retain, reopen and inspect do not launch Julia.
`inspect` emits the complete exact N/F presentation, original source and
generation, positive receipt, scoped source orbit, coordinate conventions and
an N-checked finite-abelian invertible-object group when the label map applies. R is
absent, not disproved; no unitary, pivotal/ribbon or physical interpretation is
supplied. Preserve the original retained root: this JSON is not a portable
proof archive. Large F tables make its stdout correspondingly large. The
Python `inspect_retained_result` interface additionally returns the original
raw bytes for exact downstream reference binding. Matrix/NF receiving by the
lattice proposer is a separate full-chain integration, not the scalar export.

The separate source/Cuntz/F/metric theorem checker still supports only its
qualified cyclic profile; the new noncyclic input does not broaden it. To check
that correspondence against an already positive complete proof root, use:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.evidence.cyclic_near_group \
  check-source-parent EXACT-INVARIANTS.json COMPLETE-PROOF-ROOT
```

This read-only check launches Julia, reconstructs every source/F coordinate,
requires complete byte equality with the resolved parent, and checks all
identity-Gram metrics and associator isometries. It reuses the parent proof
without repeating pentagons. Progress is on stderr; stdout is a bound check
report, not a category-pair proof or a saved state that can skip future checks.
Wrong source/parent correspondence or a failed supplied metric does not refute
category existence. Historical completed data and proofs are not reminted.

This fusion-only cyclic source identity is not
braiding, unrestricted GL, novelty or a product result. Known-heavy inputs
still require the frozen-copy/tmux/process-group policy above; no hidden
per-call timeout or supervisor is installed. The roadmap owns trial execution order.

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

The focused test generates four small complete categories through the real
writer/verifier, so it requires the configured native exact runtime:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest -v autotqft.realization.category_input_test
```

This test also checks read-only export, preserved origin and algebraic-root
values, corrupt/missing evidence, matching human/JSON views and fresh-output
behavior. It also checks V4 and recorded Z/2 x Z/4 maps against complete N,
wrong/duplicate/missing coordinates, historical v2 storage, original
construction reads and explicit task-resource transport. Optional complete
proof retention is checked against the same single real verification call,
invalid destinations and a later identity failure. Exporting an already
retained v3 result starts no native process or constructor; v2 keeps its
historical constructor replay and reports unretained construction artifacts.

For v3, `export_category_input(root)["construction_context"]` supplies the small
index. Pass a reference from its `recorded_construction.references` to
`autotqft.evidence.finite_symmetry.read_retained_artifact(root, reference)` to
obtain the original bytes. The existing lattice-task `resources` argument
accepts `(flat_name, "reference", raw_bytes)`; full-chain owns automatic staging.
Never promise task access to unstaged files or use provenance-only code
references as current-source fallbacks. The index alone is not an archive.

The N-only controls require no native runtime:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest -v \
  autotqft.realization.category_input_test.FusionGroupMapTest
```

For a frozen test copy, load machine-local environment configuration from its
own checkout before changing directories if it derives paths from the current
directory. A snapshot nested under work storage must explicitly retain the
real external data/depot root in its ignored local environment; a path derived
as the checkout's sibling can instead select an empty depot. Then select the
frozen source/project and run the pinned runtime probe before complete-category
tests. Do not change dependency pins to repair
a launch-path error.

## Physical input for numerical consumers

Prepare the v2 consumer view on the trusted proposal/handoff side:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.numerical_input \
  harness/contracts/examples/lattice-v2/square-fermion.json \
  --output "$AUTOTQFT_WORK/numerical-model.json"
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.numerical_input \
  harness/contracts/examples/lattice-v2/square-fermion.json --render \
  --output "$AUTOTQFT_WORK/numerical-model.md"
"$AUTOTQFT_PYTHON" -B -m unittest autotqft.realization.numerical_input_test
```

Output files must be fresh and their parent must exist. The JSON remains
`lattice-model@v2`; the Markdown renders the transferred definition, including
resolved supports. Retain the source privately for identifier/unit correspondence.
Only the generated view belongs in numerical input. This command neither runs
numerics nor creates an isolated agent session. The focused tests check model
semantics and information transfer without an eigensolver. See the
[input boundary](design/numerical-input.md) for scope and limitations.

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
The tested known parameter is `pointed_quadratic.Z3_Z3.build_parameter([0,0],1)`;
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

For the scoped AnyonWiki shipped-F/R calibration, use the retained
`db_verify_julia.py` exporter/classifier and then `db_roundtrip_julia.py` on
its `verdicts.json`. The extra `db_closed_loop.py` wrapper is retired. The
comparison report must use a fresh filename; existing reports are not
overwritten. This compares exact derived T with admitted rational candidates
from source decimals, not exact source identity, S, or category equivalence.
For explicit classifier concurrency, call `db_verify_julia.export_phase` and
the existing `verify_parallel.py` command with its `jobs` argument before
the same comparison. Both forms require a fresh external work root and the
same known-long admission rules; no new workflow or resume format is added.

The multiplicity-free L0 algorithms use one command,
`prototype/jl/l0_exhaustion_campaign.jl`. Its `run` action retains reference v1;
`run-partial-v2` and `run-incremental-v3` select the existing candidate profiles.
Each takes a positive rank, fresh external root and `--code-snapshot`, with
optional `--prefix-depth` and `--operational-max-new-subtrees`. A positive
subtree limit leaves all other units pending; zero disables it. Candidate
profiles retain their one-to-four-thread/runtime requirements and no-release
claim. `replay` uses the plan's profile and freshly executes every subtree;
`status` checks saved units without computing new ones. Historical campaigns
require their bound source, while completed canon reads do not require today's
implementation hashes. Apply the heavy-run rules before a real large window.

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

### Category-program handoff

Inspect a category program's actual run before explicitly selecting one of its
retained validation ordinals. `AUTOTQFT_CATEGORY_RUN` names that run and
`AUTOTQFT_RESEARCH_BRIEF` names an English proposal brief. Set
`AUTOTQFT_VALIDATION_ORDINAL` to the selected entry reported by inspection.

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.category_handoff inspect \
  "$AUTOTQFT_CATEGORY_RUN"

"$AUTOTQFT_PYTHON" -B -m autotqft.realization.category_handoff prepare \
  "$AUTOTQFT_CATEGORY_RUN" --validation "$AUTOTQFT_VALIDATION_ORDINAL" \
  --profile strict-pointed-v4-positive-ribbon@v1 \
  --brief "$AUTOTQFT_RESEARCH_BRIEF" \
  --output "$AUTOTQFT_WORK/lattice-task-01"
```

Success produces a normal lattice-proposer task with complete category data,
a separately checked interpretation and the original category-run feedback.
Use it with the lattice session below. Exit 3 returns a structured non-ready
category or unavailable interpretation and creates no task; exit 2 reports an
invalid or inconsistent input. A same-run duplicate remains a usable known
target. This command does not launch category verification, a model or numerics.
The [input design](design/category-proposal-input.md#category-program-output-to-a-proposal-task)
specifies the source joins and the interpretation's limited mathematical scope.

### Local Codex login for model tests

The optional `openai-codex` route reuses a file-based ChatGPT login through
DSH's native pi-ai Codex transport. It requires no API key. Select your own
home and an available model in the local shell:

```sh
export AUTOTQFT_CODEX_HOME="/path/to/your/codex-home"
node integrations/dsh/packages/bundle/lib/launch.js \
  --program finite-symmetry --route openai-codex \
  --model <model-id> --effort <supported-effort> --slots 1 \
  --run-root "$AUTOTQFT_WORK/dsh-runs/local-login-01" \
  'Read the program skill and describe the available proposal interface.'
```

Run inside a named tmux session, or add `--no-tmux-check` for a bounded local
probe. The same route works with the lattice session below. Home resolution is
`AUTOTQFT_CODEX_HOME`, then the existing `CODEX_HOME`, then `~/.codex`. The file
must contain a current ChatGPT login with JWT access-token expiry and account
claims. OS keyring-only logins are not imported by this adapter. See the
[official Codex authentication documentation](https://learn.chatgpt.com/docs/auth#credential-storage).

The host reopens `auth.json` for each request and supplies only the access
grant to the native provider. It does not persist credentials, expose auth files
through agent tools, import Codex instructions/history/configuration, or fall
back to an API key. The official provider endpoint is retained; ambient relay
URLs are not applied. Expired or soon-expiring tokens fail with a redacted
diagnostic. Refresh the selected login with Codex outside the run and retry;
this adapter never rotates refresh tokens or writes the source file.

Account paths, model choices and any backup-account order are machine-local
settings, not project defaults. Keep them outside version control (for example
in the ignored `.autotqft/env.local`). Never copy auth into a checkout, task
input, run home or report. An operator may retry a quota-exhausted attempt with
another explicitly selected local home and a fresh run root; there is no hidden
account rotation. Preserve the failed attempt as an operational failure.
As with other routes, custom `--dsh-patch` files execute trusted host code and
must be reviewed before use with real credentials.

## Lattice proposer session

Use an existing supported retained category to prepare a fresh research input
directory. This calls the public category exporter and snapshots the full data,
brief, optional interpretation, and the existing lattice specification/schema
and authoring worksheet. It does not start category search or a numerical study.

```sh
export PYTHONPATH=prototype
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.lattice_task \
  --category-root "$AUTOTQFT_RETAINED_CATEGORY" \
  --brief docs/design/examples/first-open-lattice-proposal-task.md \
  --interpretation "$AUTOTQFT_TARGET_INTERPRETATION" \
  --output "$AUTOTQFT_WORK/lattice-task-01"
```

`--interpretation` is optional; its declarations retain their original evidence
status. Add selected UTF-8 text resources with repeated `--reference NAME=FILE`,
`--blind-feedback NAME=FILE`, or `--target-aware-analysis NAME=FILE`. Names are
flat `.json`, `.md` or `.txt` identifiers. Supply original frozen numerical
feedback and its separate target-aware assessment when available. The preparer
checks and binds bytes; it does not qualify those analyses or claim target-blind
execution. New input snapshots use new roots; do not modify completed inputs.

With the pinned DSH CLI, pnpm 11.7 on `PATH`, the built integration, and a
configured model route, launch from a named session or use `--no-tmux-check`
for a bounded local probe:

```sh
node integrations/dsh/packages/bundle/lib/launch.js \
  --program lattice-proposal --lattice-task "$AUTOTQFT_WORK/lattice-task-01" \
  --run-root "$AUTOTQFT_WORK/dsh-runs/lattice-01" \
  --route relay-openai --model <model-id> --effort high --keep-home \
  'Read the prepared research task, author an explicit candidate, check and freeze it, and record your response to available feedback.'
```

The launcher selects `autotqft-lattice`, with a fresh home/session, only the
lattice skill and its nine worker tools. Do not pass category `--slots`,
`--allocation` or `--s1-task`. The worker snapshots task resources under
`lattice/inputs`, edits only `lattice/drafts`, and freezes submissions under
`lattice/revisions`. The catalogue reader also exposes submitted versions and
proposer responses. `search` retrieves public arXiv metadata with explicit
pagination; `fetch` retains article HTML/PDF and available extracted text.
The API request syntax follows the [arXiv manual](https://info.arxiv.org/help/api/user-manual.html).
These tools use no API key, cookies or inherited proxy credentials. The initial
provider is arXiv-only; it does not establish complete literature coverage.

`calculate` executes a `.txt` Python draft with explicitly copied input
resources and declared output files. The first backend requires macOS
`sandbox-exec`; other hosts return unavailable, never unconfined execution.
The selected interpreter and installed packages are trusted, read-only runtime
inputs. Use a dedicated local environment when adding optional packages; do not
modify another worktree's running numerical/theory environment. Optional
`pypdf` enables confined PDF text extraction. NumPy/SymPy serve proposal
diagnostics when installed. Each process has a clean environment and no network,
child-process, other-session or login-file access. It can write only declared
files under `RESEARCH_OUTPUT`; ordinary relative inputs are read-only.
CPU/wall time (at most 60 seconds), per-file output limits and a sampled 2 GiB
RSS threshold bound short diagnostics; transient RSS overshoot is possible.
These are diagnostic budgets, not production numerical budgets or scientific
coverage limits. The retained result reports its limits and nonresults.

Original source bytes, code, inputs and results are under `lattice/research`.
`write(name=..., text=..., freeze=true)` also retains a draft there without
requiring a proposal or calculation. Use it for an outcome before submission,
including a scoped stop; freeze referenced trial definitions separately.
Read result resources using the ordinary paginated `read` tool. Research
records are bound into subsequent proposal records and checked on reopen;
they have no independent-check or numerical-evidence authority. A numerical consumer
receives only the [physical-only export](#physical-input-for-numerical-consumers) of a
submitted model, never this target-aware run root or its proposal/feedback log.

`autotqft-dsh-run.json` records definition-invalid and definition-valid proposals
and response counts separately from category validation. All original bytes,
notes and feedback bindings remain in the run. Session completion is not a
scientific verdict. Inspect the formula/model fidelity and unresolved physical
claims before making any realization claim; a successful definition check does
not establish them.

Focused controls:

```sh
"$AUTOTQFT_PYTHON" -B -m unittest autotqft.realization.lattice_program_test autotqft.realization.lattice_research_test autotqft.dshworker_test
cd integrations/dsh
corepack pnpm build
corepack pnpm exec vitest run
```

The composition test uses the actual pinned DSH and worker with a scripted
model; it exercises a bad submission, correction, feedback and denied access.
It is not an actual LLM or numerical result. `AUTOTQFT_LATTICE_SMOKE_INPUT` may
select a prepared real-category task containing the named square-fermion
control and feedback fixtures required by the smoke. With the default fixture,
the category value is transport-only, never a synthetic verifier receipt.

### Independent proposal-check feedback

Produce independent checks outside the proposer, with explicit claims, finite
scope and nonresults. For the previously reviewed honeycomb source only, the
existing checker accepts a revised mechanical model:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.honeycomb_proposal_check \
  --review-candidate \
  --model "$AUTOTQFT_PROPOSAL_RUN/lattice/revisions/r0001/model.json" \
  --source "$AUTOTQFT_PROPOSAL_RUN/lattice/revisions/r0001/source.md" \
  --output "$AUTOTQFT_WORK/proposal-check-01.json"
```

This fixed-source check uses twelve finite shape/boundary instances at its
reviewed coupling point. A different formula returns `unsupported`; it needs
its own independent review. A successful result supplies finite source-action,
Hermiticity and selected local mechanism evidence, not a full effective model
or phase identification. It performs no eigensolve.

Join the supplied report to its actual proposal and publicly reopened category:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.study_handoff check-feedback \
  --proposal-run "$AUTOTQFT_PROPOSAL_RUN" --revision r0001 \
  --category-root "$AUTOTQFT_RETAINED_CATEGORY" \
  --check "$AUTOTQFT_WORK/proposal-check-01.json" \
  --output "$AUTOTQFT_WORK/proposal-check-task-01"

node integrations/dsh/packages/bundle/lib/launch.js \
  --program lattice-proposal \
  --lattice-task "$AUTOTQFT_WORK/proposal-check-task-01" \
  --run-root "$AUTOTQFT_WORK/dsh-runs/proposal-check-feedback-01" \
  --route openai-codex --model <model-id> --effort <supported-effort> \
  'Read previous and every required independent check; record a reasoned decision and a justified revision if needed. Preserve all limits and nonresults.'
```

Repeat `--check` for multiple current reports. Preparation checks their structure
and exact subject; the operator is responsible for selecting qualified producers
and sufficient scope. The proposer cites every required report in its response
to `previous`. It may use the described `source_resource` with
`predecessor = previous` when keeping the formula unchanged. A revision needs
a new independent check and a new feedback task; old reports remain history.
These checks remain separate from numerical comparison and DB admission. See
the [check-feedback design](design/lattice-proposer.md#independent-proposal-checks-and-revision).
Focused controls add `autotqft.realization.proposal_check_feedback_test` to the
Python tests above; the DSH composition suite exercises a four-state sign-error
repair and independent recheck with a scripted model.

### Independent numerical session

Prepare inputs on the trusted handoff side. Select the operational cell,
dimension and run budgets and the numerical quality tolerance for this study;
the placeholders below are not project defaults or production restrictions.
`AUTOTQFT_PHYSICAL_MODEL` names the submitted v2 model file, not its proposal
envelope. Its original binding and target correspondence remain outside the
numerical input directory.

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.numerical_program \
  --model "$AUTOTQFT_PHYSICAL_MODEL" \
  --output "$AUTOTQFT_WORK/numerical-task-01" \
  --max-dimension <dimension-budget> --max-cells <cell-budget> \
  --max-runs <run-budget> --quality-tolerance <numerical-tolerance> \
  --first-round --size-plan "$AUTOTQFT_SIZE_PLAN"

"$AUTOTQFT_PYTHON" -B -m autotqft.realization.first_round \
  --task "$AUTOTQFT_WORK/numerical-task-01" \
  --output "$AUTOTQFT_WORK/numerical-first-round-01"
```

This executes the [first-round protocol](design/first-round-numerical-protocol.md)
without an LLM, DSH CLI or credentials, through the same Python worker used by
the numerical role. All directories must be fresh. The default version-1
allocation ratio is 0.1; `--multiplet-ratio-max` changes it before execution.
`--max-probe-elements` changes the separate dense-work/output allocation proxy
from its initial 1,000,000 elements. Neither quantity is a phase criterion or
production prescription. `AUTOTQFT_SIZE_PLAN` names a numerical-side JSON array
of entries such as `{"shape": [3, 4], "role": "spectrum"}`. Choose these entries
for the physical model and scientific question; a shape in this syntax example
is not a general recommendation. `role` is `smoke` or `spectrum`, shapes must
be unique and dimension-compatible, and smoke entries precede spectrum entries.
The task preparer copies this structured plan into `policy.json`; it does not
expose the source file or add a target-aware brief to numerical access.

For implementation checks only, omit `--size-plan`: the supplied shape and
all-axis +1/+2 sequence then have role `smoke`. They never count toward the
scientific spectrum series. A scientific request retains every explicit
spectrum size even when the selected consumer cannot execute it. A frozen
report is not a completed scaling analysis; inspect its requested/computed
size counts, `size_coverage` and `scaling_assessment`.

Ready sizes execute in fixed order with unchanged
couplings and boundaries. Every preflight refusal remains recorded.

To additionally exercise an agent reading and interpreting the same deterministic
protocol through DSH, use a separate fresh run root:

```sh
node integrations/dsh/packages/bundle/lib/launch.js \
  --program numerical-study \
  --numerical-task "$AUTOTQFT_WORK/numerical-task-01" \
  --run-root "$AUTOTQFT_WORK/dsh-runs/numerical-01" \
  --route openai-codex --model <model-id> --effort <supported-effort> --keep-home
```

The [local authentication interface](#local-codex-login-for-model-tests) or
another configured model route can supply inference. Keep account settings
and authentication outside Git. The pinned DSH and pnpm executables must be
on the launch environment's `PATH`, including inside tmux.

An initial input root contains exactly `model.json` and `policy.json`. A checked
continuation may additionally contain the preparer's `history.json`, with only
original frozen blind numerical records. Do not add a target, source formula,
mechanism note, proposer response or study brief. The launcher supplies
a fixed generic numerical task; free-form task text, category slots and
allocation are refused. It creates a fresh home/session and copies only the
numerical skill. The bundle also disables ambient user/project skill roots
and automatic AGENTS/CLAUDE loading.

With `first_round` selected, `guide` returns the only next permitted command;
the worker rejects a changed shape, retuning, premature freezing or execution
after freezing. The agent may describe the computed results but cannot change
that schedule. Omitting `--first-round` retains the older manual-study mode;
it does not qualify as execution of the initial protocol.

Under `numerical/`, each plan retains its exact instance;
each executed plan retains its status, available raw arrays, complete spectrum,
quality and prefix diagnostics. First-round runs also retain local and ordinary
entanglement observations, or explicit failures/deferrals. `inputs/first-round.json`
binds the rules and implementation files; the final `first-round.json` records
all size decisions and missing measurement prerequisites. `analysis.json` binds
this report and every attempted run and freezes initial observations/limitations.
If no execution is feasible, the standalone driver emits `not_started` and
`first-round-unavailable.json`; it does not create a completed analysis.
Catalogue resource IDs are relative
to this directory, not arbitrary filesystem paths. The host manifest records
numerical outcomes separately from category validation or lattice proposals.
The default registered consumer is the bounded dense reference. The optional
low-energy policy below selects matrix-free partial frames after dense pilots;
unavailable capabilities and failed quality checks remain explicit nonresults.

Focused controls include `autotqft.realization.first_round_test`,
`autotqft.realization.numerical_program_test` and the
DSH composition suite. They test actual numerical execution, rejected access,
ambient-context exclusion and frozen analysis. This model-facing boundary
assumes trusted host code and is not an OS sandbox for arbitrary programs.

### Bounded low-energy numerical producer

The optional D consumer uses the base environment plus
`requirements-numerical.txt`. Install those dependencies in a separately chosen
local numerical environment. The registered study role and the standalone CLI
reuse the same partial-spectrum producer; the original archive format is retained.

For a mixed first-round study, add `--low-energy-options "$LOW_ENERGY_POLICY"`
to the `numerical_program` task-preparation command together with
`--first-round`. This separate JSON object requires `dense_pilot_max_dimension`,
`initial_count`, `max_count` and `memory_bytes`. Optional fields are
`max_iterations`, `seed`, `exterior_levels`, `independent_starts`,
`subspace_tolerance`, `chunk_rows`, `minimum_count`, `block_padding`, `solver`,
`subspace_max_basis`, `count_max_sectors` and `allow_empirical_observables`.
The schema and actual defaults are owned by `first_round.LOW_ENERGY_SCHEMA`
and `LOW_ENERGY_DEFAULTS`; choose allocations for the local machine and model.
The root `max_dimension`, `max_cells`, `max_runs` and first-round size plan still
apply. Solver memory must fit the C job grant. No value enters the lattice
contract or defines a production size ceiling.

Within the pilot dimension the study computes complete spectra; other feasible
instances request a partial frame. Compatible complete summaries, including
blind history, can increase the initial count. Pilot failures and unaffordable
windows remain nonresults. `inspect.solver_progress` reports only typed
compilation/solve/window counters. The computation retains D's original
requested and working counts separately. Optional `block_padding` is a
nonnegative integer (default zero). The shared policy defaults to
`solver="adaptive"`, whose working width is the larger of requested-plus-padding
and twice the requested count. `solver="lobpcg"` retains the requested-plus-padding
rule. Auxiliary working vectors are charged to the solver allocation and do
not count as accepted states or exterior levels. `subspace_max_basis` bounds
the adaptive residual-search workspace; `count_max_sectors` bounds the optional
finite Pauli counting path, with zero disabling it. See the
[adaptive solver contract](design/first-round-numerical-protocol.md#adaptive-solver-and-candidate-evidence)
for domains, defaults and nonresults.
The computation retains the original
`low-energy/{physical.json,summary.json,states.npz,manifest.json}`; the shared
reader checks bound metadata without loading states or rerunning ED. Explicit
`allow_empirical_observables` is required for local/ordinary-entropy probes on
a stable partial frame. Missing lowest-index coverage remains unresolved.

For a bounded control, supply a physical-only input and a separate numerical
options file containing `initial_count`, `max_count` and `memory_bytes`, with
optional iteration, tolerance, seed and empirical-stability settings documented
by `low_energy.solve_matrix_free`:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.low_energy_run solve \
  --input "$NUMERICAL_INPUT" --options "$NUMERICAL_OPTIONS" \
  --output "$LOW_ENERGY_OUTPUT"
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.low_energy_run reopen \
  --result "$LOW_ENERGY_OUTPUT" --binding "$LOW_ENERGY_BINDING" \
  --memory-bytes "$REOPEN_MEMORY_BYTES" --output "$REOPEN_OUTPUT"
```

Use fresh output paths; `solve` creates the adjacent `.binding.json` file.
For long work, prepare these commands as dependent stages through the persistent
executor below, which freezes source, physical input, options and runtime.
After collection, bind the numerical manifest to C's complete output inventory
before numerical reopening. A producer's own digest file is not independent
evidence. Reopening checks retained bytes, the physical basis and eigenpairs
without solving again, preserving the original producer versions.
Empirical block stability leaves lowest-index coverage unresolved. See the
[qualification and integration review](reports/low-energy-ed-integration-2026-09-09.md).

### Preview a numerical allocation

Use the existing numerical runtime on the compute host and an existing local C
pool. The requested task supplies the physical model and numerical shape/menu
policy; caller limits remain explicit local choices. A preview does not create
or submit a job:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.numerical_jobs \
  --preview --task "$REQUESTED_NUMERICAL_TASK" --pool "$NUMERICAL_POOL" \
  --threads "$NUMERICAL_THREADS" --memory-bytes "$NUMERICAL_MEMORY_BYTES" \
  --wall-seconds "$NUMERICAL_WALL_SECONDS" > "$NUMERICAL_PREVIEW"
```

Inspect `status`, `allocation`, `policy` and `instance_schedule`. A planned
status means at least one initial calculation fits the estimates; it does not
mean every requested size fits or that the series is scientifically sufficient.
An unavailable observation raises an operational error instead of inventing
capacity. Outstanding C reservations remain conservatively charged.

For a `planned` preview, prepare a **fresh** task using the existing Python
`numerical_program.prepare_task(model, output, preview["policy"])` API, preserving
any original blind history. Use the original physical-only model. Pass
`preview["allocation"]` as the allocation keywords to `numerical_jobs.prepare`.
The original request and preview stay available for inspection; neither is an
admission token. C performs a fresh resource check on submission.

The task-preparation CLI also accepts optional `--memory-bytes` with
`--first-round` for an explicitly supplied study memory ceiling. The existing
solver memory must fit it. This adds no physical lattice-contract field,
portable machine configuration, runtime prediction or automatic scaling fit.

### Persistent numerical execution

Use one explicitly configured shared local pool for this host's numerical
jobs. Pool capacity and per-job allocations are local operating choices;
they do not enter the lattice contract or define a production size ceiling.
The preparer uses the existing physical-only task and its `first_round` policy:

```sh
# Create this shared pool once, using locally selected positive capacities.
"$AUTOTQFT_PYTHON" -B -c 'import os; from autotqft.realization.numerical_execution import LocalExecution; LocalExecution.create(os.environ["AUTOTQFT_NUMERICAL_POOL"], threads=int(os.environ["AUTOTQFT_POOL_THREADS"]), memory_bytes=int(os.environ["AUTOTQFT_POOL_MEMORY_BYTES"]))'

"$AUTOTQFT_PYTHON" -B -m autotqft.realization.numerical_jobs \
  --task "$AUTOTQFT_WORK/numerical-task-01" \
  --pool "$AUTOTQFT_NUMERICAL_POOL" \
  --output "$AUTOTQFT_WORK/numerical-execution-01.json" \
  --threads "$AUTOTQFT_JOB_THREADS" \
  --memory-bytes "$AUTOTQFT_JOB_MEMORY_BYTES" \
  --wall-seconds "$AUTOTQFT_JOB_WALL_SECONDS"

AUTOTQFT_NUMERICAL_EXECUTION="$AUTOTQFT_WORK/numerical-execution-01.json" \
node integrations/dsh/packages/bundle/lib/launch.js \
  --program numerical-study \
  --numerical-task "$AUTOTQFT_WORK/numerical-task-01" \
  --run-root "$AUTOTQFT_WORK/dsh-runs/numerical-submit-01" \
  --route openai-codex --model <model-id> --effort <supported-effort> --keep-home
```

Export the pool capacity variables for the one-time creation command. Keep
all values and the receipt outside Git. The receipt contains a local pool path
and bound job identity; tools receive neither a selectable path nor arbitrary
stage code. Other roles do not inherit this configuration. The compute driver
receives only its required environment, without provider credentials.

`guide` selects submit, inspect or collect. A session can end while computation
continues; launch a fresh run root with the **same task and receipt** to
reconnect. Do not rerun preparation to recover an unknown submission. Poll
loss preserves uncertainty and reservation ownership. Completed session status
is not completed-job status. `inspect` exposes typed progress and control
outcomes. `control` binds an observed timestamp and supports whole-stage stop
or explicit cancellation; the current whole study is one stage. There is no
solver resume, live retuning or host-reboot recovery.

After successful collection, `numerical/computation/` retains the entire
original producer study and operational result. The fresh analysis refers to
those same attempts. It does not rerun ED or overwrite the producer analysis:
the compute-only producer has none. The existing comparison preparer reopens
this joined study after blind analysis freezes. Failed jobs and zero-attempt
preflight refusals remain nonresults. The legacy unconfigured `run` stays
synchronous and is intended for bounded reference work.

The [backend report](reports/numerical-execution-backend-qualification-2026-09-09.md)
and [live integration report](reports/numerical-execution-integration-2026-09-09.md)
record separate qualification scopes. Low-energy ED and adaptive scientific
study policy remain separate numerical work.

### Frozen target comparison and proposer feedback

Prepare a fresh comparison task only after numerical `analysis.json` freezes.
The inputs below identify the original lattice run/revision, retained category
and complete numerical run. The preparer reopens their bindings, checks the
physical model and all attempted instances, and preserves failures. It does
not execute ED or rerun category algebra. Optional repeated `--review FILE`
arguments add selected UTF-8 review records without promoting their claims.

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.study_handoff compare \
  --proposal-run "$AUTOTQFT_PROPOSAL_RUN" --revision <revision-id> \
  --category-root "$AUTOTQFT_RETAINED_CATEGORY" \
  --numerical-run "$AUTOTQFT_NUMERICAL_RUN" \
  --output "$AUTOTQFT_WORK/comparison-task-01"

node integrations/dsh/packages/bundle/lib/launch.js \
  --program target-comparison \
  --comparison-task "$AUTOTQFT_WORK/comparison-task-01" \
  --run-root "$AUTOTQFT_WORK/dsh-runs/comparison-01" \
  --route openai-codex --model <model-id> --effort <supported-effort> --keep-home
```

This fresh `autotqft-comparison` session exposes only catalogue reads and one
assessment write. The fixed task accepts no positional prompt or category
controls. Inspect `comparison/assessment.json`, the worker ledger and host
manifest: host completion alone does not mean an assessment froze. The role
sees full target data and frozen text evidence; available binary arrays stay
bound upstream and are not executable/readable through an estimator tool.
Scoped compatibility or tension is not phase admission or a numerical rerun.

After assessment, prepare a distinct continuation for the proposer:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.study_handoff feedback \
  --comparison-run "$AUTOTQFT_WORK/dsh-runs/comparison-01" \
  --output "$AUTOTQFT_WORK/lattice-feedback-task-01"

node integrations/dsh/packages/bundle/lib/launch.js \
  --program lattice-proposal \
  --lattice-task "$AUTOTQFT_WORK/lattice-feedback-task-01" \
  --run-root "$AUTOTQFT_WORK/dsh-runs/lattice-feedback-01" \
  --route openai-codex --model <model-id> --effort <supported-effort> --keep-home \
  'Read the prepared continuation and record a reasoned response to previous using both frozen analyses.'
```

`previous` identifies the original retained candidate, not a new submission in
this session. The proposer receives the complete original blind analysis and
separate comparison; `respond` requires both references. It may retain the model
with no new revision, or submit a justified successor. This does not overwrite
earlier decisions, observations or comparisons and does not start a new blind
study. Follow-up microscopic proposals go through the physical input boundary
again. Focused tests are `autotqft.realization.study_handoff_test` and the DSH
composition suite. See the [handoff design](design/lattice-proposer.md#frozen-comparison-and-proposer-continuation)
for authority and access limits.

### Research-episode inspection and numerical continuation

Reopen the complete original category-to-feedback joins before routing a new
study. Select an actual category validation ordinal and supply the independently
produced checks that the comparison received. Keep all source runs immutable.

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.study_handoff inspect-episode \
  --category-run "$AUTOTQFT_CATEGORY_RUN" --validation 1 \
  --proposal-run "$AUTOTQFT_PROPOSAL_RUN" --revision r0001 \
  --check "$AUTOTQFT_PROPOSAL_CHECK" \
  --numerical-run "$AUTOTQFT_NUMERICAL_RUN" \
  --comparison-run "$AUTOTQFT_COMPARISON_RUN" \
  --feedback-run "$AUTOTQFT_FEEDBACK_RUN"

"$AUTOTQFT_PYTHON" -B -m autotqft.realization.study_handoff followup \
  --category-run "$AUTOTQFT_CATEGORY_RUN" --validation 1 \
  --proposal-run "$AUTOTQFT_PROPOSAL_RUN" --revision r0001 \
  --check "$AUTOTQFT_PROPOSAL_CHECK" \
  --numerical-run "$AUTOTQFT_NUMERICAL_RUN" \
  --comparison-run "$AUTOTQFT_COMPARISON_RUN" \
  --feedback-run "$AUTOTQFT_FEEDBACK_RUN" \
  --policy "$AUTOTQFT_NEXT_NUMERICAL_POLICY" \
  --output "$AUTOTQFT_WORK/numerical-task-next" \
  > "$AUTOTQFT_WORK/followup-preparation.json"
```

The policy file is supplied by the numerical side under its allocation, not
derived from the proposer or comparison text. For `revise`, additionally supply
`--successor-revision` and `--successor-check` for the actual newly submitted
revision. Missing revisions and explicit stop decisions create no numerical
task. Check `task_created` and `status` before launching. Preserve the returned
routing record outside the numerical input directory; it contains target-aware
provenance. Use fresh filenames and run roots for each transition.

For a prepared continuation, launch the ordinary isolated `numerical-study`
role with `--numerical-task` pointing at the new directory. After its analysis
freezes, check actual execution separately:

```sh
"$AUTOTQFT_PYTHON" -B -m autotqft.realization.study_handoff followup-complete \
  --preparation "$AUTOTQFT_WORK/followup-preparation.json" \
  --numerical-run "$AUTOTQFT_NEXT_NUMERICAL_RUN"
```

Prepare the next comparison and feedback with the same existing commands and
the selected model and new numerical run. A changed model uses its successor
run/revision and fresh checks. A frozen operational failure remains a nonresult;
none of these commands grades phase evidence or admits a DB record.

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

Use the existing launcher, log and task record for this information; a separate
report or complete run for every development version is not required. Retire
superseded self-owned experiments under the
[rapid-iteration boundary](../PROJECT_CONTINUITY.md#isolate-heavy-work).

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
host-protection stop. A safety stop needs a task-specific safety reason; a benchmark
target does not supply one. Review the aggregate of concurrent task trees,
OS/development needs, RSS trend and compression/swap pressure, not only one
worker's peak. Reduce concurrency before proliferating memory-saving machinery.

RSS alone can conceal compressed or swapped native allocations. When memory
growth is suspect, also inspect the platform's footprint and compression/swap
accounting. Keep current usage, recorded peak and merely reserved virtual
address space distinct. A later garbage-collection drop does not erase an
excessive peak; a large virtual reservation alone is not physical exhaustion.

Old 3/8/12-GiB experiments keep their original cost outcomes and immutable
outputs. Those targets do not block current complete-chain qualification.
Do not reuse a stopped experiment's launcher unchanged if it embeds such a
limit; prepare the selected next run with its current explicit budget instead.
The retained ring/campaign CLIs default optional memory stops to zero (off);
leave that contract intact rather than installing a new global watchdog.
New bounded comparisons still declare their time budget and terminal question;
changing memory policy does not authorize unlimited retries or old-job restarts.

### Visible process durability

For local work outside a batch scheduler, run the computation itself in a
descriptively named `tmux` session. Use one session per task and name its windows
or panes `compute` and `progress`. Running only the controlling client in `tmux`
is insufficient.

For batch numerical work, the compute-side scheduler owns the complete driver
and solver process tree. Stage frozen inputs and dependencies there before
admission; SSH is only a control transport. Do not tie accepted work to a
foreground SSH process, agent heartbeat, provider credentials, streamed logs or
session cleanup. Follow the [execution lifetime boundary](design/numerical-input.md#execution-lifetime-and-backend-choice)
and qualify the chosen adapter with bounded disconnection/reconciliation
checks before a long launch. The local first-round connection is described
under [persistent numerical execution](#persistent-numerical-execution);
cluster adapters and solver resume require separate qualification.

The numerical agent may inspect intermediate diagnostics and request supported
stops or parameter changes through the separate
[live supervision boundary](design/numerical-input.md#live-supervision-and-interventions).
Keep the watcher read-only; the executor applies and records authorized controls.
Loss of the monitoring connection leaves the current plan and stopping rules
in effect.

The repository intentionally has no generic durable-supervisor service.
`tmux` supplies process lifetime and visibility; scientific recovery remains a
separate local contract. It survives a client disconnect but not a host reboot.
After a host interruption, first inspect the expected terminal artifact and
the task's declared whole-unit resume boundary; never infer resumability from a
live-looking progress log.

### Observability-before-launch

Before starting a known-long real run, exercise its progress path on the
smallest representative exact input and on a fake failure. Test the composed
producer-to-output path: independently passing pacing tests can still hide
events when two layers throttle them. Require:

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
