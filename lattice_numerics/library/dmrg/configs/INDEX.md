# DMRG Configuration Index

## Run configuration

Every generated run has one authoritative configuration:

`lattice_numerics/work/<model>/dmrg/<run_id>/run.toml`

It is generated from the current user request, the model specification, the
method contract, and the selected resource profile. Submission wrappers may
reference this file but may not override its scientific or numerical values.

## Required sections

| Section | Required content |
| --- | --- |
| Top level | `schema_version` |
| `run` | Model identifier, method, run identifier, execution stage, repository-root-relative run directory |
| `model` | Model-specification path, model parameters, and lattice inputs |
| `solver` | `Dmax`, `E_cut`, sweep schedule, cutoff, observer settings, eigensolver settings, orthogonality penalty, energy-clustering tolerance |
| `random` | Seed or recorded seed-generation policy |
| `resource` | Selected profile identifier and backend |
| `output` | Result-schema version and repository-root-relative HDF5, sidecar, and event-log paths |

Every finite bound must be named by role. For example,
`requested_candidate_count` is clearer than `limit`.

## Review requirements

- Model-scale-dependent settings must be explicit.
- The convergence observer must be enabled, use a positive objective-energy
  change tolerance, and require at least two completed sweeps. The total
  scheduled sweep count must meet that minimum. A normal solver return or
  maximum-sweep termination is not convergence evidence.
- Optional acceleration must be explicitly enabled.
- Resource quantities must not alter the scientific configuration.
- No field may contain credentials, user or host identity, or an absolute
  filesystem path.
- A copied example configuration is not authoritative until reconciled with
  the selected model and user request.

## Scope boundary

This directory defines model-independent DMRG run-configuration semantics
only. It must not contain or index files named for concrete models.

Model-specific representation rules belong to the selected model under
`lattice_numerics/models/<model>/methods/`. Read only the binding listed by
that model's method-binding index. Physical inputs remain authoritative in
`model.md`, and run-specific numerical controls remain in `run.toml`.
