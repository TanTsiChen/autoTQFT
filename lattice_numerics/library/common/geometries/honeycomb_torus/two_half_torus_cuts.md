# Two Half-Torus Cuts for Canonical Honeycomb Sites

## Contract references and ownership

- Canonical lattice, site order, and supports:
  `lattice_contract/lattices/honeycomb/lattice.md`
- Candidate geometric actions:
  `lattice_contract/lattices/honeycomb/symmetries.md`

The contract owns the primitive vectors, basis positions, canonical A/B site
labels, support classes, and generic symmetry maps. This adapter owns only the
finite site partitions, oriented homology frames, explicit site lists, and
their numerical validation.

## Adapter ID and applicability

`honeycomb_torus_two_half_cuts_v1` applies to a periodic two-sublattice
honeycomb layout with canonical `site(x,y,s)` indexing. `cut_I` requires even
`Lx`; `cut_II` requires even `Ly`. Both are spatial site partitions containing
both sublattices.

## Cut formulas

```text
cut_I  = all site(x,y,s) with 0 <= x < Lx/2
cut_II = all site(x,y,s) with 0 <= y < Ly/2
```

The oriented homology frames in the `(T1,T2)` basis are:

```text
cut_I:  winding (0, 1), dual (-1, 0)
cut_II: winding (1, 0), dual (0, 1)
```

With bra `cut_II`, ket `cut_I`, and an active transformation convention, the
relationship is the modular word `T^0 S^-1 T^0`, with homology matrix
`[[0, 1], [-1, 0]]`.

For `Lx = Ly = 4`, the canonical site lists are:

```text
cut_I  = [0, 1, 2, 3, 8, 9, 10, 11,
          16, 17, 18, 19, 24, 25, 26, 27]
cut_II = [0, 1, 2, 3, 4, 5, 6, 7,
          8, 9, 10, 11, 12, 13, 14, 15]
```

Each contains 16 sites and two torus entanglement boundaries.

## Validation

Emit one `cut-spec-v1` per requested cut. Verify encode/decode round trip,
sorted uniqueness, complete/disjoint complement, inclusion of both
sublattices, expected cardinality, and the homology relationship from the
actual sites. This adapter defines neither a fixed-particle representation nor
an entropy algorithm.
