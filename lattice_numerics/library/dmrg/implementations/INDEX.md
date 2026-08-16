# DMRG Implementation Registry

The machine-readable registry is
`lattice_numerics/library/dmrg/implementations/registry.toml`.

This registry is the authority for deciding whether an existing implementation
may be called automatically. A file that is not indexed here is not a promoted
implementation, even when it previously produced a useful numerical result.

## Status values

- `production`: callable after configuration and capability checks; covered by
  the current schemas and smoke tests.
- `experimental`: reusable only when the user explicitly accepts the stated
  limitations and the current run repeats all required validation.
- `specification_only`: no callable implementation is promoted; generate a
  run-local implementation and validate it before use.
- `educational`: demonstrates a package API only and must not be treated as a
  production solver.

## Registered capabilities

| Capability ID | Entry point | Status | Automatic action |
| --- | --- | --- | --- |
| `mps_mapping` | None | `specification_only` | Generate and validate an applicability-matched MPS mapping |
| `mpo_construction` | None | `specification_only` | Generate and validate the MPO from resolved model terms |
| `low_energy_search` | None | `specification_only` | Generate the sequential multistart candidate search |
| `replica_swap` | None | `specification_only` | Generate and validate a four-layer purity evaluator |
| `three_oriented_mes_bases` | None | `specification_only` | Compose three cuts, MES, and direct Modular-S after parent validation |
| `transverse_field_ising_example` | `lattice_numerics/library/dmrg/examples/transverse_field_ising.jl` | `educational` | Read only for ITensorMPS API guidance |

## Resolution algorithm

For every requested capability:

1. Match the model, method, observable, schema version, backend, and required
   features against this registry.
2. When exactly one compatible `production` entry exists, validate its declared
   dependencies and call it with the current `run.toml`.
3. When only an `experimental` entry exists, report its limitations and require
   explicit authorization before use.
4. When no compatible callable entry exists, generate exactly one
   implementation under the active ignored run directory. Reuse reviewed
   library contracts and package-level patterns; do not copy model physics from
   an unrelated example.
5. Run syntax, configuration, model-to-code, schema, path, privacy, and
   resource checks. Then pass the smallest valid smoke run before production.
6. Record `implementation_origin`, source paths, source-content hashes,
   environment declaration, schema versions, and generated-source hash in the
   run metadata.
7. Do not change generated source or solver semantics between smoke and
   production. Any change invalidates the smoke result.

## Historical and cross-branch code

Code found in Git history, another branch, an ignored run directory, or an
unindexed path may be inspected as implementation evidence only when the user
has authorized that scope. Before reusing any part, audit it for:

- agreement with the current model snapshot and selected adapters;
- current package APIs and environment declarations;
- structured parsing rather than regular-expression parsing of JSON;
- removal of fixed scheduler, accelerator, thread, and absolute-path
  assumptions;
- convergence evidence and objective-versus-physical energy separation;
- rollback-safe output and current schema compliance; and
- current optimizer and scientific-validation requirements.

Such code remains run-local until a separate review promotes a reusable
component and adds it to this registry. Numerical success in an earlier run is
evidence, not automatic production authority.
