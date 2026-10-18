import B905L_R8_Assembly

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 8 (continued): an example on `E₈ ⊥ E₈`

The toral bound `k_U ≤ n/2` used (implicitly) by K12 to pass from the full image rank on a
summand to its isometric image rank does **not** follow from the type-zero conditions: here is
an anomaly-free toral action of rank 8 on `E₈ ⊥ E₈` whose image on the first `E₈` is toral of
rank `8 = n > n/2`.
-/

open Matrix

namespace B905.LatticeL
namespace R8

open K11

lemma E8inv_symm : E8invᵀ = E8inv := by decide

lemma E8inv_even : ∀ i, 2 ∣ E8inv i i := by decide

lemma E8_inv_mul : E8inv * E8 = 1 := mul_eq_one_comm.1 E8_mul_inv

variable {n m n' m' n'' m'' : ℕ}

lemma blockMat_mul (A : Matrix (Fin n) (Fin n') ℤ) (B : Matrix (Fin m) (Fin m') ℤ)
    (A' : Matrix (Fin n') (Fin n'') ℤ) (B' : Matrix (Fin m') (Fin m'') ℤ) :
    blockMat A B * blockMat A' B' = blockMat (A * A') (B * B') := by
  unfold blockMat
  rw [Matrix.submatrix_mul_equiv, Matrix.fromBlocks_multiply]
  simp

lemma blockMat_one : blockMat (1 : Matrix (Fin n) (Fin n) ℤ) (1 : Matrix (Fin m) (Fin m) ℤ) = 1 := by
  unfold blockMat
  rw [Matrix.fromBlocks_one, Matrix.submatrix_one_equiv]

/-- The Gram matrix of `E₈ ⊥ E₈`. -/
def E8E8 : Matrix (Fin (8 + 8)) (Fin (8 + 8)) ℤ := blockMat E8 E8

lemma E8E8_block : IsBlockDiag 8 8 8 8 E8E8 := isBlockDiag_blockMat _ _

@[simp] lemma fin_append_addNat_eight {α : Type*} (a b : Fin 8 → α) (i : Fin 8) :
    Fin.append a b (i.addNat 8) = b i := by
  have : i.addNat 8 = Fin.natAdd 8 i := Fin.ext (Nat.add_comm _ _)
  rw [this, Fin.append_right]

/-- `E₈ ⊥ E₈` as `GramData`. -/
def E8E8Data : GramData (8 + 8) where
  G := E8E8
  symm := by
    ext i j
    refine Fin.addCases (fun i => ?_) (fun i => ?_) i <;>
      refine Fin.addCases (fun j => ?_) (fun j => ?_) j <;>
      simp only [E8E8, Matrix.transpose_apply, blockMat_cc, blockMat_cn, blockMat_nc,
        blockMat_nn] <;>
      exact congrFun (congrFun E8_symm i) j
  posDef x hx := by
    rw [append_split x, mulVec_append_of_blockDiag _ E8E8_block, E8E8, subU_blockMat,
      subR_blockMat]
    simp only [dotProduct, Fin.sum_univ_add, Fin.append_left, Fin.append_right]
    have h1 := fun y => E8_posDef y
    by_cases hx1 : (fun i => x (Fin.castAdd 8 i)) = 0
    · have hx2 : (fun i => x (Fin.natAdd 8 i)) ≠ 0 := by
        intro hx2; apply hx; rw [append_split x, hx1, hx2]; funext k
        refine Fin.addCases (fun i => ?_) (fun i => ?_) k <;> simp
      have := h1 _ hx2
      have h0 : ∑ i, x (Fin.castAdd 8 i) * (E8 *ᵥ fun i => x (Fin.castAdd 8 i)) i = 0 := by
        rw [hx1]; simp
      simp only [dotProduct] at this
      linarith
    · have := h1 _ hx1
      have h2 : 0 ≤ ∑ i, x (Fin.natAdd 8 i) * (E8 *ᵥ fun i => x (Fin.natAdd 8 i)) i := by
        by_cases hx2 : (fun i => x (Fin.natAdd 8 i)) = 0
        · rw [hx2]; simp
        · have := h1 _ hx2; simp only [dotProduct] at this; linarith
      simp only [dotProduct] at this
      linarith
  evenDiag i := by
    refine Fin.addCases (fun i => ?_) (fun i => ?_) i
    · simp only [E8E8, blockMat_cc]; exact E8_even i
    · simp only [E8E8, blockMat_nn]; exact E8_even i
  det_one := by
    rw [det_block _ E8E8_block, E8E8, subU_blockMat, subR_blockMat, E8_det, mul_one]

