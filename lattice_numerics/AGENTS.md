# `lattice_numerics` Agent Router and Lifecycle Contract

> Read this file in full before analyzing, modifying, or executing anything
> under `lattice_numerics/`. It owns orchestration and global governance; the
> numerical algorithms live in the indexed library stages and workflows.

## 1. Scope and authority

This is a model-independent numerical-computation contract, orchestration,
validation, and reporting framework. It does not require a preinstalled program
for each model. `specification_only` describes the absence of a promoted
reusable implementation, not numerical impossibility. External numerical
packages and run-local generated implementations are normal execution options
when they pass independent small-system and common-output validation.

- This contract governs `lattice_numerics/`. `lattice_contract/` is an additional
  permitted work surface; keep it standalone from `lattice_numerics/` unless the
  current user request explicitly requires integration. Do not modify any other
  repository directory unless the current user request explicitly requires that
  change.
- Resolve requirements in this order: current user request; normalized model
  snapshot; selected observable workflow manifests; selected method stages and
  adapters; implementation and environment registries; selected resource
  profile and fresh probe; portable conservative defaults.
- If two authoritative layers conflict in a way that changes the physical
  problem, numerical claim, or evidence scope, stop and report the conflict.
- Scientific correctness dominates speed and resource use. A timeout,
  resource stop, missing dependency, implementation failure, or incomplete
  search is never a physical conclusion.
- Never choose a result from a model name, candidate topology, analytic answer,
  or benchmark. Never silently remove states, sectors, scan points, artifacts,
  or validation gates.

## 2. Demand-driven read order

Read only the components selected by the request:

1. `lattice_numerics/models/MODEL_SPEC.md`,
   `lattice_contract/hamiltonian_specs/STANDARD.md`,
   `lattice_contract/hamiltonian_specs/TEMPLATE.md`, the exact lattice,
   symmetry, local-space, and support files cited by the model, and, for a
   built-in source, `lattice_numerics/models/INDEX.md` plus the selected
   `model.md`;
2. `lattice_numerics/library/INDEX.md` and the requested observable workflow
   manifest and contract;
3. the selected method index, stages, and applicability-matched adapters;
4. the implementation registry and tracked environment declaration;
5. `lattice_numerics/resources/INDEX.md`, the selected ignored local profile,
   and a fresh capability probe; and
6. a benchmark profile or sealed oracle only at the lifecycle point that its
   load policy permits.

An index is a router, not scientific evidence. Applicability is determined by
method, observable, boundary topology, lattice/site layout, local Hilbert
space, verified symmetry, required capability, and implementation status. A
concrete model identifier must not be the sole applicability condition for a
reusable component.

## 3. Model-source resolution

Model sources have three kinds:

- `builtin`: resolve a stable identifier through `models/INDEX.md`;
- `repository`: resolve a normalized `repo://` URI anywhere in the current Git
  repository; or
- `external`: read a caller-supplied path at runtime without persisting that
  path.

Before planning a run, validate the source against `models/MODEL_SPEC.md`, the
Hamiltonian standard, and its template; resolve the literal
`lattice_contract/**/*.md` references appearing directly in `model.md`; and
copy the complete dependency bundle to `inputs/model/`. Preserve each contract
file's repository-relative path, hash every file, and bind the snapshot to the
deterministic path-sorted bundle hash. Do not recursively discover dependencies
from cited files. All
later stages read only that snapshot. An artifact records source kind,
repository-relative snapshot paths, per-file hashes, bundle hash, and an
optional opaque external source identifier; it never records an external
absolute path. A source without a stable model identifier uses
`external-<short-bundle-hash>` as its run namespace and is not promoted to
`models/` automatically. Legacy single-file artifacts remain readable without
changing the historical meaning of their entrypoint hash.

Candidate topology documents and benchmark oracles are downstream
interpretation or comparison inputs. They are forbidden during Hamiltonian
construction, state selection, optimizer seeding, vacuum/chirality choice, or
workflow applicability resolution.

## 4. Run workspace and privacy

Every calculation belongs under:

```text
lattice_numerics/work/<model-or-source-id>/<method>/<run_id>/
├── run.toml
├── generated/
├── inputs/
│   └── model/
├── checkpoints/
├── outputs/
├── logs/
└── scratch/
```

