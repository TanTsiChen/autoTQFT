import OstrikSummand

/-!
# Consequences of the induced-unit summand

For a spherical realization of a rank-one extension with irrational `d = dim X`:

* `conj_summand_spec`: the summand `V` of the conjugate character has `F V = 𝟙 + k X` with
  `κ = N k`; in particular `rankOneN_dvd_kappa` (Dong–Schopieray Lemma 4.3, spherical case);
* `twist_eq_one_of_unit_mult`: every simple summand of `I 𝟙` has twist one (Ostrik Thm 2.5),
  derived from the Ng–Schauenburg formula for the unit;
* `conj_summand_ne_unit`: `V` is not the unit.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure Module Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R) {X : ι}

variable {n : ℕ} {Zs : Fin n → Center E.C}

theorem N_XX_unit (h : R.IsRankOneExtension X) : R.N X X R.unit = 1 := by
  rw [R.pairing, h.self_dual, ite_eq_left rfl]

/-- If the unit multiplicity of `T` is `m`, then `A(T) ≥ m`. -/
theorem le_Acf (h : R.IsRankOneExtension X) (T : Center E.C) :
    finrank ℂ (E.S R.unit ⟶ T.1) ≤ E.Acf X T := by
  unfold Acf
  have hmem : R.unit ∈ univ.erase X := Finset.mem_erase.mpr ⟨h.ne_unit.symm, Finset.mem_univ _⟩
  calc finrank ℂ (E.S R.unit ⟶ T.1) = R.N X X R.unit * finrank ℂ (E.S R.unit ⟶ T.1) := by
        rw [N_XX_unit h, one_mul]
    _ ≤ _ := Finset.single_le_sum (f := fun c => R.N X X c * finrank ℂ (E.S c ⟶ T.1))
        (fun _ _ => Nat.zero_le _) hmem

