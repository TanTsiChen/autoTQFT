import PivFusion

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- Every fusion category realizing `R` has a pivotalization. -/
theorem FusionRealization.nonempty_pivData (E : FusionRealization R) : Nonempty (PivData R) :=
  E.nonempty_pivData'

end AutoTQFT
