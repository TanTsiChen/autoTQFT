# ED Local-Operator Ground-Space Projection Stage

## Purpose

Project mechanically generated local operators into a reconstructed ED ground
space for the method-independent local-indistinguishability workflow.

## Inputs

Use validated common-basis ground states, their lattice mapping, normalized
model local degrees of freedom and Hamiltonian supports, plus explicitly
supplied user operator families when present.

## Transformation

Generate complete operator families for the declared support radius, apply
each operator matrix-free, and compute the ground-space matrix `P O P`. Retain
diagonal spread, off-diagonal norm, operator norm, projection uncertainty, and
the worst offending operator. Candidate topology and benchmark data are not
operator generators.

## Outputs

Provide projected matrices or compact statistics to
`local_indistinguishability`, which emits
`local-indistinguishability-v1`. Large projected or intermediate payloads stay
in HDF5.

## Validation and failure semantics

Direct dense small-system projections, basis-order changes, Hermitian operator
controls, family coverage, and payload readback pass. Incomplete support or
state error comparable to the signal is `UNRESOLVED`, not local
indistinguishability.

## Implementation status

Capability `local_operator_ground_space_projection` remains
`specification_only`.
