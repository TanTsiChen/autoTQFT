import PairCertDataM
import PairCertificate

/-!
# Closed-form coordinates with higher-indicator coordinates

Extension of `PairCertificate.lean`: the coordinates of a root of unity `y` are now
`(T y, T (y g), T (y²), T (y² g))` together with `T (y ^ J)` for `J` in a list `Js`
(`coordsM`). They are componentwise products of the local tuples of `PairCertDataM.lean`
(`coordsM_mem_profLM`), by multiplicativity of the normalized trace on coprime roots of unity.
The value `T (v ^ J)` for a `p`-primary `v` is computed from the order `p ^ e` of `v`
(`ntr_primary_lv`, `jl_of_orderOf`); exponents beyond `E + 1` behave like `E + 1`
(`jl_stable`).
-/

namespace AutoTQFT

namespace EvenCert

namespace PairCert

open Finset

variable {L : Type*} [Field L] [NumberField L]

/-- The coordinates of `y` against `g`, with the higher-indicator coordinates `T (y ^ J)`. -/
noncomputable def coordsM (g : L) (Js : List ℕ) (y : L) : QM :=
  (coords g y, Js.map fun J => ntr (y ^ J))

/-- Coordinates of every root of unity supported on the primes of `A` lie in `C`. -/
def ProfM (g : L) (Js : List ℕ) (A : ℕ) (C : List QM) : Prop :=
  ∀ (y : L) (M : ℕ), 0 < M → y ^ M = 1 → (∀ q : ℕ, q.Prime → q ∣ M → q ∣ A) →
    coordsM g Js y ∈ C

/-! ### Primary roots of unity -/

omit [NumberField L] in
/-- The order of a `p`-primary root of unity is a power of `p`. -/
theorem orderOf_primary {z : L} {M p : ℕ} (hp : p.Prime) (hM : 0 < M) (hz : z ^ M = 1)
    (hpr : ∀ q : ℕ, q.Prime → q ∣ M → q ∣ p) : ∃ e : ℕ, orderOf z = p ^ e := by
  have hdvd : orderOf z ∣ M := orderOf_dvd_of_pow_eq_one hz
  have hn0 : orderOf z ≠ 0 :=
    (orderOf_pos_iff.mpr (isOfFinOrder_iff_pow_eq_one.mpr ⟨M, hM, hz⟩)).ne'
  exact ⟨_, Nat.eq_prime_pow_of_unique_prime_dvd hn0 (p := p) (fun {d} hd hdz =>
    (Nat.prime_dvd_prime_iff_eq hd hp).mp (hpr d hd (hdz.trans hdvd)))⟩

