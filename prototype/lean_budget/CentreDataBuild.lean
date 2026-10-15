import CauchyCentre
import SqrtCyclotomic
import SphericalBridge

/-!
# Assembly of `CentreData`

`centreData_of_selfdual` builds `CentreData E X` for a spherical realization of a rank-one
extension from the Drinfeld-centre results of layers 1, 2 and 2b, the Cauchy theorem
(`CauchyCentre.lean`) and the square roots in cyclotomic fields (`SqrtCyclotomic.lean`),
given the self-duality restriction of Ng–Schauenburg Cor. 8.2, which is the field
`no_nontrivial_selfdual`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure Module

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace SphericalRealization

variable (E : SphericalRealization R) {X : ι}

/-- The global dimension `D = 2N + κ d` of a rank-one extension times its conjugate
`2N + κ (κ - d)` is the norm `N (κ² + 4N)`. -/
theorem globalDim_mul_conj (h : R.IsRankOneExtension X) :
    (∑ i, E.dimS i ^ 2) * (2 * (R.rankOneN X : ℂ) +
        (R.rankOneKappa X : ℂ) * ((R.rankOneKappa X : ℂ) - E.dimS X)) =
      ((R.rankOneN X * (R.rankOneKappa X ^ 2 + 4 * R.rankOneN X) : ℕ) : ℂ) := by
  rw [E.dimS_sq_sum_rankOne h]
  have hq := E.dimS_X_quadratic h
  push_cast
  linear_combination (2 * (R.rankOneN X : ℂ) - (R.rankOneKappa X : ℂ) * E.dimS X) * hq

