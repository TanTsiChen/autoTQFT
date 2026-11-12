import BraidedBudgetControls

/-! Review-only consumers. No additional premise is supplied to the proof. -/
noncomputable section
namespace AutoTQFT.BraidedBudgetScopeAudit
open CategoryTheory

/-- A caller supplies an ordinary fusion realization and its original braiding.
The FP dimension is supplied by the proved existence theorem, not an assumption. -/
theorem from_fusion_realization
    {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    (E : FusionRealization R) [BraidedCategory E.C] :
    (R.maxMult : ℝ) ^ 2 + R.maxMult ≤
      (∑ i, R.fpDim.d i ^ 2) - R.rank + 2 := by
  let B : BraidedFusionRealization R :=
    { toFusionRealization := E, braided := inferInstance }
  exact B.multiplicity_budget_explicit R.fpDim

/-- The choice used to obtain the positive dimension character is irrelevant. -/
theorem fp_dimension_independent
    {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    (F G : FPDim R) : MultiplicityBudget R F ↔ MultiplicityBudget R G := by
  have hd : F.d = G.d := F.d_eq_of_unique G
  simp only [MultiplicityBudget, FPDim.globalDim, hd]

/-- The actual vector-space category consumes the unbundled endpoint. -/
theorem vector_space_consumer :
    (trivialRing.maxMult : ℝ) ^ 2 + trivialRing.maxMult ≤
      (∑ i, trivialRing.fpDim.d i ^ 2) - trivialRing.rank + 2 := by
  let E := vectorSpaceBraidedRealization
  exact from_fusion_realization E.toFusionRealization

/-- No theorem about every based ring has slipped into the conclusion. -/
theorem ring_only_adverse_control :
    ¬ (∀ (ι : Type) [Fintype ι] [DecidableEq ι]
      (R : FusionRingData ι) (F : FPDim R), MultiplicityBudget R F) :=
  arbitrary_ring_budget_false

end AutoTQFT.BraidedBudgetScopeAudit

#print axioms AutoTQFT.BraidedBudgetScopeAudit.from_fusion_realization
#print axioms AutoTQFT.BraidedBudgetScopeAudit.fp_dimension_independent
#print axioms AutoTQFT.BraidedBudgetScopeAudit.vector_space_consumer
#print axioms AutoTQFT.BraidedBudgetScopeAudit.ring_only_adverse_control
