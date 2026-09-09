# Lattice Numerics Diagnostic Harness

This package reads already checked numerical result files and turns them into a
short results summary or, when explicitly requested, a detailed check report.
It also provides capability-based execution planning, isolated runtime
preparation, validation, rendering, export, and workspace helpers. Numerical
producers supply the Hamiltonian calculation and are selected by capabilities;
they may be promoted implementations, external packages, or independently
validated code generated for the run.

## Developer details

In this document, *source-blind* means that a check does not use a known answer
to choose among numerical results. A *typed result file* is JSON whose format
and scientific role are registered by the project. A *parent* is an input
result file, and a *child* is a result derived from it. These terms describe the
internal data flow; normal user-facing reports use plain wording instead.

The package contains callable source-blind post-processing used to resolve
policies and sources, evaluate checks and supported conclusions, assemble
campaign diagnostics, render bounded reports, and export deterministic
diagnostic packages.

The immutable v1 report implementation is retained under `src/legacy/` so
sealed v1 rendering receipts continue to replay against the original source
bytes. Breaking state, policy, source, scope, and payload semantics use v2
schemas and the modules under `src/diagnostics/`, `src/campaign/`,
`src/topology/`, and `src/validation/`.

The harness uses Julia standard libraries plus JSON3 for CLI JSON I/O.
`specification_only` records the absence of a promoted reusable implementation;
it does not prevent a checked run-local or external-package calculation.
Implementation quality is determined by independent tests and complete results,
not generated code length or model-specific program availability.

The concise numerical-summary modules are projections over validated typed
parents. They do not produce spectra, ground states, MES optima, raw Modular
matrices, or a physical phase diagnosis.

## Version and mutation boundary

- The original v1 diagnostic schemas and byte-frozen v1 report implementation
  are immutable. The later experimental fusion and numerical-summary contracts
  can receive compatible, explicitly reviewed extensions with updated locks.
- V2 criterion, observable, claim, report, and rendering artifacts form one
  internally consistent family; cross-family assembly is rejected.
- Harness stages consume typed, hashed parents and create child metadata,
  receipts, reports, Markdown, and exports. They never rewrite a scientific
  parent artifact.
- The numerical-validation summary and its optional audit receipt are an
  additive family. They do not remove rows from the comprehensive v2 report
  or alter the immutable v1 report and export families.
- Blind diagnostics cannot bind benchmark or candidate-topology parents.
  Benchmark comparison remains a separately eligible post-seal stage.

Frozen identities are recorded in
`lattice_numerics/library/common/artifacts/schema-locks.toml`. V2 criteria and
claims are registered in
`lattice_numerics/library/common/diagnostics/criterion_registry_v2.toml` and
`lattice_numerics/library/common/diagnostics/claim_registry_v2.toml`.

## Callable layout

The facade is `lattice_numerics/harness/src/LatticeNumericsHarness.jl`. Its
implementation is split into:

- `lattice_numerics/harness/src/diagnostics/` for registry loading, state,
  policy and typed-source resolution, criterion/suite/claim/report assembly,
  missing-data construction, bounded rendering, and deterministic export;
- `lattice_numerics/harness/src/campaign/` for feasibility, size roles,
  campaign indexes, capability-driven method candidates, per-size spectrum
  metrics, low-energy manifold candidates, correspondence,
  commensurability, spectrum series, and finite-size analysis;
- `lattice_numerics/harness/src/topology/` for projected local operators,
  twist-subspace transport, MES minima and branches, blind Modular alignment,
  quality grading, branchwise Verlinde replay, and gauge-controlled S, T, and
  fusion size-series comparison;
- `lattice_numerics/harness/src/reporting/` for numerical-summary assembly and
  deterministic concise Markdown rendering;
- `lattice_numerics/harness/src/runtime/WorkspaceLifecycle.jl` for the locked
  fresh-workspace boundary and
  `lattice_numerics/harness/src/runtime/RuntimeEnvironment.jl` for authorized
  isolated package preparation and capability smoke checks; and
- `lattice_numerics/harness/src/validation/` for schema compatibility,
  source/artifact closure, report replay, and role-specific benchmark
  eligibility.

