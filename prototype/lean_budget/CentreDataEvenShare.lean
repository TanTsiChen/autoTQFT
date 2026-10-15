import CentreDataEvenFS
import TwistSharing

/-!
# `CentreDataEven` with twist sharing exposed

A copy of `centreDataEven_exists_fs` (`CentreDataEvenFS.lean`) in which the centre `Z(K)` of the
integral part is taken from `twist_mem_integralPart_twists`, so that the resulting data also
record **twist sharing**: every centre simple `Z` with `a_Z ≠ 0` has its twist among the twists
of `Z(K)`, and these have a common order `MK ∣ M` whose prime divisors divide `N`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure Module

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R) {X : ι}

/-- **Assembly of `CentreDataEven` with indicators and twist sharing exposed.** As
`centreDataEven_exists_fs`, and moreover there is `MK ∣ M` whose prime divisors divide `N`,
annihilating every twist of `Z(K)`, such that every centre simple with `a_Z ≠ 0` has the twist
of some simple of `Z(K)`. -/
theorem centreDataEven_exists_share (h : R.IsRankOneExtension X)
    (hirrd : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) {c s : ℕ}
    (hcs : R.rankOneKappa X ^ 2 + 4 * R.rankOneN X = c ^ 2 * s) (hs : Squarefree s) :
    ∃ D : CentreDataEven E X, D.ν = E.fsInd ∧ D.s = s ∧
      (2 ∣ R.rankOneN X * (R.rankOneKappa X ^ 2 + 4 * R.rankOneN X) → 4 ∣ D.M) ∧
      ∃ MK : ℕ, MK ∣ D.M ∧ (∀ p : ℕ, p.Prime → p ∣ MK → p ∣ R.rankOneN X) ∧
        (∀ y, D.θK y ^ MK = 1) ∧ ∀ z, D.a z ≠ 0 → ∃ y, D.θ z = D.θK y := by
  classical
  have hsd := E.no_nontrivial_selfdual_rankOne h
  obtain ⟨n, Zs, hsimple, hirr, hcomplete⟩ := E.centre_finite_simples
  choose θ hθ using fun k => E.twistMor_scalar (Zs k) (hsimple k)
  choose Mk hMk0 hMk using fun k => E.twist_root_of_unity (Zs k) (hsimple k) (θ k) (hθ k)
  set Nm := R.rankOneN X * (R.rankOneKappa X ^ 2 + 4 * R.rankOneN X) with hNm
  -- the twist orders
  have hM0 : ∏ k, Mk k ≠ 0 := Finset.prod_ne_zero_iff.mpr fun k _ => hMk0 k
  have hθM0 : ∀ k, θ k ^ (∏ k, Mk k) = 1 := by
    intro k
    obtain ⟨t, ht⟩ := Finset.dvd_prod_of_mem Mk (Finset.mem_univ k)
    rw [ht, pow_mul, hMk k, one_pow]
  have hfin : ∀ k, IsOfFinOrder (θ k) := fun k =>
    isOfFinOrder_iff_pow_eq_one.mpr ⟨Mk k, Nat.pos_of_ne_zero (hMk0 k), hMk k⟩
  set M1 := ∏ k, orderOf (θ k) with hM1
  have hM10 : M1 ≠ 0 := Finset.prod_ne_zero_iff.mpr fun k _ => (hfin k).orderOf_pos.ne'
  have hθM1 : ∀ k, θ k ^ M1 = 1 := by
    intro k
    obtain ⟨t, ht⟩ := Finset.dvd_prod_of_mem (fun k => orderOf (θ k)) (Finset.mem_univ k)
    rw [hM1, ht, pow_mul, pow_orderOf_eq_one, one_pow]
  have hM1p : ∀ p : ℕ, p.Prime → p ∣ M1 → p ∣ Nm := by
    intro p hp hpM
    obtain ⟨k, _, hk⟩ := (Prime.dvd_finsetProd_iff hp.prime _).mp hpM
    exact E.prime_dvd_norm_of_dvd_orderOf h hsimple hirr hcomplete hθ _ hM0 hθM0 p hp k hk
  -- the centre of the integral part
  obtain ⟨nK, θK, dimK, MK, hMK0, hθMK, hMKp, hK, hshareE⟩ := E.twist_mem_integralPart_twists h
  -- the squarefree decomposition
  have hs0 : s ≠ 0 := by rintro rfl; exact not_squarefree_zero hs
  -- the modulus
  set t : ℕ := if 2 ∣ Nm then 4 else 1 with ht
  have ht0 : t ≠ 0 := by rw [ht]; split_ifs <;> norm_num
  set M := M1 * MK * s * t with hMdef
  have hM : M ≠ 0 := mul_ne_zero (mul_ne_zero (mul_ne_zero hM10 hMK0) hs0) ht0
  have : NeZero M := ⟨hM⟩
  have hζ := Complex.isPrimitiveRoot_exp M hM
  set ζ := Complex.exp (2 * Real.pi * Complex.I / M)
  set K := IntermediateField.adjoin ℚ ({ζ} : Set ℂ)
  have hζK : ζ ∈ K := IntermediateField.mem_adjoin_simple_self ℚ ζ
  have hθM : ∀ k, θ k ^ M = 1 := by
    intro k
    rw [show M = M1 * (MK * s * t) by rw [hMdef]; ring, pow_mul, hθM1 k, one_pow]
  have hθKM : ∀ y, θK y ^ M = 1 := by
    intro y
    rw [show M = MK * (M1 * s * t) by rw [hMdef]; ring, pow_mul, hθMK y, one_pow]
  have hsM : s ∣ M := ⟨M1 * MK * t, by rw [hMdef]; ring⟩
  have hcauchy : ∀ p : ℕ, p.Prime → p ∣ M → p ∣ Nm := by
    intro p hp hpM
    rcases (Nat.Prime.dvd_mul hp).mp hpM with h1 | h1
    · rcases (Nat.Prime.dvd_mul hp).mp h1 with h2 | h2
      · rcases (Nat.Prime.dvd_mul hp).mp h2 with h3 | h3
        · exact hM1p p hp h3
        · exact dvd_trans (hMKp p hp h3) (dvd_mul_right _ _)
      · exact dvd_trans h2 (dvd_trans ⟨c ^ 2, by rw [hcs]; ring⟩ (dvd_mul_left _ _))
    · rw [ht] at h1
      split_ifs at h1 with h2
      · have : p = 2 := (Nat.prime_dvd_prime_iff_eq hp Nat.prime_two).mp
          (hp.dvd_of_dvd_pow (show p ∣ 2 ^ 2 by simpa using h1))
        rw [this]; exact h2
      · exact absurd (Nat.dvd_one.mp h1) hp.one_lt.ne'
  -- the square root of `s`
  have hsqrt : ∃ r ∈ K, r ^ 2 = (s : ℂ) := by
    refine SqrtCyc.exists_sqrt hM hζ s hs hsM ?_
    by_cases h2 : 2 ∣ Nm
    · right
      refine ⟨M1 * MK, ?_⟩
      rw [hMdef, ht, ite_eq_left_of_eq_true _ _ (eq_true h2)]; ring
    · left
      have hκ : R.rankOneKappa X % 2 = 1 := by
        by_contra hκ
        apply h2
        have h3 : 2 ∣ R.rankOneKappa X := by omega
        exact dvd_mul_of_dvd_right (dvd_add (dvd_pow h3 two_ne_zero)
          (dvd_mul_of_dvd_left (by norm_num) _)) _
      exact squarefree_part_mod_four hcs hκ
  have hdK : E.dimS X ∈ K := E.dimS_X_mem h hcs K hsqrt
  have hdimK : ∀ k, E.dimS k ∈ K := by
    intro k
    by_cases hk : k = X
    · rw [hk]; exact hdK
    · rw [E.dimS_eq_coeff h k hk]; exact natCast_mem K _
  have hθK : ∀ k, θ k ∈ K := by
    intro k
    obtain ⟨i, _, hi⟩ := hζ.eq_pow_of_pow_eq_one (hθM k)
    rw [← hi]
    exact pow_mem hζK _
  have hmemν : ∀ j i, E.fsInd j i ∈ K := by
    intro j i
    have hns := E.ns_trace n Zs θ hsimple hirr hcomplete hθ j i
    have hfs : E.fsInd j i = (∑ k, θ k ^ j *
        (∑ l, E.dimS l * (finrank ℂ (E.S l ⟶ (Zs k).1) : ℂ)) *
          (finrank ℂ (E.S i ⟶ (Zs k).1) : ℂ)) / (∑ l, E.dimS l ^ 2) := by
      have hD0 := E.globalDim_ne_zero'
      rw [← hns]; field_simp
    rw [hfs]
    exact K.div_mem (K.sum_mem fun k _ => K.mul_mem (K.mul_mem (pow_mem (hθK k) _)
      (K.sum_mem fun l _ => K.mul_mem (hdimK l) (natCast_mem K _))) (natCast_mem K _))
      (K.sum_mem fun l _ => pow_mem (hdimK l) _)
  -- the unit of the centre
  obtain ⟨u, ⟨eu⟩⟩ := hcomplete _ E.centre_unit_simple
  have hmultu := E.finrank_S_centre_unit eu
  have hθu : θ u = 1 :=
    E.twist_eq_one_of_unit_mult h hirrd hsimple hirr hcomplete hθ _ hM hθM u
      (by rw [hmultu]; simp)
  -- the summand of the conjugate character
  obtain ⟨kV, hkV1, hkVd, hkVom⟩ := E.exists_conj_summand h hirrd hsimple hirr hcomplete
  obtain ⟨hkV, hmultV⟩ := E.conj_summand_spec h hirrd (Zs kV) hkV1 hkVd
  have hθV : θ kV = 1 :=
    E.twist_eq_one_of_unit_mult h hirrd hsimple hirr hcomplete hθ _ hM hθM kV
      (by rw [hkV1]; simp)
  have hne : u ≠ kV :=
    (E.conj_summand_ne_unit h hirrd hsimple hirr hcomplete hθ kV u hkVom ⟨eu.symm⟩).symm
  have h4 : 2 ∣ Nm → 4 ∣ M := by
    intro h2
    exact ⟨M1 * MK * s, by rw [hMdef, ht, ite_eq_left_of_eq_true _ _ (eq_true h2)]; ring⟩
  have hshare : ∀ z : Fin n, (∑ c ∈ Finset.univ.erase X,
      (R.N X X c : ℂ) * (finrank ℂ (E.S c ⟶ (Zs z).1) : ℂ)) ≠ 0 → ∃ y, θ z = θK y := by
    intro z hz
    have hpos : 0 < E.aZ X (Zs z) := by
      rw [Nat.pos_iff_ne_zero]
      intro h0
      apply hz
      have hcast : ((E.aZ X (Zs z) : ℕ) : ℂ) = ∑ c ∈ Finset.univ.erase X,
          (R.N X X c : ℂ) * (finrank ℂ (E.S c ⟶ (Zs z).1) : ℂ) := by
        simp only [SphericalRealization.aZ]
        push_cast
        exact (Finset.sum_subtype (Finset.univ.erase X) (by simp)
          (fun c => (R.N X X c : ℂ) * (finrank ℂ (E.S c ⟶ (Zs z).1) : ℂ))).symm
      rw [← hcast, h0, Nat.cast_zero]
    obtain ⟨y, hy⟩ := hshareE (Zs z) (hsimple z) hpos (θ z) (hθ z)
    exact ⟨y, hy.symm⟩
  have hMKdvd : MK ∣ M := ⟨M1 * s * t, by rw [hMdef]; ring⟩
  exact ⟨{
    Z := Fin n
    M := M
    ζ := ζ
    hζ := hζ
    hM_cauchy := hcauchy
    c := c
    s := s
    hcs := hcs
    hs := hs
    hsM := hsM
    θ := θ
    hθ := hθM
    mult := fun z i => finrank ℂ (E.S i ⟶ (Zs z).1)
    ν := E.fsInd
    ns := fun j i => E.ns_trace n Zs θ hsimple hirr hcomplete hθ j i
    ν_unit := E.fsInd_unit
    ν1 := E.fsInd_one
    ν2_selfdual := E.fsInd_two_selfDual
    ν2_not_selfdual := E.fsInd_two_not_selfDual
    no_nontrivial_selfdual := hsd
    mem_θ := hθK
    mem_d := hdK
    mem_ν := hmemν
    k := finrank ℂ (E.S X ⟶ (Zs kV).1)
    hk := hkV
    ν0 := fun i => rfl
    z₁ := u
    hθ₁ := hθu
    mult₁ := hmultu
    zV := kV
    hzV := hne
    hθV := hθV
    multV := hmultV
    ZK := Fin nK
    θK := θK
    hθK := hθKM
    dimK := dimK
    hK := hK }, rfl, rfl, h4, MK, hMKdvd, hMKp, hθMK, hshare⟩

end SphericalRealization

end AutoTQFT
