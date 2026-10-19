import B905L_R19_Main
import B905L_R15_Assembly
import B905L_R15_Moved

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 19 (part 13): unconditional consequences of `E8RankBound`

The results of Rounds 14–15 that assumed `E8RankBound` now hold outright.
-/

namespace B905.LatticeL
namespace R19

open R13 R14 R15

/-- **Rank-9 bound on `E8`**: every lifted action on a rank-8 Gram matrix has `r ≤ 9`. -/
theorem rank_le_nine_E8 {r : ℕ} (Γ : GramData 8) (L : LiftedAction Γ.G r) : r ≤ 9 :=
  e8RankBound r Γ ⟨L⟩

/-- **Swap case of two blocks**: `r ≤ 10`. -/
theorem rank_le_ten_of_swap' (Γ : GramData (8 * 2)) (hG : R9.IsBlockGram8 Γ.G) {r : ℕ}
    (L : LiftedAction Γ.G r) (hswap : ∃ g, ¬ R9.IsBlockGram8 (L.S g)) : r ≤ 10 :=
  rank_le_ten_of_swap e8RankBound Γ hG L hswap

/-- **Block-preserving actions on `t` blocks**: `r ≤ 9 t`. -/
theorem rank_le_nine_mul_of_pres' (t r : ℕ) (Γ : GramData (8 * t)) (hG : R9.IsBlockGram8 Γ.G)
    (L : LiftedAction Γ.G r) (hpres : ∀ a, R9.IsBlockGram8 (L.S a)) : r ≤ 9 * t :=
  rank_le_nine_mul_of_pres e8RankBound t r Γ hG L hpres

/-- **Actions moving every block**: `r ≤ 5 t` (no type-zero hypothesis). -/
theorem rank_le_five_mul_of_moved' {t r : ℕ} (Γ : GramData (8 * t)) (hG : R9.IsBlockGram8 Γ.G)
    (L : LiftedAction Γ.G r) (hmov : ∀ i, ∃ a, sig hG L a i ≠ i) : r ≤ 5 * t :=
  rank_le_five_mul_of_moved e8RankBound Γ hG L hmov

/-- **Statement L on `t` rank-8 blocks reduces to the block-preserving case.** -/
theorem LHoldsOnBlocks8_of_blockPres (t : ℕ) (hBP : ∀ f, f ≤ t → BlockPresL f) :
    R9.LHoldsOnBlocks8 t :=
  LHoldsOnBlocks8_of_rankBound e8RankBound t hBP

/-- **Two blocks reduce to the block-preserving two-block case.** -/
theorem LHoldsOnBlocks8_two_of_blockPres
    (hBP : ∀ (r : ℕ) (Γ : GramData (8 * 2)), R9.IsBlockGram8 Γ.G →
      ∀ (L : LiftedAction Γ.G r) (F : FixedData L), (∀ a, a ≠ 0 → TypeZero F a) →
      (∀ a, R9.IsBlockGram8 (L.S a)) → 8 * r ≤ 5 * (8 * 2)) :
    R9.LHoldsOnBlocks8 2 :=
  LHoldsOnBlocks8_two_of_rankBound e8RankBound hBP

end R19
end B905.LatticeL
