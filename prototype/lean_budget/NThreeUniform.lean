import PointedN4
import PellExclusion

/-!
# `N = 3` is excluded for every `k ≥ 3`

With `κ = 3k`, `κ² + 4N = 3(3k² + 4) = f² s`, `s` squarefree:

* `3 ∣ s` and `s / 3 ≡ 1 (mod 3)`, `5 ∤ s` (congruences modulo `9` and `5`), so either `s` has a
  prime factor `p ≥ 11` or `s ∈ {3, 21}` (`squarefreePart_N3_cases`);
* a prime factor `p ≥ 11` gives `H(s)² ≥ 9 s` (`sqrtCost_sq_ge_nine_mul`), and then the first-moment
  criterion (`no_sphericalRealization_of_firstMoment`) holds for every `k ≥ 3`;
* `s = 3` is the Pell family `f² = 3k² + 4` (`no_sphericalRealization_N3_pell`, `k ≥ 5`; `k = 3, 4`
  do not have `s = 3`);
* `s = 21`: one bound-form certificate (for odd `N` the aggregate indicator is `t₂ = 1`) excludes
  every `k`.

**Theorem** (`no_sphericalRealization_N3`). No spherical realization of a rank-one extension with
irrational `d_X` has `N = 3` and `κ = 3k` with `k ≥ 3`.
-/

namespace AutoTQFT

open Finset EvenCert EvenCert.PairCert

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

theorem sq_mod_nine (f : ℕ) : f ^ 2 % 9 = 0 ∨ f ^ 2 % 9 = 1 ∨ f ^ 2 % 9 = 4 ∨ f ^ 2 % 9 = 7 := by
  have h := Nat.mod_lt f (show 0 < 9 by norm_num)
  have hm : f ^ 2 % 9 = (f % 9) ^ 2 % 9 := Nat.pow_mod f 2 9
  interval_cases hf : f % 9 <;> omega

theorem sq_mod_five (k : ℕ) : k ^ 2 % 5 = 0 ∨ k ^ 2 % 5 = 1 ∨ k ^ 2 % 5 = 4 := by
  have h := Nat.mod_lt k (show 0 < 5 by norm_num)
  have hm : k ^ 2 % 5 = (k % 5) ^ 2 % 5 := Nat.pow_mod k 2 5
  interval_cases hf : k % 5 <;> omega

