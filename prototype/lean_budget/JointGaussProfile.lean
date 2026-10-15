import JointGaussBound

/-!
# Joint Gauss bounds for every squarefree `s`

For squarefree `s > 1` let `h = w · ∏_{p ∣ s odd} g_p`, where `g_p` is the quadratic Gauss sum
and the `2`-part `w ∈ {1, i, η + η⁷, η + η³}` is chosen so that `h² = s`. We track, for every
root of unity `y` whose order involves only the primes of `2 s`, the triple
`(T(y h), T(y), T(y²))` (`T` the normalized trace), prime by prime (`Profile`):

* `c |T(y h)| ≤ 1` with `c = ∏_{p odd} (p - 1)/p` (the first-moment constant `H(s)/s`);
* if `T(y h) ≠ 0`, then `T(y) + T(y²) = ρ · v`, where `ρ = ∏_{p odd} (-1/(p - 1))` and `v` lies in
  a set depending only on the `2`-part: `{0, 2}` for `w = 1`, `{-1}` for `w = i`, `{0}` for the
  two `η`-types.

Consequently (`exists_sqrt_jointBound`) `c |T(y h)| - T(y) - T(y²) ≤ jointCost s` for every root
of unity, with `jointCost s = 1` for even `s`, `1 + max(0, ρ)` for `s ≡ 3 (mod 4)` and
`1 + max(0, -2ρ)` for `s ≡ 1 (mod 4)`.
-/

namespace AutoTQFT

namespace EvenCert

open Finset

variable {L : Type*} [Field L] [NumberField L]

/-- A `2`-primary root of unity with nonzero trace squares to `1`. -/
theorem sq_eq_one_of_two_primary {z : L} {M : ℕ} (hM : 0 < M) (hz : z ^ M = 1)
    (hpr : ∀ q : ℕ, q.Prime → q ∣ M → q ∣ 2) (hne : ntr z ≠ 0) : z ^ 2 = 1 := by
  by_contra h
  exact hne (ntr_eq_zero_of_primary Nat.prime_two hM hz hpr h)

theorem dvd_two_of_dvd_eight {q : ℕ} (hq : q.Prime) (h : q ∣ 8) : q ∣ 2 := by
  have : q ∣ 2 ^ 3 := by norm_num; exact h
  exact hq.dvd_of_dvd_pow this

/-- The prime-by-prime profile of `w · ∏_{p ∈ S} g_p` on roots supported on `8 ∏ S`. -/
def Profile (w : L) (V : ℚ → Prop) (S : Finset ℕ) (ω : L) (K : ℕ) : Prop :=
  ∀ (y : L) (M : ℕ), 0 < M → y ^ M = 1 → (∀ q : ℕ, q.Prime → q ∣ M → q ∣ 8 * ∏ p ∈ S, p) →
    (∏ p ∈ S, (((p : ℚ) - 1) / p)) * |ntr (y * (w * ∏ p ∈ S, gsP p (ω ^ (K / p))))| ≤ 1 ∧
    (ntr (y * (w * ∏ p ∈ S, gsP p (ω ^ (K / p)))) ≠ 0 →
      ∃ v, V v ∧ ntr y + ntr (y ^ 2) = (∏ p ∈ S, (-1 / ((p : ℚ) - 1))) * v)

/-- The base case: a `2`-primary profile. -/
theorem profile_empty {w : L} {V : ℚ → Prop} (ω : L) (K : ℕ)
    (hb : ∀ (y : L) (M : ℕ), 0 < M → y ^ M = 1 → (∀ q : ℕ, q.Prime → q ∣ M → q ∣ 2) →
      |ntr (y * w)| ≤ 1 ∧ (ntr (y * w) ≠ 0 → V (ntr y + ntr (y ^ 2)))) :
    Profile w V ∅ ω K := by
  intro y M hM hy hpr
  simp only [prod_empty, mul_one, one_mul]
  have hpr' : ∀ q : ℕ, q.Prime → q ∣ M → q ∣ 2 := fun q hq hqM =>
    dvd_two_of_dvd_eight hq (by simpa using hpr q hq hqM)
  obtain ⟨h1, h2⟩ := hb y M hM hy hpr'
  exact ⟨h1, fun hne => ⟨_, h2 hne, rfl⟩⟩

/-- `2`-part `w = 1`. -/
theorem profile_one (ω : L) (K : ℕ) : Profile (1 : L) (fun v => v = 2 ∨ v = 0) ∅ ω K := by
  refine profile_empty ω K fun y M hM hy hpr => ⟨?_, fun hne => ?_⟩
  · rw [mul_one]; exact abs_ntr_root_le hM hy
  · rw [mul_one] at hne
    have hy2 := sq_eq_one_of_two_primary hM hy hpr hne
    rcases mul_self_eq_one_iff.mp (by rw [← pow_two]; exact hy2 : y * y = 1) with h | h
    · subst h; left; rw [one_pow, ntr_one]; norm_num
    · subst h; right; rw [hy2, map_neg, ntr_one]; norm_num

