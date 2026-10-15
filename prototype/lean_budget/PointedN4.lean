import PointedUniform
import PairExclusion
import FirstMomentInstances

/-!
# `N = 4` is excluded for every `k ≥ 3`

For `N = 4` the integral part of a rank-one extension is pointed
(`pointed_of_rankOneN_le_four`), so `t₂ = #{self-dual c ≠ X} ∈ {2, 4}`
(`two_le_card_selfDual_of_pointed`). With `κ = 4k`, `κ² + 4N = 16(k² + 1) = f² s`, `s` squarefree:

* every odd prime of `s` divides `k² + 1`, so it is neither `3` nor `7`;
* if `s` has a prime factor `p ≥ 11`, then `H(s)² ≥ 9 s` (`sqrtCost_sq_ge_nine_mul`) and the
  `t₂`-moment criterion (`false_of_tMoment`, `t₀ = 2`) applies for every `k ≥ 3`;
* otherwise `s ∈ {2, 5, 10}`, and one bound-form certificate per value of `s` (checked by the
  kernel on the finitely many local coordinate tuples; every other prime contributes a factor
  `|τ| ≤ 1/2`) excludes all `k` at once (`false_of_pairCertBound_pred`).

**Theorem** (`no_sphericalRealization_N4`). No spherical realization of a rank-one extension with
irrational `d_X` has `N = 4` and `κ = 4k` with `k ≥ 3`.

No value of `k` is enumerated: the three certificate inequalities and the Gauss inequality are
proved as polynomial inequalities in `k`, for all `k`.
-/

namespace AutoTQFT

open Finset EvenCert EvenCert.PairCert

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- **Bound-form certificate exclusion with a constraint on `t₂`.** As
`isEmpty_centreDataEven_of_pairCertBound`, for a given `D`, with the branch check only on the
values of `t₂` satisfying a predicate `P` that `D` is known to satisfy. -/
theorem false_of_pairCertBound_pred (E : SphericalRealization R) (F : FPDim R)
    (X : ι) (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) (D : CentreDataEven E X)
    {N k f s B : ℕ} (w : TwoPart) (Pg : List ℕ) (certs : List Q4) (P : ℤ → Prop)
    (hN : R.rankOneN X = N) (hκ : R.rankOneKappa X = N * k)
    (hdisc : (N * k) ^ 2 + 4 * N = f ^ 2 * s)
    (hPg0 : ∀ p ∈ Pg, p.Prime ∧ p ≠ 2) (hnd : Pg.Nodup)
    (hsg : w.sq * chi4 Pg.prod * (Pg.prod : ℤ) = s) (hB0 : 0 < B)
    (hB : ∀ q : ℕ, q.Prime → q ≠ 2 → q ∉ Pg → B + 1 ≤ q)
    (hloc : localCheckB certs (profL w Pg []) B = true)
    (hP : ∀ t : ℤ, (t : ℂ) = D.t 2 → P t)
    (hbr : ∀ ε ν t : ℤ, (ε = 1 ∨ ε = -1) → (ν = 1 ∨ ν = -1) → |t| ≤ N →
      tAdmissible N t = true → P t → ∃ y ∈ certs, massW N k < certVal k f s y ε ν t) :
    False := by
  refine false_of_coordBound_pred E F X h hirr D w Pg certs P hN hκ hdisc hPg0 hsg ?_ hP hbr
  intro L _ _ ω K hK hω hCK y hy ξ M hM hξ _
  have h16 : 16 ∣ K := (dvd_mul_right 16 _).trans hCK
  have hPg : ∀ p ∈ Pg, p.Prime ∧ p ≠ 2 ∧ p ∣ K := fun p hp =>
    ⟨(hPg0 p hp).1, (hPg0 p hp).2, ((List.dvd_prod hp).trans (dvd_mul_left _ 16)).trans hCK⟩
  obtain ⟨c, hc, τ, hτ, he⟩ := coords_eq_smul_of_bound hK hω h16 w Pg hPg hnd hB0 hB hM hξ
  have hc' : c ∈ profL w Pg [] := by simpa [profL] using hc
  obtain ⟨h1, h2⟩ := localCheckB_spec hloc hy hc'
  rw [he, evalF_smul4]
  rcases hτ with rfl | hτ
  · rw [one_mul]; exact h1
  · have hBpos : (0 : ℚ) < B := by exact_mod_cast hB0
    calc τ * evalF y c ≤ |τ * evalF y c| := le_abs_self _
      _ = |τ| * |evalF y c| := abs_mul _ _
      _ ≤ 1 / B * B := mul_le_mul hτ h2 (abs_nonneg _) (by positivity)
      _ = 1 := by field_simp

