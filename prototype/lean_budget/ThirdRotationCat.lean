import ThirdRotationAlgebra
import UnitIndicatorGalois
import InductionGram

/-!
# The third-rotation exclusion for spherical realizations
-/

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory Module

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι} {X : ι}

namespace SphericalRealization

variable (E : SphericalRealization R)

/-- `dim Hom(𝟙, X^{⊗3}) = κ` for a rank-one extension. -/
theorem finrank_unit_tpow_three (h : R.IsRankOneExtension X) :
    finrank ℂ (𝟙_ E.C ⟶ tpow (E.S X) 3) = R.rankOneKappa X := by
  obtain ⟨u⟩ := E.unit_iso
  have e1 : finrank ℂ (𝟙_ E.C ⟶ tpow (E.S X) 3) =
      finrank ℂ (E.S R.unit ⟶ E.S X ⊗ (E.S X ⊗ (E.S X ⊗ 𝟙_ E.C))) :=
    (Linear.homCongr ℂ u (Iso.refl _)).finrank_eq.symm
  have e2 : ∀ j, finrank ℂ (E.S j ⟶ E.S X ⊗ 𝟙_ E.C) = if j = X then 1 else 0 := by
    intro j
    rw [(Linear.homCongr ℂ (Iso.refl (E.S j)) (ρ_ (E.S X))).finrank_eq, E.finrank_S_S]
  rw [e1, E.finrank_S_tensor, Finset.sum_comm]
  simp only [E.finrank_S_tensor (E.S X) (E.S X ⊗ 𝟙_ E.C), E.finrank_S_S, e2]
  simp only [R.pairing, mul_ite, ite_mul, mul_one, one_mul, mul_zero, zero_mul,
    Finset.sum_ite_eq', Finset.mem_univ, ite_true]
  rw [Finset.sum_comm]
  simp [h.self_dual, FusionRingData.rankOneKappa]

/-- `ν₃(X) = k` when `N ≡ 2 (mod 3)` and `3 ∣ k` (from the unit-indicator lemma at `p = 3`). -/
theorem fsInd_three_X_of_two (h : R.IsRankOneExtension X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (k : ℕ)
    (hk : R.rankOneKappa X = R.rankOneN X * k) (hN : R.rankOneN X % 3 = 2) (h3k : 3 ∣ k) :
    E.fsInd 3 X = k := by
  have : Fact (Nat.Prime 3) := ⟨Nat.prime_three⟩
  obtain ⟨t, rfl⟩ := h3k
  obtain ⟨q, hq⟩ : ∃ q, R.rankOneN X = 3 * q + 2 := ⟨R.rankOneN X / 3, by omega⟩
  have hpN : ¬ 3 ∣ R.rankOneN X * (R.rankOneKappa X ^ 2 + 4 * R.rankOneN X) := by
    rw [hk, hq]
    intro hd
    rcases (Nat.Prime.dvd_mul Nat.prime_three).mp hd with h1 | h1
    · omega
    · have h2 : 3 ∣ ((3 * q + 2) * (3 * t)) ^ 2 := ⟨3 * ((3 * q + 2) * t) ^ 2, by ring⟩
      have := (Nat.dvd_add_right h2).mp h1
      omega
  have hdiv : ((3 : ℕ) : ℤ) ∣
      ((R.rankOneKappa X ^ 2 + 4 * R.rankOneN X : ℕ) : ℤ) ^ ((3 - 1) / 2) + 1 := by
    refine ⟨3 * ((3 * q + 2 : ℕ) : ℤ) ^ 2 * (t : ℤ) ^ 2 + 4 * q + 3, ?_⟩
    rw [hk, hq]
    push_cast
    ring
  exact (E.fsInd_prime_X h hirr (3 * t) hk 3 (by norm_num) hpN).2 hdiv

/-- **The third-rotation exclusion in the trivial-character branch.** Let `E` be a spherical
realization of a rank-one extension with irrational `d`, `κ = N k`, `N ≡ 2 (mod 3)`, `3 ∣ k`,
`k > 0`. Then there is no trivial-character third-rotation datum (`ThirdRot.Data`) on
`Hom(𝟙, X^{⊗3})` over a group of order `N` whose rotation is the indicator endomorphism
`E^{(3)}_X`. -/
theorem no_thirdRot_data_of_two (h : R.IsRankOneExtension X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (k : ℕ) (hk0 : 0 < k)
    (hk : R.rankOneKappa X = R.rankOneN X * k) (hN : R.rankOneN X % 3 = 2) (h3k : 3 ∣ k)
    {G : Type*} [AddCommGroup G] [Fintype G] [DecidableEq G] (hG : Fintype.card G = R.rankOneN X)
    (D : ThirdRot.Data (𝟙_ E.C ⟶ tpow (E.S X) 3) G) (hw : D.w = E.fsEndLinear (E.S X) 2) :
    False := by
  have hfin := E.finrank_unit_tpow_three h
  have hpos : 0 < finrank ℂ (𝟙_ E.C ⟶ tpow (E.S X) 3) := by
    rw [hfin, hk]; exact Nat.mul_pos (by omega) hk0
  have : Nontrivial (𝟙_ E.C ⟶ tpow (E.S X) 3) := Module.nontrivial_of_finrank_pos hpos
  have hν := E.fsInd_three_X_of_two h hirr k hk hN h3k
  have htr : LinearMap.trace ℂ _ D.w = k := by rw [hw]; exact hν
  refine D.trace_w_ne_of_two (by rw [hG]; exact hN) ?_
  rw [htr, hG, hfin, hk]
  push_cast
  ring

end SphericalRealization

end AutoTQFT