/-- `2`-part `w = i`. -/
theorem profile_i (ω : L) (K : ℕ) {i : L} (hi : i ^ 2 = -1) :
    Profile i (fun v => v = -1) ∅ ω K := by
  have hi4 : i ^ 4 = 1 := by rw [show 4 = 2 * 2 by norm_num, pow_mul, hi]; norm_num
  have hne1 : (-1 : L) ≠ 1 := by
    intro h; have := congrArg (fun x : L => x + 1) h; norm_num at this
  refine profile_empty ω K fun y M hM hy hpr => ?_
  have hz : (y * i) ^ (M * 4) = 1 := by
    rw [mul_pow, pow_mul, hy, one_pow, one_mul, mul_comm, pow_mul, hi4, one_pow]
  have hpr4 : ∀ q : ℕ, q.Prime → q ∣ M * 4 → q ∣ 2 := by
    intro q hq hqd
    rcases (Nat.Prime.dvd_mul hq).mp hqd with h | h
    · exact hpr q hq h
    · have : q ∣ 2 ^ 2 := by norm_num; exact h
      exact hq.dvd_of_dvd_pow this
  refine ⟨abs_ntr_root_le (by positivity) hz, fun hne => ?_⟩
  have h2 := sq_eq_one_of_two_primary (by positivity) hz hpr4 hne
  have hy2 : y ^ 2 = -1 := by
    rw [mul_pow, hi] at h2; linear_combination -h2
  have hT0 : ntr y = 0 := ntr_eq_zero_of_primary Nat.prime_two hM hy hpr (by rw [hy2]; exact hne1)
  show ntr y + ntr (y ^ 2) = -1
  rw [hT0, hy2, map_neg, ntr_one]; norm_num

/-- For `η` a primitive `8`-th root and odd `j`, a nonzero `T(y ηʲ)` (with `y` `2`-primary)
forces `T y = T y² = 0` and `y² η^{2j} = 1`. -/
theorem eta_term {η : L} (hη : IsPrimitiveRoot η 8) {j : ℕ} (hj : Odd j) {y : L} {M : ℕ}
    (hM : 0 < M) (hy : y ^ M = 1) (hpr : ∀ q : ℕ, q.Prime → q ∣ M → q ∣ 2)
    (hne : ntr (y * η ^ j) ≠ 0) : ntr y = 0 ∧ ntr (y ^ 2) = 0 ∧ y ^ 2 * η ^ (2 * j) = 1 := by
  have h4 : η ^ 4 = -1 :=
    (hη.pow (by norm_num) (show 8 = 4 * 2 by norm_num)).eq_neg_one_of_two_right
  have hne1 : (-1 : L) ≠ 1 := by
    intro h; have := congrArg (fun x : L => x + 1) h; norm_num at this
  have hz : (y * η ^ j) ^ (M * 8) = 1 := by
    rw [mul_pow, pow_mul, hy, one_pow, one_mul, ← pow_mul, show j * (M * 8) = 8 * (j * M) by ring,
      pow_mul, hη.pow_eq_one, one_pow]
  have hpr8 : ∀ q : ℕ, q.Prime → q ∣ M * 8 → q ∣ 2 := by
    intro q hq hqd
    rcases (Nat.Prime.dvd_mul hq).mp hqd with h | h
    · exact hpr q hq h
    · exact dvd_two_of_dvd_eight hq h
  have h2 := sq_eq_one_of_two_primary (by positivity) hz hpr8 hne
  have hrel : y ^ 2 * η ^ (2 * j) = 1 := by rw [← h2, mul_pow, ← pow_mul, mul_comm j 2]
  have hη4j : η ^ (4 * j) = -1 := by rw [pow_mul, h4, hj.neg_one_pow]
  have hy4 : (y ^ 2) ^ 2 = -1 := by
    have : (y ^ 2) ^ 2 * η ^ (4 * j) = 1 := by
      rw [show (y ^ 2) ^ 2 * η ^ (4 * j) = (y ^ 2 * η ^ (2 * j)) ^ 2 by ring, hrel, one_pow]
    rw [hη4j] at this
    linear_combination -this
  have hy2M : (y ^ 2) ^ M = 1 := by rw [← pow_mul, mul_comm, pow_mul, hy, one_pow]
  have hT2 : ntr (y ^ 2) = 0 :=
    ntr_eq_zero_of_primary Nat.prime_two hM hy2M hpr (by rw [hy4]; exact hne1)
  have hy21 : y ^ 2 ≠ 1 := by
    intro h1
    rw [h1, one_mul, hη.pow_eq_one_iff_dvd] at hrel
    obtain ⟨r, hr⟩ := hj
    omega
  exact ⟨ntr_eq_zero_of_primary Nat.prime_two hM hy hpr hy21, hT2, hrel⟩

