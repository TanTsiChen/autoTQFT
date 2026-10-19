import B905L_R15_Quad
import B905L_R15_E8Small

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 15 (part 9): `E8RankBound` when the isometry image has at most 16 elements

The dual form `A = adj G = G⁻¹` of an even unimodular Gram matrix is again even, so
`Q(u) = (ũ A ũᵀ)/2 mod 2` (for any integral lift `ũ` of `u ∈ F₂^c`) is a quadratic form on
row vectors mod 2 with polar form `u (A mod 2) vᵀ`, preserved by every isometry.
With `card_le_four_of_codim_two` this gives `dim (rowFix) ≤ 5` as soon as the image mod 2 has
at least 5 elements, hence `r ≤ 9` for `|image| ≤ 16` (image rank `b ≤ 4`).
-/

open Matrix

namespace B905.LatticeL
namespace R15

open R13 K11

variable {c r : ℕ}

/-- Symmetric integral matrices with even diagonal have even quadratic form. -/
lemma even_quad (M : Matrix (Fin c) (Fin c) ℤ) (hs : Mᵀ = M) (hd : ∀ i, 2 ∣ M i i)
    (y : Fin c → ℤ) : 2 ∣ y ⬝ᵥ (M *ᵥ y) := by
  set U : Matrix (Fin c) (Fin c) ℤ := Matrix.of fun i j => if i < j then M i j else 0 with hU
  have hM : M = Matrix.diagonal (fun i => M i i) + U + Uᵀ := by
    ext i j
    simp only [hU, Matrix.add_apply, Matrix.diagonal_apply, Matrix.transpose_apply,
      Matrix.of_apply]
    rcases lt_trichotomy i j with h | rfl | h
    · rw [if_neg (ne_of_lt h), if_pos h, if_neg (not_lt.2 (le_of_lt h))]; ring
    · simp
    · rw [if_neg (ne_of_gt h), if_neg (not_lt.2 (le_of_lt h)), if_pos h]
      have := congrFun (congrFun hs i) j
      rw [Matrix.transpose_apply] at this
      rw [this]; ring
  have hT : y ⬝ᵥ (Uᵀ *ᵥ y) = y ⬝ᵥ (U *ᵥ y) := by
    rw [mulVec_transpose, dotProduct_comm, dotProduct_mulVec]
  rw [hM, add_mulVec, add_mulVec, dotProduct_add, dotProduct_add, hT, add_assoc, ← two_mul]
  refine dvd_add ?_ (dvd_mul_right _ _)
  simp only [dotProduct, mulVec_diagonal]
  exact Finset.dvd_sum (fun i _ => Dvd.dvd.mul_left (Dvd.dvd.mul_right (hd i) _) _)

lemma adj_symm (Γ : GramData c) : Γ.G.adjugateᵀ = Γ.G.adjugate := by
  rw [Matrix.adjugate_transpose, Γ.symm]

lemma adj_even_diag (Γ : GramData c) (i : Fin c) : 2 ∣ Γ.G.adjugate i i := by
  have hGA : Γ.G * Γ.G.adjugate = 1 := by rw [Matrix.mul_adjugate, Γ.det_one, one_smul]
  have key : Γ.G.adjugate i i = (Γ.G.adjugate *ᵥ Pi.single i 1) ⬝ᵥ
      (Γ.G *ᵥ (Γ.G.adjugate *ᵥ Pi.single i 1)) := by
    rw [mulVec_mulVec, hGA, one_mulVec, dotProduct_single, mul_one, mulVec_single_one]
    rfl
  rw [key]
  exact even_quad Γ.G Γ.symm Γ.evenDiag _

/-- The integral half-norm `a A aᵀ / 2`. -/
def qInt (A : Matrix (Fin c) (Fin c) ℤ) (a : Fin c → ℤ) : ℤ := a ⬝ᵥ (A *ᵥ a) / 2

/-- The canonical integral lift of a vector mod 2. -/
def liftZ (u : Fin c → ZMod 2) : Fin c → ℤ := fun i => ((u i).val : ℤ)

/-- **The quadratic form mod 2** on row vectors: `Q(u) = (ũ A ũᵀ)/2 mod 2`. -/
def Qmod (A : Matrix (Fin c) (Fin c) ℤ) (u : Fin c → ZMod 2) : ZMod 2 :=
  ((qInt A (liftZ u) : ℤ) : ZMod 2)