Execution planning uses `CapabilityRequest`, `FeasibilityCandidate`, and
`ResourceBudget` with `plan_execution` to compare methods, independently smoke
the smallest legal candidate, and select by measured target cost. Preserve the
complete decision record through `write_workflow_plan!` at the existing
`run-manifest-v1.data.workflow_plan_path`. Candidate identities describe
implementations and representations, never model-to-method lookup keys.

Explicit production-size requests constrain selection to those sizes; separate
minimum-size smoke candidates cannot become additional production work.
Resource records name the working and state-storage dimensions actually used.
Declared or calibrated memory estimates cannot undercut required array storage.
`uses_krylov_basis` declares required basis storage independently of a method's
display name and defaults conservatively to `true`. Setting it to `false`
requires `estimate_derivation` alongside explicit memory and work estimates
in strict planning; a source label alone is not a derivation.
Each correction preserves the declared value and the storage lower bound in
the workflow plan.

Runtime import and functional-check code is trusted executable input from a
workflow or reviewed run-local implementation. Scientific model descriptions
and reference results are data and must not be copied directly into these
commands. The preparation CLI shares the dependency-free user-error formatter
in `lattice_numerics/tools/cli_user_errors.jl` with diagnostic commands. Default
output is a short confirmation or a plain failure; `--machine-readable` emits
the complete TOML preparation result.

Dynamic runtimes reference the stable tracked
`lattice_numerics/environments/runtime/Project.toml` contract. Their resolved
packages and lock files live only under ignored `resources/local/`; no normal
run creates a tracked-directory environment declaration. Preparation callbacks
return structured results, whose portable runtime/version/lock/check evidence
is retained as `runtime_resolutions` and per-candidate `environment_preparation`
in the existing workflow plan. A bare Boolean callback result cannot establish
runtime readiness. A supplied callback also validates an existing environment
when installation is not authorized; the original authorization flag is passed
through unchanged. Failed resolution checks override availability declarations.

The concise direct-parent and displayed-value validator is
`lattice_numerics/harness/src/validation/NumericalSummaryValidation.jl`.

## Concise numerical-summary surface

For a run with validated scientific parents, the default surfaced files are:

```text
lattice_numerics/work/<source-id>/<method>/<run-id>/outputs/summary/
├── numerical_validation_summary.json
└── numerical_validation_summary.md
```

The structured artifact keeps each full source identity once in a top-level
registry and uses compact source ID plus locator references. Its Markdown has
only compact metadata, lowest-level multiplicity within numerical tolerance, every candidate
low-energy manifold and its splitting-to-gap results,
Modular S and T, validated sparse fusion rules, reference-size dependence, and
explicit limitations. It never supplies a phase guess or a narrative
identification of topological order.

S and T fields are always present even when a registered route supplies only
one of them. Independent `fusion-rules-v1` inputs accept validated S-v1 and S-v2
results; embedded v2 Verlinde data remain a compatibility fallback. Failed
fusion evaluation is `UNAVAILABLE`, unevaluated fusion is `UNRESOLVED`, and
`NOT_APPLICABLE` is reserved for requests that do not include it. Results from
every shape family and smaller sizes remain represented. One valid S branch is `AVAILABLE`; multiple blind-valid branches
are retained as `AMBIGUOUS`. Every admissible T candidate is retained when the
T outcome is ambiguous. Fusion becomes primary `AVAILABLE` data only from a
surviving blind-aligned branch that passes its denominator, integer-residual,
leakage, identity, associativity, conjugation, and applicable commutativity
checks; conditioned-only fusion remains `DIAGNOSTIC_ONLY`. Missing parents,
too few compatible sizes, unresolved shared labels, and genuinely
inapplicable routes remain distinguishable as `INSUFFICIENT_DATA`,
`UNRESOLVED`, and `NOT_APPLICABLE`.

Size-series comparison uses the largest physical size in each shape family as
its reference and emits at most `N-1` rows. Multiple S branches or T candidates
retain all stable IDs as `AMBIGUOUS`; they do not generate a Cartesian search
or a minimum-distance selection. T applies each size's own permutation before
comparison in a shared canonical label order and may remove at most one common
unit phase for projective comparison. Without a shared order, cross-size T is
`UNRESOLVED` while independent per-size T remains reportable. Fusion is
compared by canonical ring isomorphism class. Fewer than two compatible sizes
gives `INSUFFICIENT_DATA`; the harness does not invent a thermodynamic
matrix-entry fit.

