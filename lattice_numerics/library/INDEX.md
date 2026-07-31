# Numerical Method Library

This directory contains reusable, reviewed knowledge for numerical methods. It
does not contain model definitions or run artifacts.

## Method index

| Method | Entry point | Current state |
| --- | --- | --- |
| Density-matrix renormalization group (DMRG) | `lattice_numerics/library/dmrg/INDEX.md` | Workflow contract and one runnable educational example |
| Exact diagonalization (ED) | `lattice_numerics/library/ed/INDEX.md` | Workflow contract; no promoted implementation yet |

## Selection rule

Read only the method index selected for the task. From that index, load the
relevant workflow, configuration contract, schema contract, and at most one
closest example. Model definitions are loaded separately from
`lattice_numerics/models/INDEX.md`.

All generated source, inputs, checkpoints, logs, and outputs belong below
`lattice_numerics/work/<model>/<method>/<run_id>/`. Nothing in this library is a
run directory.
