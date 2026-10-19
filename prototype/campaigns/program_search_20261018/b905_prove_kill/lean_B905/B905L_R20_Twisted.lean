import B905L_R13_Trace

attribute [-instance] instAddCommGroupOfIsSimpleAddGroupOfIsNilpotent

/-!
# Round 20 (part 1): twisted averages of the weight-one trace

For a `±1`-character `χ_l(a) = (−1)^{l·a}` of `F₂^r`, the twisted average
`∑_a χ_l(a) trc L R a` is `2^r` times the multiplicity of `χ_l` in the representation of the
lifted group on `ℂ^c ⊕ ⨁_{x ∈ R} ℂ e^x`.  We prove

* `sum_chi_trc_nonneg`: it is `≥ 0` (for every finite `R`);
* `two_pow_dvd_sum_chi_trc`: it is divisible by `2^r` when `R` is stable under every `S_a`.

The Cartan part is the trace of the idempotent `2^{-r} ∑_a χ_l(a) S_a`.  For the root part,
the sum over the stabilizer of `x` of the character `χ_l · (−1)^{φ(x)/2^r}` is `0` or the order
of the stabilizer; this is constant along orbits, and Burnside's lemma gives the divisibility.
-/

open Matrix

namespace B905.LatticeL
namespace R20

open K11 R13

variable {c r : ℕ}

/-! ### Characters of `F₂^r` -/

/-- The `±1`-character `a ↦ (−1)^{l·a}` of `F₂^r`. -/
def chi (l a : Fin r → ZMod 2) : ℤ := if l ⬝ᵥ a = 0 then 1 else -1

lemma zmod2_eq_zero_or_one (u : ZMod 2) : u = 0 ∨ u = 1 := by
  revert u; decide

lemma chi_add (l a b : Fin r → ZMod 2) : chi l (a + b) = chi l a * chi l b := by
  unfold chi
  rw [dotProduct_add]
  rcases zmod2_eq_zero_or_one (l ⬝ᵥ a) with h1 | h1 <;>
    rcases zmod2_eq_zero_or_one (l ⬝ᵥ b) with h2 | h2 <;> rw [h1, h2] <;> decide

lemma chi_mul_self (l a : Fin r → ZMod 2) : chi l a * chi l a = 1 := by
  unfold chi; split_ifs <;> norm_num

lemma chi_zero (l : Fin r → ZMod 2) : chi l 0 = 1 := by
  simp [chi]

lemma chi_cases (l a : Fin r → ZMod 2) : chi l a = 1 ∨ chi l a = -1 := by
  unfold chi; split_ifs <;> simp

lemma vadd_self_zero (b : Fin r → ZMod 2) : b + b = 0 := by
  funext i
  exact CharTwo.add_self_eq_zero (b i)

/-! ### The Cartan part -/

