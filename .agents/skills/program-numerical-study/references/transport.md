# Optional transport and Chern calculations

`transport` consumes ordered `path_experiment_ids`, starting with `experiment_id`, and one common
`qs` prefix. Each experiment must already have a computed frame in the same physical
factor basis, geometry and selected sector. Vary declared physical parameters
through ordinary experiments. Repeat the initial experiment to close an identity loop; a
distinct endpoint requires an explicit physical `action` identifying its frame
with the initial coordinates. Compressed coordinates support identity closure
and physical-permutation endpoint actions, with all transformed support retained.
Optional `state_coefficients` supplies a complete unitary change of the initial
frame, for example a qualified orthonormal MES basis in that same span. It
cannot truncate the span or orthogonalize nonorthogonal minima. Intermediate
frames remain in their original gauges; the holonomy transforms covariantly.
The optional `tolerance` (default 1e-7) selects the link/closure and sampled
state-precision assessment; it does not loosen the unitary-gate checks.
Inspect every link's singular values, endpoint leakage, each sample's retained
gap/coverage and residual-based state-precision estimate. No polar completion
fills a singular overlap or hides endpoint leakage. A computed discrete holonomy
does not establish a gap between samples: compare independently refined paths,
then investigate the physical size/geometry limit and any nonuniversal phase.
An optional S/T interpretation requires `mapping_class`, `cycle_action` and
`framing` together on a two-dimensional torus. These declarations neither
prove endpoint Hamiltonian intertwining nor identify a mapping class.
No benchmark construction or answer is supplied.

`chern` consumes rectangular `grid_experiment_ids`, two ordered `grid_parameters`, their
positive exact-expression `periods`, and one common `qs` prefix. Coordinates
increase within one period, with `experiment_id` at the first point. The grid varies only
those parameters within one physical family, basis and sector. Sampled periodic
seams require exact identity of H under a parameter period; no repeated endpoint
ED is needed. The result retains determinant-link conditioning, plaquette
phases, discrete integrality and sampled gap/subspace support. Grid convergence,
continuum Chern number, Hall conductance and chiral central charge are separate;
the tool does not infer them from its discrete integer.
