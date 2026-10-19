# Round 20 source
Full source of the Round 20 Lean files (all listed in `lakefile.toml`). `B905L.lean` and all earlier files are unchanged.
Exploration scripts (Python, not part of the Lean development) are in `scripts/R20/`.

## `B905L_R20_Twisted.lean`

```lean
import B905L_R13_Trace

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
  fin_cases u <;> simp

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
```

## `B905L_R20_SelfPair.lean`

```lean
import B905L_R20_Twisted
import B905L_R16_TraceExact
import B905L_R19_Cor

/-!
# Round 20 (part 2): the self-pairing bound on `E8`, except for one case

For a lifted action on a rank-8 Gram matrix (`≅ E8`), call a subspace `W ≤ F₂^r` an
**anomaly radical** if translating by elements of `W` never changes type zero
(`IsAnomalyRadical`). The self-pairing bound `r + dim W ≤ 10` (`SelfPairBound`) is what
`BlockPresL 2` needs (part 3).

Using the exact traces `trc ∈ {−8, 24}` (Round 16) and the twisted averages (part 1):

* `rank_le_eight_of_radical`: `W ≠ 0 ⇒ r ≤ 8` (integrality of a twisted average);
* `rank_le_five_of_radical`: `dim W ≥ 4 ⇒ r ≤ 5` (positivity of the twisted averages over
  the annihilator of `W`, and divisibility of `W`-periodic sums by `|W|`);
* `selfPair_or_exceptional`: `r + dim W ≤ 10`, or `(r, dim W) = (8, 3)`.
-/

open Matrix

namespace B905.LatticeL
namespace R20

open K11 R13 R16

/-- `W` is an **anomaly radical** of the lifted action: translating by `w ∈ W` does not change
type zero. -/
def IsAnomalyRadical {c r : ℕ} {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) (W : Submodule (ZMod 2) (Fin r → ZMod 2)) : Prop :=
  ∀ w ∈ W, ∀ x, TypeZero F (x + w) ↔ TypeZero F x

/-- **The self-pairing bound** on rank-8 Gram data: `r + dim W ≤ 10` for every anomaly
radical `W`. -/
def SelfPairBound : Prop :=
  ∀ (r : ℕ) (Γ : GramData 8) (L : LiftedAction Γ.G r) (F : FixedData L)
    (W : Submodule (ZMod 2) (Fin r → ZMod 2)), IsAnomalyRadical F W →
      r + Module.finrank (ZMod 2) W ≤ 10

variable {r : ℕ}

/-! ### Character sums on `F₂^r` -/

lemma zmod2_one_of_ne {u : ZMod 2} (h : u ≠ 0) : u = 1 := by
  revert u; decide

lemma chi_single_self {i : Fin r} {w : Fin r → ZMod 2} (hw : w i ≠ 0) :
    chi (Pi.single i 1) w = -1 := by
  have : (Pi.single i (1 : ZMod 2) : Fin r → ZMod 2) ⬝ᵥ w = w i := by
    simp [dotProduct, Pi.single_apply]
  unfold chi
  rw [this, if_neg hw]

/-- A sum of a function negated by the translation by `a0` vanishes. -/
lemma sum_eq_zero_of_neg (f : (Fin r → ZMod 2) → ℤ) (a0 : Fin r → ZMod 2)
    (h : ∀ a, f (a + a0) = -f a) : ∑ a, f a = 0 := by
  have hs : ∑ a, f a = ∑ a, f (a + a0) := (Equiv.sum_comp (Equiv.addRight a0) f).symm
  simp only [h, Finset.sum_neg_distrib] at hs
  linarith

lemma sum_chi (l : Fin r → ZMod 2) : ∑ a, chi l a = if l = 0 then (2 ^ r : ℤ) else 0 := by
  split_ifs with hl
  · subst hl
    simp only [chi, zero_dotProduct, if_true, Finset.sum_const, Finset.card_univ,
      Fintype.card_fun, ZMod.card, Fintype.card_fin, nsmul_eq_mul, mul_one]
    push_cast; rfl
  · obtain ⟨i, hi⟩ : ∃ i, l i ≠ 0 := by
      by_contra h; push_neg at h; exact hl (funext h)
    apply sum_eq_zero_of_neg _ (Pi.single i 1)
    intro a
    have : chi l (Pi.single i 1) = -1 := by
      unfold chi
      have e : l ⬝ᵥ (Pi.single i (1 : ZMod 2)) = l i := by simp [dotProduct, Pi.single_apply]
      rw [e, if_neg hi]
    rw [chi_add, this]; ring

/-! ### The anomaly indicator and the twisted averages on `E8` -/

/-- `0` for type zero, `1` otherwise. -/
noncomputable def eps {c : ℕ} {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) (a : Fin r → ZMod 2) : ℤ := by
  classical exact if TypeZero F a then 0 else 1

lemma eps_cases {c : ℕ} {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) (a : Fin r → ZMod 2) : eps F a = 0 ∨ eps F a = 1 := by
  unfold eps; split_ifs <;> simp

lemma eps_eq_zero_iff {c : ℕ} {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    (F : FixedData L) (a : Fin r → ZMod 2) : eps F a = 0 ↔ TypeZero F a := by
  unfold eps; split_ifs with h <;> simp [h]

lemma eps_zero (Γ : GramData 8) (L : LiftedAction Γ.G r) (F : FixedData L) : eps F 0 = 0 :=
  (eps_eq_zero_iff F 0).2 (typeZero_zero Γ L F)

/-- The exact trace on `E8`, uniformly in `a`. -/
lemma trc_formula (L : LiftedAction E8Data.G r) (F : FixedData L) (a : Fin r → ZMod 2) :
    trc L rootE8 a = -8 + 32 * eps F a + if a = 0 then 256 else 0 := by
  by_cases ha : a = 0
  · subst ha
    rw [trc_zero, rootE8_card, eps_zero E8Data L F, if_pos rfl]
    norm_num
  · rw [if_neg ha]
    have h := trc_eq_E8 L F a ha
    unfold eps
    split_ifs with hT
    · rw [h.1 hT]; norm_num
    · rw [h.2 hT]; norm_num

/-- The twisted average of the trace on `E8` in terms of the anomaly indicator. -/
lemma sum_chi_trc_E8 (L : LiftedAction E8Data.G r) (F : FixedData L) (l : Fin r → ZMod 2) :
    ∑ a, chi l a * trc L rootE8 a =
      256 - 8 * (∑ a, chi l a) + 32 * ∑ a, chi l a * eps F a := by
  have e : ∀ a, chi l a * trc L rootE8 a =
      -8 * chi l a + 32 * (chi l a * eps F a) + (if a = 0 then (256 : ℤ) else 0) := by
    intro a
    rw [trc_formula]
    split_ifs with h
    · subst h; rw [chi_zero]; ring
    · ring
  rw [Finset.sum_congr rfl (fun a _ => e a), Finset.sum_add_distrib, Finset.sum_add_distrib,
    ← Finset.mul_sum, ← Finset.mul_sum, Finset.sum_ite_eq' Finset.univ (0 : Fin r → ZMod 2),
    if_pos (Finset.mem_univ _)]
  ring

lemma rootE8_stable (L : LiftedAction E8Data.G r) (a : Fin r → ZMod 2) (x : Fin 8 → ℤ)
    (hx : x ∈ rootE8) : L.S a *ᵥ x ∈ rootE8 := by
  rw [mem_rootE8] at hx ⊢
  have h : (L.S a *ᵥ x) ⬝ᵥ (E8 *ᵥ (L.S a *ᵥ x)) = x ⬝ᵥ (E8 *ᵥ x) := by
    rw [← bil_conj]
    exact congrArg (fun M => x ⬝ᵥ (M *ᵥ x)) (L.isometry a)
  rw [h, hx]

/-! ### `W ≠ 0 ⇒ r ≤ 8` -/

lemma eps_add_of_radical {c : ℕ} {G : Matrix (Fin c) (Fin c) ℤ} {L : LiftedAction G r}
    {F : FixedData L} {W : Submodule (ZMod 2) (Fin r → ZMod 2)} (hW : IsAnomalyRadical F W)
    {w : Fin r → ZMod 2} (hw : w ∈ W) (x : Fin r → ZMod 2) : eps F (x + w) = eps F x := by
  unfold eps
  have := hW w hw x
  by_cases h : TypeZero F x
  · rw [if_pos (this.2 h), if_pos h]
  · rw [if_neg (fun h' => h (this.1 h')), if_neg h]

/-- **An anomaly radical `W ≠ 0` forces `r ≤ 8`** on `E8`. -/
theorem rank_le_eight_of_radical_E8 (L : LiftedAction E8Data.G r) (F : FixedData L)
    (W : Submodule (ZMod 2) (Fin r → ZMod 2)) (hW : IsAnomalyRadical F W) (hne : W ≠ ⊥) :
    r ≤ 8 := by
  obtain ⟨w0, hw0, hw0ne⟩ := Submodule.exists_mem_ne_zero_of_ne_bot hne
  obtain ⟨i, hi⟩ : ∃ i, w0 i ≠ 0 := by
    by_contra h; push_neg at h; exact hw0ne (funext h)
  set l : Fin r → ZMod 2 := Pi.single i 1 with hl
  have hl0 : l ≠ 0 := by
    intro h
    have := congrFun h i
    simp [hl] at this
  have hS : ∑ a, chi l a * eps F a = 0 := by
    apply sum_eq_zero_of_neg _ w0
    intro a
    rw [chi_add, chi_single_self hi, eps_add_of_radical hW hw0 a]
    ring
  have hdvd := two_pow_dvd_sum_chi_trc E8Data L rootE8 (rootE8_stable L) l
  rw [sum_chi_trc_E8, hS, sum_chi, if_neg hl0] at hdvd
  norm_num at hdvd
  have h256 : ((2 : ℤ) ^ r) ∣ (2 : ℤ) ^ 8 := by norm_num; exact hdvd
  have h' : (2 ^ r : ℕ) ∣ 2 ^ 8 := by exact_mod_cast h256
  exact (Nat.pow_dvd_pow_iff_le_right (by norm_num)).1 h'

/-! ### `dim W ≥ 4 ⇒ r ≤ 5` -/

/-- A `W`-periodic function has a sum divisible by `|W|`. -/
lemma card_dvd_sum_of_periodic (W : Submodule (ZMod 2) (Fin r → ZMod 2))
    (g : (Fin r → ZMod 2) → ℤ) (hg : ∀ w ∈ W, ∀ a, g (a + w) = g a) :
    (2 ^ Module.finrank (ZMod 2) W : ℤ) ∣ ∑ a, g a := by
  classical
  obtain ⟨C, hC⟩ := Submodule.exists_isCompl W
  set e := Submodule.prodEquivOfIsCompl C W hC.symm with he
  have h1 : ∑ a, g a = ∑ p : C × W, g (e p) :=
    (Fintype.sum_equiv e.toEquiv _ _ (fun _ => rfl)).symm
  have h2 : ∀ p : C × W, g (e p) = g p.1 := by
    intro p
    rw [he, Submodule.coe_prodEquivOfIsCompl']
    exact hg p.2 p.2.2 p.1
  rw [h1, Fintype.sum_prod_type]
  simp only [h2, Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
  have hcard : (Fintype.card W : ℤ) = 2 ^ Module.finrank (ZMod 2) W := by
    have := R15.card_submodule W
    rw [Nat.card_eq_fintype_card] at this
    exact_mod_cast this
  rw [Finset.sum_congr rfl (fun c _ => by rw [hcard])]
  rw [← Finset.mul_sum]
  exact Dvd.intro _ rfl

/-- Separation by a character of the annihilator. -/
lemma exists_annihilator_chi (W : Submodule (ZMod 2) (Fin r → ZMod 2)) {a : Fin r → ZMod 2}
    (ha : a ∉ W) : ∃ l, (∀ w ∈ W, l ⬝ᵥ w = 0) ∧ l ⬝ᵥ a ≠ 0 := by
  classical
  obtain ⟨φ, hφa, hφp⟩ := Submodule.exists_dual_map_eq_bot_of_notMem ha inferInstance
  have hφ0 : ∀ y ∈ W, φ y = 0 := by
    intro y hy
    have : φ y ∈ Submodule.map φ W := ⟨y, hy, rfl⟩
    rw [hφp] at this
    exact this
  set l : Fin r → ZMod 2 := fun i => φ (fun j => if i = j then 1 else 0) with hl
  have hφl : ∀ v, φ v = l ⬝ᵥ v := by
    intro v
    rw [LinearMap.pi_apply_eq_sum_univ φ v, dotProduct]
    refine Finset.sum_congr rfl (fun i _ => ?_)
    rw [smul_eq_mul, mul_comm]
  refine ⟨l, fun w hw => ?_, ?_⟩
  · rw [← hφl]; exact hφ0 w hw
  · rw [← hφl]; exact hφa

/-- The annihilator of `W` (for the dot product). -/
noncomputable def annih (W : Submodule (ZMod 2) (Fin r → ZMod 2)) :
    Finset (Fin r → ZMod 2) := by
  classical exact Finset.univ.filter (fun l => ∀ w ∈ W, l ⬝ᵥ w = 0)

lemma mem_annih (W : Submodule (ZMod 2) (Fin r → ZMod 2)) (l : Fin r → ZMod 2) :
    l ∈ annih W ↔ ∀ w ∈ W, l ⬝ᵥ w = 0 := by
  unfold annih; simp

/-- Orthogonality over the annihilator. -/
lemma sum_annih_chi_of_not_mem (W : Submodule (ZMod 2) (Fin r → ZMod 2)) {a : Fin r → ZMod 2}
    (ha : a ∉ W) : ∑ l ∈ annih W, chi l a = 0 := by
  classical
  obtain ⟨l0, hl0W, hl0a⟩ := exists_annihilator_chi W ha
  have hmem : ∀ l, l ∈ annih W ↔ l + l0 ∈ annih W := by
    intro l
    simp only [mem_annih, add_dotProduct]
    constructor
    · intro h w hw; rw [h w hw, hl0W w hw, add_zero]
    · intro h w hw; have := h w hw; rwa [hl0W w hw, add_zero] at this
  have hchi : chi l0 a = -1 := by unfold chi; rw [if_neg hl0a]
  have hneg : ∀ l, chi (l + l0) a = -chi l a := by
    intro l
    unfold chi
    rw [add_dotProduct]
    rcases zmod2_eq_zero_or_one (l ⬝ᵥ a) with h1 | h1 <;>
      rcases zmod2_eq_zero_or_one (l0 ⬝ᵥ a) with h2 | h2
    all_goals first
      | exact absurd h2 hl0a
      | (rw [h1, h2]; decide)
  have hs : ∑ l ∈ annih W, chi l a = ∑ l ∈ annih W, chi (l + l0) a := by
    refine Finset.sum_nbij' (fun l => l + l0) (fun l => l + l0) ?_ ?_ ?_ ?_ ?_
    · intro l hl; exact (hmem l).1 hl
    · intro l hl; exact (hmem l).1 hl
    · intro l _; simp only; rw [add_assoc, vadd_self_zero, add_zero]
    · intro l _; simp only; rw [add_assoc, vadd_self_zero, add_zero]
    · intro l _; simp only; rw [add_assoc, vadd_self_zero, add_zero]
  simp only [hneg, Finset.sum_neg_distrib] at hs
  linarith

/-- **An anomaly radical of dimension `≥ 4` forces `r ≤ 5`** on `E8`. -/
theorem rank_le_five_of_radical_E8 (L : LiftedAction E8Data.G r) (F : FixedData L)
    (W : Submodule (ZMod 2) (Fin r → ZMod 2)) (hW : IsAnomalyRadical F W)
    (h4 : 4 ≤ Module.finrank (ZMod 2) W) : r ≤ 5 := by
  classical
  set Sh : (Fin r → ZMod 2) → ℤ := fun l => ∑ a, chi l a * eps F a with hSh
  -- every nontrivial annihilator character has `Sh l ≥ 0`
  have hpos : ∀ l ∈ annih W, 0 ≤ Sh l := by
    intro l hl
    by_cases hl0 : l = 0
    · subst hl0
      simp only [hSh, chi, zero_dotProduct, if_true, one_mul]
      exact Finset.sum_nonneg (fun a _ => by rcases eps_cases F a with h | h <;> simp [h])
    have hnn := sum_chi_trc_nonneg E8Data L rootE8 l
    rw [sum_chi_trc_E8, sum_chi, if_neg hl0] at hnn
    have hge : -8 ≤ Sh l := by simp only [hSh]; linarith
    have hdvd : (16 : ℤ) ∣ Sh l := by
      have h1 := card_dvd_sum_of_periodic W (fun a => chi l a * eps F a) (by
        intro w hw a
        simp only
        rw [eps_add_of_radical hW hw a, chi_add]
        have : chi l w = 1 := by unfold chi; rw [if_pos ((mem_annih W l).1 hl w hw)]
        rw [this, mul_one])
      have h2 : (16 : ℤ) ∣ 2 ^ Module.finrank (ZMod 2) W := by
        have : (2 : ℤ) ^ 4 ∣ 2 ^ Module.finrank (ZMod 2) W := pow_dvd_pow 2 h4
        norm_num at this; exact this
      exact dvd_trans h2 h1
    obtain ⟨k, hk⟩ := hdvd
    have : 0 ≤ k := by
      by_contra hneg
      push_neg at hneg
      have : k ≤ -1 := by omega
      linarith
    rw [hk]; positivity
  -- the sum over the annihilator vanishes
  have hsum0 : ∑ l ∈ annih W, Sh l = 0 := by
    simp only [hSh]
    rw [Finset.sum_comm]
    apply Finset.sum_eq_zero
    intro a _
    by_cases ha : a ∈ W
    · have : eps F a = 0 := by
        have := eps_add_of_radical hW ha 0
        rw [zero_add, eps_zero E8Data L F] at this
        exact this
      simp [this]
    · rw [← Finset.sum_mul, sum_annih_chi_of_not_mem W ha, zero_mul]
  have hall := (Finset.sum_eq_zero_iff_of_nonneg hpos).1 hsum0
  have h0 : Sh 0 = 0 := hall 0 ((mem_annih W 0).2 (fun w _ => zero_dotProduct w))
  simp only [hSh, chi, zero_dotProduct, if_true, one_mul] at h0
  have hzero : ∀ a, eps F a = 0 :=
    (Finset.sum_eq_zero_iff_of_nonneg (fun a _ => by
      rcases eps_cases F a with h | h <;> simp [h])).1 h0 |>
    fun h a => h a (Finset.mem_univ a)
  exact rank_le_five_E8 L F (fun a _ => (eps_eq_zero_iff F a).1 (hzero a))

/-! ### Transport to an arbitrary rank-8 Gram matrix -/

lemma radical_transport {Γ Γ' : GramData 8} (E : IntEquiv Γ.G Γ'.G) {L : LiftedAction Γ.G r}
    (F : FixedData L) (W : Submodule (ZMod 2) (Fin r → ZMod 2)) (hW : IsAnomalyRadical F W) :
    IsAnomalyRadical (transFixed E F) W := by
  intro w hw x
  rw [transFixed_typeZero_iff, transFixed_typeZero_iff]
  exact hW w hw x

/-- The self-pairing dichotomy on any rank-8 Gram matrix. -/
theorem selfPair_or_exceptional (Γ : GramData 8) (L : LiftedAction Γ.G r) (F : FixedData L)
    (W : Submodule (ZMod 2) (Fin r → ZMod 2)) (hW : IsAnomalyRadical F W) :
    r + Module.finrank (ZMod 2) W ≤ 10 ∨ (r = 8 ∧ Module.finrank (ZMod 2) W = 3) := by
  obtain ⟨P, hP, hdet⟩ := R12.gramData8_equiv_E8_unimodular Γ
  have E : IntEquiv Γ.G E8Data.G := intEquivOfDet P hdet hP
  set L' := transAction E L
  set F' := transFixed E F
  have hW' := radical_transport E F W hW
  have h9 : r ≤ 9 := R19.rank_le_nine_E8 Γ L
  have hWr : Module.finrank (ZMod 2) W ≤ r := by
    have := Submodule.finrank_le W
    rwa [Module.finrank_fin_fun] at this
  by_cases hW0 : W = ⊥
  · left
    rw [hW0, finrank_bot]; omega
  have h8 := rank_le_eight_of_radical_E8 L' F' W hW' hW0
  by_cases h4 : 4 ≤ Module.finrank (ZMod 2) W
  · left
    have h5 := rank_le_five_of_radical_E8 L' F' W hW' h4
    omega
  · have h1 : 1 ≤ Module.finrank (ZMod 2) W := by
      rw [Nat.one_le_iff_ne_zero]
      intro h
      exact hW0 (Submodule.finrank_eq_zero.1 h)
    omega

/-- **The self-pairing bound reduces to one configuration**: it holds as soon as no lifted
action of rank `8` on a rank-8 Gram matrix has an anomaly radical of dimension `3`. -/
theorem selfPairBound_of_no_exceptional
    (h83 : ∀ (Γ : GramData 8) (L : LiftedAction Γ.G 8) (F : FixedData L)
      (W : Submodule (ZMod 2) (Fin 8 → ZMod 2)), IsAnomalyRadical F W →
        Module.finrank (ZMod 2) W ≠ 3) : SelfPairBound := by
  intro r Γ L F W hW
  rcases selfPair_or_exceptional Γ L F W hW with h | ⟨hr, hd⟩
  · exact h
  · subst hr
    exact absurd hd (h83 Γ L F W hW)

end R20
end B905.LatticeL
```

