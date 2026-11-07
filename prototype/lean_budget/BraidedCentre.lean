import BraidedBudgetReduction
import GaloisCentre

/-!
# The distinguished simple in the centre of a braided realization

The original braiding supplies a genuine central object with underlying `X`.
It is simple and has `(a_Z,b_Z)=(0,1)`. These are derived categorical data,
not a ring-level assumption or an assertion that arbitrary centre data come
from a braiding. The distinction matters when pursuing the remaining exclusion.
-/

noncomputable section
namespace AutoTQFT
open CategoryTheory CategoryTheory.Limits MonoidalCategory Module Finset

namespace SphericalRealization
variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
  (E : SphericalRealization R)

/-- A central object whose underlying object is simple is simple in the centre. -/
theorem centre_simple_of_underlying_simple (Z : Center E.C) (hZ : Simple Z.1) :
    Simple Z where
  mono_isIso_iff_nonzero {Y} f _ := by
    have hm : Mono f.f := Center.mono_f f
    rw [← isIso_iff_of_reflects_iso f (Center.forget E.C)]
    change IsIso f.f ↔ f ≠ 0
    refine (@Simple.mono_isIso_iff_nonzero _ _ _ Z.1 hZ Y.1 f.f hm).trans ?_
    constructor
    · intro h h0
      exact h (by rw [h0]; rfl)
    · intro h h0
      exact h (Center.Hom.ext h0)

/-- Braiding constructs a central lift of `X`, with exact multiplicities. -/
theorem braided_centre_X_witness [BraidedCategory E.C] (X : ι) :
    ∃ Z : Center E.C, Simple Z ∧ Z.1 = E.S X ∧
      E.aZ X Z = 0 ∧ E.bZ X Z = 1 := by
  let Z : Center E.C := Center.ofBraidedObj (E.S X)
  refine ⟨Z, E.centre_simple_of_underlying_simple Z (E.simple X), rfl, ?_, ?_⟩
  · change (∑ c : {c : ι // c ≠ X},
      R.N X X c.1 * Module.finrank ℂ (E.S c.1 ⟶ E.S X)) = 0
    apply Finset.sum_eq_zero
    intro c _
    rw [E.finrank_hom c.1 X, ite_eq_right c.2, mul_zero]
  · change Module.finrank ℂ (E.S X ⟶ E.S X) = 1
    simp [E.finrank_hom]

end SphericalRealization
end AutoTQFT

#print axioms AutoTQFT.SphericalRealization.braided_centre_X_witness
