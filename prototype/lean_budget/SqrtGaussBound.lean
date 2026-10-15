import GaussPrime

/-!
# A square root of a squarefree integer with small root-of-unity coefficients

For a squarefree `s > 1` and a number field `L` containing a primitive `K`-th root of unity with
`8 s ∣ K`, there is `h ∈ L` with `h² = s`, `ntr h = 0`, and
`|ntr (y h)| ≤ s / H(s)` for **every** root of unity `y ∈ L` (`exists_sqrt_gaussBound`), where

  `H(s) = ∏_{p ∣ s} H_p`, `H_2 = 2`, `H_p = p - 1` for odd `p` (`sqrtCost`).

`h` is `± i^ε ∏_{p ∣ s} g_p` with `g_p` the quadratic Gauss sum of an odd prime `p` and
`g_2 = η₈ + η₈⁷`. The bound is the product of the prime-by-prime bounds of `GaussPrime.lean`
(`GaussBound.mul`). Equivalently: every way of writing `√s` as a nonnegative combination of roots
of unity has total weight at least `H(s)`.
-/

namespace AutoTQFT

namespace EvenCert

open Finset

/-- The cost `H(s) = ∏_{p ∣ s} H_p` with `H_2 = 2` and `H_p = p - 1` for odd primes. -/
def sqrtCost (s : ℕ) : ℕ := ∏ p ∈ s.primeFactors, (if p = 2 then 2 else p - 1)

theorem sqrtCost_pos (s : ℕ) : 0 < sqrtCost s := by
  unfold sqrtCost
  refine Finset.prod_pos fun p hp => ?_
  have := (Nat.prime_of_mem_primeFactors hp).two_le
  split_ifs <;> omega

variable {L : Type*} [Field L] [NumberField L]

/-- An element whose square is a non-square rational has normalized trace `0`. -/
theorem ntr_eq_zero_of_sq_rat {x : L} {q : ℚ} (hx : x ^ 2 = (q : L))
    (hq : ∀ r : ℚ, r ^ 2 ≠ q) : ntr x = 0 := by
  set P : Polynomial ℚ := Polynomial.X ^ 2 - Polynomial.C q with hP
  have hdeg : P.natDegree = 2 := by rw [hP]; compute_degree!
  have hmonic : P.Monic := by rw [hP]; monicity!
  have hnoroot : ∀ r : ℚ, ¬ P.IsRoot r := by
    intro r hr
    simp only [hP, Polynomial.IsRoot, Polynomial.eval_sub, Polynomial.eval_pow,
      Polynomial.eval_X, Polynomial.eval_C] at hr
    exact hq r (by linarith)
  have hirr : Irreducible P :=
    Polynomial.irreducible_of_degree_le_three_of_not_isRoot (by rw [hdeg]; simp) hnoroot
  have hroot : Polynomial.aeval x P = 0 := by
    simp only [hP, map_sub, Polynomial.aeval_X_pow, Polynomial.aeval_C, eq_ratCast, hx, sub_self]
  have hmin := minpoly.eq_of_irreducible_of_monic hirr hroot hmonic
  rw [ntr_apply, _root_.trace_eq_finrank_mul_minpoly_nextCoeff, ← hmin]
  have hnc : P.nextCoeff = 0 := by
    rw [Polynomial.nextCoeff, hdeg]
    simp [hP, Polynomial.coeff_X_pow]
  rw [hnc]
  simp

/-! ### Prime-by-prime data -/

/-- The support exponent of the prime factor: `8` for `2`, `p` for odd `p`. -/
def primeSupport (p : ℕ) : ℕ := if p = 2 then 8 else p

/-- The prime-by-prime bound `p / H_p`. -/
def primeBound (p : ℕ) : ℚ := if p = 2 then 1 else (p : ℚ) / ((p : ℚ) - 1)

/-- The prime-by-prime square root element. -/
noncomputable def primeRoot (ω : L) (K p : ℕ) : L :=
  if p = 2 then ω ^ (K / 8) + (ω ^ (K / 8)) ^ 7 else gsP p (ω ^ (K / p))

