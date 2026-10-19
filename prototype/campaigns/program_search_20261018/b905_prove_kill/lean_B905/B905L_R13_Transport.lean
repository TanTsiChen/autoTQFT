import B905L_R12_E8Unique

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 13 (part 1): transport of Statement L data along an integral equivalence

Let `P, Q` be integral matrices with `P Q = Q P = 1` (so `det P = ±1`) and `Pᵀ G P = G'`.
From a lifted action `L` on `G` we build a lifted action on `G'` with the same group rank `r`:
* matrices `S'_a = Q S_a P = P⁻¹ S_a P`;
* phases `t'_{a,i} = φ_a(P e_i) + 2^r g(S'_a e_i)`, where `φ_a(x) = t_a·x + 2^r F_{S_a}(x)` is
  the phase function of `L` and `g(x) = ∑_{i<j} A_{ij} x_i x_j (mod 2)` is the quadratic
  correction for the change of cocycle matrix, `A = C' − Pᵀ C P` (`C = lowerC G`,
  `C' = lowerC G'`).  The full phase function of the new action is
  `φ'_a(x) = φ_a(P x) + 2^r (g(x) + g(S'_a x))` (`transPhase_eq`).
From fixed-lattice data `F` we build fixed-lattice data on `G'` with bases `U'_a = Q U_a`, the
same ranks `d_a` and the **same bits** `b_a`; the Gram matrices `U'ᵀ G' U' = Uᵀ G U` coincide,
so type zero is preserved element by element (`transFixed_typeZero_iff`).

Consequences:
* `LHolds_transport`: Statement L for `G` and for `G'` are equivalent;
* `LHoldsAt_eight_iff_E8`: `LHoldsAt 8` is equivalent to Statement L for the single Gram matrix
  `E8` (via uniqueness of `E8`, Round 12).
-/

open Matrix

namespace B905.LatticeL
namespace R13

open K11

variable {c r : ℕ}

/-! ### The phase function of arbitrary data -/

/-- The phase function `x ↦ t·x + 2^r F_S(x)` attached to a matrix `S` and a phase vector `t`. -/
def ph (G S : Matrix (Fin c) (Fin c) ℤ) (t : Fin c → ZMod (2 ^ (r + 1))) (x : Fin c → ℤ) :
    ZMod (2 ^ (r + 1)) :=
  ∑ i, t i * ((x i : ℤ) : ZMod (2 ^ (r + 1))) + emb r (Fbit G S x)