For each fresh top-level scientific calculation or multi-size campaign, the
workspace boundary is mandatory and ordered:

1. acquire the exclusive workspace lifecycle lock outside `work/`;
2. clear and recreate exactly `lattice_numerics/work/`;
3. snapshot the normalized model dependency bundle;
4. create the new run or campaign below the recreated workspace; and
5. keep the lock until the top-level calculation finishes.

Perform this cleanup exactly once per fresh top-level calculation, before any
run directory or input snapshot is created. Do not repeat it for a system
size, workflow stage, Modular or MES subprocess, validation, rendering,
export, replay, or resume operation. A concurrent fresh calculation must fail
without deleting the active workspace. The singular `work/` tree is
intentionally disposable: the user must export or copy results that need to be
retained before starting the next fresh calculation. Never test deletion
against the real repository workspace; inject a temporary fake repository
root.

Create directories only when needed. Generated code, normalized inputs,
checkpoints, logs, probes, and results remain ignored and are never promoted as
tracked knowledge.

Persisted project paths are POSIX paths relative to the Git repository root.
Shared and run artifacts must not contain home directories, external absolute
paths, credentials, user or host identity, connection details, environment
dumps, machine inventories, or installed-package snapshots. Real profiles,
probe details, scheduler diagnostics, manifests, and identity-bearing data stay
under ignored `lattice_numerics/resources/local/`. A run records only neutral
profile and probe identifiers plus a sanitized capability summary.

## 5. End-to-end lifecycle

The intent "determine whether this model has topological order" defaults to
`ed_topological_order_diagnosis`. It means gapped intrinsic topological order
on a two-dimensional torus, not every topological phase. The route is ED-first;
insufficient ED evidence remains `INCONCLUSIVE` or `RESOURCE_UNAVAILABLE`, and
a DMRG continuation is a separately authorized workflow.

For this diagnosis:

- spectrum quasi-degeneracy and a finite-size gap are necessary evidence in
  the applicable path but are not sufficient by themselves;
- one size is observational, two sizes support only a trend, three permit only
  low-confidence simple extrapolation, and at least four comparable sizes are
  required before quantitative extrapolation may be attempted;
- shortest physical noncontractible cycle is the preferred scaling variable,
  with `sqrt(N_cells)` only as an explicit fallback;
- a Modular branch is selected from the verified integer action on oriented
  torus homology and cut conventions, never from a lattice name, model ID, or
  angle label;
- a unique finite-size ground state is not a general theorem excluding
  topological order; unresolved commensurability or anyon-permuting
  translation remains explicit; and
- final outcomes preserve
  `TOPOLOGICAL_ORDER_NOT_SUPPORTED_BY_THIS_WORKFLOW`, `INCONCLUSIVE`,
  `ISOLATED_GROUND_MULTIPLET`, `TOPOLOGICAL_ORDER_CANDIDATE`,
  `TOPOLOGICAL_ORDER_SUPPORTED`,
  `TOPOLOGICAL_ORDER_SUPPORTED_CLASS_AMBIGUOUS`, and
  `TOPOLOGICAL_ORDER_IDENTIFIED` without Boolean collapse.

Criterion-based diagnostic reports preserve this evidence separation at the
individual observable-check level. Emit every criterion registered for every
observable suite, including criteria that are not evaluated, not applicable,
data-limited, or unresolved. Do not replace criterion tables with one
narrative conclusion. Do not infer a phase from candidate topology,
filenames, benchmark proximity, or incomplete data. A report may state only
claims produced by a registered mechanical decision rule, and benchmark
criteria remain in a separate post-seal appendix.

When validated scientific parents exist, the default surfaced result consists
only of the concise numerical-validation JSON and Markdown under
`outputs/summary/`. It separately reports per-size lowest-level multiplicity
within numerical tolerance, every candidate quasi-degenerate low-energy manifold, and
splitting-to-gap information, compact Modular S/T availability, at most one
presentation representative of each matrix type, sparse fusion rules that
pass their recorded gates, reference-size dependence, metadata, and
limitations. Ambiguous branches and candidates retain all stable IDs and
source references without copying every matrix. It must not guess a phase or
identify a topological order in prose. Missing, ambiguous, inapplicable,
insufficient, or unresolved S, T, fusion, and size-dependence data remain
explicit rather than being filled by an incompatible route or benchmark
choice. A rendering receipt is available only for an explicit audit request.

