# Single-Particle Band Geometry Workflow

## Purpose

Verify the identity and chirality convention of a periodic one-body lattice
model by independently reconstructing its Bloch Hamiltonian from the canonical
real-space coefficient map.

## Applicability

The normalized model snapshot defines every one-body channel, periodic-image
multiplicity, orbital position, primitive translation, and arrow convention.
The workflow does not apply to an incompletely specified figure-only bond map.

## Required artifacts

`model-snapshot-v1`. The producer hashes the fully resolved canonical bond map
used for every reported band quantity.

## Produced artifacts

`single-particle-band-v1`, containing the bond-map hash, Bloch and orbital
sewing convention, evaluation specification, ordered bands or a payload
reference, target-band bandwidth, direct gap, flatness, Chern number,
Hermiticity error, uncertainty, status, and limitations.

## Algorithm stages

Resolve directed real-space channels before periodic aggregation, add the
declared Hermitian conjugates, Fourier transform using the recorded orbital
positions, and compare independent analytic or direct-sum constructions where
available. Order bands by energy at each momentum, evaluate bandwidth and the
same-momentum direct gap, and compute the target-band Chern number with the
required orbital sewing matrices at Brillouin-zone boundaries.

## Numerical controls

Momentum grids and analytic evaluation points are physical evaluation scope,
while convergence refinements are search controls. Record both separately.
Never swap bands, conjugate eigenvectors, or reverse arrows to obtain a desired
Chern sign.

## Validation gates

Require coefficient-map Hermiticity, analytic-versus-direct Bloch agreement,
finite ordered energies, a target index in range, grid-refinement stability,
integer Chern convergence within declared uncertainty, and agreement between
the Chern sign and the recorded canonical arrow convention.

## Ambiguity and failure semantics

An unresolved bond orientation, orbital sewing map, or band crossing makes the
identity `UNRESOLVED` or `INPUT_INCOMPLETE`; candidate topology cannot repair
it. Arrow reversal is a separately reported convention branch.

## Resource model

Dense matrices scale with the orbital count at one momentum. Large energy
tables use an HDF5 payload; compact analytic checks may remain in JSON.

## Benchmark hook

Only after the raw band artifact is validated, sealed, read back, and hashed
may an explicitly selected band oracle be opened. Comparison never changes the
bond map, band label, sewing matrices, or chirality.

## Composition examples

A model-validation plan may run this workflow before many-body ED as a
Hamiltonian identity check. Its result is diagnostic and cannot select a
many-body sector or ground-space dimension.

## Implementation status

The common workflow and capability remain `specification_only`.
