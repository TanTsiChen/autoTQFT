import EvenBridge

/-!
# All square moments: per-twist masses by Fourier inversion

`CentreDataEven.moments_at` gives the square-moment identity
`∑_Z w_Z θ_Z^m = P_m` for *every* natural `m`. Since every twist is an `M`-th root of unity,
discrete Fourier inversion over `ℤ/M` isolates the total weight carried by each single twist
value `ω`:

`M · ∑_{θ_Z = ω} w_Z = ∑_{m < M} ω⁻ᵐ P_m`.

This is the "all moments" form of the square-moment equations (research note 3 of
`BUDGET_STATUS.md`).
-/

namespace AutoTQFT

open Finset

/-- Geometric sums of a non-trivial `M`-th root of unity vanish. -/
theorem geom_sum_root_of_unity_eq_zero {M : ℕ} {r : ℂ} (hr : r ^ M = 1) (hr1 : r ≠ 1) :
    ∑ m ∈ range M, r ^ m = 0 := by
  rw [geom_sum_eq hr1, hr, sub_self, zero_div]

/-- Discrete Fourier inversion for finitely many weights placed at `M`-th roots of unity. -/
theorem fourier_class_sum {α : Type*} (S : Finset α) (w θ : α → ℂ) {M : ℕ} (hM : M ≠ 0)
    (hθ : ∀ z, θ z ^ M = 1) {ω : ℂ} (hω : ω ^ M = 1) :
    ∑ m ∈ range M, ω⁻¹ ^ m * ∑ z ∈ S, w z * θ z ^ m =
      (M : ℂ) * ∑ z ∈ S.filter (fun z => θ z = ω), w z := by
  classical
  have hω0 : ω ≠ 0 := by
    rintro rfl
    rw [zero_pow hM] at hω
    exact zero_ne_one hω
  have hswap : ∑ m ∈ range M, ω⁻¹ ^ m * ∑ z ∈ S, w z * θ z ^ m =
      ∑ z ∈ S, w z * ∑ m ∈ range M, (θ z * ω⁻¹) ^ m := by
    simp_rw [mul_sum]
    rw [sum_comm]
    refine sum_congr rfl fun z _ => sum_congr rfl fun m _ => ?_
    rw [mul_pow]; ring
  rw [hswap, sum_filter, mul_sum]
  refine sum_congr rfl fun z _ => ?_
  by_cases hz : θ z = ω
  · rw [ite_eq_left_of_eq_true _ _ (eq_true hz), hz, mul_inv_cancel₀ hω0]
    simp [mul_comm]
  · have hr : (θ z * ω⁻¹) ^ M = 1 := by
      rw [mul_pow, hθ z, inv_pow, hω, inv_one, one_mul]
    have hr1 : θ z * ω⁻¹ ≠ 1 := by
      intro h1
      apply hz
      have := congrArg (· * ω) h1
      simpa [mul_assoc, inv_mul_cancel₀ hω0] using this
    rw [ite_eq_right_of_eq_false _ _ (eq_false hz), geom_sum_root_of_unity_eq_zero hr hr1,
      mul_zero, mul_zero]

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    {E : SphericalRealization R} {X : ι}

namespace CentreDataEven

variable (D : CentreDataEven E X)

attribute [local instance] Classical.propDecidable

/-- **Per-twist square masses.** For every `M`-th root of unity `ω`, the total completed-square
weight of the centre simples (other than `𝟙` and `V`) with twist `ω` is the Fourier transform
of the moment right-hand sides:
`M · ∑_{θ_Z = ω} (b_Z − k a_Z/2)² = ∑_{m<M} ω⁻ᵐ ((2d − κ)(ν_m(X) − k t_m/2) − k²/2)`. -/
theorem twist_class_mass (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) {ω : ℂ} (hω : ω ^ D.M = 1) :
    (D.M : ℂ) * ∑ z ∈ ((Finset.univ.erase D.z₁).erase D.zV).filter (fun z => D.θ z = ω),
        D.w z =
      ∑ m ∈ range D.M, ω⁻¹ ^ m *
        ((2 * E.dimS X - (R.rankOneKappa X : ℂ)) *
          (D.ν m X - (D.k : ℂ) * D.t m / 2) - (D.k : ℂ) ^ 2 / 2) := by
  rw [← fourier_class_sum _ D.w D.θ (NeZero.ne D.M) D.hθ hω]
  refine sum_congr rfl fun m _ => ?_
  rw [D.moments_at h hN hirr m]

/-- A twist value carried by no centre simple other than `𝟙` and `V` has vanishing
Fourier-transformed moment data. -/
theorem twist_class_mass_eq_zero (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) {ω : ℂ} (hω : ω ^ D.M = 1)
    (hnone : ∀ z ∈ (Finset.univ.erase D.z₁).erase D.zV, D.θ z ≠ ω) :
    ∑ m ∈ range D.M, ω⁻¹ ^ m *
        ((2 * E.dimS X - (R.rankOneKappa X : ℂ)) *
          (D.ν m X - (D.k : ℂ) * D.t m / 2) - (D.k : ℂ) ^ 2 / 2) = 0 := by
  rw [← D.twist_class_mass h hN hirr hω, Finset.filter_false_of_mem hnone, sum_empty,
    mul_zero]

end CentreDataEven

end AutoTQFT
