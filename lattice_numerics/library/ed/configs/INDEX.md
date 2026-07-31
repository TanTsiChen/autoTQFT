# ED Configuration Index

Every generated run has one authoritative configuration:

`lattice_numerics/work/<model>/ed/<run_id>/run.toml`

## Required sections

| Section | Required content |
| --- | --- |
| Top level | `schema_version` |
| `run` | Model identifier, method, run identifier, execution stage, repository-root-relative run directory |
| `model` | Model-specification path, model parameters, lattice inputs, and boundary conditions |
| `solver` | `E_cut`, Lanczos subspace size, residual tolerance, iteration/restart bounds, initial per-sector target, and coverage rule |
| `symmetry` | Directions to test and declared coordinate translations |
| `backend` | Explicit `cpu` or `cuda` selection and precision |
| `resource` | Selected profile identifier and execution backend |
| `output` | Result-schema version, HDF5 or genuine MAT-v7.3 selection, eigenvector-storage choice, and repository-root-relative artifact, sidecar, and event-log paths |

## Portable baseline

The baseline method has no mandatory GPU or scheduler. CUDA and MAT output are
enabled only by explicit configuration and available dependencies.

An implementation may propose `krylov_dimension = 16`,
`residual_tolerance = 1e-12`, `maximum_krylov_steps = 100`, and
`initial_sector_target = 10` as reviewed starting values. These are numerical
settings, not universal physical constants. They must appear in `run.toml`,
survive smoke validation, and be reconsidered when the requested `E_cut`,
sector dimensions, precision, or convergence behavior requires it.

No field may contain credentials, user or host identity, personal paths, or
absolute filesystem paths.