lemma phase_eq_ph {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (a : Fin r → ZMod 2)
    (x : Fin c → ℤ) : phase L a x = ph G (L.S a) (L.t a) x := rfl

lemma ph_add (Γ : GramData c) (S : Matrix (Fin c) (Fin c) ℤ) (hS : Sᵀ * Γ.G * S = Γ.G)
    (t : Fin c → ZMod (2 ^ (r + 1))) (x y : Fin c → ℤ) :
    ph Γ.G S t (x + y) = ph Γ.G S t x + ph Γ.G S t y +
      emb r (((x ⬝ᵥ (Dmat Γ.G S *ᵥ y) : ℤ)) : ZMod 2) := by
  unfold ph
  rw [Fbit_add Γ _ hS, emb_add, emb_add]
  simp only [Pi.add_apply, Int.cast_add, mul_add, Finset.sum_add_distrib]
  ring

lemma ph_single (G S : Matrix (Fin c) (Fin c) ℤ) (t : Fin c → ZMod (2 ^ (r + 1))) (i : Fin c) :
    ph G S t (Pi.single i 1) = t i := by
  unfold ph
  rw [single_eq_one_col, Fbit_basis, emb_zero, add_zero]
  exact sum_mul_one_col _ i

/-! ### The quadratic correction for a change of basis -/

/-- `∑_{i<j} E_{ij} x_i x_j (mod 2)`. -/
def upQ (E : Matrix (Fin c) (Fin c) ℤ) (x : Fin c → ℤ) : ZMod 2 :=
  ((∑ i, ∑ j, if i < j then E i j * x i * x j else 0 : ℤ) : ZMod 2)

lemma upQ_add (E : Matrix (Fin c) (Fin c) ℤ) (hE : ∀ i j, E j i = -E i j) (x y : Fin c → ℤ) :
    upQ E (x + y) = upQ E x + upQ E y + (((x ⬝ᵥ (E *ᵥ y)) : ℤ) : ZMod 2) := by
  unfold upQ
  rw [upper_polar E hE x y]
  have h2 : ((2 : ℤ) : ZMod 2) = 0 := by decide
  simp only [Int.cast_add, Int.cast_mul, h2, zero_mul, add_zero]

/-- An integral equivalence of Gram matrices: `P Q = Q P = 1` and `Pᵀ G P = G'`. -/
structure IntEquiv (G G' : Matrix (Fin c) (Fin c) ℤ) where
  P : Matrix (Fin c) (Fin c) ℤ
  Q : Matrix (Fin c) (Fin c) ℤ
  PQ : P * Q = 1
  QP : Q * P = 1
  gram : Pᵀ * G * P = G'

variable {Γ Γ' : GramData c}

/-- The correction matrix `A = C' − Pᵀ C P`. -/
def corrMat (E : IntEquiv Γ.G Γ'.G) : Matrix (Fin c) (Fin c) ℤ :=
  lowerC Γ'.G - E.Pᵀ * lowerC Γ.G * E.P

lemma corrMat_antisymm (E : IntEquiv Γ.G Γ'.G) (i j : Fin c) :
    corrMat E j i = -corrMat E i j := by
  have h : corrMat E + (corrMat E)ᵀ = 0 := by
    calc corrMat E + (corrMat E)ᵀ =
        (lowerC Γ'.G + (lowerC Γ'.G)ᵀ) - E.Pᵀ * (lowerC Γ.G + (lowerC Γ.G)ᵀ) * E.P := by
          simp only [corrMat, Matrix.transpose_sub, Matrix.transpose_mul,
            Matrix.transpose_transpose, Matrix.mul_add, Matrix.add_mul, Matrix.mul_assoc]
          abel
      _ = 0 := by rw [lowerC_add_transpose, lowerC_add_transpose, E.gram, sub_self]
  have := congrFun (congrFun h j) i
  simp only [Matrix.add_apply, Matrix.transpose_apply, Matrix.zero_apply] at this
  linarith

/-- The transported matrix `S' = Q S P`. -/
def conjS (E : IntEquiv Γ.G Γ'.G) (S : Matrix (Fin c) (Fin c) ℤ) : Matrix (Fin c) (Fin c) ℤ :=
  E.Q * S * E.P

lemma P_mul_conjS (E : IntEquiv Γ.G Γ'.G) (S : Matrix (Fin c) (Fin c) ℤ) :
    E.P * conjS E S = S * E.P := by
  rw [conjS, ← Matrix.mul_assoc, ← Matrix.mul_assoc, E.PQ, Matrix.one_mul]

lemma conjS_isometry (E : IntEquiv Γ.G Γ'.G) (S : Matrix (Fin c) (Fin c) ℤ)
    (hS : Sᵀ * Γ.G * S = Γ.G) : (conjS E S)ᵀ * Γ'.G * conjS E S = Γ'.G := by
  rw [← E.gram]
  have h : (conjS E S)ᵀ * (E.Pᵀ * Γ.G * E.P) * conjS E S =
      (E.P * conjS E S)ᵀ * Γ.G * (E.P * conjS E S) := by
    simp only [Matrix.transpose_mul, Matrix.mul_assoc]
  rw [h, P_mul_conjS]
  simp only [Matrix.transpose_mul, Matrix.mul_assoc]
  rw [← Matrix.mul_assoc Γ.G S E.P, ← Matrix.mul_assoc Sᵀ (Γ.G * S) E.P,
    ← Matrix.mul_assoc Sᵀ Γ.G S, hS]

lemma conjS_mul (E : IntEquiv Γ.G Γ'.G) (S T : Matrix (Fin c) (Fin c) ℤ) :
    conjS E (S * T) = conjS E S * conjS E T := by
  simp only [conjS, Matrix.mul_assoc]
  rw [← Matrix.mul_assoc E.P E.Q, E.PQ, Matrix.one_mul]

lemma conjS_one (E : IntEquiv Γ.G Γ'.G) : conjS E 1 = 1 := by
  rw [conjS, Matrix.mul_one, E.QP]

/-- The key matrix identity `D'_{S'} = Pᵀ D_S P + A − S'ᵀ A S'`. -/
lemma Dmat_conjS (E : IntEquiv Γ.G Γ'.G) (S : Matrix (Fin c) (Fin c) ℤ) :
    Dmat Γ'.G (conjS E S) =
      E.Pᵀ * Dmat Γ.G S * E.P + corrMat E - (conjS E S)ᵀ * corrMat E * conjS E S := by
  have hC : lowerC Γ'.G = corrMat E + E.Pᵀ * lowerC Γ.G * E.P := by
    rw [corrMat, sub_add_cancel]
  have h1 : (conjS E S)ᵀ * (E.Pᵀ * lowerC Γ.G * E.P) * conjS E S =
      E.Pᵀ * (Sᵀ * lowerC Γ.G * S) * E.P := by
    have : (conjS E S)ᵀ * (E.Pᵀ * lowerC Γ.G * E.P) * conjS E S =
        (E.P * conjS E S)ᵀ * lowerC Γ.G * (E.P * conjS E S) := by
      simp only [Matrix.transpose_mul, Matrix.mul_assoc]
    rw [this, P_mul_conjS]
    simp only [Matrix.transpose_mul, Matrix.mul_assoc]
  have h2 : Dmat Γ'.G (conjS E S) = lowerC Γ'.G -
      ((conjS E S)ᵀ * corrMat E * conjS E S +
        (conjS E S)ᵀ * (E.Pᵀ * lowerC Γ.G * E.P) * conjS E S) := by
    rw [Dmat]
    congr 1
    conv_lhs => rw [hC]
    rw [Matrix.mul_add, Matrix.add_mul]
  rw [h2, h1, hC, Dmat]
  simp only [Matrix.mul_sub, Matrix.sub_mul]
  abel

/-- The correction `g(x) = ∑_{i<j} A_{ij} x_i x_j (mod 2)`. -/
def gcorr (E : IntEquiv Γ.G Γ'.G) (x : Fin c → ℤ) : ZMod 2 := upQ (corrMat E) x

/-- The transported phase function `φ'_a(x) = φ_a(P x) + 2^r (g(x) + g(S'_a x))`. -/
def tph (E : IntEquiv Γ.G Γ'.G) (S : Matrix (Fin c) (Fin c) ℤ) (t : Fin c → ZMod (2 ^ (r + 1)))
    (x : Fin c → ℤ) : ZMod (2 ^ (r + 1)) :=
  ph Γ.G S t (E.P *ᵥ x) + emb r (gcorr E x + gcorr E (conjS E S *ᵥ x))

lemma dot_conj (M N : Matrix (Fin c) (Fin c) ℤ) (x y : Fin c → ℤ) :
    (N *ᵥ x) ⬝ᵥ (M *ᵥ (N *ᵥ y)) = x ⬝ᵥ ((Nᵀ * M * N) *ᵥ y) := by
  rw [← Matrix.mulVec_mulVec, ← Matrix.mulVec_mulVec, Matrix.dotProduct_mulVec x,
    Matrix.vecMul_transpose]

lemma tph_add (E : IntEquiv Γ.G Γ'.G) (S : Matrix (Fin c) (Fin c) ℤ) (hS : Sᵀ * Γ.G * S = Γ.G)
    (t : Fin c → ZMod (2 ^ (r + 1))) (x y : Fin c → ℤ) :
    tph E S t (x + y) = tph E S t x + tph E S t y +
      emb r (((x ⬝ᵥ (Dmat Γ'.G (conjS E S) *ᵥ y) : ℤ)) : ZMod 2) := by
  unfold tph gcorr
  rw [Matrix.mulVec_add, ph_add Γ S hS, Matrix.mulVec_add, upQ_add _ (corrMat_antisymm E),
    upQ_add _ (corrMat_antisymm E), Dmat_conjS, Matrix.sub_mulVec, Matrix.add_mulVec,
    dotProduct_sub, dotProduct_add, dot_conj (Dmat Γ.G S) E.P,
    dot_conj (corrMat E) (conjS E S)]
  have e2 : ∀ u : ZMod 2, -u = u := by decide
  simp only [Int.cast_add, sub_eq_add_neg, Int.cast_neg, e2, emb_add]
  ring

lemma tph_eq (E : IntEquiv Γ.G Γ'.G) (S : Matrix (Fin c) (Fin c) ℤ) (hS : Sᵀ * Γ.G * S = Γ.G)
    (t : Fin c → ZMod (2 ^ (r + 1))) :
    ph Γ'.G (conjS E S) (fun i => tph E S t (Pi.single i 1)) = tph E S t := by
  apply eq_of_same_polar
  · intro x y
    rw [ph_add Γ' _ (conjS_isometry E S hS), tph_add E S hS]
    abel
  · intro i
    rw [ph_single]

/-! ### The transported lifted action -/

/-- The transported phases `t'_{a,i} = φ'_a(e_i)`. -/
def transT (E : IntEquiv Γ.G Γ'.G) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2) :
    Fin c → ZMod (2 ^ (r + 1)) :=
  fun i => tph E (L.S a) (L.t a) (Pi.single i 1)

lemma transPhase_eq (E : IntEquiv Γ.G Γ'.G) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (x : Fin c → ℤ) :
    ph Γ'.G (conjS E (L.S a)) (transT E L a) x = tph E (L.S a) (L.t a) x :=
  congrFun (tph_eq E (L.S a) (L.isometry a) (L.t a)) x

lemma tph_cocycle (E : IntEquiv Γ.G Γ'.G) (L : LiftedAction Γ.G r) (a b : Fin r → ZMod 2)
    (x : Fin c → ℤ) :
    tph E (L.S (a + b)) (L.t (a + b)) x =
      tph E (L.S b) (L.t b) x + tph E (L.S a) (L.t a) (conjS E (L.S b) *ᵥ x) := by
  have h1 : E.P *ᵥ (conjS E (L.S b) *ᵥ x) = L.S b *ᵥ (E.P *ᵥ x) := by
    rw [Matrix.mulVec_mulVec, Matrix.mulVec_mulVec, P_mul_conjS]
  have h2 : conjS E (L.S (a + b)) *ᵥ x = conjS E (L.S a) *ᵥ (conjS E (L.S b) *ᵥ x) := by
    rw [L.S_add, conjS_mul, Matrix.mulVec_mulVec]
  unfold tph
  rw [← phase_eq_ph, ← phase_eq_ph, ← phase_eq_ph, phase_cocycle Γ L a b, h1, h2]
  simp only [emb_add]
  have := emb_self_add (r := r) (gcorr E (conjS E (L.S b) *ᵥ x))
  linear_combination (-1 : ZMod (2 ^ (r + 1))) * this

/-- **The transported lifted action** on `G'`: `S'_a = Q S_a P`, phases `transT`. -/
def transAction (E : IntEquiv Γ.G Γ'.G) (L : LiftedAction Γ.G r) : LiftedAction Γ'.G r where
  S a := conjS E (L.S a)
  t a := transT E L a
  S_zero := by rw [L.S_zero, conjS_one]
  t_zero := by
    funext i
    simp only [transT, tph, L.S_zero, conjS_one, Matrix.one_mulVec]
    rw [CharTwo.add_self_eq_zero, emb_zero, add_zero, L.t_zero, Pi.zero_apply]
    unfold ph
    rw [Fbit_one, emb_zero]
    simp
  isometry a := conjS_isometry E (L.S a) (L.isometry a)
  S_add a b := by rw [L.S_add, conjS_mul]
  cocycle a b i := by
    have h := tph_cocycle E L a b (Pi.single i 1)
    rw [← transPhase_eq E L, ← transPhase_eq E L, ← transPhase_eq E L, ph_single, ph_single,
      mulVec_single_one_eq] at h
    rw [h]
    unfold ph
    rw [add_assoc]
    rfl
  faithful a hS ht := by
    have hS1 : L.S a = 1 := by
      have : E.P * conjS E (L.S a) * E.Q = L.S a := by
        rw [P_mul_conjS, Matrix.mul_assoc, E.PQ, Matrix.mul_one]
      rw [← this, hS, Matrix.mul_one, E.PQ]
    apply L.faithful a hS1
    have h0 : ∀ i, ∑ j, L.t a j * ((E.P j i : ℤ) : ZMod (2 ^ (r + 1))) = 0 := by
      intro i
      have := congrFun ht i
      simp only [transT, tph, hS1, conjS_one, Matrix.one_mulVec] at this
      rw [CharTwo.add_self_eq_zero, emb_zero, add_zero, Pi.zero_apply] at this
      unfold ph at this
      rw [Fbit_one, emb_zero, add_zero, mulVec_single_one_eq] at this
      exact this
    funext k
    have hk : L.t a k = ∑ i, (∑ j, L.t a j * ((E.P j i : ℤ) : ZMod (2 ^ (r + 1)))) *
        ((E.Q i k : ℤ) : ZMod (2 ^ (r + 1))) := by
      have hPQ : ∀ j, ∑ i, ((E.P j i : ℤ) : ZMod (2 ^ (r + 1))) *
          ((E.Q i k : ℤ) : ZMod (2 ^ (r + 1))) =
          (((1 : Matrix (Fin c) (Fin c) ℤ) j k : ℤ) : ZMod (2 ^ (r + 1))) := by
        intro j
        rw [← E.PQ, Matrix.mul_apply]
        push_cast
        rfl
      simp only [Finset.sum_mul, mul_assoc]
      rw [Finset.sum_comm]
      simp only [← Finset.mul_sum, hPQ]
      exact (sum_mul_one_col _ k).symm
    rw [hk, Pi.zero_apply]
    simp [h0]

/-! ### The transported fixed-lattice data -/

/-- **The transported fixed-lattice data**: bases `Q U_a`, the same ranks and the same bits. -/
def transFixed (E : IntEquiv Γ.G Γ'.G) {L : LiftedAction Γ.G r} (F : FixedData L) :
    FixedData (transAction E L) where
  d := F.d
  U a := E.Q * F.U a
  U_fixed a := by
    show (conjS E (L.S a) - 1) * (E.Q * F.U a) = 0
    have : conjS E (L.S a) - 1 = E.Q * (L.S a - 1) * E.P := by
      rw [conjS, Matrix.mul_sub, Matrix.sub_mul, Matrix.mul_one, E.QP]
    rw [this, Matrix.mul_assoc, Matrix.mul_assoc, ← Matrix.mul_assoc E.P, E.PQ, Matrix.one_mul,
      F.U_fixed, Matrix.mul_zero]
  U_spans a x hx := by
    have hx' : (L.S a - 1) *ᵥ (E.P *ᵥ x) = 0 := by
      have h1 : E.P *ᵥ ((conjS E (L.S a) - 1) *ᵥ x) = (L.S a - 1) *ᵥ (E.P *ᵥ x) := by
        rw [Matrix.mulVec_mulVec, Matrix.mulVec_mulVec, Matrix.mul_sub, Matrix.sub_mul,
          P_mul_conjS, Matrix.mul_one, Matrix.one_mul]
      rw [← h1]
      have : (conjS E (L.S a) - 1) *ᵥ x = 0 := hx
      rw [this, Matrix.mulVec_zero]
    obtain ⟨y, hy⟩ := F.U_spans a _ hx'
    refine ⟨y, ?_⟩
    rw [← Matrix.mulVec_mulVec, hy, Matrix.mulVec_mulVec, E.QP, Matrix.one_mulVec]
  U_indep a := by
    intro y z h
    apply F.U_indep a
    have h' : E.P *ᵥ ((E.Q * F.U a) *ᵥ y) = E.P *ᵥ ((E.Q * F.U a) *ᵥ z) := by rw [h]
    simp only [Matrix.mulVec_mulVec, ← Matrix.mul_assoc, E.PQ, Matrix.one_mul] at h'
    exact h'
  b := F.b
  b_spec a j := by
    have hfix : conjS E (L.S a) *ᵥ ((fun i => (E.Q * F.U a) i j)) =
        (fun i => (E.Q * F.U a) i j) := by
      rw [← mulVec_single_one_eq, Matrix.mulVec_mulVec, conjS, Matrix.mul_assoc,
        Matrix.mul_assoc, ← Matrix.mul_assoc E.P, E.PQ, Matrix.one_mul]
      have hU : L.S a * F.U a = F.U a := by
        have := F.U_fixed a
        rw [Matrix.sub_mul, Matrix.one_mul, sub_eq_zero] at this
        exact this
      rw [hU]
    have h := transPhase_eq E L a (fun i => (E.Q * F.U a) i j)
    unfold tph at h
    rw [hfix, CharTwo.add_self_eq_zero, emb_zero, add_zero,
      ← mulVec_single_one_eq, Matrix.mulVec_mulVec, ← Matrix.mul_assoc, E.PQ, Matrix.one_mul,
      mulVec_single_one_eq] at h
    have hb := F.b_spec a j
    show ph Γ'.G (conjS E (L.S a)) (transT E L a) (fun i => (E.Q * F.U a) i j) = _
    rw [h, mulVec_single_one_eq]
    exact hb

lemma transFixed_gram (E : IntEquiv Γ.G Γ'.G) {L : LiftedAction Γ.G r} (F : FixedData L)
    (a : Fin r → ZMod 2) :
    ((transFixed E F).U a)ᵀ * Γ'.G * (transFixed E F).U a = (F.U a)ᵀ * Γ.G * F.U a := by
  show (E.Q * F.U a)ᵀ * Γ'.G * (E.Q * F.U a) = _
  have : (E.Q * F.U a)ᵀ * (E.Pᵀ * Γ.G * E.P) * (E.Q * F.U a) =
      (F.U a)ᵀ * (E.P * E.Q)ᵀ * Γ.G * ((E.P * E.Q) * F.U a) := by
    simp only [Matrix.transpose_mul, Matrix.mul_assoc]
  rw [E.gram, E.PQ, Matrix.transpose_one, Matrix.mul_one, Matrix.one_mul] at this
  exact this

/-- **Type zero is preserved**, element by element. -/
theorem transFixed_typeZero_iff (E : IntEquiv Γ.G Γ'.G) {L : LiftedAction Γ.G r}
    (F : FixedData L) (a : Fin r → ZMod 2) : TypeZero (transFixed E F) a ↔ TypeZero F a := by
  unfold TypeZero shiftNorm
  rw [transFixed_gram]
  rfl

/-! ### Consequences -/

/-- The inverse equivalence. -/
def IntEquiv.symm (E : IntEquiv Γ.G Γ'.G) : IntEquiv Γ'.G Γ.G where
  P := E.Q
  Q := E.P
  PQ := E.QP
  QP := E.PQ
  gram := by
    have : E.Qᵀ * (E.Pᵀ * Γ.G * E.P) * E.Q = (E.P * E.Q)ᵀ * Γ.G * (E.P * E.Q) := by
      simp only [Matrix.transpose_mul, Matrix.mul_assoc]
    rw [E.gram, E.PQ, Matrix.transpose_one, Matrix.one_mul, Matrix.mul_one] at this
    exact this

/-- **Transport of Statement L data.** Every lifted action with fixed-lattice data, all of whose
nonzero elements have type zero, on `G` yields one on `G'` with the same group rank `r`. -/
theorem exists_transport (E : IntEquiv Γ.G Γ'.G) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) :
    ∃ (L' : LiftedAction Γ'.G r) (F' : FixedData L'),
      (∀ a, L'.S a = E.Q * L.S a * E.P) ∧ (∀ a, F'.d a = F.d a) ∧
      (∀ a, a ≠ 0 → TypeZero F' a) :=
  ⟨transAction E L, transFixed E F, fun _ => rfl, fun _ => rfl,
    fun a ha => (transFixed_typeZero_iff E F a).2 (hT a ha)⟩

/-- Statement L for one Gram matrix `G` at group rank `r`. -/
def LHoldsFor (G : Matrix (Fin c) (Fin c) ℤ) (r : ℕ) : Prop :=
  ∀ (L : LiftedAction G r) (F : FixedData L), (∀ a, a ≠ 0 → TypeZero F a) → 8 * r ≤ 5 * c

/-- Statement L is invariant under integral equivalence of Gram matrices. -/
theorem LHoldsFor_transport (E : IntEquiv Γ.G Γ'.G) (r : ℕ) :
    LHoldsFor Γ.G r ↔ LHoldsFor Γ'.G r := by
  constructor
  · intro h L F hT
    obtain ⟨L', F', -, -, hT'⟩ := exists_transport E.symm L F hT
    exact h L' F' hT'
  · intro h L F hT
    obtain ⟨L', F', -, -, hT'⟩ := exists_transport E L F hT
    exact h L' F' hT'

/-- A unimodular `P` with `Pᵀ G P = G'` gives an integral equivalence. -/
def intEquivOfDet (P : Matrix (Fin c) (Fin c) ℤ) (hP : P.det = 1 ∨ P.det = -1)
    (hgram : Pᵀ * Γ.G * P = Γ'.G) : IntEquiv Γ.G Γ'.G where
  P := P
  Q := P.det • P.adjugate
  PQ := by
    rw [Matrix.mul_smul, Matrix.mul_adjugate, smul_smul]
    rcases hP with h | h <;> rw [h] <;> simp
  QP := by
    rw [Matrix.smul_mul, Matrix.adjugate_mul, smul_smul]
    rcases hP with h | h <;> rw [h] <;> simp
  gram := hgram

/-- **`LHoldsAt 8` is Statement L for the single Gram matrix `E8`.** -/
theorem LHoldsAt_eight_iff_E8 : LHoldsAt 8 ↔ ∀ r, r ≤ 16 → LHoldsFor E8 r := by
  constructor
  · intro h r hr L F hT
    exact h r (by norm_num) (by norm_num) hr E8Data L F hT
  · intro h r _ _ hr Γ L F hT
    obtain ⟨P, hP, hdet⟩ := R12.gramData8_equiv_E8_unimodular Γ
    have E : IntEquiv Γ.G E8Data.G := intEquivOfDet P hdet hP
    exact (LHoldsFor_transport E r).2 (h r (by omega)) L F hT

end R13
end B905.LatticeL
