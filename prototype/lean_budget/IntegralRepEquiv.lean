import SubSpherical
import RankOneAbsorption
import Mathlib.RepresentationTheory.FDRep

/-!
# "The integral part `K` is tensor equivalent to `Rep(G)`"

For a spherical realization `E` of a rank-one extension `X`, the integral part `K` is the full
subcategory of objects supported on the fusion subring `B \ {X}` (`E.Supp (· ≠ X)`, monoidal by
`SubSph.instMon`, since `B \ {X}` is a fusion subring: `isSubring_compl`).

`IntegralRepEquiv E X G` records a `ℂ`-linear monoidal equivalence `K ≃ Rep(G)` (with
`Rep(G) = FDRep ℂ G`, finite-dimensional complex representations). This is the hypothesis of the
non-pointed cases `K ≃ Rep(S₃), Rep(D₄), Rep(Q₈), Rep(A₄), Rep(Dic₃)` of the budget core.

This file only provides the structure (no existing definition is changed). The exclusion of these
cases (via `budget_core_of_coend_comm`) additionally needs the classification of fiber functors on
`Rep(G)` and the identification of the coend algebra `𝒜` with `H^*`; neither is formalized.
-/

namespace AutoTQFT

open CategoryTheory MonoidalCategory

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- `B \ {X}` is a fusion subring, as a typeclass fact (so that the integral part is monoidal). -/
theorem FusionRingData.IsRankOneExtension.fact_compl {X : ι} (h : R.IsRankOneExtension X) :
    Fact (R.IsSubring (fun c => c ≠ X)) :=
  ⟨h.isSubring_compl⟩

/-- **The integral part `K` of a realization is tensor equivalent to `Rep(G)`**: a `ℂ`-linear
monoidal equivalence `F : K ⥤ FDRep ℂ G`. -/
structure IntegralRepEquiv (E : SphericalRealization R) (X : ι)
    [Fact (R.IsSubring (fun c => c ≠ X))] (G : Type) [Group G] where
  /-- The functor `K ⥤ Rep(G)`. -/
  F : (E.Supp (fun c => c ≠ X)).FullSubcategory ⥤ FDRep ℂ G
  /-- `F` is monoidal. -/
  monoidal : F.Monoidal
  /-- `F` is `ℂ`-linear. -/
  linear : F.Linear ℂ
  /-- `F` is an equivalence of categories. -/
  isEquivalence : F.IsEquivalence

end AutoTQFT
