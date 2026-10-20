import B905L_R30_AffH83
import B905L_R10_E8


/-!
# Statement L reduced to the three remaining route blocks (local)

`lattice_core_L_of_route_blocks'` (Round 10) with `R30.LHoldsOnBlocks8_all` for its fourth
hypothesis.
-/

open Matrix

namespace B905.LatticeL
namespace R31

open K11 R8 R9 R10

theorem lattice_core_L_of_three_blocks
    (hA : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      IsMinimalLCounterexample c r Γ L F → ∀ e : Matrix (Fin c) (Fin c) ℚ, e * e = e →
      eᵀ * qm Γ.G = qm Γ.G * e → (∀ a, e * qm (L.S a) = qm (L.S a) * e) →
      (∀ x ∈ Dlat Γ L, ∃ m : ℤ, qbil Γ.G (e *ᵥ qv x) (e *ᵥ qv x) = 2 * m) →
      0 < e.rank → e.rank < c → 8 ∣ e.rank → CutTransportTor Γ L e e.rank (c - e.rank))
    (hB : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      IsMinimalLCounterexample c r Γ L F → AllCharProjEven Γ L)
    (hT4 : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
      IsMinimalLCounterexample c r Γ L F → AllCharProjEven Γ L → AllCharRankFour L →
      RankFourBlockTransport c r)
    (c r : ℕ) (hc : 0 < c) (h8 : 8 ∣ c) (hr : r ≤ 2 * c) (Γ : GramData c)
    (L : LiftedAction Γ.G r) (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) :
    8 * r ≤ 5 * c :=
  lattice_core_L_of_route_blocks' hA hB hT4 R30.LHoldsOnBlocks8_all c r hc h8 hr Γ L F hT

end R31
end B905.LatticeL
