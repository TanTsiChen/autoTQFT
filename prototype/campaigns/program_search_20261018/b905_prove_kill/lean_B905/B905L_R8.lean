import B905L_Milgram

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 8: peeling and toral transport at the lattice level

Continuation of `B905L_Milgram.lean`.
-/

open Matrix

namespace B905.LatticeL
namespace R8

open K11

variable {c r r0 : ℕ} {G : Matrix (Fin c) (Fin c) ℤ}

/-! ## Part 1: restriction of a lifted action to a subgroup (phase renormalization) -/

/-- Integer representatives `0 ≤ T_a,i < 2^(r+1)` of the phases. -/
def tZ (L : LiftedAction G r) (a : Fin r → ZMod 2) : Fin c → ℤ := fun i => ((L.t a i).val : ℤ)

lemma cast_tZ (L : LiftedAction G r) (a : Fin r → ZMod 2) (i : Fin c) :
    ((tZ L a i : ℤ) : ZMod (2 ^ (r + 1))) = L.t a i := by
  simp [tZ]

lemma tZ_zero (L : LiftedAction G r) : tZ L 0 = 0 := by
  funext i; simp [tZ, L.t_zero]

/-- The cocycle law for the integer representatives, modulo `2^(r+1)`. -/
lemma cocycle_int (L : LiftedAction G r) (a b : Fin r → ZMod 2) (i : Fin c) :
    ∃ z : ℤ, tZ L (a + b) i = tZ L b i + vecMul (tZ L a) (L.S b) i +
      2 ^ r * ((Fbit G (L.S a) (fun k => L.S b k i)).val : ℤ) + 2 ^ (r + 1) * z := by
  have h := L.cocycle a b i
  rw [← cast_tZ, ← cast_tZ L b] at h
  have e : ∑ j, L.t a j * ((L.S b j i : ℤ) : ZMod (2 ^ (r + 1))) =
      ((vecMul (tZ L a) (L.S b) i : ℤ) : ZMod (2 ^ (r + 1))) := by
    simp only [vecMul, dotProduct, Int.cast_sum, Int.cast_mul, cast_tZ]
  rw [e] at h
  have h2 : ((tZ L (a + b) i : ℤ) : ZMod (2 ^ (r + 1))) =
      (((tZ L b i + vecMul (tZ L a) (L.S b) i +
        2 ^ r * ((Fbit G (L.S a) (fun k => L.S b k i)).val : ℤ)) : ℤ) : ZMod (2 ^ (r + 1))) := by
    rw [h]; push_cast; ring
  obtain ⟨z, hz⟩ := (ZMod.intCast_eq_intCast_iff_dvd_sub _ _ _).1 h2
  refine ⟨-z, ?_⟩
  push_cast at hz
  linarith

lemma cocycle_dvd (L : LiftedAction G r) (a b : Fin r → ZMod 2) (i : Fin c) :
    (2 ^ r : ℤ) ∣ tZ L (a + b) i - tZ L b i - vecMul (tZ L a) (L.S b) i := by
  obtain ⟨z, hz⟩ := cocycle_int L a b i
  exact ⟨((Fbit G (L.S a) (fun k => L.S b k i)).val : ℤ) + 2 * z, by rw [hz]; ring⟩

variable (ι : (Fin r0 → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2))

/-- `Σ = ∑_{b ∈ A₀} T_b`. -/
def sigmaZ (L : LiftedAction G r) : Fin c → ℤ := ∑ b, tZ L (ι b)

/-- The renormalized numerator `2^{r₀} T_a − (Σ − Σ S_a)`; it is divisible by `2^r`. -/
def numZ (L : LiftedAction G r) (a : Fin r0 → ZMod 2) : Fin c → ℤ :=
  (2 ^ r0 : ℤ) • tZ L (ι a) - (sigmaZ ι L - vecMul (sigmaZ ι L) (L.S (ι a)))

lemma card_F2_fun (n : ℕ) : Fintype.card (Fin n → ZMod 2) = 2 ^ n := by
  rw [Fintype.card_fun, ZMod.card, Fintype.card_fin]

lemma numZ_dvd (L : LiftedAction G r) (a : Fin r0 → ZMod 2) (i : Fin c) :
    (2 ^ r : ℤ) ∣ numZ ι L a i := by
  have hsum : (2 ^ r : ℤ) ∣ ∑ b : Fin r0 → ZMod 2,
      (tZ L (ι b + ι a) i - tZ L (ι a) i - vecMul (tZ L (ι b)) (L.S (ι a)) i) :=
    Finset.dvd_sum (fun b _ => cocycle_dvd L (ι b) (ι a) i)
  have e1 : ∑ b : Fin r0 → ZMod 2, tZ L (ι b + ι a) i = sigmaZ ι L i := by
    simp only [sigmaZ, Finset.sum_apply]
    exact Fintype.sum_equiv (Equiv.addRight a) _ _ (fun b => by simp [map_add])
  have e2 : ∑ b : Fin r0 → ZMod 2, vecMul (tZ L (ι b)) (L.S (ι a)) i =
      vecMul (sigmaZ ι L) (L.S (ι a)) i := by
    simp only [sigmaZ, vecMul, dotProduct, Finset.sum_apply, Finset.sum_mul]
    rw [Finset.sum_comm]
  rw [Finset.sum_sub_distrib, Finset.sum_sub_distrib, e1, e2, Finset.sum_const, Finset.card_univ,
    card_F2_fun] at hsum
  have e3 : numZ ι L a i = -(sigmaZ ι L i - (2 ^ r0) • tZ L (ι a) i -
      vecMul (sigmaZ ι L) (L.S (ι a)) i) := by
    simp only [numZ, Pi.sub_apply, Pi.smul_apply, smul_eq_mul, nsmul_eq_mul]
    push_cast; ring
  rw [e3]
  exact (dvd_neg).2 hsum

