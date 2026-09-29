import SphericalBudget

open Finset

namespace AutoTQFT

namespace FPDim

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι} (F : FPDim R) {X : ι}

/-- In a rank-one extension the FP dimensions of the complement are the absorption
coefficients: `d_c d_X = ∑_e N_{cX}^e d_e = N_{XX}^c d_X` and `d_X > 0`. -/
theorem d_eq_coeff (h : R.IsRankOneExtension X) (c : ι) (hc : c ≠ X) :
    F.d c = R.N X X c := by
  apply mul_right_cancel₀ (F.pos X).ne'
  rw [F.mul c X, sum_eq_single X]
  · rw [h.absorb_left_coeff c]
  · intro e _ he
    rw [h.absorb_left c hc e, ite_eq_right he]
    simp
  · intro habs
    exact absurd (mem_univ X) habs

/-- `N = FPdim K` as a real number: `∑_{c ≠ X} d_c² = rankOneN X`. -/
theorem sum_sq_erase_eq_rankOneN (h : R.IsRankOneExtension X) :
    ∑ c ∈ univ.erase X, F.d c ^ 2 = (R.rankOneN X : ℝ) := by
  rw [FusionRingData.rankOneN]
  push_cast
  exact sum_congr rfl fun c hc => by rw [F.d_eq_coeff h c (ne_of_mem_erase hc)]

/-- **Theorem 3.9 in the rank-one vocabulary (both directions).** For a rank-one extension with
distinguished `X`, the budget holds iff `κ ≤ 3 N - rank K`, where `N = rankOneN X = FPdim K`,
`κ = rankOneKappa X` and `rank K = rank R - 1`. This is `rankOneExtension_budget_iff` with the
integrality and coefficient hypotheses discharged by absorption. -/
theorem rankOne_budget_iff (h : R.IsRankOneExtension X) :
    MultiplicityBudget R F ↔
      (R.rankOneKappa X : ℝ) ≤ 3 * (R.rankOneN X : ℝ) - ((R.rank : ℝ) - 1) := by
  have hint : ∀ c, c ≠ X → ∃ n : ℕ, F.d c = n := fun c hc => ⟨_, F.d_eq_coeff h c hc⟩
  have hsq : ∀ c, c ≠ X → (R.N X X c : ℝ) = F.d c := fun c hc => (F.d_eq_coeff h c hc).symm
  rw [F.rankOneExtension_budget_iff h.self_dual h.ne_unit hint hsq, F.sum_sq_erase_eq_rankOneN h]
  rfl

/-- Violation in the rank-one vocabulary: `3 N - rank K + 1 ≤ κ` (integers). -/
theorem rankOne_not_budget_iff (h : R.IsRankOneExtension X) :
    ¬ MultiplicityBudget R F ↔
      3 * R.rankOneN X + 1 ≤ R.rankOneKappa X + (R.rank - 1) := by
  rw [F.rankOne_budget_iff h, not_le]
  have hr : 1 ≤ R.rank := Fintype.card_pos_iff.2 ⟨X⟩
  constructor
  · intro hlt
    have hcast : ((R.rank - 1 : ℕ) : ℝ) = (R.rank : ℝ) - 1 := by
      rw [Nat.cast_sub hr]; simp
    have : ((3 * R.rankOneN X : ℕ) : ℝ) < ((R.rankOneKappa X + (R.rank - 1) : ℕ) : ℝ) := by
      push_cast [hcast]
      linarith
    exact_mod_cast this
  · intro hle
    have hcast : ((R.rank - 1 : ℕ) : ℝ) = (R.rank : ℝ) - 1 := by
      rw [Nat.cast_sub hr]; simp
    have : ((3 * R.rankOneN X + 1 : ℕ) : ℝ) ≤ ((R.rankOneKappa X + (R.rank - 1) : ℕ) : ℝ) := by
      exact_mod_cast hle
    push_cast [hcast] at this
    linarith

end FPDim

end AutoTQFT

#print axioms AutoTQFT.FPDim.d_eq_coeff
#print axioms AutoTQFT.FPDim.sum_sq_erase_eq_rankOneN
#print axioms AutoTQFT.FPDim.rankOne_budget_iff
#print axioms AutoTQFT.FPDim.rankOne_not_budget_iff