/-- `2`-part `w = η + ηᵐ`, `m ∈ {3, 7}`. -/
theorem profile_eta (ω : L) (K : ℕ) {η : L} (hη : IsPrimitiveRoot η 8) {m : ℕ}
    (hm : m = 3 ∨ m = 7) : Profile (η + η ^ m) (fun v => v = 0) ∅ ω K := by
  have hmo : Odd m := by rcases hm with rfl | rfl <;> decide
  refine profile_empty ω K fun y M hM hy hpr => ?_
  have hboth : ¬ (ntr (y * η ^ 1) ≠ 0 ∧ ntr (y * η ^ m) ≠ 0) := by
    rintro ⟨h1, h2⟩
    obtain ⟨-, -, e1⟩ := eta_term hη odd_one hM hy hpr h1
    obtain ⟨-, -, e2⟩ := eta_term hη hmo hM hy hpr h2
    have hy0 : y ^ 2 ≠ 0 := by
      intro h0; rw [h0, zero_mul] at e1; exact zero_ne_one e1
    have : η ^ (2 * 1) = η ^ (2 * m) := mul_left_cancel₀ hy0 (e1.trans e2.symm)
    have hη0 : η ≠ 0 := hη.ne_zero (by norm_num)
    rcases hm with rfl | rfl
    · have h4 : η ^ 4 = 1 := by
        have e : η ^ 2 * η ^ 4 = η ^ 2 * 1 := by
          rw [← pow_add, mul_one]; norm_num at this ⊢; exact this.symm
        exact mul_left_cancel₀ (pow_ne_zero 2 hη0) e
      exact absurd (hη.pow_eq_one_iff_dvd 4 |>.mp h4) (by norm_num)
    · have h12 : η ^ 12 = 1 := by
        have e : η ^ 2 * η ^ 12 = η ^ 2 * 1 := by
          rw [← pow_add, mul_one]; norm_num at this ⊢; exact this.symm
        exact mul_left_cancel₀ (pow_ne_zero 2 hη0) e
      exact absurd (hη.pow_eq_one_iff_dvd 12 |>.mp h12) (by norm_num)
  have hsplit : ntr (y * (η + η ^ m)) = ntr (y * η ^ 1) + ntr (y * η ^ m) := by
    rw [pow_one, mul_add, map_add]
  have hroot (j : ℕ) : (y * η ^ j) ^ (M * 8) = 1 := by
    rw [mul_pow, pow_mul, hy, one_pow, one_mul, ← pow_mul, show j * (M * 8) = 8 * (j * M) by ring,
      pow_mul, hη.pow_eq_one, one_pow]
  have hb1 := abs_ntr_root_le (by positivity) (hroot 1)
  have hbm := abs_ntr_root_le (by positivity) (hroot m)
  refine ⟨?_, fun hne => ?_⟩
  · rw [hsplit]
    by_cases h1 : ntr (y * η ^ 1) = 0
    · rw [h1, zero_add]; exact hbm
    · have h2 : ntr (y * η ^ m) = 0 := by
        by_contra h2; exact hboth ⟨h1, h2⟩
      rw [h2, add_zero]; exact hb1
  · rw [hsplit] at hne
    show ntr y + ntr (y ^ 2) = 0
    by_cases h1 : ntr (y * η ^ 1) = 0
    · rw [h1, zero_add] at hne
      obtain ⟨a, b, -⟩ := eta_term hη hmo hM hy hpr hne
      rw [a, b, add_zero]
    · obtain ⟨a, b, -⟩ := eta_term hη odd_one hM hy hpr h1
      rw [a, b, add_zero]

/-- For an odd prime `p`, a `p`-primary `v` with `T(v g_p) ≠ 0` has `T v = T v² = -1/(p-1)`. -/
theorem gsP_term {p : ℕ} [hpf : Fact p.Prime] {ζ : L} (hζ : IsPrimitiveRoot ζ p) (hp2 : p ≠ 2)
    {v : L} {M : ℕ} (hM : 0 < M) (hv : v ^ M = 1) (hprimes : ∀ q : ℕ, q.Prime → q ∣ M → q ∣ p)
    (hne : ntr (v * gsP p ζ) ≠ 0) :
    ntr v = -1 / ((p : ℚ) - 1) ∧ ntr (v ^ 2) = -1 / ((p : ℚ) - 1) := by
  have hp := hpf.out
  by_cases hvp : v ^ p = 1
  · obtain ⟨b, hb, rfl⟩ := hζ.eq_pow_of_pow_eq_one hvp
    have hb0 : b ≠ 0 := by
      rintro rfl
      apply hne
      rw [ntr_zeta_pow_mul_gsP hζ hp2 0 hp.pos, Nat.sub_zero, Nat.mod_self]
      simp [leg]
    have hbm : b % p ≠ 0 := by rw [Nat.mod_eq_of_lt hb]; exact hb0
    have h2b : (2 * b) % p ≠ 0 := by
      intro h
      have hd : p ∣ 2 * b := Nat.dvd_of_mod_eq_zero h
      rcases (Nat.Prime.dvd_mul hp).mp hd with h1 | h1
      · exact hp2 ((Nat.prime_dvd_prime_iff_eq hp Nat.prime_two).mp h1)
      · exact hbm (Nat.mod_eq_zero_of_dvd h1)
    refine ⟨?_, ?_⟩
    · rw [ntr_zeta_pow_general hζ, ite_eq_right_iff.mpr (fun h => absurd h hbm)]
    · rw [← pow_mul, mul_comm b 2, ntr_zeta_pow_general hζ, ite_eq_right_iff.mpr (fun h => absurd h h2b)]
  · exfalso
    apply hne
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

