import B905L_R39_A1Data

/-!
# Round 39 (part 2): the Niemeier lattice `N(A1²⁴) = Λ(Golay)`

`Λ = {x/√2 : x ∈ ℤ²⁴, x mod 2 ∈ C}` with `C` the extended binary Golay code, given in standard
form `[I₁₂ | A]` (`golayMask j` is row `j` of `A`, as a bit mask).

* `a1B`: the basis (columns) in *scaled coordinates* `z = √2·v ∈ ℤ²⁴`: the 12 generator rows
  `g_j = e_j + A_j` and `2e_{12}, …, 2e_{23}`.  It is lower triangular with `det = 2¹²`.
* `a1G`: its Gram matrix, `a1Bᵀ a1B = 2 • a1G`; `A1_24 : GramData 24`.
* `golay_minWeight`: the code `C` has minimum weight 8 (checked by `decide +kernel` on all
  `2¹²` messages).
* `a1F k`: the frame vector with scaled coordinates `2e_k` (the root `√2 e_k`, norm 2).
* `a1_norm_two_iff`: **the norm-2 vectors of `N(A1²⁴)` are exactly the 48 roots `±a1F k`.**
* `a1_isometry_monomial`: hence every integral isometry is a **signed permutation of the frame**:
  `S (a1F k) = ± a1F k'`; `a1_lifted_monomial`: in particular for every lifted action.
* `a1Sign σ`: the diagonal sign change `z ↦ ε_σ z` in lattice coordinates; `a1Sign_isometry`:
  **every** sign change `σ ∈ F₂²⁴` is an isometry of `N(A1²⁴)` (since `-x ≡ x (mod 2)`).
-/

open Matrix

namespace B905.LatticeL
namespace R39

open R20

theorem a1G_det : a1G.det = 1 := by
  have h := congrArg det a1_gram_eq
  rw [det_mul, det_transpose, det_smul, a1B_det, Fintype.card_fin] at h
  have h2 : (2 : ℤ) ^ 24 * a1G.det = 2 ^ 24 * 1 := by rw [← h]; norm_num
  exact mul_left_cancel₀ (by norm_num) h2

theorem a1B_inj (x : Fin 24 → ℤ) (h : a1B *ᵥ x = 0) : x = 0 := by
  have h1 : a1B.adjugate *ᵥ (a1B *ᵥ x) = (2 ^ 12 : ℤ) • x := by
    rw [mulVec_mulVec, adjugate_mul, a1B_det, smul_mulVec, one_mulVec]
  rw [h, mulVec_zero] at h1
  funext i
  have := congrFun h1 i
  simp at this
  simpa using this

/-- Scaled coordinates turn the form into twice the standard dot product. -/
theorem a1_z_dot (x y : Fin 24 → ℤ) :
    (a1B *ᵥ x) ⬝ᵥ (a1B *ᵥ y) = 2 * (x ⬝ᵥ (a1G *ᵥ y)) := by
  have : x ⬝ᵥ ((a1Bᵀ * a1B) *ᵥ y) = (a1B *ᵥ x) ⬝ᵥ (a1B *ᵥ y) := by
    rw [← mulVec_mulVec, dotProduct_mulVec, vecMul_transpose]
  rw [← this, a1_gram_eq, smul_mulVec, dotProduct_smul, smul_eq_mul]

theorem a1G_posDef (x : Fin 24 → ℤ) (hx : x ≠ 0) : 0 < x ⬝ᵥ (a1G *ᵥ x) := by
  have h := a1_z_dot x x
  have hne : a1B *ᵥ x ≠ 0 := fun h0 => hx (a1B_inj x h0)
  have : 0 < (a1B *ᵥ x) ⬝ᵥ (a1B *ᵥ x) := by
    have h0 : 0 ≤ (a1B *ᵥ x) ⬝ᵥ (a1B *ᵥ x) :=
      Finset.sum_nonneg (fun i _ => mul_self_nonneg _)
    rcases h0.lt_or_eq with h1 | h1
    · exact h1
    · exact absurd (dotProduct_self_eq_zero.1 h1.symm) hne
  omega

/-- **`N(A1²⁴)`** (Construction A of the extended Golay code) as a `GramData 24`. -/
def A1_24 : GramData 24 where
  G := a1G
  symm := a1G_symm
  posDef := a1G_posDef
  evenDiag := a1G_even
  det_one := a1G_det

/-! ### The Golay code and its minimum weight -/

