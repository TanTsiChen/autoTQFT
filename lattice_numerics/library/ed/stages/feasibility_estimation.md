# ED Feasibility Estimation Stage

## Purpose

Estimate exact finite-basis dimensions and conservative storage costs before a
smoke or production-sized ED run is admitted.

## Inputs

Use only the normalized model snapshot, legal size and filling candidates,
applicability-matched local-space and symmetry adapters, candidate
implementation families, requested observables, and a fresh sanitized resource
probe. Compare alternatives at each size; no model identifier selects a method.

`MethodPlanning.build_method_candidates(...; request, repository_root)` accepts
an optional `size.symmetry_decomposition` containing `record` and
`verification_source`. The source is an existing `validation-report-v1` parent
reference with its artifact ID, repository-relative path, and exact file SHA-256.
It must come from an independent validator implementation and contain passing
`complete_symmetry_sector_decomposition_v1` and
`common_basis_reconstruction_cost_v1` checks. Their `observed` values bind the
complete decomposition record and its reconstruction cost respectively.

The record declares `sector_decomposition_id`, `hamiltonian_identity`, `size_id`,
`implementation_identity`, `full_hilbert_dimension`, `verified_symmetries_used`,
`symmetry_evidence_sha256`, `sector_bound_verified`, `sector_dimensions`,
`largest_sector_dimension`, `largest_working_dimension`, `representation`,
`bytes_per_amplitude`, `stored_state_count`, and
`common_basis_reconstruction_cost` (`memory_bytes` and `work_units`). The symmetry
hash is produced by `MethodPlanning.symmetry_evidence_sha256` from the complete
current-Hamiltonian verification records. The independent numerical validator
owns the sector-basis and reconstruction checks; the planner authenticates its
receipt, checks these bindings, and replays the integer sum and maximum of sector
dimensions. A PASS label or a method name alone cannot reduce the estimate.

Only the symmetry-resolved candidate consumes a verified decomposition. Other
methods retain the full dimension. Missing, stale, or altered proof falls back
to full conservative dimensions and records the reason. Full common-basis state
storage remains a lower bound, and sequential-sector work includes every sector.
The chosen proof, dimensions, reconstruction costs, and source hash remain in
the existing workflow plan. Static feasibility still requires independent smoke
evidence before the candidate may be selected for production.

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