/-- The renormalized integer phases `N_a = numZ_a / 2^r`. -/
def nZ (L : LiftedAction G r) (a : Fin r0 → ZMod 2) : Fin c → ℤ := fun i => numZ ι L a i / 2 ^ r

lemma two_pow_mul_nZ (L : LiftedAction G r) (a : Fin r0 → ZMod 2) (i : Fin c) :
    2 ^ r * nZ ι L a i = numZ ι L a i :=
  Int.mul_ediv_cancel' (numZ_dvd ι L a i)

lemma nZ_cocycle (L : LiftedAction G r) (a b : Fin r0 → ZMod 2) (i : Fin c) :
    ∃ z : ℤ, nZ ι L (a + b) i = nZ ι L b i + vecMul (nZ ι L a) (L.S (ι b)) i +
      2 ^ r0 * ((Fbit G (L.S (ι a)) (fun k => L.S (ι b) k i)).val : ℤ) + 2 ^ (r0 + 1) * z := by
  obtain ⟨z, hz⟩ := cocycle_int L (ι a) (ι b) i
  refine ⟨z, ?_⟩
  have hpos : (2 ^ r : ℤ) ≠ 0 := by positivity
  apply mul_left_cancel₀ hpos
  have hv : 2 ^ r * vecMul (nZ ι L a) (L.S (ι b)) i = vecMul (numZ ι L a) (L.S (ι b)) i := by
    simp only [vecMul, dotProduct, Finset.mul_sum, ← two_pow_mul_nZ ι L a]
    refine Finset.sum_congr rfl (fun j _ => ?_); ring
  have hS : L.S (ι (a + b)) = L.S (ι a) * L.S (ι b) := by rw [map_add, L.S_add]
  have key : numZ ι L (a + b) i - numZ ι L b i - vecMul (numZ ι L a) (L.S (ι b)) i =
      2 ^ r0 * (tZ L (ι a + ι b) i - tZ L (ι b) i - vecMul (tZ L (ι a)) (L.S (ι b)) i) := by
    have e : vecMul (numZ ι L a) (L.S (ι b)) = (2 ^ r0 : ℤ) • vecMul (tZ L (ι a)) (L.S (ι b)) -
        (vecMul (sigmaZ ι L) (L.S (ι b)) - vecMul (sigmaZ ι L) (L.S (ι a) * L.S (ι b))) := by
      rw [numZ, Matrix.sub_vecMul, Matrix.sub_vecMul, Matrix.smul_vecMul, Matrix.vecMul_vecMul]
    rw [e]
    simp only [numZ, map_add, L.S_add, Pi.sub_apply, Pi.smul_apply, smul_eq_mul]
    ring
  have : 2 ^ r * nZ ι L (a + b) i = 2 ^ r * (nZ ι L b i + vecMul (nZ ι L a) (L.S (ι b)) i +
      2 ^ r0 * ((Fbit G (L.S (ι a)) (fun k => L.S (ι b) k i)).val : ℤ) +
        2 ^ (r0 + 1) * z) := by
    rw [mul_add, mul_add, mul_add, hv, two_pow_mul_nZ, two_pow_mul_nZ]
    have k2 := key
    rw [hz] at k2
    linear_combination k2
  exact this

lemma numZ_of_S_one (L : LiftedAction G r) (a : Fin r0 → ZMod 2) (ha : L.S (ι a) = 1) :
    numZ ι L a = (2 ^ r0 : ℤ) • tZ L (ι a) := by
  simp [numZ, ha]

lemma numZ_zero (L : LiftedAction G r) : numZ ι L 0 = 0 := by
  rw [numZ_of_S_one ι L 0 (by rw [map_zero, L.S_zero]), map_zero, tZ_zero, smul_zero]

/-- **Restriction of a lifted action to a subgroup** `ι : F₂^{r₀} ↪ F₂^r`, with the phases
renormalized to `ℤ/2^{r₀+1}`: `t'_a = (2^{r₀} T_{ιa} − (I − S_{ιa}ᵀ) Σ_b T_{ιb}) / 2^r`.
This is the lattice form of "conjugate by a torus element to make all lift phases
`2^{r₀+1}`-th roots of unity". -/
def restrictSub (L : LiftedAction G r) (hι : Function.Injective ι) : LiftedAction G r0 where
  S a := L.S (ι a)
  t a i := ((nZ ι L a i : ℤ) : ZMod (2 ^ (r0 + 1)))
  S_zero := by rw [map_zero, L.S_zero]
  t_zero := by
    funext i
    simp only [nZ, numZ_zero, Pi.zero_apply, Int.zero_ediv, Int.cast_zero]
  isometry a := L.isometry _
  S_add a b := by rw [map_add, L.S_add]
  cocycle a b i := by
    obtain ⟨z, hz⟩ := nZ_cocycle ι L a b i
    rw [hz]
    have h2 : ((2 ^ (r0 + 1) * z : ℤ) : ZMod (2 ^ (r0 + 1))) = 0 := by
      rw [Int.cast_mul]
      have : ((2 ^ (r0 + 1) : ℤ) : ZMod (2 ^ (r0 + 1))) = 0 := by
        rw [Int.cast_pow, Int.cast_ofNat]
        exact_mod_cast ZMod.natCast_self (2 ^ (r0 + 1))
      rw [this, zero_mul]
    push_cast
    rw [show ((2 : ZMod (2 ^ (r0 + 1))) ^ (r0 + 1) * (z : ZMod (2 ^ (r0 + 1)))) = 0 by
      have := h2; push_cast at this; exact this, add_zero]
    simp only [vecMul, dotProduct, Int.cast_sum, Int.cast_mul]
  faithful a hS ht := by
    apply hι
    rw [map_zero]
    apply L.faithful _ hS
    funext i
    have hti := congrFun ht i
    simp only [Pi.zero_apply] at hti
    have hn := two_pow_mul_nZ ι L a i
    rw [numZ_of_S_one ι L a hS, Pi.smul_apply, smul_eq_mul] at hn
    obtain ⟨k, hk⟩ := (ZMod.intCast_zmod_eq_zero_iff_dvd _ _).1 hti
    rw [← cast_tZ, Pi.zero_apply]
    apply (ZMod.intCast_zmod_eq_zero_iff_dvd _ _).2
    refine ⟨k, ?_⟩
    have hpos : (2 ^ r0 : ℤ) ≠ 0 := by positivity
    apply mul_left_cancel₀ hpos
    rw [← hn, hk]
    push_cast
    ring

