import CentreDataEvenGram
import CentreInventory
import AbelianInventory
import BudgetPointed

/-!
# `CentreDataEven` with the categorical inventory (pointed `K`)

A copy of `centreDataEven_exists_gram` whose conclusion also records, for pointed `K` (and
irrational `d`), the two categorical inputs of the uniform inventory, proved in
`CentreInventory.lean` (`centre_simple_a_le_two`): every centre simple has `a_Z ≤ 2`, and
`a_Z = 2` forces `b_Z = k`. With `CentreDataEven.inventory` (`AbelianInventory.lean`) this gives
the uniform inventory unconditionally (`centreDataEven_inventory_unconditional`).
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure Module

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R) {X : ι}

/-- **Assembly of `CentreDataEven` with the Gram identity and the categorical inventory.** -/
theorem centreDataEven_exists_inventory (h : R.IsRankOneExtension X)
    (hpt : ∀ c, c ≠ X → R.N X X c = 1)
    (hirrd : E.dimS X ∉ Set.range (algebraMap ℚ ℂ)) {c s : ℕ}
    (hcs : R.rankOneKappa X ^ 2 + 4 * R.rankOneN X = c ^ 2 * s) (hs : Squarefree s) :
    ∃ D : CentreDataEven E X, D.IsGram ∧ D.ν = E.fsInd ∧ D.s = s ∧
      (2 ∣ R.rankOneN X * (R.rankOneKappa X ^ 2 + 4 * R.rankOneN X) → 4 ∣ D.M) ∧
      ∃ MK : ℕ, MK ∣ D.M ∧ (∀ p : ℕ, p.Prime → p ∣ MK → p ∣ R.rankOneN X) ∧
        (∀ y, D.θK y ^ MK = 1) ∧ (∀ z, D.a z ≠ 0 → ∃ y, D.θ z = D.θK y) ∧
      (∀ z, ∑ c : {c : ι // c ≠ X}, D.mult z c ≤ 2) ∧
      (∀ z, ∑ c : {c : ι // c ≠ X}, D.mult z c = 2 → D.mult z X = D.k) := by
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
  -- the categorical inventory (`centre_simple_a_le_two`)
  have hinv : ∀ z : Fin n, (∑ c : {c : ι // c ≠ X}, finrank ℂ (E.S c ⟶ (Zs z).1) ≤ 2) ∧
      (∑ c : {c : ι // c ≠ X}, finrank ℂ (E.S c ⟶ (Zs z).1) = 2 →
        R.rankOneN X * finrank ℂ (E.S X ⟶ (Zs z).1) = R.rankOneKappa X) := by
    intro z
    have hsub : ∑ c : {c : ι // c ≠ X}, finrank ℂ (E.S c ⟶ (Zs z).1) =
        ∑ c ∈ Finset.univ.erase X, finrank ℂ (E.S c ⟶ (Zs z).1) :=
      (Finset.sum_subtype (Finset.univ.erase X) (p := fun c => c ≠ X) (by simp)
        (fun c => finrank ℂ (E.S c ⟶ (Zs z).1))).symm
    rw [hsub]
    have := hsimple z
    by_cases h0 : ∑ c ∈ Finset.univ.erase X, finrank ℂ (E.S c ⟶ (Zs z).1) = 0
    · rw [h0]; exact ⟨by norm_num, by omega⟩
    · obtain ⟨g, hg, hgz⟩ := Finset.exists_ne_zero_of_sum_ne_zero h0
      exact E.centre_simple_a_le_two h hpt hirrd (Zs z) g (Finset.ne_of_mem_erase hg) hgz
  refine ⟨{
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
    hK := hK }, fun c e => E.gram_list hsimple hirr hcomplete c e, rfl, rfl, h4, MK, hMKdvd, hMKp,
    hθMK, hshare, fun z => (hinv z).1, fun z hz => ?_⟩
  have hN0 : R.rankOneN X ≠ 0 := by
    have := rankOneN_ne_zero h hpt
    exact_mod_cast this
  have h1 := (hinv z).2 hz
  have h2 := (hinv kV).2
  change finrank ℂ (E.S X ⟶ (Zs z).1) = finrank ℂ (E.S X ⟶ (Zs kV).1)
  have h3 : R.rankOneN X * finrank ℂ (E.S X ⟶ (Zs z).1) =
      R.rankOneN X * finrank ℂ (E.S X ⟶ (Zs kV).1) := by rw [h1, hkV]
  exact Nat.eq_of_mul_eq_mul_left (Nat.pos_of_ne_zero hN0) h3

/-- **The uniform inventory, unconditionally** (abelian pointed `K`; route eq. (5)). Let `E` be a
spherical realization of a rank-one extension with pointed integral part `K`, `κ = N k`, `N, k ≥ 1`,
and `κ² + 4N = c² s` with `s` squarefree. Then there are even centre data `D` (with `D.k = k` and
the Gram identity) such that, for every `g ∈ K`: every `[F Z : g] ≤ 1`; exactly two centre simples
with `a_Z = 1` lie over `g` (the singletons `g + b X`, `g + (k - b) X`), their `X`-multiplicities
add up to `k`; and exactly `N - 1` simples with `a_Z = 2` lie over `g` (the pairs `g + h + k X`).
The categorical inputs `a_Z ≤ 2`, `a_Z = 2 ⇒ b_Z = k` are `centre_simple_a_le_two`; the
irrationality of `d` is automatic (`dimS_not_rational_of_kappa_eq`), and so is the commutativity
of `K` (`pointed_comm_of_irrational`). -/
theorem centreDataEven_inventory_unconditional (h : R.IsRankOneExtension X)
    (hpt : ∀ c, c ≠ X → R.N X X c = 1) (k : ℕ) (hκ : R.rankOneKappa X = R.rankOneN X * k)
    (hN : 1 ≤ R.rankOneN X) (hk : 1 ≤ k) {c s : ℕ}
    (hcs : R.rankOneKappa X ^ 2 + 4 * R.rankOneN X = c ^ 2 * s) (hs : Squarefree s) :
    ∃ D : CentreDataEven E X, D.IsGram ∧ D.k = k ∧ ∀ g : {c : ι // c ≠ X},
      (∀ z, D.mult z g ≤ 1) ∧
      (Finset.univ.filter fun z => (∑ e : {c : ι // c ≠ X}, D.mult z e) = 1 ∧
        D.mult z g = 1).card = 2 ∧
      (∑ z ∈ Finset.univ.filter (fun z => (∑ e : {c : ι // c ≠ X}, D.mult z e) = 1 ∧
        D.mult z g = 1), D.mult z X) = k ∧
      (Finset.univ.filter fun z => (∑ e : {c : ι // c ≠ X}, D.mult z e) = 2 ∧
        D.mult z g = 1).card + 1 = R.rankOneN X := by
  have hirr := E.dimS_not_rational_of_kappa_eq h k hκ hN hk
  have hcomm := E.pointed_comm_of_irrational h hpt hirr
  obtain ⟨D, hD, -, -, -, -, -, -, -, -, ha, hb⟩ := E.centreDataEven_exists_inventory h hpt hirr hcs hs
  have hDk : D.k = k := by
    have := D.hk
    rw [hκ] at this
    exact (Nat.eq_of_mul_eq_mul_left (by omega) this).symm
  refine ⟨D, hD, hDk, fun g => ?_⟩
  have := D.inventory hD h hpt hcomm ha hb g
  rw [hDk] at this
  exact this

end SphericalRealization

end AutoTQFT
