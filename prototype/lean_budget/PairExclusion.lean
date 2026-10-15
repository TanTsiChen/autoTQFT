import PairCertificate
import CentreDataEvenBuild

/-!
# Exclusion of even centre data from a per-pair certificate

`isEmpty_centreDataEven_of_pairCert`: see the module docstring of `PairCertificate.lean`.
The hypotheses `hloc` and `hbranch` are finite decidable checks, discharged by
`decide +kernel` for each concrete pair.
-/

namespace AutoTQFT

open Finset EvenCert EvenCert.PairCert

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- **Core exclusion.** `g = gFold` is the square root of `s` built from `w` and the Gauss sums
of `Pg`. If every functional of `certs` is `≤ 1` on the coordinates of every root of unity
whose order involves only the Cauchy primes (`hcoord`), and every admissible branch of the first
two moments has a functional exceeding the remaining mass (`hbr`), there are no even centre
data. -/
theorem isEmpty_centreDataEven_of_coordBound (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) {N k f s : ℕ} (w : TwoPart)
    (Pg : List ℕ) (certs : List Q4)
    (hN : R.rankOneN X = N) (hκ : R.rankOneKappa X = N * k)
    (hdisc : (N * k) ^ 2 + 4 * N = f ^ 2 * s)
    (hPg0 : ∀ p ∈ Pg, p.Prime ∧ p ≠ 2)
    (hsg : w.sq * chi4 Pg.prod * (Pg.prod : ℤ) = s)
    (hcoord : ∀ (L : Type) [Field L] [NumberField L] (ω : L) (K : ℕ), 0 < K →
      IsPrimitiveRoot ω K → 16 * Pg.prod ∣ K → ∀ y ∈ certs, ∀ (ξ : L) (M : ℕ), 0 < M →
      ξ ^ M = 1 → (∀ q : ℕ, q.Prime → q ∣ M → q ∣ N * ((N * k) ^ 2 + 4 * N)) →
      evalF y (coords (gFold ω K w Pg) ξ) ≤ 1)
    (hbr : ∀ ε ν t : ℤ, (ε = 1 ∨ ε = -1) → (ν = 1 ∨ ν = -1) → |t| ≤ N →
      tAdmissible N t = true → ∃ y ∈ certs, massW N k < certVal k f s y ε ν t) :
    IsEmpty (CentreDataEven E X) := by
  refine ⟨fun D => ?_⟩
  classical
  have hN0' : 0 < R.rankOneN X := h.one_le_rankOneN
  have hN0 : 0 < N := hN ▸ hN0'
  have hirrS := E.dimS_not_rational F h hirr
  have hk : D.k = k := by
    have := D.hk
    rw [hN, hκ] at this
    exact (Nat.eq_of_mul_eq_mul_left hN0 this).symm
  -- the cyclotomic field `ℚ(ζ_{C M})`, `C = 16 ∏ Pg`
  set M := D.M with hMdef
  have hM : 0 < M := NeZero.pos _
  set C := 16 * Pg.prod with hCdef
  have hC : 0 < C := Nat.mul_pos (by norm_num) (List.prod_pos fun q hq => (hPg0 q hq).1.pos)
  set K' := C * M with hK'def
  have hK' : 0 < K' := Nat.mul_pos hC hM
  have hζ' := Complex.isPrimitiveRoot_exp K' hK'.ne'
  set ζ' := Complex.exp (2 * Real.pi * Complex.I / K') with hζ'def
  let Lb : IntermediateField ℚ ℂ := IntermediateField.adjoin ℚ {ζ'}
  have hint : IsIntegral ℚ ζ' := (hζ'.isIntegral hK').tower_top
  have : FiniteDimensional ℚ Lb := IntermediateField.adjoin.finiteDimensional hint
  have : NumberField Lb := ⟨⟩
  let ζb : Lb := ⟨ζ', IntermediateField.mem_adjoin_simple_self ℚ ζ'⟩
  have hζb : IsPrimitiveRoot ζb K' :=
    hζ'.of_map_of_injective (f := Lb.val) Subtype.val_injective
  have hmem : D.ζ ∈ Lb := by
    have hprim : IsPrimitiveRoot (ζ' ^ C) M := hζ'.pow hK' hK'def
    obtain ⟨i, -, hi⟩ := hprim.eq_pow_of_pow_eq_one D.hζ.pow_eq_one
    rw [← hi]
    apply pow_mem
    apply pow_mem
    exact IntermediateField.mem_adjoin_simple_self ℚ ζ'
  have hle : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ) ≤ Lb :=
    IntermediateField.adjoin_simple_le_iff.mpr hmem
  let ι := IntermediateField.inclusion hle
  have hιc (x : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)) : ((ι x : Lb) : ℂ) = (x : ℂ) := rfl
  have h16 : 16 ∣ K' := Dvd.dvd.mul_right (dvd_mul_right 16 _) M
  have hPg : ∀ p ∈ Pg, p.Prime ∧ p ≠ 2 ∧ p ∣ K' := fun p hp =>
    ⟨(hPg0 p hp).1, (hPg0 p hp).2,
      ((List.dvd_prod hp).trans (dvd_mul_left _ 16)).trans (dvd_mul_right C M)⟩
  -- the square root `g` of `s`
  set g : Lb := gFold ζb K' w Pg with hgdef
  have hodd' : Pg.prod % 2 = 1 := odd_prod_of_odd Pg fun p hp =>
    ((hPg0 p hp).1.eq_two_or_odd).resolve_left (hPg0 p hp).2
  have hgsq : g ^ 2 = (s : Lb) := by
    rw [hgdef, gFold_sq hK' hζb h16 w Pg hPg, chi4_eq _ hodd', hsg]
    push_cast; rfl
  have hsq : ∀ r : ℚ, r ^ 2 ≠ (s : ℚ) := by
    intro r hr
    apply hirrS
    have hq := E.dimS_X_quadratic h
    rw [hN, hκ] at hq
    have hdiscC : ((N * k : ℕ) : ℂ) ^ 2 + 4 * (N : ℂ) = (f : ℂ) ^ 2 * (s : ℂ) := by
      exact_mod_cast hdisc
    have hrC : ((r : ℚ) : ℂ) ^ 2 = (s : ℂ) := by exact_mod_cast hr
    have e2 : (2 * E.dimS X - ((N * k : ℕ) : ℂ)) ^ 2 = ((f : ℂ) * (r : ℂ)) ^ 2 := by
      rw [mul_pow, hrC]
      linear_combination 4 * hq + hdiscC
    rcases sq_eq_sq_iff_eq_or_eq_neg.mp e2 with h1 | h1
    · refine ⟨(((N * k : ℕ) : ℚ) + f * r) / 2, ?_⟩
      rw [eq_ratCast]
      push_cast at h1 ⊢
      linear_combination -h1 / 2
    · refine ⟨(((N * k : ℕ) : ℚ) - f * r) / 2, ?_⟩
      rw [eq_ratCast]
      push_cast at h1 ⊢
      linear_combination -h1 / 2
  have hg0 : ntr g = 0 :=
    ntr_eq_zero_of_sq_rat (q := (s : ℚ)) (by rw [hgsq]; push_cast; rfl) hsq
  -- the spherical dimension and the sign `ε`
  set θ : Lb := ι ⟨E.dimS X, D.mem_d⟩ with hθdef
  have hθc : (θ : ℂ) = E.dimS X := rfl
  have hquad : θ ^ 2 = (N : Lb) + ((N * k : ℕ) : Lb) * θ := by
    apply Subtype.ext
    have := E.dimS_X_quadratic h
    rw [hN, hκ] at this
    push_cast
    rw [hθc]
    push_cast at this
    exact this
  have hθ0 : (2 * θ - ((N * k : ℕ) : Lb)) ^ 2 = ((f : Lb) * g) ^ 2 := by
    have hcsL : ((N * k : ℕ) : Lb) ^ 2 + 4 * N = (f : Lb) ^ 2 * s := by exact_mod_cast hdisc
    rw [mul_pow, hgsq]
    linear_combination 4 * hquad + hcsL
  obtain ⟨ε, hε, hθε⟩ : ∃ ε : ℤ, (ε = 1 ∨ ε = -1) ∧
      2 * θ - ((N * k : ℕ) : Lb) = (ε : Lb) * ((f : Lb) * g) := by
    rcases sq_eq_sq_iff_eq_or_eq_neg.mp hθ0 with h1 | h1
    · exact ⟨1, Or.inl rfl, by rw [h1]; simp⟩
    · exact ⟨-1, Or.inr rfl, by rw [h1]; simp⟩
  -- the branch
  obtain ⟨ν, hν, hνc⟩ : ∃ ν : ℤ, (ν = 1 ∨ ν = -1) ∧ (ν : ℂ) = D.ν 2 X := by
    rcases D.ν2_selfdual X h.self_dual with h1 | h1
    · exact ⟨1, Or.inl rfl, by simp [h1]⟩
    · exact ⟨-1, Or.inr rfl, by simp [h1]⟩
  obtain ⟨t, htc, htb, hadm⟩ := D.exists_t_two h
  rw [hN] at htb hadm
  obtain ⟨y, hy, hval⟩ := hbr ε ν t hε hν htb hadm
  -- the functionals
  let T : Lb →ₗ[ℚ] ℚ := ntr
  let Tg : Lb →ₗ[ℚ] ℚ := T ∘ₗ LinearMap.mulRight ℚ g
  let Λ₁ := (y.1 • T + y.2.1 • Tg) ∘ₗ ι.toLinearMap
  let Λ₂ := (y.2.2.1 • T + y.2.2.2 • Tg) ∘ₗ ι.toLinearMap
  have hcov : ∀ q : ℕ, q.Prime → q ∣ M → q ∣ N * ((N * k) ^ 2 + 4 * N) := by
    intro q hq hqM
    have := D.hM_cauchy q hq hqM
    rwa [hN, hκ] at this
  have hΛ : ∀ ξ : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ),
      ξ ^ D.M = 1 → Λ₁ ξ + Λ₂ (ξ ^ 2) ≤ 1 := by
    intro ξ hξ
    have hη : (ι ξ) ^ M = 1 := by rw [← map_pow, hξ, map_one]
    have := hcoord Lb ζb K' hK' hζb (dvd_mul_right C M) y hy (ι ξ) M hM hη hcov
    simp only [evalF, coords] at this
    simp only [Λ₁, Λ₂, T, Tg, LinearMap.comp_apply, LinearMap.add_apply, LinearMap.smul_apply,
      AlgHom.toLinearMap_apply, LinearMap.mulRight_apply, smul_eq_mul, map_pow]
    linarith
  have hdual := D.weak_duality h hN0' hirrS Λ₁ Λ₂ hΛ
  -- the two moments in the coordinates `a + b g`
  have hθεc : 2 * E.dimS X - ((N * k : ℕ) : ℂ) = (ε : ℂ) * ((f : ℂ) * (g : ℂ)) := by
    have := congrArg (fun x : Lb => (x : ℂ)) hθε
    push_cast at this
    rw [hθc] at this
    push_cast
    exact this
  have htwo : ((2 : Lb) : ℂ) = 2 := map_ofNat Lb.val 2
  have hP1 : ι (D.P 1) = ((-(k : ℚ) ^ 2 / 2 : ℚ) : Lb) +
      ((-((ε : ℚ) * f * k) / 2 : ℚ) : Lb) * g := by
    apply Subtype.ext
    rw [hιc, D.coe_P_one h hN0' hirrS, hk, hκ]
    push_cast [htwo]
    push_cast at hθεc
    linear_combination (-(k : ℂ) / 2) * hθεc
  have hP2 : ι (D.P 2) = ((-(k : ℚ) ^ 2 / 2 : ℚ) : Lb) +
      (((ε : ℚ) * f * ((ν : ℚ) - (k : ℚ) * t / 2) : ℚ) : Lb) * g := by
    apply Subtype.ext
    rw [hιc, D.coe_P, D.moments_at h hN0' hirrS 2, hk, hκ, ← hνc, ← htc]
    push_cast [htwo]
    push_cast at hθεc
    linear_combination ((ν : ℂ) - (k : ℂ) * (t : ℂ) / 2) * hθεc
  obtain ⟨c1, c2⟩ := ntr_coords hgsq hg0 (-(k : ℚ) ^ 2 / 2) (-((ε : ℚ) * f * k) / 2)
  obtain ⟨c3, c4⟩ := ntr_coords hgsq hg0 (-(k : ℚ) ^ 2 / 2)
    ((ε : ℚ) * f * ((ν : ℚ) - (k : ℚ) * t / 2))
  have hvalue : Λ₁ (D.P 1) + Λ₂ (D.P 2) = certVal k f s y ε ν t := by
    simp only [Λ₁, Λ₂, Tg, T, LinearMap.comp_apply, LinearMap.add_apply, LinearMap.smul_apply,
      AlgHom.toLinearMap_apply, LinearMap.mulRight_apply, smul_eq_mul]
    rw [hP1, hP2, c1, c2, c3, c4, certVal]
    ring
  rw [hvalue, hN, hk] at hdual
  have : massW N k = 2 * (N : ℚ) + ((N : ℚ) ^ 2 - 1) * (k : ℚ) ^ 2 / 2 := rfl
  linarith

/-- **Per-pair certificate exclusion.** Let `κ = N k` and `κ² + 4N = f² s`, let `Pg` and `Pe` be
lists of distinct odd primes with `w² χ₄(∏ Pg) ∏ Pg = s` and every prime of `N (κ² + 4N)` in
`{2} ∪ Pg ∪ Pe`. If every functional of `certs` is `≤ 1` on each closed-form coordinate tuple
(`localCheck`) and every admissible branch of the first two moments has a functional exceeding
the remaining mass (`branchCheck`), there are no even centre data. -/
theorem isEmpty_centreDataEven_of_pairCert (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) {N k f s e : ℕ} (w : TwoPart)
    (Pg Pe : List ℕ) (certs : List Q4)
    (hN : R.rankOneN X = N) (hκ : R.rankOneKappa X = N * k)
    (hdisc : (N * k) ^ 2 + 4 * N = f ^ 2 * s)
    (hprime : ∀ p ∈ Pg ++ Pe, p.Prime) (hodd : ∀ p ∈ Pg ++ Pe, p ≠ 2) (hnd : (Pg ++ Pe).Nodup)
    (hsg : w.sq * chi4 Pg.prod * (Pg.prod : ℤ) = s)
    (hcover : N * ((N * k) ^ 2 + 4 * N) ∣ (2 * Pg.prod * Pe.prod) ^ e)
    (hloc : localCheck certs (profL w Pg Pe) = true)
    (hbranch : branchCheck N k f s certs = true) :
    IsEmpty (CentreDataEven E X) := by
  have hPg0 : ∀ p ∈ Pg, p.Prime ∧ p ≠ 2 := fun p hp =>
    ⟨hprime p (List.mem_append_left _ hp), hodd p (List.mem_append_left _ hp)⟩
  have hPe : ∀ q ∈ Pe, q.Prime ∧ q ≠ 2 := fun q hq =>
    ⟨hprime q (List.mem_append_right _ hq), hodd q (List.mem_append_right _ hq)⟩
  refine isEmpty_centreDataEven_of_coordBound E F X h hirr w Pg certs hN hκ hdisc hPg0 hsg ?_
    (fun ε ν t hε hν ht hadm => branchCheck_spec hbranch ε ν t hε hν ht hadm)
  intro L _ _ ω K hK hω hCK y hy ξ M hM hξ hcov
  have h16 : 16 ∣ K := (dvd_mul_right 16 _).trans hCK
  have hPg : ∀ p ∈ Pg, p.Prime ∧ p ≠ 2 ∧ p ∣ K := fun p hp =>
    ⟨(hPg0 p hp).1, (hPg0 p hp).2, ((List.dvd_prod hp).trans (dvd_mul_left _ 16)).trans hCK⟩
  have hcov' : ∀ q : ℕ, q.Prime → q ∣ M → q ∣ 2 * Pg.prod * Pe.prod := fun q hq hqM =>
    hq.dvd_of_dvd_pow ((hcov q hq hqM).trans hcover)
  exact localCheck_spec hloc hy (coords_mem_profL hK hω h16 w Pg Pe hPg hPe hnd hM hξ hcov')

/-- **Per-pair certificate exclusion, bound form.** As `isEmpty_centreDataEven_of_pairCert`, but
without listing the other Cauchy primes: every prime outside `{2} ∪ Pg` is assumed to exceed `B`,
and the functionals are checked on the tuples of `2` and `Pg` together with `|·| ≤ B`
(`localCheckB`). The branch condition is stated propositionally, so that it can be proved for a
whole family of pairs. -/
theorem isEmpty_centreDataEven_of_pairCertBound (E : SphericalRealization R) (F : FPDim R)
    (X : ι) (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) {N k f s B : ℕ}
    (w : TwoPart) (Pg : List ℕ) (certs : List Q4)
    (hN : R.rankOneN X = N) (hκ : R.rankOneKappa X = N * k)
    (hdisc : (N * k) ^ 2 + 4 * N = f ^ 2 * s)
    (hPg0 : ∀ p ∈ Pg, p.Prime ∧ p ≠ 2) (hnd : Pg.Nodup)
    (hsg : w.sq * chi4 Pg.prod * (Pg.prod : ℤ) = s) (hB0 : 0 < B)
    (hB : ∀ q : ℕ, q.Prime → q ≠ 2 → q ∉ Pg → B + 1 ≤ q)
    (hloc : localCheckB certs (profL w Pg []) B = true)
    (hbr : ∀ ε ν t : ℤ, (ε = 1 ∨ ε = -1) → (ν = 1 ∨ ν = -1) → |t| ≤ N →
      tAdmissible N t = true → ∃ y ∈ certs, massW N k < certVal k f s y ε ν t) :
    IsEmpty (CentreDataEven E X) := by
  refine isEmpty_centreDataEven_of_coordBound E F X h hirr w Pg certs hN hκ hdisc hPg0 hsg ?_ hbr
  intro L _ _ ω K hK hω hCK y hy ξ M hM hξ _
  have h16 : 16 ∣ K := (dvd_mul_right 16 _).trans hCK
  have hPg : ∀ p ∈ Pg, p.Prime ∧ p ≠ 2 ∧ p ∣ K := fun p hp =>
    ⟨(hPg0 p hp).1, (hPg0 p hp).2, ((List.dvd_prod hp).trans (dvd_mul_left _ 16)).trans hCK⟩
  obtain ⟨c, hc, τ, hτ, he⟩ := coords_eq_smul_of_bound hK hω h16 w Pg hPg hnd hB0 hB hM hξ
  have hc' : c ∈ profL w Pg [] := by simpa [profL] using hc
  obtain ⟨h1, h2⟩ := localCheckB_spec hloc hy hc'
  rw [he, evalF_smul4]
  rcases hτ with rfl | hτ
  · rw [one_mul]; exact h1
  · have hBpos : (0 : ℚ) < B := by exact_mod_cast hB0
    calc τ * evalF y c ≤ |τ * evalF y c| := le_abs_self _
      _ = |τ| * |evalF y c| := abs_mul _ _
      _ ≤ 1 / B * B := mul_le_mul hτ h2 (abs_nonneg _) (by positivity)
      _ = 1 := by field_simp

/-- **Per-pair certificate exclusion, spherical form**: no spherical realization with irrational
`d_X`, `rankOneN X = N` and `rankOneKappa X = N k`. -/
theorem no_sphericalRealization_of_pairCert (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) {N k f s e : ℕ} (w : TwoPart)
    (Pg Pe : List ℕ) (certs : List Q4)
    (hN : R.rankOneN X = N) (hκ : R.rankOneKappa X = N * k)
    (hdisc : (N * k) ^ 2 + 4 * N = f ^ 2 * s)
    (hprime : ∀ p ∈ Pg ++ Pe, p.Prime) (hodd : ∀ p ∈ Pg ++ Pe, p ≠ 2) (hnd : (Pg ++ Pe).Nodup)
    (hsg : w.sq * chi4 Pg.prod * (Pg.prod : ℤ) = s)
    (hcover : N * ((N * k) ^ 2 + 4 * N) ∣ (2 * Pg.prod * Pe.prod) ^ e)
    (hloc : localCheck certs (profL w Pg Pe) = true)
    (hbranch : branchCheck N k f s certs = true) : False := by
  obtain ⟨D⟩ := E.centreDataEven_nonempty h (E.dimS_not_rational F h hirr)
  exact (isEmpty_centreDataEven_of_pairCert E F X h hirr w Pg Pe certs hN hκ hdisc hprime hodd
    hnd hsg hcover hloc hbranch).false D

end AutoTQFT
