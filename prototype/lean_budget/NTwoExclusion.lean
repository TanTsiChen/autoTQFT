import SecondMomentExclusion
import FirstMomentInstances

/-!
# The case `N = 2` of `budget_core`

For a rank-one extension with `rankOneN X = 2` (for instance a near-group `ℤ/2 + 2k`), there are
no even centre data with `k ≥ 3` (`isEmpty_centreDataEven_N_two`), hence no spherical
realization with irrational `d_X` (`no_sphericalRealization_N_two`). This includes the test
family `ℤ/2 + 8` (`k = 4`).

Write `κ² + 8 = f² s` with `s` squarefree (`κ = 2k`).
* If `s ∉ {2, 3}` then `3 H(s)² ≥ 8 s` (`eight_mul_le_three_mul_sqrtCost_sq`) and the
  first-moment criterion (`no_sphericalRealization_of_firstMoment`) applies for `k ≥ 5`; the
  cases `k = 3` (`s = 11`) and `k = 4` (`s = 2`) are checked directly.
* If `s ∈ {2, 3}` (the Pell-type families `k = 4, 24, 140, …` and `k = 5, 19, 71, …`) the joint
  cost is `1` and the uniform two-moment criterion (`isEmpty_centreDataEven_of_twoMoment`)
  applies.
-/

namespace AutoTQFT

open Finset

namespace EvenCert

/-- `3 H(s)² ≥ 8 s` for squarefree `s ∉ {1, 2, 3}`. -/
theorem eight_mul_le_three_mul_sqrtCost_sq {s : ℕ} (hs : Squarefree s) (h1 : s ≠ 1)
    (h2 : s ≠ 2) (h3 : s ≠ 3) : 8 * s ≤ 3 * sqrtCost s ^ 2 := by
  have hs0 : s ≠ 0 := by rintro rfl; exact absurd (hs 2 (dvd_zero _)) (by decide)
  have hsprod : ∏ p ∈ s.primeFactors, p = s := Nat.prod_primeFactors_of_squarefree hs
  set f : ℕ → ℕ := fun p => if p = 2 then 2 else p - 1 with hfdef
  have hcost : sqrtCost s = ∏ p ∈ s.primeFactors, f p := rfl
  have hle : ∀ p : ℕ, p.Prime → p ≤ f p ^ 2 := by
    intro p hp
    simp only [hfdef]
    split_ifs with hp2
    · subst hp2; norm_num
    · have h3 : 3 ≤ p := by have := hp.two_le; omega
      obtain ⟨r, rfl⟩ : ∃ r, p = r + 1 := ⟨p - 1, by omega⟩
      simp only [Nat.add_sub_cancel]
      nlinarith
  by_cases hbig : ∃ p ∈ s.primeFactors, 5 ≤ p
  · obtain ⟨p, hp, hp5⟩ := hbig
    have hpp := Nat.prime_of_mem_primeFactors hp
    rw [hcost, ← mul_prod_erase _ _ hp]
    conv_lhs => rw [← hsprod, ← mul_prod_erase _ _ hp]
    have hrest : ∏ q ∈ s.primeFactors.erase p, q ≤ ∏ q ∈ s.primeFactors.erase p, f q ^ 2 :=
      prod_le_prod fun q hq => hle q (Nat.prime_of_mem_primeFactors (mem_of_mem_erase hq))
    have hfp : f p = p - 1 := by simp [hfdef, show p ≠ 2 by omega]
    rw [mul_pow, ← prod_pow, hfp]
    obtain ⟨r, rfl⟩ : ∃ r, p = r + 1 := ⟨p - 1, by omega⟩
    simp only [Nat.add_sub_cancel]
    have hr : 8 * (r + 1) ≤ 3 * r ^ 2 := by nlinarith
    calc 8 * ((r + 1) * ∏ q ∈ s.primeFactors.erase (r + 1), q)
        = (8 * (r + 1)) * ∏ q ∈ s.primeFactors.erase (r + 1), q := by ring
      _ ≤ (3 * r ^ 2) * ∏ q ∈ s.primeFactors.erase (r + 1), f q ^ 2 := Nat.mul_le_mul hr hrest
      _ = _ := by ring
  · push Not at hbig
    have hsub : s.primeFactors ⊆ {2, 3} := by
      intro p hp
      have hpp := Nat.prime_of_mem_primeFactors hp
      have := hbig p hp
      have h2' := hpp.two_le
      interval_cases p
      · simp
      · simp
      · exact absurd hpp (by decide)
    have hdvd : s ∣ 6 := by
      rw [← hsprod]
      have := prod_dvd_prod_of_subset _ _ (fun p => p) hsub
      simpa using this
    have h6 : s = 6 := by
      have hle6 := Nat.le_of_dvd (by norm_num) hdvd
      interval_cases s <;> simp_all
    subst h6
    rw [show (6 : ℕ) = 2 * 3 by norm_num, sqrtCost_mul (by norm_num) (by norm_num) (by norm_num),
      sqrtCost_prime Nat.prime_two, sqrtCost_prime Nat.prime_three]
    norm_num

