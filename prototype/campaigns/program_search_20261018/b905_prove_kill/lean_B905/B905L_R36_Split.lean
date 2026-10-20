import B905L_R35_Main
import B905L_R31_Split

/-!
# Round 36 (part 1): isometries of `E8 ⊕ D16⁺` preserve the orthogonal splitting

* `blocks_zero_of_rootFamily` (abstract root-component lemma): let `E`, `H` be even
  positive-definite Gram matrices of ranks `n < m`, `det H ≠ 0`, and suppose `H` has a family of
  `m` roots, linearly independent, whose "inner-product graph" is connected (encoded by a parent
  function).  Then every isometry of `E ⊥ H` is block diagonal.  The argument: an isometry maps
  roots to roots; a root of `E ⊥ H` lies in one summand (norms are even and positive); roots with
  nonzero inner product land in the same summand; `m` independent vectors do not fit into the
  rank-`n` summand; so all roots of the family stay in the `H`-summand, and the isometry equations
  force both off-diagonal blocks to vanish.
* `isBlockDiag_of_rootFamily`: the same for `blockMat` on `Fin (n + m)`.
* `e8d16G`, `E8D16`: the lattice `E8 ⊕ D16⁺` as a `GramData (8 + 16)`.
* `e8d16_isometry_blockDiag`: **every integral isometry of `E8 ⊕ D16⁺` is block diagonal**, using
  an explicit connected family of `16` independent roots of `D16` (`d16Roots`).
-/

open Matrix

namespace B905.LatticeL
namespace R36

open R8 R32

section Abstract

variable {n m : ℕ}

