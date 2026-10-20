import B905L_R31_Analysis


/-!
# Round 31: the affine-radical bound is subadditive over any invariant orthogonal splitting

`R29.blockAff_succ` splits off one rank-8 block. The same argument works for an arbitrary
orthogonal splitting `ℤ^{n+m} = U ⊥ R` (block-diagonal Gram matrix) preserved by every `S_a`,
as long as `4 ∣ n` and `4 ∣ m` (needed for `R11.typeZero_quantity_mod_four`):

* `affBound_split`: if every lifted action on `U` satisfies the affine-radical bound with
  constant `c_U`, and every one on `R` with `c_R`, then the action on `U ⊥ R` satisfies it with
  `c_U + c_R`.
* `affL_split`, `L_of_split`: in terms of the strengthened statement `L⁺` (`AffLHoldsAt`):
  `L⁺` on the two summands gives the affine bound `5(n+m)/4`, hence Statement L, for every
  action preserving the splitting.

So a minimal counterexample to `L⁺` admits no invariant orthogonal splitting into two even
unimodular summands of positive rank: the remaining open part of `L⁺` (and so of L) concerns
actions without an invariant orthogonal decomposition.
-/

open Matrix

namespace B905.LatticeL
namespace R31

open K11 R8 R13 R14 R20 R29 Module

