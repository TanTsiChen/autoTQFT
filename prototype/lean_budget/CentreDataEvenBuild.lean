import CentreDataExists
import OstrikConsequences
import IntegralPartCentre
import EvenBridge

/-!
# Assembly of `CentreDataEven`

`centreDataEven_nonempty` builds `CentreDataEven E X` for a spherical realization of a
rank-one extension with irrational spherical dimension of `X`, extending the construction of
`CentreData` (`CentreDataBuild.lean`) field by field:

* `k`, `hk`: Dong–Schopieray Lemma 4.3, from the summand `V ⊂ I 𝟙` of the conjugate dimension
  character (`exists_conj_summand`, `conj_summand_spec`);
* `ν0`: the convention `ν₀ = dim` of `fsInd`;
* `z₁`, `hθ₁`, `mult₁`: the unit of the centre;
* `zV`, `hzV`, `hθV`, `multV`: the summand `V` (Ostrik), `F V = 𝟙 + k X`;
* `ZK`, `θK`, `hθK`, `dimK`, `hK`: the centre of the integral part (`integralPart_centre`); the
  common modulus `M` is enlarged by the order of its twists, whose prime divisors divide `N`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure Module

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R) {X : ι}

/-- The forgetful image of the unit of the centre is the unit. -/
theorem finrank_S_centre_unit {T : Center E.C} (e : 𝟙_ (Center E.C) ≅ T) (i : ι) :
    finrank ℂ (E.S i ⟶ T.1) = if i = R.unit then 1 else 0 := by
  obtain ⟨uu⟩ := E.unit_iso
  have e' : T.1 ≅ E.S R.unit := ((Center.forget E.C).mapIso e).symm ≪≫ uu.symm
  rw [(Linear.homCongr ℂ (Iso.refl (E.S i)) e').finrank_eq, E.finrank_hom]

/-- **Assembly of `CentreDataEven`.** -/
theorem centreDataEven_nonempty (h : R.IsRankOneExtension X)
    (hirrd : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) : Nonempty (CentreDataEven E X) := by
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
  obtain ⟨nK, θK, dimK, MK, hMK0, hθMK, hMKp, hK⟩ := E.integralPart_centre h
  -- the squarefree decomposition
  obtain ⟨c, s, hcs, hs⟩ := exists_sq_mul_squarefree (R.rankOneKappa X ^ 2 + 4 * R.rankOneN X)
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
      · exact dvd_trans h2 (dvd_trans ⟨c ^ 2, by rw [← hcs]; ring⟩ (dvd_mul_left _ _))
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
      exact squarefree_part_mod_four hcs.symm hκ
  have hdK : E.dimS X ∈ K := E.dimS_X_mem h hcs.symm K hsqrt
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
  exact ⟨{
    Z := Fin n
    M := M
    ζ := ζ
    hζ := hζ
    hM_cauchy := hcauchy
    c := c
    s := s
    hcs := hcs.symm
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
    hK := hK }⟩

/-- **Dong–Schopieray Lemma 4.3 for a spherical realization**: if `R` admits a spherical
realization, `X` spans a rank-one extension and its FP dimension is irrational, then `N ∣ κ`.
The categorifiable version `ds_lemma_4_3` additionally needs a spherical structure on an
arbitrary fusion category realizing `R`. -/
theorem ds_lemma_4_3_spherical (E : SphericalRealization R) (F : FPDim R) (h : R.IsRankOneExtension X)
    (hirr : Irrational (F.d X)) : R.rankOneN X ∣ R.rankOneKappa X :=
  E.rankOneN_dvd_kappa h (E.dimS_not_rational F h hirr)

end SphericalRealization

end AutoTQFT
