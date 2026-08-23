# Two Paper-Oriented Cuts for Canonical Checkerboard Sites

## Contract references and ownership

- Canonical lattice, site order, and supports:
  `lattice_contract/lattices/checkerboard/lattice.md`
- Candidate geometric actions:
  `lattice_contract/lattices/checkerboard/symmetries.md`

The contract owns the primitive vectors, basis positions, A/B site labels,
support classes, and generic symmetry maps. Here numerical coordinates
`(x,y)` are the contract cell coordinates `(i,j)`. The paper names `w1` and
`w2` refer respectively to the first and second contract primitive directions;
they do not define a competing lattice geometry. This adapter owns the cut
placement, oriented homology frames, explicit site lists, and odd-width side
choice.

## Adapter ID and applicability

`checkerboard_torus_two_half_cuts_v1` applies to a periodic two-sublattice
checkerboard layout with canonical `site(x,y,s)` indexing, `Lx` even, and
`Ly >= 3`. Coordinate `x` follows the paper vector `w1`; coordinate `y`
follows `w2`.

## Cut formulas

The source figure for the `Lx = 4`, `Ly = 5` torus places cut-I parallel to
`w1`, between the second and third `w2` columns, and cut-II parallel to `w2`,
between the second and third `w1` rows. Choose the smaller side of the odd
cut-I split as subsystem A; choosing its complement is physically equivalent
for a pure-state entropy but must be reported as a convention transformation.

```text
cut_I  = all site(x,y,s) with 0 <= y < floor(Ly/2)
cut_II = all site(x,y,s) with 0 <= x < Lx/2
```

The oriented homology frames in the `(T1,T2)` basis are:

```text
cut_I:  winding (1, 0), dual (0, 1)
cut_II: winding (0, 1), dual (-1, 0)
bra: cut_II
ket: cut_I
paper overlap: <Xi^II | Xi^I>
```

For `Lx = 4`, `Ly = 5`, the canonical site lists are:

```text
cut_I = [0, 1, 2, 3, 4, 5, 6, 7,
         8, 9, 10, 11, 12, 13, 14, 15]

cut_II = [0, 1, 2, 3,
          8, 9, 10, 11,
          16, 17, 18, 19,
          24, 25, 26, 27,
          32, 33, 34, 35]
```

Cut-I has 16 A sites and 24 complement sites; cut-II has 20 sites on each
side. Both include both sublattices and have two torus entanglement
boundaries. Translating a boundary or swapping A/B is an explicit geometry
equivalence, never an optimizer choice.

## Validation

Verify encode/decode round trip, sorted uniqueness, exact cardinality,
complete/disjoint complement, both-sublattice inclusion, winding and dual
orientation, and the `2|3` odd-width rule. The reference is Fig. 4 of the
supplement to arXiv:1305.2255v1; the complement convention above resolves only
the figure's physically harmless side-label ambiguity.
