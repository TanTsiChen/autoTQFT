import CentreDataBuild
import NSCor82

/-!
# Existence of `CentreData`

`centreData_of_selfdual` (assembly from the Drinfeld centre) together with
`no_nontrivial_selfdual_rankOne` (Ng–Schauenburg Cor. 8.2) gives `CentreData E X` for every
spherical realization of a rank-one extension.
-/

namespace AutoTQFT

namespace SphericalRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- The centre data of Corollary 4.5 exist for every spherical realization of a rank-one
extension. -/
theorem centreData_nonempty (E : SphericalRealization R) {X : ι}
    (h : R.IsRankOneExtension X) : Nonempty (CentreData E X) :=
  E.centreData_of_selfdual h (E.no_nontrivial_selfdual_rankOne h)

end SphericalRealization

end AutoTQFT