/-- The doubled vector `(a, a) ∈ F₂^{8+8}`. -/
def tauD (a : Fin 8 → ZMod 2) : Fin (8 + 8) → ZMod 2 := Fin.append a a

lemma tauD_add (a b : Fin 8 → ZMod 2) : tauD (a + b) = tauD a + tauD b := by
  funext k
  refine Fin.addCases (fun i => ?_) (fun i => ?_) k <;> simp [tauD]

lemma tauD_zero : tauD 0 = 0 := by
  funext k
  refine Fin.addCases (fun i => ?_) (fun i => ?_) k <;> simp [tauD]

/-- The diagonal toral action of `F₂^8` on `E₈ ⊥ E₈`: `S a = I`, phase `(-1)^{(a,a)·x}`. -/
def diagToral : LiftedAction E8E8Data.G 8 where
  S := fun _ => 1
  t := fun a i => emb 8 (tauD a i)
  S_zero := rfl
  t_zero := by funext i; rw [tauD_zero]; simp [emb]
  isometry := fun _ => by rw [Matrix.transpose_one, Matrix.one_mul, Matrix.mul_one]
  S_add := fun _ _ => (Matrix.mul_one 1).symm
  cocycle := by
    intro a b i
    show emb 8 (tauD (a + b) i) = emb 8 (tauD b i) +
      ∑ j, emb 8 (tauD a j) * (((1 : Matrix (Fin (8 + 8)) (Fin (8 + 8)) ℤ) j i : ℤ) :
        ZMod (2 ^ (8 + 1))) +
      2 ^ 8 * (((Fbit E8E8Data.G 1 (fun k => (1 : Matrix (Fin (8 + 8)) (Fin (8 + 8)) ℤ) k i)).val :
        ℕ) : ZMod (2 ^ (8 + 1)))
    rw [Fbit_one, sum_mul_one_col, tauD_add, Pi.add_apply, emb_add, ZMod.val_zero, Nat.cast_zero,
      mul_zero, add_zero]
    exact add_comm _ _
  faithful := by
    intro a _ ht
    have key : ∀ x : ZMod 2, emb 8 x = 0 → x = 0 := by decide
    funext i
    have := key _ (congrFun ht (Fin.castAdd 8 i))
    simpa [tauD] using this

/-- Fixed-lattice data for `diagToral`: `U a = I`, bits `(a, a)`. -/
def diagToralFixed : FixedData diagToral where
  d := fun _ => 8 + 8
  U := fun _ => 1
  U_fixed := fun _ => by
    show ((1 : Matrix (Fin (8 + 8)) (Fin (8 + 8)) ℤ) - 1) * 1 = 0
    rw [sub_self, Matrix.zero_mul]
  U_spans := fun _ x _ => ⟨x, Matrix.one_mulVec x⟩
  U_indep := fun _ x y h => by
    have h' : (1 : Matrix (Fin (8 + 8)) (Fin (8 + 8)) ℤ) *ᵥ x = 1 *ᵥ y := h
    rwa [Matrix.one_mulVec, Matrix.one_mulVec] at h'
  b := tauD
  b_spec := by
    intro a j
    show ∑ i, emb 8 (tauD a i) *
        (((1 : Matrix (Fin (8 + 8)) (Fin (8 + 8)) ℤ) i j : ℤ) : ZMod (2 ^ (8 + 1))) +
      2 ^ 8 * (((Fbit E8E8Data.G 1 (fun i => (1 : Matrix (Fin (8 + 8)) (Fin (8 + 8)) ℤ) i j)).val :
        ℕ) : ZMod (2 ^ (8 + 1))) = 2 ^ 8 * (((tauD a j).val : ℕ) : ZMod (2 ^ (8 + 1)))
    rw [sum_mul_one_col, Fbit_one, ZMod.val_zero, Nat.cast_zero, mul_zero, add_zero]
    rfl

