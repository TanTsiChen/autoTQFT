import B905L_R29_Core
import B905L_R20_BlockPres
import B905L_R11_Quarter


/-!
# Round 29: induction on the number of blocks

For a lifted action with fixed data `F`, the **anomaly bit** `abit F a ∈ 𝔽₂` is `0` iff `a` has
type zero. By `R11.typeZero_quantity_mod_four` the type-zero quantity always lies in `4ℤ`, so
the anomaly bit is the class of (quantity / 4) mod 2, and by `R14.typeZero_iff_blocks` it is
additive over an orthogonal splitting of a block-preserving action (`abit_split`).

`AffPair8` is the affine-radical bound on one rank-8 block:
`dim B + dim P ≤ 10` whenever `P ≤ B` and `abit (x + p) = abit x + abit p` for `x ∈ B`, `p ∈ P`.
(The case `B = ⊤`, `abit|_P = 0` is the self-pairing bound `R20.SelfPairBound`.)

Main result: `blockPresL_of_affPair8 : AffPair8 → ∀ f, BlockPresL f`. The proof is an induction
on the number of blocks (`blockAff_succ`) using the subadditivity theorem `affBound_add` of
`B905L_R29_Core`.
-/

open Matrix

namespace B905.LatticeL
namespace R29

open K11 R8 R13 R14 R20 Module

/-- The anomaly bit: `0` for type zero, `1` otherwise. -/
noncomputable def abit {c r : ℕ} {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) (a : Fin r → ZMod 2) : ZMod 2 := by
  classical exact if TypeZero F a then 0 else 1

/-- **Affine-radical bound on one rank-8 block.** -/
def AffPair8 : Prop :=
  ∀ (r : ℕ) (Γ : GramData 8) (L : LiftedAction Γ.G r) (F : FixedData L),
    AffBound (abit F) ⊥ 10

/-- **Affine-radical bound on `t` blocks** (block-preserving actions). -/
def BlockAff (t : ℕ) : Prop :=
  ∀ (r : ℕ) (Γ : GramData (8 * t)), R9.IsBlockGram8 Γ.G →
    ∀ (L : LiftedAction Γ.G r) (F : FixedData L), (∀ a, R9.IsBlockGram8 (L.S a)) →
      AffBound (abit F) ⊥ (10 * t)

section Arith

lemma tz_four_iff (u : ℤ) : (∃ k : ℤ, (4 * u : ℚ) = 8 * k) ↔ Even u := by
  constructor
  · rintro ⟨k, hk⟩
    refine ⟨k, ?_⟩
    have : (u : ℚ) = k + k := by linarith
    exact_mod_cast this
  · rintro ⟨k, hk⟩
    exact ⟨k, by rw [hk]; push_cast; ring⟩