lemma restrictSub_S (L : LiftedAction G r) (hι : Function.Injective ι) (a : Fin r0 → ZMod 2) :
    (restrictSub ι L hι).S a = L.S (ι a) := rfl

/-- The fixed-lattice data restrict along with the action: same bases, same bits. -/
def restrictSubFixed {L : LiftedAction G r} (F : FixedData L) (hι : Function.Injective ι) :
    FixedData (restrictSub ι L hι) where
  d a := F.d (ι a)
  U a := F.U (ι a)
  U_fixed a := F.U_fixed (ι a)
  U_spans a := F.U_spans (ι a)
  U_indep a := F.U_indep (ι a)
  b a := F.b (ι a)
  b_spec a j := by
    have h := F.b_spec (ι a) j
    show ∑ i, ((nZ ι L a i : ℤ) : ZMod (2 ^ (r0 + 1))) * ((F.U (ι a) i j : ℤ) : ZMod (2 ^ (r0 + 1)))
      + 2 ^ r0 * (((Fbit G (L.S (ι a)) (fun i => F.U (ι a) i j)).val : ℕ) : ZMod (2 ^ (r0 + 1))) =
      2 ^ r0 * (((F.b (ι a) j).val : ℕ) : ZMod (2 ^ (r0 + 1)))
    set u : Fin c → ℤ := fun i => F.U (ι a) i j with hu
    have hfix : L.S (ι a) *ᵥ u = u := by
      have := fixed_mulVec (L.S (ι a)) (F.U (ι a)) (F.U_fixed (ι a)) (Pi.single j 1)
      rwa [mulVec_single_one_eq] at this
    set f : ℤ := ((Fbit G (L.S (ι a)) u).val : ℤ)
    set β : ℤ := ((F.b (ι a) j).val : ℤ)
    -- integer form of the old bit equation
    have h1 : (((tZ L (ι a) ⬝ᵥ u + 2 ^ r * f : ℤ)) : ZMod (2 ^ (r + 1))) =
        ((2 ^ r * β : ℤ) : ZMod (2 ^ (r + 1))) := by
      push_cast
      simp only [dotProduct, Int.cast_sum, Int.cast_mul, cast_tZ]
      simpa only [f, β, Int.cast_natCast] using h
    obtain ⟨z, hz⟩ := (ZMod.intCast_eq_intCast_iff_dvd_sub _ _ _).1 h1
    push_cast at hz
    -- the new numerator on `u`
    have hσ : (sigmaZ ι L - vecMul (sigmaZ ι L) (L.S (ι a))) ⬝ᵥ u = 0 := by
      rw [sub_dotProduct, ← Matrix.dotProduct_mulVec, hfix, sub_self]
    have hN : 2 ^ r * (nZ ι L a ⬝ᵥ u) = 2 ^ r0 * (tZ L (ι a) ⬝ᵥ u) := by
      have : 2 ^ r * (nZ ι L a ⬝ᵥ u) = numZ ι L a ⬝ᵥ u := by
        simp only [dotProduct, Finset.mul_sum, ← two_pow_mul_nZ ι L a]
        refine Finset.sum_congr rfl (fun i _ => ?_); ring
      rw [this, numZ, sub_dotProduct, hσ, sub_zero, smul_dotProduct, smul_eq_mul]
    have hN2 : nZ ι L a ⬝ᵥ u = 2 ^ r0 * (β - f) + 2 ^ (r0 + 1) * (-z) := by
      have hpos : (2 ^ r : ℤ) ≠ 0 := by positivity
      apply mul_left_cancel₀ hpos
      rw [hN]
      have : tZ L (ι a) ⬝ᵥ u = 2 ^ r * (β - f) + 2 ^ (r + 1) * (-z) := by
        rw [pow_succ] at hz ⊢; linarith
      rw [this]; ring
    have h3 : ∑ i, ((nZ ι L a i : ℤ) : ZMod (2 ^ (r0 + 1))) *
        ((F.U (ι a) i j : ℤ) : ZMod (2 ^ (r0 + 1))) =
        ((nZ ι L a ⬝ᵥ u : ℤ) : ZMod (2 ^ (r0 + 1))) := by
      simp only [dotProduct, Int.cast_sum, Int.cast_mul, hu]
    rw [h3, hN2]
    have h0 : ((2 : ZMod (2 ^ (r0 + 1))) ^ (r0 + 1)) = 0 := by
      exact_mod_cast ZMod.natCast_self (2 ^ (r0 + 1))
    push_cast
    rw [h0]
    simp only [f, β, Int.cast_natCast]
    ring

lemma restrictSub_typeZero {L : LiftedAction G r} (F : FixedData L) (hι : Function.Injective ι)
    (a : Fin r0 → ZMod 2) : TypeZero (restrictSubFixed ι F hι) a ↔ TypeZero F (ι a) := Iff.rfl

