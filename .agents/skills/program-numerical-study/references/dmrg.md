# Native MPS solving, refinement and ED calibration

`method: "dmrg"` selects finite native two-site DMRG. Supply `mps_options`
with explicit `trunc_params.chi_max` and `max_sweeps`; supported native
tolerances, mixer, local diagonalization and Lanczos settings appear in the
tool schema. An optional `seed` selects a product start. Additive/parity sectors
use the same physical charge definitions as ED; translation-sector MPS is not
supported. Its requirements use tensor/workspace estimates, independently of
ED's full-vector `max_dimension` scope. `auto` continues to select ED.

DMRG returns one variational MPS, its energy, native sweep/truncation/canonical
diagnostics and chain-prefix entropies. Native stability is distinct from state
or observable accuracy. In the qualified TeNPy backend, live `S`/`max_S` are
statistics of its approximate bond-entropy diagnostics; `Delta_S` is the change
of their mean per sweep, not the change of a selected physical region's entropy.
`max_S_err` tests absolute `abs(Delta_S)`; `max_E_err` tests
`abs(Delta_E / max(E, 1.0))`, using the native energy convention. These are
stopping criteria, not promised errors of the state or measured observables.
Judge further effort by the uncertainty in the intended measurement: drifting
fixed-bond sweeps, finite-bond error, inaccurate local solves and independent
low-energy basins call for different checks. Close energies alone do not settle
state or observable agreement. Compare an informative retained-state refinement
or smaller matched ED control with the cost of a larger solve; neither variance
nor one native flag is a universal stopping gate.
First-sweep energy change is undefined. The binary HDF5
state remains bound in the original run and history, outside the text catalogue.
`dmrg_krylov_warning` exposes a native warning about the reconstructed local
solver vector's norm before renormalization. Its values remain in
`diagnostics.krylov_reconstruction_norms`; they are distinct from final MPS
canonical precision and zero discarded weight.
In the qualified TeNPy Lanczos backend, `lanczos_params.E_tol` compares the
previous minus current lowest Ritz energy with a threshold in energy units;
`P_tol` bounds the squared Ritz-residual/local-gap estimate. Neither is a requested
number of accurate digits. A scalar MPO shift can affect floating-point
resolution but does not turn `E_tol` into a relative tolerance. Distinguish
these local criteria from sweep convergence and measured state/observable
accuracy; simultaneous changes of local tolerances and sweep effort do not
isolate the cause of an improvement.
`N_cache` defaults to `N_max`. Reducing it can require replay of evicted
Krylov vectors and also limits local reorthogonalization to retained vectors.
For refinement, `create_experiment.initial_experiment_id` selects a current or supplied historical
MPS of the identical physical Hamiltonian, geometry and sector; choose explicit
new native settings. It copies the completed state and preserves the original.
It does not resume a partial sweep or continue an environment cache. Use a
fresh `seed` in a separate experiment when an independent product start is informative.

`create_experiment.orthogonal_experiment_ids` optionally supplies current or historical MPS of the
identical physical model and native sector as explicit orthogonality references.
These are frozen job inputs, separately from an optional `initial_experiment_id`.
The native engine projects against them; a recorded scalar energy shift keeps
excluded zero modes above the allowed spectrum for dense and Lanczos local
solves. Reported physical energies and progress undo that shift. Raw native
sweep statistics retain their documented shifted convention. Costs include all
references and overlap environments. Final normalized overlaps are diagnostics,
not proof of an eigenvalue index or complete low-energy manifold: inaccurate
references can bias an otherwise well-converged constrained result.

For MPS, `measure` accepts ordinary `products`, `entanglement` (all chain
prefixes or explicit physical `regions`), and `mps_comparison` with
`other_experiment_id`, `energy_tolerance` and `observable_tolerance`. A comparison may
also select `products`. Omit ED `qs`. Selecting ordered `candidate_experiment_ids` for
`products` measures all transition matrix elements, the actual candidate Gram
metric and scalar deviations within a resolved span. `connected_split` then
measures the complete physical product and its factors; intermediate
subspace projections are not inserted. Dependent candidates retain raw
matrices without an invented full-rank ensemble. Omit `experiment_id` for that route;
all candidates must share a physical model and native sector.

Separate finite MPS routes also support `tee` with three disjoint physical
regions and a KP/LW `construction`; `mes` with one region, `mes_options` and
explicit `candidate_experiment_ids`; and conditional `modular_s`/`mapping_class` using
retained MES bases or an explicitly justified physical circuit. A torus-cut
`boundary_cycle` is needed for later MES interferometry. The current gate
route requires contiguous, parity-even, native-charge-preserving unitaries;
general adiabatic MPS transport is unavailable. Region rearrangement and
candidate sums can increase bonds; memory estimates include this added work.
For a declared native charge sector, estimates use its complete physical
Schmidt dimensions through each rearrangement; a full-space rank forecast is
unnecessarily pessimistic for, for example, a low fixed particle number.
These tools retain finite-state, candidate-span, geometry and operation
limitations. Their availability does not establish complete ground-space
coverage, observable convergence or a physical modular interpretation.

For a small-system ED/DMRG comparison, use `kind: "ed_overlap"` with an MPS
`experiment_id`, an ED `other_experiment_id`, and explicit ED prefix counts `qs`. It returns
normalized overlaps, distance to each selected span, projected weight and
reference rank/Gram diagnostics. Both states use the identical physical
Hamiltonian and geometry; original ED sector/coverage evidence remains bound.
Membership in a selected span does not identify that span as the physical
ground manifold. The comparison contracts the original ED physical coordinates
and retains the weight outside them without expanding the full physical ket.
Its estimate includes native tensors, coordinate-prefix batches and ED/SVD
workspace; a small ED sector therefore remains useful for an MPS benchmark.

`compare_sizes` and `compare_sectors` retain their ED spectral meaning.
Before relying on larger DMRG calculations, use a matched affordable ED/DMRG
instance or compatible qualified calibration to check energies, the relevant
state/span and selected observables. Reuse that calibration at its scope;
each new size does not need another solver benchmark. Let observed bond and
observable convergence inform the next MPS request and its cost. One larger
DMRG state does not independently establish a phase or replace size trends.
