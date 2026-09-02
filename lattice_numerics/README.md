# Lattice Numerics

lattice_numerics reads a lattice Hamiltonian, runs the available numerical
calculations, and writes a short report of the results.

## Quick start

Provide either a built-in model, a model description stored elsewhere in this
repository, or an external `model.md` file. The model description states the
Hamiltonian and physical setup. The command or calculation request states which
numerical results to compute.

The project can report ground-state degeneracy, the excitation gap, Modular S
and T matrices, fusion rules, and how those results change with system size
when the selected method supplies the required data. The normal result is saved
as two files:

```text
lattice_numerics/work/<source>/<method>/<run>/outputs/summary/
├── numerical_validation_summary.json
└── numerical_validation_summary.md
```

The JSON file keeps the precise numerical record. The Markdown file explains
the same result in a short form intended for a person to read.

Starting a new calculation clears the temporary
`lattice_numerics/work/` folder. Copy any result that must be kept before
starting another calculation. If required solver code, software, or computing
resources are missing, the command stops without claiming a physical result
and explains what is needed next.

Computer setup is local by default. The setup command records existing
software without installing packages:

```bash
julia lattice_numerics/tools/init_resources.jl --all-environments
julia lattice_numerics/tools/probe_resources.jl
```

## Developer details

Read `lattice_numerics/AGENTS.md` before agent-driven work. That file owns the
global lifecycle and safety rules. Algorithmic details are loaded on demand
from the library indexes.

## Source types

A run may use:

- a built-in model registered in `lattice_numerics/models/INDEX.md`;
- any repository model document addressed by a normalized `repo://` URI; or
- an external model document supplied at runtime.

Every source is normalized, and `model.md` plus its directly cited
`lattice_contract/**/*.md` files are copied to the ignored run's
`inputs/model/` directory before workflow selection. Per-file hashes and a
deterministic bundle hash bind downstream code to the whole snapshot. External
absolute paths are never stored. The complete contract is
`lattice_numerics/models/MODEL_SPEC.md`; the focused source resolver and bundle
writer are `lattice_numerics/tools/model_source.jl`.

## Architecture

| Layer | Responsibility | Tracked state |
| --- | --- | --- |
| `lattice_contract/` | Reusable lattice geometry, named support classes, local Hilbert spaces, and candidate symmetry actions | Standalone cross-method contract |
| `models/` | Concrete Hamiltonians that bind contract supports to coefficients, boundaries, exact symmetry classifications, optional candidate topology, and benchmark entry points | Built-in knowledge |
| `library/common/observables/` | Method-independent scientific workflows such as ground-space grouping, spatial Renyi-2, MES, modular data, and TEE | Contracts and manifests |
| `library/common/diagnostics/` | Stable criterion suites, mechanical claim rules, and objective comprehensive-report contracts | Contracts and registries |
| `harness/` | Callable source-blind diagnostics, campaign/topology post-processing, validation, bounded rendering, and deterministic export | Versioned Julia package and focused regressions |
| `library/common/implementations/` | Callable common post-processing capability registry | Truthful promotion status and smoke gates |
| `library/ed/` and `library/dmrg/` | Method stages, representation adapters, composite workflows, schemas, and implementation registries | Contracts; status is explicit |
| `library/common/geometries/` | Numerical cut layouts, homology frames, finite-index maps, and representation-specific microscopic adapters | Applicability-scoped adapters |
| `environments/` | Portable dependency declarations and capability metadata | Project declarations only |
| `resources/` | Resource-profile schema, generic examples, probe and remote lifecycle | Real profiles remain ignored |
| `work/` | Model snapshots, generated code, tests, logs, checkpoints, typed outputs, and provenance | Always ignored |

The module-local ignore contract is
`lattice_numerics/.gitignore`; it keeps run workspaces and real resource state
out of version control.

A workflow states an artifact DAG. A stage performs one numerical
transformation. An adapter maps canonical model objects to a stage interface.
An implementation is callable code whose registry status determines whether it
may run automatically.

## Default concise result

