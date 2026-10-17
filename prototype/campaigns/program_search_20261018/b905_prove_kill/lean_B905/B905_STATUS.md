# B905 status

All six `sorry`s in `B905.lean` are filled. No existing statement or definition was changed.
The only edits are the six proof bodies and new helper declarations.

`#print axioms` gives `[propext, Classical.choice, Quot.sound]` for every target theorem.
Nothing in the dependency chain uses `sorry`, `admit`, `axiom`, `opaque`, `implemented_by` or
`native_decide`. The only kernel computation is plain `decide`, on 32-case facts about RM(1,4).

| Theorem | Status | Proof idea |
|---|---|---|
| `c8_count` | proved | Mathlib's `FDRep.average_char_eq_finrank_invariants`. The character sum is `248 − 8(|G|−1) = 256 − 8|G|`, and it equals `|G| · dim V^G ≥ 0`. |
| `cubic_detect` | proved | Evaluate at indicator vectors of `{i}`, `{i,j}` and `{i,j,k}`. |
| `triplyEven_16` | proved | Corollary of Liu's bound: `16k ≤ 80`. |
| `triplyEven_16_sharp` | proved | `RM(1,4)` is the span of the all-ones word and the 4 coordinate functions. All 32 weights are checked with `decide`, and its dimension is 5 by linear independence. |
| `triplyEven_32` | proved | Corollary of Liu's bound: `16k ≤ 160`. |
| `triplyEven_liu` (Part II) | **proved (true for every `n`)** | See below. |

## Part II: Liu's bound is true

`triplyEven_liu` is proved in full generality, so no counterexample exists. The proof goes
through a stronger statement that can be proved by induction (`master_bound`):

> Let `y` be a binary word and let `P` be a doubly-even code supported in `supp y`. Let `I ≤ P`
> be a subcode with `4 ∣ wt(g ∧ p)` for all `g ∈ I` and `p ∈ P`. Then
> `8 (dim P + dim I) ≤ 5 |y|`.

For a triply-even code `C` of length `n`, take `y = 1` and `P = I = C`. Here
`wt(c ∧ c') ≡ 0 (mod 4)` because `wt(c+c') = wt c + wt c' − 2 wt(c ∧ c')`. This gives
`16 dim C ≤ 5n`.

The proof is by strong induction on `|y|`.

* **Split.** Suppose some `g ∈ I` has `g ≠ 0, y`. Split the support into `supp g` and
  `supp(y+g)`.
  * Off `supp g`, use `P' = (y+g)·P` and `I' = {h ∈ I : g∧h = 0}`.
  * On `supp g`, let `E = g·I` and `K = {p ∈ P : supp p ⊆ supp g}`, and use the pair
    `(E + K, E ∩ K)`.

  Rank–nullity gives
  `dim P + dim I = (dim(E+K) + dim(E∩K)) + (dim P' + dim I')`.
  Both pairs satisfy the hypotheses again. The only non-obvious check is that
  `wt(h∧h'∧k)` is even for `h, h' ∈ I` and `k ∈ P`, and this follows from the
  4-orthogonality of `h` against `h'`, `k` and `h'+k`. Both supports are strictly smaller.
* **Base case.** Otherwise `I ⊆ {0, y}`. Since `dim P ≤ |y|/2` (`P` is self-orthogonal),
  the bound holds unless `|y| = 4`. In that case `P ⊆ {0, y}` as well.

`selfOrth_bound` proves the fact used here: a self-orthogonal code supported on `m`
coordinates has dimension at most `m/2`. It uses Mathlib's
`LinearMap.BilinForm.finrank_add_finrank_orthogonal`.

The bound is attained by direct sums of copies of `RM(1,4)`, so it cannot be improved in
general.

## Formalization remarks

* No statement is mis-formalized, so no corrected theorems were added.
* `c8_count` does not need `G` to be abelian or elementary abelian.
* The bound is also stated as the stand-alone theorem `liu_bound` for any `n`. It is placed
  before the length-16 and length-32 theorems so that they can use it.

## Toolchain note

`lean-toolchain` names `leanprover/lean4:v4.35.0-rc3`, but that toolchain is not installed in
this environment and could not be downloaded. The checked-in `lake-manifest.json` pins Mathlib
commit `8f9d9cf` (tag `v4.28.0`), which is built for Lean `v4.28.0`.
Everything was therefore checked with that Mathlib and toolchain:

```
lake +leanprover/lean4:v4.28.0 build B905
```

The build succeeds with no errors or warnings.

The proofs mostly use `rw`, `omega`, `ring`, `decide` on `ZMod 2` facts, and `simp only` with
explicit lemma lists. A few unrestricted tactics remain: `push_cast`, `positivity`, `linarith`
and `exact_mod_cast` in `c8_count`, and `norm_num` in a few side goals.

## What remains

Nothing in `B905.lean` remains open.
