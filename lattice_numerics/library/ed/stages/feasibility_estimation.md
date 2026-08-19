# ED Feasibility Estimation Stage

## Purpose

Estimate exact finite-basis dimensions and conservative storage costs before a
smoke or production-sized ED run is admitted.

## Inputs

Use only the normalized model snapshot, legal size and filling candidates,
applicability-matched local-space and symmetry adapters, the selected
implementation family, and a fresh sanitized resource probe.

## Transformation

For every proposed size, validate boundary conditions, physical parameters,
charge integrality, site count, geometry-dependent multiplicities, and
Hermiticity. Compute the full Hilbert dimension exactly. Estimate the largest
sector without assuming an unverified symmetry, vector bytes from the selected
precision, Krylov workspace from the declared subspace and retained-vector
policy, and state-storage bytes for requested eigenvectors and modular inputs.

The estimate labels every bound as physical scope, exact transformation,
search control, or operational stop. It ranks candidates by shortest physical
noncontractible cycle within shape and commensurability families, not by site
count alone.

## Outputs

Emit feasibility records consumed by `ed_multi_size_spectrum_campaign_v1`.
The records become entries in `ed-size-campaign-v1`; dynamic probe detail
remains under ignored local resources.

## Validation and failure semantics

Exact combinatorial dimensions and byte formulas replay independently. An
unknown sector bound is conservative. Missing capacity is
`RESOURCE_UNAVAILABLE`; dependency or implementation gaps are
`DEPENDENCY_MISSING` or `UNRESOLVED`. None is a physical conclusion.

## Implementation status

Capability `ed_feasibility_estimation` remains `specification_only`.