The standalone summary entry points are:

```bash
julia --project=<ignored-diagnostics-environment> \
  lattice_numerics/tools/assemble_numerical_validation_summary.jl \
  summary-request.json numerical_validation_summary.json
julia --project=<ignored-diagnostics-environment> \
  lattice_numerics/tools/render_numerical_validation_summary.jl \
  render-request.json numerical_validation_summary.md
```

Pass `numerical_validation_summary_rendering_receipt.json` as the optional
third renderer argument only for an explicit audit receipt.

The existing comprehensive v2 assembly, renderer, validator, and deterministic
diagnostic exporter remain operational and row-complete. They are surfaced
only through an explicit full-diagnostics request; `diagnostic_export_optional`
continues to mean the full diagnostic package. V1 source bytes, receipts, and
locked schemas remain unchanged.

## Fresh-workspace boundary

Only a fresh top-level scientific calculation or campaign uses:

```bash
julia lattice_numerics/tools/run_in_fresh_workspace.jl -- \
  <calculation-command> [arguments...]
```

The wrapper acquires the exclusive lock outside `work/`, validates and
recreates exactly `lattice_numerics/work/`, runs the child while retaining the
lock, propagates its exit code, and releases the lock in `finally`. It runs
once before model snapshot and run creation. Do not wrap a size, workflow
stage, Modular or MES subprocess, resume, replay, validator, renderer, or
exporter. The workspace is disposable, so durable results must be copied or
exported before the next fresh calculation.

Independent command entry points are indexed in
`lattice_numerics/library/common/implementations/INDEX.md`. Each accepts a JSON
request and writes canonical JSON or deterministic Markdown. For example:

```bash
julia --project=<ignored-diagnostics-environment> \
  lattice_numerics/tools/resolve_diagnostic_policy.jl request.json receipt.json
julia --project=<ignored-diagnostics-environment> \
  lattice_numerics/tools/assemble_diagnostics.jl request.json diagnostic.json
julia --project=<ignored-diagnostics-environment> \
  lattice_numerics/tools/validate_diagnostic_report.jl report.json rendering-receipt.json
```

Assembly requests carry artifact-envelope metadata. Oversized tables and
matrices are externalized to declared payloads; rendering receipts record
budgets, hashes, exceptions, and deterministic ordering. The exporter accepts
only its sealed allowlist and writes a timestamp-normalized archive with a
replayable manifest.

These callable post-processors and orchestration helpers do not promote their
scientific parents. The ED eigensolver, state reconstruction, MES optimizer,
raw Modular S and T producers, Modular route selector, and composite diagnosis
retain their reusable registry status until explicitly promoted. A run-local
producer may execute and contribute real results after independent small-system
checks; summary fixtures alone cannot establish that a target calculation ran.

## Tests

Initialize and instantiate the ignored local diagnostics environment as described in
`lattice_numerics/environments/diagnostics/README.md`, then run the integrated
suite with:

```bash
lattice_test_env=lattice_numerics/resources/local/default/runtime_envs/diagnostics
JULIA_DEPOT_PATH="$lattice_test_env/depot" julia --project="$lattice_test_env" --startup-file=no lattice_numerics/harness/test/runtests.jl
```

`harness/Project.toml` is the portable package declaration; concrete package
resolution and `Manifest.toml` remain in the ignored local environment.

An already prepared project containing the harness dependencies can also run
the suite through `--project`; the script directory does not select a project.
Same-environment test subprocesses use
`lattice_numerics/harness/test/test_process.jl` to forward the active project
and effective depot, including nested Julia processes after directory changes.
This is test-only: explicitly selected numerical environments and missing-package
probes keep their own settings. The regression in
`lattice_numerics/harness/test/unit/test_process.jl` starts with `JULIA_PROJECT`
unset and checks nested imports, directory changes, and explicit overrides.

The anonymous integration in
`lattice_numerics/harness/test/integration/planned_execution_summary.jl` joins
capability planning, isolated standard-library preparation, independent
minimum-size validation, actual target execution, and the production JSON and
Markdown entry points. It separately rejects a missing target result or an
attempt to use the smoke result as the target. It requires no package install.