lemma dot_fromBlocks_diag (E : Matrix (Fin n) (Fin n) ℤ) (H : Matrix (Fin m) (Fin m) ℤ)
    (B : Matrix (Fin n) (Fin m) ℤ) (D : Matrix (Fin m) (Fin m) ℤ) (y y' : Fin m → ℤ) :
    y ⬝ᵥ ((Bᵀ * E * B + Dᵀ * H * D) *ᵥ y') =
      (B *ᵥ y) ⬝ᵥ (E *ᵥ (B *ᵥ y')) + (D *ᵥ y) ⬝ᵥ (H *ᵥ (D *ᵥ y')) := by
  rw [add_mulVec, dotProduct_add]
  congr 1
  · rw [Matrix.mul_assoc, ← mulVec_mulVec, dotProduct_mulVec, vecMul_transpose, mulVec_mulVec]
  · rw [Matrix.mul_assoc, ← mulVec_mulVec, dotProduct_mulVec, vecMul_transpose, mulVec_mulVec]

lemma eq_zero_of_mul_eq_zero {k : ℕ} {X : Matrix (Fin n) (Fin k) ℤ} {M : Matrix (Fin k) (Fin k) ℤ}
    (hM : M.det ≠ 0) (h : X * M = 0) : X = 0 := by
  have h1 : X * M * M.adjugate = M.det • X := by
    rw [Matrix.mul_assoc, mul_adjugate, Matrix.mul_smul, Matrix.mul_one]
  rw [h, Matrix.zero_mul] at h1
  ext i j
  have := congrFun (congrFun h1 i) j
  simp only [Matrix.zero_apply, Matrix.smul_apply, smul_eq_mul] at this
  rcases mul_eq_zero.1 this.symm with h2 | h2
  · exact absurd h2 hM
  · simpa using h2

lemma eq_zero_of_mul_eq_zero_left {k : ℕ} {X : Matrix (Fin k) (Fin n) ℤ}
    {M : Matrix (Fin k) (Fin k) ℤ} (hM : M.det ≠ 0) (h : M * X = 0) : X = 0 := by
  have h1 : M.adjugate * (M * X) = M.det • X := by
    rw [← Matrix.mul_assoc, adjugate_mul, Matrix.smul_mul, Matrix.one_mul]
  rw [h, Matrix.mul_zero] at h1
  ext i j
  have := congrFun (congrFun h1 i) j
  simp only [Matrix.zero_apply, Matrix.smul_apply, smul_eq_mul] at this
  rcases mul_eq_zero.1 this.symm with h2 | h2
  · exact absurd h2 hM
  · simpa using h2

lemma rank_contra {B : Matrix (Fin n) (Fin m) ℤ} {E : Matrix (Fin n) (Fin n) ℤ}
    {H : Matrix (Fin m) (Fin m) ℤ} (hH : H.det ≠ 0) (hnm : n < m) (h : Bᵀ * E * B = H) : False := by
  set f := Int.castRingHom ℚ
  have hq : (Bᵀ.map f) * ((E.map f) * (B.map f)) = H.map f := by
    rw [← h, Matrix.map_mul, Matrix.map_mul, Matrix.mul_assoc]
  have hdet : (H.map f).det ≠ 0 := by
    change (f.mapMatrix H).det ≠ 0
    rw [← RingHom.map_det]
    simpa [f] using hH
  have hrk : (H.map f).rank = m := by
    have hu : IsUnit (H.map f) :=
      (Matrix.isUnit_iff_isUnit_det _).2 (isUnit_iff_ne_zero.2 hdet)
    rw [Matrix.rank_of_isUnit _ hu, Fintype.card_fin]
  have h1 := Matrix.rank_mul_le_left (Bᵀ.map f) ((E.map f) * (B.map f))
  have h2 := Matrix.rank_le_card_width (Bᵀ.map f)
  rw [hq, hrk] at h1
  rw [Fintype.card_fin] at h2
  omega

/-- **Root-component lemma.** An isometry of `E ⊥ H` (in `fromBlocks` form) is block diagonal as
soon as `H` carries a connected, linearly independent family of `m` roots and `n < m`. -/
theorem blocks_zero_of_rootFamily (E : Matrix (Fin n) (Fin n) ℤ) (H : Matrix (Fin m) (Fin m) ℤ)
    (hEe : ∀ u, 2 ∣ u ⬝ᵥ (E *ᵥ u)) (hEp : ∀ u, u ≠ 0 → 0 < u ⬝ᵥ (E *ᵥ u))
    (hHe : ∀ u, 2 ∣ u ⬝ᵥ (H *ᵥ u)) (hHp : ∀ u, u ≠ 0 → 0 < u ⬝ᵥ (H *ᵥ u))
    (hH : H.det ≠ 0) (hnm : n < m)
    (ρ : Fin m → Fin m → ℤ) (hρ : ∀ k, ρ k ⬝ᵥ (H *ᵥ ρ k) = 2)
    (parent : Fin m → Fin m)
    (hpar : ∀ k : Fin m, 0 < k.val → (parent k).val < k.val ∧ ρ k ⬝ᵥ (H *ᵥ ρ (parent k)) ≠ 0)
    (hdet : (Matrix.of fun j k => ρ k j).det ≠ 0)
    (T : Matrix (Fin n ⊕ Fin m) (Fin n ⊕ Fin m) ℤ)
    (hT : Tᵀ * Matrix.fromBlocks E 0 0 H * T = Matrix.fromBlocks E 0 0 H) :
    T.toBlocks₁₂ = 0 ∧ T.toBlocks₂₁ = 0 := by
  set A := T.toBlocks₁₁
  set B := T.toBlocks₁₂
  set C := T.toBlocks₂₁
  set D := T.toBlocks₂₂
  have hTb : T = Matrix.fromBlocks A B C D := (Matrix.fromBlocks_toBlocks T).symm
  rw [hTb, Matrix.fromBlocks_transpose, Matrix.fromBlocks_multiply, Matrix.fromBlocks_multiply]
    at hT
  simp only [Matrix.mul_zero, add_zero, zero_add] at hT
  obtain ⟨-, -, h21, h22⟩ := Matrix.fromBlocks_inj.1 hT
  have h22' : Bᵀ * E * B + Dᵀ * H * D = H := h22
  -- each image root lies in one summand
  have hsplit : ∀ k, (B *ᵥ ρ k = 0) ∨ (D *ᵥ ρ k = 0) := by
    intro k
    have h := dot_fromBlocks_diag E H B D (ρ k) (ρ k)
    rw [h22', hρ] at h
    by_cases hb : B *ᵥ ρ k = 0
    · exact Or.inl hb
    · right
      by_contra hd
      have h1 := hEp _ hb
      have h2 := hHp _ hd
      obtain ⟨a, ha⟩ := hEe (B *ᵥ ρ k)
      obtain ⟨b, hb'⟩ := hHe (D *ᵥ ρ k)
      omega
  have hadj : ∀ k : Fin m, 0 < k.val → (B *ᵥ ρ k = 0 ↔ B *ᵥ ρ (parent k) = 0) := by
    intro k hk
    have hne := (hpar k hk).2
    have h := dot_fromBlocks_diag E H B D (ρ k) (ρ (parent k))
    rw [h22'] at h
    constructor
    · intro hb
      by_contra hb'
      have hd' := (hsplit (parent k)).resolve_left hb'
      rw [hb, hd', mulVec_zero, dotProduct_zero, zero_dotProduct, add_zero] at h
      exact hne h
    · intro hb'
      by_contra hb
      have hd := (hsplit k).resolve_left hb
      rw [hb', hd, mulVec_zero, dotProduct_zero, zero_dotProduct, add_zero] at h
      exact hne h
  have h0 : 0 < m := by omega
  have hall : ∀ k : Fin m, (B *ᵥ ρ k = 0 ↔ B *ᵥ ρ ⟨0, h0⟩ = 0) := by
    intro k
    induction' hk : k.val using Nat.strong_induction_on with v ih generalizing k
    by_cases hv : v = 0
    · have : k = ⟨0, h0⟩ := Fin.ext (by rw [hk, hv])
      rw [this]
    · have hpos : 0 < k.val := by omega
      rw [hadj k hpos]
      exact ih _ (by rw [← hk]; exact (hpar k hpos).1) _ rfl
  set M : Matrix (Fin m) (Fin m) ℤ := Matrix.of fun j k => ρ k j with hM
  have hmulM : ∀ X : Matrix (Fin m) (Fin m) ℤ, (∀ k, X *ᵥ ρ k = 0) → X = 0 := by
    intro X hX
    apply eq_zero_of_mul_eq_zero hdet
    ext i k
    have := congrFun (hX k) i
    simpa [Matrix.mul_apply, mulVec, dotProduct, hM] using this
  have hmulM' : ∀ X : Matrix (Fin n) (Fin m) ℤ, (∀ k, X *ᵥ ρ k = 0) → X = 0 := by
    intro X hX
    apply eq_zero_of_mul_eq_zero hdet
    ext i k
    have := congrFun (hX k) i
    simpa [Matrix.mul_apply, mulVec, dotProduct, hM] using this
  by_cases hb0 : B *ᵥ ρ ⟨0, h0⟩ = 0
  · have hB : B = 0 := hmulM' B (fun k => (hall k).2 hb0)
    refine ⟨hB, ?_⟩
    rw [hB, Matrix.transpose_zero, Matrix.zero_mul, Matrix.zero_mul, zero_add] at h22' h21
    have hdD : D.det ≠ 0 := by
      intro h
      have := congrArg Matrix.det h22'
      rw [Matrix.det_mul, Matrix.det_mul, h, mul_zero] at this
      exact hH this.symm
    have hX : (Dᵀ * H).det ≠ 0 := by
      rw [Matrix.det_mul, Matrix.det_transpose]; exact mul_ne_zero hdD hH
    exact eq_zero_of_mul_eq_zero_left hX (by rw [h21])
  · exfalso
    have hD : D = 0 := hmulM D (fun k => by
      rcases hsplit k with h | h
      · exact absurd ((hall k).1 h) hb0
      · exact h)
    rw [hD, Matrix.transpose_zero, Matrix.zero_mul, Matrix.zero_mul, add_zero] at h22'
    exact rank_contra hH hnm h22'

lemma submatrix_blockMat (E : Matrix (Fin n) (Fin n) ℤ) (H : Matrix (Fin m) (Fin m) ℤ) :
    (blockMat E H).submatrix finSumFinEquiv finSumFinEquiv = Matrix.fromBlocks E 0 0 H := by
  ext (i | i) (j | j) <;> simp [blockMat]

/-- **Root-component lemma on `Fin (n + m)`.** -/
theorem isBlockDiag_of_rootFamily (Γ1 : GramData n) (Γ2 : GramData m) (hnm : n < m)
    (ρ : Fin m → Fin m → ℤ) (hρ : ∀ k, ρ k ⬝ᵥ (Γ2.G *ᵥ ρ k) = 2)
    (parent : Fin m → Fin m)
    (hpar : ∀ k : Fin m, 0 < k.val → (parent k).val < k.val ∧ ρ k ⬝ᵥ (Γ2.G *ᵥ ρ (parent k)) ≠ 0)
    (hdet : (Matrix.of fun j k => ρ k j).det ≠ 0)
    (S : Matrix (Fin (n + m)) (Fin (n + m)) ℤ)
    (hS : Sᵀ * blockMat Γ1.G Γ2.G * S = blockMat Γ1.G Γ2.G) : IsBlockDiag n m n m S := by
  set T := S.submatrix finSumFinEquiv finSumFinEquiv with hTdef
  have hT : Tᵀ * Matrix.fromBlocks Γ1.G 0 0 Γ2.G * T = Matrix.fromBlocks Γ1.G 0 0 Γ2.G := by
    rw [← submatrix_blockMat, hTdef, Matrix.transpose_submatrix, Matrix.submatrix_mul_equiv,
      Matrix.submatrix_mul_equiv, hS]
  have hEe : ∀ u, 2 ∣ u ⬝ᵥ (Γ1.G *ᵥ u) := K11.int_quad_even _ Γ1.symm Γ1.evenDiag
  have hHe : ∀ u, 2 ∣ u ⬝ᵥ (Γ2.G *ᵥ u) := K11.int_quad_even _ Γ2.symm Γ2.evenDiag
  have hH : Γ2.G.det ≠ 0 := by rw [Γ2.det_one]; exact one_ne_zero
  obtain ⟨h12, h21⟩ := blocks_zero_of_rootFamily Γ1.G Γ2.G hEe Γ1.posDef hHe Γ2.posDef hH hnm
    ρ hρ parent hpar hdet T hT
  constructor
  · intro i j
    have := congrFun (congrFun h12 i) j
    simpa [T, Matrix.toBlocks₁₂] using this
  · intro i j
    have := congrFun (congrFun h21 j) i
    simpa [T, Matrix.toBlocks₂₁] using this

end Abstract

/-! ## The lattice `E8 ⊕ D16⁺` -/

/-- The Gram matrix of `E8 ⊕ D16⁺` (block diagonal: `E8` Cartan matrix, then `d16G`). -/
def e8d16G : Matrix (Fin (8 + 16)) (Fin (8 + 16)) ℤ := blockMat E8 d16G

lemma e8d16G_blockDiag : IsBlockDiag 8 16 8 16 e8d16G := isBlockDiag_blockMat _ _

lemma e8d16G_symm : e8d16Gᵀ = e8d16G := by decide +kernel

lemma e8d16G_even : ∀ i, 2 ∣ e8d16G i i := by decide +kernel

lemma e8d16G_det : e8d16G.det = 1 := by
  rw [det_block _ e8d16G_blockDiag, e8d16G, subU_blockMat, subR_blockMat, E8_det, d16G_det]
  norm_num

lemma e8d16G_posDef (x : Fin (8 + 16) → ℤ) (hx : x ≠ 0) : 0 < x ⬝ᵥ (e8d16G *ᵥ x) := by
  rw [append_split x, e8d16G, R11.blockMat_mulVec_append, R11.dot_append]
  have h1 : 0 ≤ (fun i => x (Fin.castAdd 16 i)) ⬝ᵥ (E8 *ᵥ fun i => x (Fin.castAdd 16 i)) := by
    by_cases h : (fun i => x (Fin.castAdd 16 i)) = 0
    · rw [h]; simp
    · exact (E8_posDef _ h).le
  have h2 : 0 ≤ (fun i => x (Fin.natAdd 8 i)) ⬝ᵥ (d16G *ᵥ fun i => x (Fin.natAdd 8 i)) := by
    by_cases h : (fun i => x (Fin.natAdd 8 i)) = 0
    · rw [h]; simp
    · exact (d16G_posDef _ h).le
  by_cases hu : (fun i => x (Fin.castAdd 16 i)) = 0
  · have hw : (fun i => x (Fin.natAdd 8 i)) ≠ 0 := by
      intro hw
      apply hx
      rw [append_split x, hu, hw]
      funext k; refine Fin.addCases (fun i => ?_) (fun i => ?_) k <;> simp
    have := d16G_posDef _ hw
    linarith
  · have := E8_posDef _ hu
    linarith

/-- **`E8 ⊕ D16⁺`** as a `GramData (8 + 16)`. -/
def E8D16 : GramData (8 + 16) where
  G := e8d16G
  symm := e8d16G_symm
  posDef := e8d16G_posDef
  evenDiag := e8d16G_even
  det_one := e8d16G_det

/-- A connected family of `16` independent roots of `D16 ⊂ D16⁺`, in the coordinates of
`d16G` (basis `2e₁, e₁+e₂, …, e₁₄+e₁₅, (½)¹⁶`).  In orthonormal coordinates they are
`e₂+e₃, e₁−e₂, e₁+e₂, e₃+e₄, e₄+e₅, …, e₁₄+e₁₅, e₁₅+e₁₆`. -/
def d16Roots : Fin 16 → Fin 16 → ℤ := fun k =>
  if k.val = 0 then Pi.single 2 1
  else if k.val = 1 then Pi.single 0 1 - Pi.single 1 1
  else if k.val = 2 then Pi.single 1 1
  else if k.val < 15 then Pi.single k 1
  else fun i => if i.val = 15 then 2 else if i.val % 2 = 1 ∧ i.val < 14 then -1 else 0

/-- Parent in the connecting tree of `d16Roots`. -/
def d16Parent : Fin 16 → Fin 16 := fun k =>
  if k.val ≤ 3 then 0 else ⟨k.val - 1, by omega⟩

lemma d16Roots_norm : ∀ k, d16Roots k ⬝ᵥ (d16G *ᵥ d16Roots k) = 2 := by decide +kernel

lemma d16Roots_parent : ∀ k : Fin 16, 0 < k.val →
    (d16Parent k).val < k.val ∧ d16Roots k ⬝ᵥ (d16G *ᵥ d16Roots (d16Parent k)) ≠ 0 := by
  decide +kernel

/-- A scaled inverse of the root matrix. -/
def d16RootsInv : Matrix (Fin 16) (Fin 16) ℤ :=
  !![0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0;
     2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0;
     2, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1;
     0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1;
     0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0;
     0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1;
     0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0;
     0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 1;
     0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0;
     0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 1;
     0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0;
     0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 1;
     0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0;
     0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 1;
     0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0;
     0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1]

lemma d16Roots_inv : (Matrix.of fun j k => d16Roots k j) * d16RootsInv = (2 : ℤ) • 1 := by
  decide +kernel

lemma d16Roots_det : (Matrix.of fun j k => d16Roots k j).det ≠ 0 := by
  intro h
  have := congrArg Matrix.det d16Roots_inv
  rw [Matrix.det_mul, h, zero_mul, Matrix.det_smul, Matrix.det_one, Fintype.card_fin] at this
  norm_num at this

/-- **Every integral isometry of `E8 ⊕ D16⁺` preserves the orthogonal splitting.** -/
theorem e8d16_isometry_blockDiag (S : Matrix (Fin (8 + 16)) (Fin (8 + 16)) ℤ)
    (hS : Sᵀ * e8d16G * S = e8d16G) : IsBlockDiag 8 16 8 16 S :=
  isBlockDiag_of_rootFamily E8Data D16plus (by norm_num) d16Roots d16Roots_norm d16Parent
    d16Roots_parent d16Roots_det S hS


/-! ## Statement L on `E8 ⊕ D16⁺` from a radical bound on `D16⁺`

For a type-zero action preserving `U ⊥ R`, write `abit = τ_U + τ_R` (additivity of the anomaly bit,
as in `R31.affBound_split`).  Since `abit ≡ 0`, `τ_U = τ_R`.  The elements `K_R` acting trivially
on `R` form an anomaly radical of `τ_R`, hence of `τ_U`; the projected action on `U` has rank
`r − k_U`, so a radical bound with constant `c_U` on `U` gives `r − k_U + k_R ≤ c_U`.
Symmetrically `r − k_R + k_U ≤ c_R`, hence `2 r ≤ c_U + c_R`.  With `c_U = 10` (`E8`, from `L⁺` at
charge 8) and `c_R = 21` this gives `r ≤ 15`. -/

namespace E8D16Split

open K11 R8 R13 R14 R20 R29 R31 Module

/-- An **anomaly radical** of a function `τ` on `F₂^r`: a subspace `P` with `τ (x + p) = τ x`. -/
def IsAnomRad {r : ℕ} (τ : (Fin r → ZMod 2) → ZMod 2) (P : Submodule (ZMod 2) (Fin r → ZMod 2)) :
    Prop :=
  ∀ x, ∀ p ∈ P, τ (x + p) = τ x

/-- The **radical bound** with constant `c` for all lifted actions on the Gram matrix `G`:
`r + dim P ≤ c` for every anomaly radical `P` of the anomaly bit. -/
def RadBoundFor {k : ℕ} (G : Matrix (Fin k) (Fin k) ℤ) (c : ℕ) : Prop :=
  ∀ (r : ℕ) (L : LiftedAction G r) (F : FixedData L) (P : Submodule (ZMod 2) (Fin r → ZMod 2)),
    IsAnomRad (abit F) P → r + finrank (ZMod 2) P ≤ c

lemma radBoundFor_of_eq {k : ℕ} {G G' : Matrix (Fin k) (Fin k) ℤ} (h : G' = G) {c : ℕ}
    (hR : RadBoundFor G c) : RadBoundFor G' c := by
  subst h; exact hR

/-- The affine bound (`L⁺`-type, with `K = ⊥`) implies the radical bound with the same constant. -/
theorem radBoundFor_of_aff {k : ℕ} (Γ : GramData k) {c : ℕ}
    (h : ∀ (r : ℕ) (L : LiftedAction Γ.G r) (F : FixedData L), AffBound (abit F) ⊥ c) :
    RadBoundFor Γ.G c := by
  intro r L F P hP
  have hr : IsAffRad (abit F) ⊤ P := by
    refine ⟨le_top, fun x _ p hp => ?_⟩
    have h0 : abit F p = 0 := by
      have := hP 0 p hp
      rw [zero_add, abit_zero Γ L F] at this
      exact this
    rw [hP x p hp, h0, add_zero]
  have hb := h r L F ⊤ P hr
  rw [inf_bot_eq, finrank_bot, finrank_top, Module.finrank_fin_fun] at hb
  omega

/-- Radical bound on every rank-8 lattice, from `L⁺` at charge 8. -/
theorem radBound_eight (hE8 : R14.E8RankBound) (Γ : GramData 8) : RadBoundFor Γ.G 10 :=
  radBoundFor_of_aff Γ (fun r L F => affLHoldsAt_eight hE8 r Γ L F)

/-- Pulling a radical bound back along a split surjection. -/
lemma rad_pull {r r0 : ℕ} (π : (Fin r → ZMod 2) →ₗ[ZMod 2] (Fin r0 → ZMod 2))
    (ι : (Fin r0 → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2)) (hπι : ∀ y, π (ι y) = y)
    (τ' : (Fin r0 → ZMod 2) → ZMod 2) {c : ℕ}
    (h : ∀ P' : Submodule (ZMod 2) (Fin r0 → ZMod 2), IsAnomRad τ' P' → r0 + finrank (ZMod 2) P' ≤ c)
    (P : Submodule (ZMod 2) (Fin r → ZMod 2)) (hP : ∀ x, ∀ p ∈ P, τ' (π (x + p)) = τ' (π x))
    (hdisj : P ⊓ LinearMap.ker π = ⊥) : r0 + finrank (ZMod 2) P ≤ c := by
  have hrad : IsAnomRad τ' (P.map π) := by
    rintro y _ ⟨p, hp, rfl⟩
    have := hP (ι y) p hp
    rw [map_add, hπι] at this
    exact this
  have hb := h _ hrad
  have hinj : LinearMap.ker (π.domRestrict P) = ⊥ := by
    rw [LinearMap.ker_domRestrict, Submodule.eq_bot_iff]
    intro x hx
    have : (x : Fin r → ZMod 2) ∈ P ⊓ LinearMap.ker π := ⟨x.2, hx⟩
    rw [hdisj] at this
    exact Subtype.ext ((Submodule.mem_bot _).1 this)
  have hrn := LinearMap.finrank_range_add_finrank_ker (π.domRestrict P)
  rw [hinj, finrank_bot, add_zero, LinearMap.range_domRestrict] at hrn
  omega

lemma finrank_ker_add {r r0 : ℕ} (π : (Fin r → ZMod 2) →ₗ[ZMod 2] (Fin r0 → ZMod 2))
    (ι : (Fin r0 → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2)) (hπι : ∀ y, π (ι y) = y) :
    r0 + finrank (ZMod 2) (LinearMap.ker π) = r := by
  have hrn := LinearMap.finrank_range_add_finrank_ker π
  have htop : LinearMap.range π = ⊤ := by
    rw [LinearMap.range_eq_top]; intro y; exact ⟨ι y, hπι y⟩
  rw [htop, finrank_top, Module.finrank_fin_fun, Module.finrank_fin_fun] at hrn
  exact hrn

lemma zmod2_eq_of_add_eq_zero {a b : ZMod 2} (h : a + b = 0) : a = b := by
  revert a b; decide

/-- **Rank bound for type-zero actions preserving an orthogonal splitting**, from radical bounds on
the two summands: `2 r ≤ c_U + c_R`. -/
theorem rank_le_of_split_rad {n m r : ℕ} (Γ : GramData (n + m)) (hG' : IsBlockDiag n m n m Γ.G)
    (L : LiftedAction Γ.G r) (F : FixedData L) (hSb : ∀ a, IsBlockDiag n m n m (L.S a))
    (h4n : 4 ∣ n) (h4m : 4 ∣ m) {cU cR : ℕ}
    (hU : RadBoundFor (gramU Γ hG').G cU) (hR : RadBoundFor (gramR Γ hG').G cR)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) : 2 * r ≤ cU + cR := by
  classical
  set KU := trivU n m L hSb with hKU
  set KR := trivR n m L hSb with hKR
  obtain ⟨rU, ιU, πU, hιU, hCU, hkerU, hπιU, hdecU⟩ := exists_split KU
  let L1 := restrictSub ιU L hιU
  have hS1 : ∀ a, IsBlockDiag n m n m (L1.S a) := fun a => hSb (ιU a)
  let LU := projU Γ hG' L1 hS1 (projU_faithful_of_compl ιU L hιU hSb hCU)
  let FU : FixedData LU := Classical.choice (exists_fixedData (gramU Γ hG') LU)
  obtain ⟨rR, ιR, πR, hιR, hCR, hkerR, hπιR, hdecR⟩ := exists_split KR
  let L2 := restrictSub ιR L hιR
  have hS2 : ∀ a, IsBlockDiag n m n m (L2.S a) := fun a => hSb (ιR a)
  let LR := projR Γ hG' L2 hS2 (projR_faithful_of_compl ιR L hιR hSb hCR)
  let FR : FixedData LR := Classical.choice (exists_fixedData (gramR Γ hG') LR)
  set τU : (Fin r → ZMod 2) → ZMod 2 := fun a => abit FU (πU a) with hτU
  set τR : (Fin r → ZMod 2) → ZMod 2 := fun a => abit FR (πR a) with hτR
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
  have h0 : ∀ a, abit F a = 0 := fun a =>
    abit_eq_zero_of_typeZero F a (typeZero_all Γ L F hT a)
  have hUR : ∀ a, τU a = τR a := fun a => zmod2_eq_of_add_eq_zero (by rw [← hsplit, h0])
  have hK' : KU ⊓ KR = ⊥ := trivR_inf_trivU L hSb
  have hK : KR ⊓ KU = ⊥ := by rw [inf_comm]; exact hK'
  -- the `U`-side bound, with the radical `K_R`
  have bU : rU + finrank (ZMod 2) KR ≤ cU := by
    refine rad_pull πU ιU hπιU (abit FU) (fun P' hP' => hU rU LU FU P' hP') KR ?_ ?_
    · intro x p hp
      show τU (x + p) = τU x
      rw [hUR, hUR, hinvR x p hp]
    · rw [hkerU]; exact hK
  have bR : rR + finrank (ZMod 2) KU ≤ cR := by
    refine rad_pull πR ιR hπιR (abit FR) (fun P' hP' => hR rR LR FR P' hP') KU ?_ ?_
    · intro x p hp
      show τR (x + p) = τR x
      rw [← hUR, ← hUR, hinvU x p hp]
    · rw [hkerR]; exact hK'
  have eU := finrank_ker_add πU ιU hπιU
  have eR := finrank_ker_add πR ιR hπιR
  rw [hkerU] at eU
  rw [hkerR] at eR
  omega

/-- The radical bound on `D16⁺` needed for `E8 ⊕ D16⁺` (constant `21`; `L⁺` would give `20`). -/
def RadBoundD16 : Prop := RadBoundFor d16G 21

/-- `L⁺` at charge 16 implies the needed radical bound on `D16⁺`. -/
theorem radBoundD16_of_affL (h : AffLHoldsAt 16) : RadBoundD16 := by
  intro r L F P hP
  have := radBoundFor_of_aff D16plus (fun r L F => h r D16plus L F) r L F P hP
  omega

/-- **Statement L on `E8 ⊕ D16⁺`**, from `E8RankBound` and the radical bound on `D16⁺`: every
type-zero lifted action has `r ≤ 15`. -/
theorem rank_le_fifteen_E8D16 (hE8 : R14.E8RankBound) (hR : RadBoundD16) {r : ℕ}
    (L : LiftedAction e8d16G r) (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a) : r ≤ 15 := by
  have hSb : ∀ a, IsBlockDiag 8 16 8 16 (L.S a) := fun a =>
    e8d16_isometry_blockDiag (L.S a) (L.isometry a)
  have hU : RadBoundFor (gramU E8D16 e8d16G_blockDiag).G 10 :=
    radBound_eight hE8 (gramU E8D16 e8d16G_blockDiag)
  have hR' : RadBoundFor (gramR E8D16 e8d16G_blockDiag).G 21 :=
    radBoundFor_of_eq (subR_blockMat E8 d16G) hR
  have := rank_le_of_split_rad E8D16 e8d16G_blockDiag L F hSb (by norm_num) (by norm_num) hU hR' hT
  omega

/-- **Statement L on `E8 ⊕ D16⁺`** (`LHoldsFor` form), given `E8RankBound` and `RadBoundD16`. -/
theorem LOnE8D16 (hE8 : R14.E8RankBound) (hR : RadBoundD16) (r : ℕ) :
    R13.LHoldsFor e8d16G r := by
  intro L F hT
  have := rank_le_fifteen_E8D16 hE8 hR L F hT
  omega

end E8D16Split

end R36
end B905.LatticeL
