import B905L_R15_E8Small

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 15 (part 4): transport along coordinate permutations and block permutations

* `permGram Γ e`: the Gram data with coordinates permuted by `e`; `permEquiv`: the integral
  equivalence `Γ ≅ permGram Γ e` (a permutation matrix). Transported isometries are
  `S.submatrix e e` (`conjS_permEquiv`).
* `blockPermFin π`: the permutation of `Fin (8 t)` that moves the blocks of size 8 according to
  `π : Perm (Fin t)`, preserving the order inside each block.
* `exists_prefix_perm`: every set of blocks can be moved to the front.
* `exists_cast`: transport along an equality of sizes `c = c'`.
-/

open Matrix

namespace B905.LatticeL
namespace R15

open R13 K11

variable {c r : ℕ}

/-- The Gram data with coordinates permuted by `e`. -/
def permGram (Γ : GramData c) (e : Equiv.Perm (Fin c)) : GramData c where
  G := Γ.G.submatrix e e
  symm := by rw [Matrix.transpose_submatrix, Γ.symm]
  posDef := fun x hx => by
    have h : x ⬝ᵥ (Γ.G.submatrix e e *ᵥ x) = (x ∘ e.symm) ⬝ᵥ (Γ.G *ᵥ (x ∘ e.symm)) := by
      simp only [dotProduct, mulVec, Function.comp, submatrix_apply]
      rw [← Equiv.sum_comp e.symm]
      refine Finset.sum_congr rfl (fun i _ => ?_)
      congr 1
      rw [← Equiv.sum_comp e.symm]
      refine Finset.sum_congr rfl (fun j _ => ?_)
      simp
    rw [h]
    apply Γ.posDef
    intro h0
    apply hx
    funext i
    have := congrFun h0 (e i)
    simpa using this
  evenDiag := fun i => Γ.evenDiag (e i)
  det_one := by rw [Matrix.det_submatrix_equiv_self, Γ.det_one]

/-- The permutation matrix `P_{kl} = [k = e l]`. -/
def permMat (e : Equiv.Perm (Fin c)) : Matrix (Fin c) (Fin c) ℤ :=
  Matrix.of fun k l => if k = e l then 1 else 0

lemma mul_permMat (e : Equiv.Perm (Fin c)) (M : Matrix (Fin c) (Fin c) ℤ) :
    M * permMat e = M.submatrix id e := by
  ext k l
  simp [permMat, Matrix.mul_apply]

lemma permMatT_mul (e : Equiv.Perm (Fin c)) (M : Matrix (Fin c) (Fin c) ℤ) :
    (permMat e)ᵀ * M = M.submatrix e id := by
  ext k l
  simp [permMat, Matrix.mul_apply]

lemma permMat_QP (e : Equiv.Perm (Fin c)) : (permMat e)ᵀ * permMat e = 1 := by
  rw [permMatT_mul]
  ext k l
  simp [permMat, Matrix.one_apply]

/-- The integral equivalence `Γ ≅ permGram Γ e`. -/
def permEquiv (Γ : GramData c) (e : Equiv.Perm (Fin c)) : IntEquiv Γ.G (permGram Γ e).G where
  P := permMat e
  Q := (permMat e)ᵀ
  PQ := mul_eq_one_comm.1 (permMat_QP e)
  QP := permMat_QP e
  gram := by
    rw [permMatT_mul, mul_permMat]
    rfl

lemma conjS_permEquiv (Γ : GramData c) (e : Equiv.Perm (Fin c)) (S : Matrix (Fin c) (Fin c) ℤ) :
    conjS (permEquiv Γ e) S = S.submatrix e e := by
  show (permMat e)ᵀ * S * permMat e = _
  rw [permMatT_mul, mul_permMat]
  rfl