Compact fixtures under `lattice_numerics/harness/test/fixtures/` retain
identity-free evidence from the three requested FCI regressions. They preserve
missing, summary-only, resource-unavailable, ambiguous, and benchmark-mismatch
states rather than replacing them with inferred positive evidence.

`lattice_numerics/harness/test/regression/end_to_end_fci.jl` drives each
fixture through criterion evaluation, complete diagnostic and scoped-claim
assembly, comprehensive report assembly, bounded rendering, deterministic
export, and schema/semantic replay. The legacy fixture also replays the
byte-frozen v1 reader and renderer without reconstructing parents that were not
retained in the compact fixture.

Process-level coverage lives in
`lattice_numerics/harness/test/integration/cli_smoke.jl`,
`lattice_numerics/harness/test/integration/workflow_binding.jl`,
`lattice_numerics/harness/test/integration/report_validation.jl`, and
`lattice_numerics/harness/test/integration/export_validation.jl`; these replay
the independent entry points, the callable workflow bindings, complete report
closure, and archive tamper rejection respectively. The explicit timing,
peak-RSS, output-size, and repeated-hash measurements are in
`lattice_numerics/harness/test/performance/report_pipeline_performance.jl`.
The stricter role, twist, MES, and Modular algebra controls are exercised in
`lattice_numerics/harness/test/unit/science_gap_completion.jl`.

Concise-output and workspace coverage is integrated through:

- `lattice_numerics/harness/test/unit/modular_series.jl`;
- `lattice_numerics/harness/test/unit/numerical_summary.jl`;
- `lattice_numerics/harness/test/unit/numerical_summary_renderer.jl`;
- `lattice_numerics/harness/test/unit/numerical_summary_validation.jl`;
- `lattice_numerics/harness/test/unit/workspace_lifecycle.jl`;
- `lattice_numerics/harness/test/unit/capability_planning.jl`;
- `lattice_numerics/harness/test/unit/runtime_environment.jl`;
- `lattice_numerics/harness/test/integration/model_snapshot_summary.jl` for the
  real anonymous Hamiltonian-to-summary chain and model/file identity checks;
- `lattice_numerics/harness/test/integration/numerical_summary_cli.jl`;
- `lattice_numerics/harness/test/integration/workspace_lifecycle_cli.jl`; and
- `lattice_numerics/harness/test/performance/numerical_summary_performance.jl`.


## Low-energy candidates and acceptance

`lattice_numerics/harness/src/campaign/LowEnergyManifoldCandidates.jl`
enumerates every eligible prefix from one ordered spectrum, separately
records numerical equality of the lowest levels, and materializes the
existing ground-space format for each follow-up candidate. The declared
maximum is a search control: every prefix through that maximum needs its
converged first excluded state before enumeration is complete. A shorter
window remains unresolved while retaining every already eligible candidate.
Lowest-level multiplicity is measured within numerical tolerance and remains
unresolved when residual intervals cross that tolerance. Candidate records
carry planned ground-space IDs; summaries add actual IDs only for materialized
and supplied files. Ratio policies are read from the common policy
source without changing their thresholds. Candidate lineage is reconstructed
through ground-space, MES, Modular, fusion, and same-dimension size-series
parents. Incomplete coverage never launches primary MES or Modular S.

Candidate route dispatch takes the selected manifest route group and validated
route references, preserving their candidate ground and size-series identities.
The manifest requires spatial cuts only for MES/S routes. Mapping-class T
routes can run without cuts when their microscopic action is validated and
common-basis states and resources are available. Output validation still
checks the action, homology, candidate dimension, and subspace leakage.

New spectrum producers bind `size_id` and `execution_method` in their existing
`numerical_controls`. The latter records the normalized method family,
nonempty academic display name, representation, verified symmetries,
implementation ID, and environment ID. The `low_energy_coverage` control
records enumerated and expected sectors, the global low-energy guard,
requested state count, and converged state count. Missing coverage evidence
retains measured candidates as unresolved. The candidate set replays all
values from this hashed source; a caller cannot change the equality tolerance
while retaining the predeclared equality policy.

