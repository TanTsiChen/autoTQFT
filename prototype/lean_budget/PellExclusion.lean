import PairExclusion

/-!
# The Pell family `N = 3`, `s = 3`

For `N = 3` and `κ = 3k`, `κ² + 4N = 3 (3k² + 4)`, so the squarefree part of `κ² + 4N` is `3`
exactly when `f² = 3k² + 4` (the Pell family `k = 2, 8, 30, 112, 418, …`). These are the
`ℤ/3 + 3r` multiplicities `r = 8, 30, 112, …` that survive the first- and two-moment
criteria.

**Theorem** (`isEmpty_centreDataEven_N3_pell`). If `rankOneN X = 3`, `rankOneKappa X = 3k`,
`f² = 3k² + 4` and `k ≥ 5`, there are no even centre data. The proof is one uniform two-moment
certificate (`isEmpty_centreDataEven_of_pairCertBound`): the functionals
`(-1, ∓1, -1, ∓2/3)` in the coordinates `(T ξ, T (ξ g), T ξ², T (ξ² g))` with `g = i g₃` are
`≤ 1` on all roots of unity (a finite kernel check over the classes of `2` and `3`, with every
other prime `≥ 5`), and since `N` is odd the aggregate indicator is `t = 1`, where their value
`k² + 5fk/2 - 2fν` exceeds the mass `W = 6 + 4k²`.
-/

namespace AutoTQFT

open EvenCert EvenCert.PairCert

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- The two uniform functionals for `N = 3`, `s = 3`. -/
def EvenCert.PairCert.certsN3Pell : List Q4 := [(-1, -1, -1, -2/3), (-1, 1, -1, 2/3)]

theorem primes_ge_five : ∀ q : ℕ, q.Prime → q ≠ 2 → q ∉ [3] → 4 + 1 ≤ q := by
  intro q hq h2 h3
  have h3' : q ≠ 3 := fun h => h3 (by simp [h])
  have := hq.two_le
  by_contra hlt
  interval_cases q
  · exact h2 rfl
  · exact h3' rfl
  · exact absurd hq (by decide)

theorem pell_value {k f : ℚ} (hk : 5 ≤ k) (hf : 0 ≤ f) (hpell : f ^ 2 = 3 * k ^ 2 + 4) :
    3 * k ^ 2 + 6 < (5 * k / 2 - 2) * f := by
  have ha : 0 ≤ 5 * k / 2 - 2 := by linarith
  have hpoly : (3 * k ^ 2 + 6) ^ 2 < ((5 * k / 2 - 2) * f) ^ 2 := by
    rw [mul_pow, hpell]
    nlinarith [mul_pos (by linarith : (0 : ℚ) < k - 5 + 1) (by linarith : (0 : ℚ) < k),
      mul_nonneg (by linarith : (0 : ℚ) ≤ k - 5) (by linarith : (0 : ℚ) ≤ k),
      mul_nonneg (mul_nonneg (by linarith : (0 : ℚ) ≤ k - 5) (by linarith : (0 : ℚ) ≤ k))
        (mul_nonneg (by linarith : (0 : ℚ) ≤ k) (by linarith : (0 : ℚ) ≤ k))]
  exact lt_of_pow_lt_pow_left₀ 2 (mul_nonneg ha hf) hpoly

/-- **The Pell family `N = 3`, `s = 3`**: no even centre data for `N = 3`, `κ = 3k` with
`f² = 3k² + 4`, `k ≥ 5` (i.e. `k = 8, 30, 112, 418, …`). -/
theorem isEmpty_centreDataEven_N3_pell (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) {k f : ℕ}
    (hN : R.rankOneN X = 3) (hκ : R.rankOneKappa X = 3 * k) (hpell : f ^ 2 = 3 * k ^ 2 + 4)
    (hk : 5 ≤ k) : IsEmpty (CentreDataEven E X) := by
  refine isEmpty_centreDataEven_of_pairCertBound E F X h hirr (N := 3) (k := k) (f := f) (s := 3)
    (B := 4) .i [3] certsN3Pell hN hκ (by rw [mul_pow, hpell]; ring) (by norm_num) (by decide)
    (by decide) (by norm_num) primes_ge_five (by decide +kernel) ?_
  intro ε ν t hε hν _ hadm
  have ht : t = 1 := by simpa [tAdmissible] using hadm
  subst ht
  have hkq : (5 : ℚ) ≤ k := by exact_mod_cast hk
  have hfq : (f : ℚ) ^ 2 = 3 * (k : ℚ) ^ 2 + 4 := by exact_mod_cast hpell
  have key := pell_value hkq (Nat.cast_nonneg f) hfq
  have hνq : (ν : ℚ) ≤ 1 := by rcases hν with rfl | rfl <;> norm_num
  have hf0 : (0 : ℚ) ≤ f := Nat.cast_nonneg f
  rcases hε with rfl | rfl
  · refine ⟨(-1, -1, -1, -2/3), by simp [certsN3Pell], ?_⟩
    simp only [massW, certVal]
    push_cast
    nlinarith
  · refine ⟨(-1, 1, -1, 2/3), by simp [certsN3Pell], ?_⟩
    simp only [massW, certVal]
    push_cast
    nlinarith

/-- **The Pell family `N = 3`, `s = 3`, spherical form.** -/
theorem no_sphericalRealization_N3_pell (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) {k f : ℕ}
    (hN : R.rankOneN X = 3) (hκ : R.rankOneKappa X = 3 * k) (hpell : f ^ 2 = 3 * k ^ 2 + 4)
    (hk : 5 ≤ k) : False := by
  obtain ⟨D⟩ := E.centreDataEven_nonempty h (E.dimS_not_rational F h hirr)
  exact (isEmpty_centreDataEven_N3_pell E F X h hirr hN hκ hpell hk).false D

end AutoTQFT