/-- **Subadditivity of the affine-radical bound over an invariant orthogonal splitting.** -/
theorem affBound_split {n m r : ℕ} (Γ : GramData (n + m)) (hG' : IsBlockDiag n m n m Γ.G)
    (L : LiftedAction Γ.G r) (F : FixedData L) (hSb : ∀ a, IsBlockDiag n m n m (L.S a))
    (h4n : 4 ∣ n) (h4m : 4 ∣ m) {cU cR : ℕ}
    (hU : ∀ (r' : ℕ) (L' : LiftedAction (gramU Γ hG').G r') (F' : FixedData L'),
      AffBound (abit F') ⊥ cU)
    (hR : ∀ (r' : ℕ) (L' : LiftedAction (gramR Γ hG').G r') (F' : FixedData L'),
      AffBound (abit F') ⊥ cR) :
    AffBound (abit F) ⊥ (cU + cR) := by
  classical
  set KU := trivU n m L hSb with hKU
  set KR := trivR n m L hSb with hKR
  -- the first summand
  obtain ⟨rU, ιU, πU, hιU, hCU, hkerU, hπιU, hdecU⟩ := exists_split KU
  let L1 := restrictSub ιU L hιU
  have hS1 : ∀ a, IsBlockDiag n m n m (L1.S a) := fun a => hSb (ιU a)
  let LU := projU Γ hG' L1 hS1 (projU_faithful_of_compl ιU L hιU hSb hCU)
  let FU : FixedData LU := Classical.choice (exists_fixedData (gramU Γ hG') LU)
  -- the second summand
  obtain ⟨rR, ιR, πR, hιR, hCR, hkerR, hπιR, hdecR⟩ := exists_split KR
  let L2 := restrictSub ιR L hιR
  have hS2 : ∀ a, IsBlockDiag n m n m (L2.S a) := fun a => hSb (ιR a)
  let LR := projR Γ hG' L2 hS2 (projR_faithful_of_compl ιR L hιR hSb hCR)
  let FR : FixedData LR := Classical.choice (exists_fixedData (gramR Γ hG') LR)
  -- summand contributions
  set τU : (Fin r → ZMod 2) → ZMod 2 := fun a => abit FU (πU a) with hτU
  set τR : (Fin r → ZMod 2) → ZMod 2 := fun a => abit FR (πR a) with hτR
  have hbU : AffBound τU KU cU := by
    have := affBound_of_comp πU (abit FU) (hU rU LU FU)
    rwa [hkerU] at this
  have hbR : AffBound τR KR cR := by
    have := affBound_of_comp πR (abit FR) (hR rR LR FR)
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
      exact congrArg (fun v => Fin.append v (0 : Fin m → ℤ)) (fixed_col _ _ (FU.U_fixed y) j)
    · rw [← projU_phase Γ hG' L1 hS1 (projU_faithful_of_compl ιU L hιU hSb hCU)]
      exact phase_U_emb (gramU Γ hG') LU FU y j
  have hdataR : ∀ y j, phase L (ιR y) (Fin.append 0 (fun i => FR.U y i j)) =
      emb r (FR.b y j) := by
    intro y j
    apply bits_of_restrict Γ ιR L hιR y
    · rw [mulVec_append_of_blockDiag _ (hSb (ιR y)), Matrix.mulVec_zero]
      exact congrArg (fun v => Fin.append (0 : Fin n → ℤ) v)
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
    have eU : subU n m n m (L.S a) = subU n m n m (L.S (ιU y)) := by
      have := subU_add_trivU L hSb (ιU y) (a - ιU y) hkU
      rwa [← haU] at this
    have eR : subR n m n m (L.S a) = subR n m n m (L.S (ιR y')) := by
      have := subR_add_trivR L hSb (ιR y') (a - ιR y') hkR
      rwa [← haR] at this
    have hfixU : (subU n m n m (L.S a) - 1) * FU.U y = 0 := by
      rw [eU]; exact FU.U_fixed y
    have hspanU : ∀ v, (subU n m n m (L.S a) - 1) *ᵥ v = 0 →
        ∃ z, FU.U y *ᵥ z = v := by
      rw [eU]; exact FU.U_spans y
    have hbU' : ∀ j, phase L a (Fin.append (fun i => FU.U y i j) 0) = emb r (FU.b y j) := by
      intro j
      have := phase_add_trivU Γ hG' L hSb (ιU y) (a - ιU y) hkU (fun i => FU.U y i j)
      rw [← haU] at this
      rw [this]; exact hdataU y j
    have hfixR : (subR n m n m (L.S a) - 1) * FR.U y' = 0 := by
      rw [eR]; exact FR.U_fixed y'
    have hspanR : ∀ v, (subR n m n m (L.S a) - 1) *ᵥ v = 0 →
        ∃ z, FR.U y' *ᵥ z = v := by
      rw [eR]; exact FR.U_spans y'
    have hbR' : ∀ j, phase L a (Fin.append 0 (fun i => FR.U y' i j)) = emb r (FR.b y' j) := by
      intro j
      have := phase_add_trivR Γ hG' L hSb (ιR y') (a - ιR y') hkR (fun i => FR.U y' i j)
      rw [← haR] at this
      rw [this]; exact hdataR y' j
    have hblk := typeZero_iff_blocks Γ hG' L F a (hSb a) (FU.U y) (FR.U y') (FU.b y) (FR.b y')
      hfixU hspanU (FU.U_indep y) hbU' hfixR hspanR (FR.U_indep y') hbR'
    obtain ⟨u, hu⟩ := R11.typeZero_quantity_mod_four (gramU Γ hG') LU FU h4n y
    obtain ⟨w, hw⟩ := R11.typeZero_quantity_mod_four (gramR Γ hG') LR FR h4m y'
    show abit F a = abit FU y + abit FR y'
    unfold abit
    exact bit_split _ _ _ _ _ ⟨u, hu⟩ ⟨w, hw⟩ hblk Iff.rfl Iff.rfl
  have hτ : abit F = τU + τR := funext hsplit
  have hK : KU ⊓ KR = ⊥ := trivR_inf_trivU L hSb
  have := affBound_add hinvU hinvR hzU hzR hbU hbR
  rwa [hK, ← hτ] at this

/-- **`L⁺` on two summands gives the affine bound on their invariant orthogonal sum.** -/
theorem affL_split {n m r : ℕ} (hU : AffLHoldsAt n) (hR : AffLHoldsAt m) (h4n : 4 ∣ n)
    (h4m : 4 ∣ m) (Γ : GramData (n + m)) (hG' : IsBlockDiag n m n m Γ.G)
    (L : LiftedAction Γ.G r) (F : FixedData L) (hSb : ∀ a, IsBlockDiag n m n m (L.S a)) :
    AffBound (abit F) ⊥ (5 * (n + m) / 4) := by
  have h := affBound_split Γ hG' L F hSb h4n h4m (fun r' L' F' => hU r' (gramU Γ hG') L' F')
    (fun r' L' F' => hR r' (gramR Γ hG') L' F')
  have e : 5 * n / 4 + 5 * m / 4 = 5 * (n + m) / 4 := by
    obtain ⟨a, rfl⟩ := h4n
    obtain ⟨b, rfl⟩ := h4m
    omega
  rwa [e] at h

/-- **Statement L for actions preserving an orthogonal splitting**, from `L⁺` on the summands. -/
theorem L_of_split {n m r : ℕ} (hU : AffLHoldsAt n) (hR : AffLHoldsAt m) (h4n : 4 ∣ n)
    (h4m : 4 ∣ m) (Γ : GramData (n + m)) (hG' : IsBlockDiag n m n m Γ.G)
    (L : LiftedAction Γ.G r) (F : FixedData L) (hSb : ∀ a, IsBlockDiag n m n m (L.S a))
    (hT : ∀ a, a ≠ 0 → TypeZero F a) : 8 * r ≤ 5 * (n + m) := by
  have hb := affL_split hU hR h4n h4m Γ hG' L F hSb
  have h0 : ∀ a, abit F a = 0 := fun a =>
    abit_eq_zero_of_typeZero F a (typeZero_all Γ L F hT a)
  have h := hb ⊤ ⊤ ⟨le_rfl, fun x _ p _ => by rw [h0, h0, h0, add_zero]⟩
  rw [inf_bot_eq, finrank_bot, finrank_top, Module.finrank_fin_fun] at h
  omega

end R31
end B905.LatticeL