/-! ### Arithmetic of `H(s) = sqrtCost s` -/

theorem sqrtCost_eq_prod (s : ℕ) :
    sqrtCost s = ∏ p ∈ s.primeFactors, (if p = 2 then 2 else p - 1) := rfl

/-- `s ≤ H(s)²` for squarefree `s`. -/
theorem le_sqrtCost_sq {s : ℕ} (hs : Squarefree s) : s ≤ sqrtCost s ^ 2 := by
  conv_lhs => rw [← Nat.prod_primeFactors_of_squarefree hs]
  rw [sqrtCost_eq_prod, ← Finset.prod_pow]
  apply Finset.prod_le_prod
  intro p hp
  have hpp := Nat.prime_of_mem_primeFactors hp
  have h2 := hpp.two_le
  split_ifs with hp2
  · subst hp2; norm_num
  · have h3 : 3 ≤ p := by omega
    obtain ⟨q, rfl⟩ : ∃ q, p = q + 3 := ⟨p - 3, by omega⟩
    rw [show q + 3 - 1 = q + 2 by omega]
    nlinarith

/-- `H(s)² ≥ 9 s` for squarefree `s` with a prime factor `p ≥ 11`. -/
theorem sqrtCost_sq_ge_nine_mul {s p : ℕ} (hs : Squarefree s) (hp : p ∈ s.primeFactors)
    (hp11 : 11 ≤ p) : 9 * s ≤ sqrtCost s ^ 2 := by
  have hpp := Nat.prime_of_mem_primeFactors hp
  have hps : p ∣ s := Nat.dvd_of_mem_primeFactors hp
  obtain ⟨m, rfl⟩ := hps
  have hs0 : p * m ≠ 0 := (Nat.mem_primeFactors.mp hp).2.2
  have hm0 : m ≠ 0 := by rintro rfl; simp at hs0
  have hcop : Nat.Coprime p m := by
    refine hpp.coprime_iff_not_dvd.mpr fun hpm => ?_
    obtain ⟨r, rfl⟩ := hpm
    have := hs p ⟨r, by ring⟩
    exact hpp.one_lt.ne' (Nat.isUnit_iff.mp this)
  have hmsq : Squarefree m := hs.of_mul_right
  rw [sqrtCost_mul hpp.ne_zero hm0 hcop, sqrtCost_prime hpp]
  split_ifs with hp2
  · omega
  have hm := le_sqrtCost_sq hmsq
  obtain ⟨q, rfl⟩ : ∃ q, p = q + 11 := ⟨p - 11, by omega⟩
  rw [show q + 11 - 1 = q + 10 by omega, mul_pow]
  have h1 : 9 * (q + 11) ≤ (q + 10) ^ 2 := by nlinarith
  calc 9 * ((q + 11) * m) = (9 * (q + 11)) * m := by ring
    _ ≤ (q + 10) ^ 2 * sqrtCost m ^ 2 := Nat.mul_le_mul h1 hm

