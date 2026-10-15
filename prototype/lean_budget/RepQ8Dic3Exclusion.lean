import RepS3Exclusion
import GaloisCharCyclic
import FiberFunctorFinite

/-!
# Exclusion of `K ≃ Rep(Q₈)` and `K ≃ Rep(Dic₃)`

Both groups are nonabelian, of order `8` resp. `12`, and all their subgroups of order four are
cyclic (`Q8_order_four_cyclic`, `Dic3_order_four_cyclic`).  Hence every fiber functor on `Rep(G)`
has a Galois character (`RepFiber.exists_galChar_of_cyclic4`), and the general exclusion
`no_integralRepEquiv_of_galChar` applies.
-/

noncomputable section

namespace AutoTQFT

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- **`K ≃ Rep(Q₈)` is impossible.** -/
theorem no_integralRepEquiv_Q8 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    [Fact (R.IsSubring (fun c => c ≠ X))]
    (R' : IntegralRepEquiv E X (QuaternionGroup 2)) : False := by
  refine no_integralRepEquiv_of_galChar E F X h hirr
    (fun Ψ => Ψ.exists_galChar_of_cyclic4 (Or.inl (by decide)) FiberFinite.Q8_order_four_cyclic) ?_ R'
  exact ⟨QuaternionGroup.a 1, QuaternionGroup.xa 0, by decide⟩

/-- **`K ≃ Rep(Dic₃)` is impossible.** -/
theorem no_integralRepEquiv_Dic3 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    [Fact (R.IsSubring (fun c => c ≠ X))]
    (R' : IntegralRepEquiv E X (QuaternionGroup 3)) : False := by
  refine no_integralRepEquiv_of_galChar E F X h hirr
    (fun Ψ => Ψ.exists_galChar_of_cyclic4 (Or.inr (by decide)) FiberFinite.Dic3_order_four_cyclic) ?_ R'
  exact ⟨QuaternionGroup.a 1, QuaternionGroup.xa 0, by decide⟩

end AutoTQFT

