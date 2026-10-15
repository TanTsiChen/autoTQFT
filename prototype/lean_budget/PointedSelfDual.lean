import NThreeUniform
import NTwoExclusion

/-!
# A pointed integral part in which every object is self-dual is impossible

If the integral part `K` is pointed and every `c ≠ X` is self-dual (`K = Vec_G^ω` with every
`g ∈ G` an involution, i.e. `G ≅ (ℤ/2)^m`), then `t₂ = T = N` (`t_two_eq_card_of_pointed`) and the
`t₂`-moment criterion (`false_of_tMoment`, `t₀ = N`) holds for **every** squarefree `s > 1`,
because `3 H(s)² ≥ 4 s` (`four_mul_le_three_mul_sqrtCost_sq`):
`(4N + (N² - 1)k²)² < (4/3)(N²k² + 4N)(Nk - 2)² ≤ (H(s) f (kN - 2))²` for `N ≥ 6`, `k ≥ 3`.
The cases `N ≤ 4` are the general exclusions for `N = 2, 3, 4`; for odd `N ≥ 5`, `t₂ = 1 ≠ N`.

**Theorem** (`no_sphericalRealization_pointed_allSelfDual`). For every `N ≥ 2` and `k ≥ 3`, no
spherical realization of a rank-one extension with irrational `d_X` has `N = rankOneN X`,
`κ = N k`, a pointed integral part and every `c ≠ X` self-dual.
-/

namespace AutoTQFT

open Finset EvenCert

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- `4 s ≤ 3 H(s)²` for squarefree `s > 1`. -/
theorem four_mul_le_three_mul_sqrtCost_sq {s : ℕ} (hs : Squarefree s) (hs1 : 1 < s) :
    4 * s ≤ 3 * sqrtCost s ^ 2 := by
  obtain ⟨p, hp⟩ := Nat.exists_prime_and_dvd (show s ≠ 1 by omega)
  have hpp := hp.1
  obtain ⟨m, rfl⟩ := hp.2
  have hm0 : m ≠ 0 := by rintro rfl; simp at hs1
  have hcop : Nat.Coprime p m := by
    refine hpp.coprime_iff_not_dvd.mpr fun hpm => ?_
    obtain ⟨r, rfl⟩ := hpm
    have := hs p ⟨r, by ring⟩
    exact hpp.one_lt.ne' (Nat.isUnit_iff.mp this)
  have hmsq : Squarefree m := hs.of_mul_right
  rw [sqrtCost_mul hpp.ne_zero hm0 hcop, sqrtCost_prime hpp, mul_pow]
  have hm := le_sqrtCost_sq hmsq
  have h1 : 4 * p ≤ 3 * (if p = 2 then 2 else p - 1) ^ 2 := by
    split_ifs with h2
    · subst h2; norm_num
    · have := hpp.two_le
      obtain ⟨q, rfl⟩ : ∃ q, p = q + 3 := ⟨p - 3, by omega⟩
      rw [show q + 3 - 1 = q + 2 by omega]
      nlinarith
  calc 4 * (p * m) = (4 * p) * m := by ring
    _ ≤ (3 * (if p = 2 then 2 else p - 1) ^ 2) * sqrtCost m ^ 2 := Nat.mul_le_mul h1 hm
    _ = _ := by ring

theorem selfDual_ineq_poly {x : ℚ} (hx : 18 ≤ x) :
    (x ^ 2 + 4 * x / 3 - 9) ^ 2 < 4 / 3 * (x ^ 2 + 24) * (x - 2) ^ 2 := by
  nlinarith [mul_nonneg (by linarith : (0 : ℚ) ≤ x - 18) (by linarith : (0 : ℚ) ≤ x),
    mul_nonneg (mul_nonneg (by linarith : (0 : ℚ) ≤ x - 18) (by linarith : (0 : ℚ) ≤ x))
      (mul_nonneg (by linarith : (0 : ℚ) ≤ x) (by linarith : (0 : ℚ) ≤ x)),
    mul_nonneg (mul_nonneg (by linarith : (0 : ℚ) ≤ x - 18) (by linarith : (0 : ℚ) ≤ x))
      (by linarith : (0 : ℚ) ≤ x)]

