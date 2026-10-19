import B905L_R13_Models
import B905L_R10_E8

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 13 (part 8): Statement L for the `E8` lattice, unconditionally

* `trc_le_of_typeZero`: for a lifted action on `E8` with all nonzero elements of type zero, the
  weight-one trace of every nonzero element is at most `−4`. (Classify `S_a` up to conjugacy,
  `classify_invol`; transport the whole action to the model, `trc_transport`,
  `transFixed_typeZero_iff`; apply the model check, `trc_le_of_model`.)
* `rank_le_five_E8`: averaging, `0 ≤ ∑_a trc(a) ≤ 248 − 4 (2^r − 1)`, so `2^r ≤ 63`, `r ≤ 5`.
* `LHoldsFor_E8`, `LHoldsAt_eight`, `LHoldsOnBlocks8_one`, and `rank_le_five_of_gramData8`
  (every even unimodular positive definite lattice of rank 8, any `r`).
-/

open Matrix

namespace B905.LatticeL
namespace R13

open K11

variable {r : ℕ}

lemma isInvol_of_action (L : LiftedAction E8Data.G r) (a : Fin r → ZMod 2) : IsInvol (L.S a) :=
  ⟨L.isometry a, by rw [← L.S_add, add_self_fun, L.S_zero]⟩

lemma rootE8_transport (E : IntEquiv E8Data.G E8Data.G) (x : Fin 8 → ℤ) :
    x ∈ rootE8 ↔ E.P *ᵥ x ∈ rootE8 := by
  rw [mem_rootE8, mem_rootE8]
  have h : (E.P *ᵥ x) ⬝ᵥ (E8 *ᵥ (E.P *ᵥ x)) = x ⬝ᵥ (E8 *ᵥ x) := by
    rw [← bil_conj]
    exact congrArg (fun M => x ⬝ᵥ (M *ᵥ x)) E.gram
  rw [h]

/-- The model bound applied after transporting the action along `E`. -/
lemma trc_le_via (L : LiftedAction E8Data.G r) (F : FixedData L) (a : Fin r → ZMod 2)
    (ha : a ≠ 0) (hTZ : TypeZero F a) (E : IntEquiv E8Data.G E8Data.G) (M : Model)
    (hM : M.Valid) (hS : conjS E (L.S a) = M.Smat) : trc L rootE8 a ≤ -4 := by
  rw [← trc_transport E L rootE8 rootE8 (rootE8_transport E) a]
  exact trc_le_of_model M hM (transAction E L) (transFixed E F) a ha
    ((transFixed_typeZero_iff E F a).2 hTZ) hS

/-- **The trace of every nonzero type-zero element is at most `−4`.** -/
theorem trc_le_of_typeZero (L : LiftedAction E8Data.G r) (F : FixedData L)
    (a : Fin r → ZMod 2) (ha : a ≠ 0) (hTZ : TypeZero F a) : trc L rootE8 a ≤ -4 := by
  obtain ⟨C, hC, hconj⟩ := classify_invol (L.S a) (isInvol_of_action L a)
  simp only [finals, List.mem_cons, List.not_mem_nil, or_false] at hC
  rcases hconj with ⟨E, hE⟩ | ⟨E, hE⟩ <;>
  rcases hC with rfl | rfl | rfl | rfl | rfl | rfl
  · exact trc_le_via L F a ha hTZ E _ model_C0_pos_valid (hE.trans model_C0_pos_S.symm)
  · exact trc_le_via L F a ha hTZ E _ model_C1_pos_valid (hE.trans model_C1_pos_S.symm)
  · exact trc_le_via L F a ha hTZ E _ model_C2_pos_valid (hE.trans model_C2_pos_S.symm)
  · exact trc_le_via L F a ha hTZ E _ model_C3_pos_valid (hE.trans model_C3_pos_S.symm)
  · exact trc_le_via L F a ha hTZ E _ model_C4a_pos_valid (hE.trans model_C4a_pos_S.symm)
  · exact trc_le_via L F a ha hTZ E _ model_C4b_pos_valid (hE.trans model_C4b_pos_S.symm)
  · exact trc_le_via L F a ha hTZ E _ model_C0_neg_valid (hE.trans model_C0_neg_S.symm)
  · exact trc_le_via L F a ha hTZ E _ model_C1_neg_valid (hE.trans model_C1_neg_S.symm)
  · exact trc_le_via L F a ha hTZ E _ model_C2_neg_valid (hE.trans model_C2_neg_S.symm)
  · exact trc_le_via L F a ha hTZ E _ model_C3_neg_valid (hE.trans model_C3_neg_S.symm)
  · exact trc_le_via L F a ha hTZ E _ model_C4a_neg_valid (hE.trans model_C4a_neg_S.symm)
  · exact trc_le_via L F a ha hTZ E _ model_C4b_neg_valid (hE.trans model_C4b_neg_S.symm)

