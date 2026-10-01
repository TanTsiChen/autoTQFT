# Refinement, finite-size and modular-data comparisons

`compare_measurements` reuses saved ED/MPS region entropies or finite TEE
subtractions, including text-only history, without loading or recomputing states.
Select `quantity: "entropy_nats"` (von Neumann), `"renyi2_nats"` (Renyi-2),
or `"gamma_estimate_nats"` and `samples` with
each `measurement` reference and one-based `state_index`; entropy samples also
need a zero-based `region_index` (a prefix index for default MPS cuts).
`comparison: "refinement"` holds geometry, sector and regions fixed;
an accounted complete sector partition has the same physical domain as its
unsplit space, with original coverage and precision kept separately.
`"region"` holds the actual measured state fixed; `"size"` preserves separate
boundary families and requires `sector_sequence` for restricted states.
State the physical region/state `correspondence`. Optional `tolerance` reports
empirical agreement over all selected values, not an error bound or convergence
certificate. Different bases or sectors can give different pure-state entropies.
Parity-unresolved solver columns and MPS are still pure states. Their retained
Schmidt diagnostics remain separate from physical fermionic entropy; a missing
physical value is not a zero entropy or a negative phase result. This parity
restriction does not extend automatically to ordinary N, Sz or momentum labels.
Geometry grouping does not establish fixed filling, adequate widths or
correlation-length separation; finite TEE agreement is not thermodynamic gamma.
Missing historical Renyi-2 values remain unknown. Assess state and entropy
accuracy from the retained solve diagnostics and actual refinement comparisons.

For a justified entropy area-law question, optional `area_law` on a region or
size comparison of `entropy_nats` or `renyi2_nats` accepts `boundary_lengths`
in sample order and `assumptions` explaining the physical length, cuts, sectors
and regime.
Use one boundary family and distinct lengths. It fits `S(l)=alpha*l+constant`,
reports residuals, conditioning and range sensitivity
under `drop_smallest` (default `[0,1]`). Two points determine a line but give no
residual test of the model; missing values and insufficient ranges stay visible. This empirical intercept
is not automatically gamma: account for the entropy definition, cut/sector
conventions and finite-size corrections. Fit quality does not establish the
physical premises or replace state/observable refinement. Choose whether this
analysis is informative; it is not a mandatory measurement or scaling law.

For complete complex comparisons of a physical action in two retained MES
frames, use `compare_measurements` with `quantity: "action_matrix"`,
`comparison: "refinement"`, and exactly two `samples: [{measurement}, ...]`
(reference first). Both measurements must use the same physical Hamiltonian,
geometry, cut, oriented cycle and ket action. Supply `overlaps` with saved
`ed_overlap` or `mps_comparison` measurements covering the original frame
columns; candidate Gram matrices supply overlaps already measured within a
frame. A plain `mapping_class` measurement without MES/state selection can
also supply its retained source Gram in those original coordinates.
Missing overlaps are not assumed zero. This postprocessing loads no
states and requests no solve. It derives a column permutation and individual
phases from actual physical overlaps, then compares the original complex
matrices and Gram metrics. No target matrix, arbitrary basis mixing or
orthogonalization is used. Read the matching ambiguity, ray distances and
original leakage/status alongside the optional empirical `tolerance` result.
Agreement does not resolve ground selection, spectral coverage, physical
modular applicability, vacuum labels or common framing phases.

For final refinement of two saved `U*S^-1` decompositions, the same entry
accepts `quantity: "modular_s"` for complete complex S-entry differences or
`quantity: "relative_twists"` for phase ratios. Twist tolerance is complex-plane
chord distance between unit phases; wrapped angular differences are reported
separately. Every original vacuum branch is compared using the physical ray
correspondence. Inspect the full-action and source diagnostics as well: stable
ratios do not certify accurate states or modular applicability. This test neither
selects a vacuum nor changes a forward/inverse twist convention.