/-- **Transport along a coordinate permutation**, keeping track of the isometries and of type
zero. -/
theorem exists_perm_transport (Γ : GramData c) (e : Equiv.Perm (Fin c)) (L : LiftedAction Γ.G r)
    (F : FixedData L) :
    ∃ (L' : LiftedAction (permGram Γ e).G r) (F' : FixedData L'),
      (∀ a, L'.S a = (L.S a).submatrix e e) ∧ (∀ a, TypeZero F' a ↔ TypeZero F a) :=
  ⟨transAction (permEquiv Γ e) L, transFixed (permEquiv Γ e) F,
    fun a => conjS_permEquiv Γ e (L.S a), fun a => (transFixed_typeZero_iff _ F a)⟩

/-- **Transport along an equality of sizes.** -/
theorem exists_cast {c c' : ℕ} (h : c = c') (Γ : GramData c) (L : LiftedAction Γ.G r)
    (F : FixedData L) :
    ∃ (Γ' : GramData c') (L' : LiftedAction Γ'.G r) (F' : FixedData L'),
      (∀ i j, Γ'.G i j = Γ.G (Fin.cast h.symm i) (Fin.cast h.symm j)) ∧
      (∀ a i j, L'.S a i j = L.S a (Fin.cast h.symm i) (Fin.cast h.symm j)) ∧
      (∀ a i, L'.t a i = L.t a (Fin.cast h.symm i)) ∧
      (∀ a, TypeZero F' a ↔ TypeZero F a) := by
  subst h
  exact ⟨Γ, L, F, fun _ _ => rfl, fun _ _ _ => rfl, fun _ _ => rfl, fun _ => Iff.rfl⟩

/-! ### Block permutations -/

lemma div8_lt {t : ℕ} (k : Fin (8 * t)) : k.val / 8 < t := by
  have := k.2; omega

/-- The block of a coordinate. -/
def blk {t : ℕ} (k : Fin (8 * t)) : Fin t := ⟨k.val / 8, div8_lt k⟩

/-- Moving blocks according to `π`. -/
def blockMap {t : ℕ} (π : Equiv.Perm (Fin t)) (k : Fin (8 * t)) : Fin (8 * t) :=
  ⟨8 * (π (blk k)).val + k.val % 8, by have := (π (blk k)).2; omega⟩

lemma blk_blockMap {t : ℕ} (π : Equiv.Perm (Fin t)) (k : Fin (8 * t)) :
    blk (blockMap π k) = π (blk k) := by
  apply Fin.ext
  simp only [blk, blockMap]
  omega

lemma mod_blockMap {t : ℕ} (π : Equiv.Perm (Fin t)) (k : Fin (8 * t)) :
    (blockMap π k).val % 8 = k.val % 8 := by
  simp only [blockMap]
  omega

lemma blockMap_symm {t : ℕ} (π : Equiv.Perm (Fin t)) (k : Fin (8 * t)) :
    blockMap π.symm (blockMap π k) = k := by
  apply Fin.ext
  have h1 := blk_blockMap π k
  have h2 := mod_blockMap π k
  show 8 * (π.symm (blk (blockMap π k))).val + (blockMap π k).val % 8 = k.val
  rw [h1, Equiv.symm_apply_apply, h2]
  simp only [blk]
  omega

/-- The permutation of `Fin (8 t)` moving blocks according to `π`. -/
def blockPermFin {t : ℕ} (π : Equiv.Perm (Fin t)) : Equiv.Perm (Fin (8 * t)) where
  toFun := blockMap π
  invFun := blockMap π.symm
  left_inv k := blockMap_symm π k
  right_inv k := by
    have := blockMap_symm π.symm k
    rwa [Equiv.symm_symm] at this

lemma blk_blockPermFin {t : ℕ} (π : Equiv.Perm (Fin t)) (k : Fin (8 * t)) :
    blk (blockPermFin π k) = π (blk k) := blk_blockMap π k

lemma isBlockGram8_iff_blk {t : ℕ} (M : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ) :
    R9.IsBlockGram8 M ↔ ∀ k l, blk k ≠ blk l → M k l = 0 := by
  constructor
  · intro h k l hkl
    exact h k l (fun h' => hkl (Fin.ext h'))
  · intro h k l hkl
    exact h k l (fun h' => hkl (congrArg Fin.val h'))

lemma isBlockGram8_submatrix {t : ℕ} (π : Equiv.Perm (Fin t))
    {M : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ} (hM : R9.IsBlockGram8 M) :
    R9.IsBlockGram8 (M.submatrix (blockPermFin π) (blockPermFin π)) := by
  rw [isBlockGram8_iff_blk] at hM ⊢
  intro k l hkl
  simp only [submatrix_apply]
  apply hM
  rw [blk_blockPermFin, blk_blockPermFin]
  exact fun h => hkl (π.injective h)

/-- **Every set of blocks can be moved to the front.** -/
theorem exists_prefix_perm {t : ℕ} (X : Finset (Fin t)) :
    ∃ π : Equiv.Perm (Fin t), ∀ k : Fin t, π k ∈ X ↔ k.val < X.card := by
  classical
  set m := X.card with hm
  have hmt : m ≤ t := by
    have := Finset.card_le_univ X
    rwa [Fintype.card_fin] at this
  have hc : Fintype.card {i // i ∉ X} = t - m := by
    rw [Fintype.card_subtype_compl, Fintype.card_fin, Fintype.card_coe]
  let e1 : Fin m ≃ {i // i ∈ X} := X.equivFin.symm
  let e2 : Fin (t - m) ≃ {i // i ∉ X} := (Fintype.equivFinOfCardEq hc).symm
  let e3 : Fin t ≃ Fin m ⊕ Fin (t - m) := (finCongr (by omega)).trans finSumFinEquiv.symm
  let e4 : {i // i ∈ X} ⊕ {i // i ∉ X} ≃ Fin t := Equiv.sumCompl (· ∈ X)
  refine ⟨e3.trans ((Equiv.sumCongr e1 e2).trans e4), fun k => ?_⟩
  by_cases hk : k.val < m
  · have : e3 k = Sum.inl ⟨k.val, hk⟩ := by
      have h1 : (finCongr (by omega : t = m + (t - m))) k = Fin.castAdd (t - m) ⟨k.val, hk⟩ :=
        Fin.ext rfl
      simp only [e3, Equiv.trans_apply, h1, finSumFinEquiv_symm_apply_castAdd]
    simp only [Equiv.trans_apply, this, Equiv.sumCongr_apply, Sum.map_inl, e4,
      Equiv.sumCompl_apply_inl]
    exact ⟨fun _ => hk, fun _ => (e1 ⟨k.val, hk⟩).2⟩
  · have hk' : k.val - m < t - m := by have := k.2; omega
    have : e3 k = Sum.inr ⟨k.val - m, hk'⟩ := by
      have h1 : (finCongr (by omega : t = m + (t - m))) k = Fin.natAdd m ⟨k.val - m, hk'⟩ :=
        Fin.ext (by simp; omega)
      simp only [e3, Equiv.trans_apply, h1, finSumFinEquiv_symm_apply_natAdd]
    simp only [Equiv.trans_apply, this, Equiv.sumCongr_apply, Sum.map_inr, e4,
      Equiv.sumCompl_apply_inr]
    exact ⟨fun h => absurd h (e2 ⟨k.val - m, hk'⟩).2, fun h => absurd h hk⟩

end R15
end B905.LatticeL
