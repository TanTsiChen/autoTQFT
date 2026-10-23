import B905L_R68_SmallToral
import B905L_R64_DefectOne


/-!
# Round 68, front B: the remaining window of deficiencies

`OpenWindow c δ e` collects every *unconditional* constraint that the proved results impose on
a hypothetical type-zero counterexample to Statement L with charge `c`, deficiency
`δ = c/2 − k` (`|K| = 2^k`) and image rank `e` (`|S(A)| = 2^e`); `E8RankBound` is used only as an
explicit hypothesis (for `c ≥ 24` and `e ≥ 5`). In the minus-rigid case (ii) the new bound
`e ≤ c/2` (`R68.card_range_le_half_of_minusRigid`) is added (`OpenWindowRigid`).

* **`counterexample_window`**: a counterexample lies in `OpenWindow`, and in `OpenWindowRigid` if
  it is minus-rigid.
* `window_24`, `window_32`, `window_40` and `window_rigid_24`, `window_rigid_32`,
  `window_rigid_40`: the explicit windows for `c = 24, 32, 40`.
-/

namespace B905.LatticeL
namespace R68

open K11 R60 R61 R62 R65

variable {c r : ℕ}

/-- Unconditional constraints on a counterexample `(c, δ, e)` to L. -/
def OpenWindow (c δ e : ℕ) : Prop :=
  8 ∣ c ∧ 24 ≤ c ∧ 2 ≤ δ ∧ 2 * δ ≤ c ∧ 5 ≤ e ∧ e ≤ c ∧ c / 8 + δ < e

/-- The constraints in the minus-rigid case (ii). -/
def OpenWindowRigid (c δ e : ℕ) : Prop := OpenWindow c δ e ∧ 2 * e ≤ c

/-- **Where a counterexample to L can still live.** Let `L` be a type-zero action violating
`8 r ≤ 5 c`, with `|K| = 2^k` and `|S(A)| = 2^e`. Given `E8RankBound`, `(c, c/2 − k, e)` lies in
`OpenWindow`, and in `OpenWindowRigid` if `L` is minus-rigid. -/
theorem counterexample_window (hE8 : R14.E8RankBound) (hc : 0 < c) (h8 : 8 ∣ c)
    (hr : r ≤ 2 * c) (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) {k e : ℕ} (hk : Nat.card {a // L.S a = 1} = 2 ^ k)
    (he : Nat.card (Set.range L.S) = 2 ^ e) (hbad : 5 * c < 8 * r) :
    OpenWindow c (c / 2 - k) e ∧ (MinusRigid L → OpenWindowRigid c (c / 2 - k) e) := by
  have hK := toral_kernel_card_sq_le Γ L F hT
  rw [hk, ← pow_mul] at hK
  have hkc : k * 2 ≤ c := (Nat.pow_le_pow_iff_right (by norm_num)).1 hK
  have hc24 : 24 ≤ c := by
    by_contra h
    push_neg at h
    have := R59.L_of_charge_le_sixteen hE8 hc h8 (by obtain ⟨m, rfl⟩ := h8; omega) hr Γ L F hT
    omega
  have hδ : 2 ≤ c / 2 - k := by
    by_contra h
    push_neg at h
    have := R64.L_of_defect_le_one Γ L F hT (by
      rw [hk, ← pow_mul, show (4 : ℕ) = 2 ^ 2 by norm_num, ← pow_add]
      exact Nat.pow_le_pow_right (by norm_num) (by obtain ⟨m, rfl⟩ := h8; omega))
    omega
  have he5 : 5 ≤ e := by
    by_contra h
    push_neg at h
    have := R59.L_of_image_rank_le_four hE8 hc h8 hr Γ L F hT
      (by rw [he]; exact Nat.pow_le_pow_right (by norm_num) (by omega))
    omega
  have hec : e ≤ c := by
    have := image_card_le_two_pow Γ L
    rw [he] at this
    exact (Nat.pow_le_pow_iff_right (by norm_num)).1 this
  have hviol : c / 8 + (c / 2 - k) < e := by
    by_contra h
    push_neg at h
    have := L_of_image_le_deficiency h8 Γ L F hT hk he.le h
    omega
  have hW : OpenWindow c (c / 2 - k) e := ⟨h8, hc24, hδ, by omega, he5, hec, hviol⟩
  refine ⟨hW, fun hR => ⟨hW, ?_⟩⟩
  have hc2 : 2 ∣ c := (show (2 : ℕ) ∣ 8 by norm_num).trans h8
  have := card_range_le_half_of_minusRigid L hc2 hR
  rw [he] at this
  have h' := (Nat.pow_le_pow_iff_right (by norm_num)).1 this
  omega

/-! ### The explicit windows -/

theorem window_24 (δ e : ℕ) :
    OpenWindow 24 δ e ↔ 2 ≤ δ ∧ δ ≤ 12 ∧ δ + 4 ≤ e ∧ e ≤ 24 := by
  unfold OpenWindow; omega

theorem window_32 (δ e : ℕ) :
    OpenWindow 32 δ e ↔ 2 ≤ δ ∧ δ ≤ 16 ∧ δ + 5 ≤ e ∧ e ≤ 32 := by
  unfold OpenWindow; omega

theorem window_40 (δ e : ℕ) :
    OpenWindow 40 δ e ↔ 2 ≤ δ ∧ δ ≤ 20 ∧ δ + 6 ≤ e ∧ e ≤ 40 := by
  unfold OpenWindow; omega

theorem window_rigid_24 (δ e : ℕ) :
    OpenWindowRigid 24 δ e ↔ 2 ≤ δ ∧ δ ≤ 8 ∧ δ + 4 ≤ e ∧ e ≤ 12 := by
  unfold OpenWindowRigid OpenWindow; omega

theorem window_rigid_32 (δ e : ℕ) :
    OpenWindowRigid 32 δ e ↔ 2 ≤ δ ∧ δ ≤ 11 ∧ δ + 5 ≤ e ∧ e ≤ 16 := by
  unfold OpenWindowRigid OpenWindow; omega

theorem window_rigid_40 (δ e : ℕ) :
    OpenWindowRigid 40 δ e ↔ 2 ≤ δ ∧ δ ≤ 14 ∧ δ + 6 ≤ e ∧ e ≤ 20 := by
  unfold OpenWindowRigid OpenWindow; omega

/-- In case (ii) the deficiency of a counterexample satisfies `δ < 3c/8`, i.e. `t > c/8`. -/
theorem window_rigid_deficiency (c δ e : ℕ) (h : OpenWindowRigid c δ e) : 8 * δ < 3 * c := by
  obtain ⟨⟨⟨m, rfl⟩, -, -, -, -, -, h1⟩, h2⟩ := h
  omega

end R68
end B905.LatticeL
