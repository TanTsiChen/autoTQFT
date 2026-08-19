# ED Symmetry Fingerprint Stage

## Purpose

Measure structured quantum numbers for every retained low-energy state instead
of treating a free-form sector label as cross-size evidence.

## Inputs

Use a validated low-energy spectrum, reconstructed common-basis states when
needed, lattice mapping, and only generators whose covariance with the
resolved Hamiltonian passed at runtime.

## Transformation

For each verified translation, point-group action, internal symmetry, or
integral of motion, retain its canonical action hash, order, label convention,
and covariance error. Measure generator eigenvalues and preserve both raw ED
integer labels and physical momentum in the recorded reciprocal basis.
Degenerate states are treated as a subspace before choosing a diagonal basis;
unavailable labels are null rather than inferred from filenames or benchmark
expectations.

## Outputs

Emit `symmetry-fingerprint-v1` with one complete generator record and one
fingerprint for every sorted low-energy state.

## Validation and failure semantics

Generator and state identifiers are unique; every state addresses every
verified generator exactly once; multiplicities and uncertainties are
retained; and the energy ordering agrees with the spectrum parent. Unresolved
degenerate-subspace diagonalization remains `UNRESOLVED`.

## Implementation status

Capability `symmetry_fingerprint` remains `specification_only`.
