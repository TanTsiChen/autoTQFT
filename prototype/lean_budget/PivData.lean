import SphericalRealization

/-!
# The pivotalization interface

`PivData R` packages a spherical realization of a fusion ring on the labels `ι × Bool`
lying over `R`: the two lifts `(i, false)`, `(i, true)` of each label `i` have opposite
dimensions, and the fusion coefficients of `R` are recovered by summing over the lifts.
The pivotalization of any fusion category realizing `R` provides such data
(`FusionRealization.nonempty_pivData`).
-/

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι]

/-- A spherical realization of a fusion ring over `R` with two lifts of each label. -/
structure PivData (R : FusionRingData ι) where
  R' : FusionRingData (ι × Bool)
  E' : SphericalRealization R'
  hN : ∀ a b k, R'.N a b (k, false) + R'.N a b (k, true) = R.N a.1 b.1 k
  hdual : ∀ a, (R'.dual a).1 = R.dual a.1
  hunit : R'.unit.1 = R.unit
  hdim : ∀ i, E'.dimS (i, true) = - E'.dimS (i, false)

end AutoTQFT
