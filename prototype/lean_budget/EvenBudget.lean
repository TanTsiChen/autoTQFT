import SharpForm
import MomentBound

/-!
# The even-parity chain for violators

Composition of the ring-level classification with the even-parity bridge: a violator has
a rank-one maximizer `X` with `2N + 1 ≤ κ` and irrational `d_X`; in every spherical
realization the spherical dimension of `X` is then irrational, so any `CentreDataEven`
for that realization yields the square-moment problem of §4.4 (moments `P_m`, mass `W`)
and the first-moment triangle bound. Nothing here constructs the centre data.
-/

open Finset

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

attribute [local instance] Classical.propDecidable

/-- **The even-parity chain for a violator.** If `R` violates the budget, its distinguished
maximizer `X` is a rank-one extension with `2N + 1 ≤ κ`, its spherical dimension in any
spherical realization `E` is irrational, and every `D : CentreDataEven E X` satisfies the
square-moment identities (moments `P_m` for all `m`, mass `W`) and the first-moment bound
`(k/2) ‖2 dim X - κ + k‖ ≤ W`. -/
theorem SphericalRealization.even_moments_of_violation (E : SphericalRealization R)
    (F : FPDim R) (hviol : ¬ MultiplicityBudget R F) :
    ∃ X, R.IsRankOneExtension X ∧ R.N X X X = R.maxMult ∧
      2 * R.rankOneN X + 1 ≤ R.rankOneKappa X ∧
      E.dimS X ∉ Set.range (algebraMap ℚ ℂ) ∧
      ∀ D : CentreDataEven E X,
        (∀ m : ℕ, (∑ z ∈ (univ.erase D.z₁).erase D.zV, D.w z * D.θ z ^ m) =
          (2 * E.dimS X - (R.rankOneKappa X : ℂ)) *
            (D.ν m X - (D.k : ℂ) * D.t m / 2) - (D.k : ℂ) ^ 2 / 2) ∧
        (∑ z ∈ (univ.erase D.z₁).erase D.zV, D.w z) =
          2 * (R.rankOneN X : ℂ) + ((R.rankOneN X : ℂ) ^ 2 - 1) * (D.k : ℂ) ^ 2 / 2 ∧
        ((D.k : ℝ) / 2) * ‖2 * E.dimS X - (R.rankOneKappa X : ℂ) + D.k‖ ≤
          2 * (R.rankOneN X : ℝ) + ((R.rankOneN X : ℝ) ^ 2 - 1) * (D.k : ℝ) ^ 2 / 2 := by
  obtain ⟨X, h, hmax, hle, hirr⟩ := F.violation_isRankOneExtension hviol
  have hirrC := E.dimS_not_rational F h hirr
  have hN : 0 < R.rankOneN X := h.one_le_rankOneN
  exact ⟨X, h, hmax, hle, hirrC, fun D =>
    ⟨D.moments_at h hN hirrC, D.mass h hN hirrC, D.first_moment_bound h hN hirrC⟩⟩

/-- For a supplied spherical realization `E` of a violator: if `κ = N k` and the maximizer `X`
fails the first-moment bound evaluated at `E.dimS X` (the bound depends on the spherical
root), then `CentreDataEven E X` is empty. This is the even-parity analogue of
`no_centreData_of_violation` for the weakest certificate; it says nothing about other
realizations, in which the bound may hold. -/
theorem SphericalRealization.no_centreDataEven_of_violation (E : SphericalRealization R)
    (F : FPDim R) (hviol : ¬ MultiplicityBudget R F) :
    ∃ X, R.IsRankOneExtension X ∧ R.N X X X = R.maxMult ∧
      ∀ k : ℕ, R.rankOneKappa X = R.rankOneN X * k →
        2 * (R.rankOneN X : ℝ) + ((R.rankOneN X : ℝ) ^ 2 - 1) * (k : ℝ) ^ 2 / 2 <
          ((k : ℝ) / 2) * ‖2 * E.dimS X - (R.rankOneKappa X : ℂ) + k‖ →
        IsEmpty (CentreDataEven E X) := by
  obtain ⟨X, h, hmax, -, hirr⟩ := F.violation_isRankOneExtension hviol
  have hirrC := E.dimS_not_rational F h hirr
  have hN : 0 < R.rankOneN X := h.one_le_rankOneN
  exact ⟨X, h, hmax, fun k hk hbound =>
    no_centreDataEven_of_first_moment E X h hN hirrC k hk hbound⟩

end AutoTQFT

#print axioms AutoTQFT.SphericalRealization.even_moments_of_violation
#print axioms AutoTQFT.SphericalRealization.no_centreDataEven_of_violation
