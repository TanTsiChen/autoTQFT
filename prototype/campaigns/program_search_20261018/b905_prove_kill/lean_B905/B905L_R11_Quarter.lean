import B905L_R10_E8

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 11 (part 1): the type-zero quantity is always divisible by `4`

For every element `a` of a lifted action, the rational number
`c − d_a + 2 b_aᵀ H_a⁻¹ b_a` of Statement L is an integer divisible by `4` (when `4 ∣ c`); type
zero asks for divisibility by `8`. In VOA language: every order-2 lift has `ρ ∈ ¼ℤ`.

The proof is a van der Blij type argument:
* `A = 2H⁻¹` is integral and the bit vector `b` is characteristic for `A` (`CharVec`);
* padding `A` by an identity block `I_j` makes the characteristic norm divisible by `4`;
* the even sublattice of the padded lattice is a 2-elementary even lattice whose dual norms are
  integral (`DualPair`), so Milgram's theorem (`four_dvd_rank_of_posDef`) gives `4 ∣ d + j`.

Main results: `four_dvd_card_of_char` (core), `charNorm_mod_four` (van der Blij mod 4 for
lattices `Λ` with `Λ*(2)` even), `exists_twoInv` (`2H_a⁻¹` is integral, symmetric, positive
definite, and `b_a` is characteristic), `typeZero_iff_int` (type zero as an integer congruence),
and `typeZero_quantity_mod_four`.
-/

open Matrix

namespace B905.LatticeL
namespace R11

open K11 R8

section Outer
variable {n : ℕ}

/-- The outer product `x yᵀ`. -/
def op (x y : Fin n → ℤ) : Matrix (Fin n) (Fin n) ℤ := Matrix.of fun i j => x i * y j

lemma op_apply (x y : Fin n → ℤ) (i j : Fin n) : op x y i j = x i * y j := rfl

lemma op_mul_op (x y z w : Fin n → ℤ) : op x y * op z w = (y ⬝ᵥ z) • op x w := by
  ext i j
  simp only [Matrix.mul_apply, op_apply, Matrix.smul_apply, smul_eq_mul, dotProduct,
    Finset.sum_mul]
  exact Finset.sum_congr rfl (fun k _ => by ring)

lemma mul_op (M : Matrix (Fin n) (Fin n) ℤ) (x y : Fin n → ℤ) : M * op x y = op (M *ᵥ x) y := by
  ext i j
  simp only [Matrix.mul_apply, op_apply, Matrix.mulVec, dotProduct, Finset.sum_mul]
  exact Finset.sum_congr rfl (fun k _ => by ring)

lemma op_mul (M : Matrix (Fin n) (Fin n) ℤ) (x y : Fin n → ℤ) : op x y * M = op x (Mᵀ *ᵥ y) := by
  ext i j
  simp only [Matrix.mul_apply, op_apply, Matrix.mulVec, dotProduct, Matrix.transpose_apply,
    Finset.mul_sum]
  exact Finset.sum_congr rfl (fun k _ => by ring)

lemma op_transpose (x y : Fin n → ℤ) : (op x y)ᵀ = op y x := by
  ext i j; simp only [Matrix.transpose_apply, op_apply]; ring

lemma op_sub_right (x y z : Fin n → ℤ) : op x (y - z) = op x y - op x z := by
  ext i j; simp only [op_apply, Matrix.sub_apply, Pi.sub_apply]; ring

lemma op_sub_left (x y z : Fin n → ℤ) : op (x - y) z = op x z - op y z := by
  ext i j; simp only [op_apply, Matrix.sub_apply, Pi.sub_apply]; ring

lemma op_smul_right (k : ℤ) (x y : Fin n → ℤ) : op x (k • y) = k • op x y := by
  ext i j; simp only [op_apply, Matrix.smul_apply, Pi.smul_apply, smul_eq_mul]; ring

lemma op_smul_left (k : ℤ) (x y : Fin n → ℤ) : op (k • x) y = k • op x y := by
  ext i j; simp only [op_apply, Matrix.smul_apply, Pi.smul_apply, smul_eq_mul]; ring

lemma op_mulVec (x y z : Fin n → ℤ) : op x y *ᵥ z = (y ⬝ᵥ z) • x := by
  funext i
  simp only [Matrix.mulVec, dotProduct, op_apply, Pi.smul_apply, smul_eq_mul, Finset.sum_mul]
  exact Finset.sum_congr rfl (fun k _ => by ring)

lemma dot_mulVec_symm (A : Matrix (Fin n) (Fin n) ℤ) (hA : Aᵀ = A) (x y : Fin n → ℤ) :
    x ⬝ᵥ (A *ᵥ y) = y ⬝ᵥ (A *ᵥ x) := by
  rw [Matrix.dotProduct_mulVec, ← Matrix.mulVec_transpose, hA, dotProduct_comm]

