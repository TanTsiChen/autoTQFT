# Checkerboard-Torus Geometry Adapters

Canonical geometry and candidate actions are owned by
`lattice_contract/lattices/checkerboard/lattice.md` and
`lattice_contract/lattices/checkerboard/symmetries.md`. Adapters in this
directory own only finite cuts, homology frames, paper-coordinate aliases,
explicit site lists, and numerical validation.

| Adapter ID | Purpose | Contract |
| --- | --- | --- |
| `checkerboard_torus_two_half_cuts_v1` | Reproduce the two noncontractible cuts used for the `4x5` checkerboard reference, including its odd-width `2|3` split | `lattice_numerics/library/common/geometries/checkerboard_torus/two_half_torus_cuts.md` |

The adapter applies by canonical checkerboard coordinates and torus layout,
not by a concrete model identifier.