Validated fusion rules remain available even when ring-isomorphism
classification is unfinished. Preserve every unclassified passing branch and
its rule table without inventing an equivalence class. A missing class makes
cross-size class comparison unresolved; it never invalidates a single-size
fusion algebra. Numerical acceptance tolerances are search controls, not
Hamiltonian parameters; applicability and execution are run-request state.
Cross-size fusion claims must bind the independent fusion result or a valid
legacy embedded Verlinde result, separately from S-matrix provenance. A free
class string is not scientific evidence. Every displayed sparse fusion table
must exactly preserve the parent's complete ordered nonzero rules.

The row-complete v2 comprehensive diagnostics and immutable v1 replay family
remain unchanged and retain all scientific parents. They are internal by
default and are surfaced or exported only through an explicit full-diagnostics
request such as `full_diagnostics` or `diagnostic_export_optional`; absence
from concise Markdown never authorizes deleting an artifact.

After an explicit calculation request, continue through the applicable steps:

1. resolve the request and requested observables;
2. resolve, normalize, snapshot, hash, and validate the model dependency
   bundle;
3. derive model capabilities without assuming a symmetry from the model name;
4. select observable workflows by manifest constraints;
5. select method stages and geometry/representation adapters;
6. resolve implementation status and environment requirements;
7. build an explicit acyclic artifact DAG and feasibility estimate;
8. create the ignored run workspace and normalized `run.toml`;
9. generate one run-local implementation when no compatible promoted
   implementation exists;
10. run syntax, unit, property, mapping, path, schema, and privacy checks;
11. execute the smallest legal smoke calculation with the same source and
    environment semantics;
12. re-estimate production resources from smoke evidence and probe the selected
    resource;
13. launch production and monitor it to a terminal process or scheduler state;
14. mechanically read back and validate every typed artifact and cross-file
    mapping;
15. execute the requested observable workflows over validated parent
    artifacts;
16. transactionally seal and hash raw results; and
17. only when explicitly requested, open selected benchmark oracles, write a
    separate benchmark report, and report results, ambiguity, limitations,
    paths, and reproducible commands.

A submitted job, zero exit code, or existing output file is not completion.
`COMPLETED` requires production success and validated required artifacts.

Candidate follow-up is keyed by physical size and candidate ground-space ID.
Enumerate all covered prefixes under the declared policy, preserve rejected
and unresolved candidates, and independently run every eligible branch for
which the requested capabilities and resources exist. A one-state lowest
eigenspace within numerical tolerance never blocks a multi-state candidate. Ground-space and
Modular size series require the same candidate dimension, compatible shape,
and validated sector correspondence where required. Keep evaluation state
separate from quality: completed failed Modular or fusion calculations must
never be described as not evaluated. An implementation exception is a failed
attempt, not a completed scientific result. Each size retains its selected method.
Incomplete coverage of the declared candidate search maximum remains
unresolved even when a smaller candidate passes. Preserve planned ground-space
IDs separately from IDs of materialized files. Bind every follow-up state and
reason to a sealed parent; report completeness measures accounting, separately
from ambiguity in the physical result.

Tracked model acceptance uses `lattice_numerics/tools/run_model_acceptance.jl`
as one child of `run_in_fresh_workspace.jl`. Complete and close every blocking
preflight result before any numerical job. Read back and hash every immutable
attempt plan before execution; a changed plan requires a new attempt ID.
Preserve failures and keep the same workspace lock through the final report.
A retry after lock release creates a fresh acceptance ID and workspace.

## 6. Status and failure semantics

Use explicit states including `PREPARING`, `SMOKE_RUNNING`,
`PRODUCTION_RUNNING`, `COMPLETED`, `FAILED`, `TIMEOUT`,
`RESOURCE_UNAVAILABLE`, `DEPENDENCY_MISSING`, `OUTPUT_INVALID`,
`AMBIGUOUS`, and `UNRESOLVED`. Do not collapse them.

Every finite bound must declare whether it is a physical scope, an exact or
lossless transformation bound, a proposer-only search control, or an
operational stop. A miss under the latter two classes cannot support a
scientific negative. Preserve diagnostic evidence before repair and resume
from the earliest affected stage without weakening requirements.

## 7. User communication

