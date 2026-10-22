import B905L_R59_Cross
import B905L_R32_Sixteen


/-!
# Round 59 (part 2): settled sub-cases by image rank, and the Liu test on the `E₈` example

Write `e = log₂ |range S|` for the dimension of the isometry image of a lifted action.

**Sub-cases of Statement L by image rank** (all at the level of `lattice_core_L`'s conclusion,
`8 r ≤ 5 c`, under exactly `lattice_core_L`'s hypotheses):

* `L_of_image_rank_le` : `8 (e − 1) ≤ c` suffices (K11's image bound, restated with `e`);
* `L_of_image_rank_le_two` : `e ≤ 2` (every `c`);
* `L_of_image_rank_le_three` : `e ≤ 3` (every `c`; `c = 8` uses `LHoldsAt_eight`);
* `L_of_image_rank_le_four` : `e ≤ 4`, given `E8RankBound` (`c = 16` uses `LHoldsAt_sixteen`);
* `L_of_charge_le_sixteen` : every instance with `c ≤ 16`, given `E8RankBound` — in particular
  every instance whose moved rank `m ≤ c` is at most `16` and whose charge is `≤ 16`.

These are statements about whole lattices; they do **not** prove the abstract moved-piece field
`movedLrel` of `CubicAnomalyData`, which is not tied to a lattice in the formalisation.

**Liu's bound `16 e ≤ 5 m` fails on R58's `E₈` example** (`liu_fails_reflAction`): the image of
`reflAction` has `e = 1`, and for every fixed-lattice data the moved rank is `m = 8 − 7 = 1`.
-/

open Matrix

namespace B905.LatticeL
namespace R59

open K11 R13 R15 R16 R20 R21 R33 R39 R57 R58

variable {c r : ℕ}

/-! ### Sub-cases by image rank -/

/-- **L when `8 (e − 1) ≤ c`.** -/
theorem L_of_image_rank_le (e : ℕ) (h8 : 8 ∣ c) (hce : 8 * (e - 1) ≤ c) (Γ : GramData c)
    (L : LiftedAction Γ.G r) (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (he : Nat.card (Set.range L.S) ≤ 2 ^ e) : 8 * r ≤ 5 * c := by
  apply lattice_core_L_of_image_le h8 Γ L F hT
  refine he.trans (Nat.pow_le_pow_right (by norm_num) ?_)
  obtain ⟨k, rfl⟩ := h8
  have : 8 * k / 8 = k := by omega
  rw [this]
  omega

/-- **L when the image has rank `e ≤ 2`** (any charge). -/
theorem L_of_image_rank_le_two (hc : 0 < c) (h8 : 8 ∣ c) (Γ : GramData c)
    (L : LiftedAction Γ.G r) (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (he : Nat.card (Set.range L.S) ≤ 2 ^ 2) : 8 * r ≤ 5 * c := by
  obtain ⟨k, rfl⟩ := h8
  exact L_of_image_rank_le 2 ⟨k, rfl⟩ (by omega) Γ L F hT he

/-- **L when the image has rank `e ≤ 3`** (any charge). -/
theorem L_of_image_rank_le_three (hc : 0 < c) (h8 : 8 ∣ c) (hr : r ≤ 2 * c) (Γ : GramData c)
    (L : LiftedAction Γ.G r) (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (he : Nat.card (Set.range L.S) ≤ 2 ^ 3) : 8 * r ≤ 5 * c := by
  obtain ⟨k, rfl⟩ := h8
  by_cases hk : k = 1
  · subst hk
    exact LHoldsAt_eight r hc ⟨1, rfl⟩ hr Γ L F hT
  · exact L_of_image_rank_le 3 ⟨k, rfl⟩ (by omega) Γ L F hT he

/-- **L when the image has rank `e ≤ 4`**, given `E8RankBound` (any charge). -/
theorem L_of_image_rank_le_four (hE8 : R14.E8RankBound) (hc : 0 < c) (h8 : 8 ∣ c)
    (hr : r ≤ 2 * c) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (he : Nat.card (Set.range L.S) ≤ 2 ^ 4) : 8 * r ≤ 5 * c := by
  obtain ⟨k, rfl⟩ := h8
  by_cases hk1 : k = 1
  · subst hk1
    exact LHoldsAt_eight r hc ⟨1, rfl⟩ hr Γ L F hT
  by_cases hk2 : k = 2
  · subst hk2
    exact R32.LHoldsAt_sixteen hE8 r hc ⟨2, rfl⟩ hr Γ L F hT
  · exact L_of_image_rank_le 4 ⟨k, rfl⟩ (by omega) Γ L F hT he

/-- **L for every instance of charge `c ≤ 16`**, given `E8RankBound` (all image ranks `e`, all
moved ranks `m ≤ c`). -/
theorem L_of_charge_le_sixteen (hE8 : R14.E8RankBound) (hc : 0 < c) (h8 : 8 ∣ c)
    (hc16 : c ≤ 16) (hr : r ≤ 2 * c) (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) : 8 * r ≤ 5 * c := by
  obtain ⟨k, rfl⟩ := h8
  have hk : k = 1 ∨ k = 2 := by omega
  rcases hk with rfl | rfl
  · exact LHoldsAt_eight r hc ⟨1, rfl⟩ hr Γ L F hT
  · exact R32.LHoldsAt_sixteen hE8 r hc ⟨2, rfl⟩ hr Γ L F hT

/-! ### Liu's bound on the `E₈` reflection example -/

lemma S2_range : Set.range S2 = {1, Sref} := by
  ext M
  simp only [Set.mem_range, Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · rintro ⟨x, rfl⟩
    unfold S2
    split_ifs
    · exact Or.inl rfl
    · exact Or.inr rfl
  · rintro (rfl | rfl)
    · exact ⟨![0, 0], by decide +kernel⟩
    · exact ⟨![0, 1], by decide +kernel⟩

lemma Sref_ne_one : Sref ≠ 1 := by decide +kernel

/-- The image of `reflAction` has exactly two elements (`e = 1`). -/
theorem reflAction_image_card : Nat.card (Set.range reflAction.S) = 2 := by
  show Nat.card (Set.range S2) = 2
  rw [S2_range, Nat.card_coe_set_eq, Set.ncard_pair (Ne.symm Sref_ne_one)]

/-- In `reflAction`, the image element `g` has a rank-`7` fixed lattice for every fixed-lattice
data, so the moved rank of the image is `m = 8 − 7 = 1`. -/
theorem reflAction_moved_rank (F : FixedData reflAction) : F.d ![0, 1] = 7 := by
  have h := two_d_eq reflAction F ![0, 1]
  rw [reflAction_S_G, Sref_trace] at h
  push_cast at h
  omega

/-- **Liu's bound `16 e ≤ 5 m` fails on R58's `E₈` example**: `reflAction` is an action all of
whose nonzero elements have type zero, its image has `|range S| = 2^e` with `e = 1`, its moved
rank is `m = c − d_g = 1`, and `16 e = 16 > 5 = 5 m`. -/
theorem liu_fails_reflAction :
    (∀ F : FixedData reflAction, ∀ a, a ≠ 0 → TypeZero F a) ∧
    Nat.card (Set.range reflAction.S) = 2 ^ 1 ∧
    (∀ F : FixedData reflAction, 8 - F.d ![0, 1] = 1 ∧ ¬ (16 * 1 ≤ 5 * (8 - F.d ![0, 1]))) := by
  refine ⟨reflAction_typeZero, reflAction_image_card, fun F => ?_⟩
  rw [reflAction_moved_rank F]
  exact ⟨rfl, by norm_num⟩

end R59
end B905.LatticeL
