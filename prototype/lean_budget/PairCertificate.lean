import PairCertData
import JointGaussProfile
import EvenExclusion

/-!
# Per-pair two-moment certificates

**Theorem** (`isEmpty_centreDataEven_of_pairCert`). Let `κ = N k` and `κ² + 4N = f² s`. Take a
list `Pg` of distinct odd primes and a `2`-part `w` with `w² · χ₄(∏ Pg) · ∏ Pg = s`, and a list
`Pe` of further distinct odd primes such that every prime of `N (κ² + 4N)` lies in
`{2} ∪ Pg ∪ Pe`. Let `certs` be a list of rational functionals. If

* `localCheck certs (profL w Pg Pe)`: every functional is `≤ 1` on each of the finitely many
  closed-form coordinate tuples (one per divisor class: the `2`-part modulo `16`, the class of
  each odd prime of `s` — trivial, order `p` with either Legendre symbol, or higher — and the
  class of each other Cauchy prime), and
* `branchCheck N k f s certs`: every admissible branch `(ε, ν, t)` of the first two moments has a
  functional whose value exceeds the remaining mass `W = 2N + (N² - 1) k² / 2`,

then there are no even centre data. Both checks are decidable and are run by the kernel.

The proof: the coordinates `(T y, T (y g), T (y²), T (y² g))` of every root of unity `y` whose
order involves only the Cauchy primes are componentwise products of local tuples
(`coords_mem_profL`), by multiplicativity of the normalized trace `T` on coprime roots of unity
(`RootTraceMult.lean`); so each functional is `≤ 1` on all twists, and weak duality
(`CentreDataEven.weak_duality`) contradicts the branch check.
-/

namespace AutoTQFT

namespace EvenCert

namespace PairCert

open Finset

variable {L : Type*} [Field L] [NumberField L]

/-- The four coordinates of `y` against `g`. -/
noncomputable def coords (g y : L) : Q4 := (ntr y, ntr (y * g), ntr (y ^ 2), ntr (y ^ 2 * g))

/-- Coordinates of every root of unity supported on the primes of `A` lie in `C`. -/
def Prof (g : L) (A : ℕ) (C : List Q4) : Prop :=
  ∀ (y : L) (M : ℕ), 0 < M → y ^ M = 1 → (∀ q : ℕ, q.Prime → q ∣ M → q ∣ A) → coords g y ∈ C

theorem prof_of_dvd {g : L} {A B : ℕ} {C : List Q4} (hAB : ∀ q : ℕ, q.Prime → q ∣ B → q ∣ A)
    (h : Prof g A C) : Prof g B C :=
  fun y M hM hy hpr => h y M hM hy fun q hq hqM => hAB q hq (hpr q hq hqM)

/-! ### The `2`-part -/

/-- The `2`-part `∑ c ζ₁₆ ^ e` in `L`. -/
noncomputable def wEval (w : TwoPart) (ζ : L) : L := (w.terms.map fun c => (c.1 : L) * ζ ^ c.2).sum

theorem ntr_mul_listSum (x ζ : L) (l : List (ℤ × ℕ)) :
    ntr (x * (l.map fun c => (c.1 : L) * ζ ^ c.2).sum) =
      (l.map fun c => (c.1 : ℚ) * ntr (x * ζ ^ c.2)).sum := by
  induction l with
  | nil => simp
  | cons c l ih =>
    simp only [List.map_cons, List.sum_cons, mul_add, map_add, ih]
    rw [mul_left_comm, ntr_intCast_mul]

theorem two_primary_dvd {q M : ℕ} (hq : q.Prime) (hpr : ∀ q : ℕ, q.Prime → q ∣ M → q ∣ 16)
    (hqM : q ∣ M) : q ∣ 2 := by
  have : q ∣ 2 ^ 4 := by norm_num; exact hpr q hq hqM
  exact hq.dvd_of_dvd_pow this

section Sixteen

variable {ζ : L} (hζ : IsPrimitiveRoot ζ 16)
include hζ

omit [NumberField L] in
theorem zeta16_pow_eight : ζ ^ 8 = -1 :=
  (hζ.pow (by norm_num) (show 16 = 8 * 2 by norm_num)).eq_neg_one_of_two_right