theorem selfDual_ineq {N k f H s : ℚ} (hN : 6 ≤ N) (hk : 3 ≤ k) (hf : 0 ≤ f) (hH : 0 ≤ H)
    (hd : f ^ 2 * s = (N * k) ^ 2 + 4 * N) (hHs : 4 * s ≤ 3 * H ^ 2) :
    4 * N + (N ^ 2 - 1) * k ^ 2 < H * f * (k * N - 2) := by
  obtain ⟨x, hx⟩ : ∃ x, x = N * k := ⟨_, rfl⟩
  have hx18 : 18 ≤ x := by rw [hx]; nlinarith
  have hNx : 3 * N ≤ x := by rw [hx]; nlinarith
  have hN1 : 0 ≤ N ^ 2 - 1 := by nlinarith
  have hpos : 0 ≤ 4 * N + (N ^ 2 - 1) * k ^ 2 := by
    have := mul_nonneg hN1 (sq_nonneg k)
    linarith
  have hA : 4 * N + (N ^ 2 - 1) * k ^ 2 ≤ x ^ 2 + 4 * x / 3 - 9 := by
    have : 4 * N + (N ^ 2 - 1) * k ^ 2 = x ^ 2 + 4 * N - k ^ 2 := by rw [hx]; ring
    rw [this]
    nlinarith
  have hHf : 4 * (x ^ 2 + 4 * N) ≤ 3 * (H * f) ^ 2 := by
    have e : x ^ 2 + 4 * N = f ^ 2 * s := by rw [hd, hx]
    rw [e, mul_pow]
    nlinarith [sq_nonneg f]
  have hpoly : (4 * N + (N ^ 2 - 1) * k ^ 2) ^ 2 < (H * f * (k * N - 2)) ^ 2 := by
    have h1 : (4 * N + (N ^ 2 - 1) * k ^ 2) ^ 2 ≤ (x ^ 2 + 4 * x / 3 - 9) ^ 2 :=
      pow_le_pow_left₀ hpos hA 2
    have h2 := selfDual_ineq_poly hx18
    have h3 : 4 / 3 * (x ^ 2 + 24) * (x - 2) ^ 2 ≤ (H * f) ^ 2 * (x - 2) ^ 2 := by
      apply mul_le_mul_of_nonneg_right _ (sq_nonneg _)
      nlinarith
    have e : (H * f * (k * N - 2)) ^ 2 = (H * f) ^ 2 * (x - 2) ^ 2 := by rw [hx]; ring
    rw [e]
    linarith
  have hkN : 0 ≤ k * N - 2 := by nlinarith
  have := lt_of_pow_lt_pow_left₀ 2 (mul_nonneg (mul_nonneg hH hf) hkN) hpoly
  linarith

/-- **A pointed integral part with every object self-dual (`K = Vec_{(ℤ/2)^m}^ω`) is
impossible** for every `N ≥ 2` and `k ≥ 3`. -/
theorem no_sphericalRealization_pointed_allSelfDual (E : SphericalRealization R) (F : FPDim R)
    (X : ι) (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) {N k : ℕ}
    (hN : R.rankOneN X = N) (hκ : R.rankOneKappa X = N * k) (hN2 : 2 ≤ N) (hk : 3 ≤ k)
    (hpt : ∀ c, c ≠ X → R.N X X c = 1) (hsd : ∀ c, c ≠ X → R.dual c = c) : False := by
  classical
  rcases (by omega : N = 2 ∨ N = 3 ∨ N = 4 ∨ 5 ≤ N) with rfl | rfl | rfl | hN5
  · obtain ⟨D⟩ := E.centreDataEven_nonempty h (E.dimS_not_rational F h hirr)
    have hk' : D.k = k := by
      have := D.hk
      rw [hN, hκ] at this
      omega
    exact no_sphericalRealization_N_two E F X h hirr hN D (hk' ▸ hk)
  · exact no_sphericalRealization_N3 E F X h hirr hN hκ hk
  · exact no_sphericalRealization_N4 E F X h hirr hN hκ hk
  obtain ⟨f, s, hfs, hs⟩ := exists_sq_mul_squarefree ((N * k) ^ 2 + 4 * N)
  have hdisc : (N * k) ^ 2 + 4 * N = f ^ 2 * s := hfs.symm
  obtain ⟨D, hDν, -, -⟩ := E.centreDataEven_exists_fs h (E.dimS_not_rational F h hirr)
    (c := f) (s := s) (by rw [hN, hκ]; exact hdisc) hs
  have hcard : ((univ.erase X).filter fun c => R.dual c = c).card = N := by
    rw [Finset.filter_true_of_mem (fun c hc => hsd c (Finset.ne_of_mem_erase hc)),
      ← SphericalRealization.rankOneN_eq_card_of_pointed hpt, hN]
  have ht := E.t_two_eq_card_of_pointed h D hDν hpt
  rw [hcard] at ht
  obtain ⟨t, htc, -, hadm⟩ := D.exists_t_two h
  have htN : t = N := by rw [ht] at htc; exact_mod_cast htc
  -- odd `N`: `t₂ = 1`
  by_cases hodd : N % 2 = 1
  · rw [hN] at hadm
    have : t = 1 := by simpa [tAdmissible, hodd] using hadm
    omega
  have hN6 : 6 ≤ N := by omega
  -- `s > 1`
  have hs1 : 1 < s := by
    have hs0 : s ≠ 0 := by
      rintro rfl
      simp at hdisc
      omega
    by_contra hle
    have : s = 1 := by omega
    subst this
    have h1 : N * k < f := by nlinarith
    have h2 : f < N * k + 1 := by nlinarith
    omega
  refine false_of_tMoment E F X h hirr D s f hs hs1 hN hκ hdisc N ?_ ?_
  · intro t' ht'
    rw [ht] at ht'
    exact le_of_eq (by exact_mod_cast ht'.symm)
  · have h43 := four_mul_le_three_mul_sqrtCost_sq hs hs1
    have h43q : 4 * (s : ℚ) ≤ 3 * (sqrtCost s : ℚ) ^ 2 := by exact_mod_cast h43
    have hdq : (f : ℚ) ^ 2 * s = ((N : ℚ) * k) ^ 2 + 4 * N := by
      have := hdisc.symm
      exact_mod_cast this
    exact selfDual_ineq (by exact_mod_cast hN6) (by exact_mod_cast hk) (Nat.cast_nonneg f)
      (Nat.cast_nonneg _) hdq h43q

end AutoTQFT