/-- **Cartan part.** `∑_a χ_l(a) tr S_a` is a nonnegative multiple of `2^r`. -/
lemma sum_chi_trace {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (l : Fin r → ZMod 2) :
    ∃ n : ℕ, ∑ a, chi l a * (L.S a).trace = 2 ^ r * (n : ℤ) := by
  set Pm : Matrix (Fin c) (Fin c) ℤ := ∑ a, chi l a • L.S a with hPm
  have hmul : ∀ b, Pm * L.S b = chi l b • Pm := by
    intro b
    rw [hPm, Finset.sum_mul, Finset.smul_sum]
    have e1 : ∀ a, (chi l a • L.S a) * L.S b = chi l a • L.S (a + b) := by
      intro a; rw [Matrix.smul_mul, L.S_add]
    simp only [e1]
    have e2 := Equiv.sum_comp (Equiv.addRight b) (fun a => chi l (a + b) • L.S a)
    simp only [Equiv.coe_addRight, vadd_self_zero, add_assoc, add_zero] at e2
    rw [e2]
    refine Finset.sum_congr rfl (fun a _ => ?_)
    rw [chi_add, smul_smul, mul_comm]
  have hsq : Pm * Pm = (2 ^ r : ℤ) • Pm := by
    have e1 : Pm * Pm = ∑ b, chi l b • (Pm * L.S b) := by
      conv_lhs => rw [hPm]
      rw [Finset.mul_sum]
      refine Finset.sum_congr rfl (fun b _ => ?_)
      rw [Matrix.mul_smul]
    rw [e1]
    have e2 : ∀ b, chi l b • (Pm * L.S b) = Pm := by
      intro b; rw [hmul, smul_smul, chi_mul_self, one_smul]
    rw [Finset.sum_congr rfl (fun b _ => e2 b)]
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
  have hPt : Pm.trace = ∑ a, chi l a * (L.S a).trace := by
    rw [hPm, Matrix.trace_sum]
    refine Finset.sum_congr rfl (fun a _ => ?_)
    rw [Matrix.trace_smul, smul_eq_mul]
  refine ⟨e.rank, ?_⟩
  rw [← hPt]
  have h2 : ((Pm.trace : ℤ) : ℚ) = (2 ^ r : ℚ) * (e.rank : ℚ) := by
    rw [hrk, htr]
    field_simp
  exact_mod_cast h2

/-! ### The root part -/

/-- The twisted stabilizer sum of a vector `x`. -/
def stabSum {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (l : Fin r → ZMod 2)
    (x : Fin c → ℤ) : ℤ :=
  ∑ a, if L.S a *ᵥ x = x then chi l a * sgnZ (phase L a x) else 0

/-- The number of elements fixing `x`. -/
def stabCard {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (x : Fin c → ℤ) : ℕ :=
  (Finset.univ.filter (fun a => L.S a *ᵥ x = x)).card

/-- The twisted character is trivial on the stabilizer of `x`. -/
def TrivStab {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (l : Fin r → ZMod 2)
    (x : Fin c → ℤ) : Prop :=
  ∀ a, L.S a *ᵥ x = x → chi l a * sgnZ (phase L a x) = 1

lemma sgnZ_cases {m : ℕ} (z : ZMod m) : sgnZ z = 1 ∨ sgnZ z = -1 := by
  unfold sgnZ; split_ifs <;> simp

lemma chi_sgn_cases (l a : Fin r → ZMod 2) {m : ℕ} (z : ZMod m) :
    chi l a * sgnZ z = 1 ∨ chi l a * sgnZ z = -1 := by
  rcases chi_cases l a with h | h <;> rcases sgnZ_cases z with h' | h' <;> rw [h, h'] <;> simp

/-- **Dichotomy for the stabilizer sum**: it is the order of the stabilizer if the twisted
character is trivial there, and `0` otherwise. -/
lemma stabSum_eq (Γ : GramData c) (L : LiftedAction Γ.G r) (l : Fin r → ZMod 2)
    (x : Fin c → ℤ) [Decidable (TrivStab L l x)] :
    stabSum L l x = if TrivStab L l x then (stabCard L x : ℤ) else 0 := by
  classical
  set f : (Fin r → ZMod 2) → ℤ :=
    fun a => if L.S a *ᵥ x = x then chi l a * sgnZ (phase L a x) else 0 with hf
  by_cases htriv : TrivStab L l x
  · rw [if_pos htriv, stabSum, stabCard, Finset.card_filter]
    push_cast
    refine Finset.sum_congr rfl (fun a _ => ?_)
    split_ifs with h
    · exact htriv a h
    · rfl
  · rw [if_neg htriv]
    obtain ⟨a0, h0x, h0p⟩ : ∃ a0, L.S a0 *ᵥ x = x ∧ chi l a0 * sgnZ (phase L a0 x) = -1 := by
      by_contra hne
      push_neg at hne
      apply htriv
      intro a ha
      rcases chi_sgn_cases l a (phase L a x) with h | h
      · exact h
      · exact absurd h (hne a ha)
    have hneg : ∀ a, f (a + a0) = -f a := by
      intro a
      simp only [hf]
      by_cases hax : L.S a *ᵥ x = x
      · have hx' : L.S (a + a0) *ᵥ x = x := by
          rw [L.S_add, ← mulVec_mulVec, h0x, hax]
        rw [if_pos hx', if_pos hax, phase_cocycle Γ L a a0 x, h0x,
          sgnZ_add _ _ (phase_fixed_cases Γ L a0 x h0x) (phase_fixed_cases Γ L a x hax),
          chi_add]
        have : chi l a * chi l a0 * (sgnZ (phase L a0 x) * sgnZ (phase L a x)) =
            (chi l a0 * sgnZ (phase L a0 x)) * (chi l a * sgnZ (phase L a x)) := by ring
        rw [this, h0p]
        ring
      · have hx' : ¬ L.S (a + a0) *ᵥ x = x := by
          rw [L.S_add, ← mulVec_mulVec, h0x]
          exact hax
        rw [if_neg hx', if_neg hax, neg_zero]
    have hs : ∑ a, f a = ∑ a, f (a + a0) :=
      (Equiv.sum_comp (Equiv.addRight a0) f).symm
    simp only [hneg, Finset.sum_neg_distrib] at hs
    show ∑ a, f a = 0
    linarith

lemma stabSum_nonneg (Γ : GramData c) (L : LiftedAction Γ.G r) (l : Fin r → ZMod 2)
    (x : Fin c → ℤ) : 0 ≤ stabSum L l x := by
  classical
  rw [stabSum_eq Γ L l x]
  split_ifs
  · exact Nat.cast_nonneg _
  · exact le_refl 0

/-- **Twisted averages are nonnegative.** -/
theorem sum_chi_trc_nonneg (Γ : GramData c) (L : LiftedAction Γ.G r) (R : Finset (Fin c → ℤ))
    (l : Fin r → ZMod 2) : 0 ≤ ∑ a, chi l a * trc L R a := by
  have e : ∑ a, chi l a * trc L R a =
      ∑ a, chi l a * (L.S a).trace + ∑ x ∈ R, stabSum L l x := by
    unfold trc stabSum
    simp only [mul_add, Finset.sum_add_distrib, Finset.mul_sum]
    congr 1
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl (fun x _ => Finset.sum_congr rfl (fun a _ => ?_))
    split_ifs <;> simp
  rw [e]
  obtain ⟨n, hn⟩ := sum_chi_trace L l
  rw [hn]
  exact add_nonneg (by positivity) (Finset.sum_nonneg (fun x _ => stabSum_nonneg Γ L l x))

/-! ### Integrality -/

lemma S_comm {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (a g : Fin r → ZMod 2) :
    L.S a * L.S g = L.S g * L.S a := by
  rw [← L.S_add, ← L.S_add, add_comm]

lemma S_invol {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (g : Fin r → ZMod 2) :
    L.S g * L.S g = 1 := by
  rw [← L.S_add, vadd_self_zero, L.S_zero]

lemma fixed_iff_of_mul {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)
    (a g : Fin r → ZMod 2) (x : Fin c → ℤ) :
    L.S a *ᵥ (L.S g *ᵥ x) = L.S g *ᵥ x ↔ L.S a *ᵥ x = x := by
  constructor
  · intro h
    have h1 := congrArg (fun v => L.S g *ᵥ v) h
    simp only [mulVec_mulVec] at h1
    rwa [← Matrix.mul_assoc, S_comm L g a, Matrix.mul_assoc, S_invol, Matrix.mul_one,
      one_mulVec] at h1
  · intro h
    rw [mulVec_mulVec, S_comm, ← mulVec_mulVec, h]

lemma phase_mulVec_of_fixed (Γ : GramData c) (L : LiftedAction Γ.G r) (a g : Fin r → ZMod 2)
    (x : Fin c → ℤ) (hx : L.S a *ᵥ x = x) : phase L a (L.S g *ᵥ x) = phase L a x := by
  have h1 := phase_cocycle Γ L a g x
  have h2 := phase_cocycle Γ L g a x
  rw [hx, add_comm g a] at h2
  rw [h2] at h1
  linear_combination -h1

lemma trivStab_mulVec (Γ : GramData c) (L : LiftedAction Γ.G r) (l g : Fin r → ZMod 2)
    (x : Fin c → ℤ) : TrivStab L l (L.S g *ᵥ x) ↔ TrivStab L l x := by
  constructor
  · intro h a ha
    have := h a ((fixed_iff_of_mul L a g x).2 ha)
    rwa [phase_mulVec_of_fixed Γ L a g x ha] at this
  · intro h a ha
    have ha' := (fixed_iff_of_mul L a g x).1 ha
    rw [phase_mulVec_of_fixed Γ L a g x ha']
    exact h a ha'

/-- The action of `F₂^r` (written multiplicatively) on an `S`-stable finite set of vectors with
trivial twisted stabilizer character. -/
def actSet {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (T : Finset (Fin c → ℤ))
    (hT : ∀ a x, x ∈ T → L.S a *ᵥ x ∈ T) :
    MulAction (Multiplicative (Fin r → ZMod 2)) T where
  smul a y := ⟨L.S (Multiplicative.toAdd a) *ᵥ y.1, hT _ _ y.2⟩
  one_smul y := by
    apply Subtype.ext
    show L.S (Multiplicative.toAdd 1) *ᵥ y.1 = y.1
    rw [toAdd_one, L.S_zero, one_mulVec]
  mul_smul a b y := by
    apply Subtype.ext
    show L.S (Multiplicative.toAdd (a * b)) *ᵥ y.1 =
      L.S (Multiplicative.toAdd a) *ᵥ (L.S (Multiplicative.toAdd b) *ᵥ y.1)
    rw [toAdd_mul, L.S_add, mulVec_mulVec]

/-- **Burnside**: the stabilizer orders over an `S`-stable finite set sum to a multiple
of `2^r`. -/
lemma two_pow_dvd_sum_stabCard {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)
    (T : Finset (Fin c → ℤ)) (hT : ∀ a x, x ∈ T → L.S a *ᵥ x ∈ T) :
    (2 ^ r : ℕ) ∣ ∑ x ∈ T, stabCard L x := by
  classical
  letI := actSet L T hT
  have hB := MulAction.sum_card_fixedBy_eq_card_orbits_mul_card_group
    (Multiplicative (Fin r → ZMod 2)) T
  have hα : Fintype.card (Multiplicative (Fin r → ZMod 2)) = 2 ^ r := by
    rw [Fintype.card_multiplicative, Fintype.card_fun, ZMod.card, Fintype.card_fin]
  have hfix : ∀ a : Multiplicative (Fin r → ZMod 2),
      Fintype.card (MulAction.fixedBy T a) =
        (Finset.univ.filter (fun y : T => L.S (Multiplicative.toAdd a) *ᵥ y.1 = y.1)).card := by
    intro a
    rw [Fintype.card_eq_nat_card, ← Nat.card_eq_finsetCard]
    apply Nat.card_congr
    exact Equiv.subtypeEquivRight (fun y => by
      simp only [MulAction.mem_fixedBy, Finset.mem_filter, Finset.mem_univ,
        true_and]
      exact ⟨fun h => congrArg Subtype.val h, fun h => Subtype.ext h⟩)
  have hsum : ∑ x ∈ T, stabCard L x =
      ∑ a : Multiplicative (Fin r → ZMod 2), Fintype.card (MulAction.fixedBy T a) := by
    simp only [hfix, stabCard, Finset.card_filter]
    rw [Finset.sum_comm]
    refine Fintype.sum_equiv Multiplicative.ofAdd _ _ (fun y => ?_)
    exact (Finset.sum_coe_sort T (fun x => if L.S y *ᵥ x = x then 1 else 0)).symm
  rw [hsum, hB, hα]
  exact Dvd.intro_left _ rfl

lemma sum_stabSum_eq (Γ : GramData c) (L : LiftedAction Γ.G r) (l : Fin r → ZMod 2)
    (R : Finset (Fin c → ℤ)) :
    ∃ T : Finset (Fin c → ℤ), (∀ x, x ∈ T ↔ x ∈ R ∧ TrivStab L l x) ∧
      ∑ x ∈ R, stabSum L l x = ∑ x ∈ T, (stabCard L x : ℤ) := by
  classical
  refine ⟨R.filter (TrivStab L l), fun x => by simp, ?_⟩
  rw [Finset.sum_filter]
  refine Finset.sum_congr rfl (fun x _ => ?_)
  rw [stabSum_eq Γ L l x]

/-- **Integrality of twisted averages**: for an `S`-stable finite set `R`, the twisted average
`∑_a χ_l(a) trc L R a` is a multiple of `2^r`. -/
theorem two_pow_dvd_sum_chi_trc (Γ : GramData c) (L : LiftedAction Γ.G r)
    (R : Finset (Fin c → ℤ)) (hR : ∀ a x, x ∈ R → L.S a *ᵥ x ∈ R) (l : Fin r → ZMod 2) :
    (2 ^ r : ℤ) ∣ ∑ a, chi l a * trc L R a := by
  have e : ∑ a, chi l a * trc L R a =
      ∑ a, chi l a * (L.S a).trace + ∑ x ∈ R, stabSum L l x := by
    unfold trc stabSum
    simp only [mul_add, Finset.sum_add_distrib, Finset.mul_sum]
    congr 1
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl (fun x _ => Finset.sum_congr rfl (fun a _ => ?_))
    split_ifs <;> simp
  rw [e]
  obtain ⟨n, hn⟩ := sum_chi_trace L l
  obtain ⟨T, hT, hsum⟩ := sum_stabSum_eq Γ L l R
  have hTs : ∀ a x, x ∈ T → L.S a *ᵥ x ∈ T := by
    intro a x hx
    rw [hT] at hx ⊢
    exact ⟨hR a x hx.1, (trivStab_mulVec Γ L l a x).2 hx.2⟩
  obtain ⟨m, hm⟩ := two_pow_dvd_sum_stabCard L T hTs
  rw [hn, hsum, ← Nat.cast_sum, hm]
  push_cast
  exact Dvd.dvd.add (Dvd.intro _ rfl) (Dvd.intro _ rfl)

end R20
end B905.LatticeL
