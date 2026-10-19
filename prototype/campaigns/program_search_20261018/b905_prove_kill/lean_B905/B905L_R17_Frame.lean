import B905L_R17_Table

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 17: every lifted action on a rank-8 lattice is conjugate to a frame-monomial one

Let `L` be a lifted action on an even unimodular lattice of rank 8.  After transporting to the
`E8` Gram matrix (Round 12/13), the elementary abelian 2-group `B = {S_a}` acts on the 135
nonzero singular classes of `V = E8/2E8` (`q(v) = (v,v)/2 mod 2`).  Since `135` is odd, `B`
fixes one of them (`IsPGroup.nonempty_fixed_point_of_prime_not_dvd_card`).  All 135 classes are
`W(E8)`-conjugate to the class of the frame vector `v0 = 2e₁` of `D8 ⊂ E8` (by explicit words of
at most two reflections, `rt_class`), so after conjugating by such a word every `S_a` fixes the
class of `v0`.  The 16 vectors of norm 4 in that class are exactly `±fr j` (`norm4_class`), so
each `S_a` permutes the frame `{±fr j}` up to sign: it is *frame-monomial*.

Main results:
* `exists_frame_action` : every lifted action on a `GramData 8` lattice yields a lifted action
  on `E8` with the same group rank whose matrices are all frame-monomial;
* `E8RankBound_iff_frame` and `E8RankBound_iff_frame_image` : the open bound `E8RankBound` only
  needs to be checked for frame-monomial lifted actions on `E8`.
-/

open Matrix

namespace B905.LatticeL
namespace R17

open R13 R15 R16

variable {r : ℕ}

/-- `S` permutes the frame `{±fr j}`: it is monomial in the `D8` coordinates. -/
def IsFrameMonomial (S : Matrix (Fin 8) (Fin 8) ℤ) : Prop :=
  ∀ i, ∃ j, S *ᵥ fr i = fr j ∨ S *ᵥ fr i = -fr j

/-! ### Reduction mod 2 and the quadratic form -/

lemma red_mulVec (M : Matrix (Fin 8) (Fin 8) ℤ) (x : Fin 8 → ℤ) :
    red (M *ᵥ x) = redZ2 M *ᵥ red x := by
  funext i
  simp [red, redZ2, mulVec, dotProduct]

lemma red_lift (v : Fin 8 → ZMod 2) : red (fun i => ((v i).val : ℤ)) = v := by
  funext i
  simp [red]

/-- An integral lift of `q`: `(x, x) = 2 Qint x`. -/
def Qint (x : Fin 8 → ℤ) : ℤ :=
  ∑ i, x i * x i + ∑ i, ∑ j, if j < i then E8 i j * x i * x j else 0

lemma norm_eq_two_Qint (x : Fin 8 → ℤ) : x ⬝ᵥ (E8 *ᵥ x) = 2 * Qint x := by
  simp [dotProduct, mulVec, Fin.sum_univ_eight, E8, Qint]
  try ring

lemma zmod2_mul_self (a : ZMod 2) : a * a = a := by
  fin_cases a <;> rfl

lemma q2_red (x : Fin 8 → ℤ) : q2 (red x) = ((Qint x : ℤ) : ZMod 2) := by
  simp only [q2, Qint, red]
  push_cast
  simp only [zmod2_mul_self]
  all_goals
    congr 1
    refine Finset.sum_congr rfl (fun i _ => Finset.sum_congr rfl (fun j _ => ?_))
    split_ifs <;> simp

lemma norm_isometry (S : Matrix (Fin 8) (Fin 8) ℤ) (hS : Sᵀ * E8 * S = E8) (x : Fin 8 → ℤ) :
    (S *ᵥ x) ⬝ᵥ (E8 *ᵥ (S *ᵥ x)) = x ⬝ᵥ (E8 *ᵥ x) := by
  conv_rhs => rw [← hS, ← mulVec_mulVec, ← mulVec_mulVec, dotProduct_mulVec, vecMul_transpose]