/-- **Minimum weight 8** of the extended Golay code. -/
theorem golay_minWeight (v : Fin 12 → ZMod 2) (hv : v ≠ 0) :
    8 ≤ (Finset.univ.filter (fun i => cw v i ≠ 0)).card := by
  have e : v = ![v 0, v 1, v 2, v 3, v 4, v 5, v 6, v 7, v 8, v 9, v 10, v 11] := by
    funext j; fin_cases j <;> rfl
  rw [e] at hv ⊢
  exact golay_minWeight' _ _ _ _ _ _ _ _ _ _ _ _ hv

/-- The scaled coordinates of a lattice vector reduce mod 2 to a Golay codeword. -/
lemma z_mod_two (x : Fin 24 → ℤ) (i : Fin 24) :
    (((a1B *ᵥ x) i : ℤ) : ZMod 2) = cw (fun j => (x (Fin.castAdd 12 j) : ZMod 2)) i := by
  have hsplit : (a1B *ᵥ x) i = ∑ j : Fin 12, a1B i (Fin.castAdd 12 j) *
      x (Fin.castAdd 12 j) + ∑ j : Fin 12, a1B i (Fin.natAdd 12 j) * x (Fin.natAdd 12 j) := by
    simp only [mulVec, dotProduct]
    exact Fin.sum_univ_add (fun k : Fin (12 + 12) => a1B i k * x k)
  have hev := a1B_right_even i
  rw [hsplit, Int.cast_add, cw]
  have h0 : ((∑ j : Fin 12, a1B i (Fin.natAdd 12 j) * x (Fin.natAdd 12 j) : ℤ) : ZMod 2) = 0 := by
    rw [Int.cast_sum]
    refine Finset.sum_eq_zero (fun j _ => ?_)
    obtain ⟨k, hk⟩ := hev j
    rw [hk, Int.cast_mul, Int.cast_mul]
    have : ((2 : ℤ) : ZMod 2) = 0 := by decide
    rw [this, zero_mul, zero_mul]
  rw [h0, add_zero, Int.cast_sum]
  simp only [Int.cast_mul]

/-! ### Roots and the frame -/

theorem a1F_norm (k : Fin 24) : a1F k ⬝ᵥ (a1G *ᵥ a1F k) = 2 := by
  have h := a1_z_dot (a1F k) (a1F k)
  rw [a1F_z] at h
  have h2 : ((2 : ℤ) • eZ k) ⬝ᵥ ((2 : ℤ) • eZ k) = 4 := by
    revert k; decide +kernel
  omega

