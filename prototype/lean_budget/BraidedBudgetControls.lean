import BraidedBudget

/-! Concrete non-vacuity and scope controls for the braided endpoint. -/
noncomputable section
namespace AutoTQFT
open CategoryTheory

def vectorSpaceBraidedRealization : BraidedFusionRealization trivialRing where
  toFusionRealization := trivialRealization
  braided := by
    change BraidedCategory (FGModuleCat.{0} ℂ)
    infer_instance

def vectorSpaceFPDim : FPDim trivialRing where
  d _ := 1
  d_unit := rfl
  pos _ := by norm_num
  mul _ _ := by simp [trivialRing]
  d_dual _ := rfl

/-- A concrete category, not an assumed nonempty realization, consumes the
new theorem and attains equality in the rank-one case. -/
theorem vectorSpace_budget_control : MultiplicityBudget trivialRing vectorSpaceFPDim :=
  vectorSpaceBraidedRealization.multiplicity_budget vectorSpaceFPDim

theorem vectorSpace_budget_equality :
    (trivialRing.maxMult : ℝ) ^ 2 + trivialRing.maxMult =
      vectorSpaceFPDim.globalDim - trivialRing.rank + 2 := by
  have hm : trivialRing.maxMult = 1 := by
    apply le_antisymm _ trivialRing.one_le_maxMult
    exact Finset.sup_le fun _ _ => Nat.le_refl 1
  rw [hm]
  norm_num [FusionRingData.rank, FPDim.globalDim,
    trivialRing, vectorSpaceFPDim]

/-- Removing the actual categorical/braiding witness would make the claim
false already at rank two. This control uses an actual FP dimension function. -/
theorem arbitrary_ring_budget_false :
    ¬ (∀ (ι : Type) [Fintype ι] [DecidableEq ι] (R : FusionRingData ι)
      (F : FPDim R), MultiplicityBudget R F) := by
  intro hall
  exact rank2Ring_three_violates (hall _ _ _)

end AutoTQFT

#print axioms AutoTQFT.vectorSpace_budget_control
#print axioms AutoTQFT.vectorSpace_budget_equality
#print axioms AutoTQFT.arbitrary_ring_budget_false