## `B905L_R20_BlockPres.lean`

```lean
import B905L_R20_SelfPair
import B905L_R14_Additive
import B905L_R14_Product

/-!
# Round 20 (part 3): `BlockPresL 2` from the self-pairing bound

Let a lifted action preserve both blocks of `ℤ^8 ⊥ ℤ^8` and satisfy all hypotheses of
Statement L. Write `K_U` (`trivU`) and `K_R` (`trivR`) for the subgroups acting trivially on
the first and on the second block.

* Project to the first block, restricted to a complement `C ⊇ K_R` of `K_U`. By additivity of
  the anomaly (`typeZero_iff_blocks`) and global type zero, translating by `K_R` does not change
  the anomaly of the projection: `K_R` is an anomaly radical of the projected action
  (`half_U`). The self-pairing bound gives `r − dim K_U + dim K_R ≤ 10`.
* Symmetrically (`half_R`), `r − dim K_R + dim K_U ≤ 10`.
* Adding: `r ≤ 10` (`blockPresL_two_of_selfPair`).

With part 2, `BlockPresL 2`, and hence Statement L on `E8 ⊥ E8` (`LHoldsOnBlocks8 2`), reduces
to excluding a single configuration on `E8`: a lifted action of rank 8 with an anomaly radical
of dimension 3 (`blockPresL_two_of_no_exceptional`, `LHoldsOnBlocks8_two_of_no_exceptional`).
-/

open Matrix

namespace B905.LatticeL
namespace R20

open K11 R8 R13 R14

/-! ### The subgroup acting trivially on the second summand, and the projection to it -/

section Proj

variable {n m r r0 : ℕ}

/-- The subgroup of elements acting trivially on the second summand. -/
def trivR (n m : ℕ) {G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ} (L : LiftedAction G r)
    (hS : ∀ a, IsBlockDiag n m n m (L.S a)) : Submodule (ZMod 2) (Fin r → ZMod 2) where
  carrier := {a | subR n m n m (L.S a) = 1 ∧ ∀ i, L.t a (Fin.natAdd n i) = 0}
  zero_mem' := ⟨by rw [L.S_zero, subR_one], fun i => by rw [L.t_zero]; rfl⟩
  add_mem' := by
    rintro a b ⟨haR, hat⟩ ⟨hbR, hbt⟩
    refine ⟨by rw [L.S_add, subR_mul _ _ (hS a), haR, hbR, Matrix.one_mul], fun i => ?_⟩
    have hcol : (fun k => L.S b k (Fin.natAdd n i)) =
        fun k => (1 : Matrix (Fin (n + m)) (Fin (n + m)) ℤ) k (Fin.natAdd n i) := by
      funext k
      refine Fin.addCases (fun j => ?_) (fun j => ?_) k
      · rw [(hS b).ur, Matrix.one_apply_ne]
        intro h; have := congrArg Fin.val h; simp at this; omega
      · have := congrFun (congrFun hbR j) i
        simp only [subR, Matrix.of_apply] at this
        rw [this, Matrix.one_apply, Matrix.one_apply]
        simp only [Fin.natAdd_inj]
    rw [L.cocycle, hcol, Fbit_basis, Fin.sum_univ_add]
    simp only [hat, hbt, zero_mul, Finset.sum_const_zero, add_zero, (hS b).ur,
      Int.cast_zero, mul_zero, ZMod.val_zero, Nat.cast_zero]
  smul_mem' := by
    rintro x a ⟨haR, hat⟩
    rcases (show ∀ k : ZMod 2, k = 0 ∨ k = 1 by decide) x with rfl | rfl
    · rw [zero_smul]
      exact ⟨by rw [L.S_zero, subR_one], fun i => by rw [L.t_zero]; rfl⟩
    · rw [one_smul]; exact ⟨haR, hat⟩

/-- **The action on the second summand** of an action preserving `ℤ^n ⊥ ℤ^m`, given that it is
faithful there. -/
def projR (Γ : GramData (n + m)) (hG : IsBlockDiag n m n m Γ.G) (L : LiftedAction Γ.G r)
    (hS : ∀ a, IsBlockDiag n m n m (L.S a))
    (hfaith : ∀ a, subR n m n m (L.S a) = 1 → (∀ i, L.t a (Fin.natAdd n i) = 0) → a = 0) :
    LiftedAction (gramR Γ hG).G r where
  S a := subR n m n m (L.S a)
  t a i := L.t a (Fin.natAdd n i)
  S_zero := by rw [L.S_zero, subR_one]
  t_zero := by funext i; rw [L.t_zero]; rfl
  isometry a := by
    show (subR n m n m (L.S a))ᵀ * subR n m n m Γ.G * subR n m n m (L.S a) = subR n m n m Γ.G
    rw [← subR_transpose, ← subR_mul _ _ (hS a).transpose,
      ← subR_mul _ _ ((hS a).transpose.mul hG), L.isometry]
  S_add a b := by rw [L.S_add, subR_mul _ _ (hS a)]
  cocycle a b i := by
    have hc := L.cocycle a b (Fin.natAdd n i)
    rw [Fin.sum_univ_add] at hc
    simp only [(hS b).ur, Int.cast_zero, mul_zero, Finset.sum_const_zero, zero_add] at hc
    rw [hc]
    have hcol : (fun k => L.S b k (Fin.natAdd n i)) =
        Fin.append (0 : Fin n → ℤ) (fun k => subR n m n m (L.S b) k i) := by
      funext k
      refine Fin.addCases (fun j => ?_) (fun j => ?_) k
      · simp only [Fin.append_left, Pi.zero_apply, (hS b).ur]
      · simp only [Fin.append_right, subR, Matrix.of_apply]
    rw [hcol, Fbit_appendR hG (hS a)]
    rfl
  faithful a hS1 ht := hfaith a hS1 (fun i => congrFun ht i)

lemma projR_phase (Γ : GramData (n + m)) (hG : IsBlockDiag n m n m Γ.G) (L : LiftedAction Γ.G r)
    (hS : ∀ a, IsBlockDiag n m n m (L.S a))
    (hfaith : ∀ a, subR n m n m (L.S a) = 1 → (∀ i, L.t a (Fin.natAdd n i) = 0) → a = 0)
    (a : Fin r → ZMod 2) (y : Fin m → ℤ) :
    phase (projR Γ hG L hS hfaith) a y = phase L a (Fin.append 0 y) := by
  rw [phase_appendR hG L a (hS a)]
  rfl

lemma numZ_natAdd {G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ}
    (ι : (Fin r0 → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2)) (L : LiftedAction G r)
    (a : Fin r0 → ZMod 2) (hS : IsBlockDiag n m n m (L.S (ι a)))
    (hS1 : subR n m n m (L.S (ι a)) = 1) (i : Fin m) :
    numZ ι L a (Fin.natAdd n i) = 2 ^ r0 * tZ L (ι a) (Fin.natAdd n i) := by
  have hv : vecMul (sigmaZ ι L) (L.S (ι a)) (Fin.natAdd n i) =
      sigmaZ ι L (Fin.natAdd n i) := by
    simp only [vecMul, dotProduct, Fin.sum_univ_add, hS.ur, mul_zero,
      Finset.sum_const_zero, zero_add]
    rw [Finset.sum_eq_single i]
    · have := congrFun (congrFun hS1 i) i
      simp only [subR, Matrix.of_apply, Matrix.one_apply_eq] at this
      rw [this, mul_one]
    · intro j _ hj
      have := congrFun (congrFun hS1 j) i
      simp only [subR, Matrix.of_apply, Matrix.one_apply_ne hj] at this
      rw [this, mul_zero]
    · intro h; exact absurd (Finset.mem_univ i) h
  simp only [numZ, Pi.sub_apply, Pi.smul_apply, smul_eq_mul, hv, sub_self, sub_zero]

/-- On a complement of the subgroup acting trivially on the second summand, the renormalized
action is faithful on the second summand. -/
lemma projR_faithful_of_compl {G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ}
    (ι : (Fin r0 → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2)) (L : LiftedAction G r)
    (hι : Function.Injective ι) (hS : ∀ a, IsBlockDiag n m n m (L.S a))
    (hC : ∀ a, ι a ∈ trivR n m L hS → ι a = 0) (a : Fin r0 → ZMod 2)
    (hS1 : subR n m n m ((restrictSub ι L hι).S a) = 1)
    (ht : ∀ i, (restrictSub ι L hι).t a (Fin.natAdd n i) = 0) : a = 0 := by
  apply hι
  rw [map_zero]
  apply hC a
  refine ⟨hS1, fun i => ?_⟩
  have hti := ht i
  change ((nZ ι L a (Fin.natAdd n i) : ℤ) : ZMod (2 ^ (r0 + 1))) = 0 at hti
  have hn := two_pow_mul_nZ ι L a (Fin.natAdd n i)
  rw [numZ_natAdd ι L a (hS (ι a)) hS1] at hn
  obtain ⟨k, hk⟩ := (ZMod.intCast_zmod_eq_zero_iff_dvd _ _).1 hti
  rw [← cast_tZ]
  apply (ZMod.intCast_zmod_eq_zero_iff_dvd _ _).2
  refine ⟨k, ?_⟩
  have hpos : (2 ^ r0 : ℤ) ≠ 0 := by positivity
  apply mul_left_cancel₀ hpos
  rw [← hn, hk]
  push_cast
  ring

end Proj

/-! ### Bits on fixed vectors -/

section Bits

variable {c n m r r0 : ℕ}

lemma emb_one' : emb r 1 = 2 ^ r := by
  unfold emb
  have : (1 : ZMod 2).val = 1 := rfl
  rw [this, Nat.cast_one, mul_one]

lemma emb_inj {β β' : ZMod 2} (h : emb r β = emb r β') : β = β' := by
  rcases zmod2_eq_zero_or_one β with rfl | rfl <;>
    rcases zmod2_eq_zero_or_one β' with rfl | rfl
  · rfl
  · exfalso; rw [emb_zero, emb_one'] at h; exact R13.two_pow_ne_zero h.symm
  · exfalso; rw [emb_zero, emb_one'] at h; exact R13.two_pow_ne_zero h
  · rfl

lemma phase_eq_emb_of_fixed (Γ : GramData c) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (u : Fin c → ℤ) (hu : L.S a *ᵥ u = u) : ∃ β : ZMod 2, phase L a u = emb r β := by
  rcases phase_fixed_cases Γ L a u hu with h | h
  · exact ⟨0, by rw [h, emb_zero]⟩
  · exact ⟨1, by rw [h, emb_one']⟩

/-- Bits of the renormalized phases determine the original bits. -/
lemma bits_of_restrict (Γ : GramData c) (ι : (Fin r0 → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2))
    (L : LiftedAction Γ.G r) (hι : Function.Injective ι) (a : Fin r0 → ZMod 2) (u : Fin c → ℤ)
    (hfix : L.S (ι a) *ᵥ u = u) (β : ZMod 2) (h : phase (restrictSub ι L hι) a u = emb r0 β) :
    phase L (ι a) u = emb r β := by
  obtain ⟨β', hβ'⟩ := phase_eq_emb_of_fixed Γ L (ι a) u hfix
  have h2 := restrictSub_phase_fixed ι L hι a u hfix β' hβ'
  rw [h] at h2
  rw [hβ', emb_inj h2.symm]

lemma phase_U_emb (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (a : Fin r → ZMod 2) (j : Fin (F.d a)) :
    phase L a (fun i => F.U a i j) = emb r (F.b a j) := by
  unfold phase emb
  exact F.b_spec a j

lemma fixed_col {d : ℕ} (S : Matrix (Fin c) (Fin c) ℤ) (U : Matrix (Fin c) (Fin d) ℤ)
    (hfix : (S - 1) * U = 0) (j : Fin d) : S *ᵥ (fun i => U i j) = fun i => U i j := by
  have := fixed_mulVec S U hfix (Pi.single j 1)
  rwa [mulVec_single_one_eq] at this

end Bits

/-! ### Local data on the two summands -/

section Local

variable {n m r : ℕ}

lemma exists_dataR (Γ : GramData (n + m)) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (hS : IsBlockDiag n m n m (L.S a)) :
    ∃ (dR : ℕ) (UR : Matrix (Fin m) (Fin dR) ℤ) (bR : Fin dR → ZMod 2),
      (subR n m n m (L.S a) - 1) * UR = 0 ∧
      (∀ x, (subR n m n m (L.S a) - 1) *ᵥ x = 0 → ∃ y, UR *ᵥ y = x) ∧
      Function.Injective UR.mulVec ∧
      ∀ j, phase L a (Fin.append 0 (fun i => UR i j)) = emb r (bR j) := by
  obtain ⟨d, U, hfix, hspan, hinj⟩ := exists_fixed_basis (subR n m n m (L.S a))
  have hb : ∀ j, ∃ β : ZMod 2, phase L a (Fin.append 0 (fun i => U i j)) = emb r β := by
    intro j
    apply phase_eq_emb_of_fixed Γ L a
    rw [mulVec_append_of_blockDiag _ hS, Matrix.mulVec_zero, fixed_col _ U hfix j]
  choose bR hbR using hb
  exact ⟨d, U, bR, hfix, hspan, hinj, hbR⟩

lemma exists_dataU (Γ : GramData (n + m)) (L : LiftedAction Γ.G r) (a : Fin r → ZMod 2)
    (hS : IsBlockDiag n m n m (L.S a)) :
    ∃ (dU : ℕ) (UU : Matrix (Fin n) (Fin dU) ℤ) (bU : Fin dU → ZMod 2),
      (subU n m n m (L.S a) - 1) * UU = 0 ∧
      (∀ x, (subU n m n m (L.S a) - 1) *ᵥ x = 0 → ∃ y, UU *ᵥ y = x) ∧
      Function.Injective UU.mulVec ∧
      ∀ j, phase L a (Fin.append (fun i => UU i j) 0) = emb r (bU j) := by
  obtain ⟨d, U, hfix, hspan, hinj⟩ := exists_fixed_basis (subU n m n m (L.S a))
  have hb : ∀ j, ∃ β : ZMod 2, phase L a (Fin.append (fun i => U i j) 0) = emb r β := by
    intro j
    apply phase_eq_emb_of_fixed Γ L a
    rw [mulVec_append_of_blockDiag _ hS, Matrix.mulVec_zero, fixed_col _ U hfix j]
  choose bU hbU using hb
  exact ⟨d, U, bU, hfix, hspan, hinj, hbU⟩

lemma subR_add_trivR {G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ} (L : LiftedAction G r)
    (hS : ∀ a, IsBlockDiag n m n m (L.S a)) (a w : Fin r → ZMod 2) (hw : w ∈ trivR n m L hS) :
    subR n m n m (L.S (a + w)) = subR n m n m (L.S a) := by
  rw [L.S_add, subR_mul _ _ (hS a), hw.1, Matrix.mul_one]

lemma subU_add_trivU {G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ} (L : LiftedAction G r)
    (hS : ∀ a, IsBlockDiag n m n m (L.S a)) (a w : Fin r → ZMod 2) (hw : w ∈ trivU n m L hS) :
    subU n m n m (L.S (a + w)) = subU n m n m (L.S a) := by
  rw [L.S_add, subU_mul _ _ (hS a), hw.1, Matrix.mul_one]

lemma phase_add_trivR (Γ : GramData (n + m)) (hG : IsBlockDiag n m n m Γ.G)
    (L : LiftedAction Γ.G r) (hS : ∀ a, IsBlockDiag n m n m (L.S a)) (a w : Fin r → ZMod 2)
    (hw : w ∈ trivR n m L hS) (y : Fin m → ℤ) :
    phase L (a + w) (Fin.append 0 y) = phase L a (Fin.append 0 y) := by
  rw [phase_cocycle Γ L a w, mulVec_append_of_blockDiag _ (hS w), Matrix.mulVec_zero, hw.1,
    Matrix.one_mulVec, phase_appendR hG L w (hS w), hw.1, Fbit_one, emb_zero]
  simp only [hw.2, zero_mul, Finset.sum_const_zero, zero_add, add_zero]

lemma phase_add_trivU (Γ : GramData (n + m)) (hG : IsBlockDiag n m n m Γ.G)
    (L : LiftedAction Γ.G r) (hS : ∀ a, IsBlockDiag n m n m (L.S a)) (a w : Fin r → ZMod 2)
    (hw : w ∈ trivU n m L hS) (x : Fin n → ℤ) :
    phase L (a + w) (Fin.append x 0) = phase L a (Fin.append x 0) := by
  rw [phase_cocycle Γ L a w, mulVec_append_of_blockDiag _ (hS w), Matrix.mulVec_zero, hw.1,
    Matrix.one_mulVec, phase_appendU hG L w (hS w), hw.1, Fbit_one, emb_zero]
  simp only [hw.2, zero_mul, Finset.sum_const_zero, zero_add, add_zero]

lemma typeZero_all (Γ : GramData c) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (a : Fin r → ZMod 2) : TypeZero F a := by
  by_cases ha : a = 0
  · subst ha; exact typeZero_zero Γ L F
  · exact hT a ha

lemma trivU_inf_trivR {G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ} (L : LiftedAction G r)
    (hS : ∀ a, IsBlockDiag n m n m (L.S a)) : trivR n m L hS ⊓ trivU n m L hS = ⊥ := by
  rw [eq_bot_iff]
  rintro a ⟨⟨hR1, hRt⟩, ⟨hU1, hUt⟩⟩
  apply L.faithful a (eq_one_of_blocks _ (hS a) hU1 hR1)
  funext k
  refine Fin.addCases (fun i => ?_) (fun i => ?_) k
  · exact hUt i
  · exact hRt i

lemma trivR_inf_trivU {G : Matrix (Fin (n + m)) (Fin (n + m)) ℤ} (L : LiftedAction G r)
    (hS : ∀ a, IsBlockDiag n m n m (L.S a)) : trivU n m L hS ⊓ trivR n m L hS = ⊥ := by
  rw [inf_comm]; exact trivU_inf_trivR L hS

end Local

/-! ### Linear algebra -/

section LinAlg

variable {r : ℕ}

lemma exists_compl_containing (K W : Submodule (ZMod 2) (Fin r → ZMod 2)) (h : W ⊓ K = ⊥) :
    ∃ C : Submodule (ZMod 2) (Fin r → ZMod 2), IsCompl C K ∧ W ≤ C := by
  obtain ⟨D, hD⟩ := Submodule.exists_isCompl (W ⊔ K)
  refine ⟨D ⊔ W, ⟨?_, ?_⟩, le_sup_right⟩
  · rw [disjoint_iff, eq_bot_iff]
    intro x ⟨hxC, hxK⟩
    obtain ⟨d, hd, w, hw, rfl⟩ := Submodule.mem_sup.1 hxC
    have hdWK : d ∈ W ⊔ K := by
      have : d = (d + w) - w := by abel
      rw [this]
      exact Submodule.sub_mem _ (Submodule.mem_sup_right hxK) (Submodule.mem_sup_left hw)
    have hd0 : d = 0 := by
      have : d ∈ D ⊓ (W ⊔ K) := ⟨hd, hdWK⟩
      rw [hD.symm.inf_eq_bot] at this
      exact this
    subst hd0
    rw [zero_add] at hxK ⊢
    have : w ∈ W ⊓ K := ⟨hw, hxK⟩
    rw [h] at this
    exact this
  · rw [codisjoint_iff, eq_top_iff]
    intro x _
    have hx : x ∈ D ⊔ (W ⊔ K) := by rw [hD.symm.sup_eq_top]; trivial
    have : D ⊔ (W ⊔ K) ≤ D ⊔ W ⊔ K := by
      rw [sup_assoc]
    exact this hx

/-- A basis map of a subspace. -/
lemma exists_basis_map (C : Submodule (ZMod 2) (Fin r → ZMod 2)) :
    ∃ ι : (Fin (Module.finrank (ZMod 2) C) → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2),
      Function.Injective ι ∧ LinearMap.range ι = C := by
  let bC : Module.Basis (Fin (Module.finrank (ZMod 2) C)) (ZMod 2) C :=
    Module.finBasisOfFinrankEq (ZMod 2) C rfl
  refine ⟨C.subtype ∘ₗ bC.equivFun.symm.toLinearMap, ?_, ?_⟩
  · intro x y hxy
    exact bC.equivFun.symm.injective (Subtype.ext hxy)
  · rw [LinearMap.range_comp, LinearEquiv.range, Submodule.map_top, Submodule.range_subtype]

lemma finrank_comap_of_le {r0 : ℕ} (ι : (Fin r0 → ZMod 2) →ₗ[ZMod 2] (Fin r → ZMod 2))
    (hι : Function.Injective ι) (W : Submodule (ZMod 2) (Fin r → ZMod 2))
    (hW : W ≤ LinearMap.range ι) :
    Module.finrank (ZMod 2) (W.comap ι) = Module.finrank (ZMod 2) W := by
  have h1 := LinearEquiv.finrank_eq (Submodule.equivMapOfInjective ι hι (W.comap ι))
  rw [h1, Submodule.map_comap_eq_of_le hW]

end LinAlg

/-! ### The two halves -/

variable {r : ℕ}

/-- **First half.** `r − dim K_U + dim K_R ≤ 10`, from the self-pairing bound on the first
block. -/
theorem half_U (hSP : SelfPairBound) (Γ : GramData (8 + 8)) (hG : IsBlockDiag 8 8 8 8 Γ.G)
    (L : LiftedAction Γ.G r) (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (hSb : ∀ a, IsBlockDiag 8 8 8 8 (L.S a)) :
    r + Module.finrank (ZMod 2) (trivR 8 8 L hSb) ≤
      10 + Module.finrank (ZMod 2) (trivU 8 8 L hSb) := by
  classical
  set K := trivU 8 8 L hSb with hK
  set W := trivR 8 8 L hSb with hW
  obtain ⟨C, hCK, hWC⟩ := exists_compl_containing K W (trivU_inf_trivR L hSb)
  have hdim := Submodule.finrank_add_eq_of_isCompl hCK
  rw [Module.finrank_fin_fun] at hdim
  obtain ⟨ιC, hιC, hrange⟩ := exists_basis_map C
  have hιCm : ∀ a, ιC a ∈ C := fun a => by
    have := LinearMap.mem_range_self ιC a
    rwa [hrange] at this
  have hCK' : ∀ a, ιC a ∈ K → ιC a = 0 := by
    intro a ha
    have : ιC a ∈ C ⊓ K := ⟨hιCm a, ha⟩
    rw [hCK.inf_eq_bot] at this
    exact this
  let L1 := restrictSub ιC L hιC
  have hS1 : ∀ a, IsBlockDiag 8 8 8 8 (L1.S a) := fun a => hSb (ιC a)
  let LU := projU Γ hG L1 hS1 (projU_faithful_of_compl ιC L hιC hSb hCK')
  let FU : FixedData LU := Classical.choice (exists_fixedData (gramU Γ hG) LU)
  set W' := W.comap ιC
  have hW'dim : Module.finrank (ZMod 2) W' = Module.finrank (ZMod 2) W :=
    finrank_comap_of_le ιC hιC W (by rw [hrange]; exact hWC)
  -- the local `U`-data of `ιC y`, read off from `FU`
  have hdataU : ∀ y j, phase L (ιC y) (Fin.append (fun i => FU.U y i j) 0) =
      emb r (FU.b y j) := by
    intro y j
    apply bits_of_restrict Γ ιC L hιC y
    · rw [mulVec_append_of_blockDiag _ (hSb (ιC y)), Matrix.mulVec_zero]
      exact congrArg (fun v => Fin.append v (0 : Fin 8 → ℤ)) (fixed_col _ _ (FU.U_fixed y) j)
    · rw [← projU_phase Γ hG L1 hS1 (projU_faithful_of_compl ιC L hιC hSb hCK')]
      exact phase_U_emb (gramU Γ hG) LU FU y j
  have hrad : IsAnomalyRadical FU W' := by
    intro w' hw' x
    have hw : ιC w' ∈ W := hw'
    set a := ιC x
    obtain ⟨dR, UR, bR, hfixR, hspanR, hinjR, hbR⟩ := exists_dataR Γ L a (hSb a)
    have hfixR' : (subR 8 8 8 8 (L.S (a + ιC w')) - 1) * UR = 0 := by
      rw [subR_add_trivR L hSb a _ hw]; exact hfixR
    have hspanR' : ∀ v, (subR 8 8 8 8 (L.S (a + ιC w')) - 1) *ᵥ v = 0 → ∃ y, UR *ᵥ y = v := by
      rw [subR_add_trivR L hSb a _ hw]; exact hspanR
    have hbR' : ∀ j, phase L (a + ιC w') (Fin.append 0 (fun i => UR i j)) = emb r (bR j) := by
      intro j; rw [phase_add_trivR Γ hG L hSb a _ hw]; exact hbR j
    have h1 := (typeZero_iff_blocks Γ hG L F a (hSb a) (FU.U x) UR (FU.b x) bR
      (FU.U_fixed x) (FU.U_spans x) (FU.U_indep x) (hdataU x) hfixR hspanR hinjR hbR).1
      (typeZero_all Γ L F hT a)
    have hxw : ιC (x + w') = a + ιC w' := map_add ιC x w'
    have h2 := (typeZero_iff_blocks Γ hG L F (a + ιC w') (hSb _) (FU.U (x + w')) UR
      (FU.b (x + w')) bR (by rw [← hxw]; exact FU.U_fixed (x + w'))
      (by rw [← hxw]; exact FU.U_spans (x + w')) (FU.U_indep (x + w'))
      (fun j => by rw [← hxw]; exact hdataU (x + w') j) hfixR' hspanR' hinjR hbR').1
      (typeZero_all Γ L F hT _)
    obtain ⟨z1, hz1⟩ := h1
    obtain ⟨z2, hz2⟩ := h2
    constructor
    · rintro ⟨k, hk⟩
      refine ⟨k - z2 + z1, ?_⟩
      have hk' : ((8 : ℕ) : ℚ) - (FU.d (x + w') : ℚ) +
          2 * shiftNorm (subU 8 8 8 8 Γ.G) (FU.U (x + w')) (FU.b (x + w')) = 8 * k := hk
      show ((8 : ℕ) : ℚ) - (FU.d x : ℚ) + 2 * shiftNorm (subU 8 8 8 8 Γ.G) (FU.U x) (FU.b x) =
        8 * ((k - z2 + z1 : ℤ) : ℚ)
      push_cast
      push_cast at hz1 hz2 hk'
      linarith
    · rintro ⟨k, hk⟩
      refine ⟨k - z1 + z2, ?_⟩
      have hk' : ((8 : ℕ) : ℚ) - (FU.d x : ℚ) +
          2 * shiftNorm (subU 8 8 8 8 Γ.G) (FU.U x) (FU.b x) = 8 * k := hk
      show ((8 : ℕ) : ℚ) - (FU.d (x + w') : ℚ) +
          2 * shiftNorm (subU 8 8 8 8 Γ.G) (FU.U (x + w')) (FU.b (x + w')) =
        8 * ((k - z1 + z2 : ℤ) : ℚ)
      push_cast
      push_cast at hz1 hz2 hk'
      linarith
  have := hSP (Module.finrank (ZMod 2) C) (gramU Γ hG) LU FU W' hrad
  omega

/-- **Second half.** `r − dim K_R + dim K_U ≤ 10`, from the self-pairing bound on the second
block. -/
theorem half_R (hSP : SelfPairBound) (Γ : GramData (8 + 8)) (hG : IsBlockDiag 8 8 8 8 Γ.G)
    (L : LiftedAction Γ.G r) (F : FixedData L) (hT : ∀ a, a ≠ 0 → TypeZero F a)
    (hSb : ∀ a, IsBlockDiag 8 8 8 8 (L.S a)) :
    r + Module.finrank (ZMod 2) (trivU 8 8 L hSb) ≤
      10 + Module.finrank (ZMod 2) (trivR 8 8 L hSb) := by
  classical
  set K := trivR 8 8 L hSb with hK
  set W := trivU 8 8 L hSb with hW
  obtain ⟨C, hCK, hWC⟩ := exists_compl_containing K W (trivR_inf_trivU L hSb)
  have hdim := Submodule.finrank_add_eq_of_isCompl hCK
  rw [Module.finrank_fin_fun] at hdim
  obtain ⟨ιC, hιC, hrange⟩ := exists_basis_map C
  have hιCm : ∀ a, ιC a ∈ C := fun a => by
    have := LinearMap.mem_range_self ιC a
    rwa [hrange] at this
  have hCK' : ∀ a, ιC a ∈ K → ιC a = 0 := by
    intro a ha
    have : ιC a ∈ C ⊓ K := ⟨hιCm a, ha⟩
    rw [hCK.inf_eq_bot] at this
    exact this
  let L1 := restrictSub ιC L hιC
  have hS1 : ∀ a, IsBlockDiag 8 8 8 8 (L1.S a) := fun a => hSb (ιC a)
  let LR := projR Γ hG L1 hS1 (projR_faithful_of_compl ιC L hιC hSb hCK')
  let FR : FixedData LR := Classical.choice (exists_fixedData (gramR Γ hG) LR)
  set W' := W.comap ιC
  have hW'dim : Module.finrank (ZMod 2) W' = Module.finrank (ZMod 2) W :=
    finrank_comap_of_le ιC hιC W (by rw [hrange]; exact hWC)
  have hdataR : ∀ y j, phase L (ιC y) (Fin.append 0 (fun i => FR.U y i j)) =
      emb r (FR.b y j) := by
    intro y j
    apply bits_of_restrict Γ ιC L hιC y
    · rw [mulVec_append_of_blockDiag _ (hSb (ιC y)), Matrix.mulVec_zero]
      exact congrArg (fun v => Fin.append (0 : Fin 8 → ℤ) v) (fixed_col _ _ (FR.U_fixed y) j)
    · rw [← projR_phase Γ hG L1 hS1 (projR_faithful_of_compl ιC L hιC hSb hCK')]
      exact phase_U_emb (gramR Γ hG) LR FR y j
  have hrad : IsAnomalyRadical FR W' := by
    intro w' hw' x
    have hw : ιC w' ∈ W := hw'
    set a := ιC x
    obtain ⟨dU, UU, bU, hfixU, hspanU, hinjU, hbU⟩ := exists_dataU Γ L a (hSb a)
    have hfixU' : (subU 8 8 8 8 (L.S (a + ιC w')) - 1) * UU = 0 := by
      rw [subU_add_trivU L hSb a _ hw]; exact hfixU
    have hspanU' : ∀ v, (subU 8 8 8 8 (L.S (a + ιC w')) - 1) *ᵥ v = 0 → ∃ y, UU *ᵥ y = v := by
      rw [subU_add_trivU L hSb a _ hw]; exact hspanU
    have hbU' : ∀ j, phase L (a + ιC w') (Fin.append (fun i => UU i j) 0) = emb r (bU j) := by
      intro j; rw [phase_add_trivU Γ hG L hSb a _ hw]; exact hbU j
    have h1 := (typeZero_iff_blocks Γ hG L F a (hSb a) UU (FR.U x) bU (FR.b x)
      hfixU hspanU hinjU hbU (FR.U_fixed x) (FR.U_spans x) (FR.U_indep x) (hdataR x)).1
      (typeZero_all Γ L F hT a)
    have hxw : ιC (x + w') = a + ιC w' := map_add ιC x w'
    have h2 := (typeZero_iff_blocks Γ hG L F (a + ιC w') (hSb _) UU (FR.U (x + w')) bU
      (FR.b (x + w')) hfixU' hspanU' hinjU hbU'
      (by rw [← hxw]; exact FR.U_fixed (x + w'))
      (by rw [← hxw]; exact FR.U_spans (x + w')) (FR.U_indep (x + w'))
      (fun j => by rw [← hxw]; exact hdataR (x + w') j)).1
      (typeZero_all Γ L F hT _)
    obtain ⟨z1, hz1⟩ := h1
    obtain ⟨z2, hz2⟩ := h2
    constructor
    · rintro ⟨k, hk⟩
      refine ⟨k - z2 + z1, ?_⟩
      have hk' : ((8 : ℕ) : ℚ) - (FR.d (x + w') : ℚ) +
          2 * shiftNorm (subR 8 8 8 8 Γ.G) (FR.U (x + w')) (FR.b (x + w')) = 8 * k := hk
      show ((8 : ℕ) : ℚ) - (FR.d x : ℚ) + 2 * shiftNorm (subR 8 8 8 8 Γ.G) (FR.U x) (FR.b x) =
        8 * ((k - z2 + z1 : ℤ) : ℚ)
      push_cast
      push_cast at hz1 hz2 hk'
      linarith
    · rintro ⟨k, hk⟩
      refine ⟨k - z1 + z2, ?_⟩
      have hk' : ((8 : ℕ) : ℚ) - (FR.d x : ℚ) +
          2 * shiftNorm (subR 8 8 8 8 Γ.G) (FR.U x) (FR.b x) = 8 * k := hk
      show ((8 : ℕ) : ℚ) - (FR.d (x + w') : ℚ) +
          2 * shiftNorm (subR 8 8 8 8 Γ.G) (FR.U (x + w')) (FR.b (x + w')) =
        8 * ((k - z1 + z2 : ℤ) : ℚ)
      push_cast
      push_cast at hz1 hz2 hk'
      linarith
  have := hSP (Module.finrank (ZMod 2) C) (gramR Γ hG) LR FR W' hrad
  omega

/-- **Block-preserving actions on `E8 ⊥ E8`**: the self-pairing bound implies `r ≤ 10`. -/
theorem rank_le_ten_of_selfPair (hSP : SelfPairBound) (Γ : GramData (8 + 8))
    (hG : IsBlockDiag 8 8 8 8 Γ.G) (L : LiftedAction Γ.G r) (F : FixedData L)
    (hT : ∀ a, a ≠ 0 → TypeZero F a) (hSb : ∀ a, IsBlockDiag 8 8 8 8 (L.S a)) : r ≤ 10 := by
  have h1 := half_U hSP Γ hG L F hT hSb
  have h2 := half_R hSP Γ hG L F hT hSb
  omega

/-- **`BlockPresL 2` follows from the self-pairing bound.** -/
theorem blockPresL_two_of_selfPair (hSP : SelfPairBound) : R15.BlockPresL 2 := by
  intro r Γ hG L F hT hS
  have hG' : IsBlockDiag (8 * 1) 8 (8 * 1) 8 Γ.G := isBlockDiag_of_blockGram8 (t := 1) Γ.G hG
  have hSb : ∀ a, IsBlockDiag (8 * 1) 8 (8 * 1) 8 (L.S a) :=
    fun a => isBlockDiag_of_blockGram8 (t := 1) (L.S a) (hS a)
  exact rank_le_ten_of_selfPair hSP Γ hG' L F hT hSb

/-- **`BlockPresL 2` reduces to one configuration on `E8`**: it holds unless some lifted action
of rank `8` on a rank-8 Gram matrix has an anomaly radical of dimension `3`. -/
theorem blockPresL_two_of_no_exceptional
    (h83 : ∀ (Γ : GramData 8) (L : LiftedAction Γ.G 8) (F : FixedData L)
      (W : Submodule (ZMod 2) (Fin 8 → ZMod 2)), IsAnomalyRadical F W →
        Module.finrank (ZMod 2) W ≠ 3) : R15.BlockPresL 2 :=
  blockPresL_two_of_selfPair (selfPairBound_of_no_exceptional h83)

/-- **Statement L on `E8 ⊥ E8` reduces to the self-pairing bound.** -/
theorem LHoldsOnBlocks8_two_of_selfPair (hSP : SelfPairBound) : R9.LHoldsOnBlocks8 2 := by
  apply R19.LHoldsOnBlocks8_of_blockPres 2
  intro f hf
  interval_cases f
  · intro r Γ _ L _ _ _
    have := rank_zero_of_dim_zero L
    omega
  · intro r Γ hG L F hT _
    have := R13.rank_le_five_of_gramData8 Γ L F hT
    omega
  · exact blockPresL_two_of_selfPair hSP

/-- **Statement L on `E8 ⊥ E8` reduces to one configuration on `E8`.** -/
theorem LHoldsOnBlocks8_two_of_no_exceptional
    (h83 : ∀ (Γ : GramData 8) (L : LiftedAction Γ.G 8) (F : FixedData L)
      (W : Submodule (ZMod 2) (Fin 8 → ZMod 2)), IsAnomalyRadical F W →
        Module.finrank (ZMod 2) W ≠ 3) : R9.LHoldsOnBlocks8 2 :=
  LHoldsOnBlocks8_two_of_selfPair (selfPairBound_of_no_exceptional h83)

end R20
end B905.LatticeL
```
