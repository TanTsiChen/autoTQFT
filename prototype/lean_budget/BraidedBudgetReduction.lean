import BraidedSpherical
import SharpForm

/-!
# Exact scope of the remaining braided multiplicity-budget obligation

This module proves a reduction, not the final budget theorem. A counterexample
in any braided fusion category produces a *braided spherical* rank-one
counterexample with irrational distinguished dimension and `κ = N k`, `k ≥ 3`.
Here `N = FPdim(K)`, not the rank of the complementary fusion category `K`.

No part of `Budget.lean` (whose general non-braided endpoint remains open) is
imported. In particular the reduction cannot use its admitted `budget_theorem`.
-/

noncomputable section
namespace AutoTQFT
open CategoryTheory

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- Every braided budget violator has the precise spherical braided structure
needed for the remaining exclusion, with no classification hypothesis. -/
theorem BraidedFusionRealization.budget_violation_witness
    (E : BraidedFusionRealization R) (F : FPDim R)
    (hviol : ¬ MultiplicityBudget R F) :
    ∃ (X : ι) (S : SphericalRealization R) (k : ℕ),
      Nonempty (BraidedCategory S.C) ∧ R.IsRankOneExtension X ∧
      Irrational (F.d X) ∧ R.N X X X = R.maxMult ∧
      R.rankOneKappa X = R.rankOneN X * k ∧ 3 ≤ k := by
  obtain ⟨X, h, hmax, hle, hirr⟩ := F.violation_isRankOneExtension hviol
  obtain ⟨S, hbraid⟩ := E.exists_braided_spherical_of_rankOne F h hirr (by omega)
  obtain ⟨k, hk⟩ := E.toFusionRealization.rankOneN_dvd_kappa F h hirr
  exact ⟨X, S, k, hbraid, h, hirr, hmax, hk,
    (F.rankOne_not_budget_iff_three_le h k hk).mp hviol⟩

/-- Consumer of the remaining exclusion. The missing categorical argument is
an explicit premise, not an axiom or a claimed completed theorem. -/
theorem braided_budget_of_rankOne_exclusion
    (exclude : ∀ (ι : Type) [Fintype ι] [DecidableEq ι] (R : FusionRingData ι)
      (S : SphericalRealization R) (F : FPDim R) (X : ι) (k : ℕ),
      Nonempty (BraidedCategory S.C) → R.IsRankOneExtension X →
      Irrational (F.d X) → R.rankOneKappa X = R.rankOneN X * k → 3 ≤ k → False) :
    ConjectureFor (fun _ _ _ R => BraidedCategorifiable R) := by
  rintro ι _ _ R ⟨E⟩ F
  by_contra hviol
  obtain ⟨X, S, k, hbraid, h, hirr, -, hk, hk3⟩ := E.budget_violation_witness F hviol
  exact exclude ι R S F X k hbraid h hirr hk hk3

end AutoTQFT

#print axioms AutoTQFT.BraidedFusionRealization.budget_violation_witness
#print axioms AutoTQFT.braided_budget_of_rankOne_exclusion