When validated scientific parents are available and the summary stages run,
the workflow-facing default is the additive numerical-validation summary, not
the comprehensive diagnostic report. It is written below the run-local output
tree as:

```text
lattice_numerics/work/<source-id>/<method>/<run-id>/outputs/summary/
├── numerical_validation_summary.json
└── numerical_validation_summary.md
```

The Markdown contains compact run metadata and exactly two scientific topics:

1. ground-state degeneracy at every size, internal multiplet splitting divided
   by the excitation gap when applicable, and size dependence; and
2. Modular S and T availability, one presentation representative when unique,
   sparse fusion rules supported by validated branch checks, and
   reference-size Modular dependence.

It ends with explicit availability and limitations. It does not contain a
phase guess, a prose identification of topological order, complete criterion
tables, claim or artifact ledgers, MES or entropy sections, or benchmark
comparisons. Ambiguous branch and candidate IDs remain in JSON while complete
matrices and dense fusion tensors remain in their typed parents. An explicit
audit invocation may write a rendering receipt, but it is not part of the
default result. The complete contract is
`lattice_numerics/library/common/diagnostics/numerical_summary_contract.md`.

Availability is scientific data state, not process success. Validated values
use `REPORTED` or `AVAILABLE`; surviving alternatives use `AMBIGUOUS`; absent
required parents or too few compatible sizes use `INSUFFICIENT_DATA`;
evidence that cannot select a valid representation uses `UNRESOLVED`; and
`NOT_APPLICABLE` is reserved for a genuinely inapplicable registered route or
quantity. In particular, a q=1 internal-multiplet ratio is
`NOT_APPLICABLE`. Summary assembly may complete with envelope status
`COMPLETED` while its scientific generation status is `PARTIAL` or
`UNAVAILABLE`.

The existing row-complete v2 comprehensive report remains under
`outputs/diagnostics/` for replay, validation, debugging, and an explicitly
requested `full_diagnostics` or equivalent export. The
`diagnostic_export_optional` stage retains its full-diagnostic meaning. The
comprehensive-report contracts, frozen v1 bytes, and locked v1 export schema
are unchanged; the concise projection does not remove or weaken any internal
scientific parent.

## Built-in models

- `toric_code`: square-torus edge qubits with canonical `h[x,y]` and `v[x,y]`
  labels.
- `honeycomb_hardcore_boson`: a two-sublattice hard-core-boson Haldane model
  on a triangular Bravais torus.
- `honeycomb_spinless_fermion`: the full two-sublattice Haldane model for
  spinless fermions at target filling `nu = 1/3`, with a published two-cut
  Modular-S reference.
- `checkerboard_hardcore_boson`: the two-band checkerboard model for
  hard-core bosons at target filling `nu = 1/4`, with a published two-cut
  Modular-S reference.

Candidate topology files are interpretation context, not solver inputs.
Benchmark profiles and sealed oracles are separate. Neither may choose states,
sectors, optimizer seeds, vacuum labels, or chirality.

The two added fractional-Chern-insulator models remain calculation
specifications until compatible statistics-aware ED implementations are
promoted. Their paper-scale benchmark profiles are not ordinary smoke jobs.

## Workflow taxonomy

The common observable registry includes:

- single-particle band identity and Chern-sign checks reconstructed from the
  canonical real-space bond map;
- torus ground-space degeneracy from a validated low-energy artifact;
- multi-size ground-space stability, shape-aware finite-size scaling, measured
  symmetry correspondence, and local-indistinguishability diagnostics;
- homology-driven routing among order-four, order-six, two-cut, three-cut, and
  unresolved Modular paths;
- spatial Renyi-2 entropy;
- minimum-entangled-state search;
- Modular-S from two or three MES bases;
- Modular-T from a validated mapping-class realization;
- direct TEE from scaling or reviewed region combinations;
- TEE inferred from a validated Modular-S vacuum entry; and
- modular-matrix quality and fusion diagnostics.

