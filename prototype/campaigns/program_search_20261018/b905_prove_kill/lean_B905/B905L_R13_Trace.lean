import B905L_R13_Transport

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 13 (part 2): the weight-one trace of a lifted action and its average

For a lifted action `L` on `G` and a finite set `R` of lattice vectors (in applications: the
roots, `xᵀ G x = 2`), the lift `g_a` acts on the space spanned by the Cartan part `ℂ^c` (by
`S_a`) and by the vectors `e^x`, `x ∈ R` (by `e^x ↦ ζ^{φ_a(x)} e^{S_a x}`).  Its trace is
`trc L R a = tr S_a + ∑_{x ∈ R, S_a x = x} (−1)^{φ_a(x)/2^r}`; for a fixed vector the phase is
`0` or `2^r` (`phase_fixed_cases`).

* `sum_trc_nonneg`: `∑_a trc L R a ≥ 0` (the average of a character is the dimension of the
  invariants).  The Cartan part is the trace of the idempotent `2^{-r} ∑_a S_a`; the root part is
  a sum of `±1`-characters of the stabilizers.
* `trc_zero`: `trc L R 0 = c + |R|`.
* `trc_transport`: the trace is invariant under the transport of Round 13 (part 1).
-/

open Matrix

namespace B905.LatticeL
namespace R13

open K11

variable {c r : ℕ}

/-! ### Fixed vectors have phase `0` or `2^r` -/

lemma two_torsion_cases (z : ZMod (2 ^ (r + 1))) (h : 2 * z = 0) : z = 0 ∨ z = 2 ^ r := by
  have hz := two_torsion_eq z h
  have hlt : z.val / 2 ^ r < 2 := by
    rw [Nat.div_lt_iff_lt_mul (by positivity)]
    calc z.val < 2 ^ (r + 1) := ZMod.val_lt z
      _ = 2 * 2 ^ r := by ring
  have h01 : z.val / 2 ^ r = 0 ∨ z.val / 2 ^ r = 1 := by
    rcases (Nat.lt_succ_iff.1 hlt).lt_or_eq with h | h
    · exact Or.inl (Nat.lt_one_iff.1 h)
    · exact Or.inr h
  rcases h01 with h0 | h1
  · left; rw [hz, h0]; simp
  · right; rw [hz, h1]; simp

lemma dot_antisymm_self (D : Matrix (Fin c) (Fin c) ℤ) (hD : ∀ i j, D j i = -D i j)
    (x : Fin c → ℤ) : x ⬝ᵥ (D *ᵥ x) = 0 := by
  have hT : Dᵀ = -D := by
    ext i j; simp only [transpose_apply, neg_apply]; exact hD i j
  have h1 : x ⬝ᵥ (D *ᵥ x) = x ⬝ᵥ (Dᵀ *ᵥ x) := by
    rw [Matrix.mulVec_transpose, dotProduct_mulVec, dotProduct_comm]
  rw [hT, neg_mulVec, dotProduct_neg] at h1
  linarith

