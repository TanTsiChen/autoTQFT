import B905L_R13_E8L
import B905L_R8_Peel

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 14 (part 1): local type zero on a coordinate block

* `blockOf M κ`, `embV κ y`: the block of a matrix along a coordinate map `κ : Fin k → Fin c`,
  and the vector of `ℤ^c` obtained by placing `y ∈ ℤ^k` on the coordinates `κ`.
* `LocalTypeZero L a κ`: the element `a` is of type zero *on the block `κ`*, i.e. the
  congruence `k − d + 2 bᵀ H⁻¹ b ∈ 8ℤ` of item 5 holds for the restriction of `S_a` to the
  coordinates `κ` (rank `k`), with the bits of the restricted fixed lattice read off from the
  phases of `a`.
* `typeZero_of_basis`: the type-zero congruence can be checked in any basis of the fixed lattice
  whose bits come from the phases (independence of the chosen `FixedData`).
* `Fbit_appendU`, `Fbit_appendR`, `phase_appendU`, `phase_appendR`: phases of vectors supported
  on one summand of a block-diagonal decomposition `ℤ^{n+m} = ℤ^n ⊥ ℤ^m`.
* `restrictSub_phase_fixed`: on fixed vectors, the renormalized phases of `restrictSub` have the
  same bits as the original phases.
-/

open Matrix

namespace B905.LatticeL
namespace R14

open K11 R8

section Local

variable {c r : ℕ}

/-- The block of a square matrix along a coordinate map `κ`. -/
def blockOf {k : ℕ} (M : Matrix (Fin c) (Fin c) ℤ) (κ : Fin k → Fin c) :
    Matrix (Fin k) (Fin k) ℤ :=
  Matrix.of fun p q => M (κ p) (κ q)

/-- The vector of `ℤ^c` obtained by placing `y ∈ ℤ^k` on the coordinates `κ` (zero elsewhere,
for injective `κ`). -/
def embV {k : ℕ} (κ : Fin k → Fin c) (y : Fin k → ℤ) : Fin c → ℤ :=
  fun i => ∑ p, if κ p = i then y p else 0

/-- **Local type zero.** The element `a` has type zero on the block of coordinates `κ`
(of size `k`): there is a `ℤ`-basis `U` of the saturated fixed lattice of the block
`blockOf (S a) κ`, the bits `b` of the phases of `a` on the (embedded) basis vectors, and
`k − d + 2 bᵀ (Uᵀ G_κ U)⁻¹ b ∈ 8ℤ` with `G_κ = blockOf G κ`. For a block that is preserved by
`S a` this is item 5 of Statement L for the restricted element. -/
def LocalTypeZero {k : ℕ} {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)
    (a : Fin r → ZMod 2) (κ : Fin k → Fin c) : Prop :=
  ∃ (d : ℕ) (U : Matrix (Fin k) (Fin d) ℤ) (b : Fin d → ZMod 2),
    (blockOf (L.S a) κ - 1) * U = 0 ∧
    (∀ x, (blockOf (L.S a) κ - 1) *ᵥ x = 0 → ∃ y, U *ᵥ y = x) ∧
    Function.Injective U.mulVec ∧
    (∀ j, phase L a (embV κ (fun p => U p j)) = emb r (b j)) ∧
    ∃ z : ℤ, ((k : ℚ) - (d : ℚ)) + 2 * shiftNorm (blockOf G κ) U b = 8 * z