/-- The squarefree part of `3(3k² + 4)` is `3`, `21` or has a prime factor `≥ 11`. -/
theorem squarefreePart_N3_cases {k f s : ℕ} (hdisc : (3 * k) ^ 2 + 4 * 3 = f ^ 2 * s)
    (hs : Squarefree s) : s = 3 ∨ s = 21 ∨ ∃ p ∈ s.primeFactors, 11 ≤ p := by
  by_cases hbig : ∃ p ∈ s.primeFactors, 11 ≤ p
  · exact Or.inr (Or.inr hbig)
  push Not at hbig
  have hd' : f ^ 2 * s = 9 * k ^ 2 + 12 := by rw [← hdisc]; ring
  have h5 : ¬ 5 ∣ s := by
    rintro ⟨u, rfl⟩
    have := sq_mod_five k
    have : (9 * k ^ 2 + 12) % 5 = 0 := by rw [← hd']; rw [Nat.mul_mod]; simp [Nat.mul_mod_right]
    omega
  have hsub : s.primeFactors ⊆ {2, 3, 7} := by
    intro p hp
    have hpp := Nat.prime_of_mem_primeFactors hp
    have hps := Nat.dvd_of_mem_primeFactors hp
    have h11 := hbig p hp
    have h2 := hpp.two_le
    simp only [Finset.mem_insert, Finset.mem_singleton]
    interval_cases p
    · left; rfl
    · right; left; rfl
    · exact absurd hpp (by norm_num)
    · exact absurd hps h5
    · exact absurd hpp (by norm_num)
    · right; right; rfl
    · exact absurd hpp (by norm_num)
    · exact absurd hpp (by norm_num)
    · exact absurd hpp (by norm_num)
  have hdvd : s ∣ 42 := by
    rw [← Nat.prod_primeFactors_of_squarefree hs]
    have : (∏ p ∈ ({2, 3, 7} : Finset ℕ), p) = 42 := by decide
    rw [← this]
    exact Finset.prod_dvd_prod_of_subset _ _ _ hsub
  have hle : s ≤ 42 := Nat.le_of_dvd (by norm_num) hdvd
  have h9 := sq_mod_nine f
  interval_cases s <;>
    first
    | (left; rfl)
    | (right; left; rfl)
    | (exfalso; omega)

theorem n3_ineq_fm {k f H s : ℚ} (hk : 3 ≤ k) (hf : 0 ≤ f) (hH : 0 ≤ H)
    (hd : f ^ 2 * s = 9 * k ^ 2 + 12) (hHs : 9 * s ≤ H ^ 2) :
    12 + 8 * k ^ 2 < H * k * f := by
  have hHf2 : 9 * (9 * k ^ 2 + 12) ≤ (H * f) ^ 2 := by
    rw [mul_pow, ← hd]
    nlinarith [sq_nonneg f]
  have hpoly : (12 + 8 * k ^ 2) ^ 2 < (H * k * f) ^ 2 := by
    have hq : (12 + 8 * k ^ 2) ^ 2 < 9 * (9 * k ^ 2 + 12) * k ^ 2 := by
      nlinarith [mul_nonneg (by linarith : (0 : ℚ) ≤ k - 3) (by linarith : (0 : ℚ) ≤ k),
        mul_nonneg (mul_nonneg (by linarith : (0 : ℚ) ≤ k - 3) (by linarith : (0 : ℚ) ≤ k))
          (mul_nonneg (by linarith : (0 : ℚ) ≤ k) (by linarith : (0 : ℚ) ≤ k))]
    have : 9 * (9 * k ^ 2 + 12) * k ^ 2 ≤ (H * f) ^ 2 * k ^ 2 :=
      mul_le_mul_of_nonneg_right hHf2 (sq_nonneg _)
    nlinarith
  have := lt_of_pow_lt_pow_left₀ 2 (mul_nonneg (mul_nonneg hH (by linarith)) hf) hpoly
  linarith

theorem n3_ineq_s21 {k f : ℚ} (hk : 3 ≤ k) (hf : 0 ≤ f) (hd : f ^ 2 * 21 = 9 * k ^ 2 + 12) :
    6 + 3 * k ^ 2 < f * (6 * k - 1) := by
  have ha : 0 ≤ 6 * k - 1 := by linarith
  have hpoly : (6 + 3 * k ^ 2) ^ 2 < (f * (6 * k - 1)) ^ 2 := by
    rw [mul_pow]
    have hf2 : f ^ 2 = (9 * k ^ 2 + 12) / 21 := by linarith
    rw [hf2]
    nlinarith [mul_nonneg (by linarith : (0 : ℚ) ≤ k - 3) (by linarith : (0 : ℚ) ≤ k),
      mul_nonneg (mul_nonneg (by linarith : (0 : ℚ) ≤ k - 3) (by linarith : (0 : ℚ) ≤ k))
        (mul_nonneg (by linarith : (0 : ℚ) ≤ k) (by linarith : (0 : ℚ) ≤ k)),
      mul_nonneg (mul_nonneg (by linarith : (0 : ℚ) ≤ k - 3) (by linarith : (0 : ℚ) ≤ k))
        (by linarith : (0 : ℚ) ≤ k)]
  exact lt_of_pow_lt_pow_left₀ 2 (mul_nonneg hf ha) hpoly

/-- `s = 21`: `w = 1`, Gauss primes `3, 7`. -/
def EvenCert.PairCert.certsN3S21 : List Q4 := [(-1, -13/21, -1, 1/21), (-1, 13/21, -1, -1/21)]

theorem primes_ge_five' : ∀ q : ℕ, q.Prime → q ≠ 2 → q ∉ [3, 7] → 4 + 1 ≤ q := by
  intro q hq h2 h37
  have h3 : q ≠ 3 := fun h => h37 (by simp [h])
  have := hq.two_le
  by_contra hlt
  interval_cases q
  · exact h2 rfl
  · exact h3 rfl
  · exact absurd hq (by norm_num)

/-- **`N = 3` is excluded for every `k ≥ 3`.** -/
theorem no_sphericalRealization_N3 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) {k : ℕ}
    (hN : R.rankOneN X = 3) (hκ : R.rankOneKappa X = 3 * k) (hk : 3 ≤ k) : False := by
  classical
  obtain ⟨f, s, hfs, hs⟩ := exists_sq_mul_squarefree ((3 * k) ^ 2 + 4 * 3)
  have hdisc : (3 * k) ^ 2 + 4 * 3 = f ^ 2 * s := hfs.symm
  have hkq : (3 : ℚ) ≤ k := by exact_mod_cast hk
  have hf0 : (0 : ℚ) ≤ f := Nat.cast_nonneg f
  rcases squarefreePart_N3_cases hdisc hs with rfl | rfl | ⟨p, hp, hp11⟩
  · -- `s = 3`: the Pell family
    have hpell : f ^ 2 = 3 * k ^ 2 + 4 := by
      have : f ^ 2 * 3 = 3 * (3 * k ^ 2 + 4) := by rw [← hdisc]; ring
      linarith
    have hk5 : 5 ≤ k := by
      by_contra hlt
      have hf : f ≤ 8 := by nlinarith
      interval_cases k <;> interval_cases f <;> omega
    exact no_sphericalRealization_N3_pell E F X h hirr hN hκ hpell hk5
  · -- `s = 21`
    obtain ⟨D⟩ := E.centreDataEven_nonempty h (E.dimS_not_rational F h hirr)
    have hdq : (f : ℚ) ^ 2 * 21 = 9 * (k : ℚ) ^ 2 + 12 := by
      have : f ^ 2 * 21 = 9 * k ^ 2 + 12 := by rw [← hdisc]; ring
      exact_mod_cast this
    have hkey := n3_ineq_s21 hkq hf0 hdq
    refine (isEmpty_centreDataEven_of_pairCertBound E F X h hirr (N := 3) (k := k) (f := f)
      (s := 21) (B := 4) .one [3, 7] certsN3S21 hN hκ hdisc (by simp; norm_num) (by decide)
      (by decide) (by norm_num) primes_ge_five' (by decide +kernel) ?_).false D
    intro ε ν t hε hν _ hadm
    have ht : t = 1 := by simpa [tAdmissible] using hadm
    subst ht
    have hνq : (-1 : ℚ) ≤ ν := by rcases hν with rfl | rfl <;> norm_num
    rcases hε with rfl | rfl
    · refine ⟨_, List.mem_cons_self .., ?_⟩
      simp only [massW, certVal]
      push_cast
      nlinarith
    · refine ⟨_, List.mem_cons_of_mem _ (List.mem_cons_self ..), ?_⟩
      simp only [massW, certVal]
      push_cast
      nlinarith
  · -- a prime factor `p ≥ 11`: the first-moment criterion
    have hs1 : 1 < s := by
      have := Nat.le_of_dvd (Nat.pos_of_ne_zero (Nat.mem_primeFactors.mp hp).2.2)
        (Nat.dvd_of_mem_primeFactors hp)
      omega
    have h9 := sqrtCost_sq_ge_nine_mul hs hp hp11
    have h9q : 9 * (s : ℚ) ≤ (sqrtCost s : ℚ) ^ 2 := by exact_mod_cast h9
    have hdq : (f : ℚ) ^ 2 * s = 9 * (k : ℚ) ^ 2 + 12 := by
      have : f ^ 2 * s = 9 * k ^ 2 + 12 := by rw [← hdisc]; ring
      exact_mod_cast this
    have key := n3_ineq_fm hkq hf0 (Nat.cast_nonneg _) hdq h9q
    refine no_sphericalRealization_of_firstMoment E F X h hirr s f hs hs1
      (by rw [hN, hκ]; exact hdisc) ?_
    rw [hN, hκ]
    have : ((4 * 3 ^ 3 + (3 ^ 2 - 1) * (3 * k) ^ 2 : ℕ) : ℚ) <
        ((sqrtCost s * (3 * k) * f * 3 : ℕ) : ℚ) := by
      push_cast
      nlinarith
    exact_mod_cast this

end AutoTQFT