/-- **The forgetful image of the summand of the conjugate character**: `κ = N k` and
`F V = 𝟙 + k X`. -/
theorem conj_summand_spec (h : R.IsRankOneExtension X)
    (hirrd : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (V : Center E.C)
    (hV1 : finrank ℂ (E.S R.unit ⟶ V.1) = 1)
    (hVd : (R.rankOneN X : ℂ) * E.dZ V = (R.rankOneN X : ℂ) + (R.rankOneKappa X : ℂ) * E.dimS X) :
    R.rankOneKappa X = R.rankOneN X * finrank ℂ (E.S X ⟶ V.1) ∧
      ∀ i, finrank ℂ (E.S i ⟶ V.1) =
        if i = R.unit then 1 else if i = X then finrank ℂ (E.S X ⟶ V.1) else 0 := by
  rw [E.dZ_eq_AB h] at hVd
  obtain ⟨h1, h2⟩ := QuadConj.int_lin hirrd
    ((R.rankOneN X : ℤ) * E.Acf X V - R.rankOneN X)
    ((R.rankOneN X : ℤ) * E.Bcf X V - R.rankOneKappa X) (by push_cast; linear_combination hVd)
  have hN := h.one_le_rankOneN
  have hA : E.Acf X V = 1 := by
    have : (R.rankOneN X : ℤ) * E.Acf X V = R.rankOneN X * 1 := by linarith
    have := mul_left_cancel₀ (by exact_mod_cast (show R.rankOneN X ≠ 0 by omega)) this
    exact_mod_cast this
  have hB : R.rankOneKappa X = R.rankOneN X * E.Bcf X V := by
    have : (R.rankOneN X : ℤ) * E.Bcf X V = R.rankOneKappa X := by linarith
    exact_mod_cast this.symm
  refine ⟨hB, fun i => ?_⟩
  split_ifs with hi hiX
  · rw [hi, hV1]
  · rw [hiX]
  · -- the remaining integral summands vanish
    have hmemU : R.unit ∈ univ.erase X :=
      Finset.mem_erase.mpr ⟨h.ne_unit.symm, Finset.mem_univ _⟩
    have hmemi : i ∈ (univ.erase X).erase R.unit :=
      Finset.mem_erase.mpr ⟨hi, Finset.mem_erase.mpr ⟨hiX, Finset.mem_univ _⟩⟩
    unfold Acf at hA
    rw [← Finset.add_sum_erase _ _ hmemU, N_XX_unit h, hV1, one_mul] at hA
    have hrest : ∑ c ∈ (univ.erase X).erase R.unit, R.N X X c * finrank ℂ (E.S c ⟶ V.1) = 0 := by
      omega
    have := (Finset.sum_eq_zero_iff.mp hrest) i hmemi
    rcases Nat.mul_eq_zero.mp this with h0 | h0
    · exfalso
      have hd := E.dimS_ne_zero i
      rw [E.dimS_eq_coeff h i hiX, h0, Nat.cast_zero] at hd
      exact hd rfl
    · exact h0

/-- **Dong–Schopieray Lemma 4.3, spherical case**: `N ∣ κ`. -/
theorem rankOneN_dvd_kappa (h : R.IsRankOneExtension X)
    (hirrd : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) : R.rankOneN X ∣ R.rankOneKappa X := by
  obtain ⟨n, Zs, hsimple, hirr, hcomplete⟩ := E.centre_finite_simples
  obtain ⟨k, hk1, hkd, -⟩ := E.exists_conj_summand h hirrd hsimple hirr hcomplete
  exact ⟨_, (E.conj_summand_spec h hirrd (Zs k) hk1 hkd).1⟩

/-- **Ostrik Thm 2.5 for the simple summands of `I 𝟙`**: a simple of the list with nonzero
unit multiplicity has twist one. -/
theorem twist_eq_one_of_unit_mult (h : R.IsRankOneExtension X)
    (hirrd : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) {θ : Fin n → ℂ}
    (hθ : ∀ k, twistMor (Zs k) = θ k • 𝟙 (Zs k).1) (M0 : ℕ) (hM0 : M0 ≠ 0)
    (hθM0 : ∀ k, θ k ^ M0 = 1) (l : Fin n) (hl : finrank ℂ (E.S R.unit ⟶ (Zs l).1) ≠ 0) :
    θ l = 1 := by
  set D := ∑ i, E.dimS i ^ 2 with hD
  set m : Fin n → ℕ := fun k => finrank ℂ (E.S R.unit ⟶ (Zs k).1) with hm
  have hns : ∀ j, D = ∑ k, θ k ^ j * E.dZ (Zs k) * m k := by
    intro j
    have := E.ns_trace n Zs θ hsimple hirr hcomplete hθ j R.unit
    rw [E.fsInd_unit, mul_one] at this
    rw [hD, this]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [dZ, sc_dimR_eq_sum]
  have hsum : (M0 : ℂ) * D = ∑ k, (if θ k = 1 then (M0 : ℂ) else 0) * E.dZ (Zs k) * m k := by
    calc (M0 : ℂ) * D = ∑ j ∈ range M0, D := by simp
      _ = ∑ j ∈ range M0, ∑ k, θ k ^ j * E.dZ (Zs k) * m k :=
          Finset.sum_congr rfl fun j _ => hns j
      _ = ∑ k, (∑ j ∈ range M0, θ k ^ j) * E.dZ (Zs k) * m k := by
          rw [Finset.sum_comm]
          simp only [Finset.sum_mul]
      _ = _ := by simp only [geomSumRoot (hθM0 _)]
  have h0 := hns 0
  simp only [pow_zero, one_mul] at h0
  have hdiff : ∑ k, (if θ k = 1 then (0 : ℂ) else 1) * E.dZ (Zs k) * m k = 0 := by
    have hM0' : (M0 : ℂ) ≠ 0 := by exact_mod_cast hM0
    apply mul_left_cancel₀ hM0'
    rw [mul_zero, Finset.mul_sum]
    have : ∑ k, (M0 : ℂ) * ((if θ k = 1 then (0 : ℂ) else 1) * E.dZ (Zs k) * m k) =
        (M0 : ℂ) * D - ∑ k, (if θ k = 1 then (M0 : ℂ) else 0) * E.dZ (Zs k) * m k := by
      rw [h0, Finset.mul_sum, ← Finset.sum_sub_distrib]
      refine Finset.sum_congr rfl fun k _ => ?_
      split_ifs <;> ring
    rw [this, hsum, sub_self]
  by_contra hθl
  set P : Finset (Fin n) := univ.filter fun k => θ k ≠ 1 with hP
  have hdiff' : ((∑ k ∈ P, m k * E.Acf X (Zs k) : ℕ) : ℂ) +
      ((∑ k ∈ P, m k * E.Bcf X (Zs k) : ℕ) : ℂ) * E.dimS X = 0 := by
    rw [← hdiff, hP, Finset.sum_filter, Finset.sum_filter]
    push_cast
    rw [Finset.sum_mul, ← Finset.sum_add_distrib]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [E.dZ_eq_AB h]
    by_cases hk : θ k = 1 <;> simp [hk]; ring
  obtain ⟨hA, -⟩ := QuadConj.int_lin hirrd _ _ (by exact_mod_cast hdiff')
  have hA' : ∑ k ∈ P, m k * E.Acf X (Zs k) = 0 := by exact_mod_cast hA
  have hlP : l ∈ P := by rw [hP]; simp [hθl]
  have := (Finset.sum_eq_zero_iff.mp hA') l hlP
  have hle := E.le_Acf h (Zs l)
  rcases Nat.mul_eq_zero.mp this with h1 | h1
  · exact hl h1
  · exact hl (by omega)

theorem dZ_of_iso_unit (T : Center E.C) (e : T ≅ 𝟙_ (Center E.C)) : E.dZ T = 1 := by
  have h1 := dimR_congr ((Center.forget E.C).mapIso e)
  change dimR T.1 = dimR (𝟙_ E.C) at h1
  rw [dZ, h1, dimR_unit, E.sc_id]

/-- **The summand of the conjugate character is not the unit.** -/
theorem conj_summand_ne_unit (h : R.IsRankOneExtension X)
    (hirrd : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) {θ : Fin n → ℂ}
    (hθ : ∀ k, twistMor (Zs k) = θ k • 𝟙 (Zs k).1) (k u : Fin n)
    (hk : ∀ T, E.om (Zs k) T = E.psiC X T) (hu : Nonempty (Zs u ≅ 𝟙_ (Center E.C))) :
    k ≠ u := by
  rintro rfl
  obtain ⟨e⟩ := hu
  have hdu := E.dZ_of_iso_unit (Zs k) e
  have hsu := E.sE_unitLabel hsimple hirr hcomplete k ⟨e⟩
  have hB : ∀ l, E.Bcf X (Zs l) = 0 := by
    intro l
    have h1 := hsu (Zs l)
    rw [E.sE_eq_om _ _ (hsimple k), hk, hdu, mul_one, psiC, E.dZ_eq_AB h] at h1
    have h2 : (E.Bcf X (Zs l) : ℂ) * ((R.rankOneKappa X : ℂ) - 2 * E.dimS X) = 0 := by
      linear_combination h1
    rcases mul_eq_zero.mp h2 with h3 | h3
    · exact_mod_cast h3
    · exfalso
      apply hirrd
      refine ⟨(R.rankOneKappa X : ℚ) / 2, ?_⟩
      simp only [eq_ratCast, Rat.cast_div, Rat.cast_natCast, Rat.cast_ofNat]
      linear_combination (1 / 2 : ℂ) * h3
  have hns := E.ns_trace n Zs θ hsimple hirr hcomplete hθ 0 X
  have hzero : ∀ l, (finrank ℂ (E.S X ⟶ (Zs l).1) : ℂ) = 0 := by
    intro l
    have := hB l
    simp only [Bcf] at this
    rw [this, Nat.cast_zero]
  simp only [hzero, mul_zero, Finset.sum_const_zero] at hns
  change (∑ i, E.dimS i ^ 2) * E.dimS X = 0 at hns
  rcases mul_eq_zero.mp hns with h3 | h3
  · exact E.globalDim_ne_zero' h3
  · exact hirrd ⟨0, by rw [h3]; simp⟩

end SphericalRealization

end AutoTQFT