For two-/three-cut measurements, `quantity: "modular_s"` also supports
same-geometry `comparison: "refinement"`. It matches physical rays separately
for each unchanged region/cycle before comparing raw-overlap conventions.
Read each cut's matching ambiguity and ray distances. Two-cut results remain
overlaps with unresolved S identification. Across sizes, use `comparison:
"size"` and a caller-justified `basis_column_orders` for every later sample;
there is no physical overlap between different Hilbert spaces. See the
[cut-comparison contract](../../../../docs/design/first-round-numerical-protocol.md#retained-cut-refinement).

For relative twists or saved generator S candidates across sizes, use
`quantity: "relative_twists"` or `"modular_s"` and `comparison: "size"` with the reference
sample first. It has only `measurement`; each later sample also supplies
`column_order`, mapping each reference column to an original column of that
sample. Justify this correspondence independently of agreement with a target
or the measured twists. The tool checks the Hamiltonian/couplings, boundary
family, MES cycle and action direction, but it cannot verify physical sector
identity. Restricted sources also need `sector_sequence` explaining charge or
filling and sector correspondence. Do not supply cross-size `overlaps`: these
states occupy different Hilbert spaces. All vacuum branches, source quality
and finite discrepancies remain; geometry grouping distinguishes fixed width
from growth in both directions. Agreement under the declared correspondence
does not certify convergence or bulk modular data. S comparison keeps every
complex entry in each saved `U*S^-1` vacuum gauge and applies the same declared
permutation to both indices; its tolerance is the maximum complex entry
difference. It performs no additional phase fitting or matrix repair. This
route does not align independently phased two-cut MES overlaps or select a
vacuum. Same-geometry state/observable refinement and physical applicability
remain separate checks.

Use `compare_sizes` with explicit distinct-instance `experiment_ids`, optionally `qs` and
`finite_size` assumptions. It requires the same definitions and parameters and
keeps different boundary conditions in separate families. Include requested but
unavailable sizes to expose missing coverage. A fit selects one boundary family.
Without `qs`, every returned prefix enters the comparison. Without declared
length coordinates, models, ranges and remainder bounds, no scaling fit is
performed. The result is conditional on those assumptions and the actual
spectral errors. Neither a fit nor finite gaps establish a bulk phase. `guide`
and `analyze` do not repeatedly refit a stored assessment.
Use `experiment_ids` for individual spectra and an ordered `sector_analyses`
list for retained unions, including through `history/sNNNN/`. Both lists can
contribute distinct sizes to the same comparison: a smaller full-charge ED
and a larger momentum union need no artificial wrappers or member anchors.
Each source retains its physical instance and original spectral coverage;
omitted momentum sectors do not become complete through this composition.

For a restricted-sector fit, also declare `sector_sequence`: explain how its
charges and labels vary with size (for example fixed filling or fixed particle
number). Inspect every stored selection. Those are different limits; no sector
label alone establishes global ground-state ordering. Compare restricted and
unrestricted spectra separately when fitting.

Follow internal splitting and the gap above every relevant candidate manifold
separately. `manifold_changes` reports finite differences with their numerical
uncertainty; overlap is not a plateau and decrease is not a gapless limit.
`finite_size.quantity` selects `exterior_gap` (default) or `internal_splitting`;
use a justified model for that quantity, not one shared by assumption with the
other scale. Exponential tunneling need not follow an inverse-power ansatz.

For two-dimensional questions compare growth in both physical directions with
fixed-width and other aspect-ratio sequences. Inspect the physical metric,
shortest periodic cycle, parity and commensurability. A positive fixed-width
limit is not a two-dimensional bulk gap. On cylinders, distinguish boundary
excitations and boundary-dependent degeneracy from bulk evidence. Keep
competing q, locally distinguishable symmetry-breaking states and insufficient
width visible; neither one spectrum nor a gap ratio determines physical GSD.
