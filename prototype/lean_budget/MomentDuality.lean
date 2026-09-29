import MomentBound

/-!
# Rational moment duality for even centre data

The completed-square weights are defined explicitly over `ℚ`, and their moments
are lifted to the cyclotomic intermediate field `ℚ(ζ)`. Rational linear
functionals whose combined value is at most one on every `M`-th root of unity
give a weak-duality bound by the remaining total mass.

The first moment is the value from `MomentBound`. The second moment has an
integer branch `ν = ±1` and an integral aggregate `t` with `|t| ≤ N`; the bound
uses the second-indicator values `0, ±1` and `d_c ≤ d_c²` for the absorption
coefficients. All conclusions remain conditional on the supplied centre data.
-/

namespace AutoTQFT

open Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    {E : SphericalRealization R} {X : ι}

namespace CentreDataEven

variable (D : CentreDataEven E X)

attribute [local instance] Classical.propDecidable

/-- The rational quarter square of the integer `2 b_Z - k a_Z`. -/
noncomputable def wq (z : D.Z) : ℚ :=
  (((2 * (D.mult z X : ℤ) -
    (D.k : ℤ) * ∑ c ∈ univ.erase X, (R.N X X c : ℤ) * D.mult z c : ℤ) : ℚ) ^ 2) / 4

/-- Each rational completed-square weight is nonnegative. -/
theorem wq_nonneg (z : D.Z) : 0 ≤ D.wq z := by
  unfold wq
  positivity

/-- The rational weight recovers the complex weight from `EvenBridge`. -/
theorem coe_wq (z : D.Z) : (D.wq z : ℂ) = D.w z := by
  simp only [wq, w, a, b]
  push_cast
  ring

/-- Every power of a twist belongs to the chosen cyclotomic field. -/
theorem mem_θ_pow (z : D.Z) (m : ℕ) :
    D.θ z ^ m ∈ IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ) :=
  (IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)).pow_mem (D.mem_θ z) m

/-- The remaining moment, formed using rational scalar multiplication in `ℚ(ζ)`. -/
noncomputable def P (m : ℕ) : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ) :=
  ∑ z ∈ (univ.erase D.z₁).erase D.zV,
    D.wq z • (⟨D.θ z ^ m, D.mem_θ_pow z m⟩ :
      IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ))

/-- The scalar-sum form of the moment, suitable for applying `ℚ`-linear maps. -/
theorem P_eq_sum (m : ℕ) :
    D.P m = ∑ z ∈ (univ.erase D.z₁).erase D.zV,
      D.wq z • (⟨D.θ z ^ m, D.mem_θ_pow z m⟩ :
        IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)) := rfl

/-- Coercing the field-valued moment gives the original complex moment sum. -/
theorem coe_P (m : ℕ) :
    (D.P m : ℂ) = ∑ z ∈ (univ.erase D.z₁).erase D.zV, D.w z * D.θ z ^ m := by
  simp only [P, AddSubmonoidClass.coe_finsetSum]
  apply sum_congr rfl
  intro z _
  change D.wq z • (D.θ z ^ m) = _
  rw [Algebra.smul_def]
  change (D.wq z : ℂ) * D.θ z ^ m = _
  rw [D.coe_wq]

/-- Weak duality: a feasible pair of rational linear functionals is bounded by
the remaining total mass `W = 2 N + (N² - 1) k² / 2`. -/
theorem weak_duality (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ))
    (Λ₁ Λ₂ : (IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)) →ₗ[ℚ] ℚ)
    (hΛ : ∀ ξ : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ),
      ξ ^ D.M = 1 → Λ₁ ξ + Λ₂ (ξ ^ 2) ≤ 1) :
    Λ₁ (D.P 1) + Λ₂ (D.P 2) ≤
      2 * (R.rankOneN X : ℚ) + ((R.rankOneN X : ℚ) ^ 2 - 1) * (D.k : ℚ) ^ 2 / 2 := by
  let F : IntermediateField ℚ ℂ := IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)
  let θ : D.Z → F := fun z => ⟨D.θ z, D.mem_θ z⟩
  have hpow (z : D.Z) (m : ℕ) :
      (⟨D.θ z ^ m, D.mem_θ_pow z m⟩ : F) = θ z ^ m := rfl
  have hmap (Λ : F →ₗ[ℚ] ℚ) (m : ℕ) :
      Λ (D.P m) = ∑ z ∈ (univ.erase D.z₁).erase D.zV,
        D.wq z * Λ (θ z ^ m) := by
    simp only [D.P_eq_sum, map_sum, map_smul, hpow, smul_eq_mul]
  have hmass : (∑ z ∈ (univ.erase D.z₁).erase D.zV, D.wq z) =
      2 * (R.rankOneN X : ℚ) + ((R.rankOneN X : ℚ) ^ 2 - 1) * (D.k : ℚ) ^ 2 / 2 := by
    apply (Rat.cast_injective (α := ℂ))
    push_cast
    simpa only [D.coe_wq] using D.mass h hN hirr
  calc
    Λ₁ (D.P 1) + Λ₂ (D.P 2) =
        ∑ z ∈ (univ.erase D.z₁).erase D.zV,
          D.wq z * (Λ₁ (θ z) + Λ₂ (θ z ^ 2)) := by
      rw [hmap, hmap, ← sum_add_distrib]
      simp only [pow_one, mul_add]
    _ ≤ ∑ z ∈ (univ.erase D.z₁).erase D.zV, D.wq z := by
      apply sum_le_sum
      intro z _
      have hroot : θ z ^ D.M = 1 := Subtype.ext (D.hθ z)
      simpa only [mul_one] using
        mul_le_mul_of_nonneg_left (hΛ (θ z) hroot) (D.wq_nonneg z)
    _ = _ := hmass