section Q

variable (A : Matrix (Fin c) (Fin c) ℤ) (hA : Aᵀ = A) (hev : ∀ a : Fin c → ℤ, 2 ∣ a ⬝ᵥ (A *ᵥ a))
include hev

lemma two_mul_qInt (a : Fin c → ℤ) : 2 * qInt A a = a ⬝ᵥ (A *ᵥ a) :=
  Int.mul_ediv_cancel' (hev a)

include hA in
lemma qInt_add (a b : Fin c → ℤ) : qInt A (a + b) = qInt A a + qInt A b + a ⬝ᵥ (A *ᵥ b) := by
  apply mul_left_cancel₀ (two_ne_zero : (2 : ℤ) ≠ 0)
  have hs : b ⬝ᵥ (A *ᵥ a) = a ⬝ᵥ (A *ᵥ b) := by
    rw [dotProduct_mulVec, ← mulVec_transpose, hA, dotProduct_comm]
  rw [mul_add, mul_add, two_mul_qInt A hev, two_mul_qInt A hev, two_mul_qInt A hev, mulVec_add,
    dotProduct_add, add_dotProduct, add_dotProduct, hs]
  ring

include hA in
lemma qInt_add_two_smul (a d : Fin c → ℤ) :
    ((qInt A (a + (2 : ℤ) • d) : ℤ) : ZMod 2) = ((qInt A a : ℤ) : ZMod 2) := by
  have h2d : qInt A ((2 : ℤ) • d) = 4 * qInt A d := by
    apply mul_left_cancel₀ (two_ne_zero : (2 : ℤ) ≠ 0)
    rw [two_mul_qInt A hev, ← mul_assoc, mul_comm (2 : ℤ) 4, mul_assoc, two_mul_qInt A hev,
      mulVec_smul, dotProduct_smul, smul_dotProduct, smul_eq_mul, smul_eq_mul]
    ring
  rw [qInt_add A hA hev, h2d, mulVec_smul, dotProduct_smul, smul_eq_mul]
  push_cast
  rw [show (4 : ZMod 2) = 0 by decide, show (2 : ZMod 2) = 0 by decide]
  ring

omit hev in
lemma qInt_vecMul (S : Matrix (Fin c) (Fin c) ℤ) (hS : S * A * Sᵀ = A) (a : Fin c → ℤ) :
    qInt A (a ᵥ* S) = qInt A a := by
  unfold qInt
  congr 1
  rw [← mulVec_transpose, dotProduct_comm, dotProduct_mulVec, vecMul_transpose, dotProduct_comm,
    mulVec_mulVec, mulVec_mulVec, hS]

omit hev in
lemma cast_liftZ (u : Fin c → ZMod 2) (i : Fin c) : ((liftZ u i : ℤ) : ZMod 2) = u i := by
  simp only [liftZ, Int.cast_natCast, ZMod.natCast_zmod_val]