theorem jointCost_two : jointCost 2 = 1 := by unfold jointCost; simp

theorem jointCost_three : jointCost 3 = 1 := by
  unfold jointCost jointRho
  rw [Nat.prime_three.primeFactors]
  norm_num

end EvenCert

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- **`budget_core` for `N = 2`**: no even centre data with `k ≥ 3`. -/
theorem isEmpty_centreDataEven_N_two (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) (hN : R.rankOneN X = 2)
    (D : CentreDataEven E X) (hk : 3 ≤ D.k) : False := by
  have hκ : R.rankOneKappa X = 2 * D.k := by rw [D.hk, hN]
  set κ := R.rankOneKappa X with hκdef
  obtain ⟨s, f, hfs, hs⟩ := Nat.sq_mul_squarefree (κ ^ 2 + 4 * R.rankOneN X)
  have hdisc : κ ^ 2 + 4 * R.rankOneN X = f ^ 2 * s := hfs.symm
  rw [hN] at hfs
  have hκ6 : 6 ≤ κ := by omega
  have hs0 : s ≠ 0 := by rintro rfl; rw [mul_zero] at hfs; omega
  have hs1 : s ≠ 1 := by
    rintro rfl
    rw [mul_one] at hfs
    have h1 : κ < f := by nlinarith
    have h2 : f < κ + 2 := by nlinarith
    have h3 : f = κ + 1 := by omega
    subst h3
    have : 2 * κ + 1 = 8 := by nlinarith
    omega
  have hnsq : ∀ {m : ℕ}, 1 < m → m * m ∣ s → False := by
    intro m hm hd
    have := Nat.isUnit_iff.mp (hs m hd)
    omega
  by_cases h23 : s = 2 ∨ s = 3
  · -- the two-moment criterion, with joint cost `1`
    have hcost : EvenCert.jointCost s = 1 := by
      rcases h23 with rfl | rfl
      · exact EvenCert.jointCost_two
      · exact EvenCert.jointCost_three
    have hH : EvenCert.sqrtCost s = 2 := by
      rcases h23 with rfl | rfl
      · rw [EvenCert.sqrtCost_prime Nat.prime_two]; rfl
      · rw [EvenCert.sqrtCost_prime Nat.prime_three]; rfl
    have h36 : 36 ≤ κ ^ 2 := by nlinarith
    have h36' := Nat.mul_le_mul h36 h36
    have hkey : 32 + κ ^ 2 < 4 * κ * f := by
      have hsq : (32 + κ ^ 2) ^ 2 < (4 * κ * f) ^ 2 := by
        rcases h23 with rfl | rfl
        · have e : (4 * κ * f) ^ 2 = 8 * κ ^ 2 * (κ ^ 2 + 8) := by
            have : f ^ 2 * 2 = κ ^ 2 + 8 := by linarith
            nlinarith
          rw [e]; nlinarith [h36']
        · have e : 3 * (4 * κ * f) ^ 2 = 16 * κ ^ 2 * (κ ^ 2 + 8) := by
            have : f ^ 2 * 3 = κ ^ 2 + 8 := by linarith
            nlinarith
          nlinarith [h36']
      exact (Nat.pow_lt_pow_iff_left (by norm_num)).mp hsq
    refine (isEmpty_centreDataEven_of_twoMoment E F X h hirr s f hs (by omega) hdisc ?_).false D
    rw [hcost, hH, hN]
    have : ((32 + κ ^ 2 : ℕ) : ℚ) < ((4 * κ * f : ℕ) : ℚ) := by exact_mod_cast hkey
    push_cast at this ⊢
    nlinarith
  · -- the first-moment criterion
    push Not at h23
    obtain ⟨hs2, hs3⟩ := h23
    refine (isEmpty_centreDataEven_of_firstMoment E F X h hirr s f hs (by omega) hdisc ?_).false D
    rw [hN]
    norm_num
    -- goal: `32 + 3 κ² < sqrtCost s * κ * f * 2`
    rcases Nat.lt_or_ge D.k 5 with hk5 | hk5
    · interval_cases hD : D.k
      · -- `κ = 6`, `f² s = 44`, so `s = 11`
        have hκv : κ = 6 := by omega
        rw [hκv] at hfs
        rw [← hκdef, hκv]
        have : 1 ≤ s := Nat.pos_of_ne_zero hs0
        have hf : f ≤ 6 := by nlinarith
        interval_cases f <;> norm_num at hfs
        · exact absurd (show 2 * 2 ∣ s by omega) (fun hd => hnsq (by norm_num) hd)
        · have : s = 11 := by omega
          subst this
          rw [EvenCert.sqrtCost_prime (by norm_num)]
          norm_num
        all_goals omega
      · -- `κ = 8`, `f² s = 72`, so `s = 2`
        have hκv : κ = 8 := by omega
        rw [hκv] at hfs
        have : 1 ≤ s := Nat.pos_of_ne_zero hs0
        have hf : f ≤ 8 := by nlinarith
        interval_cases f <;> norm_num at hfs
        all_goals first
          | omega
          | exact absurd (show 2 * 2 ∣ s by omega) (fun hd => hnsq (by norm_num) hd)
          | exact absurd (show 3 * 3 ∣ s by omega) (fun hd => hnsq (by norm_num) hd)
    · have hκ10 : 10 ≤ κ := by omega
      have hHs := EvenCert.eight_mul_le_three_mul_sqrtCost_sq hs hs1 hs2 hs3
      set H := EvenCert.sqrtCost s
      have hsq : (32 + 3 * κ ^ 2) ^ 2 < (H * κ * f * 2) ^ 2 := by
        have e1 : 3 * (H * κ * f * 2) ^ 2 = 4 * (3 * H ^ 2) * κ ^ 2 * f ^ 2 := by ring
        have e2 : 4 * (8 * s) * κ ^ 2 * f ^ 2 = 32 * κ ^ 2 * (κ ^ 2 + 8) := by
          have : f ^ 2 * s = κ ^ 2 + 8 := by linarith
          nlinarith
        have e3 : 4 * (8 * s) * κ ^ 2 * f ^ 2 ≤ 4 * (3 * H ^ 2) * κ ^ 2 * f ^ 2 := by
          have := Nat.mul_le_mul_left 4 hHs
          have := Nat.mul_le_mul_right (κ ^ 2 * f ^ 2) this
          nlinarith
        have h100 : 100 ≤ κ ^ 2 := by nlinarith
        have h100' := Nat.mul_le_mul_right (κ ^ 2) h100
        have e4 : 3 * (32 + 3 * κ ^ 2) ^ 2 < 32 * κ ^ 2 * (κ ^ 2 + 8) := by nlinarith
        nlinarith
      exact (Nat.pow_lt_pow_iff_left (by norm_num)).mp hsq

/-- **`budget_core` for `N = 2`, spherical form.** -/
theorem no_sphericalRealization_N_two (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) (hN : R.rankOneN X = 2)
    (D : CentreDataEven E X) (hk : 3 ≤ D.k) : False :=
  isEmpty_centreDataEven_N_two E F X h hirr hN D hk

/-- **`ℤ/3 + 18`**: no spherical realization with irrational `d_X` has `(N, κ) = (3, 18)`
(the stretched Haagerup–Izumi multiplicity `r = 6`). Here `κ² + 4N = 4² · 21`, and the
two-moment criterion applies with joint cost `1` (the first moment alone does not suffice). -/
theorem no_sphericalRealization_N3_K18 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 3) (hκ : R.rankOneKappa X = 18) : False := by
  have h3 : Nat.Prime 3 := by norm_num
  have h7 : Nat.Prime 7 := by norm_num
  have hcop : Nat.Coprime 3 7 := by norm_num
  have hsq : Squarefree (3 * 7) :=
    (Nat.squarefree_mul hcop).mpr ⟨h3.prime.squarefree, h7.prime.squarefree⟩
  have hcost : EvenCert.sqrtCost (3 * 7) = 12 := by
    rw [EvenCert.sqrtCost_mul (by norm_num) (by norm_num) hcop, EvenCert.sqrtCost_prime h3,
      EvenCert.sqrtCost_prime h7]
    norm_num
  have hpf : (3 * 7 : ℕ).primeFactors = {3, 7} := by
    rw [Nat.primeFactors_mul (by norm_num) (by norm_num), h3.primeFactors, h7.primeFactors]; rfl
  have hjc : EvenCert.jointCost (3 * 7) = 1 := by
    unfold EvenCert.jointCost EvenCert.jointRho
    rw [hpf]
    norm_num
  refine no_sphericalRealization_of_twoMoment E F X h hirr (3 * 7) 4 hsq (by norm_num)
    (by rw [hN, hκ]; norm_num) ?_
  rw [hjc, hcost, hN, hκ]
  norm_num

end AutoTQFT