end R8
end B905.LatticeL

/-! ## Part 2: block-diagonal (orthogonal) decompositions `ℤ^{n+m} = ℤ^n ⊥ ℤ^m` -/

namespace B905.LatticeL
namespace R8

open K11

section Block

/-- The lower-right block. -/
def subR (n m n' m' : ℕ) (M : Matrix (Fin (n + m)) (Fin (n' + m')) ℤ) :
    Matrix (Fin m) (Fin m') ℤ :=
  Matrix.of fun i j => M (Fin.natAdd n i) (Fin.natAdd n' j)

/-- The upper-left block. -/
def subU (n m n' m' : ℕ) (M : Matrix (Fin (n + m)) (Fin (n' + m')) ℤ) :
    Matrix (Fin n) (Fin n') ℤ :=
  Matrix.of fun i j => M (Fin.castAdd m i) (Fin.castAdd m' j)

/-- Block-diagonality: both off-diagonal blocks vanish. -/
structure IsBlockDiag (n m n' m' : ℕ) (M : Matrix (Fin (n + m)) (Fin (n' + m')) ℤ) : Prop where
  ur : ∀ i j, M (Fin.castAdd m i) (Fin.natAdd n' j) = 0
  ru : ∀ i j, M (Fin.natAdd n j) (Fin.castAdd m' i) = 0

variable {n m n' m' n'' m'' : ℕ}

lemma subR_mul (A : Matrix (Fin (n + m)) (Fin (n' + m')) ℤ)
    (B : Matrix (Fin (n' + m')) (Fin (n'' + m'')) ℤ) (hA : IsBlockDiag n m n' m' A) :
    subR n m n'' m'' (A * B) = subR n m n' m' A * subR n' m' n'' m'' B := by
  ext i j
  simp only [subR, Matrix.of_apply, Matrix.mul_apply, Fin.sum_univ_add, hA.ru, zero_mul,
    Finset.sum_const_zero, zero_add]

lemma subU_mul (A : Matrix (Fin (n + m)) (Fin (n' + m')) ℤ)
    (B : Matrix (Fin (n' + m')) (Fin (n'' + m'')) ℤ) (hA : IsBlockDiag n m n' m' A) :
    subU n m n'' m'' (A * B) = subU n m n' m' A * subU n' m' n'' m'' B := by
  ext i j
  simp only [subU, Matrix.of_apply, Matrix.mul_apply, Fin.sum_univ_add, hA.ur, zero_mul,
    Finset.sum_const_zero, add_zero]

lemma IsBlockDiag.mul {A : Matrix (Fin (n + m)) (Fin (n' + m')) ℤ}
    {B : Matrix (Fin (n' + m')) (Fin (n'' + m'')) ℤ} (hA : IsBlockDiag n m n' m' A)
    (hB : IsBlockDiag n' m' n'' m'' B) : IsBlockDiag n m n'' m'' (A * B) where
  ur i j := by
    simp only [Matrix.mul_apply, Fin.sum_univ_add, hA.ur, hB.ur, zero_mul, mul_zero,
      Finset.sum_const_zero, add_zero]
  ru i j := by
    simp only [Matrix.mul_apply, Fin.sum_univ_add, hA.ru, hB.ru, zero_mul, mul_zero,
      Finset.sum_const_zero, add_zero]

lemma IsBlockDiag.transpose {A : Matrix (Fin (n + m)) (Fin (n' + m')) ℤ}
    (hA : IsBlockDiag n m n' m' A) : IsBlockDiag n' m' n m Aᵀ where
  ur i j := hA.ru i j
  ru i j := hA.ur i j

lemma IsBlockDiag.sub {A B : Matrix (Fin (n + m)) (Fin (n' + m')) ℤ}
    (hA : IsBlockDiag n m n' m' A) (hB : IsBlockDiag n m n' m' B) :
    IsBlockDiag n m n' m' (A - B) where
  ur i j := by simp [hA.ur, hB.ur]
  ru i j := by simp [hA.ru, hB.ru]

lemma isBlockDiag_one : IsBlockDiag n m n m (1 : Matrix (Fin (n + m)) (Fin (n + m)) ℤ) where
  ur i j := Matrix.one_apply_ne (fun h => by
    have := congrArg Fin.val h; simp at this; omega)
  ru i j := Matrix.one_apply_ne (fun h => by
    have := congrArg Fin.val h; simp at this; omega)

lemma subR_transpose (A : Matrix (Fin (n + m)) (Fin (n' + m')) ℤ) :
    subR n' m' n m Aᵀ = (subR n m n' m' A)ᵀ := by ext i j; rfl

lemma subU_transpose (A : Matrix (Fin (n + m)) (Fin (n' + m')) ℤ) :
    subU n' m' n m Aᵀ = (subU n m n' m' A)ᵀ := by ext i j; rfl

lemma subR_one : subR n m n m (1 : Matrix (Fin (n + m)) (Fin (n + m)) ℤ) = 1 := by
  ext i j
  simp only [subR, Matrix.of_apply, Matrix.one_apply, Fin.natAdd_inj]

lemma subU_one : subU n m n m (1 : Matrix (Fin (n + m)) (Fin (n + m)) ℤ) = 1 := by
  ext i j
  simp only [subU, Matrix.of_apply, Matrix.one_apply, Fin.castAdd_inj]

lemma subR_sub (A B : Matrix (Fin (n + m)) (Fin (n' + m')) ℤ) :
    subR n m n' m' (A - B) = subR n m n' m' A - subR n m n' m' B := by ext i j; rfl

lemma subU_sub (A B : Matrix (Fin (n + m)) (Fin (n' + m')) ℤ) :
    subU n m n' m' (A - B) = subU n m n' m' A - subU n m n' m' B := by ext i j; rfl

/-- `lowerC` of a block-diagonal Gram matrix is block diagonal. -/
lemma isBlockDiag_lowerC {G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ}
    (hG : IsBlockDiag n m n m G) : IsBlockDiag n m n m (lowerC G) where
  ur i j := by
    simp only [lowerC, Matrix.of_apply]
    have h1 : ¬ (Fin.natAdd n j < Fin.castAdd m i) := by
      simp only [Fin.lt_def, Fin.val_natAdd, Fin.val_castAdd]; omega
    have h2 : Fin.castAdd m i ≠ Fin.natAdd n j := by
      intro h; have := congrArg Fin.val h; simp at this; omega
    rw [if_neg h1, if_neg h2]
  ru i j := by
    simp only [lowerC, Matrix.of_apply]
    have h1 : Fin.castAdd m i < Fin.natAdd n j := by
      simp only [Fin.lt_def, Fin.val_natAdd, Fin.val_castAdd]; omega
    rw [if_pos h1, hG.ru]

lemma subR_lowerC (G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ) :
    subR n m n m (lowerC G) = lowerC (subR n m n m G) := by
  ext i j
  simp only [subR, lowerC, Matrix.of_apply, Fin.natAdd_lt_natAdd_iff, Fin.natAdd_inj]

lemma subU_lowerC (G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ) :
    subU n m n m (lowerC G) = lowerC (subU n m n m G) := by
  ext i j
  simp only [subU, lowerC, Matrix.of_apply, Fin.lt_def, Fin.val_castAdd, Fin.castAdd_inj]

/-- `F_S` on a block-diagonal lattice, for an isometry that is the identity on the first block,
only sees the second block. -/
lemma Fbit_block {G S : Matrix (Fin (n + m)) (Fin (n + m)) ℤ} (hG : IsBlockDiag n m n m G)
    (hS : IsBlockDiag n m n m S) (hSU : subU n m n m S = 1) (x : Fin (n + m) → ℤ) :
    Fbit G S x = Fbit (subR n m n m G) (subR n m n m S) (fun j => x (Fin.natAdd n j)) := by
  unfold Fbit
  congr 1
  have hC := isBlockDiag_lowerC hG
  have hD : IsBlockDiag n m n m (lowerC G - Sᵀ * lowerC G * S) :=
    hC.sub ((hS.transpose.mul hC).mul hS)
  have hU0 : ∀ i j, (lowerC G - Sᵀ * lowerC G * S) (Fin.castAdd m i) (Fin.castAdd m j) = 0 := by
    intro i j
    have : subU n m n m (lowerC G - Sᵀ * lowerC G * S) = 0 := by
      rw [subU_sub, subU_mul _ _ (hS.transpose.mul hC), subU_mul _ _ hS.transpose, subU_transpose,
        hSU, Matrix.transpose_one, Matrix.one_mul, Matrix.mul_one, sub_self]
    have h := congrFun (congrFun this i) j
    simpa only [subU, Matrix.of_apply, Matrix.zero_apply] using h
  have hRR : subR n m n m (lowerC G - Sᵀ * lowerC G * S) =
      lowerC (subR n m n m G) - (subR n m n m S)ᵀ * lowerC (subR n m n m G) * subR n m n m S := by
    rw [subR_sub, subR_mul _ _ (hS.transpose.mul hC), subR_mul _ _ hS.transpose, subR_transpose,
      subR_lowerC]
  rw [← hRR]
  simp only [Fin.sum_univ_add, hU0, hD.ur, hD.ru, Fin.natAdd_lt_natAdd_iff, zero_mul, ite_self,
    Finset.sum_const_zero, zero_add, add_zero, subR, Matrix.of_apply]

lemma quad_R (G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ) (x : Fin m → ℤ) :
    (Fin.append (0 : Fin n → ℤ) x) ⬝ᵥ (G *ᵥ Fin.append (0 : Fin n → ℤ) x) =
      x ⬝ᵥ (subR n m n m G *ᵥ x) := by
  simp only [dotProduct, mulVec, Fin.sum_univ_add, Fin.append_left, Fin.append_right,
    Pi.zero_apply, zero_mul, mul_zero, Finset.sum_const_zero, zero_add, subR, Matrix.of_apply]

lemma quad_U (G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ) (x : Fin n → ℤ) :
    (Fin.append x (0 : Fin m → ℤ)) ⬝ᵥ (G *ᵥ Fin.append x (0 : Fin m → ℤ)) =
      x ⬝ᵥ (subU n m n m G *ᵥ x) := by
  simp only [dotProduct, mulVec, Fin.sum_univ_add, Fin.append_left, Fin.append_right,
    Pi.zero_apply, zero_mul, mul_zero, Finset.sum_const_zero, add_zero, subU, Matrix.of_apply]

lemma det_block (M : Matrix (Fin (n + m)) (Fin (n + m)) ℤ) (hM : IsBlockDiag n m n m M) :
    M.det = (subU n m n m M).det * (subR n m n m M).det := by
  rw [← Matrix.det_submatrix_equiv_self finSumFinEquiv M]
  have : M.submatrix finSumFinEquiv finSumFinEquiv =
      Matrix.fromBlocks (subU n m n m M) 0 0 (subR n m n m M) := by
    ext (i | i) (j | j) <;>
      simp [subU, subR, hM.ur, hM.ru, Matrix.fromBlocks]
  rw [this, Matrix.det_fromBlocks_zero₂₁]

lemma posDef_R (Γ : GramData (n + m)) (x : Fin m → ℤ)
    (hx : x ≠ 0) : 0 < x ⬝ᵥ (subR n m n m Γ.G *ᵥ x) := by
  rw [← quad_R Γ.G]
  refine Γ.posDef _ (fun h => hx ?_)
  funext j
  have := congrFun h (Fin.natAdd n j)
  simpa only [Fin.append_right, Pi.zero_apply] using this

lemma posDef_U (Γ : GramData (n + m)) (x : Fin n → ℤ)
    (hx : x ≠ 0) : 0 < x ⬝ᵥ (subU n m n m Γ.G *ᵥ x) := by
  rw [← quad_U Γ.G]
  refine Γ.posDef _ (fun h => hx ?_)
  funext j
  have := congrFun h (Fin.castAdd m j)
  simpa only [Fin.append_left, Pi.zero_apply] using this

/-- The second orthogonal summand as a `GramData`. -/
def gramR (Γ : GramData (n + m)) (hG : IsBlockDiag n m n m Γ.G) : GramData m where
  G := subR n m n m Γ.G
  symm := by rw [← subR_transpose, Γ.symm]
  posDef := posDef_R Γ
  evenDiag i := Γ.evenDiag _
  det_one := by
    have h := Γ.det_one
    rw [det_block _ hG] at h
    have hU := int_posDef_det_pos _ (by rw [← subU_transpose, Γ.symm]) (posDef_U Γ)
    have hR := int_posDef_det_pos _ (by rw [← subR_transpose, Γ.symm]) (posDef_R Γ)
    nlinarith

/-- The first orthogonal summand as a `GramData`. -/
def gramU (Γ : GramData (n + m)) (hG : IsBlockDiag n m n m Γ.G) : GramData n where
  G := subU n m n m Γ.G
  symm := by rw [← subU_transpose, Γ.symm]
  posDef := posDef_U Γ
  evenDiag i := Γ.evenDiag _
  det_one := by
    have h := Γ.det_one
    rw [det_block _ hG] at h
    have hU := int_posDef_det_pos _ (by rw [← subU_transpose, Γ.symm]) (posDef_U Γ)
    have hR := int_posDef_det_pos _ (by rw [← subR_transpose, Γ.symm]) (posDef_R Γ)
    nlinarith

end Block

end R8
end B905.LatticeL

/-! ### Existence of fixed-lattice data -/

namespace B905.LatticeL
namespace R8

open K11

variable {c r : ℕ}

lemma mulVec_eq_sum_cols {d : ℕ} (U : Matrix (Fin c) (Fin d) ℤ) (y : Fin d → ℤ) :
    U *ᵥ y = ∑ j, y j • (fun i => U i j) := by
  funext i
  simp [Matrix.mulVec, dotProduct, Finset.sum_apply, mul_comm]

/-- Every integral matrix has a `ℤ`-basis of its saturated fixed lattice. -/
lemma exists_fixed_basis (S : Matrix (Fin c) (Fin c) ℤ) :
    ∃ (d : ℕ) (U : Matrix (Fin c) (Fin d) ℤ), (S - 1) * U = 0 ∧
      (∀ x, (S - 1) *ᵥ x = 0 → ∃ y, U *ᵥ y = x) ∧ Function.Injective U.mulVec := by
  classical
  let N : Submodule ℤ (Fin c → ℤ) := LinearMap.ker (S - 1).mulVecLin
  obtain ⟨d, b⟩ := Submodule.basisOfPid (Pi.basisFun ℤ (Fin c)) N
  let U : Matrix (Fin c) (Fin d) ℤ := Matrix.of fun i j => (b j : Fin c → ℤ) i
  have hcol : ∀ j, (fun i => U i j) = (b j : Fin c → ℤ) := fun j => rfl
  have hUy : ∀ y, U *ᵥ y = ((∑ j, y j • b j : N) : Fin c → ℤ) := by
    intro y
    rw [mulVec_eq_sum_cols]
    simp only [hcol, Submodule.coe_sum, Submodule.coe_smul]
  refine ⟨d, U, ?_, ?_, ?_⟩
  · apply mat_eq_of_mulVec
    intro y
    rw [← Matrix.mulVec_mulVec, hUy, Matrix.zero_mulVec]
    exact (∑ j, y j • b j : N).2
  · intro x hx
    refine ⟨fun j => b.repr ⟨x, hx⟩ j, ?_⟩
    rw [hUy]
    have h := b.sum_repr ⟨x, hx⟩
    exact congrArg Subtype.val h
  · intro y y' hyy
    rw [hUy, hUy] at hyy
    have h := Subtype.ext hyy
    have hli := b.linearIndependent
    rw [Fintype.linearIndependent_iff] at hli
    funext j
    have h2 : ∑ j, (y - y') j • b j = 0 := by
      simp only [Pi.sub_apply, sub_smul, Finset.sum_sub_distrib, h, sub_self]
    have := hli _ h2 j
    simpa [sub_eq_zero] using this

/-- On a fixed vector the phase is `0` or `2^r`: `2 φ_a(u) = 0`. -/
lemma two_mul_phase_fixed (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (u : Fin c → ℤ) (hu : L.S a *ᵥ u = u) : 2 * phase L a u = 0 := by
  have h1 := phase_add Γ L a u u
  rw [bilin_fixed_zero _ _ _ _ hu hu, Int.cast_zero, mul_zero, add_zero] at h1
  have h2 := phase_square Γ L a u
  rw [hu] at h2
  obtain ⟨k, hk⟩ := int_quad_even Γ.G Γ.symm Γ.evenDiag u
  rw [hk, two_pow_mul_two_mul] at h2
  rw [two_mul, ← h1, h2]

/-- Bits exist for every fixed vector. -/
lemma exists_bit (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (u : Fin c → ℤ) (hu : L.S a *ᵥ u = u) :
    ∃ β : ZMod 2, ∑ i, L.t a i * ((u i : ℤ) : ZMod (2 ^ (r + 1))) +
      (2 ^ r : ZMod (2 ^ (r + 1))) * (((Fbit Γ.G (L.S a) u).val : ℕ) : ZMod (2 ^ (r + 1))) =
      (2 ^ r : ZMod (2 ^ (r + 1))) * ((β.val : ℕ) : ZMod (2 ^ (r + 1))) := by
  set x := phase L a u with hx
  have h2 := two_mul_phase_fixed Γ L a u hu
  have hxe := two_torsion_eq x h2
  have hlt : x.val / 2 ^ r < 2 := by
    have := ZMod.val_lt x
    rw [Nat.div_lt_iff_lt_mul (by positivity)]
    calc x.val < 2 ^ (r + 1) := this
      _ = 2 * 2 ^ r := by ring
  refine ⟨((x.val / 2 ^ r : ℕ) : ZMod 2), ?_⟩
  rw [ZMod.val_natCast, Nat.mod_eq_of_lt hlt]
  have : phase L a u = ∑ i, L.t a i * ((u i : ℤ) : ZMod (2 ^ (r + 1))) +
      (2 ^ r : ZMod (2 ^ (r + 1))) * (((Fbit Γ.G (L.S a) u).val : ℕ) : ZMod (2 ^ (r + 1))) := rfl
  rw [← this, ← hx]
  exact hxe.trans (by rw [Int.cast_natCast])

/-- **Fixed-lattice data always exist** (the bits exist by the square law). -/
lemma exists_fixedData (Γ : GramData c) (L : LiftedAction Γ.G r) : Nonempty (FixedData L) := by
  classical
  choose d U hfix hspan hinj using fun a => exists_fixed_basis (L.S a)
  have hb : ∀ a j, ∃ β : ZMod 2, ∑ i, L.t a i * ((U a i j : ℤ) : ZMod (2 ^ (r + 1))) +
      (2 ^ r : ZMod (2 ^ (r + 1))) *
        (((Fbit Γ.G (L.S a) (fun i => U a i j)).val : ℕ) : ZMod (2 ^ (r + 1))) =
      (2 ^ r : ZMod (2 ^ (r + 1))) * ((β.val : ℕ) : ZMod (2 ^ (r + 1))) := by
    intro a j
    apply exists_bit Γ L a
    have := fixed_mulVec (L.S a) (U a) (hfix a) (Pi.single j 1)
    rwa [mulVec_single_one_eq] at this
  choose β hβ using hb
  exact ⟨FixedData.mk d U hfix hspan hinj β hβ⟩

end R8
end B905.LatticeL

/-! ### Restricting an action that is trivial on the first summand -/

namespace B905.LatticeL
namespace R8

open K11

section BlockAction

variable {n m n' m' r : ℕ}

/-- Block-diagonal matrix with blocks `A`, `B`. -/
def blockMat (A : Matrix (Fin n) (Fin n') ℤ) (B : Matrix (Fin m) (Fin m') ℤ) :
    Matrix (Fin (n + m)) (Fin (n' + m')) ℤ :=
  (Matrix.fromBlocks A 0 0 B).submatrix finSumFinEquiv.symm finSumFinEquiv.symm

@[simp] lemma blockMat_cc (A : Matrix (Fin n) (Fin n') ℤ) (B : Matrix (Fin m) (Fin m') ℤ) i j :
    blockMat A B (Fin.castAdd m i) (Fin.castAdd m' j) = A i j := by
  simp [blockMat, finSumFinEquiv_symm_apply_castAdd]

@[simp] lemma blockMat_cn (A : Matrix (Fin n) (Fin n') ℤ) (B : Matrix (Fin m) (Fin m') ℤ) i j :
    blockMat A B (Fin.castAdd m i) (Fin.natAdd n' j) = 0 := by
  simp [blockMat, finSumFinEquiv_symm_apply_castAdd, finSumFinEquiv_symm_apply_natAdd]

@[simp] lemma blockMat_nc (A : Matrix (Fin n) (Fin n') ℤ) (B : Matrix (Fin m) (Fin m') ℤ) i j :
    blockMat A B (Fin.natAdd n i) (Fin.castAdd m' j) = 0 := by
  simp [blockMat, finSumFinEquiv_symm_apply_castAdd, finSumFinEquiv_symm_apply_natAdd]

@[simp] lemma blockMat_nn (A : Matrix (Fin n) (Fin n') ℤ) (B : Matrix (Fin m) (Fin m') ℤ) i j :
    blockMat A B (Fin.natAdd n i) (Fin.natAdd n' j) = B i j := by
  simp [blockMat, finSumFinEquiv_symm_apply_natAdd]

lemma isBlockDiag_blockMat (A : Matrix (Fin n) (Fin n') ℤ) (B : Matrix (Fin m) (Fin m') ℤ) :
    IsBlockDiag n m n' m' (blockMat A B) := ⟨fun i j => by simp, fun i j => by simp⟩

lemma subU_blockMat (A : Matrix (Fin n) (Fin n') ℤ) (B : Matrix (Fin m) (Fin m') ℤ) :
    subU n m n' m' (blockMat A B) = A := by ext i j; simp [subU]

lemma subR_blockMat (A : Matrix (Fin n) (Fin n') ℤ) (B : Matrix (Fin m) (Fin m') ℤ) :
    subR n m n' m' (blockMat A B) = B := by ext i j; simp [subR]

lemma mulVec_append_of_blockDiag (M : Matrix (Fin (n + m)) (Fin (n' + m')) ℤ)
    (hM : IsBlockDiag n m n' m' M) (x : Fin n' → ℤ) (y : Fin m' → ℤ) :
    M *ᵥ Fin.append x y = Fin.append (subU n m n' m' M *ᵥ x) (subR n m n' m' M *ᵥ y) := by
  funext k
  refine Fin.addCases (fun i => ?_) (fun i => ?_) k
  · simp only [mulVec, dotProduct, Fin.sum_univ_add, Fin.append_left, Fin.append_right, hM.ur,
      zero_mul, Finset.sum_const_zero, add_zero, subU, Matrix.of_apply]
  · simp only [mulVec, dotProduct, Fin.sum_univ_add, Fin.append_left, Fin.append_right, hM.ru,
      zero_mul, Finset.sum_const_zero, zero_add, subR, Matrix.of_apply]

lemma qmulVec_append_of_blockDiag (M : Matrix (Fin (n + m)) (Fin (n' + m')) ℤ)
    (hM : IsBlockDiag n m n' m' M) (x : Fin n' → ℚ) (y : Fin m' → ℚ) :
    qm M *ᵥ Fin.append x y = Fin.append (qm (subU n m n' m' M) *ᵥ x) (qm (subR n m n' m' M) *ᵥ y) := by
  funext k
  refine Fin.addCases (fun i => ?_) (fun i => ?_) k
  · simp only [mulVec, dotProduct, Fin.sum_univ_add, Fin.append_left, Fin.append_right,
      Matrix.map_apply, hM.ur, Int.cast_zero, zero_mul, Finset.sum_const_zero, add_zero, subU,
      Matrix.of_apply]
  · simp only [mulVec, dotProduct, Fin.sum_univ_add, Fin.append_left, Fin.append_right,
      Matrix.map_apply, hM.ru, Int.cast_zero, zero_mul, Finset.sum_const_zero, zero_add, subR,
      Matrix.of_apply]

lemma append_split {α : Type*} (f : Fin (n + m) → α) :
    f = Fin.append (fun i => f (Fin.castAdd m i)) (fun i => f (Fin.natAdd n i)) :=
  Fin.append_castAdd_natAdd.symm

lemma append_inj {α : Type*} {x x' : Fin n → α} {y y' : Fin m → α}
    (h : Fin.append x y = Fin.append x' y') : x = x' ∧ y = y' := by
  constructor
  · funext i; have := congrFun h (Fin.castAdd m i); simpa using this
  · funext i; have := congrFun h (Fin.natAdd n i); simpa using this

lemma eq_one_of_blocks (M : Matrix (Fin (n + m)) (Fin (n + m)) ℤ) (hM : IsBlockDiag n m n m M)
    (hU : subU n m n m M = 1) (hR : subR n m n m M = 1) : M = 1 := by
  ext k l
  refine Fin.addCases (fun i => ?_) (fun i => ?_) k <;>
    refine Fin.addCases (fun j => ?_) (fun j => ?_) l
  · have := congrFun (congrFun hU i) j
    simp only [subU, Matrix.of_apply] at this
    rw [this, Matrix.one_apply, Matrix.one_apply]; simp only [Fin.castAdd_inj]
  · rw [hM.ur, Matrix.one_apply_ne]
    intro h; have := congrArg Fin.val h; simp at this; omega
  · rw [hM.ru, Matrix.one_apply_ne]
    intro h; have := congrArg Fin.val h; simp at this; omega
  · have := congrFun (congrFun hR i) j
    simp only [subR, Matrix.of_apply] at this
    rw [this, Matrix.one_apply, Matrix.one_apply]; simp only [Fin.natAdd_inj]

/-- An action respecting `ℤ^{n+m} = ℤ^n ⊥ ℤ^m` that acts trivially (isometry and phase) on the
first summand. -/
structure TrivOnU (n m : ℕ) {G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ} (L : LiftedAction G r) :
    Prop where
  blk : ∀ a, IsBlockDiag n m n m (L.S a)
  idU : ∀ a, subU n m n m (L.S a) = 1
  tU : ∀ a i, L.t a (Fin.castAdd m i) = 0

/-- **The restriction to the second summand** of an action that is trivial on the first. -/
def blockR (Γ : GramData (n + m)) (hG : IsBlockDiag n m n m Γ.G) (L : LiftedAction Γ.G r)
    (h : TrivOnU n m L) : LiftedAction (gramR Γ hG).G r where
  S a := subR n m n m (L.S a)
  t a j := L.t a (Fin.natAdd n j)
  S_zero := by rw [L.S_zero, subR_one]
  t_zero := by funext j; rw [L.t_zero]; rfl
  isometry a := by
    show (subR n m n m (L.S a))ᵀ * subR n m n m Γ.G * subR n m n m (L.S a) = subR n m n m Γ.G
    rw [← subR_transpose, ← subR_mul _ _ (h.blk a).transpose,
      ← subR_mul _ _ ((h.blk a).transpose.mul hG), L.isometry]
  S_add a b := by rw [L.S_add, subR_mul _ _ (h.blk a)]
  cocycle a b i := by
    have hc := L.cocycle a b (Fin.natAdd n i)
    rw [Fin.sum_univ_add] at hc
    simp only [h.tU, zero_mul, Finset.sum_const_zero, zero_add] at hc
    rw [hc, Fbit_block hG (h.blk a) (h.idU a)]
    rfl
  faithful a hS ht := by
    apply L.faithful a (eq_one_of_blocks _ (h.blk a) (h.idU a) hS)
    funext k
    refine Fin.addCases (fun i => ?_) (fun i => ?_) k
    · exact h.tU a i
    · exact congrFun ht i

end BlockAction

end R8
end B905.LatticeL