/-- **The inductive step**: adjoin an odd prime `p`. -/
theorem profile_insert {ω : L} {K : ℕ} (hK : 0 < K) (hω : IsPrimitiveRoot ω K) {w : L}
    {V : ℚ → Prop} {S : Finset ℕ} {p : ℕ} (hp : p.Prime) (hp2 : p ≠ 2) (hpK : p ∣ K)
    (hpS : p ∉ S) (hS : ∀ q ∈ S, q.Prime) (hw : w ∈ rootSpan L 8)
    (hG : (∏ q ∈ S, gsP q (ω ^ (K / q))) ∈ rootSpan L (∏ q ∈ S, q))
    (ih : Profile w V S ω K) : Profile w V (insert p S) ω K := by
  have : Fact p.Prime := ⟨hp⟩
  intro y M hM hy hpr
  rw [prod_insert hpS] at hpr
  rw [prod_insert hpS, prod_insert hpS, prod_insert hpS]
  set A := 8 * ∏ q ∈ S, q with hAdef
  have hSpos : 0 < ∏ q ∈ S, q := prod_pos fun q hq => (hS q hq).pos
  have hA : 0 < A := by positivity
  have hp8 : Nat.Coprime p 8 := by
    rw [show (8 : ℕ) = 2 ^ 3 by norm_num]
    exact Nat.Coprime.pow_right 3 ((Nat.coprime_primes hp Nat.prime_two).mpr hp2)
  have hpA : Nat.Coprime p A := by
    refine Nat.Coprime.mul_right hp8 (Nat.Coprime.prod_right fun q hq => ?_)
    refine (Nat.coprime_primes hp (hS q hq)).mpr ?_
    rintro rfl; exact hpS hq
  obtain ⟨M₁, M₂, rfl, hc2, hc12, hpr1⟩ := exists_primary_factor M A hM hA
  obtain ⟨u, v, hu, hv, rfl⟩ := exists_root_split hc12 hM hy
  have hM₁ : 0 < M₁ := Nat.pos_of_mul_pos_right hM
  have hM₂ : 0 < M₂ := Nat.pos_of_mul_pos_left hM
  have hpr2 : ∀ q : ℕ, q.Prime → q ∣ M₂ → q ∣ p := by
    intro q hq hqM
    have h1 := hpr q hq (dvd_mul_of_dvd_right hqM M₁)
    rw [show 8 * (p * ∏ q ∈ S, q) = p * A by rw [hAdef]; ring] at h1
    rcases (Nat.Prime.dvd_mul hq).mp h1 with h | h
    · exact h
    · exfalso
      have := Nat.dvd_gcd hqM h
      rw [hc2] at this
      exact hq.one_lt.ne' (Nat.dvd_one.mp this)
  have hpr1' : ∀ q : ℕ, q.Prime → q ∣ M₁ → q ∣ 8 * ∏ q ∈ S, q := hpr1
  have hM1p : Nat.Coprime M₁ p := by
    apply Nat.coprime_of_dvd
    intro q hq hq1 hqp
    have := Nat.dvd_gcd hqp (hpr1 q hq hq1)
    rw [hpA] at this
    exact hq.one_lt.ne' (Nat.dvd_one.mp this)
  have hcop : Nat.Coprime (M₁ * A) (M₂ * p) :=
    Nat.coprime_mul_iff_left.mpr ⟨Nat.coprime_mul_iff_right.mpr ⟨hc12, hM1p⟩,
      Nat.coprime_mul_iff_right.mpr ⟨hc2.symm, hpA.symm⟩⟩
  set ζ := ω ^ (K / p) with hζdef
  have hζ : IsPrimitiveRoot ζ p := hω.pow hK (Nat.div_mul_cancel hpK).symm
  set G := ∏ q ∈ S, gsP q (ω ^ (K / q)) with hGdef
  set g := gsP p ζ with hgdef
  have hZ : w * G ∈ rootSpan L A := mul_mem_rootSpan hw hG
  have hsplit : ntr (u * v * (w * (g * G))) = ntr (u * (w * G)) * ntr (v * g) := by
    rw [show u * v * (w * (g * G)) = (u * (w * G)) * (v * g) by ring]
    exact ntr_mul_of_mem_rootSpan (Nat.mul_pos hM₁ hA) (Nat.mul_pos hM₂ hp.pos) hcop
      (mul_mem_rootSpan (root_mem_rootSpan hu) hZ)
      (mul_mem_rootSpan (root_mem_rootSpan hv) (gsP_mem_rootSpan hζ))
  have hu2 : (u ^ 2) ^ M₁ = 1 := by rw [← pow_mul, mul_comm, pow_mul, hu, one_pow]
  have hv2 : (v ^ 2) ^ M₂ = 1 := by rw [← pow_mul, mul_comm, pow_mul, hv, one_pow]
  have hT1 : ntr (u * v) = ntr u * ntr v := ntr_mul_roots_coprime hM₁ hM₂ hc12 hu hv
  have hT2 : ntr ((u * v) ^ 2) = ntr (u ^ 2) * ntr (v ^ 2) := by
    rw [mul_pow]; exact ntr_mul_roots_coprime hM₁ hM₂ hc12 hu2 hv2
  obtain ⟨b1, n1⟩ := ih u M₁ hM₁ hu hpr1'
  have hbp : |ntr (v * g)| ≤ (p : ℚ) / ((p : ℚ) - 1) :=
    (gaussBound_odd hζ hp2).2.2 v M₂ hM₂ hv
  have hp1 : (1 : ℚ) < p := by exact_mod_cast hp.one_lt
  rw [hsplit]
  refine ⟨?_, fun hne => ?_⟩
  · have hc0 : 0 ≤ ∏ q ∈ S, (((q : ℚ) - 1) / q) := by
      refine prod_nonneg fun q hq => ?_
      have : (1 : ℚ) ≤ q := by exact_mod_cast (hS q hq).one_lt.le
      exact div_nonneg (by linarith) (by linarith)
    have e1 : ((p : ℚ) - 1) / p * |ntr (v * g)| ≤ 1 := by
      calc ((p : ℚ) - 1) / p * |ntr (v * g)| ≤ ((p : ℚ) - 1) / p * ((p : ℚ) / ((p : ℚ) - 1)) :=
            mul_le_mul_of_nonneg_left hbp (div_nonneg (by linarith) (by linarith))
        _ = 1 := by
          have h1 : (p : ℚ) - 1 ≠ 0 := by linarith
          have h2 : (p : ℚ) ≠ 0 := by linarith
          field_simp
    rw [abs_mul]
    calc ((p : ℚ) - 1) / p * (∏ q ∈ S, (((q : ℚ) - 1) / q)) * (|ntr (u * (w * G))| * |ntr (v * g)|)
        = ((∏ q ∈ S, (((q : ℚ) - 1) / q)) * |ntr (u * (w * G))|) *
            (((p : ℚ) - 1) / p * |ntr (v * g)|) := by ring
      _ ≤ 1 * 1 := mul_le_mul b1 e1 (by positivity) zero_le_one
      _ = 1 := one_mul 1
  · have hne1 : ntr (u * (w * G)) ≠ 0 := left_ne_zero_of_mul hne
    have hne2 : ntr (v * g) ≠ 0 := right_ne_zero_of_mul hne
    obtain ⟨v₀, hV, hv₀⟩ := n1 hne1
    obtain ⟨e1, e2⟩ := gsP_term hζ hp2 hM₂ hv hpr2 hne2
    refine ⟨v₀, hV, ?_⟩
    rw [hT1, hT2, e1, e2]
    linear_combination (-1 / ((p : ℚ) - 1)) * hv₀

