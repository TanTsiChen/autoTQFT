import SubIndicator

/-!
# The centre of the integral part of a rank-one extension

For a spherical realization `E` of a rank-one extension, the full fusion subcategory `K`
spanned by the simples other than `X` carries the inherited spherical structure
(`SubSph.subSph`). Applying the Drinfeld-centre results (finiteness of simples, twists of
finite order, the Cauchy theorem and the Ng–Schauenburg indicator formula) inside `K` and
weighting by the dimensions `d_c` (NS eq. (5.1)) gives `integralPart_centre`.
-/

noncomputable section

namespace AutoTQFT

open CategoryTheory CategoryTheory.Limits MonoidalCategory PivotalStructure Module Finset

namespace SphericalRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- **Cauchy theorem, integral global dimension**: if the global dimension is a natural number
`Dn`, every prime dividing the order of a twist of a centre simple divides `Dn`. -/
theorem prime_dvd_globalDim_of_dvd_orderOf (E : SphericalRealization R) (Dn : ℕ)
    (hDn : (∑ i, E.dimS i ^ 2) = (Dn : ℂ)) {n : ℕ}
    {Zs : Fin n → Center E.C} (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) {θ : Fin n → ℂ}
    (hθ : ∀ k, twistMor (Zs k) = θ k • 𝟙 (Zs k).1) (M0 : ℕ) (hM0 : M0 ≠ 0)
    (hθM0 : ∀ k, θ k ^ M0 = 1) (p : ℕ) (hp : p.Prime) (k : Fin n)
    (hpk : p ∣ orderOf (θ k)) : p ∣ Dn := by
  by_contra hpN
  have : Fact p.Prime := ⟨hp⟩
  have hcop : Nat.Coprime p Dn :=
    Nat.coprime_comm.mp ((Nat.Prime.coprime_iff_not_dvd hp).mpr hpN).symm
  obtain ⟨u, v, huv⟩ := (Nat.isCoprime_iff_coprime.mpr hcop.symm)
  have hD : (∑ i, E.dimS i ^ 2) * (u : ℂ) = 1 + p * (-(v : ℂ)) := by
    have h2 : ((u * Dn + v * p : ℤ) : ℂ) = 1 := by rw [huv]; simp
    push_cast at h2
    rw [hDn]
    linear_combination h2
  obtain ⟨b, m, hpm, hM0eq⟩ := Nat.exists_eq_pow_mul_and_not_dvd hM0 p hp.one_lt.ne'
  have hm : ∀ l, θ l ^ m = 1 := fun l =>
    E.twist_pow_coprime hsimple hirr hcomplete hθ p _ _ (isIntegral_intCast u)
      (by simpa using isIntegral_intCast (R := ℤ) (B := ℂ) (-v)) hD b m
      (fun l => by rw [← hM0eq]; exact hθM0 l) l
  exact hpm (dvd_trans hpk (orderOf_dvd_of_pow_eq_one (hm k)))

/-- **Twists of a centre of integral global dimension**: a common nonzero order `M` of all
twists of a complete irredundant list of centre simples, whose prime divisors divide the global
dimension. -/
theorem exists_twist_modulus (E : SphericalRealization R) (Dn : ℕ)
    (hDn : (∑ i, E.dimS i ^ 2) = (Dn : ℂ)) {n : ℕ}
    {Zs : Fin n → Center E.C} (hsimple : ∀ k, Simple (Zs k))
    (hirr : ∀ k l, Nonempty (Zs k ≅ Zs l) → k = l)
    (hcomplete : ∀ Z : Center E.C, Simple Z → ∃ k, Nonempty (Z ≅ Zs k)) {θ : Fin n → ℂ}
    (hθ : ∀ k, twistMor (Zs k) = θ k • 𝟙 (Zs k).1) :
    ∃ M : ℕ, M ≠ 0 ∧ (∀ k, θ k ^ M = 1) ∧ ∀ p : ℕ, p.Prime → p ∣ M → p ∣ Dn := by
  choose Mk hMk0 hMk using fun k => E.twist_root_of_unity (Zs k) (hsimple k) (θ k) (hθ k)
  have hM0 : ∏ k, Mk k ≠ 0 := Finset.prod_ne_zero_iff.mpr fun k _ => hMk0 k
  have hθM0 : ∀ k, θ k ^ (∏ k, Mk k) = 1 := by
    intro k
    obtain ⟨t, ht⟩ := Finset.dvd_prod_of_mem Mk (Finset.mem_univ k)
    rw [ht, pow_mul, hMk k, one_pow]
  have hfin : ∀ k, IsOfFinOrder (θ k) := fun k =>
    isOfFinOrder_iff_pow_eq_one.mpr ⟨Mk k, Nat.pos_of_ne_zero (hMk0 k), hMk k⟩
  refine ⟨∏ k, orderOf (θ k), Finset.prod_ne_zero_iff.mpr fun k _ => (hfin k).orderOf_pos.ne',
    fun k => ?_, fun p hp hpM => ?_⟩
  · obtain ⟨t, ht⟩ := Finset.dvd_prod_of_mem (fun k => orderOf (θ k)) (Finset.mem_univ k)
    rw [ht, pow_mul, pow_orderOf_eq_one, one_pow]
  · obtain ⟨k, _, hk⟩ := (Prime.dvd_finsetProd_iff hp.prime _).mp hpM
    exact E.prime_dvd_globalDim_of_dvd_orderOf Dn hDn hsimple hirr hcomplete hθ _ hM0 hθM0 p hp
      k hk

