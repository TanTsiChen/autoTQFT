# Geometry Adapter Index

| Adapter ID | Applicability | Produced role | Contract |
| --- | --- | --- | --- |
| `square_torus_edges_three_cuts_v1` | Even square torus; local degrees of freedom on horizontal/vertical edges labelled `h[x,y]`, `v[x,y]` | Three oriented `cut-spec-v1` artifacts | `lattice_numerics/library/common/geometries/square_torus_edges/three_cuts.md` |
| `honeycomb_torus_two_half_cuts_v1` | Even extent along each requested primitive direction; A/B sites use canonical honeycomb indexing | Two half-torus `cut-spec-v1` artifacts | `lattice_numerics/library/common/geometries/honeycomb_torus/two_half_torus_cuts.md` |
| `honeycomb_square_4x4_rotation_q_v1` | Exactly `Lx = Ly = 4` with validated canonical arrow and coefficient invariance | `mapping-class-operator-v1` diagnostic | `lattice_numerics/library/common/geometries/honeycomb_torus/square_4x4_rotation_q.md` |
| `two_oriented_noncontractible_cuts_v1` | Torus model with one applicability-matched concrete two-cut geometry adapter | Two oriented `cut-spec-v1` artifacts | `lattice_numerics/library/common/geometries/two_oriented_noncontractible_cuts.md` |
| `checkerboard_torus_two_half_cuts_v1` | Canonical two-sublattice checkerboard torus; even `Lx` and `Ly >= 3` with the reviewed odd-width rule | Two paper-oriented `cut-spec-v1` artifacts | `lattice_numerics/library/common/geometries/checkerboard_torus/INDEX.md` |
| `fractional_torus_half_cut_v1` | Explicit reviewed fractional torus embedding | One oriented `cut-spec-v1` artifact | `lattice_numerics/library/common/geometries/fractional_torus/half_cut.md` |

Applicability depends on geometry, labels, boundaries, and local layout, not on
a concrete model ID alone. A cut adapter emits actual sorted site lists and
orientation data; a cut name is not sufficient evidence.
