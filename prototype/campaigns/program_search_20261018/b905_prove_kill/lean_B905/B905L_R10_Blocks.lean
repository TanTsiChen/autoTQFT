import B905L_R9

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 10 (part 2): isometries of block lattices of rank-8 blocks permute the blocks

Lattice-level facts for `LHoldsOnBlocks8`, proved without any identification of the blocks
with `E₈` and without root systems:

* `orthProj_comm` (Eichler): on a positive definite lattice, any two integral `G`-orthogonal
  projectors commute. Proof: every lattice vector is a sum of indecomposable vectors
  (`mem_closure_indec`), and an integral orthogonal projector fixes or kills every
  indecomposable vector (`indec_proj`).
* `card_nonzero_le`: an even unimodular positive definite lattice of rank `c` splits into at
  most `c/8` nonzero orthogonal summands (from the glue count of K11 and
  `even_unimodular_rank_ge_eight`).
* `orthProj_trivial_of_lt`, `invol_eq_pm_one_of_lt`: for rank `< 16` (one block), integral
  orthogonal projectors are `0`, `1`, and an involutive isometry `≡ 1 (mod 2)` is `±1`.
* `sub_blockProj_trivial`: a rank-8 block does not split.
* `isometry_permutes_blocks`, `isometry_maps_block`: every isometry of a block lattice of
  rank-8 blocks permutes the blocks.
-/

open Matrix

namespace B905.LatticeL
namespace R10

variable {c : ℕ}

/-- `E` is an integral `G`-orthogonal projector. -/
structure IsOrthProj (G E : Matrix (Fin c) (Fin c) ℤ) : Prop where
  idem : E * E = E
  selfAdj : Eᵀ * G = G * E

/-- `v` is an indecomposable lattice vector. -/
def Indec (G : Matrix (Fin c) (Fin c) ℤ) (v : Fin c → ℤ) : Prop :=
  v ≠ 0 ∧ ∀ y z : Fin c → ℤ, y + z = v → y ⬝ᵥ (G *ᵥ z) = 0 → y = 0 ∨ z = 0

lemma dot_mulVec_left (E G : Matrix (Fin c) (Fin c) ℤ) (v w : Fin c → ℤ) :
    (E *ᵥ v) ⬝ᵥ (G *ᵥ w) = v ⬝ᵥ ((Eᵀ * G) *ᵥ w) := by
  rw [← Matrix.mulVec_mulVec, Matrix.dotProduct_mulVec v Eᵀ, Matrix.vecMul_transpose]

lemma indec_proj {G E : Matrix (Fin c) (Fin c) ℤ} (hE : IsOrthProj G E) {v : Fin c → ℤ}
    (hv : Indec G v) : E *ᵥ v = 0 ∨ E *ᵥ v = v := by
  have h := hv.2 (E *ᵥ v) (v - E *ᵥ v) (by abel) (by
    rw [dot_mulVec_left, hE.selfAdj, ← Matrix.mulVec_mulVec, Matrix.mulVec_sub,
      Matrix.mulVec_mulVec, hE.idem, sub_self, Matrix.mulVec_zero, dotProduct_zero])
  rcases h with h | h
  · exact Or.inl h
  · exact Or.inr (sub_eq_zero.1 h).symm

lemma dot_symm_of_symm {G : Matrix (Fin c) (Fin c) ℤ} (hsymm : Gᵀ = G) (y z : Fin c → ℤ) :
    z ⬝ᵥ (G *ᵥ y) = y ⬝ᵥ (G *ᵥ z) := by
  rw [Matrix.dotProduct_mulVec, ← Matrix.mulVec_transpose, hsymm, dotProduct_comm]

lemma mem_closure_indec {G : Matrix (Fin c) (Fin c) ℤ} (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin c → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (v : Fin c → ℤ) :
    v ∈ AddSubgroup.closure {w | Indec G w} := by
  suffices h : ∀ n : ℕ, ∀ v : Fin c → ℤ, (v ⬝ᵥ (G *ᵥ v)).toNat ≤ n →
      v ∈ AddSubgroup.closure {w | Indec G w} from h _ v le_rfl
  intro n
  induction n using Nat.strong_induction_on with
  | _ n ih =>
    intro v hvn
    by_cases hv0 : v = 0
    · rw [hv0]; exact AddSubgroup.zero_mem _
    by_cases hind : Indec G v
    · exact AddSubgroup.subset_closure hind
    have : ∃ y z : Fin c → ℤ, y + z = v ∧ y ⬝ᵥ (G *ᵥ z) = 0 ∧ y ≠ 0 ∧ z ≠ 0 := by
      by_contra hne
      push_neg at hne
      apply hind
      refine ⟨hv0, fun y z hyz hyz0 => ?_⟩
      by_contra h'
      push_neg at h'
      exact h'.2 (hne y z hyz hyz0 h'.1)
    obtain ⟨y, z, hyz, h0, hy, hz⟩ := this
    have hNy := hpos y hy
    have hNz := hpos z hz
    have hzy : z ⬝ᵥ (G *ᵥ y) = 0 := by rw [dot_symm_of_symm hsymm]; exact h0
    have hN : v ⬝ᵥ (G *ᵥ v) = y ⬝ᵥ (G *ᵥ y) + z ⬝ᵥ (G *ᵥ z) := by
      rw [← hyz, Matrix.mulVec_add, dotProduct_add, add_dotProduct, add_dotProduct, h0, hzy]
      ring
    rw [← hyz]
    refine AddSubgroup.add_mem _ (ih _ ?_ y le_rfl) (ih _ ?_ z le_rfl) <;> omega


