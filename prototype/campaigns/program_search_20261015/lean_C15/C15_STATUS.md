# C15 status

## Summary

* **Part I: proved.** `CondData.unit_column`, `CondData.lifted_hom_bound` and `c15_trivial`.
* **Part II: decided negatively at ring level.** `not_c15_ring_level` is proved with an
  explicit witness. `c15_ring_level` is false, so it is deliberately left as `sorry`.
  A comment above it points to the refutation; the statement is unchanged.
* **New, correct general bound:** `CondData.module_length_bound` and
  `CondData.maxMult_le_module_length`, both proved:
  \[ M(C_A) \le M(C)\cdot \max_\nu \operatorname{len} U(m_\nu). \]

The proved theorems depend only on `propext`, `Classical.choice` and `Quot.sound`. The finite
checks use `decide +kernel`, which is plain kernel evaluation, not `native_decide`. No
existing statement or definition was changed. All additions are new declarations.

## Part I

* `unit_column`: apply `F_hom` with `j = 1`. The unit row of `Fm` is the indicator of
  `M.unit`, and `N_{1,k}^i = δ_{ki}`.
* `lifted_hom_bound`: since every relevant `Fm` entry is at least 1, `N_{μν}^ρ` is at most
  one term of
  \[ \sum_{\rho'}\Big(\sum_{\mu',\nu'} Fm_{i\mu'}Fm_{j\nu'}N_{\mu'\nu'}^{\rho'}\Big) Fm_{l\rho'}. \]
  Rewrite this with `F_mult` and then `F_hom` to get
  \[ \sum_k a_k \sum_w N_{ij}^w N_{lk}^w. \]
* `c15_trivial`: in this case `len = 1`.

## Part II: the witness (C15 needs categorical input)

**Parent ring `wC`** has rank 6, basis `1, X, z1, z2, z3, z4`, and every element is self-dual.
It is multiplicity-free, so `M(C) = 1`:

| product | result |
|---|---|
| `X·X` | `1 + X + z1 + z2 + z3 + z4` |
| `X·zi` | `X + Σ_{j≠i} zj` |
| `zi·zi` | `1 + Σ_{j≠i} zj` |
| `zi·zj` (i≠j) | `X + zi + zj` |

**Module ring `wM`** = `{1, ρ}` with `ρ·ρ = 1 + 3ρ`, so `M(C_A) = 3`.

**Data:**
* `A = 1 + X`. Its length is `L = 2`, and it is not a simple current because `X` has
  dimension `1 + δ` where `δ = (3+√13)/2`.
* `F(1) = 1`, `F(X) = 1 + ρ`, `F(zi) = ρ`.
* Equivalently `U(1) = 1 + X` and `U(ρ) = X + z1 + z2 + z3 + z4`.

All `BRing` axioms (unit, associativity, duality, both Frobenius rules) and all `CondData`
identities (`F_unit`, `F_mult`, `F_hom`, `F_module`, `F_dominant`) are checked in Lean. This
gives `L·M(C) = 2 < 3 = M(C_A)`.

**Is this a real condensation?** No, and it does not refute C15 itself. The ring
`ρ² = 1 + 3ρ` has no categorification: by Ostrik's classification of rank-2 fusion
categories, the only possibilities are `ρ² = 1` and `ρ² = 1 + ρ`. This fact is cited, not
formalized. So the witness shows that **C15 cannot follow from the listed fusion-ring
identities alone**. Any proof has to use genuine categorical input, for example
associators/pentagon, the étale/commutativity structure of `A`, modularity of `C`, or
categorifiability of `C_A`.

### How the witness was found (forced structure)

Start from a rank-2 target `{1, ρ}` with `ρ² = 1 + nρ`, a multiplicity-free `C`, and
`A = 1 + X`. The projection formula with `m = 1` forces:
* `F(X) = 1 + ρ` and `X² = 1 + X + Σ_{z∈S} z`, where `F(z) = ρ` for `z ∈ S`;
* `U(ρ) = X + Σ_S z`.

The projection formula with `m = ρ` then forces `|S| = n + 1`, together with the `X·z` and
`z·z` rules above. For `n = 3` the resulting rank-6 ring is associative and multiplicity-free.
The construction also explains the failure mode: `M(C_A)` can be as large as the length of
`U(m)` (here `len U(ρ) = 5`), which is unrelated to `L(A)`.

## The correct ring-level cap

`maxMult_le_module_length`: \( N_{\mu\nu}^{\rho} \le M(C)\cdot \operatorname{len} U(m_\nu) \).
It follows from `F_module` using lifts of `μ` and `ρ`. In the witness the bound is
`3 ≤ 1·5`. Together with `lifted_hom_bound`, this is the general control the identities give.

## What remains

* C15 itself, for actual étale algebras in modular categories, is still **open**. The
  ring-level refutation only shows which kind of argument cannot work.
* A natural next step is to add a categorifiability-type constraint to the data and retry:
  for example a Frobenius–Perron dimension compatibility, or the requirement that `C_A` be a
  genuine fusion category. Both are beyond fusion-ring identities.

## Build note

This environment only provides the Lean v4.28.0 toolchain with the Mathlib checkout recorded
in `lake-manifest.json`, so `lake build` was run with that toolchain. It completes
successfully; the only warning is the intended `sorry` in `c15_ring_level`. The proofs avoid
fragile `simp` calls: they use explicit `Finset.sum_eq_single`, `single_le_sum`,
`sum_comm` and `decide +kernel`. They were not compiled against v4.35.0-rc3 here.