/-- The profile over any set of odd primes dividing `K`, from a base profile. -/
theorem profile_of_base {ω : L} {K : ℕ} (hK : 0 < K) (hω : IsPrimitiveRoot ω K) {w : L}
    {V : ℚ → Prop} (hw : w ∈ rootSpan L 8) (hb : Profile w V ∅ ω K) (S : Finset ℕ)
    (hS : ∀ q ∈ S, q.Prime ∧ q ≠ 2 ∧ q ∣ K) :
    Profile w V S ω K ∧ (∏ q ∈ S, gsP q (ω ^ (K / q))) ∈ rootSpan L (∏ q ∈ S, q) := by
  induction S using Finset.induction_on with
  | empty => exact ⟨hb, by simpa using root_mem_rootSpan (L := L) (A := 1) (u := 1) (by simp)⟩
  | insert p S hpS ih =>
    obtain ⟨hp, hp2, hpK⟩ := hS p (mem_insert_self p S)
    obtain ⟨ihP, ihG⟩ := ih fun q hq => hS q (mem_insert_of_mem hq)
    refine ⟨profile_insert hK hω hp hp2 hpK hpS (fun q hq => (hS q (mem_insert_of_mem hq)).1)
      hw ihG ihP, ?_⟩
    rw [prod_insert hpS, prod_insert hpS]
    exact mul_mem_rootSpan (gsP_mem_rootSpan (hω.pow hK (Nat.div_mul_cancel hpK).symm)) ihG