Human-facing messages use plain language even when the saved machine data keeps
stable technical keys and status codes. Reply in the language used by the
user, but keep tracked source code and documentation in English. Do not add
hard-coded translations or an internationalization framework.

Before a calculation, tell the user:

1. what will be calculated;
2. that `lattice_numerics/work/` will be cleared for the new calculation;
3. which final JSON and Markdown files will be produced; and
4. which requested result the selected method cannot calculate.

Describe the physical choice, not an internal stage, component, route, file
format, or status identifier. For example, say that a geometry supports an S
matrix but not a T matrix through the selected method.

During a calculation, give short updates at useful milestones: the model input
passed its checks, a system size finished, another size started, or a matrix was
obtained. Do not expose hashes, component IDs, internal state codes, or file
graph operations in ordinary updates.

After a calculation, report information in this order:

1. the numerical results;
2. what is missing and why;
3. where the JSON and Markdown files were saved; and
4. a useful next action, only when one exists.

When reusable code is missing, assess suitable external packages and prepare a
run-local implementation as needed. Explain an unresolved capability only after
assessing applicable alternatives. If evidence is insufficient, explain the
concrete shortfall and what conclusion it does and does not support.

Use standard numerical names: full diagonalization, Lanczos method, restarted
Lanczos method, symmetry-resolved Lanczos method, matrix-free
Hamiltonian-vector multiplication, stabilizer formalism, density-matrix
renormalization group, and minimum-entanglement-state search. Do not call an
unspecified algorithm an "exact solver" or "generic backend". Define q as the
candidate low-energy manifold dimension, separately from lowest-level
multiplicity within numerical tolerance; delta as the maximum splitting inside
that candidate, Delta as the gap to the next computed state, and delta/Delta as
the dimensionless finite-size splitting ratio before their first table.
If residual intervals cross the equality threshold, report multiplicity as
unresolved. Define other scientific terminology on first use. Show physical sizes and
geometry instead of internal shape-family IDs.

The main report states the calculation, numerical method, physical results,
errors, missing quantities and their scientific or resource reasons, size
dependence, and Modular S/T/fusion uncertainty. Paths, hashes, IDs, commands,
software versions, seeds, Krylov controls, generated files, and installation
records belong in the accompanying technical data or an explicit technical
appendix. Terms such as artifact, payload, receipt, closure, replay, schema,
source locator, route group, adapter, oracle, and profile ID belong only in
that appendix. Never use generated code length as a quality score.

Ask users about real choices such as numerical method, system sizes, or whether
temporary results may be replaced. Never ask them to choose an internal route,
component, file-format version, check suite, or computer-setup identifier.

## 8. Generated code and artifacts

- Import only dependencies used by the selected implementation.
- Discover the repository root through Git; do not depend on launch directory.
- Read physical and numerical inputs from normalized configuration, with a
  fixed or recorded random-seed policy.
- Preserve explicit bidirectional mappings among canonical model labels,
  implementation representations, symmetry sectors, stored states, and sorted
  outputs.
- Avoid unnecessary dense objects and keep large states/tensors in HDF5 rather
  than JSON.
- Write canonical structured outputs through same-filesystem temporary files,
  full mechanical readback, and rollback-safe replacement. Logs are append-only
  structured events and are not final-result transactions.
- Produce the typed artifacts and provenance required by the selected
  manifests. A child artifact binds parent hashes, model snapshot hash,
  implementation and environment identity, numerical controls, limitations,
  and repository-relative payload paths.

## 9. Benchmark firewall

The order is mandatory:

```text
compute raw artifacts
  -> validate
  -> transactionally seal
  -> hash
  -> open an explicitly selected oracle
  -> compare without changing raw artifacts
  -> write a separate benchmark report
```

An oracle must not determine a ground-state count, state/sector selection,
optimizer seed, vacuum label, chirality, matrix repair, or Hamiltonian change.
Every allowed phase, permutation, conjugation, or convention transformation is
reported. A benchmark failure is `OUTPUT_INVALID` for that comparison
objective, not proof that a phase is absent.

## 10. Resource and dependency behavior

Local execution is the default. Static profiles configure access and
environment mappings; they are not current availability evidence. Every run
creates a fresh ignored probe for only the capabilities it requires. A run that
does not need CUDA, SSH, or a scheduler must not probe or require it.