/-- The normalized trace of a `p`-primary root of unity in terms of its order. -/
theorem ntr_primary_lv {z : L} {M p : ℕ} (hp : p.Prime) (hM : 0 < M) (hz : z ^ M = 1)
    (hpr : ∀ q : ℕ, q.Prime → q ∣ M → q ∣ p) : ntr z = lv p (orderOf z) := by
  obtain ⟨e, he⟩ := orderOf_primary hp hM hz hpr
  rw [ntr_root hM hz, he, lv]
  rcases Nat.lt_or_ge e 2 with h | h
  · interval_cases e
    · simp
    · have hp1 : p ≠ 1 := hp.one_lt.ne'
      rw [pow_one, ArithmeticFunction.moebius_apply_prime hp, Nat.totient_prime hp]
      simp only [hp1, ↓reduceIte]
      rw [Nat.cast_sub hp.one_le]
      push_cast
      ring
  · have h1 : p ^ e ≠ 1 := (Nat.one_lt_pow (by omega) hp.one_lt).ne'
    have h2 : p ^ e ≠ p := by
      intro h'
      have := Nat.pow_right_injective hp.two_le (show p ^ e = p ^ 1 by rw [h', pow_one])
      omega
    rw [ArithmeticFunction.moebius_apply_prime_pow hp (by omega)]
    simp [h2, show e ≠ 1 by omega, show e ≠ 0 by omega, hp.ne_one]

/-- The higher-indicator coordinates of a `p`-primary root of unity of order `p ^ e`. -/
theorem jl_of_orderOf {v : L} {M p e : ℕ} (hp : p.Prime) (hM : 0 < M) (hv : v ^ M = 1)
    (hpr : ∀ q : ℕ, q.Prime → q ∣ M → q ∣ p) (he : orderOf v = p ^ e) (Js : List ℕ)
    (hJ : ∀ J ∈ Js, 0 < J) : Js.map (fun J => ntr (v ^ J)) = jl Js p e := by
  rw [jl]
  refine List.map_congr_left fun J hJs => ?_
  have hvJ : (v ^ J) ^ M = 1 := by rw [← pow_mul, mul_comm, pow_mul, hv, one_pow]
  rw [ntr_primary_lv hp hM hvJ hpr, orderOf_pow' v (hJ J hJs).ne', he]

/-- Exponents beyond `E + 1` give the same higher-indicator coordinates (all zero). -/
theorem jl_stable {Js : List ℕ} {p E e : ℕ} (hp : p.Prime) (hJ : ∀ J ∈ Js, ¬ p ^ E ∣ J)
    (he : E + 1 ≤ e) : jl Js p e = jl Js p (E + 1) := by
  have key : ∀ J ∈ Js, ∀ e' : ℕ, E + 1 ≤ e' → lv p (p ^ e' / Nat.gcd (p ^ e') J) = 0 := by
    intro J hJs e' he'
    obtain ⟨i, hi, hg⟩ := (Nat.dvd_prime_pow hp).mp (Nat.gcd_dvd_left (p ^ e') J)
    have hiE : i < E := by
      by_contra hc
      apply hJ J hJs
      exact (pow_dvd_pow p (by omega)).trans (hg ▸ Nat.gcd_dvd_right (p ^ e') J)
    rw [hg, Nat.pow_div hi hp.pos, lv]
    have h1 : p ^ (e' - i) ≠ 1 := (Nat.one_lt_pow (by omega) hp.one_lt).ne'
    have h2 : p ^ (e' - i) ≠ p := by
      intro h'
      have := Nat.pow_right_injective hp.two_le (show p ^ (e' - i) = p ^ 1 by rw [h', pow_one])
      omega
    simp only [h1, h2, ↓reduceIte]
  rw [jl, jl]
  refine List.map_congr_left fun J hJs => ?_
  rw [key J hJs e he, key J hJs (E + 1) le_rfl]

/-- A high class: some tuple of `highM` carries the coordinates of a root of order `p ^ e`,
`e ≥ 2`. -/
theorem mem_highM {Js : List ℕ} {p E e : ℕ} (hp : p.Prime) (hJ : ∀ J ∈ Js, ¬ p ^ E ∣ J)
    (hE : 1 ≤ E) (he : 2 ≤ e) : ((0, 0, 0, 0), jl Js p e) ∈ highM Js p E := by
  rw [highM, List.mem_dedup]
  by_cases hle : e ≤ E + 1
  · exact List.mem_map.mpr ⟨e, List.mem_filter.mpr ⟨List.mem_range.mpr (by omega),
      decide_eq_true he⟩, rfl⟩
  · rw [jl_stable hp hJ (by omega)]
    exact List.mem_map.mpr ⟨E + 1, List.mem_filter.mpr ⟨List.mem_range.mpr (by omega),
      decide_eq_true (by omega)⟩, rfl⟩

/-! ### Local tuples -/

theorem neg_inv_ne_zero {p : ℕ} (hp : 2 < p) : (-1 / ((p : ℚ) - 1)) ≠ 0 := by
  have : (p : ℚ) - 1 ≠ 0 := by
    have : (2 : ℚ) < p := by exact_mod_cast hp
    linarith
  exact div_ne_zero (by norm_num) this

theorem neg_inv_ne_one {p : ℕ} (hp : 2 < p) : (-1 / ((p : ℚ) - 1)) ≠ 1 := by
  have h2 : (2 : ℚ) < p := by exact_mod_cast hp
  have h0 : (p : ℚ) - 1 ≠ 0 := by linarith
  intro h
  rw [div_eq_one_iff_eq h0] at h
  linarith

theorem lv_pow_zero (p : ℕ) : lv p (p ^ 0) = 1 := by simp [lv]

theorem lv_pow_one {p : ℕ} (hp : p.Prime) : lv p (p ^ 1) = -1 / ((p : ℚ) - 1) := by
  simp [lv, hp.ne_one]

theorem lv_pow_ge_two {p e : ℕ} (hp : p.Prime) (he : 2 ≤ e) : lv p (p ^ e) = 0 := by
  have h2 : p ^ e ≠ p := by
    intro h'
    have := Nat.pow_right_injective hp.two_le (show p ^ e = p ^ 1 by rw [h', pow_one])
    omega
  simp [lv, h2, hp.ne_one, show e ≠ 0 by omega]

section OddPrimeM

variable {p : ℕ} [hpf : Fact p.Prime] {ζ : L} (hζ : IsPrimitiveRoot ζ p)
include hζ

/-- Coordinates of `p`-primary roots of unity against the Gauss sum `g_p`. -/
theorem coordsM_gsP_mem (hp2 : p ≠ 2) {v : L} {M : ℕ} (hM : 0 < M) (hv : v ^ M = 1)
    (hprimes : ∀ q : ℕ, q.Prime → q ∣ M → q ∣ p) (Js : List ℕ) (E : ℕ)
    (hJ0 : ∀ J ∈ Js, 0 < J) (hJE : ∀ J ∈ Js, ¬ p ^ E ∣ J) (hE : 1 ≤ E) :
    coordsM (gsP p ζ) Js v ∈ locGM Js p E := by
  have hp := hpf.out
  have hp3 : 2 < p := lt_of_le_of_ne hp.two_le (Ne.symm hp2)
  have hmem := coords_gsP_mem hζ hp2 hM hv hprimes
  obtain ⟨e, he⟩ := orderOf_primary hp hM hv hprimes
  have hJl := jl_of_orderOf hp hM hv hprimes he Js hJ0
  have hntr := ntr_primary_lv hp hM hv hprimes
  rw [he] at hntr
  have hfst : (coords (gsP p ζ) v).1 = ntr v := rfl
  rw [coordsM, hJl]
  set c := coords (gsP p ζ) v with hc
  simp only [locG, List.mem_cons, List.not_mem_nil, or_false] at hmem
  have ha0 := neg_inv_ne_zero hp3
  have ha1 := neg_inv_ne_one hp3
  rcases Nat.lt_or_ge e 2 with h | h
  · interval_cases e
    · rw [lv_pow_zero] at hntr
      rcases hmem with h' | h' | h' | h' <;> rw [h'] at hfst <;> simp only at hfst
      · rw [h']; simp [locGM]
      · rw [hntr] at hfst; norm_num at hfst
      · rw [hntr] at hfst; exact absurd hfst ha1
      · rw [hntr] at hfst; exact absurd hfst ha1
    · rw [lv_pow_one hp] at hntr
      rcases hmem with h' | h' | h' | h' <;> rw [h'] at hfst <;> simp only at hfst
      · rw [hntr] at hfst; exact absurd hfst.symm ha1
      · rw [hntr] at hfst; exact absurd hfst.symm ha0
      · rw [h']; simp [locGM]
      · rw [h']; simp [locGM]
  · rw [lv_pow_ge_two hp h] at hntr
    rcases hmem with h' | h' | h' | h' <;> rw [h'] at hfst <;> simp only at hfst
    · rw [hntr] at hfst; norm_num at hfst
    · rw [h', locGM]
      exact List.mem_append_right _ (mem_highM hp hJE hE h)
    · rw [hntr] at hfst; exact absurd hfst ha0
    · rw [hntr] at hfst; exact absurd hfst ha0

end OddPrimeM

/-- Coordinates of `q`-primary roots of unity against `1`, for an odd prime `q`. -/
theorem coordsM_one_mem {q : ℕ} (hq : q.Prime) (hq2 : q ≠ 2) {v : L} {M : ℕ} (hM : 0 < M)
    (hv : v ^ M = 1) (hprimes : ∀ r : ℕ, r.Prime → r ∣ M → r ∣ q) (Js : List ℕ) (E : ℕ)
    (hJ0 : ∀ J ∈ Js, 0 < J) (hJE : ∀ J ∈ Js, ¬ q ^ E ∣ J) (hE : 1 ≤ E) :
    coordsM (1 : L) Js v ∈ locEM Js q E := by
  have hq3 : 2 < q := lt_of_le_of_ne hq.two_le (Ne.symm hq2)
  have hmem := coords_one_mem hq hq2 hM hv hprimes
  obtain ⟨e, he⟩ := orderOf_primary hq hM hv hprimes
  have hJl := jl_of_orderOf hq hM hv hprimes he Js hJ0
  have hntr := ntr_primary_lv hq hM hv hprimes
  rw [he] at hntr
  have hfst : (coords (1 : L) v).1 = ntr v := rfl
  rw [coordsM, hJl]
  set c := coords (1 : L) v with hc
  simp only [locE, List.mem_cons, List.not_mem_nil, or_false] at hmem
  have ha0 := neg_inv_ne_zero hq3
  have ha1 := neg_inv_ne_one hq3
  rcases Nat.lt_or_ge e 2 with h | h
  · interval_cases e
    · rw [lv_pow_zero] at hntr
      rcases hmem with h' | h' | h' <;> rw [h'] at hfst <;> simp only at hfst
      · rw [h']; simp [locEM]
      · rw [hntr] at hfst; norm_num at hfst
      · rw [hntr] at hfst; exact absurd hfst ha1
    · rw [lv_pow_one hq] at hntr
      rcases hmem with h' | h' | h' <;> rw [h'] at hfst <;> simp only at hfst
      · rw [hntr] at hfst; exact absurd hfst.symm ha1
      · rw [hntr] at hfst; exact absurd hfst.symm ha0
      · rw [h']; simp [locEM]
  · rw [lv_pow_ge_two hq h] at hntr
    rcases hmem with h' | h' | h' <;> rw [h'] at hfst <;> simp only at hfst
    · rw [hntr] at hfst; norm_num at hfst
    · rw [h', locEM]
      exact List.mem_append_right _ (mem_highM hq hJE hE h)
    · rw [hntr] at hfst; exact absurd hfst ha0

section SixteenM

variable {ζ : L} (hζ : IsPrimitiveRoot ζ 16)
include hζ

/-- The base case: coordinates of `2`-primary roots of unity. -/
theorem prof_twoM (w : TwoPart) (Js : List ℕ) (E : ℕ) (hJ0 : ∀ J ∈ Js, 0 < J)
    (hJE : ∀ J ∈ Js, ¬ 2 ^ E ∣ J) (hE : 4 ≤ E) : ProfM (wEval w ζ) Js 16 (loc2M w Js E) := by
  intro y M hM hy hpr
  have hpr2 : ∀ q : ℕ, q.Prime → q ∣ M → q ∣ 2 := fun q hq hqM => two_primary_dvd hq hpr hqM
  by_cases h16 : y ^ 16 = 1
  · obtain ⟨j, hj, rfl⟩ := hζ.eq_pow_of_pow_eq_one h16
    have e : coords (wEval w ζ) (ζ ^ j) = (tr16 j, trW w j, tr16 (2 * j), trW w (2 * j)) := by
      have hsq : (ζ ^ j) ^ 2 = ζ ^ (2 * j) := by rw [← pow_mul, mul_comm]
      simp only [coords, hsq, ntr_zeta16_pow hζ, ntr_zeta16_pow_mul_wEval hζ]
    have eJ : Js.map (fun J => ntr ((ζ ^ j) ^ J)) = Js.map fun J => tr16 (J * j) := by
      refine List.map_congr_left fun J _ => ?_
      rw [← pow_mul, mul_comm j J, ntr_zeta16_pow hζ]
    rw [coordsM, e, eJ, loc2M]
    exact List.mem_append_right _ (List.mem_map.mpr ⟨j, List.mem_range.mpr hj, rfl⟩)
  · -- the four coordinates vanish
    have hz : ∀ z : L, ∀ M' : ℕ, 0 < M' → z ^ M' = 1 → (∀ q : ℕ, q.Prime → q ∣ M' → q ∣ 2) →
        z ^ 2 ≠ 1 → ntr z = 0 := fun z M' hM' hz' hpr' hne =>
      ntr_eq_zero_of_primary Nat.prime_two hM' hz' hpr' hne
    have hpr16 : ∀ q : ℕ, q.Prime → q ∣ M * 16 → q ∣ 2 := by
      intro q hq hqd
      rcases (Nat.Prime.dvd_mul hq).mp hqd with h | h
      · exact hpr2 q hq h
      · have : q ∣ 2 ^ 4 := by norm_num; exact h
        exact hq.dvd_of_dvd_pow this
    have hroot : ∀ (x : L) (e : ℕ), x ^ M = 1 → (x * ζ ^ e) ^ (M * 16) = 1 := by
      intro x e hx
      rw [mul_pow, pow_mul, hx, one_pow, one_mul, ← pow_mul,
        show e * (M * 16) = 16 * (e * M) by ring, pow_mul, hζ.pow_eq_one, one_pow]
    have hy2M : (y ^ 2) ^ M = 1 := by rw [← pow_mul, mul_comm, pow_mul, hy, one_pow]
    have h1 : ntr y = 0 := hz y M hM hy hpr2 fun h => h16 (by
      rw [show 16 = 2 * 8 by norm_num, pow_mul, h, one_pow])
    have h3 : ntr (y ^ 2) = 0 := hz (y ^ 2) M hM hy2M hpr2 fun h => h16 (by
      rw [show 16 = 2 * 2 * 4 by norm_num, pow_mul, pow_mul, h, one_pow])
    have h2 : ntr (y * wEval w ζ) = 0 := by
      rw [wEval, ntr_mul_listSum]
      refine List.sum_eq_zero fun x hx => ?_
      obtain ⟨c, -, rfl⟩ := List.mem_map.mp hx
      rw [hz _ (M * 16) (by positivity) (hroot y c.2 hy) hpr16, mul_zero]
      intro h
      apply h16
      have h' : (y * ζ ^ c.2) ^ 16 = 1 := by
        rw [show 16 = 2 * 8 by norm_num, pow_mul, h, one_pow]
      rw [mul_pow, ← pow_mul, show c.2 * 16 = 16 * c.2 by ring, pow_mul, hζ.pow_eq_one, one_pow,
        mul_one] at h'
      exact h'
    have h4 : ntr (y ^ 2 * wEval w ζ) = 0 := by
      rw [wEval, ntr_mul_listSum]
      refine List.sum_eq_zero fun x hx => ?_
      obtain ⟨c, hc, rfl⟩ := List.mem_map.mp hx
      rw [hz _ (M * 16) (by positivity) (hroot (y ^ 2) c.2 hy2M) hpr16, mul_zero]
      intro h
      apply h16
      obtain ⟨r, hr⟩ := terms_even w c hc
      have h' : (y ^ 2 * ζ ^ c.2) ^ 8 = 1 := by
        rw [show 8 = 2 * 4 by norm_num, pow_mul, h, one_pow]
      have e' : (y ^ 2 * ζ ^ c.2) ^ 8 = y ^ 16 * (ζ ^ 16) ^ r := by rw [hr]; ring
      rw [e', hζ.pow_eq_one, one_pow, mul_one] at h'
      exact h'
    have e : coords (wEval w ζ) y = (0, 0, 0, 0) := by
      simp only [coords, h1, h2, h3, h4]
    obtain ⟨e2, he2⟩ := orderOf_primary Nat.prime_two hM hy hpr2
    have he5 : 5 ≤ e2 := by
      by_contra hlt
      apply h16
      rw [← orderOf_dvd_iff_pow_eq_one, he2]
      exact (pow_dvd_pow 2 (by omega : e2 ≤ 4)).trans (by norm_num)
    rw [coordsM, e, jl_of_orderOf Nat.prime_two hM hy hpr2 he2 Js hJ0, loc2M]
    refine List.mem_append_left _ (List.mem_dedup.mpr ?_)
    by_cases hle : e2 ≤ E + 1
    · exact List.mem_map.mpr ⟨e2, List.mem_filter.mpr ⟨List.mem_range.mpr (by omega),
        decide_eq_true he5⟩, rfl⟩
    · rw [jl_stable Nat.prime_two hJE (by omega)]
      exact List.mem_map.mpr ⟨E + 1, List.mem_filter.mpr ⟨List.mem_range.mpr (by omega),
        decide_eq_true (by omega)⟩, rfl⟩

end SixteenM

/-! ### Multiplicativity -/

/-- **The inductive step**: adjoin a prime `p` coprime to `A`, with a local factor `h`. -/
theorem prof_stepM {g h : L} {Js : List ℕ} {A p : ℕ} {C Lp : List QM} (hA : 0 < A)
    (hp : p.Prime) (hpA : Nat.Coprime p A) (hg : g ∈ rootSpan L A) (hh : h ∈ rootSpan L p)
    (hloc : ∀ (v : L) (M : ℕ), 0 < M → v ^ M = 1 → (∀ q : ℕ, q.Prime → q ∣ M → q ∣ p) →
      coordsM h Js v ∈ Lp)
    (ih : ProfM g Js A C) : ProfM (h * g) Js (p * A) (mulLM Lp C) := by
  intro y M hM hy hpr
  obtain ⟨M₁, M₂, rfl, hc2, hc12, hpr1⟩ := exists_primary_factor M A hM hA
  obtain ⟨u, v, hu, hv, rfl⟩ := exists_root_split hc12 hM hy
  have hM₁ : 0 < M₁ := Nat.pos_of_mul_pos_right hM
  have hM₂ : 0 < M₂ := Nat.pos_of_mul_pos_left hM
  have hpr2 : ∀ q : ℕ, q.Prime → q ∣ M₂ → q ∣ p := by
    intro q hq hqM
    have h1 := hpr q hq (dvd_mul_of_dvd_right hqM M₁)
    rcases (Nat.Prime.dvd_mul hq).mp h1 with h | h
    · exact h
    · exfalso
      have := Nat.dvd_gcd hqM h
      rw [hc2] at this
      exact hq.one_lt.ne' (Nat.dvd_one.mp this)
  have hM1p : Nat.Coprime M₁ p := by
    apply Nat.coprime_of_dvd
    intro q hq hq1 hqp
    have := Nat.dvd_gcd hqp (hpr1 q hq hq1)
    rw [hpA] at this
    exact hq.one_lt.ne' (Nat.dvd_one.mp this)
  have hcop : Nat.Coprime (M₁ * A) (M₂ * p) :=
    Nat.coprime_mul_iff_left.mpr ⟨Nat.coprime_mul_iff_right.mpr ⟨hc12, hM1p⟩,
      Nat.coprime_mul_iff_right.mpr ⟨hc2.symm, hpA.symm⟩⟩
  have hu2 : (u ^ 2) ^ M₁ = 1 := by rw [← pow_mul, mul_comm, pow_mul, hu, one_pow]
  have hv2 : (v ^ 2) ^ M₂ = 1 := by rw [← pow_mul, mul_comm, pow_mul, hv, one_pow]
  have hpos1 : 0 < M₁ * A := Nat.mul_pos hM₁ hA
  have hpos2 : 0 < M₂ * p := Nat.mul_pos hM₂ hp.pos
  have T1 : ntr (u * v) = ntr v * ntr u := by
    rw [ntr_mul_roots_coprime hM₁ hM₂ hc12 hu hv, mul_comm]
  have T2 : ntr (u * v * (h * g)) = ntr (v * h) * ntr (u * g) := by
    rw [show u * v * (h * g) = (u * g) * (v * h) by ring, mul_comm (ntr (v * h))]
    exact ntr_mul_of_mem_rootSpan hpos1 hpos2 hcop
      (mul_mem_rootSpan (root_mem_rootSpan hu) hg) (mul_mem_rootSpan (root_mem_rootSpan hv) hh)
  have T3 : ntr ((u * v) ^ 2) = ntr (v ^ 2) * ntr (u ^ 2) := by
    rw [mul_pow, ntr_mul_roots_coprime hM₁ hM₂ hc12 hu2 hv2, mul_comm]
  have T4 : ntr ((u * v) ^ 2 * (h * g)) = ntr (v ^ 2 * h) * ntr (u ^ 2 * g) := by
    rw [show (u * v) ^ 2 * (h * g) = (u ^ 2 * g) * (v ^ 2 * h) by ring,
      mul_comm (ntr (v ^ 2 * h))]
    exact ntr_mul_of_mem_rootSpan hpos1 hpos2 hcop
      (mul_mem_rootSpan (root_mem_rootSpan hu2) hg) (mul_mem_rootSpan (root_mem_rootSpan hv2) hh)
  have T5 : (Js.map fun J => ntr ((u * v) ^ J)) =
      List.zipWith (· * ·) (Js.map fun J => ntr (v ^ J)) (Js.map fun J => ntr (u ^ J)) := by
    rw [List.zipWith_map, List.zipWith_self]
    refine List.map_congr_left fun J _ => ?_
    have huJ : (u ^ J) ^ M₁ = 1 := by rw [← pow_mul, mul_comm, pow_mul, hu, one_pow]
    have hvJ : (v ^ J) ^ M₂ = 1 := by rw [← pow_mul, mul_comm, pow_mul, hv, one_pow]
    rw [mul_pow, ntr_mul_roots_coprime hM₁ hM₂ hc12 huJ hvJ, mul_comm]
  have e : coordsM (h * g) Js (u * v) = mulM (coordsM h Js v) (coordsM g Js u) := by
    simp only [coordsM, coords, mulM, mul4, T1, T2, T3, T4, T5]
  rw [e]
  exact mem_mulLM (hloc v M₂ hM₂ hv hpr2) (ih u M₁ hM₁ hu hpr1)

theorem profM_gauss {ω : L} {K : ℕ} (hK : 0 < K) (hω : IsPrimitiveRoot ω K) (h16 : 16 ∣ K)
    (w : TwoPart) (Pg : List ℕ) (hPg : ∀ p ∈ Pg, p.Prime ∧ p ≠ 2 ∧ p ∣ K) (hnd : Pg.Nodup)
    (Js : List ℕ) (E : ℕ) (hJ0 : ∀ J ∈ Js, 0 < J)
    (hJE : ∀ J ∈ Js, ∀ p ∈ 2 :: Pg, ¬ p ^ E ∣ J) (hE : 4 ≤ E) :
    ProfM (gFold ω K w Pg) Js (16 * Pg.prod)
      (Pg.foldr (fun p acc => mulLM (locGM Js p E) acc) (loc2M w Js E)) := by
  have hζ : IsPrimitiveRoot (ω ^ (K / 16)) 16 := hω.pow hK (Nat.div_mul_cancel h16).symm
  induction Pg with
  | nil =>
    simp only [List.prod_nil, mul_one, List.foldr_nil, gFold]
    exact prof_twoM hζ w Js E hJ0 (fun J hJ => hJE J hJ 2 List.mem_cons_self) hE
  | cons p ps ih =>
    obtain ⟨hp, hp2, hpK⟩ := hPg p List.mem_cons_self
    have hps : ∀ q ∈ ps, q.Prime ∧ q ≠ 2 ∧ q ∣ K := fun q hq => hPg q (List.mem_cons_of_mem _ hq)
    rw [List.nodup_cons] at hnd
    have hJE' : ∀ J ∈ Js, ∀ q ∈ 2 :: ps, ¬ q ^ E ∣ J := by
      intro J hJ q hq
      rcases List.mem_cons.mp hq with rfl | hq
      · exact hJE J hJ _ List.mem_cons_self
      · exact hJE J hJ q (List.mem_cons_of_mem _ (List.mem_cons_of_mem _ hq))
    have ihP := ih hps hnd.2 hJE'
    have ihG := (prof_gauss hK hω h16 w ps hps hnd.2).2
    have : Fact p.Prime := ⟨hp⟩
    have hζp : IsPrimitiveRoot (ω ^ (K / p)) p := hω.pow hK (Nat.div_mul_cancel hpK).symm
    have hpA : Nat.Coprime p (16 * ps.prod) :=
      Nat.Coprime.mul_right (coprime_sixteen hp hp2)
        (coprime_prod_of_primes hp (fun q hq => (hps q hq).1) hnd.1)
    have hApos : 0 < 16 * ps.prod :=
      Nat.mul_pos (by norm_num) (List.prod_pos fun q hq => (hps q hq).1.pos)
    have hA : 16 * (p :: ps).prod = p * (16 * ps.prod) := by rw [List.prod_cons]; ring
    rw [hA]
    exact prof_stepM hApos hp hpA ihG (gsP_mem_rootSpan hζp)
      (fun v M hM hv hpr => coordsM_gsP_mem hζp hp2 hM hv hpr Js E hJ0
        (fun J hJ => hJE J hJ p (List.mem_cons_of_mem _ List.mem_cons_self)) (by omega)) ihP

theorem profM_extra {g : L} {Js : List ℕ} {E A : ℕ} {C : List QM} (hA : 0 < A)
    (hg : g ∈ rootSpan L A) (hP : ProfM g Js A C) (Pe : List ℕ)
    (hPe : ∀ q ∈ Pe, q.Prime ∧ q ≠ 2 ∧ Nat.Coprime q A) (hnd : Pe.Nodup)
    (hJ0 : ∀ J ∈ Js, 0 < J) (hJE : ∀ J ∈ Js, ∀ q ∈ Pe, ¬ q ^ E ∣ J) (hE : 1 ≤ E) :
    ProfM g Js (A * Pe.prod) (Pe.foldr (fun q acc => mulLM (locEM Js q E) acc) C) := by
  induction Pe with
  | nil => simpa using hP
  | cons q qs ih =>
    obtain ⟨hq, hq2, hqA⟩ := hPe q List.mem_cons_self
    have hqs : ∀ r ∈ qs, r.Prime ∧ r ≠ 2 ∧ Nat.Coprime r A :=
      fun r hr => hPe r (List.mem_cons_of_mem _ hr)
    rw [List.nodup_cons] at hnd
    have ihP := ih hqs hnd.2 (fun J hJ r hr => hJE J hJ r (List.mem_cons_of_mem _ hr))
    have hqA' : Nat.Coprime q (A * qs.prod) :=
      Nat.Coprime.mul_right hqA (coprime_prod_of_primes hq (fun r hr => (hqs r hr).1) hnd.1)
    have hApos : 0 < A * qs.prod := Nat.mul_pos hA (List.prod_pos fun r hr => (hqs r hr).1.pos)
    have hgA : g ∈ rootSpan L (A * qs.prod) := rootSpan_mono (dvd_mul_right A _) hg
    have h1 : (1 : L) ∈ rootSpan L q := root_mem_rootSpan (one_pow q)
    have := prof_stepM hApos hq hqA' hgA h1
      (fun v M hM hv hpr => coordsM_one_mem hq hq2 hM hv hpr Js E hJ0
        (fun J hJ => hJE J hJ q List.mem_cons_self) hE) ihP
    rw [one_mul] at this
    have hA' : A * (q :: qs).prod = q * (A * qs.prod) := by rw [List.prod_cons]; ring
    rw [hA']
    exact this

/-- **Closed-form coordinates.** The coordinates (with higher-indicator coordinates) of every
root of unity whose order involves only the primes `2`, `Pg`, `Pe` lie in `profLM`. -/
theorem coordsM_mem_profLM {ω : L} {K : ℕ} (hK : 0 < K) (hω : IsPrimitiveRoot ω K)
    (h16 : 16 ∣ K) (w : TwoPart) (Pg Pe : List ℕ) (hPg : ∀ p ∈ Pg, p.Prime ∧ p ≠ 2 ∧ p ∣ K)
    (hPe : ∀ q ∈ Pe, q.Prime ∧ q ≠ 2) (hnd : (Pg ++ Pe).Nodup) (Js : List ℕ) (E : ℕ)
    (hJ0 : ∀ J ∈ Js, 0 < J) (hJE : ∀ J ∈ Js, ∀ p ∈ 2 :: (Pg ++ Pe), ¬ p ^ E ∣ J)
    (hE : 4 ≤ E) {y : L} {M : ℕ} (hM : 0 < M)
    (hy : y ^ M = 1) (hpr : ∀ q : ℕ, q.Prime → q ∣ M → q ∣ 2 * Pg.prod * Pe.prod) :
    coordsM (gFold ω K w Pg) Js y ∈ profLM w Pg Pe Js E := by
  rw [List.nodup_append] at hnd
  have hJE1 : ∀ J ∈ Js, ∀ p ∈ 2 :: Pg, ¬ p ^ E ∣ J := by
    intro J hJ p hp
    rcases List.mem_cons.mp hp with rfl | hp
    · exact hJE J hJ _ List.mem_cons_self
    · exact hJE J hJ p (List.mem_cons_of_mem _ (List.mem_append_left _ hp))
  have hP := profM_gauss hK hω h16 w Pg hPg hnd.1 Js E hJ0 hJE1 hE
  have hG := (prof_gauss hK hω h16 w Pg hPg hnd.1).2
  have hApos : 0 < 16 * Pg.prod :=
    Nat.mul_pos (by norm_num) (List.prod_pos fun q hq => (hPg q hq).1.pos)
  have hPe' : ∀ q ∈ Pe, q.Prime ∧ q ≠ 2 ∧ Nat.Coprime q (16 * Pg.prod) := by
    intro q hq
    obtain ⟨hqp, hq2⟩ := hPe q hq
    refine ⟨hqp, hq2, Nat.Coprime.mul_right (coprime_sixteen hqp hq2)
      (coprime_prod_of_primes hqp (fun r hr => (hPg r hr).1) ?_)⟩
    intro hmem
    exact hnd.2.2 q hmem q hq rfl
  have := profM_extra hApos hG hP Pe hPe' hnd.2.1 hJ0
    (fun J hJ q hq => hJE J hJ q (List.mem_cons_of_mem _ (List.mem_append_right _ hq)))
    (by omega)
  refine this y M hM hy fun q hq hqM => ?_
  have h1 := hpr q hq hqM
  have : 2 * Pg.prod * Pe.prod ∣ 16 * Pg.prod * Pe.prod :=
    Nat.mul_dvd_mul_right (Nat.mul_dvd_mul_right (by norm_num) _) _
  exact h1.trans this

/-! ### The square root `g` kills the span of the `J`-th roots of unity -/

omit [NumberField L] in
theorem gFold_erase (ω : L) (K : ℕ) (w : TwoPart) {Pg : List ℕ} {p : ℕ} (hp : p ∈ Pg) :
    gFold ω K w Pg = gsP p (ω ^ (K / p)) * gFold ω K w (Pg.erase p) := by
  induction Pg with
  | nil => exact absurd hp List.not_mem_nil
  | cons q qs ih =>
    have e : gFold ω K w (q :: qs) = gsP q (ω ^ (K / q)) * gFold ω K w qs := rfl
    by_cases hq : q = p
    · subst hq
      rw [List.erase_cons_head, e]
    · have hp' : p ∈ qs := by
        rcases List.mem_cons.mp hp with h | h
        · exact absurd h.symm hq
        · exact h
      rw [List.erase_cons_tail (by simpa using hq), e, ih hp']
      have e2 : gFold ω K w (q :: qs.erase p) = gsP q (ω ^ (K / q)) * gFold ω K w (qs.erase p) :=
        rfl
      rw [e2]
      ring

/-- If `p ∈ Pg` does not divide `J`, the normalized trace of `g z` vanishes for every `z` in
the span of the `J`-th roots of unity. -/
theorem ntr_gFold_mul_eq_zero {ω : L} {K : ℕ} (hK : 0 < K) (hω : IsPrimitiveRoot ω K)
    (h16 : 16 ∣ K) (w : TwoPart) (Pg : List ℕ) (hPg : ∀ p ∈ Pg, p.Prime ∧ p ≠ 2 ∧ p ∣ K)
    (hnd : Pg.Nodup) {p J : ℕ} (hpPg : p ∈ Pg) (hJ : 0 < J) (hpJ : ¬ p ∣ J) {z : L}
    (hz : z ∈ rootSpan L J) : ntr (gFold ω K w Pg * z) = 0 := by
  obtain ⟨hp, hp2, hpK⟩ := hPg p hpPg
  have : Fact p.Prime := ⟨hp⟩
  have hζp : IsPrimitiveRoot (ω ^ (K / p)) p := hω.pow hK (Nat.div_mul_cancel hpK).symm
  have hPg' : ∀ q ∈ Pg.erase p, q.Prime ∧ q ≠ 2 ∧ q ∣ K :=
    fun q hq => hPg q (List.mem_of_mem_erase hq)
  have hG := (prof_gauss hK hω h16 w (Pg.erase p) hPg' (hnd.erase p)).2
  have hA : 0 < 16 * (Pg.erase p).prod * J :=
    Nat.mul_pos (Nat.mul_pos (by norm_num) (List.prod_pos fun q hq => (hPg' q hq).1.pos)) hJ
  have hcop : Nat.Coprime p (16 * (Pg.erase p).prod * J) :=
    Nat.Coprime.mul_right (Nat.Coprime.mul_right (coprime_sixteen hp hp2)
      (coprime_prod_of_primes hp (fun q hq => (hPg' q hq).1) (hnd.not_mem_erase)))
      ((Nat.Prime.coprime_iff_not_dvd hp).mpr hpJ)
  have hgp0 : ntr (gsP p (ω ^ (K / p))) = 0 := by
    have := ntr_zeta_pow_mul_gsP hζp hp2 0 hp.pos
    rw [pow_zero, one_mul, Nat.sub_zero, Nat.mod_self] at this
    rw [this]; simp [leg]
  rw [gFold_erase ω K w hpPg, mul_assoc,
    ntr_mul_of_mem_rootSpan hp.pos hA hcop (gsP_mem_rootSpan hζp) (mul_mem_rootSpan hG hz),
    hgp0, zero_mul]

end PairCert

end EvenCert

end AutoTQFT
