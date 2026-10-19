import B905L_R15_Toral

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

open Matrix

namespace B905.LatticeL
namespace R15

open R13 K11

variable {c r : ℕ}

/-- **An isometry fixing a norm-2 vector mod 2 maps it to `±` itself.** -/
theorem pm_of_norm_two (Γ : GramData c) (S : Matrix (Fin c) (Fin c) ℤ) (hS : Sᵀ * Γ.G * S = Γ.G)
    (x : Fin c → ℤ) (hx : x ⬝ᵥ (Γ.G *ᵥ x) = 2) (h2 : ∀ k, 2 ∣ (S *ᵥ x - x) k) :
    S *ᵥ x = x ∨ S *ᵥ x = -x := by
  set y := S *ᵥ x with hy
  have hyy : y ⬝ᵥ (Γ.G *ᵥ y) = 2 := by rw [hy, isometry_dot Γ.G S hS, hx]
  set w : Fin c → ℤ := fun k => (y - x) k / 2 with hw
  have hyx : y - x = (2 : ℤ) • w := by
    funext k
    simp only [hw, Pi.smul_apply, smul_eq_mul]
    exact (Int.mul_ediv_cancel' (h2 k)).symm
  set B := x ⬝ᵥ (Γ.G *ᵥ y) with hB
  have hsym : y ⬝ᵥ (Γ.G *ᵥ x) = B := dotProduct_mulVec_symm Γ.G Γ.symm x y
  have hsub : (y - x) ⬝ᵥ (Γ.G *ᵥ (y - x)) = 4 - 2 * B := by
    rw [mulVec_sub, dotProduct_sub, sub_dotProduct, sub_dotProduct, hyy, hx, hsym]
    ring
  have hadd : (y + x) ⬝ᵥ (Γ.G *ᵥ (y + x)) = 4 + 2 * B := by
    rw [mulVec_add, dotProduct_add, add_dotProduct, add_dotProduct, hyy, hx, hsym]
    ring
  have hnn : ∀ z : Fin c → ℤ, 0 ≤ z ⬝ᵥ (Γ.G *ᵥ z) := by
    intro z
    by_cases hz : z = 0
    · rw [hz]; simp
    · exact le_of_lt (Γ.posDef z hz)
  have hq : (y - x) ⬝ᵥ (Γ.G *ᵥ (y - x)) = 4 * (w ⬝ᵥ (Γ.G *ᵥ w)) := by
    rw [hyx, quad_two_smul]
  have hwe := int_quad_even Γ.G Γ.symm Γ.evenDiag w
  have hw0 := hnn w
  have hpl := hnn (y + x)
  obtain ⟨m, hm⟩ := hwe
  have hm' : m = 0 ∨ m = 1 := by omega
  rcases hm' with h0 | h1
  · left
    have hw00 : w = 0 := by
      by_contra hne
      have := Γ.posDef w hne
      omega
    have : y - x = 0 := by rw [hyx, hw00, smul_zero]
    exact sub_eq_zero.1 this
  · right
    have h4 : (y + x) ⬝ᵥ (Γ.G *ᵥ (y + x)) = 0 := by omega
    have hyx0 : y + x = 0 := by
      by_contra hne
      have := Γ.posDef _ hne
      omega
    exact eq_neg_of_add_eq_zero_left hyx0

lemma E8_single_norm : ∀ i : Fin 8, (Pi.single i 1 : Fin 8 → ℤ) ⬝ᵥ (E8 *ᵥ Pi.single i 1) = 2 := by
  decide

lemma E8_connected (s : Fin 8 → Bool) (hs : ∀ i j, s i ≠ s j → E8 i j = 0) : ∀ i, s i = s 0 := by
  have e : ∀ i j, E8 i j ≠ 0 → s i = s j := fun i j h => by
    by_contra hc; exact h (hs i j hc)
  have h02 := e 0 2 (by decide)
  have h23 := e 2 3 (by decide)
  have h13 := e 1 3 (by decide)
  have h34 := e 3 4 (by decide)
  have h45 := e 4 5 (by decide)
  have h56 := e 5 6 (by decide)
  have h67 := e 6 7 (by decide)
  have a2 : s 2 = s 0 := h02.symm
  have a3 : s 3 = s 0 := h23.symm.trans a2
  have a1 : s 1 = s 0 := h13.trans a3
  have a4 : s 4 = s 0 := h34.symm.trans a3
  have a5 : s 5 = s 0 := h45.symm.trans a4
  have a6 : s 6 = s 0 := h56.symm.trans a5
  have a7 : s 7 = s 0 := h67.symm.trans a6
  intro i
  fin_cases i
  exacts [rfl, a1, a2, a3, a4, a5, a6, a7]

lemma mulVec_single_apply {n : ℕ} (M : Matrix (Fin n) (Fin n) ℤ) (i k : Fin n) :
    (M *ᵥ Pi.single i 1) k = M k i := by
  simp [mulVec, dotProduct, Pi.single_apply]

lemma single_bil (M : Matrix (Fin c) (Fin c) ℤ) (i j : Fin c) :
    (Pi.single i 1 : Fin c → ℤ) ⬝ᵥ (M *ᵥ Pi.single j 1) = M i j := by
  simp [mulVec, dotProduct, Pi.single_apply]

/-- **An isometry of `E8` that is trivial mod 2 is `±1`.** -/
theorem E8_isometry_eq_pm_one (S : Matrix (Fin 8) (Fin 8) ℤ) (hS : Sᵀ * E8 * S = E8)
    (h1 : redZ2 S = 1) : S = 1 ∨ S = -1 := by
  have hcol : ∀ i : Fin 8, S *ᵥ Pi.single i 1 = Pi.single i 1 ∨
      S *ᵥ Pi.single i 1 = -Pi.single i 1 := by
    intro i
    apply pm_of_norm_two E8Data S hS _ (E8_single_norm i)
    intro k
    have hk := congrFun (congrFun h1 k) i
    simp only [redZ2, Matrix.map_apply] at hk
    rw [Pi.sub_apply, mulVec_single_apply]
    apply (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1
    rw [Int.cast_sub, hk]
    by_cases hki : k = i
    · subst hki; simp
    · rw [Matrix.one_apply_ne hki, Pi.single_eq_of_ne hki]; simp
  set s : Fin 8 → Bool := fun i => decide (S *ᵥ Pi.single i 1 = Pi.single i 1) with hs
  have hpos : ∀ i, s i = true → S *ᵥ Pi.single i 1 = Pi.single i 1 := by
    intro i h; simpa [hs] using h
  have hneg : ∀ i, s i = false → S *ᵥ Pi.single i 1 = -Pi.single i 1 := by
    intro i h
    have : ¬ S *ᵥ Pi.single i 1 = Pi.single i 1 := by simpa [hs] using h
    exact (hcol i).resolve_left this
  have hadj : ∀ i j, s i ≠ s j → E8 i j = 0 := by
    intro i j hij
    have hiso := isometry_dot E8 S hS (Pi.single i 1) (Pi.single j 1)
    rw [single_bil] at hiso
    cases hsi : s i <;> cases hsj : s j
    · exact absurd (hsi.trans hsj.symm) hij
    · rw [hneg i hsi, hpos j hsj, neg_dotProduct, single_bil] at hiso; omega
    · rw [hpos i hsi, hneg j hsj, mulVec_neg, dotProduct_neg, single_bil] at hiso; omega
    · exact absurd (hsi.trans hsj.symm) hij
  have hall := E8_connected s hadj
  have hext : ∀ T : Matrix (Fin 8) (Fin 8) ℤ, (∀ i, S *ᵥ Pi.single i 1 = T *ᵥ Pi.single i 1) →
      S = T := by
    intro T hT
    ext k i
    have := congrFun (hT i) k
    rwa [mulVec_single_apply, mulVec_single_apply] at this
  cases h0 : s 0
  · right
    apply hext
    intro i
    rw [hneg i ((hall i).trans h0), Matrix.neg_mulVec, one_mulVec]
  · left
    apply hext
    intro i
    rw [hpos i ((hall i).trans h0), one_mulVec]


/-- **Every isometry of a rank-8 even unimodular lattice that is trivial mod 2 is `±1`.** -/
theorem gram8_isometry_eq_pm_one (Γ : GramData 8) (S : Matrix (Fin 8) (Fin 8) ℤ)
    (hS : Sᵀ * Γ.G * S = Γ.G) (h1 : redZ2 S = 1) : S = 1 ∨ S = -1 := by
  obtain ⟨P, hP, hdet⟩ := R12.gramData8_equiv_E8_unimodular Γ
  let E : IntEquiv Γ.G E8Data.G := intEquivOfDet P hdet hP
  have hS' := conjS_isometry E S hS
  have h1' : redZ2 (conjS E S) = 1 := by
    simp only [conjS]
    rw [redZ2_mul, redZ2_mul, h1, Matrix.mul_one, ← redZ2_mul, E.QP, redZ2_one]
  have hback : S = E.P * conjS E S * E.Q := by
    rw [P_mul_conjS, Matrix.mul_assoc, E.PQ, Matrix.mul_one]
  rcases E8_isometry_eq_pm_one (conjS E S) hS' h1' with h | h
  · left; rw [hback, h, Matrix.mul_one, E.PQ]
  · right; rw [hback, h, Matrix.mul_neg, Matrix.mul_one, Matrix.neg_mul, E.PQ]

/-- Isometries also preserve the dual form `G⁻¹ = adj G` (acting on rows). -/
lemma row_isometry (Γ : GramData c) (S : Matrix (Fin c) (Fin c) ℤ) (hS : Sᵀ * Γ.G * S = Γ.G) :
    S * Γ.G.adjugate * Sᵀ = Γ.G.adjugate := by
  have hGA : Γ.G * Γ.G.adjugate = 1 := by rw [Matrix.mul_adjugate, Γ.det_one, one_smul]
  have hAG : Γ.G.adjugate * Γ.G = 1 := by rw [Matrix.adjugate_mul, Γ.det_one, one_smul]
  have hleft : (Γ.G.adjugate * Sᵀ * Γ.G) * S = 1 := by
    rw [Matrix.mul_assoc, Matrix.mul_assoc, ← Matrix.mul_assoc Sᵀ, hS, hAG]
  have hright : S * (Γ.G.adjugate * Sᵀ * Γ.G) = 1 := mul_eq_one_comm.1 hleft
  calc S * Γ.G.adjugate * Sᵀ = S * Γ.G.adjugate * Sᵀ * (Γ.G * Γ.G.adjugate) := by
        rw [hGA, Matrix.mul_one]
    _ = (S * (Γ.G.adjugate * Sᵀ * Γ.G)) * Γ.G.adjugate := by simp only [Matrix.mul_assoc]
    _ = Γ.G.adjugate := by rw [hright, Matrix.one_mul]

lemma finrank_le_c (W : Submodule (ZMod 2) (Fin c → ZMod 2)) : Module.finrank (ZMod 2) W ≤ c := by
  have := Submodule.finrank_le W
  rwa [Module.finrank_fin_fun] at this

/-- **`E8RankBound` when the isometry image has at most `8` elements (image rank `b ≤ 3`).**
No type-zero hypothesis. -/
theorem rank_le_nine_of_image_card_le_eight (Γ : GramData 8) (L : LiftedAction Γ.G r)
    (hB : Nat.card (Set.range L.S) ≤ 8) : r ≤ 9 := by
  classical
  set N := redZ2 Γ.G.adjugate with hNdef
  have hN : N * redZ2 Γ.G = 1 := by
    rw [hNdef, ← redZ2_mul, Matrix.adjugate_mul, Γ.det_one, one_smul, redZ2_one]
  have hrow : ∀ g, redZ2 (L.S g) * N * (redZ2 (L.S g))ᵀ = N := by
    intro g
    rw [← redZ2_transpose, hNdef, ← redZ2_mul, ← redZ2_mul, row_isometry Γ _ (L.isometry g)]
  have hsq : ∀ g, L.S g * L.S g = 1 := fun g => by rw [← L.S_add, add_self_fun, L.S_zero]
  have hfib : ∀ a g, redZ2 (L.S a) = redZ2 (L.S g) → L.S a = L.S g ∨ L.S a = -L.S g := by
    intro a g h
    have h1 : redZ2 (L.S (a + g)) = 1 := by
      rw [L.S_add, redZ2_mul, h, ← redZ2_mul, hsq, redZ2_one]
    have hag : L.S a = L.S (a + g) * L.S g := by
      rw [L.S_add, Matrix.mul_assoc, hsq, Matrix.mul_one]
    rcases gram8_isometry_eq_pm_one Γ _ (L.isometry (a + g)) h1 with h' | h'
    · left; rw [hag, h', Matrix.one_mul]
    · right; rw [hag, h', Matrix.neg_mul, Matrix.one_mul]
  set Bf : Finset (Matrix (Fin 8) (Fin 8) ℤ) := Finset.univ.image L.S with hBf
  have hBcard : Nat.card (Set.range L.S) = Bf.card := by
    rw [Nat.card_eq_card_toFinset, Set.toFinset_range]
  set Rf := Bf.image redZ2 with hRf
  have hmemR : ∀ x ∈ Rf, ∃ g, redZ2 (L.S g) = x := by
    intro x hx
    obtain ⟨M, hM, rfl⟩ := Finset.mem_image.1 hx
    obtain ⟨g, _, rfl⟩ := Finset.mem_image.1 hM
    exact ⟨g, rfl⟩
  have hcard : Bf.card ≤ 2 * Rf.card := by
    apply Finset.card_le_mul_card_image Bf 2
    intro x hx
    obtain ⟨g, rfl⟩ := hmemR x hx
    have hsub : Bf.filter (fun M => redZ2 M = redZ2 (L.S g)) ⊆ {L.S g, -L.S g} := by
      intro M hM
      rw [Finset.mem_filter] at hM
      obtain ⟨a, _, rfl⟩ := Finset.mem_image.1 hM.1
      rcases hfib a g hM.2 with h | h
      · rw [h]; exact Finset.mem_insert_self _ _
      · rw [h]; exact Finset.mem_insert_of_mem (Finset.mem_singleton_self _)
    calc _ ≤ ({L.S g, -L.S g} : Finset _).card := Finset.card_le_card hsub
      _ ≤ 2 := Finset.card_le_two
  have hmain := two_pow_le_rowFix_mul_image L
  rw [card_submodule, hBcard] at hmain
  rw [hBcard] at hB
  have h9 : 2 ^ r ≤ 2 ^ 9 := by
    by_cases hR1 : Rf.card ≤ 1
    · have h8 := finrank_le_c (rowFix L)
      calc 2 ^ r ≤ 2 ^ Module.finrank (ZMod 2) (rowFix L) * Bf.card := hmain
        _ ≤ 2 ^ 8 * 2 := Nat.mul_le_mul (Nat.pow_le_pow_right (by norm_num) h8) (by omega)
        _ = 2 ^ 9 := by norm_num
    · push_neg at hR1
      obtain ⟨x, hxR, hx1⟩ := Finset.exists_mem_ne hR1 1
      obtain ⟨g, rfl⟩ := hmemR x hxR
      have hle1 : rowFix L ≤ rowFixSub (redZ2 (L.S g)) := iInf_le _ g
      have h7 : Module.finrank (ZMod 2) (rowFix L) ≤ 7 := by
        have := Submodule.finrank_mono hle1
        have := Submodule.finrank_lt (rowFixSub_ne_top hx1)
        rw [Module.finrank_fin_fun] at this
        omega
      by_cases hB4 : Bf.card ≤ 4
      · calc 2 ^ r ≤ 2 ^ Module.finrank (ZMod 2) (rowFix L) * Bf.card := hmain
          _ ≤ 2 ^ 7 * 4 := Nat.mul_le_mul (Nat.pow_le_pow_right (by norm_num) h7) hB4
          _ = 2 ^ 9 := by norm_num
      · push_neg at hB4
        have hR3 : 2 < Rf.card := by omega
        have hE : 1 < (Rf.erase 1).card := by
          have := Finset.pred_card_le_card_erase (s := Rf) (a := 1)
          omega
        obtain ⟨y, hy, z, hz, hyz⟩ := Finset.one_lt_card.1 hE
        obtain ⟨hy1, hyR⟩ := Finset.mem_erase.1 hy
        obtain ⟨hz1, hzR⟩ := Finset.mem_erase.1 hz
        obtain ⟨g1, rfl⟩ := hmemR y hyR
        obtain ⟨g2, rfl⟩ := hmemR z hzR
        have hle : rowFix L ≤ rowFixSub (redZ2 (L.S g1)) ⊓ rowFixSub (redZ2 (L.S g2)) :=
          le_inf (iInf_le _ g1) (iInf_le _ g2)
        have h6 : Module.finrank (ZMod 2) (rowFix L) ≤ 6 := by
          have := Submodule.finrank_mono hle
          have := finrank_rowFix_inf_add_two_le hN (hrow g1) (hrow g2) hy1 hz1 hyz
          omega
        calc 2 ^ r ≤ 2 ^ Module.finrank (ZMod 2) (rowFix L) * Bf.card := hmain
          _ ≤ 2 ^ 6 * 8 := Nat.mul_le_mul (Nat.pow_le_pow_right (by norm_num) h6) hB
          _ = 2 ^ 9 := by norm_num
  exact (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 h9

end R15
end B905.LatticeL
