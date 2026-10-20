import B905L_R20_BlockPres
import B905L_R22_NoP53


/-!
# Statement L on `E8 ⊥ E8`, unconditionally

Round 20 reduced Statement L on `E8 ⊥ E8` to excluding a 3-dimensional anomaly radical of a
rank-8 lifted action on a rank-8 lattice.  Round 21 reduced that to `NoP53`, proved in
Round 26 (`R22.noP53`).
-/

namespace B905.LatticeL
namespace R28

/-- No rank-8 lifted action on a rank-8 even unimodular lattice has a 3-dimensional anomaly
radical. -/
theorem no_exceptional (Γ : GramData 8) (L : LiftedAction Γ.G 8) (F : FixedData L)
    (W : Submodule (ZMod 2) (Fin 8 → ZMod 2)) (hW : R20.IsAnomalyRadical F W) :
    Module.finrank (ZMod 2) W ≠ 3 :=
  R21.h83_of_noP53 (R22.noP53 R19.e8RankBound) Γ L F W hW

/-- **Statement L holds on `E8 ⊥ E8`** (every block arrangement of two `E8` blocks). -/
theorem LHoldsOnBlocks8_two : R9.LHoldsOnBlocks8 2 :=
  R20.LHoldsOnBlocks8_two_of_no_exceptional no_exceptional

/-- The self-pairing bound `r + dim W ≤ 10` on rank-8 Gram data. -/
theorem selfPairBound : R20.SelfPairBound :=
  R20.selfPairBound_of_no_exceptional no_exceptional

end R28
end B905.LatticeL
