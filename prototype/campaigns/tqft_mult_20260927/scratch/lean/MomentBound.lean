import EvenBridge

/-!
# The first-moment triangle bound

The completed-square weights of `EvenBridge.lean` are nonnegative rationals (quarter
squares of integers) and the twists have modulus one, so every moment is bounded in
absolute value by the total mass. At index one the moment is explicit
(`t₁ = 1`, `ν₁(X) = 0`), which gives the necessary condition
`(k/2) |2d - κ + k| ≤ W = 2N + (N² - 1) k² / 2` for the existence of `CentreDataEven`.
This is the weakest certificate of §4.4 (the triangle inequality, no Galois averaging).
-/

open Finset

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    {E : SphericalRealization R} {X : ι}

namespace CentreDataEven

variable (D : CentreDataEven E X)

attribute [local instance] Classical.propDecidable

/-- Each weight is a quarter square of an integer: `w_Z = (2 b_Z - k a_Z)² / 4`. -/
theorem w_eq_int_sq (z : D.Z) : ∃ n : ℤ, D.w z = ((n : ℂ) ^ 2) / 4 := by
  refine ⟨2 * (D.mult z X : ℤ) -
    (D.k : ℤ) * (∑ c ∈ univ.erase X, (R.N X X c : ℤ) * D.mult z c), ?_⟩
  simp only [CentreDataEven.w, CentreDataEven.a, CentreDataEven.b]
  push_cast
  ring

/-- The weights are real and nonnegative: `w_Z = ‖w_Z‖`. -/
theorem w_eq_norm (z : D.Z) : D.w z = (‖D.w z‖ : ℂ) := by
  obtain ⟨n, hn⟩ := D.w_eq_int_sq z
  rw [hn]
  have : ((n : ℂ) ^ 2) / 4 = (((n : ℝ) ^ 2 / 4 : ℝ) : ℂ) := by push_cast; ring
  rw [this, Complex.norm_real, Real.norm_of_nonneg (by positivity)]

/-- Twists have modulus one. -/
theorem norm_θ (z : D.Z) : ‖D.θ z‖ = 1 := by
  have h1 : ‖D.θ z‖ ^ D.M = 1 := by rw [← norm_pow, D.hθ z, norm_one]
  exact (pow_eq_one_iff_of_nonneg (norm_nonneg _) (NeZero.ne D.M)).mp h1

/-- Every moment is bounded by the total mass (triangle inequality). -/
theorem norm_moment_le (s : Finset D.Z) (m : ℕ) :
    ‖∑ z ∈ s, D.w z * D.θ z ^ m‖ ≤ ∑ z ∈ s, ‖D.w z‖ := by
  calc ‖∑ z ∈ s, D.w z * D.θ z ^ m‖ ≤ ∑ z ∈ s, ‖D.w z * D.θ z ^ m‖ := norm_sum_le _ _
    _ = ∑ z ∈ s, ‖D.w z‖ := by
      apply sum_congr rfl
      intro z _
      rw [norm_mul, norm_pow, D.norm_θ, one_pow, mul_one]

/-- The aggregate first indicator of the integral part is `1`: `t₁ = ∑_{c≠X} d_c ν₁(c) = d_𝟙 = 1`. -/
theorem t_one (h : R.IsRankOneExtension X) : D.t 1 = 1 := by
  simp only [CentreDataEven.t]
  rw [sum_eq_single R.unit]
  · rw [D.ν_unit, R.pairing, h.self_dual, ite_eq_left rfl]
    simp
  · intro c _ hc
    rw [D.ν1 c hc, mul_zero]
  · intro habs
    exact absurd (mem_erase.2 ⟨h.ne_unit.symm, mem_univ _⟩) habs

/-- The first moment of the remaining weights: `P₁ = -(k/2)(2d - κ + k)`. -/
theorem first_moment (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) :
    (∑ z ∈ (univ.erase D.z₁).erase D.zV, D.w z * D.θ z ^ 1) =
      -((D.k : ℂ) / 2) * (2 * E.dimS X - (R.rankOneKappa X : ℂ) + D.k) := by
  have hm := D.moments_at h hN hirr 1
  rw [D.t_one h, D.ν1 X h.ne_unit] at hm
  rw [hm]
  ring

/-- The total mass as a real number: `∑ ‖w_Z‖ = W`. -/
theorem sum_norm_w (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) :
    (∑ z ∈ (univ.erase D.z₁).erase D.zV, ‖D.w z‖) =
      2 * (R.rankOneN X : ℝ) + ((R.rankOneN X : ℝ) ^ 2 - 1) * (D.k : ℝ) ^ 2 / 2 := by
  apply Complex.ofReal_injective
  push_cast
  rw [← D.mass h hN hirr]
  apply sum_congr rfl
  intro z _
  exact (D.w_eq_norm z).symm

/-- **First-moment triangle bound.** `CentreDataEven` forces
`(k/2) ‖2d - κ + k‖ ≤ 2N + (N² - 1) k² / 2`. -/
theorem first_moment_bound (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) :
    ((D.k : ℝ) / 2) * ‖2 * E.dimS X - (R.rankOneKappa X : ℂ) + D.k‖ ≤
      2 * (R.rankOneN X : ℝ) + ((R.rankOneN X : ℝ) ^ 2 - 1) * (D.k : ℝ) ^ 2 / 2 := by
  have hle := D.norm_moment_le ((univ.erase D.z₁).erase D.zV) 1
  rw [D.first_moment h hN hirr, D.sum_norm_w h hN hirr] at hle
  rw [norm_mul, norm_neg, norm_div, Complex.norm_natCast, Complex.norm_ofNat] at hle
  exact hle

end CentreDataEven

attribute [local instance] Classical.propDecidable

/-- No `CentreDataEven` exists when the first-moment bound fails. -/
theorem no_centreDataEven_of_first_moment (E : SphericalRealization R) (X : ι)
    (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (k : ℕ)
    (hk : R.rankOneKappa X = R.rankOneN X * k)
    (hbound : 2 * (R.rankOneN X : ℝ) + ((R.rankOneN X : ℝ) ^ 2 - 1) * (k : ℝ) ^ 2 / 2 <
      ((k : ℝ) / 2) * ‖2 * E.dimS X - (R.rankOneKappa X : ℂ) + k‖) :
    IsEmpty (CentreDataEven E X) := by
  refine ⟨fun D => ?_⟩
  have hkD : D.k = k := by
    have h1 := D.hk
    rw [hk] at h1
    exact (Nat.eq_of_mul_eq_mul_left hN h1).symm
  have hb := D.first_moment_bound h hN hirr
  rw [hkD] at hb
  exact absurd hb (not_le.mpr hbound)

end AutoTQFT

#print axioms AutoTQFT.CentreDataEven.first_moment_bound
#print axioms AutoTQFT.no_centreDataEven_of_first_moment
