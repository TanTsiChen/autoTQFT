# Geometry Adapter Index

| Adapter ID | Canonical geometry | Applicability | Produced role | Adapter specification |
| --- | --- | --- | --- | --- |
| `square_torus_edges_three_cuts_v1` | `lattice_contract/lattices/square/lattice.md`; `lattice_contract/lattices/square/symmetries.md` | Even square torus; local degrees of freedom on horizontal/vertical edges labelled `h[x,y]`, `v[x,y]` | Three oriented `cut-spec-v1` artifacts | `lattice_numerics/library/common/geometries/square_torus_edges/three_cuts.md` |
| `honeycomb_torus_two_half_cuts_v1` | `lattice_contract/lattices/honeycomb/lattice.md`; `lattice_contract/lattices/honeycomb/symmetries.md` | Even extent along each requested primitive direction; A/B sites use canonical honeycomb indexing | Two half-torus `cut-spec-v1` artifacts | `lattice_numerics/library/common/geometries/honeycomb_torus/two_half_torus_cuts.md` |
| `honeycomb_square_4x4_rotation_q_v1` | `lattice_contract/lattices/honeycomb/lattice.md`; `lattice_contract/lattices/honeycomb/symmetries.md` | Exactly `Lx = Ly = 4` with validated canonical arrow and coefficient invariance | `mapping-class-operator-v1` diagnostic | `lattice_numerics/library/common/geometries/honeycomb_torus/square_4x4_rotation_q.md` |
| `two_oriented_noncontractible_cuts_v1` | Applicability-matched lattice and symmetry contracts cited by its concrete adapter | Torus model with one applicability-matched concrete two-cut geometry adapter | Two oriented `cut-spec-v1` artifacts | `lattice_numerics/library/common/geometries/two_oriented_noncontractible_cuts.md` |
| `checkerboard_torus_two_half_cuts_v1` | `lattice_contract/lattices/checkerboard/lattice.md`; `lattice_contract/lattices/checkerboard/symmetries.md` | Canonical two-sublattice checkerboard torus; even `Lx` and `Ly >= 3` with the reviewed odd-width rule | Two paper-oriented `cut-spec-v1` artifacts | `lattice_numerics/library/common/geometries/checkerboard_torus/INDEX.md` |
| `fractional_torus_half_cut_v1` | Explicit reviewed fractional torus embedding | Explicit reviewed fractional torus embedding | One oriented `cut-spec-v1` artifact | `lattice_numerics/library/common/geometries/fractional_torus/half_cut.md` |

Applicability depends on geometry, labels, boundaries, and local layout, not on
a concrete model ID alone. A cut adapter emits actual sorted site lists and
orientation data; a cut name is not sufficient evidence.

The cited `lattice_contract` files own primitive vectors, basis positions,
canonical site or edge labels, generic support classes, and candidate lattice
symmetry actions. Adapters in this directory own only numerical
specializations such as finite site lists, cuts, oriented homology frames,
mapping-class actions, and backend label mappings.