/-- **Cauchy theorem for a rank-one extension**: every prime dividing the order of a twist of
a simple object of the centre divides `N (κ² + 4N)`. -/
theorem prime_dvd_norm_of_dvd_orderOf (h : R.IsRankOneExtension X) {n : ℕ}
    {Zs : Fin n → Center E.C} (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) {θ : Fin n → ℂ}
    (hθ : ∀ k, twistMor (Zs k) = θ k • 𝟙 (Zs k).1) (M0 : ℕ) (hM0 : M0 ≠ 0)
    (hθM0 : ∀ k, θ k ^ M0 = 1) (p : ℕ) (hp : p.Prime) (k : Fin n)
    (hpk : p ∣ orderOf (θ k)) :
    p ∣ R.rankOneN X * (R.rankOneKappa X ^ 2 + 4 * R.rankOneN X) := by
  set Nm := R.rankOneN X * (R.rankOneKappa X ^ 2 + 4 * R.rankOneN X) with hNm
  by_contra hpN
  have : Fact p.Prime := ⟨hp⟩
  have hcop : Nat.Coprime p Nm := (Nat.coprime_comm.mp ((Nat.Prime.coprime_iff_not_dvd hp).mpr hpN).symm)
  obtain ⟨u, v, huv⟩ := (Nat.isCoprime_iff_coprime.mpr hcop.symm)
  set D' := 2 * (R.rankOneN X : ℂ) +
    (R.rankOneKappa X : ℂ) * ((R.rankOneKappa X : ℂ) - E.dimS X)
  have hD'int : IsIntegral ℤ D' := by
    refine IsIntegral.add ((isIntegral_natCast 2).mul (isIntegral_natCast _)) ?_
    exact (isIntegral_natCast _).mul ((isIntegral_natCast _).sub (E.isIntegral_dimS X))
  have hx : IsIntegral ℤ ((u : ℂ) * D') := (isIntegral_intCast u).mul hD'int
  have hD : (∑ i, E.dimS i ^ 2) * ((u : ℂ) * D') = 1 + p * (-(v : ℂ)) := by
    have h1 := E.globalDim_mul_conj h
    have h2 : ((u * Nm + v * p : ℤ) : ℂ) = 1 := by rw [huv]; simp
    push_cast at h2
    rw [mul_left_comm, h1]
    linear_combination h2
  obtain ⟨b, m, hpm, hM0eq⟩ := Nat.exists_eq_pow_mul_and_not_dvd hM0 p hp.one_lt.ne'
  have hm : ∀ l, θ l ^ m = 1 := fun l =>
    E.twist_pow_coprime hsimple hirr hcomplete hθ p _ _ hx
      (by simpa using isIntegral_intCast (R := ℤ) (B := ℂ) (-v)) hD b m
      (fun l => by rw [← hM0eq]; exact hθM0 l) l
  exact hpm (dvd_trans hpk (orderOf_dvd_of_pow_eq_one (hm k)))

/-- `s ≡ 1 (mod 4)` from `κ² + 4N = c² s` with `κ` odd. -/
theorem squarefree_part_mod_four {κ N c s : ℕ} (hcs : κ ^ 2 + 4 * N = c ^ 2 * s)
    (hκ : κ % 2 = 1) : s % 4 = 1 := by
  have h1 : (κ ^ 2 + 4 * N) % 4 = 1 := by
    rw [Nat.add_mod, Nat.pow_mod]
    have : κ % 4 = 1 ∨ κ % 4 = 3 := by omega
    rcases this with h | h <;> rw [h] <;> simp [Nat.mul_mod_right]
  rw [hcs] at h1
  have hc : c % 2 = 1 := by
    rcases Nat.even_or_odd c with ⟨e, he⟩ | hc
    · exfalso
      rw [he, Nat.mul_mod, Nat.pow_mod] at h1
      have : (e + e) % 4 = 0 ∨ (e + e) % 4 = 2 := by omega
      rcases this with h | h <;> rw [h] at h1 <;> simp at h1
    · exact Nat.odd_iff.mp hc
  rw [Nat.mul_mod, Nat.pow_mod] at h1
  have : c % 4 = 1 ∨ c % 4 = 3 := by omega
  rcases this with h | h <;> rw [h] at h1 <;> norm_num at h1 <;> omega

/-- **The dimension of `X` lies in `ℚ(ζ)`**, given a square root of `s` there. -/
theorem dimS_X_mem (h : R.IsRankOneExtension X) {c s : ℕ}
    (hcs : R.rankOneKappa X ^ 2 + 4 * R.rankOneN X = c ^ 2 * s) (K : IntermediateField ℚ ℂ)
    (hr : ∃ r ∈ K, r ^ 2 = (s : ℂ)) : E.dimS X ∈ K := by
  have hq := E.dimS_X_quadratic h
  set d := E.dimS X
  set κ := (R.rankOneKappa X : ℂ)
  have hsq : (2 * d - κ) ^ 2 = (c : ℂ) ^ 2 * s := by
    have : ((R.rankOneKappa X ^ 2 + 4 * R.rankOneN X : ℕ) : ℂ) = ((c ^ 2 * s : ℕ) : ℂ) := by
      rw [hcs]
    push_cast at this
    rw [← this]
    linear_combination 4 * hq
  obtain ⟨r, hrK, hr2⟩ := hr
  have h2 : (2 * d - κ - c * r) * (2 * d - κ + c * r) = 0 := by
    linear_combination hsq - (c : ℂ) ^ 2 * hr2
  have hκK : κ ∈ K := natCast_mem K _
  have hcK : (c : ℂ) ∈ K := natCast_mem K _
  have hcrK : (c : ℂ) * r ∈ K := K.mul_mem hcK hrK
  rcases mul_eq_zero.mp h2 with h3 | h3
  · have : d = (κ + c * r) / 2 := by linear_combination h3 / 2
    rw [this]
    exact K.div_mem (K.add_mem hκK hcrK) (ofNat_mem K 2)
  · have : d = (κ - c * r) / 2 := by linear_combination h3 / 2
    rw [this]
    exact K.div_mem (K.sub_mem hκK hcrK) (ofNat_mem K 2)

/-- **Assembly of `CentreData`** from the self-duality restriction of NS Cor. 8.2. -/
theorem centreData_of_selfdual (h : R.IsRankOneExtension X)
    (hsd : Odd (R.rankOneN X) → ∀ c, c ≠ X → R.dual c = c → c = R.unit) :
    Nonempty (CentreData E X) := by
  classical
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
  -- the squarefree decomposition
  obtain ⟨c, s, hcs, hs⟩ := exists_sq_mul_squarefree (R.rankOneKappa X ^ 2 + 4 * R.rankOneN X)
  have hs0 : s ≠ 0 := by rintro rfl; exact not_squarefree_zero hs
  -- the modulus
  set t : ℕ := if 2 ∣ Nm then 4 else 1 with ht
  have ht0 : t ≠ 0 := by rw [ht]; split_ifs <;> norm_num
  set M := M1 * s * t with hMdef
  have hM : M ≠ 0 := mul_ne_zero (mul_ne_zero hM10 hs0) ht0
  have : NeZero M := ⟨hM⟩
  have hζ := Complex.isPrimitiveRoot_exp M hM
  set ζ := Complex.exp (2 * Real.pi * Complex.I / M)
  set K := IntermediateField.adjoin ℚ ({ζ} : Set ℂ)
  have hζK : ζ ∈ K := IntermediateField.mem_adjoin_simple_self ℚ ζ
  have hθM : ∀ k, θ k ^ M = 1 := by
    intro k
    rw [hMdef, mul_assoc, pow_mul, hθM1 k, one_pow]
  have hsM : s ∣ M := ⟨M1 * t, by rw [hMdef]; ring⟩
  have hcauchy : ∀ p : ℕ, p.Prime → p ∣ M → p ∣ Nm := by
    intro p hp hpM
    rcases (Nat.Prime.dvd_mul hp).mp hpM with h1 | h1
    · rcases (Nat.Prime.dvd_mul hp).mp h1 with h2 | h2
      · exact hM1p p hp h2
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
      refine ⟨M1, ?_⟩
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
  have hD0 := E.globalDim_ne_zero
  have hθK : ∀ k, θ k ∈ K := by
    intro k
    obtain ⟨i, _, hi⟩ := hζ.eq_pow_of_pow_eq_one (hθM k)
    rw [← hi]
    exact pow_mem hζK _
  refine ⟨{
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
    mem_ν := ?_ }⟩
  intro j i
  have hns := E.ns_trace n Zs θ hsimple hirr hcomplete hθ j i
  have hfs : E.fsInd j i = (∑ k, θ k ^ j *
      (∑ l, E.dimS l * (finrank ℂ (E.S l ⟶ (Zs k).1) : ℂ)) *
        (finrank ℂ (E.S i ⟶ (Zs k).1) : ℂ)) / (∑ l, E.dimS l ^ 2) := by
    rw [← hns]; field_simp
  rw [hfs]
  refine K.div_mem (K.sum_mem fun k _ => K.mul_mem (K.mul_mem (pow_mem (hθK k) _)
    (K.sum_mem fun l _ => K.mul_mem (hdimK l) (natCast_mem K _))) (natCast_mem K _))
    (K.sum_mem fun l _ => pow_mem (hdimK l) _)

end SphericalRealization

end AutoTQFT