/-- A vector of `ℤ²⁴` with all coordinates even and squared length 4 is `±2 e_k`. -/
lemma even_norm_four (z : Fin 24 → ℤ) (hz : ∀ i, 2 ∣ z i) (hn : z ⬝ᵥ z = 4) :
    ∃ k : Fin 24, z = (2 : ℤ) • eZ k ∨ z = -((2 : ℤ) • eZ k) := by
  choose w hw using hz
  have hzw : z = (2 : ℤ) • w := funext fun i => by rw [hw i, Pi.smul_apply, smul_eq_mul]
  have hw1 : w ⬝ᵥ w = 1 := by
    rw [hzw, dotProduct_smul, smul_dotProduct] at hn
    simp only [smul_eq_mul] at hn
    omega
  -- a sum of squares equal to 1 has exactly one nonzero term, equal to ±1
  have hsq : ∀ i, 0 ≤ w i * w i := fun i => mul_self_nonneg _
  have hle : ∀ i, w i * w i ≤ 1 := by
    intro i
    have := Finset.single_le_sum (f := fun j => w j * w j) (fun j _ => hsq j) (Finset.mem_univ i)
    simp only [dotProduct] at hw1
    linarith
  obtain ⟨k, hk⟩ : ∃ k, w k ≠ 0 := by
    by_contra hall
    push_neg at hall
    simp [dotProduct, hall] at hw1
  have hk1 : w k * w k = 1 := by
    have := hle k
    have h0 : 0 < w k * w k := mul_self_pos.2 hk
    omega
  have hrest : ∀ i, i ≠ k → w i = 0 := by
    intro i hi
    have hsum : w ⬝ᵥ w = w k * w k + ∑ j ∈ Finset.univ.erase k, w j * w j := by
      simp only [dotProduct]
      rw [← Finset.add_sum_erase _ _ (Finset.mem_univ k)]
    have hnn : 0 ≤ ∑ j ∈ Finset.univ.erase k, w j * w j := Finset.sum_nonneg (fun j _ => hsq j)
    have hi' := Finset.single_le_sum (f := fun j => w j * w j) (fun j _ => hsq j)
      (Finset.mem_erase.2 ⟨hi, Finset.mem_univ i⟩)
    have : w i * w i = 0 := by (try simp only at hi'); linarith [hsq i]
    exact zero_eq_mul_self.1 this.symm
  have hk' : w k = 1 ∨ w k = -1 := by
    have : (w k - 1) * (w k + 1) = 0 := by ring_nf; linarith
    rcases mul_eq_zero.1 this with h | h
    · left; linarith
    · right; linarith
  refine ⟨k, ?_⟩
  rcases hk' with h | h
  · left
    rw [hzw]
    funext i
    simp only [Pi.smul_apply, smul_eq_mul, eZ]
    by_cases hi : i = k
    · subst hi; rw [h, if_pos rfl]
    · rw [hrest i hi, if_neg hi]
  · right
    rw [hzw]
    funext i
    simp only [Pi.smul_apply, Pi.neg_apply, smul_eq_mul, eZ]
    by_cases hi : i = k
    · subst hi; rw [h, if_pos rfl]; ring
    · rw [hrest i hi, if_neg hi]; ring

/-- **The norm-2 vectors of `N(A1²⁴)` are exactly the 48 roots `±a1F k`.** -/
theorem a1_norm_two_iff (x : Fin 24 → ℤ) :
    x ⬝ᵥ (a1G *ᵥ x) = 2 ↔ ∃ k : Fin 24, x = a1F k ∨ x = -a1F k := by
  constructor
  · intro hx
    set z := a1B *ᵥ x with hzdef
    have hz4 : z ⬝ᵥ z = 4 := by rw [hzdef, a1_z_dot, hx]; norm_num
    -- all coordinates of `z` are even
    have hev : ∀ i, 2 ∣ z i := by
      by_contra hne
      push_neg at hne
      set v : Fin 12 → ZMod 2 := fun j => (x (Fin.castAdd 12 j) : ZMod 2) with hv
      have hv0 : v ≠ 0 := by
        intro h0
        obtain ⟨i, hi⟩ := hne
        apply hi
        have := z_mod_two x i
        rw [← hv, h0] at this
        have h2 : ((z i : ℤ) : ZMod 2) = 0 := by
          rw [this]; simp only [cw, Pi.zero_apply, mul_zero, Finset.sum_const_zero]
        exact (ZMod.intCast_zmod_eq_zero_iff_dvd _ 2).1 h2
      have h8 := golay_minWeight v hv0
      have hodd : ∀ i, cw v i ≠ 0 → 1 ≤ z i * z i := by
        intro i hi
        have h1 := z_mod_two x i
        rw [← hv] at h1
        have hz0 : z i ≠ 0 := by
          intro h0
          apply hi
          rw [← h1]
          rw [← hzdef, h0, Int.cast_zero]
        rcases lt_or_gt_of_ne hz0 with h | h <;> nlinarith
      have hsum : ((Finset.univ.filter (fun i => cw v i ≠ 0)).card : ℤ) ≤ z ⬝ᵥ z := by
        calc ((Finset.univ.filter (fun i => cw v i ≠ 0)).card : ℤ)
            = ∑ i ∈ Finset.univ.filter (fun i => cw v i ≠ 0), (1 : ℤ) := by
              rw [Finset.sum_const, nsmul_eq_mul, mul_one]
          _ ≤ ∑ i ∈ Finset.univ.filter (fun i => cw v i ≠ 0), z i * z i :=
              Finset.sum_le_sum (fun i hi => hodd i (Finset.mem_filter.1 hi).2)
          _ ≤ ∑ i, z i * z i :=
              Finset.sum_le_sum_of_subset_of_nonneg (Finset.filter_subset _ _)
                (fun i _ _ => mul_self_nonneg _)
          _ = z ⬝ᵥ z := rfl
      have h8' : ((8 : ℕ) : ℤ) ≤ ((Finset.univ.filter (fun i => cw v i ≠ 0)).card : ℤ) :=
        Nat.cast_le.2 h8
      rw [Nat.cast_ofNat] at h8'
      linarith
    obtain ⟨k, hk⟩ := even_norm_four z hev hz4
    refine ⟨k, ?_⟩
    rcases hk with h | h
    · left
      apply eq_of_sub_eq_zero
      apply a1B_inj
      rw [mulVec_sub, ← hzdef, h, a1F_z, sub_self]
    · right
      apply eq_of_sub_eq_zero
      apply a1B_inj
      rw [mulVec_sub, mulVec_neg, ← hzdef, h, a1F_z, sub_self]
  · rintro ⟨k, h | h⟩
    · rw [h, a1F_norm]
    · rw [h, mulVec_neg, dotProduct_neg, neg_dotProduct, neg_neg, a1F_norm]

/-- **Monomiality.**  Every integral isometry of `N(A1²⁴)` maps each frame vector (root) to a
frame vector up to sign: it is a signed permutation of the frame `{±√2 e_k}`. -/
theorem a1_isometry_monomial (S : Matrix (Fin 24) (Fin 24) ℤ) (hS : Sᵀ * a1G * S = a1G)
    (k : Fin 24) : ∃ k' : Fin 24, S *ᵥ a1F k = a1F k' ∨ S *ᵥ a1F k = -a1F k' := by
  apply (a1_norm_two_iff _).1
  rw [R38.isometry_dot hS, a1F_norm]

/-- **Every lifted action on `N(A1²⁴)` is frame-monomial**: each `S a` maps every root `a1F k`
to `± a1F k'`. -/
theorem a1_lifted_monomial {r : ℕ} (L : LiftedAction A1_24.G r) (a : Fin r → ZMod 2)
    (k : Fin 24) : ∃ k' : Fin 24, L.S a *ᵥ a1F k = a1F k' ∨ L.S a *ᵥ a1F k = -a1F k' :=
  a1_isometry_monomial (L.S a) (L.isometry a) k

/-! ### Sign changes -/

/-- The contribution of the bit `σ_m` to a sign change, in lattice coordinates. -/
def signE (m : Fin 24) : Matrix (Fin 24) (Fin 24) ℤ := Matrix.of fun i j =>
  if i = j then (if i = m then -2 else 0)
  else if j.val < 12 ∧ 12 ≤ i.val then
    golayBit j.val (i.val - 12) * ((if j = m then 1 else 0) - (if i = m then 1 else 0))
  else 0

/-- The contribution of `σ_m` in scaled coordinates: `diag(-2 e_m)`. -/
def signD (m : Fin 24) : Matrix (Fin 24) (Fin 24) ℤ :=
  Matrix.diagonal fun i => if i = m then -2 else 0

theorem signE_z_0 : a1B * signE 0 = signD 0 * a1B := by decide +kernel

theorem signE_z_1 : a1B * signE 1 = signD 1 * a1B := by decide +kernel

theorem signE_z_2 : a1B * signE 2 = signD 2 * a1B := by decide +kernel

theorem signE_z_3 : a1B * signE 3 = signD 3 * a1B := by decide +kernel

theorem signE_z_4 : a1B * signE 4 = signD 4 * a1B := by decide +kernel

theorem signE_z_5 : a1B * signE 5 = signD 5 * a1B := by decide +kernel

theorem signE_z_6 : a1B * signE 6 = signD 6 * a1B := by decide +kernel

theorem signE_z_7 : a1B * signE 7 = signD 7 * a1B := by decide +kernel

theorem signE_z_8 : a1B * signE 8 = signD 8 * a1B := by decide +kernel

theorem signE_z_9 : a1B * signE 9 = signD 9 * a1B := by decide +kernel

theorem signE_z_10 : a1B * signE 10 = signD 10 * a1B := by decide +kernel

theorem signE_z_11 : a1B * signE 11 = signD 11 * a1B := by decide +kernel

theorem signE_z_12 : a1B * signE 12 = signD 12 * a1B := by decide +kernel

theorem signE_z_13 : a1B * signE 13 = signD 13 * a1B := by decide +kernel

theorem signE_z_14 : a1B * signE 14 = signD 14 * a1B := by decide +kernel

theorem signE_z_15 : a1B * signE 15 = signD 15 * a1B := by decide +kernel

theorem signE_z_16 : a1B * signE 16 = signD 16 * a1B := by decide +kernel

theorem signE_z_17 : a1B * signE 17 = signD 17 * a1B := by decide +kernel

theorem signE_z_18 : a1B * signE 18 = signD 18 * a1B := by decide +kernel

theorem signE_z_19 : a1B * signE 19 = signD 19 * a1B := by decide +kernel

theorem signE_z_20 : a1B * signE 20 = signD 20 * a1B := by decide +kernel

theorem signE_z_21 : a1B * signE 21 = signD 21 * a1B := by decide +kernel

theorem signE_z_22 : a1B * signE 22 = signD 22 * a1B := by decide +kernel

theorem signE_z_23 : a1B * signE 23 = signD 23 * a1B := by decide +kernel

theorem signE_z : ∀ m : Fin 24, a1B * signE m = signD m * a1B := by
  intro m
  fin_cases m
  · exact signE_z_0
  · exact signE_z_1
  · exact signE_z_2
  · exact signE_z_3
  · exact signE_z_4
  · exact signE_z_5
  · exact signE_z_6
  · exact signE_z_7
  · exact signE_z_8
  · exact signE_z_9
  · exact signE_z_10
  · exact signE_z_11
  · exact signE_z_12
  · exact signE_z_13
  · exact signE_z_14
  · exact signE_z_15
  · exact signE_z_16
  · exact signE_z_17
  · exact signE_z_18
  · exact signE_z_19
  · exact signE_z_20
  · exact signE_z_21
  · exact signE_z_22
  · exact signE_z_23

/-- **The sign change** `z ↦ ε_σ z` (scaled coordinates), written in lattice coordinates:
`a1Sign σ = 1 + ∑_m σ_m · signE m`, so that `a1B · a1Sign σ = diag(1 - 2σ) · a1B`. -/
def a1Sign (σ : Fin 24 → ZMod 2) : Matrix (Fin 24) (Fin 24) ℤ :=
  1 + ∑ m, (((σ m).val : ℕ) : ℤ) • signE m

/-- The diagonal sign matrix `diag(ε_σ)`, `ε_i = 1 - 2σ_i`. -/
def sgnDiag (σ : Fin 24 → ZMod 2) : Matrix (Fin 24) (Fin 24) ℤ :=
  Matrix.diagonal fun i => 1 - 2 * (((σ i).val : ℕ) : ℤ)

lemma sgnDiag_eq (σ : Fin 24 → ZMod 2) :
    sgnDiag σ = 1 + ∑ m, (((σ m).val : ℕ) : ℤ) • signD m := by
  ext i j
  simp only [sgnDiag, signD, Matrix.add_apply, Matrix.sum_apply, Matrix.smul_apply,
    Matrix.diagonal_apply, Matrix.one_apply, smul_eq_mul]
  by_cases hij : i = j
  · subst hij
    simp only [if_true]
    rw [Fintype.sum_eq_single i (fun m hm => by rw [if_neg (Ne.symm hm), mul_zero])]
    rw [if_pos rfl]; ring
  · simp [hij]

/-- **In scaled coordinates the sign change is diagonal.** -/
theorem a1Sign_z (σ : Fin 24 → ZMod 2) : a1B * a1Sign σ = sgnDiag σ * a1B := by
  rw [a1Sign, sgnDiag_eq, Matrix.mul_add, Matrix.add_mul, Matrix.mul_one, Matrix.one_mul,
    Matrix.mul_sum, Matrix.sum_mul]
  congr 1
  refine Finset.sum_congr rfl (fun m _ => ?_)
  rw [Matrix.mul_smul, Matrix.smul_mul, signE_z]

lemma sgnDiag_sq (σ : Fin 24 → ZMod 2) : (sgnDiag σ)ᵀ * sgnDiag σ = 1 := by
  rw [sgnDiag, Matrix.diagonal_transpose, Matrix.diagonal_mul_diagonal, ← Matrix.diagonal_one]
  congr 1
  funext i
  rcases zmod2_eq_zero_or_one (σ i) with h | h <;> rw [h] <;> decide

/-- **Every sign change is an isometry of `N(A1²⁴)`** (all `2²⁴` of them; this uses only
`-x ≡ x (mod 2)`). -/
theorem a1Sign_isometry (σ : Fin 24 → ZMod 2) : (a1Sign σ)ᵀ * a1G * a1Sign σ = a1G := by
  have h2 : (2 : ℤ) • ((a1Sign σ)ᵀ * a1G * a1Sign σ) = (2 : ℤ) • a1G := by
    rw [← a1_gram_eq]
    calc (2 : ℤ) • ((a1Sign σ)ᵀ * a1G * a1Sign σ)
        = (a1Sign σ)ᵀ * ((2 : ℤ) • a1G) * a1Sign σ := by
          rw [Matrix.mul_smul, Matrix.smul_mul]
      _ = (a1B * a1Sign σ)ᵀ * (a1B * a1Sign σ) := by
          rw [← a1_gram_eq, Matrix.transpose_mul]; simp only [Matrix.mul_assoc]
      _ = a1Bᵀ * ((sgnDiag σ)ᵀ * sgnDiag σ) * a1B := by
          rw [a1Sign_z, Matrix.transpose_mul]; simp only [Matrix.mul_assoc]
      _ = a1Bᵀ * a1B := by rw [sgnDiag_sq, Matrix.mul_one]
  ext i j
  have := congrFun (congrFun h2 i) j
  simp only [Matrix.smul_apply, smul_eq_mul] at this
  omega

end R39
end B905.LatticeL