lemma diagToral_typeZero (a : Fin 8 → ZMod 2) : TypeZero diagToralFixed a := by
  set a1 : Fin 8 → ℤ := fun j => ((a j).val : ℤ)
  obtain ⟨k, hk⟩ := int_quad_even E8inv E8inv_symm E8inv_even a1
  refine ⟨k, ?_⟩
  show (((8 + 8 : ℕ)) : ℚ) - (((8 + 8 : ℕ)) : ℚ) + 2 * shiftNorm E8E8 1 (tauD a) = 8 * k
  have hinv : (((1 : Matrix (Fin (8 + 8)) (Fin (8 + 8)) ℤ)ᵀ * E8E8 * 1).map
      (Int.cast : ℤ → ℚ))⁻¹ = (blockMat E8inv E8inv).map (Int.cast : ℤ → ℚ) := by
    apply Matrix.inv_eq_right_inv
    rw [Matrix.transpose_one, Matrix.one_mul, Matrix.mul_one]
    have h1 : E8E8 * blockMat E8inv E8inv = 1 := by
      rw [E8E8, blockMat_mul, E8_mul_inv, blockMat_one]
    have := congrArg (Int.castRingHom ℚ).mapMatrix h1
    rw [map_mul, map_one] at this
    exact this
  have hbq : (fun j => ((tauD a j).val : ℚ)) = fun j => (((Fin.append a1 a1 j : ℤ)) : ℚ) := by
    funext j
    refine Fin.addCases (fun i => ?_) (fun i => ?_) j <;> simp [tauD, a1]
  have hq : Fin.append a1 a1 ⬝ᵥ (blockMat E8inv E8inv *ᵥ Fin.append a1 a1) =
      2 * (a1 ⬝ᵥ (E8inv *ᵥ a1)) := by
    rw [mulVec_append_of_blockDiag _ (isBlockDiag_blockMat _ _), subU_blockMat, subR_blockMat]
    simp only [dotProduct, Fin.sum_univ_add, Fin.append_left, Fin.append_right]
    ring
  rw [shiftNorm, hinv, hbq, ← intCast_bilin, hq, hk]
  push_cast
  ring

/-- **The toral bound on a summand is not automatic.** There is data satisfying all hypotheses
of Statement L on `E₈ ⊥ E₈` (`c = 16`, `r = 8`, all `S a = I`, both summands invariant) such that
no nonzero element acts trivially on the first summand (`A_U = 0`) while every element has
trivial isometry there (`A_U^iso = F₂^8`). So the toral image rank on the first `E₈` is
`8 > 8/2`: the inequality `2 (dim A_U^iso − dim A_U) ≤ n` of `CutTransportTor` can fail for
type-zero actions. (This action is not a counterexample to L: `8·8 ≤ 5·16`.) -/
theorem toral_image_on_summand_can_exceed_half :
    ∃ (Γ : GramData (8 + 8)) (L : LiftedAction Γ.G 8) (F : FixedData L)
      (hS : ∀ a, IsBlockDiag 8 8 8 8 (L.S a)),
      IsBlockDiag 8 8 8 8 Γ.G ∧ (∀ a, a ≠ 0 → TypeZero F a) ∧
      Module.finrank (ZMod 2) (trivU 8 8 L hS) = 0 ∧
      Module.finrank (ZMod 2) (isoU 8 8 L hS) = 8 ∧
      8 < 2 * (Module.finrank (ZMod 2) (isoU 8 8 L hS) -
        Module.finrank (ZMod 2) (trivU 8 8 L hS)) := by
  have hS : ∀ a, IsBlockDiag 8 8 8 8 (diagToral.S a) := fun _ => isBlockDiag_one
  have htriv : trivU 8 8 diagToral hS = ⊥ := by
    rw [eq_bot_iff]
    rintro a ⟨-, ht⟩
    rw [Submodule.mem_bot]
    have key : ∀ x : ZMod 2, emb 8 x = 0 → x = 0 := by decide
    funext i
    have := key _ (ht i)
    simpa [tauD] using this
  have hiso : isoU 8 8 diagToral hS = ⊤ := by
    rw [eq_top_iff]
    intro a _
    show subU 8 8 8 8 (diagToral.S a) = 1
    exact subU_one
  have h1 : Module.finrank (ZMod 2) (trivU 8 8 diagToral hS) = 0 := by rw [htriv, finrank_bot]
  have h2 : Module.finrank (ZMod 2) (isoU 8 8 diagToral hS) = 8 := by
    rw [hiso, finrank_top, Module.finrank_fin_fun]
  refine ⟨E8E8Data, diagToral, diagToralFixed, hS, E8E8_block,
    fun a _ => diagToral_typeZero a, h1, h2, ?_⟩
  rw [h1, h2]; norm_num

end R8
end B905.LatticeL
