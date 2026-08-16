# Honeycomb `4x4` Microscopic Rotation `Q`

## Adapter ID and strict applicability

`honeycomb_square_4x4_rotation_q_v1` applies only when:

- `Lx = Ly = 4`;
- sites use the canonical honeycomb `site(x,y,s)` labels;
- both directions are periodic;
- the NNN arrow convention and all resolved hopping, interaction, and on-site
  coefficients are invariant under the action below; and
- the numerical ground space and state mapping are already validated.

It is not a general honeycomb symmetry and is unavailable on rectangular
`2xL` systems unless a separate reviewed adapter is supplied.

## Canonical action

With `delta(s,B) = 1` on sublattice B and zero on A,

```text
Q: (x,y,s) -> (x + y + delta(s,B), 1 - x, 1 - s)
```

with coordinates reduced modulo four. The permutation has exact order six,
maps `cut_I` to `cut_II`, and acts on homology as

```text
[[1, 1], [-1, 0]]
```

after the fixed translation compensation encoded by the site formula.

## Required validation

Verify site-permutation bijection, `Q^6 = identity`, exact mapping of the two
cut site sets, resolved Hamiltonian coefficient-map invariance, fixed-particle
or method-state row permutation, projected ground-space matrix, low-energy
subspace leakage, and MES monomial alignment. Emit
`mapping-class-operator-v1`; do not infer a topological matrix in this adapter.

## Interpretation boundary

The reviewed finite-size evidence may leave two conjugate vacuum/chirality
candidates. In that case downstream Modular-T remains `AMBIGUOUS`, the common
phase remains `UNIDENTIFIED`, and both candidates are retained. Proximity to a
candidate topology or paper value cannot select one branch.