theorem primeSupport_coprime {p q : ℕ} (hp : p.Prime) (hq : q.Prime) (hpq : p ≠ q) :
    Nat.Coprime (primeSupport p) (primeSupport q) := by
  have h := (Nat.coprime_primes hp hq).mpr hpq
  unfold primeSupport
  split_ifs with h1 h2 h2
  · exact absurd (h1.trans h2.symm) hpq
  · subst h1; exact Nat.Coprime.pow_left 3 h |>.coprime_dvd_left (by norm_num)
  · subst h2; exact Nat.Coprime.pow_right 3 h |>.coprime_dvd_right (by norm_num)
  · exact h

theorem primeBound_eq {p : ℕ} (hp : p.Prime) :
    primeBound p = (p : ℚ) / ((if p = 2 then 2 else p - 1 : ℕ) : ℚ) := by
  unfold primeBound
  split_ifs with h
  · subst h; norm_num
  · rw [Nat.cast_sub hp.one_le]; simp

theorem primeRoot_spec {ω : L} {K : ℕ} (hK : 0 < K) (hω : IsPrimitiveRoot ω K) {p : ℕ}
    (hp : p.Prime) (hpK : primeSupport p ∣ K) :
    GaussBound (primeRoot ω K p) (primeSupport p) (primeBound p) ∧
      ∃ σ : ℤ, (σ = 1 ∨ σ = -1) ∧ primeRoot ω K p ^ 2 = (σ : L) * (p : L) := by
  unfold primeRoot primeSupport primeBound at *
  by_cases h2 : p = 2
  · subst h2
    simp only [ite_true] at hpK ⊢
    have hη : IsPrimitiveRoot (ω ^ (K / 8)) 8 :=
      hω.pow hK (Nat.div_mul_cancel hpK).symm
    refine ⟨gaussBound_two hη, 1, Or.inl rfl, ?_⟩
    rw [eta_add_sq hη]
    norm_num
  · simp only [h2, ite_false] at hpK ⊢
    have : Fact p.Prime := ⟨hp⟩
    have hζ : IsPrimitiveRoot (ω ^ (K / p)) p := hω.pow hK (Nat.div_mul_cancel hpK).symm
    refine ⟨gaussBound_odd hζ h2, ZMod.χ₄ p, ?_, ?_⟩
    · rw [ZMod.χ₄_nat_eq_if_mod_four]
      have hodd : p % 2 = 1 := Nat.odd_iff.mp (hp.odd_of_ne_two h2)
      simp only [hodd, one_ne_zero, ite_false]
      split_ifs <;> simp
    · have := gauss_sum_sq p h2 hζ (hleg_general p h2)
      rw [gsP, this]

/-- The product of the prime-by-prime elements over a set of primes. -/
theorem prod_primeRoot_spec {ω : L} {K : ℕ} (hK : 0 < K) (hω : IsPrimitiveRoot ω K)
    (S : Finset ℕ) (hS : ∀ p ∈ S, p.Prime ∧ primeSupport p ∣ K) :
    GaussBound (∏ p ∈ S, primeRoot ω K p) (∏ p ∈ S, primeSupport p) (∏ p ∈ S, primeBound p) ∧
      ∃ σ : ℤ, (σ = 1 ∨ σ = -1) ∧
        (∏ p ∈ S, primeRoot ω K p) ^ 2 = (σ : L) * ((∏ p ∈ S, p : ℕ) : L) := by
  induction S using Finset.induction_on with
  | empty =>
    refine ⟨⟨one_pos, root_mem_rootSpan (by simp), ?_⟩, 1, Or.inl rfl, by simp⟩
    intro y M hM hy
    simpa using abs_ntr_root_le hM hy
  | insert p S hpS ih =>
    have hp := hS p (mem_insert_self p S)
    obtain ⟨hb, σ, hσ, hsq⟩ := ih (fun q hq => hS q (mem_insert_of_mem hq))
    obtain ⟨hbp, τ, hτ, hsqp⟩ := primeRoot_spec hK hω hp.1 hp.2
    rw [prod_insert hpS, prod_insert hpS, prod_insert hpS, prod_insert hpS]
    refine ⟨hbp.mul hb ?_, τ * σ, ?_, ?_⟩
    · refine Nat.Coprime.prod_right fun q hq => primeSupport_coprime hp.1
        (hS q (mem_insert_of_mem hq)).1 ?_
      rintro rfl
      exact hpS hq
    · rcases hσ with rfl | rfl <;> rcases hτ with rfl | rfl <;> simp
    · rw [mul_pow, hsqp, hsq]
      push_cast
      ring

