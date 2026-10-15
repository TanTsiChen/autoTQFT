import CoendDegrees
import SharpForm

/-!
# The coend degree criterion in the budget setting

Connection of `false_of_coend_degree_mismatch` (`CoendDegrees.lean`) to the hypotheses of
`budget_core_N_ge_five` (`Budget.lean`; this file does not import it).  In the budget setting
`d_X` is irrational, so `dim X` is irrational too (`dimS_not_rational`), and:

* `budget_core_of_coend_degree_mismatch` : a realization whose coend algebra `𝒜` (the dual
  `H^*` of the absorption fiber functor) admits a Wedderburn decomposition with a degree
  multiset different from that of `K` does not exist;
* `budget_core_of_coend_comm` : a realization with commutative `𝒜` and non-pointed `K` does not
  exist.

These are exactly the "mismatched fiber functor" cases of the non-pointed route: for the
absorption fiber functor of `X`, `H = End(ω) = ∏_c End(ω(c))` has degrees `d_c`, and `𝒜` plays
the role of `H^*`.  Which `K` force a mismatch (e.g. `K ≃ Rep(S₃)`, whose only fiber functor has
commutative dual) is a statement about the classification of fiber functors of `K`, which is
not formalized.
-/

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- **Budget form of the coend degree criterion.** -/
theorem budget_core_of_coend_degree_mismatch (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) {m : ℕ} {n : Fin m → ℕ}
    (φ : E.coendSub X h ≃ₐ[ℂ] FrobeniusAlg.MatPi n) (hn : ∀ j, 0 < n j)
    (hmis : NonPointed.degreeMultiset (fun c : {c : ι // c ≠ X} => R.N X X c.1) ≠
      NonPointed.degreeMultiset n) : False :=
  SphericalRealization.false_of_coend_degree_mismatch h (E.dimS_not_rational F h hirr) φ hn hmis

/-- **Commutative coend algebra and non-pointed `K` are incompatible.** -/
theorem budget_core_of_coend_comm (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hcomm : ∀ a b : E.coendSub X h, a * b = b * a) (c : ι) (hc : c ≠ X)
    (hnp : R.N X X c ≠ 1) : False :=
  hnp (SphericalRealization.coend_comm_pointed h (E.dimS_not_rational F h hirr) hcomm c hc)

end AutoTQFT