lemma Qint_isometry (S : Matrix (Fin 8) (Fin 8) ℤ) (hS : Sᵀ * E8 * S = E8) (x : Fin 8 → ℤ) :
    Qint (S *ᵥ x) = Qint x := by
  have h := norm_isometry S hS x
  rw [norm_eq_two_Qint, norm_eq_two_Qint] at h
  omega

lemma q2_isometry (S : Matrix (Fin 8) (Fin 8) ℤ) (hS : Sᵀ * E8 * S = E8) (v : Fin 8 → ZMod 2) :
    q2 (redZ2 S *ᵥ v) = q2 v := by
  rw [← red_lift v, ← red_mulVec, q2_red, q2_red, Qint_isometry S hS]

/-! ### The action on singular classes and its fixed point -/

/-- The nonzero singular vectors of `E8/2E8`. -/
def Sing : Type := {v : Fin 8 → ZMod 2 // v ≠ 0 ∧ q2 v = 0}

lemma fun_add_self (a : Fin r → ZMod 2) : a + a = 0 := by
  funext i
  simp only [Pi.add_apply, Pi.zero_apply]
  exact CharTwo.add_self_eq_zero (a i)

lemma redZ2_S_invol (L : LiftedAction E8Data.G r) (a : Fin r → ZMod 2) :
    redZ2 (L.S a) * redZ2 (L.S a) = 1 := by
  rw [← redZ2_mul, ← L.S_add, fun_add_self, L.S_zero, redZ2_one]

/-- The action of `B` on the nonzero singular classes. -/
def singAction (L : LiftedAction E8Data.G r) : MulAction (Multiplicative (Fin r → ZMod 2)) Sing where
  smul g v := ⟨redZ2 (L.S (Multiplicative.toAdd g)) *ᵥ v.1, by
    refine ⟨fun h => v.2.1 ?_, ?_⟩
    · have := congrArg (fun w => redZ2 (L.S (Multiplicative.toAdd g)) *ᵥ w) h
      simp only [mulVec_mulVec, redZ2_S_invol, one_mulVec, mulVec_zero] at this
      exact this
    · rw [q2_isometry _ (L.isometry _)]
      exact v.2.2⟩
  one_smul v := by
    apply Subtype.ext
    change redZ2 (L.S 0) *ᵥ v.1 = v.1
    rw [L.S_zero, redZ2_one, one_mulVec]
  mul_smul g h v := by
    apply Subtype.ext
    change redZ2 (L.S (Multiplicative.toAdd g + Multiplicative.toAdd h)) *ᵥ v.1 =
      redZ2 (L.S (Multiplicative.toAdd g)) *ᵥ (redZ2 (L.S (Multiplicative.toAdd h)) *ᵥ v.1)
    rw [L.S_add, redZ2_mul, mulVec_mulVec]

lemma bitsV_bijective : Function.Bijective (fun n : Fin 256 => bitsV n) := by
  refine (Fintype.bijective_iff_surjective_and_card _).2 ⟨fun x => exists_bitsV x, ?_⟩
  simp

lemma card_Sing : Nat.card Sing = 135 := by
  classical
  let e : Fin 256 ≃ (Fin 8 → ZMod 2) := Equiv.ofBijective _ bitsV_bijective
  have h1 : Nat.card Sing = Nat.card {n : Fin 256 // bitsV n ≠ 0 ∧ q2 (bitsV n) = 0} :=
    Nat.card_congr (e.subtypeEquiv (fun n => Iff.rfl)).symm
  rw [h1, Nat.card_eq_fintype_card, Fintype.card_subtype]
  convert card_sing

lemma exists_fixed_sing (L : LiftedAction E8Data.G r) :
    ∃ v : Fin 8 → ZMod 2, v ≠ 0 ∧ q2 v = 0 ∧ ∀ a, redZ2 (L.S a) *ᵥ v = v := by
  letI := singAction L
  have hp : IsPGroup 2 (Multiplicative (Fin r → ZMod 2)) := by
    apply IsPGroup.of_card (n := r)
    simp [Nat.card_eq_fintype_card]
  obtain ⟨v, hv⟩ := hp.nonempty_fixed_point_of_prime_not_dvd_card Sing
    (by rw [card_Sing]; decide)
  refine ⟨v.1, v.2.1, v.2.2, fun a => ?_⟩
  have := congrArg Subtype.val (hv (Multiplicative.ofAdd a))
  exact this

/-! ### Norm-4 vectors in the class of `v0` -/

lemma applyW_eq : ∀ (l : List (Fin 8 → ℤ)) (v : Fin 8 → ℤ), applyW l v = wordM l *ᵥ v
  | [], v => by simp [applyW, wordM]
  | α :: l, v => by
    simp only [applyW, wordM, ← mulVec_mulVec, applyW_eq l v, reflM_mulVec]
    rw [dotProduct_comm]

lemma sum_sq_eq_one (n : Fin 8 → ℤ) (h : ∑ i, n i * n i = 1) :
    ∃ j, n = Pi.single j 1 ∨ n = -Pi.single j 1 := by
  have hnn : ∀ i, 0 ≤ n i * n i := fun i => mul_self_nonneg _
  obtain ⟨j, hj⟩ : ∃ j, n j ≠ 0 := by
    by_contra hc
    push_neg at hc
    simp [hc] at h
  have hsplit := Finset.add_sum_erase Finset.univ (fun i => n i * n i) (Finset.mem_univ j)
  have hj1 : 1 ≤ n j * n j := by
    rcases lt_or_gt_of_ne hj with h' | h' <;> nlinarith
  have hrest : ∑ i ∈ Finset.univ.erase j, n i * n i = 0 := by
    have := Finset.sum_nonneg (fun i (_ : i ∈ Finset.univ.erase j) => hnn i)
    linarith
  have hzero : ∀ i, i ≠ j → n i = 0 := by
    intro i hi
    have := (Finset.sum_eq_zero_iff_of_nonneg (fun i _ => hnn i)).1 hrest i
      (Finset.mem_erase.2 ⟨hi, Finset.mem_univ i⟩)
    exact zero_eq_mul_self.1 this.symm
  have hj2 : n j * n j = 1 := by linarith
  refine ⟨j, ?_⟩
  have hj3 : n j = 1 ∨ n j = -1 := by
    exact Int.eq_one_or_neg_one_of_mul_eq_one hj2
  rcases hj3 with h' | h'
  · left
    funext i
    by_cases hi : i = j
    · subst hi; simp [h']
    · simp [hzero i hi, hi]
  · right
    funext i
    by_cases hi : i = j
    · subst hi; simp [h']
    · simp [hzero i hi, hi]

lemma norm_dc (x : Fin 8 → ℤ) : (dc *ᵥ x) ⬝ᵥ (dc *ᵥ x) = 4 * (x ⬝ᵥ (E8 *ᵥ x)) := by
  have h : x ⬝ᵥ ((dcᵀ * dc) *ᵥ x) = (dc *ᵥ x) ⬝ᵥ (dc *ᵥ x) := by
    rw [← mulVec_mulVec, dotProduct_mulVec, vecMul_transpose]
  rw [← h, dc_transpose_mul, smul_mulVec, dotProduct_smul, smul_eq_mul]

lemma dc_congr (x : Fin 8 → ℤ) (hx : red x = red v0) : ∀ i, ∃ m, (dc *ᵥ x) i = x 0 + 4 * m := by
  have hw : ∀ k, ∃ w, x k = v0 k + 2 * w := by
    intro k
    have h := congrFun hx k
    simp only [red] at h
    obtain ⟨w, hw⟩ := (ZMod.intCast_eq_intCast_iff_dvd_sub (v0 k) (x k) 2).1 h.symm
    exact ⟨w, by push_cast at hw; linarith⟩
  choose w hw using hw
  have hx' : x = v0 + (2 : ℤ) • w := by
    funext k; simp [hw k]
  intro i
  have h0 : x 0 = 2 * w 0 := by rw [hw 0, v0_zero, zero_add]
  have hdc : (dc *ᵥ w) i = w 0 + 2 * (dcK *ᵥ w) i := by
    simp only [mulVec, dotProduct, dc_split, add_mul, Finset.sum_add_distrib, ite_mul, one_mul,
      zero_mul, Finset.sum_ite_eq', Finset.mem_univ, if_true, Finset.mul_sum, mul_assoc]
  have hv0 : (dc *ᵥ v0) i = 4 * (if i = 0 then 1 else 0) := by
    rw [dc_v0]; fin_cases i <;> simp
  refine ⟨(if i = 0 then 1 else 0) + (dcK *ᵥ w) i, ?_⟩
  rw [hx', mulVec_add, mulVec_smul, Pi.add_apply, Pi.smul_apply, smul_eq_mul, hdc, hv0]
  simp only [Pi.add_apply, Pi.smul_apply, smul_eq_mul, v0_zero]
  ring

lemma sq_ge_four (t : ℤ) (ht : t % 2 = 1) : 4 ≤ (2 * t) * (2 * t) := by
  have : t ≠ 0 := by omega
  rcases lt_or_gt_of_ne this with h | h <;> nlinarith

/-- **The norm-4 vectors in the class of `v0 = 2e₁` are exactly `±2e_j`.** -/
theorem norm4_class (x : Fin 8 → ℤ) (hx : red x = red v0) (hn : x ⬝ᵥ (E8 *ᵥ x) = 4) :
    ∃ j, x = fr j ∨ x = -fr j := by
  set z := dc *ᵥ x with hz
  have hzz : z ⬝ᵥ z = 16 := by rw [hz, norm_dc, hn]; norm_num
  choose m hm using dc_congr x hx
  have hw : ∃ w, x 0 = 2 * w := by
    have h := congrFun hx 0
    simp only [red, v0_zero, Int.cast_zero] at h
    obtain ⟨w, hw⟩ := (ZMod.intCast_zmod_eq_zero_iff_dvd (x 0) 2).1 h
    exact ⟨w, by exact_mod_cast hw⟩
  obtain ⟨w, hw⟩ := hw
  have hsum : z ⬝ᵥ z = ∑ i, z i * z i := rfl
  rcases Int.emod_two_eq_zero_or_one w with hw2 | hw2
  · obtain ⟨u, hu⟩ : ∃ u, w = 2 * u := ⟨w / 2, by omega⟩
    set n : Fin 8 → ℤ := fun i => u + m i with hn_def
    have hzn : ∀ i, z i = 4 * n i := by
      intro i; rw [hz, hm i, hw, hu]; simp only [hn_def]; ring
    have hn1 : ∑ i, n i * n i = 1 := by
      have : ∑ i, z i * z i = 16 * ∑ i, n i * n i := by
        rw [Finset.mul_sum]
        exact Finset.sum_congr rfl (fun i _ => by rw [hzn i]; ring)
      rw [← hsum, hzz] at this
      omega
    obtain ⟨j, hj⟩ := sum_sq_eq_one n hn1
    refine ⟨j, ?_⟩
    have hdcL : dcL *ᵥ z = (4 : ℤ) • x := by
      rw [hz, mulVec_mulVec, dcL_mul_dc, smul_mulVec, one_mulVec]
    have hcol : dcL *ᵥ Pi.single j 1 = fr j := by
      funext i; simp [mulVec, dotProduct, Pi.single_apply, fr]
    have hz4 : z = (4 : ℤ) • n := by funext i; simp [hzn i]
    rcases hj with hj | hj
    · left
      rw [hz4, hj, mulVec_smul, hcol] at hdcL
      funext i
      have := congrFun hdcL i
      simp only [Pi.smul_apply, smul_eq_mul] at this
      omega
    · right
      rw [hz4, hj, mulVec_smul, mulVec_neg, hcol] at hdcL
      funext i
      have := congrFun hdcL i
      simp only [Pi.smul_apply, smul_eq_mul, Pi.neg_apply] at this
      simp only [Pi.neg_apply]
      omega
  · exfalso
    have hge : ∀ i, 4 ≤ z i * z i := by
      intro i
      have : z i = 2 * (w + 2 * m i) := by rw [hz, hm i, hw]; ring
      rw [this]
      exact sq_ge_four _ (by omega)
    have : 32 ≤ ∑ i, z i * z i := by
      have := Finset.sum_le_sum (fun i (_ : i ∈ (Finset.univ : Finset (Fin 8))) => hge i)
      simpa using this
    rw [← hsum, hzz] at this
    norm_num at this

/-- An isometry of `E8` fixing the class of `v0` mod 2 is frame-monomial. -/
theorem isFrameMonomial_of_fix (S : Matrix (Fin 8) (Fin 8) ℤ) (hS : Sᵀ * E8 * S = E8)
    (hfix : red (S *ᵥ v0) = red v0) : IsFrameMonomial S := by
  intro i
  apply norm4_class
  · rw [red_mulVec, fr_red, ← red_mulVec, hfix]
  · rw [norm_isometry S hS, fr_norm]

/-! ### The frame reduction -/

/-- Every lifted action on `E8` is conjugate (by a word of at most two reflections) to a
frame-monomial lifted action of the same rank. -/
theorem exists_frame_action_E8 (L : LiftedAction E8Data.G r) :
    ∃ L' : LiftedAction E8Data.G r, ∀ a, IsFrameMonomial (L'.S a) := by
  obtain ⟨v, hv0, hq, hfix⟩ := exists_fixed_sing L
  obtain ⟨n, hn⟩ := exists_bitsV v
  have hw : ∀ g ∈ rt n, g ⬝ᵥ (E8 *ᵥ g) = 2 := rt_norm n
  have hcls : red (wordM (rt n) *ᵥ v0) = v := by
    rw [← applyW_eq, rt_class n (by rw [hn]; exact hv0) (by rw [hn]; exact hq), hn]
  refine ⟨transAction (wordEquiv (rt n) hw) L, fun a => ?_⟩
  apply isFrameMonomial_of_fix
  · exact (transAction (wordEquiv (rt n) hw) L).isometry a
  · change red ((wordInv (rt n) * L.S a * wordM (rt n)) *ᵥ v0) = red v0
    rw [← mulVec_mulVec, ← mulVec_mulVec, red_mulVec, red_mulVec, hcls, hfix a, ← hcls,
      ← red_mulVec, mulVec_mulVec, wordInv_mul (rt n) hw, one_mulVec]

/-- **Frame reduction.** Every lifted action on an even unimodular lattice of rank 8 gives a
lifted action of the same rank on `E8` all of whose matrices are frame-monomial. -/
theorem exists_frame_action (Γ : GramData 8) (L : LiftedAction Γ.G r) :
    ∃ L' : LiftedAction E8Data.G r, ∀ a, IsFrameMonomial (L'.S a) := by
  obtain ⟨P, hP, hdet⟩ := R12.gramData8_equiv_E8_unimodular Γ
  exact exists_frame_action_E8 (transAction (intEquivOfDet (Γ' := E8Data) P hdet hP) L)

/-- **`E8RankBound` reduces to frame-monomial actions on `E8`.** -/
theorem E8RankBound_iff_frame : R14.E8RankBound ↔
    ∀ (r : ℕ) (L : LiftedAction E8Data.G r), (∀ a, IsFrameMonomial (L.S a)) → r ≤ 9 := by
  constructor
  · intro hB r L _
    exact hB r E8Data ⟨L⟩
  · intro h r Γ ⟨L⟩
    obtain ⟨L', hL'⟩ := exists_frame_action Γ L
    exact h r L' hL'

/-- **The image condition for frame-monomial actions.** `E8RankBound` holds iff
`|rowFix L| · |image| ≤ 2^9` for every frame-monomial lifted action on `E8`. -/
theorem E8RankBound_iff_frame_image : R14.E8RankBound ↔
    ∀ (r : ℕ) (L : LiftedAction E8Data.G r), (∀ a, IsFrameMonomial (L.S a)) →
      Nat.card (rowFix L) * Nat.card (Set.range L.S) ≤ 2 ^ 9 := by
  constructor
  · intro hB r L _
    exact E8RankBound_iff.1 hB r E8Data L
  · intro h
    apply E8RankBound_iff_frame.2
    intro r L hL
    have h1 := two_pow_le_rowFix_mul_image L
    exact (Nat.pow_le_pow_iff_right (by norm_num)).1 (h1.trans (h r L hL))

end R17
end B905.LatticeL