/-- The square of a product of Gauss sums. -/
theorem prod_gsP_sq {ω : L} {K : ℕ} (hK : 0 < K) (hω : IsPrimitiveRoot ω K) (S : Finset ℕ)
    (hS : ∀ q ∈ S, q.Prime ∧ q ≠ 2 ∧ q ∣ K) :
    (∏ q ∈ S, gsP q (ω ^ (K / q))) ^ 2 =
      ((ZMod.χ₄ ((∏ q ∈ S, q : ℕ) : ZMod 4) : ℤ) : L) * ((∏ q ∈ S, q : ℕ) : L) := by
  induction S using Finset.induction_on with
  | empty => simp
  | insert p S hpS ih =>
    obtain ⟨hp, hp2, hpK⟩ := hS p (mem_insert_self p S)
    have : Fact p.Prime := ⟨hp⟩
    have hζ : IsPrimitiveRoot (ω ^ (K / p)) p := hω.pow hK (Nat.div_mul_cancel hpK).symm
    have hsq := gauss_sum_sq p hp2 hζ (hleg_general p hp2)
    rw [prod_insert hpS, prod_insert hpS, mul_pow, ih fun q hq => hS q (mem_insert_of_mem hq)]
    rw [show (∑ a ∈ range p, (leg p a : L) * (ω ^ (K / p)) ^ a) = gsP p (ω ^ (K / p)) from rfl]
      at hsq
    rw [hsq, Nat.cast_mul, map_mul]
    push_cast
    ring

/-- `H(s)/s = ∏_{p ∣ s odd} (p - 1)/p` for squarefree `s`. -/
theorem sqrtCost_div_eq (s : ℕ) (hs : Squarefree s) :
    (sqrtCost s : ℚ) / s = ∏ p ∈ s.primeFactors.erase 2, (((p : ℚ) - 1) / p) := by
  have hsprod : (s : ℚ) = ∏ p ∈ s.primeFactors, (p : ℚ) := by
    conv_lhs => rw [← Nat.prod_primeFactors_of_squarefree hs]
    push_cast; rfl
  rw [hsprod, sqrtCost]
  push_cast
  rw [← prod_div_distrib]
  rw [← prod_erase (s := s.primeFactors) (a := 2) (by norm_num)]
  refine prod_congr rfl fun p hp => ?_
  have hp2 : p ≠ 2 := ne_of_mem_erase hp
  have hp1 : 1 ≤ p := (Nat.prime_of_mem_primeFactors (mem_of_mem_erase hp)).one_le
  rw [ite_eq_right_iff.mpr (fun h => absurd h hp2), Nat.cast_sub hp1]
  push_cast; rfl

/-- `ρ(s) = ∏_{p ∣ s odd} (-1/(p - 1))`. -/
noncomputable def jointRho (s : ℕ) : ℚ := ∏ p ∈ s.primeFactors.erase 2, (-1 / ((p : ℚ) - 1))

/-- The joint cost: `1` for even `s`, `1 + max(0, -2ρ)` for `s ≡ 1 (4)`, `1 + max(0, ρ)` for
`s ≡ 3 (4)`. -/
noncomputable def jointCost (s : ℕ) : ℚ :=
  if 2 ∣ s then 1 else if s % 4 = 1 then 1 + max 0 (-2 * jointRho s) else 1 + max 0 (jointRho s)

theorem one_le_jointCost (s : ℕ) : 1 ≤ jointCost s := by
  unfold jointCost
  split_ifs <;> simp

theorem abs_rho_le (S : Finset ℕ) (hS : ∀ q ∈ S, q.Prime ∧ q ≠ 2) :
    |∏ p ∈ S, (-1 / ((p : ℚ) - 1))| ≤ 1 ∧ (S.Nonempty → |∏ p ∈ S, (-1 / ((p : ℚ) - 1))| ≤ 1 / 2) := by
  have hf : ∀ p ∈ S, |(-1 / ((p : ℚ) - 1))| ≤ 1 / 2 := by
    intro p hp
    obtain ⟨hpp, hp2⟩ := hS p hp
    have h3 : (3 : ℚ) ≤ p := by
      have := hpp.two_le
      have : 3 ≤ p := by omega
      exact_mod_cast this
    rw [abs_div, abs_neg, abs_one, abs_of_pos (by linarith), div_le_iff₀ (by linarith)]
    linarith
  have hall : |∏ p ∈ S, (-1 / ((p : ℚ) - 1))| ≤ 1 := by
    rw [abs_prod]
    exact prod_le_one₀ (fun _ _ => abs_nonneg _) fun p hp => (hf p hp).trans (by norm_num)
  refine ⟨hall, fun ⟨q, hq⟩ => ?_⟩
  rw [← mul_prod_erase S _ hq, abs_mul]
  have hrest : |∏ p ∈ S.erase q, (-1 / ((p : ℚ) - 1))| ≤ 1 := by
    rw [abs_prod]
    exact prod_le_one₀ (fun _ _ => abs_nonneg _) fun p hp =>
      (hf p (mem_of_mem_erase hp)).trans (by norm_num)
  calc |(-1 / ((q : ℚ) - 1))| * |∏ p ∈ S.erase q, (-1 / ((p : ℚ) - 1))| ≤ 1 / 2 * 1 :=
        mul_le_mul (hf q hq) hrest (abs_nonneg _) (by norm_num)
    _ = 1 / 2 := by norm_num

