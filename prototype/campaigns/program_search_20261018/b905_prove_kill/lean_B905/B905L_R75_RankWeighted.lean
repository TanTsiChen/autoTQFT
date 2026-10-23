import B905L_R74_Mixed


/-!
# Round 75: the rank-weighted odd bound at deficiency `δ = 2`

**Build status: NOT COMPILED.** No Lean toolchain or Mathlib build was available for this project
in the Round 75 environment, so nothing in this file has been type-checked. The file is not added
to the `lakefile.toml` roots, so it cannot break the existing build. To check it, add
`"B905L_R75_RankWeighted"` to the roots and run
`lake build B905L_R75_RankWeighted` (as in R68–R74, with Lean v4.28.0 against the project's Mathlib).

Contents:
* `RankWeightedOddBoundTwo`: the exact Round 75 target, stated as a `Prop`. It is the hypothesis
  `hodd` of `R74.L_of_mixed_split`, specialised to `c / 2 - k = 2`.
* `L_of_rankWeightedOddBoundTwo`: the target implies Statement L (`8 r ≤ 5 c`) for every type-zero
  action with deficiency `2` that has a mixed split. This is a one-line use of `R74.L_of_mixed_split`.

The target itself is **not** proved; see `B905L_R75_REPORT.md`. In particular, for a mixed split
with no even labels the target is exactly the Statement L bound `e ≤ c/8 + 2`. So proving the target
would settle Statement L at `δ = 2` for every action that has an all-odd mixed split.
-/

open Matrix

namespace B905.LatticeL
namespace R75

open R74

/-- **The Round 75 target.** The rank-weighted odd bound at deficiency `δ = c/2 − k = 2`: for every
type-zero action with `|K| = 2^k`, `c/2 − k = 2`, and every mixed split `(W, lab, q)`, the odd
characters take at most `2^(2 + n_O/8)` values, where `n_O = oddRank` is the total rank of the odd
blocks. -/
def RankWeightedOddBoundTwo : Prop :=
  ∀ (c r : ℕ), 8 ∣ c → ∀ (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
    (∀ a, a ≠ 0 → TypeZero F a) → ∀ (k : ℕ), Nat.card {a // L.S a = 1} = 2 ^ k →
    c / 2 - k = 2 →
    ∀ (W : Matrix (Fin c) (Fin c) ℤ) (lab : Fin c → (Fin r → ZMod 2))
      (q : (Fin r → ZMod 2) → ℕ), IsMixedSplit Γ.G L.S W lab q →
    Nat.card (Set.range (fun (a : Fin r → ZMod 2) (l : oddLabels Γ.G W lab q) =>
        (l : Fin r → ZMod 2) ⬝ᵥ a)) ≤ 2 ^ (2 + oddRank Γ.G W lab q / 8)

/-- The Round 75 target implies Statement L at deficiency `2` for every action with a mixed
split. -/
theorem L_of_rankWeightedOddBoundTwo (H : RankWeightedOddBoundTwo) {c r : ℕ} (h8 : 8 ∣ c)
    (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) {k : ℕ} (hk : Nat.card {a // L.S a = 1} = 2 ^ k)
    (hδ : c / 2 - k = 2) (W : Matrix (Fin c) (Fin c) ℤ) (lab : Fin c → (Fin r → ZMod 2))
    (q : (Fin r → ZMod 2) → ℕ) (D : IsMixedSplit Γ.G L.S W lab q) :
    8 * r ≤ 5 * c := by
  apply L_of_mixed_split h8 Γ L F hT hk W lab q D
  rw [hδ]
  exact H c r h8 Γ L F hT k hk hδ W lab q D

end R75
end B905.LatticeL
