import IzumiCategorical

/-!
# The abelian-pointed reduction in the budget setting

In the setting of `budget_core_N_ge_five` (`κ = N k`, `k ≥ 3`), the spherical dimension
`d = dim X` is **always** irrational (`dimS_not_rational_of_kappa_eq`): it is a root of
`x² = N + N k x`, and `(Nk)² + 4N` lies strictly between `(Nk)²` and `(Nk + 2)²` and is not
`(Nk + 1)²` by parity. Hence the spherical Izumi theorem (`pointed_comm_of_irrational`) applies:

* `budget_pointed_comm`: under the hypotheses of `budget_core_N_ge_five`, if the integral part `K`
  is pointed (`N_{XX}^c = 1` for `c ≠ X`), then `K` is an **abelian** group;
* `budget_pointed_gram`: the centre data then satisfy `U^T U = N I + J` (route eq. (2)), with the
  irrationality hypothesis discharged.
-/

namespace AutoTQFT

open Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι} {X : ι}

/-- **`d` is irrational whenever `κ = N k` with `N, k ≥ 1`** (no FP-dimension input needed). -/
theorem SphericalRealization.dimS_not_rational_of_kappa_eq (E : SphericalRealization R)
    (h : R.IsRankOneExtension X) (k : ℕ) (hκ : R.rankOneKappa X = R.rankOneN X * k)
    (hN : 1 ≤ R.rankOneN X) (hk : 1 ≤ k) :
    E.dimS X ∉ Set.range (algebraMap ℚ ℂ) := by
  rintro ⟨q, hq⟩
  rw [eq_ratCast] at hq
  have hd := E.dimS_X_quadratic h
  rw [← hq] at hd
  have hq2 : q ^ 2 = (R.rankOneN X : ℚ) + (R.rankOneKappa X : ℚ) * q := by
    have h1 : ((q ^ 2 : ℚ) : ℂ) = ((R.rankOneN X + R.rankOneKappa X * q : ℚ) : ℂ) := by
      push_cast
      exact hd
    exact_mod_cast h1
  set κ := R.rankOneKappa X with hκdef
  set N := R.rankOneN X with hNdef
  have hsq : IsSquare (((κ ^ 2 + 4 * N : ℕ) : ℚ)) :=
    ⟨2 * q - κ, by push_cast; linear_combination (-4 : ℚ) * hq2⟩
  obtain ⟨s, hs⟩ := Rat.isSquare_natCast_iff.mp hsq
  have hκN : N ≤ κ := by rw [hκ]; exact Nat.le_mul_of_pos_right N hk
  have h1 : κ < s := by
    by_contra hc
    push Not at hc
    have : s * s ≤ κ * κ := Nat.mul_le_mul hc hc
    nlinarith
  have h2 : s < κ + 2 := by
    by_contra hc
    push Not at hc
    have : (κ + 2) * (κ + 2) ≤ s * s := Nat.mul_le_mul hc hc
    nlinarith
  have h3 : s = κ + 1 := by omega
  rw [h3] at hs
  have : 2 * κ + 1 = 4 * N := by nlinarith
  omega

/-- **Task 1: the abelian-pointed reduction.** Under the hypotheses of `budget_core_N_ge_five`,
a pointed integral part `K` (`N_{XX}^c = 1` for `c ≠ X`) is an abelian group. -/
theorem budget_pointed_comm (E : SphericalRealization R) (h : R.IsRankOneExtension X)
    (D : CentreDataEven E X) (hk : 3 ≤ D.k) (hN : 5 ≤ R.rankOneN X)
    (hpt : ∀ c, c ≠ X → R.N X X c = 1) (a b m : ι) (ha : a ≠ X) (hb : b ≠ X) :
    R.N a b m = R.N b a m :=
  E.pointed_comm_of_irrational h hpt
    (E.dimS_not_rational_of_kappa_eq h D.k D.hk (by omega) (by omega)) a b m ha hb

/-- Route eq. (2) in the budget setting, pointed `K`: `∑_Z [F Z : c][F Z : e] = N δ_{ce} + 1`. -/
theorem budget_pointed_gram (E : SphericalRealization R) (h : R.IsRankOneExtension X)
    (D : CentreDataEven E X) (hD : D.IsGram) (hk : 3 ≤ D.k) (hN : 5 ≤ R.rankOneN X)
    (hpt : ∀ c, c ≠ X → R.N X X c = 1) {c e : ι} (hc : c ≠ X) (he : e ≠ X) :
    ∑ z, D.mult z c * D.mult z e = (if c = e then R.rankOneN X else 0) + 1 :=
  D.gram_pointed hD h hpt
    (E.dimS_not_rational_of_kappa_eq h D.k D.hk (by omega) (by omega)) hc he

end AutoTQFT
