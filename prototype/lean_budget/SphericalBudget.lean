import SphericalBridge

/-!
The ring-level classification of violators meets the spherical bridge.

`FPDim.violation_structure` (in `MultiplicityBudget.lean`) shows that a fusion ring
violating the budget has a distinguished self-dual maximizer `X` with `X c = c X = d_c X`
for `c ≠ X`, `K = B ∖ {X}` integral and fusion-closed, and
`M = N_{XX}^X ≥ 3 FPdim K - rank K + 1`. Here this is repackaged as
`R.IsRankOneExtension X` together with the inequality `2N + 1 ≤ κ`, where
`N = rankOneN X = FPdim K` and `κ = rankOneKappa X = M` (using `rank K ≤ FPdim K`).

Corollary 4.5 (`CentreData.kappa_eq_N`) says that a spherical realization of a rank-one
extension with odd `N` and odd `κ`, together with its centre data, has `κ = N`. A violator
has `κ > N`. Hence a spherical realization of a violator with odd `N`, `κ` admits no
`CentreData`, and the budget holds for every spherical realization whose rank-one
maximizers have odd parameters and available centre data.

The converse repackaging `FPDim.rankOne_budget_iff` (both directions of Theorem 3.9 in this
vocabulary: the budget holds iff `κ ≤ 3N - rank K`) is at the end of the file.

Nonclaims: the construction of `CentreData` from a realization (the theory of the Drinfeld
centre) is not formalized; the even-parity exclusions are not formalized; nothing here
constrains `Categorifiable` for rings that are not violators.
-/

open Finset

namespace AutoTQFT

namespace FPDim

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι} (F : FPDim R)

/-- **Theorem 3.9, repackaged.** A violator has a distinguished maximizer `X` that is a
rank-one extension in the sense of `IsRankOneExtension`, its parameters satisfy
`2 N + 1 ≤ κ`, and its FP dimension `d_X` is irrational. The bound follows from the threshold `3 FPdim K - (rank R - 1) + 1 ≤ M`
of `violation_structure` and `rank R - 1 = rank K ≤ FPdim K = N` (every `d_c ≥ 1`). -/
theorem violation_isRankOneExtension (hviol : ¬ MultiplicityBudget R F) :
    ∃ X, R.IsRankOneExtension X ∧ R.N X X X = R.maxMult ∧
      2 * R.rankOneN X + 1 ≤ R.rankOneKappa X ∧ Irrational (F.d X) := by
  obtain ⟨X, -, hmax, hM3, -, hsq, -, hcX, -, hthr, hirr, -⟩ := F.violation_structure hviol
  have hXu : X ≠ R.unit := by
    rintro rfl
    rw [R.N_unit_unit_unit] at hmax
    omega
  have h : R.IsRankOneExtension X :=
    { ne_unit := hXu
      absorb_left_off := fun c hc e he => by
        have hce := hcX c e hc
        rw [ite_eq_right he] at hce
        exact_mod_cast hce }
  refine ⟨X, h, hmax, ?_, hirr⟩
  have hN : ((R.rankOneN X : ℕ) : ℝ) = ∑ c ∈ univ.erase X, F.d c ^ 2 := by
    rw [FusionRingData.rankOneN]
    push_cast
    exact sum_congr rfl fun c hc => by rw [hsq c (ne_of_mem_erase hc)]
  have hk : ((univ.erase X).card : ℝ) = (R.rank : ℝ) - 1 := by
    have h1 : (univ.erase X).card + 1 = R.rank := by
      rw [card_erase_of_mem (mem_univ X), card_univ, FusionRingData.rank]
      have : 0 < Fintype.card ι := Fintype.card_pos_iff.2 ⟨X⟩
      omega
    rw [← h1]
    push_cast
    ring
  have hrank : (R.rank : ℝ) - 1 ≤ R.rankOneN X := by
    rw [← hk, hN, card_eq_sum_ones]
    push_cast
    refine sum_le_sum fun c _ => ?_
    have h1 := F.one_le_dim c
    nlinarith
  have hκ : (R.rankOneKappa X : ℝ) = R.maxMult := by
    rw [FusionRingData.rankOneKappa, hmax]
  have hreal : ((2 * R.rankOneN X + 1 : ℕ) : ℝ) ≤ (R.rankOneKappa X : ℝ) := by
    rw [hκ]
    rw [← hN] at hthr
    push_cast
    linarith
  exact_mod_cast hreal

end FPDim

namespace SphericalRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- **Odd-parity exclusion for spherical realizations of violators.** If `R` violates the
budget, its distinguished maximizer `X` is a rank-one extension with `N < κ`; whenever `N`
and `κ` are odd, a spherical realization `E` of `R` admits no `CentreData E X`, because
Corollary 4.5 would force `κ = N`. -/
theorem no_centreData_of_violation (E : SphericalRealization R) (F : FPDim R)
    (hviol : ¬ MultiplicityBudget R F) :
    ∃ X, R.IsRankOneExtension X ∧ R.N X X X = R.maxMult ∧
      R.rankOneN X < R.rankOneKappa X ∧
      (Odd (R.rankOneN X) → Odd (R.rankOneKappa X) → IsEmpty (CentreData E X)) := by
  obtain ⟨X, h, hmax, hle, -⟩ := F.violation_isRankOneExtension hviol
  refine ⟨X, h, hmax, by omega, fun hN hκ => ⟨fun D => ?_⟩⟩
  have := D.kappa_eq_N h hN hκ
  omega

/-- **The budget for spherical realizations with odd parameters**, conditional on centre
data: if every rank-one maximizer `X` of `R` has odd `N`, `κ` and centre data for `E`, then
`R` satisfies the multiplicity budget. -/
theorem budget_of_centreData_odd (E : SphericalRealization R) (F : FPDim R)
    (hD : ∀ X, R.IsRankOneExtension X → R.N X X X = R.maxMult → Nonempty (CentreData E X))
    (hodd : ∀ X, R.IsRankOneExtension X → R.N X X X = R.maxMult →
      Odd (R.rankOneN X) ∧ Odd (R.rankOneKappa X)) :
    MultiplicityBudget R F := by
  by_contra hviol
  obtain ⟨X, h, hmax, -, hempty⟩ := E.no_centreData_of_violation F hviol
  obtain ⟨hN, hκ⟩ := hodd X h hmax
  exact (hempty hN hκ).false (hD X h hmax).some

end SphericalRealization

/-! ### The converse: Theorem 3.9 in the rank-one vocabulary -/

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

#print axioms AutoTQFT.FPDim.violation_isRankOneExtension
#print axioms AutoTQFT.SphericalRealization.no_centreData_of_violation
#print axioms AutoTQFT.SphericalRealization.budget_of_centreData_odd
#print axioms AutoTQFT.FPDim.d_eq_coeff
#print axioms AutoTQFT.FPDim.sum_sq_erase_eq_rankOneN
#print axioms AutoTQFT.FPDim.rankOne_budget_iff
#print axioms AutoTQFT.FPDim.rankOne_not_budget_iff
