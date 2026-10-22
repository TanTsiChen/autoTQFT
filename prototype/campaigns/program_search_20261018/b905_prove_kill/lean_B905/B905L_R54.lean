import B905L_R20_Twisted

/-!
# Round 54: whole-group twisted trace averages at weights one and two

Route 1 of Round 54 (see `B905L_R54_REPORT.md`).

* `IsCharFn f`: every twisted average `∑_a χ_l(a) f(a)` is `2^r` times a natural number, i.e.
  `f` is the character of a genuine representation of `F₂^r`.  Equivalent form
  `isCharFn_iff`: `f = ∑_l m_l χ_l` with `m_l ∈ ℕ`.  Closed under sums, products and the
  symmetric square `a ↦ (f(a)² + f(0))/2`.
* `trc2 L R2 R4`: the trace of the lifted group on the weight-two space
  `Sym²(ℂ^c) ⊕ ℂ^c ⊕ (ℂ^c ⊗ ⨁_{x∈R2} ℂe^x) ⊕ ⨁_{x∈R4} ℂe^x`.
  `isCharFn_trc2`: all its twisted averages are nonnegative multiples of `2^r`
  (`sum_chi_trc2_nonneg`, `two_pow_dvd_sum_chi_trc2`); `trc2_zero` gives its dimension.
* `rank_bound_of_charFn`: the averaging inequality `2^r m ≤ f(0) + m` when `f ≤ −m` off `0`.
* `TraceLP`: the untwisted LP of Route 1 (weights one and two).  `traceLP_of_action`: every lifted
  action gives a feasible point.  `traceLP_E8_tight` / `not_traceLP_E8_six`: on `E8` the LP is
  exactly tight at `r = 5`.  **`traceLP_E8E8_twelve`**: with the true per-element trace values of
  type-zero involutions of `V_{E8 ⊥ E8}`, the LP is feasible at `r = 12 > 10 = 5c/8`; so no
  inequality derived from (a) + (b) + (c) alone can prove Statement L at `c = 16`.
-/

open Matrix

namespace B905.LatticeL
namespace R54

open K11 R13 R20

variable {r : ℕ}

/-! ### Characters of `F₂^r`: orthogonality -/

lemma chi_comm (l a : Fin r → ZMod 2) : chi l a = chi a l := by
  unfold chi; rw [dotProduct_comm]