/-- **A square root of `s` with joint cost `jointCost s`.** For squarefree `s > 1` there is `h`
with `h² = s` and `(H(s)/s) |T(y h)| - T(y) - T(y²) ≤ jointCost s` for every root of unity `y`. -/
theorem exists_sqrt_jointBound {ω : L} {K s : ℕ} (hK : 0 < K) (hω : IsPrimitiveRoot ω K)
    (hs : Squarefree s) (hs1 : 1 < s) (hdvd : 8 * s ∣ K) :
    ∃ h : L, h ^ 2 = (s : L) ∧ JointBound h ((sqrtCost s : ℚ) / s) (jointCost s) := by
  set S := s.primeFactors.erase 2 with hSdef
  have hS : ∀ q ∈ S, q.Prime ∧ q ≠ 2 ∧ q ∣ K := by
    intro q hq
    have hq' := mem_of_mem_erase hq
    exact ⟨Nat.prime_of_mem_primeFactors hq', ne_of_mem_erase hq,
      (Nat.dvd_of_mem_primeFactors hq').trans ((dvd_mul_left s 8).trans hdvd)⟩
  have hSp : ∀ q ∈ S, q.Prime ∧ q ≠ 2 := fun q hq => ⟨(hS q hq).1, (hS q hq).2.1⟩
  set G := ∏ q ∈ S, gsP q (ω ^ (K / q)) with hGdef
  have hGsq := prod_gsP_sq hK hω S hS
  have hc := sqrtCost_div_eq s hs
  have hSpos : 0 < (∏ q ∈ S, q) := prod_pos fun q hq => (hS q hq).1.pos
  have hcnn : 0 ≤ (sqrtCost s : ℚ) / s := by positivity
  have h8 : 8 ∣ K := (dvd_mul_right 8 s).trans hdvd
  have hη : IsPrimitiveRoot (ω ^ (K / 8)) 8 := hω.pow hK (Nat.div_mul_cancel h8).symm
  have hρ := abs_rho_le S hSp
  have hsprod : ∏ p ∈ s.primeFactors, p = s := Nat.prod_primeFactors_of_squarefree hs
  have finish : ∀ (w : L) (V : ℚ → Prop), w ∈ rootSpan L 8 → Profile w V ∅ ω K →
      (w * G) ^ 2 = (s : L) →
      (∀ v, V v → 1 - jointRho s * v ≤ jointCost s ∧ 1 + |jointRho s * v| ≤ 2 * jointCost s) →
      ∃ h : L, h ^ 2 = (s : L) ∧ JointBound h ((sqrtCost s : ℚ) / s) (jointCost s) := by
    intro w V hw hb hsq hV
    refine ⟨w * G, hsq, ?_⟩
    obtain ⟨hP, hG⟩ := profile_of_base hK hω hw hb S hS
    refine JointBound.of_primary (A := 8 * (∏ q ∈ S, q)) (by positivity) (dvd_mul_of_dvd_left (by norm_num) _)
      (mul_mem_rootSpan hw hG) hcnn ?_
    intro y M hM hy hpr
    obtain ⟨b1, n1⟩ := hP y M hM hy hpr
    rw [hc]
    have hcost := one_le_jointCost s
    have hy2 : (y ^ 2) ^ M = 1 := by rw [← pow_mul, mul_comm, pow_mul, hy, one_pow]
    have ha := abs_ntr_root_le hM hy
    have hb' := abs_ntr_root_le hM hy2
    by_cases hz : ntr (y * (w * G)) = 0
    · rw [hz, abs_zero, mul_zero]
      refine ⟨by linarith [neg_ntr_sub_ntr_sq_le hM hy], ?_⟩
      have := abs_add_le (ntr y) (ntr (y ^ 2))
      linarith
    · obtain ⟨v, hVv, hv⟩ := n1 hz
      obtain ⟨H1, H2⟩ := hV v hVv
      have hrho : jointRho s = ∏ p ∈ S, (-1 / ((p : ℚ) - 1)) := rfl
      rw [← hrho] at hv
      refine ⟨?_, ?_⟩
      · have : ntr y + ntr (y ^ 2) = jointRho s * v := hv
        linarith
      · rw [hv]; linarith
  by_cases h2 : 2 ∣ s
  · -- even `s`: `s = 2 (∏ q ∈ S, q)` with `(∏ q ∈ S, q)` odd
    have h2mem : 2 ∈ s.primeFactors :=
      Nat.mem_primeFactors.mpr ⟨Nat.prime_two, h2, by omega⟩
    have hssP : s = 2 * (∏ q ∈ S, q) := by
      rw [← hsprod, ← mul_prod_erase _ _ h2mem]
    have hsodd : ¬ 2 ∣ (∏ q ∈ S, q) := by
      rintro ⟨t, ht⟩
      have : 2 * 2 ∣ s := ⟨t, by rw [hssP, ht]; ring⟩
      exact absurd (hs 2 this) (by decide)
    have hcost : jointCost s = 1 := by unfold jointCost; simp [h2]
    have hV0 : ∀ v : ℚ, v = 0 → 1 - jointRho s * v ≤ jointCost s ∧
        1 + |jointRho s * v| ≤ 2 * jointCost s := by
      intro v hv; rw [hv, hcost]; norm_num
    have hη7 : (ω ^ (K / 8)) ^ 7 ∈ rootSpan L 8 := root_mem_rootSpan (by
      rw [← pow_mul, mul_comm, pow_mul, hη.pow_eq_one, one_pow])
    have hη3 : (ω ^ (K / 8)) ^ 3 ∈ rootSpan L 8 := root_mem_rootSpan (by
      rw [← pow_mul, mul_comm, pow_mul, hη.pow_eq_one, one_pow])
    have hη1 : ω ^ (K / 8) ∈ rootSpan L 8 := root_mem_rootSpan hη.pow_eq_one
    have hmod : (∏ q ∈ S, q) % 4 = 1 ∨ (∏ q ∈ S, q) % 4 = 3 := by omega
    rcases hmod with h1 | h3
    · refine finish _ _ (add_mem hη1 hη7) (profile_eta ω K hη (Or.inr rfl)) ?_ hV0
      rw [mul_pow, eta_add_sq hη, hGsq, ZMod.χ₄_nat_one_mod_four h1, hssP]
      push_cast; ring
    · refine finish _ _ (add_mem hη1 hη3) (profile_eta ω K hη (Or.inl rfl)) ?_ hV0
      have hsq3 : (ω ^ (K / 8) + (ω ^ (K / 8)) ^ 3) ^ 2 = -2 := by
        have h4 : (ω ^ (K / 8)) ^ 4 = -1 :=
          (hη.pow (by norm_num) (show 8 = 4 * 2 by norm_num)).eq_neg_one_of_two_right
        have : (ω ^ (K / 8) + (ω ^ (K / 8)) ^ 3) ^ 2 =
            (ω ^ (K / 8)) ^ 2 + 2 * (ω ^ (K / 8)) ^ 4 + (ω ^ (K / 8)) ^ 4 * (ω ^ (K / 8)) ^ 2 := by
          ring
        rw [this, h4]; ring
      rw [mul_pow, hsq3, hGsq, ZMod.χ₄_nat_three_mod_four h3, hssP]
      push_cast; ring
  · -- odd `s`: `(∏ q ∈ S, q) = s`
    have h2nmem : 2 ∉ s.primeFactors := fun h => h2 (Nat.dvd_of_mem_primeFactors h)
    have hSeq : S = s.primeFactors := erase_eq_of_notMem h2nmem
    have hssP : (∏ q ∈ S, q) = s := by rw [hSeq, hsprod]
    have hSne : S.Nonempty := by
      rw [hSeq]
      obtain ⟨p, hp, hps⟩ := Nat.exists_prime_and_dvd (show s ≠ 1 by omega)
      exact ⟨p, Nat.mem_primeFactors.mpr ⟨hp, hps, by omega⟩⟩
    have hρ2 := hρ.2 hSne
    have hρ1 := hρ.1
    have hrho : jointRho s = ∏ p ∈ S, (-1 / ((p : ℚ) - 1)) := rfl
    rw [← hrho] at hρ1 hρ2
    have hmod : s % 4 = 1 ∨ s % 4 = 3 := by omega
    rcases hmod with h1 | h3
    · have hcost : jointCost s = 1 + max 0 (-2 * jointRho s) := by
        unfold jointCost; simp [h2, h1]
      refine finish 1 _ (root_mem_rootSpan (one_pow 8)) (profile_one ω K) ?_ ?_
      · rw [one_mul, hGsq, hssP, ZMod.χ₄_nat_one_mod_four h1]; push_cast; ring
      · intro v hv
        rw [hcost]
        have hm1 := le_max_left 0 (-2 * jointRho s)
        have hm2 := le_max_right 0 (-2 * jointRho s)
        rcases hv with rfl | rfl
        · refine ⟨by linarith, ?_⟩
          rw [abs_mul, abs_two]; linarith
        · simp only [mul_zero, abs_zero]; constructor <;> linarith
    · have hcost : jointCost s = 1 + max 0 (jointRho s) := by
        have h1' : ¬ s % 4 = 1 := by omega
        unfold jointCost; simp [h2, h1']
      have h4 : 4 ∣ K := (dvd_mul_right 4 2).trans h8
      have hi : IsPrimitiveRoot (ω ^ (K / 4)) 4 := hω.pow hK (Nat.div_mul_cancel h4).symm
      have hi2 : (ω ^ (K / 4)) ^ 2 = -1 :=
        (hi.pow (by norm_num) (show 4 = 2 * 2 by norm_num)).eq_neg_one_of_two_right
      have hi8 : (ω ^ (K / 4)) ^ 8 = 1 := by
        rw [show 8 = 4 * 2 by norm_num, pow_mul, hi.pow_eq_one, one_pow]
      refine finish _ _ (root_mem_rootSpan hi8) (profile_i ω K hi2) ?_ ?_
      · rw [mul_pow, hi2, hGsq, hssP, ZMod.χ₄_nat_three_mod_four h3]; push_cast; ring
      · intro v hv
        rw [hcost, hv]
        have hm1 := le_max_left 0 (jointRho s)
        have hm2 := le_max_right 0 (jointRho s)
        refine ⟨by linarith, ?_⟩
        rw [abs_mul, abs_neg, abs_one, mul_one]; linarith

end EvenCert

end AutoTQFT