The ED-first global composite is
`lattice_numerics/library/ed/workflows/topological_order_diagnosis/manifest.toml`.
It integrates these artifacts into a seven-level diagnosis rather than a
Boolean. Spectral quasi-degeneracy alone is never sufficient, and a unique
finite-size ground state is not a general no-go theorem.

## Criterion-based diagnostic reports

A diagnostic report lists every registered criterion for every observable.
Missing evidence is reported on the affected criterion and does not erase
independent observations. Raw results, derived metrics,
uncertainty, thresholds, comparison results, source-artifact hashes, and
limitations remain distinct fields. Descriptive quantities use `REPORTED`
instead of an invented threshold; missing sizes, omitted calculations,
inapplicable measurements, and unresolved branches keep their separate
statuses.

The comprehensive report contains criterion tables, status counts, a
mechanically evaluated claim ledger, a missing-data ledger, and an artifact
ledger. It has no physical master Boolean. Candidate-topology and benchmark
comparisons are excluded from the blind parent chain and may appear only as a
separate numeric post-seal appendix. The report validator and deterministic
rendering contract are indexed from
`lattice_numerics/library/common/diagnostics/INDEX.md`.

Diagnostic v1 remains a frozen compatibility family. New state, policy,
source, scope, payload, and rendering semantics use additive v2 artifacts;
mixed v1/v2 report families are rejected. The callable package, versioning
rules, CLI map, and focused test commands are documented in
`lattice_numerics/harness/README.md`.

## Default topological-order request

The default user intent is:

```text
Determine whether the selected model supports intrinsic topological order.
Use ED first, construct a resource-feasible multi-size torus campaign, analyze
ground-multiplet stability and finite-size scaling, then route to the strongest
valid Modular workflow. Do not read candidate topology or benchmark oracles
until raw results are sealed.
```

This request routes to `ed_topological_order_diagnosis`. The primary size
metric is the shortest physical noncontractible cycle; `sqrt(N_cells)` is an
explicit fallback. One size is observational, two establish only a trend,
three allow at most low-confidence simple extrapolation, and four comparable
sizes are required before quantitative extrapolation may be attempted.

ED and DMRG composite workflows produce or consume these shared typed
artifacts. Geometry adapters own only the site-layout-dependent cuts and
operators.

## Implementation status

- DMRG has a portable ITensor environment declaration and an educational
  package example. Its reusable production solver and topology
  post-processors remain `specification_only`; a run-local implementation must
  pass the current smoke and artifact gates.
- ED has a dedicated portable environment declaration, but every registered ED
  capability remains `specification_only`. The environment does not promote an
  implementation, so production ED remains `UNRESOLVED` until a compatible
  implementation passes promotion and smoke review.
- Common post-processing has its own implementation registry. Its diagnostic
  harness capabilities are independently callable and `experimental`;
  unrelated common workflow specifications retain their existing status. A
  source file or workflow document alone never promotes a capability.
- The global ED diagnosis, multi-size campaign, finite-size fitting,
  competing-order checks, and conditional Modular router are likewise
  `specification_only`. With the current registries, a real calculation stops
  at implementation resolution as `UNRESOLVED` unless a run-local
  implementation passes every required property, artifact, and smoke gate.

The concise summary assembler, renderer, workspace lifecycle, and Modular
series comparison are post-processing or orchestration capabilities. They do
not diagonalize a Hamiltonian, optimize MES states, construct raw Modular S or
T parents, or promote the final diagnosis. The real ED eigensolver,
state-reconstruction, MES optimization, raw Modular producers, route selector,
and composite scientific workflow remain `specification_only` unless the
implementation registries explicitly record a separately reviewed promotion.
Thus the default-summary description is an output contract for runs with
validated typed parents, not a claim that a fresh production calculation is
currently executable end to end.

Always consult the implementation registry rather than inferring availability
from a file, old run, environment, model, or branch.

## Local-first resources

Local execution is the default. Initialize an ignored profile and selected
environment copies with:

```bash
julia lattice_numerics/tools/init_resources.jl --all-environments
```

To prepare only one environment:

```bash
julia lattice_numerics/tools/init_resources.jl --environment dmrg
```