lemma chi_add_left (l l' a : Fin r → ZMod 2) : chi (l + l') a = chi l a * chi l' a := by
  rw [chi_comm, chi_add, chi_comm a l, chi_comm a l']

lemma chi_zero_left (a : Fin r → ZMod 2) : chi 0 a = 1 := by
  rw [chi_comm, chi_zero]

lemma chi_single (i : Fin r) (a : Fin r → ZMod 2) (ha : a i ≠ 0) :
    chi (Pi.single i 1) a = -1 := by
  unfold chi
  rw [single_dotProduct, one_mul, if_neg ha]

/-- Character sums over the whole group. -/
lemma sum_chi_left (a : Fin r → ZMod 2) :
    ∑ l, chi l a = if a = 0 then (2 ^ r : ℤ) else 0 := by
  split_ifs with ha
  · subst ha
    simp only [chi_zero, Finset.sum_const, Finset.card_univ, Fintype.card_fun,
      ZMod.card, Fintype.card_fin, nsmul_eq_mul, mul_one]
    push_cast; ring
  · obtain ⟨i, hi⟩ : ∃ i, a i ≠ 0 := by
      by_contra h; push_neg at h; exact ha (funext h)
    have e := Equiv.sum_comp (Equiv.addRight (Pi.single i (1 : ZMod 2))) (fun l => chi l a)
    simp only [Equiv.coe_addRight, chi_add_left, chi_single i a hi] at e
    rw [← Finset.sum_mul] at e
    linarith

lemma sum_chi_right (l : Fin r → ZMod 2) :
    ∑ a, chi l a = if l = 0 then (2 ^ r : ℤ) else 0 := by
  simp only [chi_comm l]; exact sum_chi_left l

/-! ### Characters of genuine representations -/

/-- `f` is the character of a genuine representation of `F₂^r`: every twisted average is `2^r`
times a natural number (the multiplicity of the character). -/
def IsCharFn (f : (Fin r → ZMod 2) → ℤ) : Prop :=
  ∀ l, ∃ n : ℕ, ∑ a, chi l a * f a = 2 ^ r * (n : ℤ)

/-- Fourier sums of a finite character expansion. -/
lemma sum_chi_mul_expansion (m : (Fin r → ZMod 2) → ℤ) (l' : Fin r → ZMod 2) :
    ∑ a, chi l' a * (∑ l, chi l a * m l) = 2 ^ r * m l' := by
  have : ∀ a, chi l' a * (∑ l, chi l a * m l) = ∑ l, chi (l + l') a * m l := by
    intro a
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl (fun l _ => ?_)
    rw [chi_add_left]; ring
  simp only [this]
  rw [Finset.sum_comm]
  have h2 : ∀ l, ∑ a, chi (l + l') a * m l = (if l = l' then 2 ^ r else 0) * m l := by
    intro l
    rw [← Finset.sum_mul, sum_chi_right]
    congr 1
    have : l + l' = 0 ↔ l = l' := by
      constructor
      · intro h
        have := congrArg (· + l') h
        simpa [add_assoc, vadd_self_zero] using this
      · intro h; rw [h, vadd_self_zero]
    simp only [this]
  simp only [h2, ite_mul, zero_mul, Finset.sum_ite_eq', Finset.mem_univ, if_true]

lemma isCharFn_of_expansion (f : (Fin r → ZMod 2) → ℤ) (m : (Fin r → ZMod 2) → ℕ)
    (hf : ∀ a, f a = ∑ l, chi l a * (m l : ℤ)) : IsCharFn f := by
  intro l'
  refine ⟨m l', ?_⟩
  simp only [hf]
  exact sum_chi_mul_expansion (fun l => (m l : ℤ)) l'

/-- Fourier inversion. -/
lemma expansion_of_isCharFn (f : (Fin r → ZMod 2) → ℤ) (hf : IsCharFn f) :
    ∃ m : (Fin r → ZMod 2) → ℕ, ∀ a, f a = ∑ l, chi l a * (m l : ℤ) := by
  choose m hm using hf
  refine ⟨m, fun a => ?_⟩
  have key : (2 ^ r : ℤ) * f a = (2 ^ r : ℤ) * ∑ l, chi l a * (m l : ℤ) := by
    rw [Finset.mul_sum]
    have : ∀ l, (2 ^ r : ℤ) * (chi l a * (m l : ℤ)) = chi l a * ∑ b, chi l b * f b := by
      intro l; rw [hm l]; ring
    simp only [this]
    simp only [Finset.mul_sum]
    rw [Finset.sum_comm]
    have h2 : ∀ b, ∑ l, chi l a * (chi l b * f b) = (if a + b = 0 then 2 ^ r else 0) * f b := by
      intro b
      rw [← sum_chi_left, Finset.sum_mul]
      refine Finset.sum_congr rfl (fun l _ => ?_)
      rw [chi_add]; ring
    simp only [h2]
    have h3 : ∀ b : Fin r → ZMod 2, (a + b = 0 ↔ a = b) := by
      intro b
      constructor
      · intro h
        have := congrArg (· + b) h
        simpa [add_assoc, vadd_self_zero] using this
      · intro h; rw [h, vadd_self_zero]
    simp only [h3, ite_mul, zero_mul, Finset.sum_ite_eq, Finset.mem_univ, if_true]
  exact mul_left_cancel₀ (by positivity) key

theorem isCharFn_iff (f : (Fin r → ZMod 2) → ℤ) :
    IsCharFn f ↔ ∃ m : (Fin r → ZMod 2) → ℕ, ∀ a, f a = ∑ l, chi l a * (m l : ℤ) :=
  ⟨expansion_of_isCharFn f, fun ⟨m, hm⟩ => isCharFn_of_expansion f m hm⟩

lemma IsCharFn.add {f g : (Fin r → ZMod 2) → ℤ} (hf : IsCharFn f) (hg : IsCharFn g) :
    IsCharFn (fun a => f a + g a) := by
  intro l
  obtain ⟨n, hn⟩ := hf l
  obtain ⟨n', hn'⟩ := hg l
  refine ⟨n + n', ?_⟩
  simp only [mul_add, Finset.sum_add_distrib, hn, hn']
  push_cast; ring

lemma mul_expansion (m m' : (Fin r → ZMod 2) → ℤ) (a : Fin r → ZMod 2) :
    (∑ l, chi l a * m l) * (∑ l, chi l a * m' l) = ∑ L, chi L a * ∑ l, m l * m' (L + l) := by
  rw [Finset.sum_mul_sum]
  simp only [Finset.mul_sum]
  rw [Finset.sum_comm (s := Finset.univ) (t := Finset.univ)
    (f := fun L l => chi L a * (m l * m' (L + l)))]
  refine Finset.sum_congr rfl (fun l _ => ?_)
  rw [← Equiv.sum_comp (Equiv.addRight l) (fun L => chi L a * (m l * m' (L + l)))]
  refine Finset.sum_congr rfl (fun l' _ => ?_)
  simp only [Equiv.coe_addRight, add_assoc, vadd_self_zero, add_zero, chi_add_left]
  ring

lemma IsCharFn.mul {f g : (Fin r → ZMod 2) → ℤ} (hf : IsCharFn f) (hg : IsCharFn g) :
    IsCharFn (fun a => f a * g a) := by
  obtain ⟨m, hm⟩ := expansion_of_isCharFn f hf
  obtain ⟨m', hm'⟩ := expansion_of_isCharFn g hg
  refine isCharFn_of_expansion _ (fun L => ∑ l, m l * m' (L + l)) (fun a => ?_)
  rw [hm a, hm' a, mul_expansion]
  push_cast
  rfl

/-- Pair terms of a fixed-point-free translation: the sum is even. -/
lemma even_sum_translate (m : (Fin r → ZMod 2) → ℕ) (L : Fin r → ZMod 2) (hL : L ≠ 0) :
    Even (∑ l, m l * m (L + l)) := by
  rw [← ZMod.natCast_eq_zero_iff_even]
  push_cast
  refine Finset.sum_involution (fun l _ => L + l) (fun l _ => ?_) (fun l _ _ => ?_)
    (fun l _ => Finset.mem_univ _) (fun l _ => ?_)
  · rw [← add_assoc, vadd_self_zero, zero_add, mul_comm, ← two_mul]
    rw [show (2 : ZMod 2) = 0 from rfl, zero_mul]
  · intro h
    apply hL
    have := congrArg (· + l) h
    simpa [add_assoc, vadd_self_zero] using this
  · show L + (L + l) = l
    rw [← add_assoc, vadd_self_zero, zero_add]

lemma even_sum_sq_add (m : (Fin r → ZMod 2) → ℕ) :
    Even (∑ l, m l * m l + ∑ l, m l) := by
  rw [← Finset.sum_add_distrib]
  apply Finset.even_sum
  intro l _
  have : m l * m l + m l = m l * (m l + 1) := by ring
  rw [this]
  exact Nat.even_mul_succ_self _

/-- The symmetric square of a representation of the elementary abelian group `F₂^r`. -/
def sym2Fn (f : (Fin r → ZMod 2) → ℤ) (a : Fin r → ZMod 2) : ℤ := (f a ^ 2 + f 0) / 2

lemma IsCharFn.sym2 {f : (Fin r → ZMod 2) → ℤ} (hf : IsCharFn f) : IsCharFn (sym2Fn f) := by
  obtain ⟨m, hm⟩ := expansion_of_isCharFn f hf
  -- the doubled multiplicities
  let P : (Fin r → ZMod 2) → ℕ := fun L =>
    ∑ l, m l * m (L + l) + if L = 0 then ∑ l, m l else 0
  have hP : ∀ L, Even (P L) := by
    intro L
    by_cases hL : L = 0
    · subst hL
      simp only [P, if_true, zero_add]
      exact even_sum_sq_add m
    · simp only [P, if_neg hL, add_zero]
      exact even_sum_translate m L hL
  refine isCharFn_of_expansion _ (fun L => P L / 2) (fun a => ?_)
  have hsq : f a ^ 2 + f 0 = ∑ L, chi L a * (P L : ℤ) := by
    have e1 : f a ^ 2 = ∑ L, chi L a * ((∑ l, m l * m (L + l) : ℕ) : ℤ) := by
      rw [sq, hm a, mul_expansion]
      push_cast
      rfl
    have e2 : f 0 = ∑ L, chi L a * ((if L = 0 then ∑ l, m l else 0 : ℕ) : ℤ) := by
      rw [hm 0]
      simp only [chi_zero, one_mul]
      push_cast
      simp only [mul_ite, mul_zero, Finset.sum_ite_eq', Finset.mem_univ, if_true]
      rw [chi_zero_left, one_mul]
    rw [e1, e2, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl (fun L _ => ?_)
    simp only [P]
    push_cast
    ring
  unfold sym2Fn
  rw [hsq]
  have : ∑ L, chi L a * (P L : ℤ) = 2 * ∑ L, chi L a * ((P L / 2 : ℕ) : ℤ) := by
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl (fun L _ => ?_)
    obtain ⟨k, hk⟩ := hP L
    rw [hk, show k + k = 2 * k by ring, Nat.mul_div_cancel_left k (by norm_num)]
    push_cast; ring
  rw [this, Int.mul_ediv_cancel_left _ (by norm_num)]

lemma isCharFn_const (n : ℕ) : IsCharFn (fun _ : Fin r → ZMod 2 => (n : ℤ)) :=
  isCharFn_of_expansion _ (fun l => if l = 0 then n else 0) (fun a => by
    push_cast
    simp only [mul_ite, mul_zero, Finset.sum_ite_eq', Finset.mem_univ, if_true]
    rw [chi_zero_left, one_mul])

lemma IsCharFn.sum_nonneg {f : (Fin r → ZMod 2) → ℤ} (hf : IsCharFn f)
    (l : Fin r → ZMod 2) : 0 ≤ ∑ a, chi l a * f a := by
  obtain ⟨n, hn⟩ := hf l; rw [hn]; positivity

lemma IsCharFn.two_pow_dvd {f : (Fin r → ZMod 2) → ℤ} (hf : IsCharFn f)
    (l : Fin r → ZMod 2) : (2 ^ r : ℤ) ∣ ∑ a, chi l a * f a := by
  obtain ⟨n, hn⟩ := hf l; rw [hn]; exact Dvd.intro _ rfl

/-- **The averaging inequality.** If `f` is a character and `f(a) ≤ −m` for every `a ≠ 0`, then
`2^r m ≤ f(0) + m` (the invariant subspace has nonnegative dimension). -/
theorem rank_bound_of_charFn {f : (Fin r → ZMod 2) → ℤ} (hf : IsCharFn f) (m : ℤ)
    (hm : ∀ a, a ≠ 0 → f a ≤ -m) : 2 ^ r * m ≤ f 0 + m := by
  have h0 := hf.sum_nonneg 0
  simp only [chi_zero_left, one_mul] at h0
  rw [← Finset.add_sum_erase _ _ (Finset.mem_univ 0)] at h0
  have h1 : ∑ a ∈ Finset.univ.erase 0, f a ≤ ∑ a ∈ Finset.univ.erase (0 : Fin r → ZMod 2), -m :=
    Finset.sum_le_sum (fun a ha => hm a (Finset.ne_of_mem_erase ha))
  rw [Finset.sum_const, Finset.card_erase_of_mem (Finset.mem_univ _), Finset.card_univ,
    Fintype.card_fun, ZMod.card, Fintype.card_fin, nsmul_eq_mul] at h1
  have h2 : (1 : ℕ) ≤ 2 ^ r := Nat.one_le_two_pow
  push_cast [h2] at h1
  linarith


/-! ### Weight two: the trace of the lifted group -/

section Lattice

variable {c : ℕ}

/-- The lattice part `∑_{x ∈ R, S_a x = x} ±1` of a trace (sign = phase of `a` on `e^x`). -/
def rootPart {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (R : Finset (Fin c → ℤ))
    (a : Fin r → ZMod 2) : ℤ :=
  ∑ x ∈ R, if L.S a *ᵥ x = x then sgnZ (phase L a x) else 0

lemma trc_eq_trace_add_rootPart {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)
    (R : Finset (Fin c → ℤ)) (a : Fin r → ZMod 2) :
    trc L R a = (L.S a).trace + rootPart L R a := rfl

lemma rootPart_zero {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)
    (R : Finset (Fin c → ℤ)) : rootPart L R 0 = R.card := by
  have h := trc_zero L R
  rw [trc_eq_trace_add_rootPart, L.S_zero, Matrix.trace_one, Fintype.card_fin] at h
  linarith

lemma trace_S_zero {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) :
    (L.S 0).trace = c := by
  rw [L.S_zero, Matrix.trace_one, Fintype.card_fin]

/-- The Cartan trace `a ↦ tr S_a` is a character. -/
lemma isCharFn_trace {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) :
    IsCharFn (fun a => (L.S a).trace) := fun l => sum_chi_trace L l

/-- The lattice part over an `S`-stable finite set is a character. -/
lemma isCharFn_rootPart (Γ : GramData c) (L : LiftedAction Γ.G r) (R : Finset (Fin c → ℤ))
    (hR : ∀ a x, x ∈ R → L.S a *ᵥ x ∈ R) : IsCharFn (rootPart L R) := by
  intro l
  have e : ∑ a, chi l a * rootPart L R a = ∑ x ∈ R, stabSum L l x := by
    unfold rootPart stabSum
    simp only [Finset.mul_sum]
    rw [Finset.sum_comm]
    refine Finset.sum_congr rfl (fun x _ => Finset.sum_congr rfl (fun a _ => ?_))
    split_ifs <;> simp
  obtain ⟨T, hT, hsum⟩ := sum_stabSum_eq Γ L l R
  have hTs : ∀ a x, x ∈ T → L.S a *ᵥ x ∈ T := by
    intro a x hx
    rw [hT] at hx ⊢
    exact ⟨hR a x hx.1, (trivStab_mulVec Γ L l a x).2 hx.2⟩
  obtain ⟨m, hm⟩ := two_pow_dvd_sum_stabCard L T hTs
  refine ⟨m, ?_⟩
  rw [e, hsum, ← Nat.cast_sum, hm]
  push_cast
  ring

/-- The weight-one trace over an `S`-stable set is a character. -/
lemma isCharFn_trc (Γ : GramData c) (L : LiftedAction Γ.G r) (R : Finset (Fin c → ℤ))
    (hR : ∀ a x, x ∈ R → L.S a *ᵥ x ∈ R) : IsCharFn (trc L R) :=
  (isCharFn_trace L).add (isCharFn_rootPart Γ L R hR)

/-- **The weight-two trace** of the lifted group on
`Sym²(ℂ^c) ⊕ ℂ^c ⊕ (ℂ^c ⊗ ⨁_{x ∈ R2} ℂ e^x) ⊕ ⨁_{x ∈ R4} ℂ e^x`
(`h(-1)h'(-1)`, `h(-2)`, `h(-1) e^x` for `x` of norm 2, `e^x` for `x` of norm 4). -/
def trc2 {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r) (R2 R4 : Finset (Fin c → ℤ))
    (a : Fin r → ZMod 2) : ℤ :=
  sym2Fn (fun b => (L.S b).trace) a + (L.S a).trace + (L.S a).trace * rootPart L R2 a +
    rootPart L R4 a

/-- The dimension of the weight-two space: `c(c+3)/2 + c |R2| + |R4|`. -/
theorem trc2_zero {G : Matrix (Fin c) (Fin c) ℤ} (L : LiftedAction G r)
    (R2 R4 : Finset (Fin c → ℤ)) :
    trc2 L R2 R4 0 = ((c : ℤ) ^ 2 + c) / 2 + c + c * R2.card + R4.card := by
  unfold trc2 sym2Fn
  beta_reduce
  rw [trace_S_zero, rootPart_zero, rootPart_zero]

/-- **Weight two: every twisted average is a character multiplicity.** -/
theorem isCharFn_trc2 (Γ : GramData c) (L : LiftedAction Γ.G r) (R2 R4 : Finset (Fin c → ℤ))
    (hR2 : ∀ a x, x ∈ R2 → L.S a *ᵥ x ∈ R2) (hR4 : ∀ a x, x ∈ R4 → L.S a *ᵥ x ∈ R4) :
    IsCharFn (trc2 L R2 R4) :=
  ((((isCharFn_trace L).sym2).add (isCharFn_trace L)).add
    ((isCharFn_trace L).mul (isCharFn_rootPart Γ L R2 hR2))).add (isCharFn_rootPart Γ L R4 hR4)

/-- Weight-two twisted averages are nonnegative. -/
theorem sum_chi_trc2_nonneg (Γ : GramData c) (L : LiftedAction Γ.G r)
    (R2 R4 : Finset (Fin c → ℤ))
    (hR2 : ∀ a x, x ∈ R2 → L.S a *ᵥ x ∈ R2) (hR4 : ∀ a x, x ∈ R4 → L.S a *ᵥ x ∈ R4)
    (l : Fin r → ZMod 2) : 0 ≤ ∑ a, chi l a * trc2 L R2 R4 a :=
  (isCharFn_trc2 Γ L R2 R4 hR2 hR4).sum_nonneg l

/-- Weight-two twisted averages are divisible by `2^r`. -/
theorem two_pow_dvd_sum_chi_trc2 (Γ : GramData c) (L : LiftedAction Γ.G r)
    (R2 R4 : Finset (Fin c → ℤ))
    (hR2 : ∀ a x, x ∈ R2 → L.S a *ᵥ x ∈ R2) (hR4 : ∀ a x, x ∈ R4 → L.S a *ᵥ x ∈ R4)
    (l : Fin r → ZMod 2) : (2 ^ r : ℤ) ∣ ∑ a, chi l a * trc2 L R2 R4 a :=
  (isCharFn_trc2 Γ L R2 R4 hR2 hR4).two_pow_dvd l

end Lattice

/-! ### The untwisted trace LP of Route 1 -/

/-- **The untwisted LP at weights one and two.** Two functions on `F₂^r`, both characters of
genuine representations (all twisted averages are nonnegative multiples of `2^r`: (b)), with
prescribed dimensions at `0` ((c)), whose values at every `a ≠ 0` satisfy a per-element
constraint `Allowed` (the type-zero information (a)). -/
def TraceLP (r : ℕ) (D1 D2 : ℤ) (Allowed : ℤ → ℤ → Prop) : Prop :=
  ∃ t1 t2 : (Fin r → ZMod 2) → ℤ, IsCharFn t1 ∧ IsCharFn t2 ∧ t1 0 = D1 ∧ t2 0 = D2 ∧
    ∀ a, a ≠ 0 → Allowed (t1 a) (t2 a)

/-- Every lifted action gives a feasible point of the LP whose per-element constraint is its own
set of trace pairs. -/
theorem traceLP_of_action {c : ℕ} (Γ : GramData c) (L : LiftedAction Γ.G r)
    (R2 R4 : Finset (Fin c → ℤ))
    (hR2 : ∀ a x, x ∈ R2 → L.S a *ᵥ x ∈ R2) (hR4 : ∀ a x, x ∈ R4 → L.S a *ᵥ x ∈ R4) :
    TraceLP r (c + R2.card) (((c : ℤ) ^ 2 + c) / 2 + c + c * R2.card + R4.card)
      (fun u v => ∃ a, a ≠ 0 ∧ trc L R2 a = u ∧ trc2 L R2 R4 a = v) :=
  ⟨trc L R2, trc2 L R2 R4, isCharFn_trc Γ L R2 hR2, isCharFn_trc2 Γ L R2 R4 hR2 hR4,
    trc_zero L R2, trc2_zero L R2 R4, fun a ha => ⟨a, ha, rfl, rfl⟩⟩

/-- Weight-one bound from the LP: if every nonzero element has weight-one value `≤ −m`
(`m > 0`), then `2^r m ≤ D1 + m`. -/
theorem traceLP_rank_bound {D1 D2 : ℤ} {Allowed : ℤ → ℤ → Prop} (m : ℤ)
    (hA : ∀ u v, Allowed u v → u ≤ -m) (h : TraceLP r D1 D2 Allowed) : 2 ^ r * m ≤ D1 + m := by
  obtain ⟨t1, t2, h1, _, h10, _, hall⟩ := h
  have := rank_bound_of_charFn h1 m (fun a ha => hA _ _ (hall a ha))
  rwa [h10] at this

/-! #### Explicit feasible points -/

/-- Support of `a` contained in `J`. -/
def SuppIn (J : Finset (Fin r)) (a : Fin r → ZMod 2) : Prop := ∀ i, i ∉ J → a i = 0

instance (J : Finset (Fin r)) (a : Fin r → ZMod 2) : Decidable (SuppIn J a) := by
  unfold SuppIn; infer_instance

lemma card_suppIn (J : Finset (Fin r)) :
    (Finset.univ.filter (SuppIn J)).card = 2 ^ J.card := by
  classical
  let e : {a : Fin r → ZMod 2 // SuppIn J a} ≃ (J → ZMod 2) :=
    { toFun := fun a j => a.1 j
      invFun := fun g => ⟨fun i => if h : i ∈ J then g ⟨i, h⟩ else 0,
        fun i hi => by simp [hi]⟩
      left_inv := fun a => by
        apply Subtype.ext
        funext i
        by_cases hi : i ∈ J
        · simp [hi]
        · simp [hi, a.2 i hi]
      right_inv := fun g => by
        funext j
        simp [j.2] }
  have h1 := Fintype.card_congr e
  rw [Fintype.card_subtype, Fintype.card_fun, ZMod.card, Fintype.card_coe] at h1
  exact h1

lemma chi_eq_one_of_suppIn (J : Finset (Fin r)) (l a : Fin r → ZMod 2)
    (hl : ∀ i ∈ J, l i = 0) (ha : SuppIn J a) : chi l a = 1 := by
  unfold chi
  rw [if_pos]
  apply Finset.sum_eq_zero
  intro i _
  by_cases hi : i ∈ J
  · rw [hl i hi, zero_mul]
  · rw [ha i hi, mul_zero]

/-- Character sums over a coordinate subgroup. -/
lemma sum_chi_suppIn (J : Finset (Fin r)) (l : Fin r → ZMod 2) :
    ∑ a, chi l a * (if SuppIn J a then (1 : ℤ) else 0) =
      if ∀ i ∈ J, l i = 0 then (2 ^ J.card : ℤ) else 0 := by
  split_ifs with hl
  · have : ∀ a, chi l a * (if SuppIn J a then (1 : ℤ) else 0) =
        if SuppIn J a then 1 else 0 := by
      intro a
      split_ifs with ha
      · rw [chi_eq_one_of_suppIn J l a hl ha, mul_one]
      · rw [mul_zero]
    simp only [this]
    rw [Finset.sum_boole, card_suppIn]
    push_cast; rfl
  · push_neg at hl
    obtain ⟨i, hiJ, hi⟩ := hl
    have hsupp : ∀ a, SuppIn J (a + Pi.single i 1) ↔ SuppIn J a := by
      intro a
      unfold SuppIn
      refine forall_congr' (fun k => imp_congr_right (fun hk => ?_))
      have hki : k ≠ i := fun h => hk (h ▸ hiJ)
      simp [hki]
    have e := Equiv.sum_comp (Equiv.addRight (Pi.single i (1 : ZMod 2)))
      (fun a => chi l a * (if SuppIn J a then (1 : ℤ) else 0))
    simp only [Equiv.coe_addRight, chi_add, hsupp] at e
    rw [chi_comm l (Pi.single i 1), chi_single i l hi] at e
    have : ∑ a, chi l a * (if SuppIn J a then (1 : ℤ) else 0) =
        -∑ a, chi l a * (if SuppIn J a then (1 : ℤ) else 0) := by
      conv_lhs => rw [← e]
      rw [← Finset.sum_neg_distrib]
      refine Finset.sum_congr rfl (fun a _ => by ring)
    linarith

lemma sum_chi_delta (l : Fin r → ZMod 2) (γ : ℤ) :
    ∑ a, chi l a * (if a = 0 then γ else 0) = γ := by
  simp only [mul_ite, mul_zero, Finset.sum_ite_eq', Finset.mem_univ, if_true, chi_zero, one_mul]

lemma sum_chi_const (l : Fin r → ZMod 2) (α : ℤ) :
    ∑ a, chi l a * α = if l = 0 then 2 ^ r * α else 0 := by
  rw [← Finset.sum_mul, sum_chi_right]
  split_ifs <;> ring

/-- Character sums of the four-term functions used below. -/
lemma sum_chi_form (J1 J2 : Finset (Fin r)) (α β1 β2 γ : ℤ) (l : Fin r → ZMod 2) :
    ∑ a, chi l a * (α + (if SuppIn J1 a then β1 else 0) + (if SuppIn J2 a then β2 else 0) +
      (if a = 0 then γ else 0)) =
    (if l = 0 then 2 ^ r * α else 0) + (if ∀ i ∈ J1, l i = 0 then 2 ^ J1.card * β1 else 0) +
      (if ∀ i ∈ J2, l i = 0 then 2 ^ J2.card * β2 else 0) + γ := by
  have h1 : ∀ (J : Finset (Fin r)) (β : ℤ), ∑ a, chi l a * (if SuppIn J a then β else 0) =
      if ∀ i ∈ J, l i = 0 then 2 ^ J.card * β else 0 := by
    intro J β
    have : ∀ a, chi l a * (if SuppIn J a then β else 0) =
        (chi l a * (if SuppIn J a then (1 : ℤ) else 0)) * β := by
      intro a; split_ifs <;> ring
    simp only [this]
    rw [← Finset.sum_mul, sum_chi_suppIn]
    split_ifs <;> ring
  simp only [mul_add, Finset.sum_add_distrib, sum_chi_const, h1, sum_chi_delta]

/-- **`E8`: the LP is feasible at `r = 5`** with the true values `(−8, 28)` (weight-one and
weight-two traces of the type-zero class `2B` of `V_{E8}`). -/
theorem traceLP_E8_tight : TraceLP 5 248 4124 (fun u v => u = -8 ∧ v = 28) := by
  refine ⟨fun a => -8 + (if SuppIn ∅ a then 0 else 0) + (if SuppIn ∅ a then 0 else 0) +
      (if a = 0 then 256 else 0),
    fun a => 28 + (if SuppIn ∅ a then 0 else 0) + (if SuppIn ∅ a then 0 else 0) +
      (if a = 0 then 4096 else 0), ?_, ?_, ?_, ?_, ?_⟩
  · intro l
    rw [sum_chi_form]
    by_cases hl : l = 0
    · exact ⟨0, by simp [hl]⟩
    · exact ⟨8, by simp [hl]⟩
  · intro l
    rw [sum_chi_form]
    by_cases hl : l = 0
    · exact ⟨156, by simp [hl]⟩
    · exact ⟨128, by simp [hl]⟩
  · simp
  · simp
  · intro a ha
    simp [ha]

/-- **`E8`: the LP is infeasible for `r ≥ 6`** as soon as every nonzero element has weight-one
value `≤ −4` (which is `R13.trc_le_of_typeZero` for type-zero actions on `E8`). -/
theorem not_traceLP_E8 (hr : 6 ≤ r) (D2 : ℤ) (Allowed : ℤ → ℤ → Prop)
    (hA : ∀ u v, Allowed u v → u ≤ -4) : ¬ TraceLP r 248 D2 Allowed := by
  intro h
  have h1 := traceLP_rank_bound 4 hA h
  have h2 : (2 : ℤ) ^ 6 ≤ 2 ^ r := pow_le_pow_right₀ (by norm_num) hr
  linarith

/-- The two coordinate blocks of `F₂^12 = F₂^4 ⊕ F₂^8`. -/
def blk1 : Finset (Fin 12) := Finset.univ.filter (fun i => i.val < 4)
def blk2 : Finset (Fin 12) := Finset.univ.filter (fun i => 4 ≤ i.val)

lemma card_blk1 : blk1.card = 4 := by decide
lemma card_blk2 : blk2.card = 8 := by decide

lemma eq_zero_of_suppIn_blk (a : Fin 12 → ZMod 2) (h1 : SuppIn blk1 a) (h2 : SuppIn blk2 a) :
    a = 0 := by
  funext i
  by_cases hi : i.val < 4
  · exact h2 i (by simp [blk2]; omega)
  · exact h1 i (by simp [blk1]; omega)

lemma eq_zero_of_perp_blk (l : Fin 12 → ZMod 2) (h1 : ∀ i ∈ blk1, l i = 0)
    (h2 : ∀ i ∈ blk2, l i = 0) : l = 0 := by
  funext i
  by_cases hi : i.val < 4
  · exact h1 i (by simp [blk1]; omega)
  · exact h2 i (by simp [blk2]; omega)

/-- **The LP does not imply Statement L at `c = 16`.** On `V_{E8 ⊥ E8}` (`dim V₁ = 496`,
`dim V₂ = 2·4124 + 248² = 69752`) the type-zero involution classes `(2B, 1)`, `(1, 2B)` and
`(2B, 2B)` have weight-one/weight-two traces `(240, 2168)`, `(240, 2168)` and `(−16, 120)`.
With exactly these per-element values the LP is feasible at `r = 12`, while Statement L allows
only `r ≤ 10`. -/
theorem traceLP_E8E8_twelve :
    TraceLP 12 496 69752 (fun u v => (u = 240 ∧ v = 2168) ∨ (u = -16 ∧ v = 120)) := by
  refine ⟨fun a => -16 + (if SuppIn blk1 a then 256 else 0) + (if SuppIn blk2 a then 256 else 0) +
      (if a = 0 then 0 else 0),
    fun a => 120 + (if SuppIn blk1 a then 2048 else 0) + (if SuppIn blk2 a then 2048 else 0) +
      (if a = 0 then 65536 else 0), ?_, ?_, ?_, ?_, ?_⟩
  · intro l
    rw [sum_chi_form, card_blk1, card_blk2]
    by_cases hl : l = 0
    · subst hl
      exact ⟨1, by simp⟩
    · by_cases h1 : ∀ i ∈ blk1, l i = 0
      · have h2 : ¬ ∀ i ∈ blk2, l i = 0 := fun h2 => hl (eq_zero_of_perp_blk l h1 h2)
        exact ⟨1, by rw [if_neg hl, if_pos h1, if_neg h2]; norm_num⟩
      · by_cases h2 : ∀ i ∈ blk2, l i = 0
        · exact ⟨16, by rw [if_neg hl, if_neg h1, if_pos h2]; norm_num⟩
        · exact ⟨0, by rw [if_neg hl, if_neg h1, if_neg h2]; norm_num⟩
  · intro l
    rw [sum_chi_form, card_blk1, card_blk2]
    by_cases hl : l = 0
    · subst hl
      exact ⟨272, by simp⟩
    · by_cases h1 : ∀ i ∈ blk1, l i = 0
      · have h2 : ¬ ∀ i ∈ blk2, l i = 0 := fun h2 => hl (eq_zero_of_perp_blk l h1 h2)
        exact ⟨24, by rw [if_neg hl, if_pos h1, if_neg h2]; norm_num⟩
      · by_cases h2 : ∀ i ∈ blk2, l i = 0
        · exact ⟨144, by rw [if_neg hl, if_neg h1, if_pos h2]; norm_num⟩
        · exact ⟨16, by rw [if_neg hl, if_neg h1, if_neg h2]; norm_num⟩
  · have h1 : SuppIn blk1 (0 : Fin 12 → ZMod 2) := fun _ _ => rfl
    have h2 : SuppIn blk2 (0 : Fin 12 → ZMod 2) := fun _ _ => rfl
    simp [h1, h2]
  · have h1 : SuppIn blk1 (0 : Fin 12 → ZMod 2) := fun _ _ => rfl
    have h2 : SuppIn blk2 (0 : Fin 12 → ZMod 2) := fun _ _ => rfl
    simp [h1, h2]
  · intro a ha
    by_cases h1 : SuppIn blk1 a
    · have h2 : ¬ SuppIn blk2 a := fun h2 => ha (eq_zero_of_suppIn_blk a h1 h2)
      left; simp [h1, h2, ha]
    · by_cases h2 : SuppIn blk2 a
      · left; simp [h1, h2, ha]
      · right; simp [h1, h2, ha]

/-- At `c = 16` the feasible rank `12` exceeds the bound `5c/8 = 10` of Statement L. -/
theorem traceLP_E8E8_exceeds_L :
    TraceLP 12 496 69752 (fun u v => (u = 240 ∧ v = 2168) ∨ (u = -16 ∧ v = 120)) ∧
      ¬ (8 * 12 ≤ 5 * 16) :=
  ⟨traceLP_E8E8_twelve, by norm_num⟩

end R54
end B905.LatticeL