include hA in
lemma Qmod_eq (u : Fin c → ZMod 2) (a : Fin c → ℤ) (ha : ∀ i, ((a i : ℤ) : ZMod 2) = u i) :
    Qmod A u = ((qInt A a : ℤ) : ZMod 2) := by
  have h2 : ∀ i, (2 : ℤ) ∣ a i - liftZ u i := by
    intro i
    have := (ZMod.intCast_eq_intCast_iff_dvd_sub (liftZ u i) (a i) 2).1
      (by rw [cast_liftZ, ha])
    exact_mod_cast this
  have ha' : a = liftZ u + (2 : ℤ) • (fun i => (a i - liftZ u i) / 2) := by
    funext i
    simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul]
    rw [Int.mul_ediv_cancel' (h2 i)]
    ring
  rw [ha', qInt_add_two_smul A hA hev]
  rfl

include hA in
lemma Qmod_add (u v : Fin c → ZMod 2) :
    Qmod A (u + v) = Qmod A u + Qmod A v + bil (redZ2 A) u v := by
  rw [Qmod_eq A hA hev (u + v) (liftZ u + liftZ v) (fun i => by
    simp only [Pi.add_apply, Int.cast_add, cast_liftZ]), qInt_add A hA hev]
  push_cast
  congr 1
  simp only [bil, dotProduct, mulVec, redZ2, Matrix.map_apply, Int.cast_sum, Int.cast_mul,
    cast_liftZ]

include hA in
lemma Qmod_vecMul (S : Matrix (Fin c) (Fin c) ℤ) (hS : S * A * Sᵀ = A) (u : Fin c → ZMod 2) :
    Qmod A (u ᵥ* redZ2 S) = Qmod A u := by
  rw [Qmod_eq A hA hev _ (liftZ u ᵥ* S) (fun i => by
    simp only [vecMul, dotProduct, redZ2, Matrix.map_apply, Int.cast_sum, Int.cast_mul,
      cast_liftZ]), qInt_vecMul A S hS]
  rfl

end Q

/-- **`E8RankBound` when the isometry image has at most `16` elements (image rank `b ≤ 4`).**
No type-zero hypothesis. -/
theorem rank_le_nine_of_image_card_le_sixteen (Γ : GramData 8) (L : LiftedAction Γ.G r)
    (hB : Nat.card (Set.range L.S) ≤ 16) : r ≤ 9 := by
  by_cases h8 : Nat.card (Set.range L.S) ≤ 8
  · exact rank_le_nine_of_image_card_le_eight Γ L h8
  classical
  push_neg at h8
  set A := Γ.G.adjugate with hAdef
  have hAs : Aᵀ = A := adj_symm Γ
  have hev : ∀ a : Fin 8 → ℤ, 2 ∣ a ⬝ᵥ (A *ᵥ a) := even_quad A hAs (adj_even_diag Γ)
  set N := redZ2 A with hNdef
  have hN : N * redZ2 Γ.G = 1 := by
    rw [hNdef, ← redZ2_mul, hAdef, Matrix.adjugate_mul, Γ.det_one, one_smul, redZ2_one]
  have hNs : Nᵀ = N := by rw [hNdef, ← redZ2_transpose, hAs]
  have hrow : ∀ g, redZ2 (L.S g) * N * (redZ2 (L.S g))ᵀ = N := by
    intro g
    rw [← redZ2_transpose, hNdef, ← redZ2_mul, ← redZ2_mul, hAdef,
      row_isometry Γ _ (L.isometry g)]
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
  rw [hBcard] at hB h8
  have hR5 : 5 ≤ Rf.card := by omega
  -- two distinct nontrivial elements: `dim rowFix ≤ 6`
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
  -- the quadratic form excludes `dim rowFix = 6`
  have h5 : Module.finrank (ZMod 2) (rowFix L) ≤ 5 := by
    by_contra hc
    have hdim : Module.finrank (ZMod 2) (rowFix L) + 2 = 8 := by omega
    have := card_le_four_of_codim_two hN hNs (Qmod A) (Qmod_add A hAs hev) Rf
      (fun x hx u => by
        obtain ⟨g, rfl⟩ := hmemR x hx
        exact Qmod_vecMul A hAs hev _ (row_isometry Γ _ (L.isometry g)) u)
      (fun x hx => by
        obtain ⟨g, rfl⟩ := hmemR x hx
        rw [← redZ2_mul, hsq, redZ2_one])
      (rowFix L)
      (fun x hx w hw => by
        obtain ⟨g, rfl⟩ := hmemR x hx
        exact (mem_rowFix L w).1 hw g)
      hdim
    omega
  have h9 : 2 ^ r ≤ 2 ^ 9 :=
    calc 2 ^ r ≤ 2 ^ Module.finrank (ZMod 2) (rowFix L) * Bf.card := hmain
      _ ≤ 2 ^ 5 * 16 := Nat.mul_le_mul (Nat.pow_le_pow_right (by norm_num) h5) hB
      _ = 2 ^ 9 := by norm_num
  exact (Nat.pow_le_pow_iff_right (by norm_num : 1 < 2)).1 h9

/-- **Reduction of `E8RankBound` to large images**: it suffices to bound the rank of actions
whose isometry image has more than 16 elements (image rank `b ≥ 5`). -/
theorem E8RankBound_of_large_image
    (h : ∀ (r : ℕ) (Γ : GramData 8) (L : LiftedAction Γ.G r),
      16 < Nat.card (Set.range L.S) → r ≤ 9) : R14.E8RankBound := by
  intro r Γ ⟨L⟩
  by_cases h16 : Nat.card (Set.range L.S) ≤ 16
  · exact rank_le_nine_of_image_card_le_sixteen Γ L h16
  · exact h r Γ L (by omega)

end R15
end B905.LatticeL
