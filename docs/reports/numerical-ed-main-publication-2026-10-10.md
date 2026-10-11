# Independent ED foundation on main

This publication supplies the missing ED solve/state foundation on main
`e0a501f2a`, including the qualified row-action and workspace improvements from
`5be2dbb1f`. Closed #159/#160 and the historical review of #219 remain original
evidence, not merge prerequisites. No lattice, theory or shared Worker owner
is replaced.

The complete scope is matrix-free Hamiltonian construction, physical/charge/
momentum coordinates, standard Hermitian solving, retained arrays and direct
state/entropy operations. The older MPO constructor is omitted from this ED
publication; the qualified native-MPS implementation is a later separate unit.
ED MES/modular tools and their one dependent translation-measurement test also
follow separately. No compatibility adapter is introduced to split these units.

The assembly passes 54 real-runtime and 22 separate complex-runtime controls.
They exercise independent explicit Hamiltonian references, finite local spaces,
fermionic signs, wrong-lowest-spectrum adversaries, exact degeneracies, changed-H
cold solving, fixed-H reuse, symmetry blocks, residuals, Gram diagnostics, array
reopening and charge-aware entropy. Native algorithm/tolerance settings remain
unchanged; no model-specific agent instruction is added.

The real selection is `hamiltonian_test`, `states_test`, `solving_test`,
`low_energy_test`, `binary_rows_test` and `entanglement_test` under
`autotqft.numerical`. The complex process initializes
`slepc_solver.runtime(np.dtype('complex128'))` before running
`solving_test.MatrixFreeComposition`, `hamiltonian_test.SolveComposition` and
`translations_test`. These are focused numerical controls, not a fresh six-model
autonomous study or a complete numerical release.

Qualified environments and original scientific evidence are reused. Exact
commands and logs remain in the existing split-delivery work record; temporary
test inputs and state files are cleaned by their fixtures.