/-- **Eichler-type commutation.** On a positive definite lattice, any two integral orthogonal
projectors commute. -/
theorem orthProj_comm {G E F : Matrix (Fin c) (Fin c) ℤ} (hsymm : Gᵀ = G)
    (hpos : ∀ x : Fin c → ℤ, x ≠ 0 → 0 < x ⬝ᵥ (G *ᵥ x)) (hE : IsOrthProj G E)
    (hF : IsOrthProj G F) : E * F = F * E := by
  have key : ∀ v, E *ᵥ (F *ᵥ v) = F *ᵥ (E *ᵥ v) := by
    intro v
    have hv := mem_closure_indec hsymm hpos v
    induction hv using AddSubgroup.closure_induction with
    | mem w hw =>
      rcases indec_proj hF hw with h | h <;> rcases indec_proj hE hw with h' | h' <;>
        simp [h, h']
    | zero => simp
    | add x y _ _ hx hy => simp [Matrix.mulVec_add, hx, hy]
    | neg x _ hx => simp [Matrix.mulVec_neg, hx]
  ext i j
  have := congrFun (key (Pi.single j 1)) i
  rw [Matrix.mulVec_mulVec, Matrix.mulVec_mulVec, Matrix.mulVec_single_one,
    Matrix.mulVec_single_one] at this
  exact this


/-! ### Families of orthogonal projectors and the rank-8 count -/

section Count
variable {n : ℕ}

/-- A complete family of pairwise orthogonal integral `G`-orthogonal projectors. -/
structure OrthFamily (G : Matrix (Fin c) (Fin c) ℤ) (P : Fin n → Matrix (Fin c) (Fin c) ℤ) :
    Prop where
  proj : ∀ k, IsOrthProj G (P k)
  orth : ∀ k l, k ≠ l → P k * P l = 0
  sum_one : ∑ k, P k = 1

/-- `X_a = ∑_k a_k P_k`. -/
def projSum (P : Fin n → Matrix (Fin c) (Fin c) ℤ) (a : Fin n → ZMod 2) :
    Matrix (Fin c) (Fin c) ℤ :=
  ∑ k, (((a k).val : ℕ) : ℤ) • P k

/-- The involution `1 - 2 X_a`. -/
def projAct (P : Fin n → Matrix (Fin c) (Fin c) ℤ) (a : Fin n → ZMod 2) :
    Matrix (Fin c) (Fin c) ℤ :=
  1 - (2 : ℤ) • projSum P a

variable {G : Matrix (Fin c) (Fin c) ℤ} {P : Fin n → Matrix (Fin c) (Fin c) ℤ}

lemma mul_projSum (hP : OrthFamily G P) (a : Fin n → ZMod 2) (k : Fin n) :
    P k * projSum P a = (((a k).val : ℕ) : ℤ) • P k := by
  unfold projSum
  rw [Finset.mul_sum, Finset.sum_eq_single k]
  · rw [mul_smul_comm, (hP.proj k).idem]
  · intro l _ hl; rw [mul_smul_comm, hP.orth k l (Ne.symm hl), smul_zero]
  · intro h; exact absurd (Finset.mem_univ k) h

lemma projSum_mul (hP : OrthFamily G P) (a : Fin n → ZMod 2) (k : Fin n) :
    projSum P a * P k = (((a k).val : ℕ) : ℤ) • P k := by
  unfold projSum
  rw [Finset.sum_mul, Finset.sum_eq_single k]
  · rw [smul_mul_assoc, (hP.proj k).idem]
  · intro l _ hl; rw [smul_mul_assoc, hP.orth l k hl, smul_zero]
  · intro h; exact absurd (Finset.mem_univ k) h

lemma projSum_mul_projSum (hP : OrthFamily G P) (a b : Fin n → ZMod 2) :
    projSum P a * projSum P b = ∑ k, ((((a k).val : ℕ) : ℤ) * (((b k).val : ℕ) : ℤ)) • P k := by
  conv_lhs => rw [projSum, Finset.sum_mul]
  refine Finset.sum_congr rfl (fun k _ => ?_)
  rw [smul_mul_assoc, mul_projSum hP, smul_smul]

lemma val_add_zmod2 (x y : ZMod 2) :
    (((x + y).val : ℕ) : ℤ) = ((x.val : ℕ) : ℤ) + ((y.val : ℕ) : ℤ) -
      2 * (((x.val : ℕ) : ℤ) * ((y.val : ℕ) : ℤ)) := by
  fin_cases x <;> fin_cases y <;> rfl

lemma projSum_add (a b : Fin n → ZMod 2) :
    projSum P (a + b) = projSum P a + projSum P b -
      (2 : ℤ) • ∑ k, ((((a k).val : ℕ) : ℤ) * (((b k).val : ℕ) : ℤ)) • P k := by
  unfold projSum
  rw [Finset.smul_sum, ← Finset.sum_add_distrib, ← Finset.sum_sub_distrib]
  refine Finset.sum_congr rfl (fun k _ => ?_)
  rw [Pi.add_apply, val_add_zmod2, smul_smul, sub_smul, add_smul]

lemma projSum_zero : projSum P 0 = 0 := by
  unfold projSum; simp

lemma projAct_zero : projAct P 0 = 1 := by
  unfold projAct; rw [projSum_zero, smul_zero, sub_zero]

lemma projAct_add (hP : OrthFamily G P) (a b : Fin n → ZMod 2) :
    projAct P (a + b) = projAct P a * projAct P b := by
  unfold projAct
  rw [projSum_add, sub_mul, mul_sub, mul_sub, one_mul, mul_one, one_mul, smul_mul_smul_comm,
    projSum_mul_projSum hP]
  module

lemma projSum_selfAdj (hP : OrthFamily G P) (a : Fin n → ZMod 2) :
    (projSum P a)ᵀ * G = G * projSum P a := by
  unfold projSum
  rw [Matrix.transpose_sum, Finset.sum_mul, Finset.mul_sum]
  refine Finset.sum_congr rfl (fun k _ => ?_)
  rw [Matrix.transpose_smul, smul_mul_assoc, mul_smul_comm, (hP.proj k).selfAdj]

lemma projAct_isometry (hP : OrthFamily G P) (a : Fin n → ZMod 2) :
    (projAct P a)ᵀ * G * projAct P a = G := by
  have h1 : (projAct P a)ᵀ * G = G * projAct P a := by
    unfold projAct
    rw [Matrix.transpose_sub, Matrix.transpose_one, Matrix.transpose_smul, sub_mul, mul_sub,
      one_mul, mul_one, smul_mul_assoc, mul_smul_comm, projSum_selfAdj hP]
  have h2 : projAct P a * projAct P a = 1 := by
    rw [← projAct_add hP]
    have : a + a = 0 := by funext i; simp only [Pi.add_apply, Pi.zero_apply]; exact CharTwo.add_self_eq_zero (a i)
    rw [this, projAct_zero]
  rw [h1, Matrix.mul_assoc, h2, Matrix.mul_one]

lemma smul_mulVec' (z : ℤ) (A : Matrix (Fin c) (Fin c) ℤ) (v : Fin c → ℤ) :
    (z • A) *ᵥ v = z • (A *ᵥ v) := by
  funext i
  simp only [Matrix.mulVec, dotProduct, Matrix.smul_apply, smul_eq_mul, Pi.smul_apply,
    Finset.mul_sum, mul_assoc]

lemma proj_mem_charLattice (hP : OrthFamily G P) (k : Fin n) (x : Fin c → ℤ) :
    P k *ᵥ x ∈ charLattice (projAct P) (Pi.single k 1) := by
  intro a
  have h : projAct P a * P k = (1 - 2 * (((a k).val : ℕ) : ℤ)) • P k := by
    unfold projAct
    rw [sub_mul, one_mul, smul_mul_assoc, projSum_mul hP, smul_smul, sub_smul, one_smul]
  rw [Matrix.mulVec_mulVec, h, smul_mulVec']
  unfold charSign
  rw [single_one_dotProduct]
  congr 1
  generalize a k = y
  fin_cases y <;> rfl

lemma charSum_projAct_eq_top (hP : OrthFamily G P) : charSum (projAct P) = ⊤ := by
  rw [eq_top_iff]
  intro x _
  have hx : x = ∑ k, P k *ᵥ x := by
    rw [← Matrix.sum_mulVec, hP.sum_one, Matrix.one_mulVec]
  rw [hx]
  refine Submodule.sum_mem _ (fun k _ => ?_)
  exact (le_iSup (charLattice (projAct P)) (Pi.single k 1)) (proj_mem_charLattice hP k x)

open Classical in
/-- **Rank-8 count for orthogonal splittings.** If an even unimodular positive definite lattice
splits into an orthogonal family of `S`-free summands `P_k ℤ^c`, the number of nonzero summands
is at most `c/8`: every nonzero summand is itself even unimodular, hence of rank `≥ 8`. -/
theorem card_nonzero_le (Γ : GramData c) (hP : OrthFamily Γ.G P) :
    8 * (Finset.univ.filter (fun k => P k ≠ 0)).card ≤ c := by
  have hg : Nat.card ((Fin c → ℤ) ⧸ charSum (projAct P)) = 2 ^ 0 := by
    rw [charSum_projAct_eq_top hP, pow_zero]
    exact Nat.card_unique
  have h := K11.glue_count (projAct P) Γ (projAct_isometry hP) projAct_zero (projAct_add hP) hg
  have hle : (Finset.univ.filter (fun k => P k ≠ 0)).card ≤
      (Finset.univ.filter (fun l => charLattice (projAct P) l ≠ ⊥)).card := by
    apply Finset.card_le_card_of_injOn (fun k => (Pi.single k 1 : Fin n → ZMod 2))
    · intro k hk
      simp only [Finset.coe_filter, Finset.mem_univ, true_and, Set.mem_setOf_eq] at hk ⊢
      have : ∃ j, P k *ᵥ Pi.single j 1 ≠ 0 := by
        by_contra hne
        push_neg at hne
        apply hk
        ext i j
        have := congrFun (hne j) i
        simpa using this
      obtain ⟨j, hj⟩ := this
      intro hbot
      have hmem := proj_mem_charLattice hP k (Pi.single j 1)
      rw [hbot, Submodule.mem_bot] at hmem
      exact hj hmem
    · intro k _ l _ hkl
      by_contra hne
      have := congrFun hkl k
      simp [hne] at this
  omega

end Count


/-! ### Small lattices: no orthogonal splitting -/

/-- On an even unimodular positive definite lattice of rank `< 16`, every integral orthogonal
projector is `0` or `1` (each nonzero summand would be even unimodular of rank `≥ 8`). -/
theorem orthProj_trivial_of_lt (Γ : GramData c) (hc : c < 16) {E : Matrix (Fin c) (Fin c) ℤ}
    (hE : IsOrthProj Γ.G E) : E = 0 ∨ E = 1 := by
  classical
  by_contra hne
  push_neg at hne
  let P : Fin 2 → Matrix (Fin c) (Fin c) ℤ := ![E, 1 - E]
  have hE1 : IsOrthProj Γ.G (1 - E) := by
    refine ⟨?_, ?_⟩
    · rw [sub_mul, mul_sub, mul_sub, one_mul, mul_one, one_mul, hE.idem, sub_self, sub_zero]
    · rw [Matrix.transpose_sub, Matrix.transpose_one, sub_mul, mul_sub, one_mul, mul_one,
        hE.selfAdj]
  have hP : OrthFamily Γ.G P := by
    refine ⟨?_, ?_, ?_⟩
    · intro k; fin_cases k
      · exact hE
      · exact hE1
    · intro k l hkl
      fin_cases k <;> fin_cases l
      · exact absurd rfl hkl
      · show E * (1 - E) = 0
        rw [mul_sub, mul_one, hE.idem, sub_self]
      · show (1 - E) * E = 0
        rw [sub_mul, one_mul, hE.idem, sub_self]
      · exact absurd rfl hkl
    · rw [Fin.sum_univ_two]
      show E + (1 - E) = 1
      abel
  have h := card_nonzero_le Γ hP
  have hall : Finset.univ.filter (fun k => P k ≠ 0) = Finset.univ := by
    apply Finset.filter_true_of_mem
    intro k _
    fin_cases k
    · exact hne.1
    · show 1 - E ≠ 0
      intro h0
      exact hne.2 (sub_eq_zero.1 h0).symm
  rw [hall, Finset.card_univ, Fintype.card_fin] at h
  omega

/-- On an even unimodular positive definite lattice of rank `< 16` (e.g. a single rank-8 block),
an involutive isometry that is the identity modulo `2` is `±1`. -/
theorem invol_eq_pm_one_of_lt (Γ : GramData c) (hc : c < 16) {S X : Matrix (Fin c) (Fin c) ℤ}
    (hiso : Sᵀ * Γ.G * S = Γ.G) (hSS : S * S = 1) (hX : S = 1 + (2 : ℤ) • X) :
    S = 1 ∨ S = -1 := by
  have hXX : X * X = -X := by
    have h4 : (4 : ℤ) • (X + X * X) = 0 := by
      have : S * S = 1 + (4 : ℤ) • (X + X * X) := by
        rw [hX, add_mul, mul_add, mul_add, one_mul, mul_one, one_mul, smul_mul_smul_comm]
        module
      rw [hSS] at this
      have := congrArg (· - 1) this
      simp only [sub_self, add_sub_cancel_left] at this
      exact this.symm
    have : X + X * X = 0 := by
      ext i j
      have := congrFun (congrFun h4 i) j
      simp only [Matrix.smul_apply, smul_eq_mul, Matrix.zero_apply] at this ⊢
      have h' : (X + X * X) i j = 0 := by omega
      exact h'
    rw [← sub_eq_zero, sub_neg_eq_add, add_comm]; exact this
  have hGS : Sᵀ * Γ.G = Γ.G * S := by
    calc Sᵀ * Γ.G = Sᵀ * Γ.G * (S * S) := by rw [hSS, Matrix.mul_one]
      _ = Γ.G * S := by rw [← Matrix.mul_assoc, hiso]
  have hE : IsOrthProj Γ.G (1 + X) := by
    refine ⟨?_, ?_⟩
    · rw [add_mul, mul_add, mul_add, one_mul, mul_one, one_mul, hXX]; abel
    · have h2 : (2 : ℤ) • ((1 + X)ᵀ * Γ.G) = (2 : ℤ) • (Γ.G * (1 + X)) := by
        have e1 : (2 : ℤ) • (1 + X) = 1 + S := by rw [hX]; module
        rw [← smul_mul_assoc, ← Matrix.transpose_smul, e1, ← mul_smul_comm, e1,
          Matrix.transpose_add, Matrix.transpose_one, add_mul, mul_add, one_mul, mul_one, hGS]
      ext i j
      have := congrFun (congrFun h2 i) j
      simp only [Matrix.smul_apply, smul_eq_mul] at this
      omega
  rcases orthProj_trivial_of_lt Γ hc hE with h | h
  · right
    have hX' : X = -1 := by rw [← sub_eq_zero, sub_neg_eq_add, add_comm]; exact h
    rw [hX, hX']; module
  · left
    have hX' : X = 0 := by
      have := congrArg (· - 1) h
      simpa using this
    rw [hX, hX', smul_zero, add_zero]

/-! ### Isometries of block lattices permute the blocks -/

section Blocks
variable {t : ℕ}

/-- The coordinate projector onto the `i`-th block of `8` coordinates. -/
def blockProj (i : Fin t) : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ :=
  Matrix.diagonal fun x => if x.val / 8 = i.val then 1 else 0

lemma blockProj_mul_self (i : Fin t) : blockProj i * blockProj i = blockProj i := by
  unfold blockProj
  rw [Matrix.diagonal_mul_diagonal]
  congr 1
  funext x
  split_ifs <;> simp

lemma blockProj_mul_of_ne {i k : Fin t} (h : i ≠ k) : blockProj i * blockProj k = 0 := by
  unfold blockProj
  rw [Matrix.diagonal_mul_diagonal, ← Matrix.diagonal_zero]
  congr 1
  funext x
  split_ifs with h1 h2 <;> simp
  exact h (Fin.ext (h1.symm.trans h2))

lemma sum_blockProj : ∑ i : Fin t, blockProj i = 1 := by
  ext a b
  rw [Matrix.sum_apply]
  unfold blockProj
  by_cases hab : a = b
  · subst hab
    simp only [Matrix.diagonal_apply_eq, Matrix.one_apply_eq]
    have ha : a.val / 8 < t := by have := a.isLt; omega
    rw [Finset.sum_eq_single ⟨a.val / 8, ha⟩]
    · simp
    · intro k _ hk
      rw [if_neg]
      intro h; exact hk (Fin.ext h.symm)
    · intro h; exact absurd (Finset.mem_univ _) h
  · simp [Matrix.diagonal_apply_ne _ hab, Matrix.one_apply_ne hab]

lemma blockProj_selfAdj {G : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ} (hG : R9.IsBlockGram8 G)
    (i : Fin t) : IsOrthProj G (blockProj i) := by
  refine ⟨blockProj_mul_self i, ?_⟩
  unfold blockProj
  rw [Matrix.diagonal_transpose]
  ext a b
  rw [Matrix.diagonal_mul, Matrix.mul_diagonal]
  by_cases hab : a.val / 8 = b.val / 8
  · rw [hab]; ring
  · rw [hG a b hab]; ring

lemma blockProj_ne_zero (i : Fin t) : blockProj i ≠ 0 := by
  intro h
  have hi : 8 * i.val < 8 * t := by have := i.isLt; omega
  have := congrFun (congrFun h ⟨8 * i.val, hi⟩) ⟨8 * i.val, hi⟩
  unfold blockProj at this
  rw [Matrix.diagonal_apply_eq] at this
  simp at this

/-- A sub-projector of a block projector is `0` or the whole block: rank-8 blocks of an even
unimodular lattice do not split. -/
theorem sub_blockProj_trivial (Γ : GramData (8 * t)) (hG : R9.IsBlockGram8 Γ.G) (i : Fin t)
    {E : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ} (hE : IsOrthProj Γ.G E)
    (hEP : E * blockProj i = E) (hPE : blockProj i * E = E) : E = 0 ∨ E = blockProj i := by
  classical
  by_contra hne
  push_neg at hne
  have hPi := blockProj_selfAdj hG i
  let P : Fin (t + 1) → Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ :=
    Fin.lastCases (blockProj i - E) (fun k => if k = i then E else blockProj k)
  have hPlast : P (Fin.last t) = blockProj i - E := Fin.lastCases_last
  have hPcs : ∀ k : Fin t, P k.castSucc = if k = i then E else blockProj k :=
    fun k => Fin.lastCases_castSucc k
  have hD : IsOrthProj Γ.G (blockProj i - E) := by
    refine ⟨?_, ?_⟩
    · rw [sub_mul, mul_sub, mul_sub, hEP, hPE, hE.idem, blockProj_mul_self, sub_self, sub_zero]
    · rw [Matrix.transpose_sub, sub_mul, mul_sub, hPi.selfAdj, hE.selfAdj]
  have hEk : ∀ k, k ≠ i → E * blockProj k = 0 := by
    intro k hk; rw [← hEP, Matrix.mul_assoc, blockProj_mul_of_ne (Ne.symm hk), Matrix.mul_zero]
  have hkE : ∀ k, k ≠ i → blockProj k * E = 0 := by
    intro k hk; rw [← hPE, ← Matrix.mul_assoc, blockProj_mul_of_ne hk, Matrix.zero_mul]
  have hcs : ∀ k : Fin t, IsOrthProj Γ.G (if k = i then E else blockProj k) := by
    intro k; split_ifs
    · exact hE
    · exact blockProj_selfAdj hG k
  -- products of two different members vanish
  have hDcs : ∀ k : Fin t, (blockProj i - E) * (if k = i then E else blockProj k) = 0 ∧
      (if k = i then E else blockProj k) * (blockProj i - E) = 0 := by
    intro k
    split_ifs with hk
    · constructor
      · rw [sub_mul, hPE, hE.idem, sub_self]
      · rw [mul_sub, hEP, hE.idem, sub_self]
    · constructor
      · rw [sub_mul, blockProj_mul_of_ne (Ne.symm hk), hEk k hk, sub_self]
      · rw [mul_sub, blockProj_mul_of_ne hk, hkE k hk, sub_self]
  have hcscs : ∀ k l : Fin t, k ≠ l →
      (if k = i then E else blockProj k) * (if l = i then E else blockProj l) = 0 := by
    intro k l hkl
    split_ifs with hk hl hl
    · exact absurd (hk.trans hl.symm) hkl
    · subst hk; rw [← hEP, Matrix.mul_assoc, blockProj_mul_of_ne (Ne.symm hl), Matrix.mul_zero]
    · subst hl; exact hkE k hk
    · exact blockProj_mul_of_ne hkl
  have hP : OrthFamily Γ.G P := by
    refine ⟨?_, ?_, ?_⟩
    · intro k
      induction k using Fin.lastCases with
      | last => rw [hPlast]; exact hD
      | cast k => rw [hPcs]; exact hcs k
    · intro k l hkl
      induction k using Fin.lastCases with
      | last =>
        induction l using Fin.lastCases with
        | last => exact absurd rfl hkl
        | cast l => rw [hPlast, hPcs]; exact (hDcs l).1
      | cast k =>
        induction l using Fin.lastCases with
        | last => rw [hPlast, hPcs]; exact (hDcs k).2
        | cast l =>
          rw [hPcs, hPcs]
          exact hcscs k l (fun h => hkl (by rw [h]))
    · rw [Fin.sum_univ_castSucc, hPlast]
      simp only [hPcs]
      have hk : ∀ k : Fin t, (if k = i then E else blockProj k) =
          blockProj k + (if i = k then E - blockProj i else 0) := by
        intro k
        by_cases h : k = i
        · subst h; simp
        · rw [if_neg h, if_neg (Ne.symm h), add_zero]
      rw [Finset.sum_congr rfl (fun k _ => hk k), Finset.sum_add_distrib,
        Finset.sum_ite_eq Finset.univ i, if_pos (Finset.mem_univ _), sum_blockProj]
      abel
  have h := card_nonzero_le Γ hP
  have hall : Finset.univ.filter (fun k => P k ≠ 0) = Finset.univ := by
    apply Finset.filter_true_of_mem
    intro k _
    induction k using Fin.lastCases with
    | last =>
      rw [hPlast]
      intro h0
      exact hne.2 (sub_eq_zero.1 h0).symm
    | cast k =>
      rw [hPcs]
      split_ifs
      · exact hne.1
      · exact blockProj_ne_zero k
  rw [hall, Finset.card_univ, Fintype.card_fin] at h
  omega


/-- The integral inverse `G⁻¹ Sᵀ G` of an isometry `S` (here `G⁻¹ = adj G` since `det G = 1`). -/
def isoInv (G S : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ) : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ :=
  G.adjugate * Sᵀ * G

/-- The conjugate `S⁻¹ P_j S` of a block projector. -/
def conjProj (G S : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ) (j : Fin t) :
    Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ :=
  isoInv G S * blockProj j * S

variable {Γ : GramData (8 * t)} {S : Matrix (Fin (8 * t)) (Fin (8 * t)) ℤ}

lemma isoInv_mul (hiso : Sᵀ * Γ.G * S = Γ.G) : isoInv Γ.G S * S = 1 := by
  unfold isoInv
  have : Γ.G.adjugate * Sᵀ * Γ.G * S = Γ.G.adjugate * (Sᵀ * Γ.G * S) := by
    simp only [Matrix.mul_assoc]
  rw [this, hiso, Matrix.adjugate_mul, Γ.det_one, one_smul]

lemma mul_isoInv (hiso : Sᵀ * Γ.G * S = Γ.G) : S * isoInv Γ.G S = 1 :=
  mul_eq_one_comm.1 (isoInv_mul hiso)

lemma G_isoInv : Γ.G * isoInv Γ.G S = Sᵀ * Γ.G := by
  unfold isoInv
  rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, Matrix.mul_adjugate, Γ.det_one, one_smul,
    Matrix.one_mul]

lemma isoInv_transpose_G (hiso : Sᵀ * Γ.G * S = Γ.G) : (isoInv Γ.G S)ᵀ * Γ.G = Γ.G * S := by
  calc (isoInv Γ.G S)ᵀ * Γ.G = (isoInv Γ.G S)ᵀ * (Sᵀ * Γ.G * S) := by rw [hiso]
    _ = (S * isoInv Γ.G S)ᵀ * Γ.G * S := by
        rw [Matrix.transpose_mul]; simp only [Matrix.mul_assoc]
    _ = Γ.G * S := by rw [mul_isoInv hiso, Matrix.transpose_one, Matrix.one_mul]

lemma conjProj_orth (hG : R9.IsBlockGram8 Γ.G) (hiso : Sᵀ * Γ.G * S = Γ.G) (j : Fin t) :
    IsOrthProj Γ.G (conjProj Γ.G S j) := by
  unfold conjProj
  refine ⟨?_, ?_⟩
  · have : isoInv Γ.G S * blockProj j * S * (isoInv Γ.G S * blockProj j * S) =
        isoInv Γ.G S * blockProj j * (S * isoInv Γ.G S) * blockProj j * S := by
      simp only [Matrix.mul_assoc]
    rw [this, mul_isoInv hiso, Matrix.mul_one, Matrix.mul_assoc (isoInv Γ.G S) (blockProj j),
      blockProj_mul_self]
  · rw [Matrix.transpose_mul, Matrix.transpose_mul, Matrix.mul_assoc, Matrix.mul_assoc,
      isoInv_transpose_G hiso, ← Matrix.mul_assoc (blockProj j)ᵀ, (blockProj_selfAdj hG j).selfAdj,
      ← Matrix.mul_assoc, ← Matrix.mul_assoc]
    simp only [← Matrix.mul_assoc]
    rw [G_isoInv]

lemma conjProj_mul_of_ne (hiso : Sᵀ * Γ.G * S = Γ.G) {j k : Fin t} (h : j ≠ k) :
    conjProj Γ.G S j * conjProj Γ.G S k = 0 := by
  unfold conjProj
  have : isoInv Γ.G S * blockProj j * S * (isoInv Γ.G S * blockProj k * S) =
      isoInv Γ.G S * (blockProj j * (S * isoInv Γ.G S) * blockProj k) * S := by
    simp only [Matrix.mul_assoc]
  rw [this, mul_isoInv hiso, Matrix.mul_one, blockProj_mul_of_ne h, Matrix.mul_zero,
    Matrix.zero_mul]

lemma sum_conjProj (hiso : Sᵀ * Γ.G * S = Γ.G) : ∑ j, conjProj Γ.G S j = 1 := by
  unfold conjProj
  rw [← Finset.sum_mul, ← Finset.mul_sum, sum_blockProj, Matrix.mul_one, isoInv_mul hiso]

lemma S_conjProj (hiso : Sᵀ * Γ.G * S = Γ.G) (j : Fin t) :
    S * conjProj Γ.G S j = blockProj j * S := by
  unfold conjProj
  rw [← Matrix.mul_assoc, ← Matrix.mul_assoc, mul_isoInv hiso, Matrix.one_mul]

lemma conjProj_ne_zero (hiso : Sᵀ * Γ.G * S = Γ.G) (j : Fin t) : conjProj Γ.G S j ≠ 0 := by
  intro h
  apply blockProj_ne_zero j
  have := S_conjProj hiso j
  rw [h, Matrix.mul_zero] at this
  calc blockProj j = blockProj j * S * isoInv Γ.G S := by
        rw [Matrix.mul_assoc, mul_isoInv hiso, Matrix.mul_one]
    _ = 0 := by rw [← this, Matrix.zero_mul]

/-- For each block `i` there is exactly one `j` with `S⁻¹ P_j S P_i ≠ 0`, and then
`S⁻¹ P_j S P_i = P_i`. -/
lemma exists_unique_conj (hG : R9.IsBlockGram8 Γ.G) (hiso : Sᵀ * Γ.G * S = Γ.G) (i : Fin t) :
    ∃ j, conjProj Γ.G S j * blockProj i = blockProj i ∧
      ∀ k, conjProj Γ.G S k * blockProj i ≠ 0 → k = j := by
  have hcomm : ∀ j, conjProj Γ.G S j * blockProj i = blockProj i * conjProj Γ.G S j :=
    fun j => orthProj_comm Γ.symm Γ.posDef (conjProj_orth hG hiso j) (blockProj_selfAdj hG i)
  have htriv : ∀ j, conjProj Γ.G S j * blockProj i = 0 ∨
      conjProj Γ.G S j * blockProj i = blockProj i := by
    intro j
    have hQ := conjProj_orth hG hiso j
    have hP := blockProj_selfAdj hG i
    apply sub_blockProj_trivial Γ hG i
    · refine ⟨?_, ?_⟩
      · rw [Matrix.mul_assoc, ← Matrix.mul_assoc (blockProj i), ← hcomm, Matrix.mul_assoc,
          hP.idem, ← Matrix.mul_assoc, hQ.idem]
      · rw [Matrix.transpose_mul, Matrix.mul_assoc, hQ.selfAdj, ← Matrix.mul_assoc, hP.selfAdj,
          Matrix.mul_assoc, ← hcomm]
    · rw [Matrix.mul_assoc, hP.idem]
    · rw [hcomm j, ← Matrix.mul_assoc, hP.idem]
  have hex : ∃ j, conjProj Γ.G S j * blockProj i ≠ 0 := by
    by_contra h
    push_neg at h
    apply blockProj_ne_zero i
    calc blockProj i = (∑ j, conjProj Γ.G S j) * blockProj i := by
          rw [sum_conjProj hiso, Matrix.one_mul]
      _ = 0 := by rw [Finset.sum_mul]; exact Finset.sum_eq_zero (fun j _ => h j)
  obtain ⟨j, hj⟩ := hex
  have hj' : conjProj Γ.G S j * blockProj i = blockProj i := (htriv j).resolve_left hj
  refine ⟨j, hj', fun k hk => ?_⟩
  by_contra hkj
  have hk' : conjProj Γ.G S k * blockProj i = blockProj i := (htriv k).resolve_left hk
  apply blockProj_ne_zero i
  calc blockProj i = conjProj Γ.G S k * (conjProj Γ.G S j * blockProj i) := by rw [hj', hk']
    _ = 0 := by rw [← Matrix.mul_assoc, conjProj_mul_of_ne hiso hkj, Matrix.zero_mul]

/-- **Isometries of a block lattice of rank-8 blocks permute the blocks.** Let `G` be a
positive definite even unimodular Gram matrix which is block diagonal with `8 × 8` blocks
(`IsBlockGram8`). Then for every integral isometry `S` of `G` there is a permutation `σ` of the
blocks with `S P_i = P_{σ i} S` for every block projector `P_i`; i.e. `S` maps the `i`-th block
onto the `σ(i)`-th block. No identification of the blocks with `E₈` (and no root system) is
used: the proof is Eichler's indecomposable-vector argument (`orthProj_comm`) together with the
fact that an even unimodular lattice of rank `8` has no orthogonal splitting
(`sub_blockProj_trivial`, from `even_unimodular_rank_ge_eight`). -/
theorem isometry_permutes_blocks (hG : R9.IsBlockGram8 Γ.G) (hiso : Sᵀ * Γ.G * S = Γ.G) :
    ∃ σ : Equiv.Perm (Fin t), ∀ i, S * blockProj i = blockProj (σ i) * S := by
  choose f hf hfu using fun i => exists_unique_conj hG hiso i
  have hsurj : Function.Surjective f := by
    intro j
    have : ∃ i, conjProj Γ.G S j * blockProj i ≠ 0 := by
      by_contra h
      push_neg at h
      apply conjProj_ne_zero hiso j
      calc conjProj Γ.G S j = conjProj Γ.G S j * ∑ i, blockProj i := by
            rw [sum_blockProj, Matrix.mul_one]
        _ = 0 := by rw [Finset.mul_sum]; exact Finset.sum_eq_zero (fun i _ => h i)
    obtain ⟨i, hi⟩ := this
    exact ⟨i, (hfu i j hi).symm⟩
  have hbij : Function.Bijective f := ⟨Finite.injective_iff_surjective.2 hsurj, hsurj⟩
  refine ⟨Equiv.ofBijective f hbij, fun i => ?_⟩
  show S * blockProj i = blockProj (f i) * S
  rw [← S_conjProj hiso]
  have : conjProj Γ.G S (f i) = conjProj Γ.G S (f i) * ∑ k, blockProj k := by
    rw [sum_blockProj, Matrix.mul_one]
  rw [this, Finset.mul_sum, Finset.sum_eq_single i, hf i]
  · intro k _ hki
    by_contra hne
    exact hki (hbij.1 (hfu k (f i) hne).symm)
  · intro h; exact absurd (Finset.mem_univ i) h

/-- Vector form: `S` maps vectors supported on block `i` to vectors supported on block `σ i`. -/
theorem isometry_maps_block (hG : R9.IsBlockGram8 Γ.G) (hiso : Sᵀ * Γ.G * S = Γ.G) :
    ∃ σ : Equiv.Perm (Fin t), ∀ i (x : Fin (8 * t) → ℤ), blockProj i *ᵥ x = x →
      blockProj (σ i) *ᵥ (S *ᵥ x) = S *ᵥ x := by
  obtain ⟨σ, hσ⟩ := isometry_permutes_blocks hG hiso
  refine ⟨σ, fun i x hx => ?_⟩
  rw [Matrix.mulVec_mulVec, ← hσ i, ← Matrix.mulVec_mulVec, hx]

end Blocks

end R10
end B905.LatticeL