/-- **Type zero can be checked in any basis of the fixed lattice** whose bits are read off from
the phases. -/
theorem typeZero_of_basis (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a : Fin r → ZMod 2) {d : ℕ} (U : Matrix (Fin c) (Fin d) ℤ) (b : Fin d → ZMod 2)
    (hfix : (L.S a - 1) * U = 0) (hspan : ∀ x, (L.S a - 1) *ᵥ x = 0 → ∃ y, U *ᵥ y = x)
    (hinj : Function.Injective U.mulVec)
    (hb : ∀ j, phase L a (fun i => U i j) = emb r (b j))
    (hz : ∃ z : ℤ, ((c : ℚ) - (d : ℚ)) + 2 * shiftNorm Γ.G U b = 8 * z) : TypeZero F a := by
  obtain ⟨z, hz⟩ := hz
  set βZ : Fin d → ℤ := fun j => ((b j).val : ℤ) with hβZ
  have hfv : ∀ y, L.S a *ᵥ (U *ᵥ y) = U *ᵥ y := fixed_mulVec _ _ hfix
  have hph : ∀ y, phase L a (U *ᵥ y) = 2 ^ r * (((y ⬝ᵥ βZ : ℤ)) : ZMod (2 ^ (r + 1))) := by
    intro y
    have := eq_of_same_polar (fun y => phase L a (U *ᵥ y))
      (fun y => 2 ^ r * (((y ⬝ᵥ βZ : ℤ)) : ZMod (2 ^ (r + 1)))) (fun y y' => ?_) (fun j => ?_)
    · exact congrFun this y
    · try simp only
      rw [Matrix.mulVec_add, phase_add Γ L, bilin_fixed_zero _ _ _ _ (hfv y) (hfv y'),
        add_dotProduct, Int.cast_add]
      ring
    · try simp only
      rw [mulVec_single_one_eq]
      have e : (Pi.single j 1 ⬝ᵥ βZ) = βZ j := by simp [dotProduct, Pi.single_apply]
      rw [e, hb j]
      simp [emb, βZ]
  set γ : Fin (F.d a) → ℤ := fun j => ((F.b a j).val : ℤ) with hγ
  have hchar := charVec_of_phase Γ L a (F.U a) (F.U_fixed a) (F.U_spans a) (F.U_indep a) γ
    (phase_U Γ L F a)
  have hbits : ∀ y y', U *ᵥ y' = F.U a *ᵥ y →
      (((y' ⬝ᵥ fun j => ((b j).val : ℤ)) : ℤ) : ZMod 2) = ((y ⬝ᵥ γ : ℤ) : ZMod 2) := by
    intro y y' heq
    have h1 := hph y'
    rw [heq, phase_U Γ L F a] at h1
    exact ((half_mul_intCast_eq_iff _ _).1 h1).symm
  obtain ⟨k', hk'⟩ := typeZero_transfer Γ (L.S a) (F.U a) U (F.U_fixed a) (F.U_spans a)
    (F.U_indep a) hfix hspan hinj γ b hchar hbits z hz
  refine ⟨k', ?_⟩
  have hq : (fun j => ((F.b a j).val : ℚ)) = qv γ := by funext j; simp [qv, γ]
  unfold shiftNorm
  rw [hq]
  exact hk'

end Local

/-! ### Phases of vectors supported on one summand -/

section Blocks

variable {n m r : ℕ}

lemma Fbit_appendU {G S : Matrix (Fin (n + m)) (Fin (n + m)) ℤ} (hG : IsBlockDiag n m n m G)
    (hS : IsBlockDiag n m n m S) (x : Fin n → ℤ) :
    Fbit G S (Fin.append x 0) = Fbit (subU n m n m G) (subU n m n m S) x := by
  unfold Fbit
  congr 1
  have hC := isBlockDiag_lowerC hG
  have hUU : subU n m n m (lowerC G - Sᵀ * lowerC G * S) =
      lowerC (subU n m n m G) - (subU n m n m S)ᵀ * lowerC (subU n m n m G) * subU n m n m S := by
    rw [subU_sub, subU_mul _ _ (hS.transpose.mul hC), subU_mul _ _ hS.transpose, subU_transpose,
      subU_lowerC]
  rw [← hUU]
  have hlt : ∀ i j : Fin n, (Fin.castAdd m i < Fin.castAdd m j) ↔ i < j := by
    intro i j; exact Iff.rfl
  simp only [Fin.sum_univ_add, Fin.append_left, Fin.append_right, Pi.zero_apply, mul_zero,
    zero_mul, ite_self, Finset.sum_const_zero, add_zero, hlt, subU, Matrix.of_apply]

lemma Fbit_appendR {G S : Matrix (Fin (n + m)) (Fin (n + m)) ℤ} (hG : IsBlockDiag n m n m G)
    (hS : IsBlockDiag n m n m S) (y : Fin m → ℤ) :
    Fbit G S (Fin.append 0 y) = Fbit (subR n m n m G) (subR n m n m S) y := by
  unfold Fbit
  congr 1
  have hC := isBlockDiag_lowerC hG
  have hRR : subR n m n m (lowerC G - Sᵀ * lowerC G * S) =
      lowerC (subR n m n m G) - (subR n m n m S)ᵀ * lowerC (subR n m n m G) * subR n m n m S := by
    rw [subR_sub, subR_mul _ _ (hS.transpose.mul hC), subR_mul _ _ hS.transpose, subR_transpose,
      subR_lowerC]
  rw [← hRR]
  simp only [Fin.sum_univ_add, Fin.append_left, Fin.append_right, Pi.zero_apply, mul_zero,
    zero_mul, ite_self, Finset.sum_const_zero, zero_add, Fin.natAdd_lt_natAdd_iff, subR,
    Matrix.of_apply]

lemma phase_appendU {G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ} (hG : IsBlockDiag n m n m G)
    (L : LiftedAction G r) (a : Fin r → ZMod 2) (hS : IsBlockDiag n m n m (L.S a))
    (x : Fin n → ℤ) :
    phase L a (Fin.append x 0) = ∑ i, L.t a (Fin.castAdd m i) * ((x i : ℤ) : ZMod (2 ^ (r + 1))) +
      emb r (Fbit (subU n m n m G) (subU n m n m (L.S a)) x) := by
  unfold phase
  rw [Fbit_appendU hG hS, Fin.sum_univ_add]
  simp only [Fin.append_left, Fin.append_right, Pi.zero_apply, Int.cast_zero, mul_zero,
    Finset.sum_const_zero, add_zero]

lemma phase_appendR {G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ} (hG : IsBlockDiag n m n m G)
    (L : LiftedAction G r) (a : Fin r → ZMod 2) (hS : IsBlockDiag n m n m (L.S a))
    (y : Fin m → ℤ) :
    phase L a (Fin.append 0 y) = ∑ i, L.t a (Fin.natAdd n i) * ((y i : ℤ) : ZMod (2 ^ (r + 1))) +
      emb r (Fbit (subR n m n m G) (subR n m n m (L.S a)) y) := by
  unfold phase
  rw [Fbit_appendR hG hS, Fin.sum_univ_add]
  simp only [Fin.append_left, Fin.append_right, Pi.zero_apply, Int.cast_zero, mul_zero,
    Finset.sum_const_zero, zero_add]

end Blocks

/-! ### Bits of the renormalized phases on fixed vectors -/

section Renorm

variable {c r r0 : ℕ} {G : Matrix (Fin c) (Fin c) ℤ}

/-- On a vector fixed by `S_{ι a}`, the renormalized phase of `restrictSub` has the same bit as
the original phase. -/
lemma restrictSub_phase_fixed (ι : (Fin r0 → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2))
    (L : LiftedAction G r) (hι : Function.Injective ι) (a : Fin r0 → ZMod 2) (u : Fin c → ℤ)
    (hfix : L.S (ι a) *ᵥ u = u) (β : ZMod 2) (h : phase L (ι a) u = emb r β) :
    phase (restrictSub ι L hι) a u = emb r0 β := by
  set f : ℤ := ((Fbit G (L.S (ι a)) u).val : ℤ) with hf
  set βi : ℤ := (β.val : ℤ) with hβi
  have h1 : (((tZ L (ι a) ⬝ᵥ u + 2 ^ r * f : ℤ)) : ZMod (2 ^ (r + 1))) =
      ((2 ^ r * βi : ℤ) : ZMod (2 ^ (r + 1))) := by
    have h' := h
    unfold phase emb at h'
    push_cast
    simp only [dotProduct, Int.cast_sum, Int.cast_mul, cast_tZ]
    simpa only [f, βi, Int.cast_natCast] using h'
  obtain ⟨z, hz⟩ := (ZMod.intCast_eq_intCast_iff_dvd_sub _ _ _).1 h1
  push_cast at hz
  have hσ : (sigmaZ ι L - vecMul (sigmaZ ι L) (L.S (ι a))) ⬝ᵥ u = 0 := by
    rw [sub_dotProduct, ← Matrix.dotProduct_mulVec, hfix, sub_self]
  have hN : 2 ^ r * (nZ ι L a ⬝ᵥ u) = 2 ^ r0 * (tZ L (ι a) ⬝ᵥ u) := by
    have : 2 ^ r * (nZ ι L a ⬝ᵥ u) = numZ ι L a ⬝ᵥ u := by
      simp only [dotProduct, Finset.mul_sum, ← two_pow_mul_nZ ι L a]
      refine Finset.sum_congr rfl (fun i _ => ?_); ring
    rw [this, numZ, sub_dotProduct, hσ, sub_zero, smul_dotProduct, smul_eq_mul]
  have hN2 : nZ ι L a ⬝ᵥ u = 2 ^ r0 * (βi - f) + 2 ^ (r0 + 1) * (-z) := by
    have hpos : (2 ^ r : ℤ) ≠ 0 := by positivity
    apply mul_left_cancel₀ hpos
    rw [hN]
    have : tZ L (ι a) ⬝ᵥ u = 2 ^ r * (βi - f) + 2 ^ (r + 1) * (-z) := by
      rw [pow_succ] at hz ⊢; linarith
    rw [this]; ring
  show ∑ i, ((nZ ι L a i : ℤ) : ZMod (2 ^ (r0 + 1))) * ((u i : ℤ) : ZMod (2 ^ (r0 + 1))) +
      emb r0 (Fbit G (L.S (ι a)) u) = emb r0 β
  have h3 : ∑ i, ((nZ ι L a i : ℤ) : ZMod (2 ^ (r0 + 1))) * ((u i : ℤ) : ZMod (2 ^ (r0 + 1))) =
      ((nZ ι L a ⬝ᵥ u : ℤ) : ZMod (2 ^ (r0 + 1))) := by
    simp only [dotProduct, Int.cast_sum, Int.cast_mul]
  rw [h3, hN2]
  have h0 : ((2 : ZMod (2 ^ (r0 + 1))) ^ (r0 + 1)) = 0 := by
    exact_mod_cast ZMod.natCast_self (2 ^ (r0 + 1))
  unfold emb
  push_cast
  rw [h0]
  simp only [f, βi, Int.cast_natCast]
  ring

end Renorm

end R14
end B905.LatticeL