lemma card_elems (r : ℕ) : Fintype.card (Fin r → ZMod 2) = 2 ^ r := by
  rw [Fintype.card_fun, ZMod.card, Fintype.card_fin]

/-- **Statement L for `E8`, in the form `r ≤ 5`** (no bound on `r` assumed). -/
theorem rank_le_five_E8 (L : LiftedAction E8Data.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) : r ≤ 5 := by
  have hsum := sum_trc_nonneg E8Data L rootE8
  rw [← Finset.add_sum_erase _ _ (Finset.mem_univ 0), trc_zero, rootE8_card] at hsum
  have hle : ∑ a ∈ Finset.univ.erase 0, trc L rootE8 a ≤
      ∑ _a ∈ (Finset.univ : Finset (Fin r → ZMod 2)).erase 0, (-4 : ℤ) := by
    apply Finset.sum_le_sum
    intro a ha
    exact trc_le_of_typeZero L F a (Finset.ne_of_mem_erase ha) (hT a (Finset.ne_of_mem_erase ha))
  rw [Finset.sum_const, Finset.card_erase_of_mem (Finset.mem_univ 0), Finset.card_univ,
    card_elems, nsmul_eq_mul] at hle
  have h1 : 1 ≤ 2 ^ r := Nat.one_le_two_pow
  have h2 : ((2 ^ r - 1 : ℕ) : ℤ) = (2 : ℤ) ^ r - 1 := by push_cast [Nat.cast_sub h1]; ring
  rw [h2] at hle
  have h3 : (2 : ℤ) ^ r ≤ 63 := by push_cast at hsum; linarith
  by_contra hr
  push_neg at hr
  have : (2 : ℤ) ^ 6 ≤ 2 ^ r := pow_le_pow_right₀ (by norm_num) hr
  norm_num at this
  linarith

/-- **Statement L holds for the Gram matrix `E8`** (every `r`). -/
theorem LHoldsFor_E8 (r : ℕ) : LHoldsFor E8 r := by
  intro L F hT
  have := rank_le_five_E8 (r := r) L F hT
  omega

/-- **`LHoldsAt 8`**: Statement L holds at charge `c = 8`. -/
theorem LHoldsAt_eight : LHoldsAt 8 :=
  LHoldsAt_eight_iff_E8.2 (fun r _ => LHoldsFor_E8 r)

/-- **`LHoldsOnBlocks8 1`.** -/
theorem LHoldsOnBlocks8_one : R9.LHoldsOnBlocks8 1 :=
  R10.LHoldsOnBlocks8_one_of_LHoldsAt LHoldsAt_eight

/-- For every rank-8 Gram matrix (even, unimodular, positive definite) and every `r`: if all
nonzero elements have type zero then `r ≤ 5`. -/
theorem rank_le_five_of_gramData8 (Γ : GramData 8) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) : r ≤ 5 := by
  obtain ⟨P, hP, hdet⟩ := R12.gramData8_equiv_E8_unimodular Γ
  have E : IntEquiv Γ.G E8Data.G := intEquivOfDet P hdet hP
  have h := (LHoldsFor_transport E r).2 (LHoldsFor_E8 r) L F hT
  omega

end R13
end B905.LatticeL