/-- The explicit first moment, transported to the cyclotomic moment. -/
theorem coe_P_one (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) :
    (D.P 1 : ℂ) =
      -((D.k : ℂ) / 2) * (2 * E.dimS X - (R.rankOneKappa X : ℂ) + D.k) := by
  rw [D.coe_P]
  exact D.first_moment h hN hirr

/-- The second moment has a sign branch and an integer integral-part aggregate
whose absolute value is at most `N`. -/
theorem exists_branch (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) :
    ∃ ν : ℤ, (ν = 1 ∨ ν = -1) ∧ ∃ t : ℤ, |t| ≤ (R.rankOneN X : ℤ) ∧
      (D.P 2 : ℂ) = (2 * E.dimS X - (R.rankOneKappa X : ℂ)) *
        ((ν : ℂ) - (D.k : ℂ) * (t : ℂ) / 2) - (D.k : ℂ) ^ 2 / 2 := by
  have hsign (c : ι) : ∃ s : ℤ, |s| ≤ 1 ∧ (s : ℂ) = D.ν 2 c := by
    by_cases hc : R.dual c = c
    · rcases D.ν2_selfdual c hc with hpos | hneg
      · exact ⟨1, by norm_num, by simpa using hpos.symm⟩
      · exact ⟨-1, by norm_num, by simpa using hneg.symm⟩
    · exact ⟨0, by norm_num, by simpa using (D.ν2_not_selfdual c hc).symm⟩
  choose s hs_bound hs_cast using hsign
  let t : ℤ := ∑ c ∈ univ.erase X, (R.N X X c : ℤ) * s c
  have ht_cast : (t : ℂ) = D.t 2 := by
    simp only [t, CentreDataEven.t, Int.cast_sum, Int.cast_mul, Int.cast_natCast, hs_cast]
  have ht_bound : |t| ≤ (R.rankOneN X : ℤ) := by
    calc
      |t| ≤ ∑ c ∈ univ.erase X, |(R.N X X c : ℤ) * s c| :=
        Finset.abs_sum_le_sum_abs _ _
      _ ≤ ∑ c ∈ univ.erase X, (R.N X X c : ℤ) := by
        apply sum_le_sum
        intro c _
        rw [abs_mul, abs_of_nonneg (Int.natCast_nonneg _)]
        simpa only [mul_one] using
          mul_le_mul_of_nonneg_left (hs_bound c) (Int.natCast_nonneg (R.N X X c))
      _ ≤ ∑ c ∈ univ.erase X, (R.N X X c : ℤ) ^ 2 := by
        apply sum_le_sum
        intro c hc
        have hcoeff : 1 ≤ (R.N X X c : ℤ) := by
          exact_mod_cast h.one_le_coeff c (Finset.ne_of_mem_erase hc)
        nlinarith
      _ = (R.rankOneN X : ℤ) := by
        simp only [FusionRingData.rankOneN, Nat.cast_sum, Nat.cast_pow]
  have hν : ∃ ν : ℤ, (ν = 1 ∨ ν = -1) ∧ (ν : ℂ) = D.ν 2 X := by
    rcases D.ν2_selfdual X h.self_dual with hpos | hneg
    · exact ⟨1, Or.inl rfl, by simpa using hpos.symm⟩
    · exact ⟨-1, Or.inr rfl, by simpa using hneg.symm⟩
  obtain ⟨ν, hν_sign, hν_cast⟩ := hν
  refine ⟨ν, hν_sign, t, ht_bound, ?_⟩
  rw [D.coe_P, D.moments_at h hN hirr, ht_cast, hν_cast]

end CentreDataEven

end AutoTQFT

#print axioms AutoTQFT.CentreDataEven.wq
#print axioms AutoTQFT.CentreDataEven.wq_nonneg
#print axioms AutoTQFT.CentreDataEven.coe_wq
#print axioms AutoTQFT.CentreDataEven.mem_θ_pow
#print axioms AutoTQFT.CentreDataEven.P
#print axioms AutoTQFT.CentreDataEven.P_eq_sum
#print axioms AutoTQFT.CentreDataEven.coe_P
#print axioms AutoTQFT.CentreDataEven.weak_duality
#print axioms AutoTQFT.CentreDataEven.coe_P_one
#print axioms AutoTQFT.CentreDataEven.exists_branch