/-- **A square root of `s` with root-of-unity cost `H(s)`.** -/
theorem exists_sqrt_gaussBound {ω : L} {K s : ℕ} (hK : 0 < K) (hω : IsPrimitiveRoot ω K)
    (hs : Squarefree s) (hs1 : 1 < s) (hdvd : 8 * s ∣ K) :
    ∃ h : L, h ^ 2 = (s : L) ∧ ntr h = 0 ∧
      ∀ (y : L) (M : ℕ), 0 < M → y ^ M = 1 → |ntr (y * h)| ≤ (s : ℚ) / (sqrtCost s : ℚ) := by
  have hS : ∀ p ∈ s.primeFactors, p.Prime ∧ primeSupport p ∣ K := by
    intro p hp
    refine ⟨Nat.prime_of_mem_primeFactors hp, ?_⟩
    unfold primeSupport
    split_ifs
    · exact (dvd_mul_right 8 s).trans hdvd
    · exact (Nat.dvd_of_mem_primeFactors hp).trans ((dvd_mul_left s 8).trans hdvd)
  obtain ⟨hb, σ, hσ, hsq⟩ := prod_primeRoot_spec hK hω s.primeFactors hS
  rw [Nat.prod_primeFactors_of_squarefree hs] at hsq
  have hc : (∏ p ∈ s.primeFactors, primeBound p) = (s : ℚ) / (sqrtCost s : ℚ) := by
    rw [prod_congr rfl fun p hp => primeBound_eq (Nat.prime_of_mem_primeFactors hp),
      prod_div_distrib, sqrtCost]
    push_cast
    congr 1
    conv_rhs => rw [← Nat.prod_primeFactors_of_squarefree hs]
    push_cast
    rfl
  rw [hc] at hb
  set G := ∏ p ∈ s.primeFactors, primeRoot ω K p
  have hnsq : ∀ r : ℚ, r ^ 2 ≠ (s : ℚ) := by
    intro r hr
    have hsq' : IsSquare (s : ℚ) := ⟨r, by rw [← hr]; ring⟩
    obtain ⟨m, hm⟩ := Rat.isSquare_natCast_iff.mp hsq'
    have hu := hs m ⟨1, by rw [hm, mul_one]⟩
    rw [Nat.isUnit_iff] at hu
    subst hu
    omega
  have hfinish : ∀ h : L, h ^ 2 = (s : L) →
      (∀ (y : L) (M : ℕ), 0 < M → y ^ M = 1 → |ntr (y * h)| ≤ (s : ℚ) / (sqrtCost s : ℚ)) →
      ∃ h : L, h ^ 2 = (s : L) ∧ ntr h = 0 ∧
        ∀ (y : L) (M : ℕ), 0 < M → y ^ M = 1 → |ntr (y * h)| ≤ (s : ℚ) / (sqrtCost s : ℚ) := by
    intro h hh hbd
    refine ⟨h, hh, ntr_eq_zero_of_sq_rat (q := (s : ℚ)) (by rw [hh]; push_cast; rfl) hnsq, hbd⟩
  rcases hσ with rfl | rfl
  · exact hfinish G (by rw [hsq]; push_cast; ring) hb.2.2
  · have h4 : 4 ∣ K := (dvd_mul_right 4 2).trans ((dvd_mul_right 8 s).trans hdvd)
    have hi : IsPrimitiveRoot (ω ^ (K / 4)) 4 := hω.pow hK (Nat.div_mul_cancel h4).symm
    have hi2 : (ω ^ (K / 4)) ^ 2 = -1 :=
      (hi.pow (by norm_num) (show 4 = 2 * 2 by norm_num)).eq_neg_one_of_two_right
    refine hfinish (ω ^ (K / 4) * G) ?_ ?_
    · rw [mul_pow, hi2, hsq]; push_cast; ring
    · intro y M hM hy
      have hy' : (y * ω ^ (K / 4)) ^ (M * 4) = 1 := by
        rw [mul_pow, pow_mul, hy, one_pow, one_mul, mul_comm, pow_mul, hi.pow_eq_one, one_pow]
      rw [← mul_assoc]
      exact hb.2.2 _ _ (by positivity) hy'

end EvenCert

end AutoTQFT
