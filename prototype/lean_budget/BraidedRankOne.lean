import BraidedMonodromy

/-!
# Twist constraints for braided rank-one extensions

These constraints come from the actual categorical monodromy and balancing
identities. They do not assume a classification or positivity of the chosen
spherical structure.
-/

noncomputable section
set_option backward.defeqAttrib.useBackward true
set_option backward.isDefEq.respectTransparency false
namespace AutoTQFT
open CategoryTheory CategoryTheory.Limits MonoidalCategory Finset

theorem norm_eq_one_of_finite_order {z : ℂ} {m : ℕ}
    (hm : m ≠ 0) (hz : z ^ m = 1) : ‖z‖ = 1 := by
  apply (pow_eq_one_iff_of_nonneg (norm_nonneg z) hm).mp
  rw [← norm_pow, hz, norm_one]

namespace SphericalRealization
variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
  (E : SphericalRealization R) (F : FPDim R) {X : ι}

theorem dimS_rankOne_roots (h : R.IsRankOneExtension X) :
    E.dimS X = (F.d X : ℂ) ∨
      E.dimS X = (R.rankOneKappa X : ℂ) - (F.d X : ℂ) := by
  have hd := E.dimS_X_quadratic h
  have hp : (F.d X : ℂ) ^ 2 =
      (R.rankOneN X : ℂ) + (R.rankOneKappa X : ℂ) * (F.d X : ℂ) := by
    exact_mod_cast F.d_X_quadratic h
  have hf : (E.dimS X - (F.d X : ℂ)) *
      (E.dimS X - ((R.rankOneKappa X : ℂ) - (F.d X : ℂ))) = 0 := by
    linear_combination hd - hp
  exact (mul_eq_zero.mp hf).imp sub_eq_zero.mp sub_eq_zero.mp

include F in
theorem dimS_rankOne_real (h : R.IsRankOneExtension X) :
    ∃ a : ℝ, E.dimS X = (a : ℂ) := by
  rcases E.dimS_rankOne_roots F h with hp | hm
  · exact ⟨F.d X, hp⟩
  · refine ⟨(R.rankOneKappa X : ℝ) - F.d X, ?_⟩
    simpa using hm

include F in
theorem norm_dimS_ne_conjugate (h : R.IsRankOneExtension X)
    (hκ : 0 < R.rankOneKappa X) :
    ‖E.dimS X‖ ≠ ‖(R.rankOneKappa X : ℂ) - E.dimS X‖ := by
  obtain ⟨a, ha⟩ := E.dimS_rankOne_real F h
  have hd := E.dimS_X_quadratic h
  rw [ha] at hd
  have hdR : a ^ 2 = (R.rankOneN X : ℝ) + (R.rankOneKappa X : ℝ) * a := by
    exact_mod_cast hd
  intro he
  rw [ha] at he
  have heR : |a| = |(R.rankOneKappa X : ℝ) - a| := by
    simpa only [← Complex.ofReal_natCast, ← Complex.ofReal_sub,
      Complex.norm_real, Real.norm_eq_abs] using he
  have hsq := congrArg (fun t : ℝ => t ^ 2) heR
  simp only [sq_abs] at hsq
  have hkR : (0 : ℝ) < R.rankOneKappa X := by exact_mod_cast hκ
  have hNR : (0 : ℝ) < R.rankOneN X := by
    exact_mod_cast (lt_of_lt_of_le (by decide : 0 < 1) h.one_le_rankOneN)
  have hhalf : 2 * a = (R.rankOneKappa X : ℝ) := by nlinarith
  nlinarith [sq_nonneg a]

variable [BraidedCategory E.C]

/-- Symmetry relates the two actual monodromy rows, with their dimensions. -/
theorem braided_monodromy_symm (i j : ι) :
    E.om (Center.ofBraidedObj (E.S i)) (Center.ofBraidedObj (E.S j)) * E.dimS i =
      E.om (Center.ofBraidedObj (E.S j)) (Center.ofBraidedObj (E.S i)) * E.dimS j := by
  have hi := E.centre_simple_of_underlying_simple
    (Center.ofBraidedObj (E.S i)) (E.simple i)
  have hj := E.centre_simple_of_underlying_simple
    (Center.ofBraidedObj (E.S j)) (E.simple j)
  have hs := E.sE_symm (Center.ofBraidedObj (E.S i)) (Center.ofBraidedObj (E.S j))
  rw [E.sE_eq_om _ _ hi, E.sE_eq_om _ _ hj] at hs
  exact hs

/-- Absorption and balancing fix the cross monodromy up to the integral
simple's twist. -/
theorem braided_absorption_twist (h : R.IsRankOneExtension X)
    (θ : ι → ℂ)
    (hθ : ∀ i, twistMor (Center.ofBraidedObj (E.S i)) = θ i • 𝟙 (E.S i))
    (hθX : θ X ≠ 0) (c : ι) (hc : c ≠ X) :
    θ c * E.om (Center.ofBraidedObj (E.S c)) (Center.ofBraidedObj (E.S X)) = E.dimS X := by
  have hb := E.braided_balancing θ hθ c X
  simp only [h.absorb_left c hc, Nat.cast_ite, Nat.cast_zero, ite_mul,
    zero_mul, Finset.sum_ite_eq', Finset.mem_univ, ite_true,
    E.dimS_eq_coeff h c hc] at hb
  have hn : (R.N X X c : ℂ) ≠ 0 := by
    exact_mod_cast (Nat.ne_of_gt (lt_of_lt_of_le (by decide : 0 < 1) (h.one_le_coeff c hc)))
  apply mul_right_cancel₀ (mul_ne_zero hθX hn)
  linear_combination -hb

include F in
/-- Every integral simple has twist one when κ is positive. The alternative
character root has a different modulus and therefore cannot differ by a twist. -/
theorem braided_integral_twist_one (h : R.IsRankOneExtension X)
    (hκ : 0 < R.rankOneKappa X) (θ : ι → ℂ) {m : ℕ} (hm : m ≠ 0)
    (hθ : ∀ i, twistMor (Center.ofBraidedObj (E.S i)) = θ i • 𝟙 (E.S i))
    (hroot : ∀ i, θ i ^ m = 1) (c : ι) (hc : c ≠ X) : θ c = 1 := by
  have hnorm (i : ι) : ‖θ i‖ = 1 := norm_eq_one_of_finite_order hm (hroot i)
  have hnz (i : ι) : θ i ≠ 0 := by
    intro he
    have := hnorm i
    simp [he] at this
  have ha := E.braided_absorption_twist h θ hθ (hnz X) c hc
  rcases E.braided_monodromy_rankOne X c h with hz | hz | hz
  · rw [hz, mul_zero] at ha
    exact False.elim (E.dimS_ne_zero X ha.symm)
  · rw [hz] at ha
    exact mul_right_cancel₀ (E.dimS_ne_zero X) (by simpa using ha)
  · rw [hz] at ha
    have hnormeq := congrArg norm ha
    rw [norm_mul, hnorm c, one_mul] at hnormeq
    exact False.elim (E.norm_dimS_ne_conjugate F h hκ hnormeq.symm)

end SphericalRealization
end AutoTQFT
