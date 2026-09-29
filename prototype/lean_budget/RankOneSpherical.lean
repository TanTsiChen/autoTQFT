import RankOneAbsorption
import DimNeZero

/-!
# Spherical dimensions of a rank-one extension, unconditionally

Combining the absorption theorems (`RankOneAbsorption.lean`, which assume `dimS X ≠ 0`) with
the non-vanishing of dimensions of simples (`DimNeZero.lean`): in every spherical realization
of a rank-one extension `R(K, κ)` with distinguished element `X`, the labelled simples of `K`
have dimension `d_c = N_{XX}^c` and `d := dim X` satisfies `d² = N + κ d`. These are the
fields `dK`, `hd` (and `N`, `κ`) of the indicator interface `NearIntegralIndicatorData`,
now derived from a spherical realization instead of assumed.
-/

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι} {X : ι}

/-- In a spherical realization of a rank-one extension, every other simple has the integer
dimension `N_{XX}^c` (absorption: `c · X = d_c X` and `dim X ≠ 0`). -/
theorem SphericalRealization.dimS_eq_coeff (E : SphericalRealization R)
    (h : R.IsRankOneExtension X) (c : ι) (hc : c ≠ X) : E.dimS c = (R.N X X c : ℂ) :=
  E.dimS_eq_of_absorb h (E.dimS_ne_zero X) c hc

/-- In a spherical realization of a rank-one extension, `d = dim X` satisfies
`d ^ 2 = N + κ d` with `N = ∑_{c ≠ X} (N_{XX}^c)^2` and `κ = N_{XX}^X`. -/
theorem SphericalRealization.dimS_X_quadratic (E : SphericalRealization R)
    (h : R.IsRankOneExtension X) :
    E.dimS X ^ 2 = (R.rankOneN X : ℂ) + (R.rankOneKappa X : ℂ) * E.dimS X :=
  E.dimS_X_sq h (E.dimS_ne_zero X)

end AutoTQFT

#print axioms AutoTQFT.SphericalRealization.dimS_eq_coeff
#print axioms AutoTQFT.SphericalRealization.dimS_X_quadratic
