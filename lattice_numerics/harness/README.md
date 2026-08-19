# Lattice Numerics Diagnostic Harness

This package contains the callable, source-blind post-processing used to
resolve policies and sources, evaluate criterion and claim records, assemble
campaign diagnostics, render bounded reports, and export deterministic
diagnostic packages.

The immutable v1 report implementation is retained under `src/legacy/` so
sealed v1 rendering receipts continue to replay against the original source
bytes. Breaking state, policy, source, scope, and payload semantics use v2
schemas and the modules under `src/diagnostics/`, `src/campaign/`,
`src/topology/`, and `src/validation/`.

The harness uses Julia standard libraries plus JSON3 for CLI JSON I/O. It does
not diagonalize Hamiltonians and does not change the implementation status of
the ED solver.

## Version and mutation boundary

- V1 schemas and the byte-frozen v1 report implementation are immutable.
- V2 criterion, observable, claim, report, and rendering artifacts form one
  internally consistent family; cross-family assembly is rejected.
- Harness stages consume typed, hashed parents and create child metadata,
  receipts, reports, Markdown, and exports. They never rewrite a scientific
  parent artifact.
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
  campaign indexes, per-size spectrum metrics, correspondence,
  commensurability, spectrum series, and finite-size analysis;
- `lattice_numerics/harness/src/topology/` for projected local operators,
  twist-subspace transport, MES minima and branches, blind Modular alignment,
  quality grading, and branchwise Verlinde replay; and
- `lattice_numerics/harness/src/validation/` for schema compatibility,
  source/artifact closure, report replay, and role-specific benchmark
  eligibility.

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

## Tests

Initialize the ignored local diagnostics environment as described in
`lattice_numerics/environments/diagnostics/README.md`, then run the integrated
suite with:

```bash
julia --project=<ignored-diagnostics-environment> lattice_numerics/harness/test/runtests.jl
```

`harness/Project.toml` is the portable package declaration; concrete package
resolution and `Manifest.toml` remain in the ignored local environment.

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