`execute_candidate_workflow_stages` reads the candidate stage's declared
spectrum, coverage, and method bindings from the workflow manifest. It
authenticates the campaign and one spectrum per physical size, plus the
preceding metrics stage's `low_energy_coverage_v1` validation check, then
dispatches enumeration and ground-space materialization. A caller supplies
run metadata and the existing transactional artifact writer through
`metadata_for` and `persist`; the adapter authenticates every written result
before returning it. No model-specific runner or additional artifact format
is required.

`lattice_numerics/harness/src/campaign/MethodPlanning.jl` generates method
candidates from anonymous physical and runtime capabilities. An estimate-only
candidate cannot be selected; executable alternatives still need independent
small-system smoke checks. Requested observables and common-basis state
reconstruction constrain applicability before resource ranking.
Verified symmetry decomposition records bind the full dimension, complete
sector inventory, largest working dimension, reconstruction cost, and an
independent validation report. The planner authenticates that report with
`repository_root` before using smaller sector dimensions. Missing or changed
evidence falls back to full-space costs, while reconstructed common-basis
states retain their full-space storage cost.
Runtime records declare `representation_scalar_domain` and
`bytes_per_amplitude`; unknown representation storage defaults to complex
16-byte amplitudes. Real 8-byte storage requires an explicitly verified real
representation, even when the Hamiltonian coefficients are real.

`lattice_numerics/tools/run_model_acceptance.jl` runs a prepared request as a
single child of `lattice_numerics/tools/run_in_fresh_workspace.jl`. The outer
lock spans serial preflight, model enumeration, immutable plan readback,
smoke and target execution, scientific validation, summary rendering, and the
final report. Every failed command retains its exit code, concise error,
scientific-start state, and lock continuity. Lifecycle regressions use stub
commands in temporary fake repositories, never the real disposable workspace.
Detected lock loss permanently aborts that acceptance, even if the token is
restored. Before completion, every sealed plan and captured scientific output
is rehashed to detect later modification by validation or rendering commands.

The focused regressions are
`lattice_numerics/harness/test/unit/low_energy_manifold_candidates.jl`,
`lattice_numerics/harness/test/unit/method_planning.jl`,
`lattice_numerics/harness/test/integration/candidate_artifact_cli.jl`,
`lattice_numerics/harness/test/integration/candidate_route_dispatch.jl`,
`lattice_numerics/harness/test/integration/candidate_summary_cli.jl`,
`lattice_numerics/harness/test/integration/workflow_binding.jl`, and
`lattice_numerics/harness/test/integration/model_acceptance_cli.jl`.
They run through `lattice_numerics/harness/test/runtests.jl` together with the
existing summary, Modular, and legacy compatibility regressions.
The candidate summary integration uses actual sealed files and both summary
CLIs to verify S-to-MES-to-ground provenance without a direct S-to-ground
parent, including mixed-candidate and changed-state-source rejection.

Invoke a reviewed acceptance request with:

```bash
julia lattice_numerics/tools/run_in_fresh_workspace.jl -- \
  julia lattice_numerics/tools/run_model_acceptance.jl <request.toml>
```

The TOML request supplies serial `preflight` command tables and `models` tables
with `id`, `smoke`, `attempts`, `validation`, `render`, and `summary_outputs`.
Commands are portable argument arrays. Smoke entries bind `id`, `command`,
and `plan`; target attempts bind `command` and `plan`. Plans identify the
workflow, method family, implementation, environment, and controls. Target
plans additionally identify the passing smoke and required outputs. Scientific
outputs use `outputs/` paths relative to the canonical
`work/<source>/<ed|dmrg>/<run-id>/` attempt directory. Summary outputs are
`outputs/summary/numerical_validation_summary.json` and
`outputs/summary/numerical_validation_summary.md`; plans are saved in
`inputs/workflow_plan.toml`. Other numerical method families declare
`artifact_method = "ed"` or `"dmrg"` explicitly. Every spectrum used by the
final summary must be declared in `required_outputs`, so its recorded method,
implementation, runtime, and run identity can be checked against the sealed
plan. The runner records initial
target plans before smoke and binds final plans to the initial plan and smoke
evidence hashes before launch. See the entry point's docstring for exact keys.
