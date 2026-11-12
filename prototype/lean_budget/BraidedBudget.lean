import BraidedSymmetricExclusion

/-!
# Multiplicity budget for all braided fusion categories over the complex numbers

The endpoint takes only an actual braided fusion realization and its FP
dimension function. No near-integral classification, dimension-gap conjecture,
unitarity, modularity, odd-order assumption, or unproved exclusion is a premise.
The bound uses FP global dimension, not an arbitrary spherical global dimension.
The general non-braided conjecture is not proved or imported here.
-/

noncomputable section
namespace AutoTQFT
open CategoryTheory

/-- The multiplicity budget for an arbitrary actual braided realization. -/
theorem BraidedFusionRealization.multiplicity_budget
    {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    (E : BraidedFusionRealization R) (F : FPDim R) : MultiplicityBudget R F := by
  classical
  by_contra hviol
  obtain ⟨X, S, k, hbraid, h, hirr, -, hk, hk3⟩ := E.budget_violation_witness F hviol
  let : BraidedCategory S.C := Classical.choice hbraid
  have hs := S.braided_rankOne_twists_trivial F h hirr k hk hk3
  exact S.no_rankOne_trivial_twist h (S.dimS_not_rational F h hirr) k hk hs

/-- Unconditional braided endpoint of the original multiplicity-budget statement. -/
theorem braided_budget_theorem :
    ConjectureFor (fun _ _ _ R => BraidedCategorifiable R) := by
  rintro ι _ _ R ⟨E⟩ F
  exact E.multiplicity_budget F

/-- The endpoint with the inequality expanded, for direct statement inspection. -/
theorem BraidedFusionRealization.multiplicity_budget_explicit
    {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    (E : BraidedFusionRealization R) (F : FPDim R) :
    (R.maxMult : ℝ) ^ 2 + R.maxMult ≤ (∑ i, F.d i ^ 2) - R.rank + 2 :=
  E.multiplicity_budget F

/-- A commutative based ring alone does not replace the braiding witness. -/
theorem rank2_three_not_braided : ¬ BraidedCategorifiable (rank2Ring 3) := by
  intro hcat
  exact rank2Ring_three_violates (braided_budget_theorem _ _ hcat _)

theorem braided_nearGroup_bound {G : Type} [Group G] [Fintype G] [DecidableEq G]
    {m : ℕ} (hcat : BraidedCategorifiable (nearGroupRing G m)) :
    m ≤ 2 * Fintype.card G :=
  (nearGroupRing_budget_iff G m).mp (braided_budget_theorem _ _ hcat _)

end AutoTQFT

#print axioms AutoTQFT.quadratic_twist_one
#print axioms AutoTQFT.SphericalRealization.no_rankOne_trivial_twist
#print axioms AutoTQFT.BraidedFusionRealization.multiplicity_budget
#print axioms AutoTQFT.braided_budget_theorem
#print axioms AutoTQFT.BraidedFusionRealization.multiplicity_budget_explicit
#print axioms AutoTQFT.rank2_three_not_braided
#print axioms AutoTQFT.braided_nearGroup_bound