/-- Bit arithmetic for a sum of two quantities in `4ℤ`. -/
lemma bit_split (P Q R : Prop) [Decidable P] [Decidable Q] [Decidable R] (vU vR : ℚ)
    (hU : ∃ u : ℤ, vU = 4 * u) (hR : ∃ w : ℤ, vR = 4 * w)
    (hP : P ↔ ∃ z : ℤ, vU + vR = 8 * z) (hQ : Q ↔ ∃ z : ℤ, vU = 8 * z)
    (hR' : R ↔ ∃ z : ℤ, vR = 8 * z) :
    (if P then (0 : ZMod 2) else 1) = (if Q then 0 else 1) + (if R then 0 else 1) := by
  obtain ⟨u, rfl⟩ := hU
  obtain ⟨w, rfl⟩ := hR
  have e : (4 * (u : ℚ) + 4 * w) = 4 * ((u + w : ℤ) : ℚ) := by push_cast; ring
  rw [e, tz_four_iff] at hP
  rw [tz_four_iff] at hQ hR'
  rw [Int.even_add] at hP
  by_cases hu : Even u <;> by_cases hw : Even w <;>
    simp only [hP, hQ, hR', hu, hw, if_true, if_false, iff_true, iff_false, not_true] <;>
    decide

end Arith

lemma abit_zero {c r : ℕ} (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L) :
    abit F 0 = 0 := by
  unfold abit
  simp only [typeZero_zero Γ L F, if_true]

lemma abit_eq_zero_of_typeZero {c r : ℕ} {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) (a : Fin r → ZMod 2) (h : TypeZero F a) : abit F a = 0 := by
  unfold abit
  simp only [h, if_true]

/-- **The base case**: no blocks. -/
theorem blockAff_zero : BlockAff 0 := by
  intro r Γ _ L F _ B P _
  have hr := rank_zero_of_dim_zero L
  subst hr
  have hB : finrank (ZMod 2) B = 0 := by
    have := Submodule.finrank_le B
    rw [Module.finrank_fin_fun] at this
    omega
  have hP : finrank (ZMod 2) P = 0 := by
    have := Submodule.finrank_le P
    rw [Module.finrank_fin_fun] at this
    omega
  omega

/-- **The inductive step**: one more block. -/
theorem blockAff_succ (hAP : AffPair8) (t : ℕ) (ih : BlockAff t) : BlockAff (t + 1) := by
  intro r Γ hG L F hS
  classical
  have hG' : IsBlockDiag (8 * t) 8 (8 * t) 8 Γ.G := isBlockDiag_of_blockGram8 Γ.G hG
  have hSb : ∀ a, IsBlockDiag (8 * t) 8 (8 * t) 8 (L.S a) :=
    fun a => isBlockDiag_of_blockGram8 (L.S a) (hS a)
  set KU := trivU (8 * t) 8 L hSb with hKU
  set KR := trivR (8 * t) 8 L hSb with hKR
  -- the first `t` blocks
  obtain ⟨rU, ιU, πU, hιU, hCU, hkerU, hπιU, hdecU⟩ := exists_split KU
  let L1 := restrictSub ιU L hιU
  have hS1 : ∀ a, IsBlockDiag (8 * t) 8 (8 * t) 8 (L1.S a) := fun a => hSb (ιU a)
  let LU := projU Γ hG' L1 hS1 (projU_faithful_of_compl ιU L hιU hSb hCU)
  let FU : FixedData LU := Classical.choice (exists_fixedData (gramU Γ hG') LU)
  -- the last block
  obtain ⟨rR, ιR, πR, hιR, hCR, hkerR, hπιR, hdecR⟩ := exists_split KR
  let L2 := restrictSub ιR L hιR
  have hS2 : ∀ a, IsBlockDiag (8 * t) 8 (8 * t) 8 (L2.S a) := fun a => hSb (ιR a)
  let LR := projR Γ hG' L2 hS2 (projR_faithful_of_compl ιR L hιR hSb hCR)
  let FR : FixedData LR := Classical.choice (exists_fixedData (gramR Γ hG') LR)
  -- block contributions
  set τU : (Fin r → ZMod 2) → ZMod 2 := fun a => abit FU (πU a) with hτU
  set τR : (Fin r → ZMod 2) → ZMod 2 := fun a => abit FR (πR a) with hτR
  have hbU : AffBound τU KU (10 * t) := by
    have := affBound_of_comp πU (abit FU) (ih rU (gramU Γ hG') (blockGram8_subU Γ.G hG) LU FU
      (fun a => blockGram8_subU (L.S (ιU a)) (hS (ιU a))))
    rwa [hkerU] at this
  have hbR : AffBound τR KR 10 := by
    have := affBound_of_comp πR (abit FR) (hAP rR (gramR Γ hG') LR FR)
    rwa [hkerR] at this
  have hinvU : IsInv τU KU := by
    intro x k hk
    simp only [hτU, map_add]
    rw [← hkerU] at hk
    rw [LinearMap.mem_ker.1 hk, add_zero]
  have hinvR : IsInv τR KR := by
    intro x k hk
    simp only [hτR, map_add]
    rw [← hkerR] at hk
    rw [LinearMap.mem_ker.1 hk, add_zero]
  have hzU : τU 0 = 0 := by simp only [hτU, map_zero]; exact abit_zero (gramU Γ hG') LU FU
  have hzR : τR 0 = 0 := by simp only [hτR, map_zero]; exact abit_zero (gramR Γ hG') LR FR
  -- local data read off from `FU`, `FR`
  have hdataU : ∀ y j, phase L (ιU y) (Fin.append (fun i => FU.U y i j) 0) =
      emb r (FU.b y j) := by
    intro y j
    apply bits_of_restrict Γ ιU L hιU y
    · rw [mulVec_append_of_blockDiag _ (hSb (ιU y)), Matrix.mulVec_zero]
      exact congrArg (fun v => Fin.append v (0 : Fin 8 → ℤ)) (fixed_col _ _ (FU.U_fixed y) j)
    · rw [← projU_phase Γ hG' L1 hS1 (projU_faithful_of_compl ιU L hιU hSb hCU)]
      exact phase_U_emb (gramU Γ hG') LU FU y j
  have hdataR : ∀ y j, phase L (ιR y) (Fin.append 0 (fun i => FR.U y i j)) =
      emb r (FR.b y j) := by
    intro y j
    apply bits_of_restrict Γ ιR L hιR y
    · rw [mulVec_append_of_blockDiag _ (hSb (ιR y)), Matrix.mulVec_zero]
      exact congrArg (fun v => Fin.append (0 : Fin (8 * t) → ℤ) v)
        (fixed_col _ _ (FR.U_fixed y) j)
    · rw [← projR_phase Γ hG' L2 hS2 (projR_faithful_of_compl ιR L hιR hSb hCR)]
      exact phase_U_emb (gramR Γ hG') LR FR y j
  -- additivity of the anomaly bit
  have hsplit : ∀ a, abit F a = τU a + τR a := by
    intro a
    set y := πU a
    set y' := πR a
    have hkU : a - ιU y ∈ KU := hdecU a
    have hkR : a - ιR y' ∈ KR := hdecR a
    have haU : a = ιU y + (a - ιU y) := by abel
    have haR : a = ιR y' + (a - ιR y') := by abel
    have eU : subU (8 * t) 8 (8 * t) 8 (L.S a) = subU (8 * t) 8 (8 * t) 8 (L.S (ιU y)) := by
      have := subU_add_trivU L hSb (ιU y) (a - ιU y) hkU
      rwa [← haU] at this
    have eR : subR (8 * t) 8 (8 * t) 8 (L.S a) = subR (8 * t) 8 (8 * t) 8 (L.S (ιR y')) := by
      have := subR_add_trivR L hSb (ιR y') (a - ιR y') hkR
      rwa [← haR] at this
    have hfixU : (subU (8 * t) 8 (8 * t) 8 (L.S a) - 1) * FU.U y = 0 := by
      rw [eU]; exact FU.U_fixed y
    have hspanU : ∀ v, (subU (8 * t) 8 (8 * t) 8 (L.S a) - 1) *ᵥ v = 0 →
        ∃ z, FU.U y *ᵥ z = v := by
      rw [eU]; exact FU.U_spans y
    have hbU' : ∀ j, phase L a (Fin.append (fun i => FU.U y i j) 0) = emb r (FU.b y j) := by
      intro j
      have := phase_add_trivU Γ hG' L hSb (ιU y) (a - ιU y) hkU (fun i => FU.U y i j)
      rw [← haU] at this
      rw [this]; exact hdataU y j
    have hfixR : (subR (8 * t) 8 (8 * t) 8 (L.S a) - 1) * FR.U y' = 0 := by
      rw [eR]; exact FR.U_fixed y'
    have hspanR : ∀ v, (subR (8 * t) 8 (8 * t) 8 (L.S a) - 1) *ᵥ v = 0 →
        ∃ z, FR.U y' *ᵥ z = v := by
      rw [eR]; exact FR.U_spans y'
    have hbR' : ∀ j, phase L a (Fin.append 0 (fun i => FR.U y' i j)) = emb r (FR.b y' j) := by
      intro j
      have := phase_add_trivR Γ hG' L hSb (ιR y') (a - ιR y') hkR (fun i => FR.U y' i j)
      rw [← haR] at this
      rw [this]; exact hdataR y' j
    have hblk := typeZero_iff_blocks Γ hG' L F a (hSb a) (FU.U y) (FR.U y') (FU.b y) (FR.b y')
      hfixU hspanU (FU.U_indep y) hbU' hfixR hspanR (FR.U_indep y') hbR'
    obtain ⟨u, hu⟩ := R11.typeZero_quantity_mod_four (gramU Γ hG') LU FU ⟨2 * t, by show 8 * t = 4 * (2 * t); ring⟩ y
    obtain ⟨w, hw⟩ := R11.typeZero_quantity_mod_four (gramR Γ hG') LR FR ⟨2, by norm_num⟩ y'
    show abit F a = abit FU y + abit FR y'
    unfold abit
    exact bit_split _ _ _ _ _ ⟨u, hu⟩ ⟨w, hw⟩ hblk Iff.rfl Iff.rfl
  have hτ : abit F = τU + τR := funext hsplit
  have hK : KU ⊓ KR = ⊥ := trivR_inf_trivU L hSb
  have := affBound_add hinvU hinvR hzU hzR hbU hbR
  rw [hK, ← hτ] at this
  intro B P hr
  have h := this B P hr
  rw [Nat.mul_succ]
  omega

/-- **All block counts** from the single-block affine bound. -/
theorem blockAff_all (hAP : AffPair8) : ∀ t, BlockAff t := by
  intro t
  induction t with
  | zero => exact blockAff_zero
  | succ t ih => exact blockAff_succ hAP t ih

/-- **`BlockPresL f` for every `f`, from the affine-radical bound on one `E8` block.** -/
theorem blockPresL_of_affPair8 (hAP : AffPair8) (f : ℕ) : R15.BlockPresL f := by
  intro r Γ hG L F hT hS
  have hb := blockAff_all hAP f r Γ hG L F hS
  have h0 : ∀ a, abit F a = 0 := fun a =>
    abit_eq_zero_of_typeZero F a (typeZero_all Γ L F hT a)
  have h := hb ⊤ ⊤ ⟨le_rfl, fun x _ p _ => by rw [h0, h0, h0, add_zero]⟩
  rw [inf_bot_eq, finrank_bot, finrank_top, Module.finrank_fin_fun] at h
  omega

end R29
end B905.LatticeL