lemma transpose_mul_mul_diag {m : ℕ} (B : Matrix (Fin m) (Fin n) ℤ) (A : Matrix (Fin m) (Fin m) ℤ)
    (i : Fin n) :
    (Bᵀ * A * B) i i = (B *ᵥ Pi.single i 1) ⬝ᵥ (A *ᵥ (B *ᵥ Pi.single i 1)) := by
  rw [mulVec_single_one_eq]
  simp only [Matrix.mul_apply, Matrix.transpose_apply, dotProduct, mulVec, Finset.sum_mul,
    Finset.mul_sum]
  rw [Finset.sum_comm]
  exact Finset.sum_congr rfl (fun k _ => Finset.sum_congr rfl (fun l _ => by ring))

end Outer

/-! ### The core: padding by a unit vector and Milgram's `4 ∣ rank` -/

section Core
variable {n : ℕ}

/-- **Core lemma.** Let `A` be a symmetric positive definite integral matrix with `D = 2A⁻¹`
integral, symmetric and with even diagonal. Suppose the basis vector `e_{i₀}` is a unit vector
orthogonal to the others (`A e_{i₀} = e_{i₀}`), and `γ` is characteristic for `A` with
`γ_{i₀} = 1` and `4 ∣ γᵀAγ`. Then `4 ∣ n`.