/-- **The centre of the integral part** `K = {c ≠ X}` of a rank-one extension: its simples
have twists of a common order `M` (with prime divisors dividing `N`) and positive integer
dimensions `dim Y = ∑_c d_c [F_K Y : c]`, and the Ng–Schauenburg formula inside `K`, weighted by
the dimensions `d_c = N_{XX}^c` (NS eq. (5.1)), reads `N t_j = ∑_Y (dim Y)² θ_Y^j`. -/
theorem integralPart_centre (E : SphericalRealization R) {X : ι}
    (h : R.IsRankOneExtension X) :
    ∃ (nK : ℕ) (θK : Fin nK → ℂ) (dimK : Fin nK → ℕ) (MK : ℕ), MK ≠ 0 ∧
      (∀ y, θK y ^ MK = 1) ∧ (∀ p : ℕ, p.Prime → p ∣ MK → p ∣ R.rankOneN X) ∧
      ∀ j, (R.rankOneN X : ℂ) * (∑ c ∈ univ.erase X, (R.N X X c : ℂ) * E.fsInd j c) =
        ∑ y, (dimK y : ℂ) ^ 2 * θK y ^ j := by
  classical
  have : Fact (R.IsSubring (fun c => c ≠ X)) := ⟨h.isSubring_compl⟩
  let E' := SubSph.subSph E (fun c => c ≠ X)
  have hdn : ∀ l : {c // c ≠ X}, E'.dimS l = (R.N X X l.1 : ℂ) := by
    intro l
    rw [SubSph.subSph_dimS, E.dimS_eq_coeff h l.1 l.2]
  have hDn : (∑ l, E'.dimS l ^ 2) = (R.rankOneN X : ℂ) := by
    rw [R.rankOneN_eq_sum_subtype X]
    push_cast
    simp only [hdn]
  obtain ⟨n, Zs, hsimple, hirr, hcomplete⟩ := E'.centre_finite_simples
  choose θ hθ using fun k => E'.twistMor_scalar (Zs k) (hsimple k)
  obtain ⟨MK, hMK0, hθMK, hMKp⟩ :=
    E'.exists_twist_modulus (R.rankOneN X) hDn hsimple hirr hcomplete hθ
  let dimK : Fin n → ℕ := fun y =>
    ∑ l : {c // c ≠ X}, R.N X X l.1 * finrank ℂ (E'.S l ⟶ (Zs y).1)
  refine ⟨n, θ, dimK, MK, hMK0, hθMK, hMKp, fun j => ?_⟩
  have hdimK : ∀ y, (∑ l, E'.dimS l * (finrank ℂ (E'.S l ⟶ (Zs y).1) : ℂ)) = (dimK y : ℂ) := by
    intro y
    simp only [dimK, hdn]
    push_cast
    rfl
  have hns : ∀ l : {c // c ≠ X}, (R.rankOneN X : ℂ) * E.fsInd j l.1 =
      ∑ y, θ y ^ j * (dimK y : ℂ) * (finrank ℂ (E'.S l ⟶ (Zs y).1) : ℂ) := by
    intro l
    rw [← SubSph.subSph_fsInd E (fun c => c ≠ X) j l, ← hDn,
      E'.ns_trace n Zs θ hsimple hirr hcomplete hθ j l]
    simp only [hdimK]
  have hsub : (∑ c ∈ univ.erase X, (R.N X X c : ℂ) * E.fsInd j c) =
      ∑ l : {c // c ≠ X}, (R.N X X l.1 : ℂ) * E.fsInd j l.1 :=
    Finset.sum_subtype (univ.erase X) (by simp) (fun c => (R.N X X c : ℂ) * E.fsInd j c)
  rw [hsub, Finset.mul_sum]
  calc ∑ l : {c // c ≠ X}, (R.rankOneN X : ℂ) * ((R.N X X l.1 : ℂ) * E.fsInd j l.1)
      = ∑ l : {c // c ≠ X}, (R.N X X l.1 : ℂ) *
          ∑ y, θ y ^ j * (dimK y : ℂ) * (finrank ℂ (E'.S l ⟶ (Zs y).1) : ℂ) := by
        refine Finset.sum_congr rfl fun l _ => ?_
        rw [← hns l]; ring
    _ = ∑ y, θ y ^ j * (dimK y : ℂ) *
          ∑ l : {c // c ≠ X}, (R.N X X l.1 : ℂ) * (finrank ℂ (E'.S l ⟶ (Zs y).1) : ℂ) := by
        simp only [Finset.mul_sum]
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl fun y _ => Finset.sum_congr rfl fun l _ => ?_
        ring
    _ = ∑ y, (dimK y : ℂ) ^ 2 * θ y ^ j := by
        refine Finset.sum_congr rfl fun y _ => ?_
        have : (∑ l : {c // c ≠ X}, (R.N X X l.1 : ℂ) * (finrank ℂ (E'.S l ⟶ (Zs y).1) : ℂ)) =
            (dimK y : ℂ) := by
          simp only [dimK]; push_cast; rfl
        rw [this]; ring

end SphericalRealization

end AutoTQFT