lemma phase_fixed_two (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (x : Fin c → ℤ) (hx : L.S a *ᵥ x = x) : 2 * phase L a x = 0 := by
  have h1 := phase_add Γ L a x x
  have h2 := phase_square Γ L a x
  rw [hx] at h2
  rw [h2, dot_antisymm_self _ (Dmat_antisymm Γ _ (L.isometry a)) x, Int.cast_zero, mul_zero,
    add_zero] at h1
  obtain ⟨k, hk⟩ := int_quad_even Γ.G Γ.symm Γ.evenDiag x
  rw [hk, two_pow_mul_two_mul] at h1
  rw [two_mul]
  exact h1.symm

lemma phase_fixed_cases (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (x : Fin c → ℤ) (hx : L.S a *ᵥ x = x) : phase L a x = 0 ∨ phase L a x = 2 ^ r :=
  two_torsion_cases _ (phase_fixed_two Γ L a x hx)

/-! ### Signs -/

/-- `+1` on `0` and `−1` elsewhere (on the two-torsion `{0, 2^r}` this is `(−1)^{z/2^r}`). -/
def sgnZ {m : ℕ} (z : ZMod m) : ℤ := if z = 0 then 1 else -1

lemma two_pow_add_self : (2 ^ r : ZMod (2 ^ (r + 1))) + 2 ^ r = 0 := by
  rw [← two_mul, ← pow_succ']
  exact ZMod.natCast_self (2 ^ (r + 1)) ▸ by push_cast; rfl

lemma two_pow_ne_zero : (2 ^ r : ZMod (2 ^ (r + 1))) ≠ 0 := by
  intro h
  have h' : ((2 ^ r : ℕ) : ZMod (2 ^ (r + 1))) = 0 := by push_cast; exact h
  rw [ZMod.natCast_eq_zero_iff] at h'
  have := Nat.le_of_dvd (by positivity) h'
  rw [pow_succ] at this
  have : 0 < 2 ^ r := by positivity
  omega

lemma sgnZ_add (u v : ZMod (2 ^ (r + 1))) (hu : u = 0 ∨ u = 2 ^ r) (hv : v = 0 ∨ v = 2 ^ r) :
    sgnZ (u + v) = sgnZ u * sgnZ v := by
  rcases hu with rfl | rfl <;> rcases hv with rfl | rfl
  · simp [sgnZ]
  · simp [sgnZ]
  · simp [sgnZ]
  · rw [two_pow_add_self]
    simp [sgnZ, two_pow_ne_zero]

/-! ### The trace -/

/-- The trace of the lift `g_a` on `ℂ^c ⊕ ⨁_{x ∈ R} ℂ e^x`. -/
def trc {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (R : Finset (Fin c → ℤ))
    (a : Fin r → ZMod 2) : ℤ :=
  (L.S a).trace + ∑ x ∈ R, if L.S a *ᵥ x = x then sgnZ (phase L a x) else 0

lemma trc_zero {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (R : Finset (Fin c → ℤ)) :
    trc L R 0 = c + R.card := by
  unfold trc
  rw [L.S_zero, Matrix.trace_one, Fintype.card_fin]
  have : ∀ x ∈ R, (if (1 : Matrix (Fin c) (Fin c) ℤ) *ᵥ x = x then sgnZ (phase L 0 x) else 0)
      = 1 := by
    intro x _
    rw [one_mulVec, if_pos rfl, phase_zero_elem]
    simp [sgnZ]
  rw [Finset.sum_congr rfl this]
  simp

/-- The root part of the average: for each `x`, the sum over the stabilizer of a `±1`-character
is nonnegative. -/
lemma sum_stab_nonneg (Γ : GramData c) (L : LiftedAction Γ.G r) (x : Fin c → ℤ) :
    0 ≤ ∑ a, (if L.S a *ᵥ x = x then sgnZ (phase L a x) else 0) := by
  classical
  set f : (Fin r → ZMod 2) → ℤ := fun a => if L.S a *ᵥ x = x then sgnZ (phase L a x) else 0
    with hf
  by_cases hex : ∃ a0, L.S a0 *ᵥ x = x ∧ phase L a0 x ≠ 0
  · obtain ⟨a0, h0x, h0p⟩ := hex
    have hneg : ∀ a, f (a + a0) = -f a := by
      intro a
      simp only [hf]
      by_cases hax : L.S a *ᵥ x = x
      · have hx' : L.S (a + a0) *ᵥ x = x := by
          rw [L.S_add, ← mulVec_mulVec, h0x, hax]
        rw [if_pos hx', if_pos hax, phase_cocycle Γ L a a0 x, h0x,
          sgnZ_add _ _ (phase_fixed_cases Γ L a0 x h0x) (phase_fixed_cases Γ L a x hax)]
        simp only [sgnZ, h0p, if_false]
        split_ifs <;> simp
      · have hx' : ¬ L.S (a + a0) *ᵥ x = x := by
          rw [L.S_add, ← mulVec_mulVec, h0x]
          exact hax
        rw [if_neg hx', if_neg hax, neg_zero]
    have hs : ∑ a, f a = ∑ a, f (a + a0) :=
      (Equiv.sum_comp (Equiv.addRight a0) f).symm
    simp only [hneg, Finset.sum_neg_distrib] at hs
    show 0 ≤ ∑ a, f a
    linarith
  · push_neg at hex
    apply Finset.sum_nonneg
    intro a _
    show 0 ≤ (if L.S a *ᵥ x = x then sgnZ (phase L a x) else 0)
    split_ifs with h
    · rw [hex a h]; simp [sgnZ]
    · exact le_refl 0

/-- The Cartan part of the average: `∑_a tr S_a ≥ 0`. -/
lemma sum_trace_nonneg {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) :
    0 ≤ ∑ a, (L.S a).trace := by
  set Pm : Matrix (Fin c) (Fin c) ℤ := ∑ a, L.S a with hPm
  have hmul : ∀ b, Pm * L.S b = Pm := by
    intro b
    rw [hPm, Finset.sum_mul]
    simp only [← L.S_add]
    exact Equiv.sum_comp (Equiv.addRight b) L.S
  have hsq : Pm * Pm = (2 ^ r : ℤ) • Pm := by
    have e1 : Pm * Pm = ∑ b, Pm * L.S b := by
      rw [← Finset.mul_sum]
    rw [e1, Finset.sum_congr rfl (fun b _ => hmul b)]
    rw [Finset.sum_const, Finset.card_univ, Fintype.card_fun, ZMod.card, Fintype.card_fin,
      ← Nat.cast_smul_eq_nsmul ℤ]
    push_cast
    rfl
  set e : Matrix (Fin c) (Fin c) ℚ := ((1 : ℚ) / 2 ^ r) • qm Pm with he
  have hee : e * e = e := by
    rw [he, Matrix.smul_mul, Matrix.mul_smul, smul_smul, ← qm_mul, hsq]
    have : qm ((2 ^ r : ℤ) • Pm) = (2 ^ r : ℚ) • qm Pm := by
      ext i j
      simp only [qm, Matrix.map_apply, Matrix.smul_apply, smul_eq_mul]
      push_cast
      ring
    rw [this, smul_smul]
    congr 1
    field_simp
  have hrk := R9.rank_eq_trace_of_idem e hee
  have htr : e.trace = (1 / 2 ^ r : ℚ) * ((Pm.trace : ℤ) : ℚ) := by
    rw [he, Matrix.trace_smul, smul_eq_mul]
    congr 1
    simp [qm, Matrix.trace]
  have h0 : (0 : ℚ) ≤ ((Pm.trace : ℤ) : ℚ) := by
    have h1 : (0 : ℚ) ≤ e.trace := by rw [← hrk]; exact Nat.cast_nonneg _
    rw [htr] at h1
    have h2 : (0 : ℚ) < 1 / 2 ^ r := by positivity
    exact (mul_nonneg_iff_of_pos_left h2).1 h1
  have h3 : 0 ≤ Pm.trace := by exact_mod_cast h0
  rw [hPm, Matrix.trace_sum] at h3
  exact h3

/-- **The average of the trace is nonnegative.** -/
theorem sum_trc_nonneg (Γ : GramData c) (L : LiftedAction Γ.G r) (R : Finset (Fin c → ℤ)) :
    0 ≤ ∑ a, trc L R a := by
  unfold trc
  rw [Finset.sum_add_distrib, Finset.sum_comm]
  exact add_nonneg (sum_trace_nonneg L)
    (Finset.sum_nonneg (fun x _ => sum_stab_nonneg Γ L x))

/-! ### Invariance under transport -/

variable {Γ Γ' : GramData c}

lemma trace_conjS (E : IntEquiv Γ.G Γ'.G) (S : Matrix (Fin c) (Fin c) ℤ) :
    (conjS E S).trace = S.trace := by
  rw [conjS, Matrix.trace_mul_comm, ← Matrix.mul_assoc, E.PQ, Matrix.one_mul]

/-- **The trace is invariant under transport**, provided `x ↦ P x` maps `R'` onto `R`. -/
theorem trc_transport (E : IntEquiv Γ.G Γ'.G) (L : LiftedAction Γ.G r)
    (R R' : Finset (Fin c → ℤ)) (hR : ∀ x, x ∈ R' ↔ E.P *ᵥ x ∈ R) (a : Fin r → ZMod 2) :
    trc (transAction E L) R' a = trc L R a := by
  unfold trc
  have hS : (transAction E L).S a = conjS E (L.S a) := rfl
  rw [hS, trace_conjS]
  congr 1
  have hinjP : Function.Injective (fun x => E.P *ᵥ x) := by
    intro x y h
    have := congrArg (fun v => E.Q *ᵥ v) h
    simpa only [mulVec_mulVec, E.QP, one_mulVec] using this
  refine Finset.sum_nbij (fun x => E.P *ᵥ x) (fun x hx => (hR x).1 hx)
    (fun x _ y _ h => hinjP h) ?_ ?_
  · intro y hy
    refine ⟨E.Q *ᵥ y, (hR _).2 (by rwa [mulVec_mulVec, E.PQ, one_mulVec]), ?_⟩
    simp only [mulVec_mulVec, E.PQ, one_mulVec]
  · intro x _
    have hfix : conjS E (L.S a) *ᵥ x = x ↔ L.S a *ᵥ (E.P *ᵥ x) = E.P *ᵥ x := by
      constructor
      · intro h
        rw [mulVec_mulVec, ← P_mul_conjS, ← mulVec_mulVec, h]
      · intro h
        apply hinjP
        simp only
        rw [mulVec_mulVec, P_mul_conjS, ← mulVec_mulVec, h]
    by_cases hx : L.S a *ᵥ (E.P *ᵥ x) = E.P *ᵥ x
    · rw [if_pos (hfix.2 hx), if_pos hx]
      congr 1
      have h1 := transPhase_eq E L a x
      unfold tph at h1
      rw [hfix.2 hx, CharTwo.add_self_eq_zero, emb_zero, add_zero] at h1
      exact h1
    · rw [if_neg (fun h => hx (hfix.1 h)), if_neg hx]

end R13
end B905.LatticeL