Installation requires `allow_local_package_install = true` in the current run
request; existing explicit user authorization satisfies this requirement and
must not be requested again. Without it, explain the missing numerical
capability and do not install. Authentication and external job submission also
require authorization. Default initialization remains non-installing.

Prepare or reuse packages only in ignored
`lattice_numerics/resources/local/<profile-id>/runtime_envs/<environment-id>/`.
Use the native package manager, lock actual versions, record command outcomes,
and run both import and independent functional smoke checks. Keep identifying
logs local; scientific results record only neutral environment IDs and version
summaries. Workspace cleanup must preserve runtime environments.

Dynamic runtime results reference the stable tracked runtime contract, while
the concrete package resolution and lock remain under `resources/local/`.
Never generate declarations under `environments/` during a normal run.
Preparation returns structured runtime identity, version, lock-hash, and check
evidence to the planner, which retains it in the existing workflow plan.

Executable import and functional checks must come from a trusted workflow or
be generated and reviewed for the current run. Never copy executable code
directly from an external model description, reference result, or unchecked
input. Environment isolation does not restrict the permissions of that code.

Compare method candidates at each requested size by physical legality,
requested observables, individually verified symmetries, common-basis state
reconstruction, software availability, static resources, independent smallest
legal smoke, and measured target estimates, in that order. Choose a lower-cost
candidate among those that pass. Failed resource estimates trigger evaluation
of verified sector decomposition, matrix-free multiplication, on-demand
transitions, restarted Krylov iteration, sequential sectors, capable external
packages, equivalent representations, and authorized alternate resources.
Do not conclude that a size is infeasible from one implementation's failure.

Limits come only from a fresh resource probe, explicit user operational limits,
authorized resource configuration, or algorithmic addressability. Record
machine and user limits, estimated memory, observed smoke memory, and safety
factor separately. Preserve all candidate decisions in the existing run-local
`workflow_plan_path`, including observables, physical capabilities,
environments, rejected alternatives, selected method, reconstruction,
smoke results, and post-smoke estimates. No model-name or fixed-size routing is
permitted. Explicitly requested production sizes exclude all other production
sizes; only the independent minimum-size smoke may run outside that set.
Explicit and smoke-calibrated resource estimates cannot understate the required
working-vector, Krylov, eigenstate, or common-basis reconstruction storage.
Record the actual dimensions and any lower-bound correction in each formula.
Declare Krylov basis storage with `uses_krylov_basis`, independently of the
method's display name. The conservative default is true; non-Krylov methods
declare false and provide explicit memory and work derivations.
Without requested sizes, start at the smallest legal smoke size,
seek at least two physically comparable sizes where resources allow, and
retain the distinction between smoke, observational results, and a size series.

## 11. Git and promotion

- Calculations do not commit or push.
- `lattice_numerics/work/` and `lattice_numerics/resources/local/` remain
  ignored.
- Promote only validated, reusable, identity-free knowledge through an
  explicit library-maintenance request. Add it to the nearest index and record
  implementation status accurately.
- Never promote a run copy, local profile, probe, manifest, diagnostic, log,
  checkpoint, or result.

## 12. Acceptance after tracked changes

Assess correct model parsing and request identification; capability-based
method choice; isolated and validated software; independent small-system
implementation checks; method-specific resource estimates; actual target
execution; residual and physical-invariant checks; correct JSON and Markdown
results; and accurate unfinished-item explanations. A missing model-specific
tracked program, an external package, or run-local code is not automatically a
defect. This maintenance request does not itself claim a target calculation.

Run at least:

```bash
git diff --check
git diff HEAD --check
git diff --cached --check
git status --short
git diff --name-only HEAD
git ls-files --others --exclude-standard lattice_numerics
rg -n '[\p{Han}]' lattice_numerics
rg --hidden --no-ignore --files lattice_numerics
git check-ignore lattice_numerics/work/probe
git check-ignore lattice_numerics/resources/local/probe
julia lattice_numerics/tools/validate_knowledge_base.jl
```

Acceptance requires no unauthorized path change, no Han characters in tracked
project files, no personal or machine information outside ignored local
resources, no machine-generated metadata, complete index/manifest reachability,
parseable Julia/TOML/JSON Schema, valid links and DAGs, ignored probe paths,
passing focused tests, and review of the complete diff.
