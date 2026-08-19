# ED Multi-Size Spectrum Campaign Stage

## Purpose

Plan and bind an auditable ladder of independent torus ED runs that share one
physical parameter set while separating spectrum and Modular size sets.

## Inputs

Consume the normalized model snapshot, feasibility records, verified
implementation and environment identities, shape and commensurability policy,
and the requested evidence scope.

## Transformation

Select the smallest legal smoke size first. Only after the implementation's
parse, indexing, basis, dense-reference, Hermiticity, wrapping, symmetry,
sector, residual, coverage, write/readback, and smoke gates pass may larger
entries run. Each size has its own run manifest, probe, terminal status,
spectrum, ground-space result, and symmetry fingerprint.

Physical couplings and Hamiltonian conventions remain fixed. Filling and
charge are revalidated at each size. A source change creates a distinct
implementation-family identity and invalidates earlier smoke evidence for that
family. `spectrum_size_set` maximizes safe low-energy coverage;
`modular_size_set` additionally requires retained states, valid cuts, and
tractable MES or mapping-class work.

The campaign records both the preferred physical-cycle metric and the
`sqrt(N_cells)` fallback, plus which one is selected. If physical cycle lengths
are unavailable, their entry fields remain null and the fallback is explicit;
they are never populated with an invented lattice-name heuristic.

## Outputs

Emit `ed-size-campaign-v1` and bind each produced `low-energy-spectrum-v1`,
`ground-space-v1`, and `symmetry-fingerprint-v1`. The campaign itself stores no
large state vectors.

## Validation and failure semantics

Every size ID and run ID is unique; declared size sets resolve; completed
non-smoke entries bind spectra and ground spaces; all parent hashes replay; and
no result or benchmark changes later size admission. A resource stop preserves
completed entries and leaves the campaign `RESOURCE_UNAVAILABLE` or
`UNRESOLVED`.

## Implementation status

Capability `multi_size_spectrum_campaign` remains `specification_only`.