Initialization copies tracked declarations and writes static configuration; it
does not install packages. Each run performs a fresh ignored capability probe
with `lattice_numerics/tools/probe_resources.jl`.
Remote execution is opt-in and follows the same probe, submit, monitor,
collect, and validate lifecycle.

## Fresh calculations and disposable work

A fresh top-level scientific calculation or multi-size campaign must:

1. acquire the workspace lifecycle lock;
2. clear and recreate the singular `lattice_numerics/work/` tree;
3. snapshot the model;
4. create the new run or campaign; and
5. hold the lock until the top-level calculation finishes.

Use the non-interactive wrapper for that boundary:

```bash
julia lattice_numerics/tools/run_in_fresh_workspace.jl -- <calculation-command> [arguments...]
```

Cleanup occurs once before the campaign, never between sizes or stages and
never for resume, replay, validation, rendering, or export. A competing fresh
calculation is refused before deletion. The entire `work/` tree is disposable;
export or copy any result that must survive before starting the next fresh
calculation.

## Run artifacts

Runs use:

```text
lattice_numerics/work/<model-or-source-id>/<method>/<run_id>/
├── run.toml
├── generated/
├── inputs/model/
│   ├── model.md
│   └── lattice_contract/...
├── checkpoints/
├── outputs/
├── logs/
└── scratch/
```

The base run manifest and each typed stage artifact bind their producer,
implementation, environment, model dependency-bundle hash, parent hashes,
numerical controls, limitations, and repository-relative payload paths. Each
new model snapshot also records the entrypoint hash and every cited contract
file hash. Large states and tensors stay in HDF5; JSON contains compact
metadata, mappings, and diagnostics.

## Benchmark firewall

Raw outputs are computed, validated, transactionally sealed, read back, and
hashed before an explicitly selected oracle is opened. Comparison writes a
separate benchmark report and never repairs or replaces raw data. A mismatch is
an invalid benchmark objective, not a physical refutation.

## Extending the knowledge base

- Add a built-in model only when its document satisfies `MODEL_SPEC.md` and
  `lattice_contract/hamiltonian_specs/STANDARD.md`, using
  `lattice_contract/hamiltonian_specs/TEMPLATE.md` as its structure; cite its
  exact lattice, symmetry, local-space, and support contracts, list it in the
  model index, and keep numerical strategy out of the model layer.
- Add a workflow with `workflow.md`, `manifest.toml`, explicit applicability,
  required and produced artifact types, failure semantics, and status.
- Add an adapter only for a real representation or geometry difference, with
  applicability stated without relying solely on a model identifier.
- Add callable code only through an implementation registry entry with
  dependency identity, version/hash, status, tests, and a smoke gate.
- Add an environment to `environments/registry.toml`; keep concrete manifests
  and package resolution under ignored local resources.

Run `julia lattice_numerics/tools/validate_knowledge_base.jl` after structural
changes.

Validate a produced artifact from its selected environment with
`julia --project=<ignored-environment> lattice_numerics/tools/validate_artifact.jl <artifact.json>`.
Focused validator regression tests run with
`julia lattice_numerics/tools/tests/runtests.jl`.
The reusable model-heading and contract-reference checks are isolated in
`lattice_numerics/tools/model_contract.jl`; they deliberately perform no
mathematical-expression or symmetry proof.
The integrated additive harness suite runs with
`julia --project=<ignored-diagnostics-environment> lattice_numerics/harness/test/runtests.jl`
after initializing the local environment described in
`lattice_numerics/environments/diagnostics/README.md`.
Cross-file diagnostic reports and rendering receipts are checked with
`julia lattice_numerics/tools/validate_diagnostic_report.jl <report.json> <receipt.json>`.

## Privacy and promotion

Tracked files contain portable contracts, fictitious examples, and no
personal or machine data. Real profiles, probes, manifests, connection data,
diagnostics, generated code, logs, checkpoints, and results remain under
ignored `resources/local/` or `work/`. A reusable item is promoted only by a
separate reviewed maintenance change and must be reachable from its nearest
index or manifest registry.
