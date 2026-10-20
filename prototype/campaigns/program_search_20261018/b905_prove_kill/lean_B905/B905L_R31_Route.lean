import B905L_R29_BlockPres
import B905L_R10_E8


/-!
# Round 31 targets: the three remaining route blocks of Statement L

`R29.blockPresL_all` (now sorry-free) with `R15.LHoldsOnBlocks8_of_rankBound` and the verified
`R19.e8RankBound` gives `∀ t, LHoldsOnBlocks8 t` (verified locally on Lean v4.35 as
`R30.LHoldsOnBlocks8_all`).  So `lattice_core_L_of_route_blocks'` (Round 10) reduces Statement L at
every charge `c ≡ 0 (mod 8)` to the three hypotheses below about a minimal counterexample.
-/

open Matrix

namespace B905.LatticeL
namespace R31

open K11 R8 R9 R10

/-- `∀ t, LHoldsOnBlocks8 t`, from the block-preserving case and `E8RankBound`. -/
theorem lHoldsOnBlocks8_all (hE8 : R14.E8RankBound) (t : ℕ) : LHoldsOnBlocks8 t :=
  R15.LHoldsOnBlocks8_of_rankBound hE8 t (fun f _ => R29.blockPresL_all hE8 f)

/-- TARGET hA: cut transport for a minimal counterexample. -/
theorem hA_route : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
    IsMinimalLCounterexample c r Γ L F → ∀ e : Matrix (Fin c) (Fin c) ℚ, e * e = e →
    eᵀ * qm Γ.G = qm Γ.G * e → (∀ a, e * qm (L.S a) = qm (L.S a) * e) →
    (∀ x ∈ Dlat Γ L, ∃ m : ℤ, qbil Γ.G (e *ᵥ qv x) (e *ᵥ qv x) = 2 * m) →
    0 < e.rank → e.rank < c → 8 ∣ e.rank → CutTransportTor Γ L e e.rank (c - e.rank) := by
  sorry

/-- TARGET hB: projected evenness of all character projections for a minimal counterexample. -/
theorem hB_route : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
    IsMinimalLCounterexample c r Γ L F → AllCharProjEven Γ L := by
  sorry

/-- TARGET hT4: rank-four block transport for a minimal counterexample. -/
theorem hT4_route : ∀ (c r : ℕ) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L),
    IsMinimalLCounterexample c r Γ L F → AllCharProjEven Γ L → AllCharRankFour L →
    RankFourBlockTransport c r := by
  sorry

end R31
end B905.LatticeL
