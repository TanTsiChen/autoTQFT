# ED Feasibility Estimation Stage

## Purpose

Estimate exact finite-basis dimensions and conservative storage costs before a
smoke or production-sized ED run is admitted.

## Inputs

Use only the normalized model snapshot, legal size and filling candidates,
applicability-matched local-space and symmetry adapters, candidate
implementation families, requested observables, and a fresh sanitized resource
probe. Compare alternatives at each size; no model identifier selects a method.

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

The callable capability `ed_feasibility_estimation` is experimental and indexed
in the ED implementation registry. `plan_execution` evaluates physical and
observable requirements, individually verified symmetries, common-basis state
reconstruction, software availability, static resources, independent smoke
measurements, and post-smoke target estimates. It records method alternatives
and rejection reasons in the existing run-local workflow plan. Promoted,
external-package, and run-local implementation sources use the same checks;
none is automatically favored by its source category.