Proof: the even sublattice `{x : γᵀAx even}` has basis `B = 1 − e fᵀ + 2 e eᵀ` (`f = Aγ`);
its Gram matrix `H' = BᵀAB` and `A' = D − e vᵀ − v eᵀ + (γᵀAγ/2) e eᵀ` (`v = 2e − γ`) form a
`DualPair`, and Milgram's theorem applies. -/
theorem four_dvd_card_of_char (A D : Matrix (Fin n) (Fin n) ℤ) (hA : Aᵀ = A)
    (hpos : ∀ x : Fin n → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (A *ᵥ x)) (hD : Dᵀ = D)
    (hDe : ∀ i, 2 ∣ D i i) (hAD : A * D = (2 : ℤ) • 1) (i0 : Fin n)
    (hAE : A *ᵥ Pi.single i0 1 = Pi.single i0 1) (γ : Fin n → ℤ)
    (hchar : ∀ x, 2 ∣ x ⬝ᵥ (A *ᵥ x) + γ ⬝ᵥ (A *ᵥ x)) (hγ : γ i0 = 1) (q : ℤ)
    (hq : γ ⬝ᵥ (A *ᵥ γ) = 4 * q) : 4 ∣ n := by
  set E : Fin n → ℤ := Pi.single i0 1 with hEdef
  set f : Fin n → ℤ := A *ᵥ γ with hfdef
  have hEdot : ∀ w : Fin n → ℤ, E ⬝ᵥ w = w i0 := by
    intro w; simp [hEdef, dotProduct, Pi.single_apply]
  have hdotE : ∀ w : Fin n → ℤ, w ⬝ᵥ E = w i0 := by
    intro w; rw [dotProduct_comm, hEdot]
  have hEE : E ⬝ᵥ E = 1 := by rw [hEdot]; simp [hEdef]
  have hfE : f ⬝ᵥ E = 1 := by
    rw [hfdef, dotProduct_comm, dot_mulVec_symm A hA, hAE, hdotE, hγ]
  have hEf : E ⬝ᵥ f = 1 := by rw [dotProduct_comm, hfE]
  have hγE : γ ⬝ᵥ E = 1 := by rw [hdotE, hγ]
  have hEγ : E ⬝ᵥ γ = 1 := by rw [hEdot, hγ]
  have hγf : γ ⬝ᵥ f = 4 * q := hq
  have hDA : D * A = (2 : ℤ) • 1 := by
    have h := congrArg Matrix.transpose hAD
    rwa [Matrix.transpose_mul, hA, hD, Matrix.transpose_smul, Matrix.transpose_one] at h
  have hDE : D *ᵥ E = (2 : ℤ) • E := by
    conv_lhs => rw [← hAE]
    rw [Matrix.mulVec_mulVec, hDA, Matrix.smul_mulVec, Matrix.one_mulVec]
  have hDf : D *ᵥ f = (2 : ℤ) • γ := by
    rw [hfdef, Matrix.mulVec_mulVec, hDA, Matrix.smul_mulVec, Matrix.one_mulVec]
  set u : Fin n → ℤ := (2 : ℤ) • E - f with hudef
  set v : Fin n → ℤ := (2 : ℤ) • E - γ with hvdef
  have hDu : D *ᵥ u = (2 : ℤ) • v := by
    rw [hudef, hvdef, Matrix.mulVec_sub, Matrix.mulVec_smul, hDE, hDf, smul_sub, smul_smul]
  have hvu : v ⬝ᵥ u = 4 * q := by
    rw [hudef, hvdef, sub_dotProduct, dotProduct_sub, dotProduct_sub, smul_dotProduct,
      dotProduct_smul, dotProduct_smul, smul_dotProduct, hEE, hEf, hγE, hγf]
    simp only [smul_eq_mul]; ring
  -- the basis of the even sublattice and its "half inverse"
  set B : Matrix (Fin n) (Fin n) ℤ := 1 - op E f + (2 : ℤ) • op E E with hBdef
  set W : Matrix (Fin n) (Fin n) ℤ := (2 : ℤ) • 1 - op E u with hWdef
  have hopEu : op E u = (2 : ℤ) • op E E - op E f := by
    rw [hudef, op_sub_right, op_smul_right]
  have hBW : B * W = (2 : ℤ) • 1 := by
    rw [hBdef, hWdef, hopEu]
    simp only [Matrix.mul_sub, Matrix.sub_mul, Matrix.add_mul, Matrix.mul_smul,
      Matrix.smul_mul, Matrix.one_mul, Matrix.mul_one, op_mul_op, hEE, hfE, one_smul]
    abel
  have hWB : W * B = (2 : ℤ) • 1 := by
    rw [hBdef, hWdef, hopEu]
    simp only [Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_add, Matrix.mul_smul,
      Matrix.smul_mul, Matrix.one_mul, Matrix.mul_one, op_mul_op, hEE, hfE, one_smul]
    abel
  set Ad : Matrix (Fin n) (Fin n) ℤ := D - op E v - op v E + (2 * q) • op E E with hAddef
  have hWD : W * D = (2 : ℤ) • D - (2 : ℤ) • op E v := by
    rw [hWdef, Matrix.sub_mul, Matrix.smul_mul, Matrix.one_mul, op_mul, hD, hDu, op_smul_right]
  have hWt : Wᵀ = (2 : ℤ) • 1 - op u E := by
    rw [hWdef, Matrix.transpose_sub, Matrix.transpose_smul, Matrix.transpose_one, op_transpose]
  have hWDW : W * D * Wᵀ = (4 : ℤ) • Ad := by
    rw [hWD, hWt, hAddef]
    simp only [Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_one,
      mul_op, hDu, op_smul_left, smul_smul, smul_sub, smul_add]
    rw [op_mulVec, hvu, op_smul_left, smul_smul]
    have e : (2 : ℤ) * (4 * q) = 4 * (2 * q) := by ring
    rw [e]
    abel
  set H' : Matrix (Fin n) (Fin n) ℤ := Bᵀ * A * B with hH'def
  have hHA : H' * Ad = (2 : ℤ) • 1 := by
    have h4 : (4 : ℤ) • (H' * Ad) = (4 : ℤ) • ((2 : ℤ) • 1) := by
      rw [← Matrix.mul_smul, ← hWDW, hH'def]
      calc Bᵀ * A * B * (W * D * Wᵀ) = Bᵀ * A * (B * W) * D * Wᵀ := by
            simp only [Matrix.mul_assoc]
        _ = (2 : ℤ) • (Bᵀ * (A * D) * Wᵀ) := by
            rw [hBW]; simp only [Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_one,
              Matrix.mul_assoc]
        _ = (4 : ℤ) • (W * B)ᵀ := by
            rw [hAD, Matrix.transpose_mul]
            simp only [Matrix.mul_smul, Matrix.smul_mul, Matrix.mul_one, smul_smul]
            norm_num
        _ = (4 : ℤ) • ((2 : ℤ) • 1) := by
            rw [hWB, Matrix.transpose_smul, Matrix.transpose_one]
    ext i j
    have := congrFun (congrFun h4 i) j
    simp only [Matrix.smul_apply, smul_eq_mul] at this
    simp only [Matrix.smul_apply, smul_eq_mul]
    omega
  have hH'symm : H'ᵀ = H' := by
    rw [hH'def, Matrix.transpose_mul, Matrix.transpose_mul, Matrix.transpose_transpose, hA,
      Matrix.mul_assoc]
  have hBtf : Bᵀ *ᵥ f = (2 : ℤ) • E := by
    rw [hBdef, Matrix.transpose_add, Matrix.transpose_sub, Matrix.transpose_one,
      Matrix.transpose_smul, op_transpose, op_transpose, Matrix.add_mulVec, Matrix.sub_mulVec,
      Matrix.one_mulVec, Matrix.smul_mulVec, op_mulVec, op_mulVec, hEf, one_smul, sub_self,
      zero_add]
    simp only [one_smul]
  have hH'even : ∀ i, 2 ∣ H' i i := by
    intro i
    rw [hH'def, transpose_mul_mul_diag]
    set x := B *ᵥ Pi.single i 1
    have h1 := hchar x
    have h2 : γ ⬝ᵥ (A *ᵥ x) = 2 * E i := by
      have e1 : γ ⬝ᵥ (A *ᵥ x) = f ⬝ᵥ x := by rw [dot_mulVec_symm A hA, dotProduct_comm]
      have e2 : f ⬝ᵥ x = (Bᵀ *ᵥ f) ⬝ᵥ Pi.single i 1 := by
        rw [Matrix.mulVec_transpose, ← Matrix.dotProduct_mulVec]
      rw [e1, e2, hBtf]
      simp [dotProduct, Pi.single_apply]
    rw [h2] at h1
    have h3 : (2 : ℤ) ∣ 2 * E i := dvd_mul_right 2 _
    exact (Int.dvd_add_left h3).1 h1
  have hAdeven : ∀ i, 2 ∣ Ad i i := by
    intro i
    have hDii0 : D i0 i0 = 2 := by
      have := congrFun hDE i0
      rw [mulVec_single_one_eq] at this
      simpa [hEdef] using this
    simp only [hAddef, Matrix.add_apply, Matrix.sub_apply, Matrix.smul_apply, op_apply,
      smul_eq_mul]
    by_cases hi : i = i0
    · subst hi
      simp only [hvdef, hEdef, Pi.sub_apply, Pi.smul_apply, Pi.single_eq_same, smul_eq_mul, hγ,
        hDii0]
      exact ⟨q, by ring⟩
    · have hEi : E i = 0 := by simp [hEdef, hi]
      rw [hEi]
      simpa using hDe i
  have hBinj : ∀ x : Fin n → ℤ, x ≠ 0 → B *ᵥ x ≠ 0 := by
    intro x hx h0
    apply hx
    have := congrArg (fun y => W *ᵥ y) h0
    simp only [Matrix.mulVec_mulVec, hWB, Matrix.mulVec_zero, Matrix.smul_mulVec,
      Matrix.one_mulVec] at this
    funext k
    have hk := congrFun this k
    simp only [Pi.smul_apply, smul_eq_mul, Pi.zero_apply] at hk
    simp only [Pi.zero_apply]
    omega
  have hH'pos : ∀ x : Fin n → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (H' *ᵥ x) := by
    intro x hx
    have e : x ⬝ᵥ (H' *ᵥ x) = (B *ᵥ x) ⬝ᵥ (A *ᵥ (B *ᵥ x)) := by
      rw [hH'def, ← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec, Matrix.dotProduct_mulVec,
        ← Matrix.mulVec_transpose, Matrix.transpose_transpose]
    rw [e]
    exact hpos _ (hBinj x hx)
  exact B905.Milgram.four_dvd_rank_of_posDef ⟨H', Ad, hH'symm, hH'even, hHA, hAdeven⟩ hH'pos

end Core

/-! ### Padding by an identity block -/

section Pad
variable {d j : ℕ}

lemma dot_append (x1 y1 : Fin d → ℤ) (x2 y2 : Fin j → ℤ) :
    Fin.append x1 x2 ⬝ᵥ Fin.append y1 y2 = x1 ⬝ᵥ y1 + x2 ⬝ᵥ y2 := by
  simp [dotProduct, Fin.sum_univ_add]

lemma blockMat_mulVec_append (A : Matrix (Fin d) (Fin d) ℤ) (B : Matrix (Fin j) (Fin j) ℤ)
    (x1 : Fin d → ℤ) (x2 : Fin j → ℤ) :
    blockMat A B *ᵥ Fin.append x1 x2 = Fin.append (A *ᵥ x1) (B *ᵥ x2) := by
  rw [mulVec_append_of_blockDiag _ (isBlockDiag_blockMat A B), subU_blockMat, subR_blockMat]

lemma blockMat_transpose (A : Matrix (Fin d) (Fin d) ℤ) (B : Matrix (Fin j) (Fin j) ℤ) :
    (blockMat A B)ᵀ = blockMat Aᵀ Bᵀ := by
  ext k l
  refine Fin.addCases (fun i => ?_) (fun i => ?_) k <;>
    refine Fin.addCases (fun i' => ?_) (fun i' => ?_) l <;> simp

lemma blockMat_smul (z : ℤ) (A : Matrix (Fin d) (Fin d) ℤ) (B : Matrix (Fin j) (Fin j) ℤ) :
    blockMat (z • A) (z • B) = z • blockMat A B := by
  ext k l
  refine Fin.addCases (fun i => ?_) (fun i => ?_) k <;>
    refine Fin.addCases (fun i' => ?_) (fun i' => ?_) l <;>
    simp only [blockMat_cc, blockMat_cn, blockMat_nc, blockMat_nn, Matrix.smul_apply,
      smul_eq_mul, mul_zero]

/-- The padded version of `four_dvd_card_of_char`: for `j ≥ 1` with `4 ∣ γᵀAγ + j`, the
lattice `Λ ⊥ ℤ^j` satisfies the hypotheses of the core lemma, so `4 ∣ d + j`. -/
theorem four_dvd_add_of_pad (A H : Matrix (Fin d) (Fin d) ℤ) (hA : Aᵀ = A)
    (hpos : ∀ x : Fin d → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (A *ᵥ x)) (hH : Hᵀ = H) (hHe : ∀ i, 2 ∣ H i i)
    (hAH : A * H = (2 : ℤ) • 1) (γ : Fin d → ℤ)
    (hchar : ∀ x, 2 ∣ x ⬝ᵥ (A *ᵥ x) + γ ⬝ᵥ (A *ᵥ x)) (hj : 0 < j)
    (h4 : (4 : ℤ) ∣ γ ⬝ᵥ (A *ᵥ γ) + j) : 4 ∣ d + j := by
  set A' : Matrix (Fin (d + j)) (Fin (d + j)) ℤ := blockMat A 1 with hA'
  set D' : Matrix (Fin (d + j)) (Fin (d + j)) ℤ := blockMat H ((2 : ℤ) • 1) with hD'
  set γ' : Fin (d + j) → ℤ := Fin.append γ (fun _ => 1) with hγ'
  set i0 : Fin (d + j) := Fin.natAdd d ⟨0, hj⟩ with hi0
  have hquad : ∀ (x1 : Fin d → ℤ) (x2 : Fin j → ℤ),
      Fin.append x1 x2 ⬝ᵥ (A' *ᵥ Fin.append x1 x2) = x1 ⬝ᵥ (A *ᵥ x1) + x2 ⬝ᵥ x2 := by
    intro x1 x2
    rw [hA', blockMat_mulVec_append, dot_append, Matrix.one_mulVec]
  have hA'symm : A'ᵀ = A' := by rw [hA', blockMat_transpose, hA, Matrix.transpose_one]
  have hA'pos : ∀ x : Fin (d + j) → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (A' *ᵥ x) := by
    intro x hx
    rw [append_split x] at hx ⊢
    rw [hquad]
    set x1 : Fin d → ℤ := fun i => x (Fin.castAdd j i)
    set x2 : Fin j → ℤ := fun i => x (Fin.natAdd d i)
    have h2 : 0 ≤ x2 ⬝ᵥ x2 := Finset.sum_nonneg (fun i _ => mul_self_nonneg _)
    by_cases h1 : x1 = 0
    · have hx2 : x2 ≠ 0 := by
        intro h; apply hx; rw [h1, h]; funext k
        refine Fin.addCases (fun i => ?_) (fun i => ?_) k <;> simp
      have : 0 < x2 ⬝ᵥ x2 := by
        obtain ⟨i, hi⟩ := Function.ne_iff.1 hx2
        have hle : x2 i * x2 i ≤ x2 ⬝ᵥ x2 :=
          Finset.single_le_sum (f := fun k => x2 k * x2 k) (fun k _ => mul_self_nonneg _)
            (Finset.mem_univ i)
        have : 0 < x2 i * x2 i := mul_self_pos.2 hi
        linarith
      rw [h1, Matrix.mulVec_zero, dotProduct_zero, zero_add]
      exact this
    · have := hpos x1 h1
      linarith
  have hD'symm : D'ᵀ = D' := by
    rw [hD', blockMat_transpose, hH, Matrix.transpose_smul, Matrix.transpose_one]
  have hD'even : ∀ i, 2 ∣ D' i i := by
    intro k
    refine Fin.addCases (fun i => ?_) (fun i => ?_) k
    · rw [hD', blockMat_cc]; exact hHe i
    · rw [hD', blockMat_nn, Matrix.smul_apply, Matrix.one_apply_eq, smul_eq_mul, mul_one]
  have hA'D' : A' * D' = (2 : ℤ) • 1 := by
    rw [hA', hD', blockMat_mul, hAH, Matrix.one_mul, blockMat_smul, blockMat_one]
  have hA'E : A' *ᵥ Pi.single i0 1 = Pi.single i0 1 := by
    rw [mulVec_single_one_eq]
    funext k
    refine Fin.addCases (fun i => ?_) (fun i => ?_) k
    · have hne : Fin.castAdd j i ≠ i0 := by
        intro h
        have h1 : (Fin.castAdd j i).val = i.val := rfl
        have h2 : (Fin.natAdd d (⟨0, hj⟩ : Fin j)).val = d + 0 := rfl
        have h3 := congrArg Fin.val h
        rw [hi0, h1, h2] at h3
        have := i.isLt
        omega
      rw [hA', hi0, blockMat_cn, Pi.single_apply, if_neg (by rw [← hi0]; exact hne)]
    · rw [hA', hi0, blockMat_nn, Pi.single_apply, Matrix.one_apply]
      by_cases h : i = ⟨0, hj⟩
      · rw [if_pos h, if_pos (by rw [h])]
      · refine (if_neg h).trans (if_neg (fun h' => h (Fin.ext ?_))).symm
        have h3 : d + i.val = d + 0 := congrArg Fin.val h'
        show i.val = 0
        omega
  have hchar' : ∀ x, 2 ∣ x ⬝ᵥ (A' *ᵥ x) + γ' ⬝ᵥ (A' *ᵥ x) := by
    intro x
    rw [append_split x, hquad, hγ', hA', blockMat_mulVec_append, dot_append, Matrix.one_mulVec]
    set x1 : Fin d → ℤ := fun i => x (Fin.castAdd j i)
    set x2 : Fin j → ℤ := fun i => x (Fin.natAdd d i)
    have h1 := hchar x1
    have h2 : 2 ∣ x2 ⬝ᵥ x2 + (fun _ => (1 : ℤ)) ⬝ᵥ x2 := by
      simp only [dotProduct, ← Finset.sum_add_distrib]
      apply Finset.dvd_sum
      intro i _
      have : x2 i * x2 i + 1 * x2 i = x2 i * (x2 i + 1) := by ring
      rw [this]
      exact (Int.even_mul_succ_self (x2 i)).two_dvd
    have e : x1 ⬝ᵥ (A *ᵥ x1) + x2 ⬝ᵥ x2 + (γ ⬝ᵥ (A *ᵥ x1) + (fun _ => (1 : ℤ)) ⬝ᵥ x2) =
        (x1 ⬝ᵥ (A *ᵥ x1) + γ ⬝ᵥ (A *ᵥ x1)) + (x2 ⬝ᵥ x2 + (fun _ => (1 : ℤ)) ⬝ᵥ x2) := by ring
    rw [e]
    exact dvd_add h1 h2
  have hγ'i0 : γ' i0 = 1 := by rw [hγ', hi0, Fin.append_right]
  have hnorm : γ' ⬝ᵥ (A' *ᵥ γ') = γ ⬝ᵥ (A *ᵥ γ) + j := by
    rw [hγ', hquad]
    simp [dotProduct]
  obtain ⟨q, hq⟩ := h4
  exact four_dvd_card_of_char A' D' hA'symm hA'pos hD'symm hD'even hA'D' i0 hA'E γ' hchar'
    hγ'i0 q (by rw [hnorm, hq])

/-- **van der Blij modulo `4`** for lattices `Λ` whose rescaled dual `Λ*(2)` is even: if `A` is
symmetric positive definite, `H = 2A⁻¹` is integral, symmetric with even diagonal, and `γ` is
characteristic for `A`, then `γᵀAγ ≡ d (mod 4)`. -/
theorem charNorm_mod_four (A H : Matrix (Fin d) (Fin d) ℤ) (hA : Aᵀ = A)
    (hpos : ∀ x : Fin d → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (A *ᵥ x)) (hH : Hᵀ = H) (hHe : ∀ i, 2 ∣ H i i)
    (hAH : A * H = (2 : ℤ) • 1) (γ : Fin d → ℤ)
    (hchar : ∀ x, 2 ∣ x ⬝ᵥ (A *ᵥ x) + γ ⬝ᵥ (A *ᵥ x)) :
    (4 : ℤ) ∣ γ ⬝ᵥ (A *ᵥ γ) - d := by
  set N := γ ⬝ᵥ (A *ᵥ γ)
  have hm := Int.emod_nonneg N (by norm_num : (4 : ℤ) ≠ 0)
  have hm' := Int.emod_lt_of_pos N (by norm_num : (0 : ℤ) < 4)
  set j : ℕ := (4 - N % 4).toNat with hjdef
  have hjz : (j : ℤ) = 4 - N % 4 := by rw [hjdef]; exact Int.toNat_of_nonneg (by omega)
  have hj : 0 < j := by omega
  have h4 : (4 : ℤ) ∣ N + j := by
    rw [hjz]
    exact Int.dvd_of_emod_eq_zero (by omega)
  have := four_dvd_add_of_pad (j := j) A H hA hpos hH hHe hAH γ hchar hj h4
  have h' : (4 : ℤ) ∣ (d : ℤ) + j := by exact_mod_cast this
  have := dvd_sub h4 h'
  have e : N + (j : ℤ) - ((d : ℤ) + j) = N - d := by ring
  rwa [e] at this

end Pad

/-! ### Application to Statement L -/

section Apply
variable {c r : ℕ}

/-- The bits `b_a` as an integral `0/1` vector. -/
def bZ {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r} (F : FixedData L)
    (a : Fin r → ZMod 2) : Fin (F.d a) → ℤ := fun j => ((F.b a j).val : ℤ)

/-- The Gram matrix `H_a = U_aᵀ G U_a` of the fixed lattice. -/
abbrev Hfix {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r} (F : FixedData L)
    (a : Fin r → ZMod 2) : Matrix (Fin (F.d a)) (Fin (F.d a)) ℤ := (F.U a)ᵀ * G * F.U a

lemma Hfix_symm (Γ : GramData c) {L : LiftedAction Γ.G r} (F : FixedData L)
    (a : Fin r → ZMod 2) : (Hfix F a)ᵀ = Hfix F a := gram_symm Γ (F.U a)

lemma Hfix_pos (Γ : GramData c) {L : LiftedAction Γ.G r} (F : FixedData L)
    (a : Fin r → ZMod 2) (y : Fin (F.d a) → ℤ) (hy : y ≠ 0) : 0 < y ⬝ᵥ (Hfix F a *ᵥ y) := by
  have e : y ⬝ᵥ (Hfix F a *ᵥ y) = (F.U a *ᵥ y) ⬝ᵥ (Γ.G *ᵥ (F.U a *ᵥ y)) := by
    rw [Hfix, ← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec, Matrix.dotProduct_mulVec,
      ← Matrix.mulVec_transpose, Matrix.transpose_transpose]
  rw [e]
  apply Γ.posDef
  intro h0
  apply hy
  apply F.U_indep a
  rw [h0, Matrix.mulVec_zero]

lemma Hfix_even (Γ : GramData c) {L : LiftedAction Γ.G r} (F : FixedData L)
    (a : Fin r → ZMod 2) (i : Fin (F.d a)) : 2 ∣ Hfix F a i i := by
  show 2 ∣ ((F.U a)ᵀ * Γ.G * F.U a) i i
  rw [transpose_mul_mul_diag]
  exact int_quad_even Γ.G Γ.symm Γ.evenDiag _

lemma Hfix_inj (Γ : GramData c) {L : LiftedAction Γ.G r} (F : FixedData L)
    (a : Fin r → ZMod 2) {y y' : Fin (F.d a) → ℤ} (h : Hfix F a *ᵥ y = Hfix F a *ᵥ y') :
    y = y' := by
  by_contra hne
  have hpos := Hfix_pos Γ F a (y - y') (sub_ne_zero.2 hne)
  rw [Matrix.mulVec_sub, h, sub_self, dotProduct_zero] at hpos
  exact lt_irrefl 0 hpos

/-- **`2H_a⁻¹` is integral**, and with it the bits are characteristic: there is an integral
symmetric positive definite `A` with `H_a A = 2` (equivalently `A H_a = 2`) such that
`xᵀAx + b_aᵀAx` is even for every `x`. -/
theorem exists_twoInv (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a : Fin r → ZMod 2) : ∃ A : Matrix (Fin (F.d a)) (Fin (F.d a)) ℤ,
      Hfix F a * A = (2 : ℤ) • 1 ∧ A * Hfix F a = (2 : ℤ) • 1 ∧ Aᵀ = A ∧
      (∀ x : Fin (F.d a) → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (A *ᵥ x)) ∧
      ∀ x, 2 ∣ x ⬝ᵥ (A *ᵥ x) + bZ F a ⬝ᵥ (A *ᵥ x) := by
  have hchar : CharVec (Hfix F a) (bZ F a) :=
    charVec_of_phase Γ L a (F.U a) (F.U_fixed a) (F.U_spans a) (F.U_indep a) (bZ F a)
      (phase_U Γ L F a)
  choose y hy using fun j : Fin (F.d a) => hchar (Pi.single j 1)
  set H := Hfix F a with hHdef
  let A : Matrix (Fin (F.d a)) (Fin (F.d a)) ℤ := Matrix.of fun i j => y j i
  have hHA : H * A = (2 : ℤ) • 1 := by
    ext k j
    have h := congrFun (hy j).1 k
    have e1 : (H * A) k j = (H *ᵥ y j) k := by
      simp only [Matrix.mul_apply, Matrix.mulVec, dotProduct, A, Matrix.of_apply]
    rw [e1, h]
    by_cases hkj : k = j
    · subst hkj; simp
    · simp [hkj]
  have hsymm := Hfix_symm Γ F a
  have hAtH : Aᵀ * H = (2 : ℤ) • 1 := by
    have h := congrArg Matrix.transpose hHA
    rwa [Matrix.transpose_mul, hsymm, Matrix.transpose_smul, Matrix.transpose_one] at h
  have hAt : Aᵀ = A := by
    have h2 : (2 : ℤ) • Aᵀ = (2 : ℤ) • A := by
      calc (2 : ℤ) • Aᵀ = Aᵀ * (H * A) := by rw [hHA, Matrix.mul_smul, Matrix.mul_one]
        _ = (Aᵀ * H) * A := (Matrix.mul_assoc _ _ _).symm
        _ = (2 : ℤ) • A := by rw [hAtH, Matrix.smul_mul, Matrix.one_mul]
    ext i j
    have := congrFun (congrFun h2 i) j
    simp only [Matrix.smul_apply, smul_eq_mul] at this
    omega
  have hAH : A * H = (2 : ℤ) • 1 := by rw [← hAt]; exact hAtH
  have hHAv : ∀ z, H *ᵥ (A *ᵥ z) = (2 : ℤ) • z := by
    intro z
    rw [Matrix.mulVec_mulVec, hHA, Matrix.smul_mulVec, Matrix.one_mulVec]
  refine ⟨A, hHA, hAH, hAt, ?_, ?_⟩
  · intro x hx
    set w := A *ᵥ x
    have hw : w ≠ 0 := by
      intro h0
      apply hx
      have := hHAv x
      rw [show A *ᵥ x = w from rfl, h0, Matrix.mulVec_zero] at this
      funext k
      have hk := congrFun this k
      simp only [Pi.zero_apply, Pi.smul_apply, smul_eq_mul] at hk
      simp only [Pi.zero_apply]
      omega
    have hp := Hfix_pos Γ F a w hw
    have e : w ⬝ᵥ (H *ᵥ w) = 2 * (x ⬝ᵥ w) := by
      rw [hHAv x, dotProduct_smul, smul_eq_mul, dotProduct_comm]
    rw [← hHdef] at hp
    rw [e] at hp
    linarith
  · intro x
    obtain ⟨y', hy', hdiv⟩ := hchar x
    have : y' = A *ᵥ x := Hfix_inj Γ F a (by rw [hy', ← hHdef, hHAv])
    rw [this] at hdiv
    exact hdiv

/-- `2 bᵀ H⁻¹ b = bᵀ A b` for any integral `A` with `H A = 2`. -/
lemma two_shiftNorm (Γ : GramData c) {L : LiftedAction Γ.G r} (F : FixedData L)
    (a : Fin r → ZMod 2) (A : Matrix (Fin (F.d a)) (Fin (F.d a)) ℤ)
    (hHA : Hfix F a * A = (2 : ℤ) • 1) :
    2 * shiftNorm Γ.G (F.U a) (F.b a) = ((bZ F a ⬝ᵥ (A *ᵥ bZ F a) : ℤ) : ℚ) := by
  have hinv : (qm (Hfix F a))⁻¹ = (1 / 2 : ℚ) • qm A := by
    apply Matrix.inv_eq_right_inv
    rw [Matrix.mul_smul, ← qm_mul, hHA]
    ext i j
    simp only [qm, Matrix.map_apply, Matrix.smul_apply, Matrix.one_apply, smul_eq_mul]
    split_ifs <;> norm_num
  have hq : (fun j => ((F.b a j).val : ℚ)) = qv (bZ F a) := by
    funext j; simp [bZ, qv]
  unfold shiftNorm
  rw [hq]
  change 2 * (qv (bZ F a) ⬝ᵥ ((qm (Hfix F a))⁻¹ *ᵥ qv (bZ F a))) = _
  rw [hinv, Matrix.smul_mulVec, dotProduct_smul, smul_eq_mul, ← qv_mulVec, ← qv_dot]
  ring

/-- **Type zero as an integer congruence.** With `A = 2H_a⁻¹` (integral by `exists_twoInv`),
`a` has type zero iff `8 ∣ (c − d_a) + b_aᵀ A b_a`. -/
theorem typeZero_iff_int (Γ : GramData c) {L : LiftedAction Γ.G r} (F : FixedData L)
    (a : Fin r → ZMod 2) (A : Matrix (Fin (F.d a)) (Fin (F.d a)) ℤ)
    (hHA : Hfix F a * A = (2 : ℤ) • 1) :
    TypeZero F a ↔ (8 : ℤ) ∣ ((c : ℤ) - F.d a) + bZ F a ⬝ᵥ (A *ᵥ bZ F a) := by
  unfold TypeZero
  rw [two_shiftNorm Γ F a A hHA]
  constructor
  · rintro ⟨k, hk⟩
    exact ⟨k, by exact_mod_cast hk⟩
  · rintro ⟨k, hk⟩
    exact ⟨k, by exact_mod_cast hk⟩

/-- **The type-zero quantity is always divisible by `4`** (every order-2 lift has `ρ ∈ ¼ℤ`):
for every element `a`, with no type-zero hypothesis, if `4 ∣ c` then
`c − d_a + 2 b_aᵀ H_a⁻¹ b_a ∈ 4ℤ`. Equivalently `b_aᵀ A b_a ≡ d_a (mod 4)` (van der Blij modulo
`4` for the lattice `U_a*(2)`). -/
theorem typeZero_quantity_mod_four (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (h4 : 4 ∣ c) (a : Fin r → ZMod 2) :
    ∃ k : ℤ, ((c : ℚ) - (F.d a : ℚ)) + 2 * shiftNorm Γ.G (F.U a) (F.b a) = 4 * k := by
  obtain ⟨A, hHA, hAH, hAt, hpos, hch⟩ := exists_twoInv Γ L F a
  have hvdb := charNorm_mod_four A (Hfix F a) hAt hpos (Hfix_symm Γ F a) (Hfix_even Γ F a) hAH
    (bZ F a) hch
  obtain ⟨m, hm⟩ := hvdb
  obtain ⟨c', hc'⟩ := h4
  refine ⟨c' + m, ?_⟩
  rw [two_shiftNorm Γ F a A hHA]
  have h1 : (bZ F a ⬝ᵥ (A *ᵥ bZ F a) : ℤ) = 4 * m + F.d a := by linarith
  have h2 : ((bZ F a ⬝ᵥ (A *ᵥ bZ F a) : ℤ) : ℚ) = 4 * (m : ℚ) + (F.d a : ℚ) := by
    exact_mod_cast h1
  have hcq : (c : ℚ) = 4 * (c' : ℚ) := by exact_mod_cast hc'
  rw [h2, hcq]
  push_cast
  ring

/-- The bits of a nonzero element with type zero satisfy `b_aᵀ A b_a ≡ d_a − c (mod 8)`; in
particular, by `typeZero_quantity_mod_four`, the type-zero condition is a single bit: it says
`((c − d_a) + b_aᵀ A b_a)/4` is even. -/
theorem typeZero_iff_bit (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (h4 : 4 ∣ c) (a : Fin r → ZMod 2) (A : Matrix (Fin (F.d a)) (Fin (F.d a)) ℤ)
    (hHA : Hfix F a * A = (2 : ℤ) • 1) :
    (4 : ℤ) ∣ ((c : ℤ) - F.d a) + bZ F a ⬝ᵥ (A *ᵥ bZ F a) ∧
      (TypeZero F a ↔ (8 : ℤ) ∣ ((c : ℤ) - F.d a) + bZ F a ⬝ᵥ (A *ᵥ bZ F a)) := by
  refine ⟨?_, typeZero_iff_int Γ F a A hHA⟩
  obtain ⟨k, hk⟩ := typeZero_quantity_mod_four Γ L F h4 a
  rw [two_shiftNorm Γ F a A hHA] at hk
  exact ⟨k, by exact_mod_cast hk⟩

end Apply

end R11
end B905.LatticeL