theorem ntr_zeta16_pow (n : ℕ) : ntr (ζ ^ n) = tr16 n := by
  have hrw : ζ ^ n = ζ ^ (n % 16) := by
    conv_lhs => rw [← Nat.div_add_mod n 16, pow_add, pow_mul, hζ.pow_eq_one, one_pow, one_mul]
  rw [hrw, tr16]
  have h8 := zeta16_pow_eight hζ
  split_ifs with h0 h8'
  · rw [h0, pow_zero, ntr_one]
  · rw [h8', h8, map_neg, ntr_one]
  · apply ntr_eq_zero_of_primary Nat.prime_two (M := 16) (by norm_num)
    · rw [← pow_mul, mul_comm, pow_mul, hζ.pow_eq_one, one_pow]
    · intro q hq hqd
      have : q ∣ 2 ^ 4 := by norm_num; exact hqd
      exact hq.dvd_of_dvd_pow this
    · rw [← pow_mul, Ne, hζ.pow_eq_one_iff_dvd]
      omega

theorem ntr_zeta16_pow_mul_wEval (w : TwoPart) (n : ℕ) : ntr (ζ ^ n * wEval w ζ) = trW w n := by
  rw [wEval, ntr_mul_listSum, trW]
  congr 1
  apply List.map_congr_left
  intro c _
  rw [← pow_add, ntr_zeta16_pow hζ]

omit [NumberField L] in
theorem wEval_sq (w : TwoPart) : wEval w ζ ^ 2 = (w.sq : L) := by
  have h8 := zeta16_pow_eight hζ
  cases w <;> simp only [wEval, TwoPart.terms, TwoPart.sq, List.map_cons, List.map_nil,
    List.sum_cons, List.sum_nil] <;> push_cast
  · ring
  · linear_combination h8
  · linear_combination (ζ ^ 20 - ζ ^ 12 + ζ ^ 4 + 2 * ζ ^ 8 - 2) * h8
  · linear_combination (2 + ζ ^ 4) * h8

theorem wEval_mem_rootSpan (w : TwoPart) : wEval w ζ ∈ rootSpan L 16 := by
  rw [wEval]
  refine list_sum_mem fun x hx => ?_
  obtain ⟨c, -, rfl⟩ := List.mem_map.mp hx
  rw [← zsmul_eq_mul]
  refine Submodule.smul_of_tower_mem _ c.1 (root_mem_rootSpan ?_)
  rw [← pow_mul, mul_comm, pow_mul, hζ.pow_eq_one, one_pow]

omit [NumberField L] hζ in
theorem terms_even (w : TwoPart) : ∀ c ∈ w.terms, Even c.2 := by
  cases w <;> decide

/-- The base case: coordinates of `2`-primary roots of unity. -/
theorem prof_two (w : TwoPart) : Prof (wEval w ζ) 16 (loc2 w) := by
  intro y M hM hy hpr
  have hpr2 : ∀ q : ℕ, q.Prime → q ∣ M → q ∣ 2 := fun q hq hqM => two_primary_dvd hq hpr hqM
  by_cases h16 : y ^ 16 = 1
  · obtain ⟨j, hj, rfl⟩ := hζ.eq_pow_of_pow_eq_one h16
    have e : coords (wEval w ζ) (ζ ^ j) = (tr16 j, trW w j, tr16 (2 * j), trW w (2 * j)) := by
      have hsq : (ζ ^ j) ^ 2 = ζ ^ (2 * j) := by rw [← pow_mul, mul_comm]
      simp only [coords, hsq, ntr_zeta16_pow hζ, ntr_zeta16_pow_mul_wEval hζ]
    rw [e, loc2]
    exact List.mem_cons_of_mem _ (List.mem_map.mpr ⟨j, List.mem_range.mpr hj, rfl⟩)
  · -- all four coordinates vanish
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
      rw [mul_pow, pow_mul, hx, one_pow, one_mul, ← pow_mul, show e * (M * 16) = 16 * (e * M) by ring,
        pow_mul, hζ.pow_eq_one, one_pow]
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
      have h' : (y * ζ ^ c.2) ^ 16 = 1 := by rw [show 16 = 2 * 8 by norm_num, pow_mul, h, one_pow]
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
      have h' : (y ^ 2 * ζ ^ c.2) ^ 8 = 1 := by rw [show 8 = 2 * 4 by norm_num, pow_mul, h, one_pow]
      have e' : (y ^ 2 * ζ ^ c.2) ^ 8 = y ^ 16 * (ζ ^ 16) ^ r := by rw [hr]; ring
      rw [e', hζ.pow_eq_one, one_pow, mul_one] at h'
      exact h'
    have e : coords (wEval w ζ) y = (0, 0, 0, 0) := by
      simp only [coords, h1, h2, h3, h4]
    rw [e, loc2]
    exact List.mem_cons_self

end Sixteen

/-! ### Odd primes -/

section OddPrime

variable {p : ℕ} [hpf : Fact p.Prime]

theorem leg_cast (hp2 : p ≠ 2) {a : ℕ} (ha : a < p) :
    (leg p a : ℤ) = quadraticChar (ZMod p) (a : ZMod p) :=
  (hleg_general p hp2 a ha).symm

theorem cast_neg_mod (m : ℕ) : (((p - m % p) % p : ℕ) : ZMod p) = -(m : ZMod p) := by
  have hle : m % p ≤ p := (Nat.mod_lt _ hpf.out.pos).le
  rw [ZMod.natCast_mod, Nat.cast_sub hle, ZMod.natCast_self, ZMod.natCast_mod, zero_sub]
  exact rfl

/-- `((-2b) / p) = (2 / p) ((-b) / p)`, and `((-b) / p) = ±1` for `b ≢ 0`. -/
theorem leg_neg_two (hp2 : p ≠ 2) (b : ℕ) (hb : b < p) (hb0 : b ≠ 0) :
    leg p ((p - 2 * b % p) % p) = leg p 2 * leg p ((p - b) % p) ∧
      (leg p ((p - b) % p) = 1 ∨ leg p ((p - b) % p) = -1) := by
  have hp := hpf.out
  have hc : ringChar (ZMod p) ≠ 2 := by rw [ZMod.ringChar_zmod_n]; exact hp2
  have h2p : 2 < p := lt_of_le_of_ne hp.two_le (Ne.symm hp2)
  have hbm : (p - b) % p = (p - b % p) % p := by rw [Nat.mod_eq_of_lt hb]
  have e1 := leg_cast hp2 (Nat.mod_lt (p - 2 * b % p) hp.pos)
  have e2 := leg_cast hp2 (Nat.mod_lt (p - b) hp.pos)
  have e3 := leg_cast hp2 h2p
  rw [hbm] at e2 ⊢
  rw [cast_neg_mod] at e1 e2
  have hne : -(b : ZMod p) ≠ 0 := by
    exact neg_ne_zero.mpr fun h =>
      hb0 (Nat.eq_zero_of_dvd_of_lt ((ZMod.natCast_eq_zero_iff b p).mp h) hb)
  constructor
  · have : -((2 * b : ℕ) : ZMod p) = (2 : ℕ) * -(b : ZMod p) := by
      rw [Nat.cast_mul]
      exact (mul_neg _ _).symm
    have e1' : (leg p ((p - 2 * b % p) % p) : ℤ) =
        quadraticChar (ZMod p) ((2 : ℕ) : ZMod p) * quadraticChar (ZMod p) (-(b : ZMod p)) := by
      rw [e1, this, map_mul]
    rw [e1', ← e3, ← e2]
  · rw [e2]
    exact quadraticChar_dichotomy hne

variable {L : Type*} [Field L] [NumberField L] {ζ : L} (hζ : IsPrimitiveRoot ζ p)
include hζ

theorem ntr_mul_gsP_eq_zero {v : L} {M : ℕ} (hM : 0 < M) (hv : v ^ M = 1)
    (hprimes : ∀ q : ℕ, q.Prime → q ∣ M → q ∣ p) (hvp : v ^ p ≠ 1) :
    ntr (v * gsP p ζ) = 0 := by
  have hp := hpf.out
  rw [gsP, Finset.mul_sum, map_sum]
  refine Finset.sum_eq_zero fun a _ => ?_
  rw [mul_left_comm]
  have := ntr_ratCast_mul (L := L) (leg p a : ℚ) (v * ζ ^ a)
  push_cast at this
  rw [this]
  have hz : (v * ζ ^ a) ^ (M * p) = 1 := by
    rw [mul_pow, pow_mul, hv, one_pow, one_mul, mul_comm M p, ← pow_mul, mul_comm a,
      pow_mul, pow_mul, hζ.pow_eq_one, one_pow, one_pow]
  have hpr' : ∀ q : ℕ, q.Prime → q ∣ M * p → q ∣ p := by
    intro q hq hqd
    rcases (Nat.Prime.dvd_mul hq).mp hqd with h | h
    · exact hprimes q hq h
    · exact h
  have hzp : (v * ζ ^ a) ^ p ≠ 1 := by
    rw [mul_pow, ← pow_mul, mul_comm a, pow_mul, hζ.pow_eq_one, one_pow, mul_one]
    exact hvp
  rw [ntr_eq_zero_of_primary hp (Nat.mul_pos hM hp.pos) hz hpr' hzp, mul_zero]

omit hζ [NumberField L] in
theorem sq_pow_ne_one {v : L} {M : ℕ} (hp2 : p ≠ 2) (hv : v ^ M = 1)
    (hprimes : ∀ q : ℕ, q.Prime → q ∣ M → q ∣ p) (hvp : v ^ p ≠ 1) : (v ^ 2) ^ p ≠ 1 := by
  intro h
  apply hvp
  have h2 : (v ^ p) ^ 2 = 1 := by rw [← pow_mul, mul_comm, pow_mul, h]
  have hM : (v ^ p) ^ M = 1 := by rw [← pow_mul, mul_comm, pow_mul, hv, one_pow]
  have hcop : Nat.gcd 2 M = 1 := by
    apply Nat.Coprime.symm
    apply Nat.coprime_of_dvd
    intro q hq hqM hq2
    have h1 := hprimes q hq hqM
    have : q = 2 := (Nat.prime_dvd_prime_iff_eq hq Nat.prime_two).mp hq2
    subst this
    exact hp2 ((Nat.prime_dvd_prime_iff_eq Nat.prime_two hpf.out).mp h1).symm
  have := (pow_gcd_eq_one (a := v ^ p)).mpr ⟨h2, hM⟩
  rwa [hcop, pow_one] at this

/-- Coordinates of `p`-primary roots of unity against the Gauss sum `g_p`. -/
theorem coords_gsP_mem (hp2 : p ≠ 2) {v : L} {M : ℕ} (hM : 0 < M) (hv : v ^ M = 1)
    (hprimes : ∀ q : ℕ, q.Prime → q ∣ M → q ∣ p) : coords (gsP p ζ) v ∈ locG p := by
  have hp := hpf.out
  have hp1 : (1 : ℚ) < p := by exact_mod_cast hp.one_lt
  by_cases hvp : v ^ p = 1
  · obtain ⟨b, hb, rfl⟩ := hζ.eq_pow_of_pow_eq_one hvp
    have hsq : (ζ ^ b) ^ 2 = ζ ^ (2 * b % p) := by
      rw [← pow_mul, mul_comm b 2]
      conv_lhs => rw [← Nat.div_add_mod (2 * b) p, pow_add, pow_mul, hζ.pow_eq_one, one_pow, one_mul]
    by_cases hb0 : b = 0
    · subst hb0
      have hg0 : ntr (gsP p ζ) = 0 := by
        have := ntr_zeta_pow_mul_gsP hζ hp2 0 hp.pos
        rw [pow_zero, one_mul, Nat.sub_zero, Nat.mod_self] at this
        rw [this]; simp [leg]
      have e : coords (gsP p ζ) (ζ ^ 0) = (1, 0, 1, 0) := by
        simp only [coords, pow_zero, one_pow, one_mul, ntr_one, hg0]
      rw [e, locG]
      exact List.mem_cons_self
    · have hbm : b % p ≠ 0 := by rw [Nat.mod_eq_of_lt hb]; exact hb0
      have h2b : 2 * b % p % p ≠ 0 := by
        rw [Nat.mod_mod]
        intro h
        have hd : p ∣ 2 * b := Nat.dvd_of_mod_eq_zero h
        rcases (Nat.Prime.dvd_mul hp).mp hd with h1 | h1
        · exact hp2 ((Nat.prime_dvd_prime_iff_eq hp Nat.prime_two).mp h1)
        · exact hbm (Nat.mod_eq_zero_of_dvd h1)
      obtain ⟨hl2, hl⟩ := leg_neg_two hp2 b hb hb0
      have c1 : ntr (ζ ^ b) = -1 / ((p : ℚ) - 1) := by
        rw [ntr_zeta_pow_general hζ, ite_eq_right_iff.mpr (fun h => absurd h hbm)]
      have c3 : ntr (ζ ^ (2 * b % p)) = -1 / ((p : ℚ) - 1) := by
        rw [ntr_zeta_pow_general hζ, ite_eq_right_iff.mpr (fun h => absurd h h2b)]
      have c2 := ntr_zeta_pow_mul_gsP hζ hp2 b hb
      have c4 := ntr_zeta_pow_mul_gsP hζ hp2 (2 * b % p) (Nat.mod_lt _ hp.pos)
      rw [hl2] at c4
      rw [locG]
      simp only [coords, hsq, c1, c2, c3, c4]
      rcases hl with h | h <;> rw [h]
      · refine List.mem_cons_of_mem _ (List.mem_cons_of_mem _ ?_)
        apply List.mem_cons.mpr; left
        push_cast; ring_nf
      · refine List.mem_cons_of_mem _ (List.mem_cons_of_mem _ (List.mem_cons_of_mem _ ?_))
        apply List.mem_cons.mpr; left
        push_cast; ring_nf
  · have hv2 : (v ^ 2) ^ M = 1 := by rw [← pow_mul, mul_comm, pow_mul, hv, one_pow]
    have hv2p := sq_pow_ne_one hp2 hv hprimes hvp
    have e : coords (gsP p ζ) v = (0, 0, 0, 0) := by
      simp only [coords, ntr_eq_zero_of_primary hp hM hv hprimes hvp,
        ntr_mul_gsP_eq_zero hζ hM hv hprimes hvp, ntr_eq_zero_of_primary hp hM hv2 hprimes hv2p,
        ntr_mul_gsP_eq_zero hζ hM hv2 hprimes hv2p]
    rw [e, locG]
    exact List.mem_cons_of_mem _ List.mem_cons_self

end OddPrime

/-- Coordinates of `q`-primary roots of unity against `1`, for an odd prime `q`. -/
theorem coords_one_mem {q : ℕ} (hq : q.Prime) (hq2 : q ≠ 2) {v : L} {M : ℕ} (hM : 0 < M)
    (hv : v ^ M = 1) (hprimes : ∀ r : ℕ, r.Prime → r ∣ M → r ∣ q) : coords (1 : L) v ∈ locE q := by
  have : Fact q.Prime := ⟨hq⟩
  have hq1 : (1 : ℚ) < q := by exact_mod_cast hq.one_lt
  simp only [coords, mul_one]
  by_cases hvq : v ^ q = 1
  · by_cases hv1 : v = 1
    · subst hv1
      simp only [one_pow, ntr_one, locE]
      exact List.mem_cons_self
    · have hv21 : v ^ 2 ≠ 1 := by
        intro h
        apply hv1
        have hcop : Nat.gcd 2 q = 1 :=
          (Nat.coprime_primes Nat.prime_two hq).mpr (Ne.symm hq2)
        have := (pow_gcd_eq_one (a := v)).mpr ⟨h, hvq⟩
        rwa [hcop, pow_one] at this
      have hval : ∀ z : L, z ^ q = 1 → z ≠ 1 → ntr z = -1 / ((q : ℚ) - 1) := by
        intro z hz hz1
        rw [ntr_root hq.pos hz, orderOf_eq_prime hz hz1, ArithmeticFunction.moebius_apply_prime hq,
          Nat.totient_prime hq, Nat.cast_sub hq.one_le]
        push_cast
        ring
      have hv2q : (v ^ 2) ^ q = 1 := by rw [← pow_mul, mul_comm, pow_mul, hvq, one_pow]
      rw [hval v hvq hv1, hval (v ^ 2) hv2q hv21, locE]
      exact List.mem_cons_of_mem _ (List.mem_cons_of_mem _ List.mem_cons_self)
  · have hv2 : (v ^ 2) ^ M = 1 := by rw [← pow_mul, mul_comm, pow_mul, hv, one_pow]
    have hv2q := sq_pow_ne_one (p := q) hq2 hv hprimes hvq
    rw [ntr_eq_zero_of_primary hq hM hv hprimes hvq, ntr_eq_zero_of_primary hq hM hv2 hprimes hv2q,
      locE]
    exact List.mem_cons_of_mem _ List.mem_cons_self

/-! ### Multiplicativity: adjoining a prime -/

/-- **The inductive step**: adjoin a prime `p` coprime to `A`, with a local factor `h`. -/
theorem prof_step {g h : L} {A p : ℕ} {C Lp : List Q4} (hA : 0 < A) (hp : p.Prime)
    (hpA : Nat.Coprime p A) (hg : g ∈ rootSpan L A) (hh : h ∈ rootSpan L p)
    (hloc : ∀ (v : L) (M : ℕ), 0 < M → v ^ M = 1 → (∀ q : ℕ, q.Prime → q ∣ M → q ∣ p) →
      coords h v ∈ Lp)
    (ih : Prof g A C) : Prof (h * g) (p * A) (mulL Lp C) := by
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
    rw [show (u * v) ^ 2 * (h * g) = (u ^ 2 * g) * (v ^ 2 * h) by ring, mul_comm (ntr (v ^ 2 * h))]
    exact ntr_mul_of_mem_rootSpan hpos1 hpos2 hcop
      (mul_mem_rootSpan (root_mem_rootSpan hu2) hg) (mul_mem_rootSpan (root_mem_rootSpan hv2) hh)
  have e : coords (h * g) (u * v) = mul4 (coords h v) (coords g u) := by
    simp only [coords, mul4, T1, T2, T3, T4]
  rw [e]
  exact mem_mulL (hloc v M₂ hM₂ hv hpr2) (ih u M₁ hM₁ hu hpr1)

/-! ### Folding over the primes -/

/-- The square root `g = ∏_{p ∈ Pg} g_p · w`. -/
noncomputable def gFold (ω : L) (K : ℕ) (w : TwoPart) (Pg : List ℕ) : L :=
  Pg.foldr (fun p acc => gsP p (ω ^ (K / p)) * acc) (wEval w (ω ^ (K / 16)))

theorem coprime_prod_of_primes {p : ℕ} (hp : p.Prime) {l : List ℕ} (hl : ∀ q ∈ l, q.Prime)
    (hpl : p ∉ l) : Nat.Coprime p l.prod := by
  rw [Nat.coprime_list_prod_right_iff]
  intro q hq
  exact (Nat.coprime_primes hp (hl q hq)).mpr (fun h => hpl (h ▸ hq))

theorem coprime_sixteen {p : ℕ} (hp : p.Prime) (hp2 : p ≠ 2) : Nat.Coprime p 16 := by
  rw [show (16 : ℕ) = 2 ^ 4 by norm_num]
  exact Nat.Coprime.pow_right 4 ((Nat.coprime_primes hp Nat.prime_two).mpr hp2)

theorem prof_gauss {ω : L} {K : ℕ} (hK : 0 < K) (hω : IsPrimitiveRoot ω K) (h16 : 16 ∣ K)
    (w : TwoPart) (Pg : List ℕ) (hPg : ∀ p ∈ Pg, p.Prime ∧ p ≠ 2 ∧ p ∣ K) (hnd : Pg.Nodup) :
    Prof (gFold ω K w Pg) (16 * Pg.prod) (Pg.foldr (fun p acc => mulL (locG p) acc) (loc2 w)) ∧
      gFold ω K w Pg ∈ rootSpan L (16 * Pg.prod) := by
  have hζ : IsPrimitiveRoot (ω ^ (K / 16)) 16 := hω.pow hK (Nat.div_mul_cancel h16).symm
  induction Pg with
  | nil =>
    simp only [List.prod_nil, mul_one, List.foldr_nil, gFold]
    exact ⟨prof_two hζ w, wEval_mem_rootSpan hζ w⟩
  | cons p ps ih =>
    obtain ⟨hp, hp2, hpK⟩ := hPg p List.mem_cons_self
    have hps : ∀ q ∈ ps, q.Prime ∧ q ≠ 2 ∧ q ∣ K := fun q hq => hPg q (List.mem_cons_of_mem _ hq)
    rw [List.nodup_cons] at hnd
    obtain ⟨ihP, ihG⟩ := ih hps hnd.2
    have : Fact p.Prime := ⟨hp⟩
    have hζp : IsPrimitiveRoot (ω ^ (K / p)) p := hω.pow hK (Nat.div_mul_cancel hpK).symm
    have hpA : Nat.Coprime p (16 * ps.prod) :=
      Nat.Coprime.mul_right (coprime_sixteen hp hp2)
        (coprime_prod_of_primes hp (fun q hq => (hps q hq).1) hnd.1)
    have hApos : 0 < 16 * ps.prod :=
      Nat.mul_pos (by norm_num) (List.prod_pos fun q hq => (hps q hq).1.pos)
    have hA : 16 * (p :: ps).prod = p * (16 * ps.prod) := by rw [List.prod_cons]; ring
    rw [hA]
    refine ⟨prof_step hApos hp hpA ihG (gsP_mem_rootSpan hζp)
      (fun v M hM hv hpr => coords_gsP_mem hζp hp2 hM hv hpr) ihP, ?_⟩
    exact mul_mem_rootSpan (gsP_mem_rootSpan hζp) ihG

theorem prof_extra {g : L} {A : ℕ} {C : List Q4} (hA : 0 < A) (hg : g ∈ rootSpan L A)
    (hP : Prof g A C) (Pe : List ℕ) (hPe : ∀ q ∈ Pe, q.Prime ∧ q ≠ 2 ∧ Nat.Coprime q A)
    (hnd : Pe.Nodup) :
    Prof g (A * Pe.prod) (Pe.foldr (fun q acc => mulL (locE q) acc) C) := by
  induction Pe with
  | nil => simpa using hP
  | cons q qs ih =>
    obtain ⟨hq, hq2, hqA⟩ := hPe q List.mem_cons_self
    have hqs : ∀ r ∈ qs, r.Prime ∧ r ≠ 2 ∧ Nat.Coprime r A :=
      fun r hr => hPe r (List.mem_cons_of_mem _ hr)
    rw [List.nodup_cons] at hnd
    have ihP := ih hqs hnd.2
    have hqA' : Nat.Coprime q (A * qs.prod) :=
      Nat.Coprime.mul_right hqA (coprime_prod_of_primes hq (fun r hr => (hqs r hr).1) hnd.1)
    have hApos : 0 < A * qs.prod := Nat.mul_pos hA (List.prod_pos fun r hr => (hqs r hr).1.pos)
    have hgA : g ∈ rootSpan L (A * qs.prod) := rootSpan_mono (dvd_mul_right A _) hg
    have h1 : (1 : L) ∈ rootSpan L q := root_mem_rootSpan (one_pow q)
    have := prof_step hApos hq hqA' hgA h1
      (fun v M hM hv hpr => coords_one_mem hq hq2 hM hv hpr) ihP
    rw [one_mul] at this
    have hA' : A * (q :: qs).prod = q * (A * qs.prod) := by rw [List.prod_cons]; ring
    rw [hA']
    exact this

/-- **Closed-form coordinates.** The coordinates of every root of unity whose order involves only
the primes `2`, `Pg`, `Pe` against `g = gFold` lie in `profL w Pg Pe`. -/
theorem coords_mem_profL {ω : L} {K : ℕ} (hK : 0 < K) (hω : IsPrimitiveRoot ω K) (h16 : 16 ∣ K)
    (w : TwoPart) (Pg Pe : List ℕ) (hPg : ∀ p ∈ Pg, p.Prime ∧ p ≠ 2 ∧ p ∣ K)
    (hPe : ∀ q ∈ Pe, q.Prime ∧ q ≠ 2) (hnd : (Pg ++ Pe).Nodup) {y : L} {M : ℕ} (hM : 0 < M)
    (hy : y ^ M = 1) (hpr : ∀ q : ℕ, q.Prime → q ∣ M → q ∣ 2 * Pg.prod * Pe.prod) :
    coords (gFold ω K w Pg) y ∈ profL w Pg Pe := by
  rw [List.nodup_append] at hnd
  obtain ⟨hP, hG⟩ := prof_gauss hK hω h16 w Pg hPg hnd.1
  have hApos : 0 < 16 * Pg.prod :=
    Nat.mul_pos (by norm_num) (List.prod_pos fun q hq => (hPg q hq).1.pos)
  have hPe' : ∀ q ∈ Pe, q.Prime ∧ q ≠ 2 ∧ Nat.Coprime q (16 * Pg.prod) := by
    intro q hq
    obtain ⟨hqp, hq2⟩ := hPe q hq
    refine ⟨hqp, hq2, Nat.Coprime.mul_right (coprime_sixteen hqp hq2)
      (coprime_prod_of_primes hqp (fun r hr => (hPg r hr).1) ?_)⟩
    intro hmem
    exact hnd.2.2 q hmem q hq rfl
  have := prof_extra hApos hG hP Pe hPe' hnd.2.1
  refine this y M hM hy fun q hq hqM => ?_
  have h1 := hpr q hq hqM
  have : 2 * Pg.prod * Pe.prod ∣ 16 * Pg.prod * Pe.prod :=
    Nat.mul_dvd_mul_right (Nat.mul_dvd_mul_right (by norm_num) _) _
  exact h1.trans this


/-- **Closed-form coordinates, bound form.** Without any restriction on the order of `y`: the
coordinates of `y` are `τ · c` with `c` a tuple of the primes `2`, `Pg` and `τ` the normalized
trace of the part of `y` of order prime to `2 ∏ Pg`; `τ = 1` or `|τ| ≤ 1 / B` whenever every
prime outside `{2} ∪ Pg` exceeds `B`. -/
theorem coords_eq_smul_of_bound {ω : L} {K : ℕ} (hK : 0 < K) (hω : IsPrimitiveRoot ω K)
    (h16 : 16 ∣ K) (w : TwoPart) (Pg : List ℕ) (hPg : ∀ p ∈ Pg, p.Prime ∧ p ≠ 2 ∧ p ∣ K)
    (hnd : Pg.Nodup) {B : ℕ} (hB0 : 0 < B)
    (hB : ∀ q : ℕ, q.Prime → q ≠ 2 → q ∉ Pg → B + 1 ≤ q) {y : L} {M : ℕ} (hM : 0 < M)
    (hy : y ^ M = 1) :
    ∃ c ∈ Pg.foldr (fun p acc => mulL (locG p) acc) (loc2 w), ∃ τ : ℚ,
      (τ = 1 ∨ |τ| ≤ 1 / B) ∧ coords (gFold ω K w Pg) y = smul4 τ c := by
  obtain ⟨hP, hG⟩ := prof_gauss hK hω h16 w Pg hPg hnd
  set A := 16 * Pg.prod with hAdef
  have hA : 0 < A := Nat.mul_pos (by norm_num) (List.prod_pos fun q hq => (hPg q hq).1.pos)
  obtain ⟨M₁, M₂, rfl, hc2, hc12, hpr1⟩ := exists_primary_factor M A hM hA
  obtain ⟨u, v, hu, hv, rfl⟩ := exists_root_split hc12 hM hy
  have hM₁ : 0 < M₁ := Nat.pos_of_mul_pos_right hM
  have hM₂ : 0 < M₂ := Nat.pos_of_mul_pos_left hM
  set g := gFold ω K w Pg with hgdef
  have h2A : 2 ∣ A := (show (2 : ℕ) ∣ 16 by norm_num).trans (dvd_mul_right 16 _)
  have hcopq : ∀ q : ℕ, q.Prime → q ∣ M₂ → q ≠ 2 ∧ q ∉ Pg := by
    intro q hq hqM
    have hqA : ¬ q ∣ A := by
      intro hqA
      have := Nat.dvd_gcd hqM hqA
      rw [hc2] at this
      exact hq.one_lt.ne' (Nat.dvd_one.mp this)
    refine ⟨fun h => hqA (h ▸ h2A), fun hmem => hqA ?_⟩
    exact (List.dvd_prod hmem).trans (dvd_mul_left _ 16)
  have hodd : Nat.Coprime (orderOf v) 2 := by
    apply Nat.coprime_of_dvd
    intro q hq hqo hq2
    have hq2' : q = 2 := (Nat.prime_dvd_prime_iff_eq hq Nat.prime_two).mp hq2
    exact (hcopq q hq ((hqo.trans (orderOf_dvd_of_pow_eq_one hv)))).1 hq2'
  have hv2 : (v ^ 2) ^ M₂ = 1 := by rw [← pow_mul, mul_comm, pow_mul, hv, one_pow]
  have hTv2 : ntr (v ^ 2) = ntr v := by
    rw [ntr_root hM₂ hv2, ntr_root hM₂ hv, hodd.orderOf_pow]
  refine ⟨coords g u, hP u M₁ hM₁ hu hpr1, ntr v, ?_, ?_⟩
  · by_cases hv1 : v = 1
    · left; rw [hv1, ntr_one]
    · right
      rw [ntr_root hM₂ hv]
      set o := orderOf v with hodef
      have ho1 : o ≠ 1 := fun h => hv1 (orderOf_eq_one_iff.mp h)
      have hopos : 0 < o := orderOf_pos_iff.mpr (isOfFinOrder_iff_pow_eq_one.mpr ⟨M₂, hM₂, hv⟩)
      obtain ⟨q, hq, hqo⟩ := Nat.exists_prime_and_dvd ho1
      obtain ⟨hq2, hqP⟩ := hcopq q hq (hqo.trans (orderOf_dvd_of_pow_eq_one hv))
      have hBq := hB q hq hq2 hqP
      have hφ : q - 1 ≤ Nat.totient o := by
        rw [← Nat.totient_prime hq]
        exact Nat.le_of_dvd (Nat.totient_pos.mpr hopos) (Nat.totient_dvd_of_dvd hqo)
      have hφB : (B : ℚ) ≤ Nat.totient o := by exact_mod_cast (by omega : B ≤ Nat.totient o)
      have hBpos : (0 : ℚ) < B := by exact_mod_cast hB0
      have hμ : |((ArithmeticFunction.moebius o : ℤ) : ℚ)| ≤ 1 := by
        exact_mod_cast ArithmeticFunction.abs_moebius_le_one
      rw [abs_div, abs_of_pos (by linarith : (0 : ℚ) < Nat.totient o)]
      calc |((ArithmeticFunction.moebius o : ℤ) : ℚ)| / (Nat.totient o : ℚ)
          ≤ 1 / (Nat.totient o : ℚ) := div_le_div_of_nonneg_right hμ (by linarith)
        _ ≤ 1 / B := one_div_le_one_div_of_le hBpos hφB
  · have hcop : Nat.Coprime (M₁ * A) M₂ := Nat.coprime_mul_iff_left.mpr ⟨hc12, hc2.symm⟩
    have hpos1 : 0 < M₁ * A := Nat.mul_pos hM₁ hA
    have hu2 : (u ^ 2) ^ M₁ = 1 := by rw [← pow_mul, mul_comm, pow_mul, hu, one_pow]
    have T1 : ntr (u * v) = ntr v * ntr u := by
      rw [ntr_mul_roots_coprime hM₁ hM₂ hc12 hu hv, mul_comm]
    have T2 : ntr (u * v * g) = ntr v * ntr (u * g) := by
      rw [show u * v * g = (u * g) * v by ring, mul_comm (ntr v)]
      exact ntr_mul_of_mem_rootSpan hpos1 hM₂ hcop
        (mul_mem_rootSpan (root_mem_rootSpan hu) hG) (root_mem_rootSpan hv)
    have T3 : ntr ((u * v) ^ 2) = ntr v * ntr (u ^ 2) := by
      rw [mul_pow, ntr_mul_roots_coprime hM₁ hM₂ hc12 hu2 hv2, hTv2, mul_comm]
    have T4 : ntr ((u * v) ^ 2 * g) = ntr v * ntr (u ^ 2 * g) := by
      rw [show (u * v) ^ 2 * g = (u ^ 2 * g) * v ^ 2 by ring, mul_comm (ntr v), ← hTv2]
      exact ntr_mul_of_mem_rootSpan hpos1 hM₂ hcop
        (mul_mem_rootSpan (root_mem_rootSpan hu2) hG) (root_mem_rootSpan hv2)
    simp only [coords, smul4, T1, T2, T3, T4]

/-- The square of `gFold`. -/
theorem gFold_sq {ω : L} {K : ℕ} (hK : 0 < K) (hω : IsPrimitiveRoot ω K) (h16 : 16 ∣ K)
    (w : TwoPart) (Pg : List ℕ) (hPg : ∀ p ∈ Pg, p.Prime ∧ p ≠ 2 ∧ p ∣ K) :
    gFold ω K w Pg ^ 2 =
      ((w.sq * (ZMod.χ₄ ((Pg.prod : ℕ) : ZMod 4) : ℤ) * (Pg.prod : ℤ) : ℤ) : L) := by
  have hζ : IsPrimitiveRoot (ω ^ (K / 16)) 16 := hω.pow hK (Nat.div_mul_cancel h16).symm
  induction Pg with
  | nil =>
    simp only [gFold, List.foldr_nil, wEval_sq hζ, List.prod_nil]
    simp
  | cons p ps ih =>
    obtain ⟨hp, hp2, hpK⟩ := hPg p List.mem_cons_self
    have : Fact p.Prime := ⟨hp⟩
    have hζp : IsPrimitiveRoot (ω ^ (K / p)) p := hω.pow hK (Nat.div_mul_cancel hpK).symm
    have hsq := gauss_sum_sq p hp2 hζp (hleg_general p hp2)
    have ih' := ih fun q hq => hPg q (List.mem_cons_of_mem _ hq)
    have e : gFold ω K w (p :: ps) = gsP p (ω ^ (K / p)) * gFold ω K w ps := rfl
    rw [e, mul_pow, ih']
    rw [show (∑ a ∈ range p, (leg p a : L) * (ω ^ (K / p)) ^ a) = gsP p (ω ^ (K / p)) from rfl]
      at hsq
    rw [hsq, List.prod_cons, Nat.cast_mul, map_mul]
    push_cast
    ring

theorem odd_prod_of_odd (l : List ℕ) (hl : ∀ p ∈ l, p % 2 = 1) : l.prod % 2 = 1 := by
  induction l with
  | nil => simp
  | cons p ps ih =>
    rw [List.prod_cons, Nat.mul_mod, hl p List.mem_cons_self,
      ih fun q hq => hl q (List.mem_cons_of_mem _ hq)]

theorem chi4_eq (n : ℕ) (hn : n % 2 = 1) : (ZMod.χ₄ ((n : ℕ) : ZMod 4) : ℤ) = chi4 n := by
  unfold chi4
  split_ifs with h
  · rw [ZMod.χ₄_nat_one_mod_four h]
  · rw [ZMod.χ₄_nat_three_mod_four (by omega)]

end PairCert

end EvenCert

end AutoTQFT