/-- An odd prime factor of a squarefree part of `16(k² + 1)` is neither `3` nor `7`. -/
theorem prime_ne_three_seven_of_dvd {k f s p : ℕ} (hdisc : 16 * (k ^ 2 + 1) = f ^ 2 * s)
    (hp : p ∣ s) (hp' : p = 3 ∨ p = 7) : False := by
  have hdvd : p ∣ 16 * (k ^ 2 + 1) := hdisc ▸ dvd_mul_of_dvd_right hp _
  rcases hp' with rfl | rfl
  · have : 3 ∣ k ^ 2 + 1 := (Nat.Coprime.dvd_mul_left (by norm_num)).mp hdvd
    have h := Nat.mod_lt k (show 0 < 3 by norm_num)
    have hm : (k ^ 2 + 1) % 3 = ((k % 3) ^ 2 + 1) % 3 := by simp [Nat.add_mod, Nat.pow_mod]
    interval_cases hk : k % 3 <;> omega
  · have : 7 ∣ k ^ 2 + 1 := (Nat.Coprime.dvd_mul_left (by norm_num)).mp hdvd
    have h := Nat.mod_lt k (show 0 < 7 by norm_num)
    have hm : (k ^ 2 + 1) % 7 = ((k % 7) ^ 2 + 1) % 7 := by simp [Nat.add_mod, Nat.pow_mod]
    interval_cases hk : k % 7 <;> omega

/-- The squarefree part of `16(k² + 1)` is `2`, `5`, `10` or has a prime factor `≥ 11`. -/
theorem squarefreePart_N4_cases {k f s : ℕ} (hk : 2 ≤ k) (hdisc : 16 * (k ^ 2 + 1) = f ^ 2 * s)
    (hs : Squarefree s) :
    s = 2 ∨ s = 5 ∨ s = 10 ∨ ∃ p ∈ s.primeFactors, 11 ≤ p := by
  by_cases hbig : ∃ p ∈ s.primeFactors, 11 ≤ p
  · exact Or.inr (Or.inr (Or.inr hbig))
  push Not at hbig
  have hsub : s.primeFactors ⊆ {2, 5} := by
    intro p hp
    have hpp := Nat.prime_of_mem_primeFactors hp
    have hps := Nat.dvd_of_mem_primeFactors hp
    have h11 := hbig p hp
    have h2 := hpp.two_le
    simp only [Finset.mem_insert, Finset.mem_singleton]
    interval_cases p
    · left; rfl
    · exact (prime_ne_three_seven_of_dvd hdisc hps (Or.inl rfl)).elim
    · exact absurd hpp (by norm_num)
    · right; rfl
    · exact absurd hpp (by norm_num)
    · exact (prime_ne_three_seven_of_dvd hdisc hps (Or.inr rfl)).elim
    · exact absurd hpp (by norm_num)
    · exact absurd hpp (by norm_num)
    · exact absurd hpp (by norm_num)
  have hdvd : s ∣ 10 := by
    rw [← Nat.prod_primeFactors_of_squarefree hs]
    have : (∏ p ∈ ({2, 5} : Finset ℕ), p) = 10 := by decide
    rw [← this]
    exact Finset.prod_dvd_prod_of_subset _ _ _ hsub
  have hs1 : s ≠ 1 := by
    rintro rfl
    have h1 : 4 * k < f := by nlinarith
    have h2 : f < 4 * k + 1 := by nlinarith
    omega
  have hle : s ≤ 10 := Nat.le_of_dvd (by norm_num) hdvd
  interval_cases s <;> simp_all

/-! ### The three certificate inequalities and the Gauss inequality -/

theorem n4_ineq_s2 {k f : ℚ} (hk : 4 ≤ k) (hf : 0 ≤ f) (hd : f ^ 2 * 2 = 16 * k ^ 2 + 16) :
    8 + 15 * k ^ 2 / 2 < k ^ 2 + f * (3 * k - 2) := by
  have ha : 0 ≤ 3 * k - 2 := by linarith
  have hpoly : (8 + 13 * k ^ 2 / 2) ^ 2 < (f * (3 * k - 2)) ^ 2 := by
    rw [mul_pow]
    have hf2 : f ^ 2 = 8 * k ^ 2 + 8 := by linarith
    rw [hf2]
    nlinarith [mul_nonneg (by linarith : (0 : ℚ) ≤ k - 4) (by linarith : (0 : ℚ) ≤ k),
      mul_nonneg (mul_nonneg (by linarith : (0 : ℚ) ≤ k - 4) (by linarith : (0 : ℚ) ≤ k))
        (mul_nonneg (by linarith : (0 : ℚ) ≤ k) (by linarith : (0 : ℚ) ≤ k)),
      mul_nonneg (mul_nonneg (by linarith : (0 : ℚ) ≤ k - 4) (by linarith : (0 : ℚ) ≤ k))
        (by linarith : (0 : ℚ) ≤ k)]
  have := lt_of_pow_lt_pow_left₀ 2 (mul_nonneg hf ha) hpoly
  linarith

theorem n4_ineq_s5 {k f : ℚ} (hk : 7 ≤ k) (hf : 0 ≤ f) (hd : f ^ 2 * 5 = 16 * k ^ 2 + 16) :
    8 + 15 * k ^ 2 / 2 < k ^ 2 + f * (17 * k / 4 - 7 / 2) := by
  have ha : 0 ≤ 17 * k / 4 - 7 / 2 := by linarith
  have hpoly : (8 + 13 * k ^ 2 / 2) ^ 2 < (f * (17 * k / 4 - 7 / 2)) ^ 2 := by
    rw [mul_pow]
    have hf2 : f ^ 2 = (16 * k ^ 2 + 16) / 5 := by linarith
    rw [hf2]
    nlinarith [mul_nonneg (by linarith : (0 : ℚ) ≤ k - 7) (by linarith : (0 : ℚ) ≤ k),
      mul_nonneg (mul_nonneg (by linarith : (0 : ℚ) ≤ k - 7) (by linarith : (0 : ℚ) ≤ k))
        (mul_nonneg (by linarith : (0 : ℚ) ≤ k) (by linarith : (0 : ℚ) ≤ k)),
      mul_nonneg (mul_nonneg (by linarith : (0 : ℚ) ≤ k - 7) (by linarith : (0 : ℚ) ≤ k))
        (by linarith : (0 : ℚ) ≤ k)]
  have := lt_of_pow_lt_pow_left₀ 2 (mul_nonneg hf ha) hpoly
  linarith

theorem n4_ineq_s10 {k f : ℚ} (hk : 3 ≤ k) (hf : 0 ≤ f) (hd : f ^ 2 * 10 = 16 * k ^ 2 + 16) :
    8 + 15 * k ^ 2 / 2 < k ^ 2 + f * (12 * k - 8) := by
  have ha : 0 ≤ 12 * k - 8 := by linarith
  have hpoly : (8 + 13 * k ^ 2 / 2) ^ 2 < (f * (12 * k - 8)) ^ 2 := by
    rw [mul_pow]
    have hf2 : f ^ 2 = (16 * k ^ 2 + 16) / 10 := by linarith
    rw [hf2]
    nlinarith [mul_nonneg (by linarith : (0 : ℚ) ≤ k - 3) (by linarith : (0 : ℚ) ≤ k),
      mul_nonneg (mul_nonneg (by linarith : (0 : ℚ) ≤ k - 3) (by linarith : (0 : ℚ) ≤ k))
        (mul_nonneg (by linarith : (0 : ℚ) ≤ k) (by linarith : (0 : ℚ) ≤ k)),
      mul_nonneg (mul_nonneg (by linarith : (0 : ℚ) ≤ k - 3) (by linarith : (0 : ℚ) ≤ k))
        (by linarith : (0 : ℚ) ≤ k)]
  have := lt_of_pow_lt_pow_left₀ 2 (mul_nonneg hf ha) hpoly
  linarith

theorem n4_ineq_gauss {k f H s : ℚ} (hk : 3 ≤ k) (hf : 0 ≤ f) (hH : 0 ≤ H)
    (hd : f ^ 2 * s = 16 * k ^ 2 + 16) (hHs : 9 * s ≤ H ^ 2) :
    4 * 4 + (4 ^ 2 - 1) * k ^ 2 < H * f * (k * 2 - 2) := by
  have ha : 0 ≤ k * 2 - 2 := by linarith
  have hHf2 : 9 * (16 * k ^ 2 + 16) ≤ (H * f) ^ 2 := by
    rw [mul_pow, ← hd]
    nlinarith [sq_nonneg f]
  have hpoly : (16 + 15 * k ^ 2) ^ 2 < (H * f * (k * 2 - 2)) ^ 2 := by
    rw [mul_pow]
    have hq : (16 + 15 * k ^ 2) ^ 2 < 9 * (16 * k ^ 2 + 16) * (k * 2 - 2) ^ 2 := by
      nlinarith [mul_nonneg (by linarith : (0 : ℚ) ≤ k - 3) (by linarith : (0 : ℚ) ≤ k),
        mul_nonneg (mul_nonneg (by linarith : (0 : ℚ) ≤ k - 3) (by linarith : (0 : ℚ) ≤ k))
          (mul_nonneg (by linarith : (0 : ℚ) ≤ k) (by linarith : (0 : ℚ) ≤ k)),
        mul_nonneg (mul_nonneg (by linarith : (0 : ℚ) ≤ k - 3) (by linarith : (0 : ℚ) ≤ k))
          (by linarith : (0 : ℚ) ≤ k)]
    have : 9 * (16 * k ^ 2 + 16) * (k * 2 - 2) ^ 2 ≤ (H * f) ^ 2 * (k * 2 - 2) ^ 2 :=
      mul_le_mul_of_nonneg_right hHf2 (sq_nonneg _)
    linarith
  have := lt_of_pow_lt_pow_left₀ 2 (mul_nonneg (mul_nonneg hH hf) ha) hpoly
  linarith

/-! ### The certificates -/

/-- `s = 2`: `w = √2`, no odd Gauss primes. -/
def EvenCert.PairCert.certsN4S2 : List Q4 := [(-3/2, -1, -1/2, -1), (-3/2, 1, -1/2, 1)]

/-- `s = 5`: `w = 1`, Gauss prime `5`. -/
def EvenCert.PairCert.certsN4S5 : List Q4 :=
  [(-3/2, -3/10, -1/2, -7/10), (-3/2, 3/10, -1/2, 7/10)]

/-- `s = 10`: `w = √2`, Gauss prime `5`. -/
def EvenCert.PairCert.certsN4S10 : List Q4 :=
  [(-3/2, -4/5, -1/2, -4/5), (-3/2, 4/5, -1/2, 4/5)]

theorem odd_primes_ge_three : ∀ q : ℕ, q.Prime → q ≠ 2 → q ∉ ([] : List ℕ) → 2 + 1 ≤ q := by
  intro q hq h2 _
  have := hq.two_le
  omega

theorem odd_primes_ge_three' : ∀ q : ℕ, q.Prime → q ≠ 2 → q ∉ [5] → 2 + 1 ≤ q := by
  intro q hq h2 _
  have := hq.two_le
  omega

/-- **`N = 4` is excluded for every `k ≥ 3`.** No spherical realization of a rank-one extension
with irrational `d_X` has `rankOneN X = 4` and `rankOneKappa X = 4 k` with `k ≥ 3`. -/
theorem no_sphericalRealization_N4 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) {k : ℕ}
    (hN : R.rankOneN X = 4) (hκ : R.rankOneKappa X = 4 * k) (hk : 3 ≤ k) : False := by
  classical
  obtain ⟨f, s, hfs, hs⟩ := exists_sq_mul_squarefree ((4 * k) ^ 2 + 4 * 4)
  have hdisc : (4 * k) ^ 2 + 4 * 4 = f ^ 2 * s := hfs.symm
  have hdisc' : 16 * (k ^ 2 + 1) = f ^ 2 * s := by rw [← hdisc]; ring
  have hpt := h.pointed_of_rankOneN_le_four (by rw [hN])
  obtain ⟨D, hDν, -, -⟩ := E.centreDataEven_exists_fs h (E.dimS_not_rational F h hirr)
    (c := f) (s := s) (by rw [hN, hκ]; exact hdisc) hs
  have hP : ∀ t : ℤ, (t : ℂ) = D.t 2 → 2 ≤ t := by
    intro t ht
    have h2 := E.two_le_card_selfDual_of_pointed h D hDν hpt (by rw [hN]; decide)
    rw [E.t_two_eq_card_of_pointed h D hDν hpt] at ht
    have : t = (((univ.erase X).filter fun c => R.dual c = c).card : ℤ) := by exact_mod_cast ht
    omega
  have hkq : (3 : ℚ) ≤ k := by exact_mod_cast hk
  have hf0 : (0 : ℚ) ≤ f := Nat.cast_nonneg f
  -- the common shape of the branch values
  have branch : ∀ (y : Q4) (b c : ℚ) (ε ν t : ℤ), (ε = 1 ∨ ε = -1) → (ν = 1 ∨ ν = -1) →
      2 ≤ t → 0 ≤ c → y.1 + y.2.2.1 = -2 → y.2.1 = -ε * b → y.2.2.2 = -ε * c →
      8 + 15 * (k : ℚ) ^ 2 / 2 < (k : ℚ) ^ 2 + (s : ℚ) * f * (b * k / 2 + c * (k - 1)) →
      massW 4 k < certVal k f s y ε ν t := by
    intro y b c ε ν t hε hν ht hc hy13 hy2 hy4 hval
    obtain ⟨y1, y2, y3, y4⟩ := y
    simp only at hy13 hy2 hy4
    have hε2 : (ε : ℚ) * ε = 1 := by rcases hε with rfl | rfl <;> norm_num
    have hνq : (ν : ℚ) ≤ 1 := by rcases hν with rfl | rfl <;> norm_num
    have htq : (2 : ℚ) ≤ t := by exact_mod_cast ht
    have hs0 : (0 : ℚ) ≤ s := Nat.cast_nonneg s
    have hsf : 0 ≤ (s : ℚ) * f * c := by positivity
    have hm : (s : ℚ) * f * c * (k - 1) ≤ (s : ℚ) * f * c * ((k : ℚ) * t / 2 - ν) := by
      apply mul_le_mul_of_nonneg_left _ hsf
      nlinarith
    simp only [massW, certVal]
    rw [hy2, hy4]
    have e : y1 * (-(k : ℚ) ^ 2 / 2) + -(ε : ℚ) * b * (-((ε : ℚ) * f * k * s) / 2) +
        y3 * (-(k : ℚ) ^ 2 / 2) + -(ε : ℚ) * c * ((ε : ℚ) * f * s * ((ν : ℚ) - k * t / 2)) =
        -(y1 + y3) * (k : ℚ) ^ 2 / 2 + ((ε : ℚ) * ε) * ((s : ℚ) * f * b * k / 2) +
          ((ε : ℚ) * ε) * ((s : ℚ) * f * c * ((k : ℚ) * t / 2 - ν)) := by ring
    push_cast
    rw [e, hy13, hε2]
    nlinarith
  rcases squarefreePart_N4_cases (by omega) hdisc' hs with rfl | rfl | rfl | ⟨p, hp, hp11⟩
  · -- `s = 2`
    have hk4 : 4 ≤ k := by
      by_contra hlt
      have hk3 : k = 3 := by omega
      subst hk3
      have hf9 : f ≤ 9 := by nlinarith
      interval_cases f <;> omega
    have hdq : (f : ℚ) ^ 2 * 2 = 16 * (k : ℚ) ^ 2 + 16 := by
      have : f ^ 2 * 2 = 16 * k ^ 2 + 16 := by rw [← hdisc']; ring
      exact_mod_cast this
    have hkey := n4_ineq_s2 (k := (k : ℚ)) (by exact_mod_cast hk4) hf0 hdq
    refine false_of_pairCertBound_pred E F X h hirr D (N := 4) (B := 2) .r2 [] certsN4S2
      (fun t => 2 ≤ t) hN hκ hdisc (by simp) (by simp) (by decide) (by norm_num)
      odd_primes_ge_three (by decide +kernel) hP ?_
    intro ε ν t hε hν _ _ ht
    rcases hε with rfl | rfl
    · refine ⟨_, List.mem_cons_self .., branch _ 1 1 1 ν t (Or.inl rfl) hν ht (by norm_num)
        (by norm_num) (by norm_num) (by norm_num) ?_⟩
      push_cast; nlinarith
    · refine ⟨_, List.mem_cons_of_mem _ (List.mem_cons_self ..), branch _ 1 1 (-1) ν t
        (Or.inr rfl) hν ht (by norm_num) (by norm_num) (by norm_num) (by norm_num) ?_⟩
      push_cast; nlinarith
  · -- `s = 5`
    have hk7 : 7 ≤ k := by
      by_contra hlt
      have hf : f ≤ 11 := by nlinarith
      interval_cases k <;> interval_cases f <;> omega
    have hdq : (f : ℚ) ^ 2 * 5 = 16 * (k : ℚ) ^ 2 + 16 := by
      have : f ^ 2 * 5 = 16 * k ^ 2 + 16 := by rw [← hdisc']; ring
      exact_mod_cast this
    have hkey := n4_ineq_s5 (k := (k : ℚ)) (by exact_mod_cast hk7) hf0 hdq
    refine false_of_pairCertBound_pred E F X h hirr D (N := 4) (B := 2) .one [5] certsN4S5
      (fun t => 2 ≤ t) hN hκ hdisc (by simp; norm_num) (by simp) (by decide) (by norm_num)
      odd_primes_ge_three' (by decide +kernel) hP ?_
    intro ε ν t hε hν _ _ ht
    rcases hε with rfl | rfl
    · refine ⟨_, List.mem_cons_self .., branch _ (3/10) (7/10) 1 ν t (Or.inl rfl) hν ht
        (by norm_num) (by norm_num) (by norm_num) (by norm_num) ?_⟩
      push_cast; nlinarith
    · refine ⟨_, List.mem_cons_of_mem _ (List.mem_cons_self ..), branch _ (3/10) (7/10) (-1)
        ν t (Or.inr rfl) hν ht (by norm_num) (by norm_num) (by norm_num) (by norm_num) ?_⟩
      push_cast; nlinarith
  · -- `s = 10`
    have hdq : (f : ℚ) ^ 2 * 10 = 16 * (k : ℚ) ^ 2 + 16 := by
      have : f ^ 2 * 10 = 16 * k ^ 2 + 16 := by rw [← hdisc']; ring
      exact_mod_cast this
    have hkey := n4_ineq_s10 hkq hf0 hdq
    refine false_of_pairCertBound_pred E F X h hirr D (N := 4) (B := 2) .r2 [5] certsN4S10
      (fun t => 2 ≤ t) hN hκ hdisc (by simp; norm_num) (by simp) (by decide) (by norm_num)
      odd_primes_ge_three' (by decide +kernel) hP ?_
    intro ε ν t hε hν _ _ ht
    rcases hε with rfl | rfl
    · refine ⟨_, List.mem_cons_self .., branch _ (4/5) (4/5) 1 ν t (Or.inl rfl) hν ht
        (by norm_num) (by norm_num) (by norm_num) (by norm_num) ?_⟩
      push_cast; nlinarith
    · refine ⟨_, List.mem_cons_of_mem _ (List.mem_cons_self ..), branch _ (4/5) (4/5) (-1)
        ν t (Or.inr rfl) hν ht (by norm_num) (by norm_num) (by norm_num) (by norm_num) ?_⟩
      push_cast; nlinarith
  · -- `s` has a prime factor `p ≥ 11`: the Gauss `t₂`-moment criterion
    have hs1 : 1 < s := by
      have := Nat.prime_of_mem_primeFactors hp
      have := Nat.le_of_dvd (Nat.pos_of_ne_zero (Nat.mem_primeFactors.mp hp).2.2)
        (Nat.dvd_of_mem_primeFactors hp)
      omega
    have h9 := sqrtCost_sq_ge_nine_mul hs hp hp11
    refine false_of_tMoment E F X h hirr D s f hs hs1 hN hκ hdisc 2 hP ?_
    have h9q : 9 * (s : ℚ) ≤ (sqrtCost s : ℚ) ^ 2 := by exact_mod_cast h9
    have hdq : (f : ℚ) ^ 2 * s = 16 * (k : ℚ) ^ 2 + 16 := by
      have : f ^ 2 * s = 16 * k ^ 2 + 16 := by rw [← hdisc']; ring
      exact_mod_cast this
    have := n4_ineq_gauss hkq hf0 (Nat.cast_nonneg _) hdq h9q
    push_cast at this ⊢
    linarith

end AutoTQFT
