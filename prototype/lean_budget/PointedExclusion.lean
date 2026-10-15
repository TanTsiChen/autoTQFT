import PairExclusion
import CentreDataEvenFS
import InvertibleIndicator

/-!
# Exclusions for a pointed integral part

If the integral part `K = {c ≠ X}` of a rank-one extension is pointed (`d_c = N_{XX}^c = 1` for
every `c ≠ X`), then every self-dual `c ∈ K` has `ν₂(c) = 1` (`InvertibleIndicator.lean`), so
the indicator aggregate `t₂ = ∑_{c ≠ X} d_c ν₂(c)` is the number of self-dual objects of `K`; in
particular `t₂ ≥ 1` (`t_two_pos_of_pointed`). This removes the branches `t ≤ 0` from the
per-pair two-moment certificates (`no_sphericalRealization_of_pairCertPointed`).

For `N ≤ 4` the integral part is automatically pointed (`pointed_of_rankOneN_le_four`).
-/

namespace AutoTQFT

open Finset EvenCert EvenCert.PairCert

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- **Core exclusion with a constraint on `t₂`.** As `isEmpty_centreDataEven_of_coordBound`
(`PairExclusion.lean`), for a given `D`, where the branch check is only required on the values
`t` of `t₂` allowed by a predicate `P` that `D` is known to satisfy. -/
theorem false_of_coordBound_pred (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) (D : CentreDataEven E X)
    {N k f s : ℕ} (w : TwoPart) (Pg : List ℕ) (certs : List Q4) (P : ℤ → Prop)
    (hN : R.rankOneN X = N) (hκ : R.rankOneKappa X = N * k)
    (hdisc : (N * k) ^ 2 + 4 * N = f ^ 2 * s)
    (hPg0 : ∀ p ∈ Pg, p.Prime ∧ p ≠ 2)
    (hsg : w.sq * chi4 Pg.prod * (Pg.prod : ℤ) = s)
    (hcoord : ∀ (L : Type) [Field L] [NumberField L] (ω : L) (K : ℕ), 0 < K →
      IsPrimitiveRoot ω K → 16 * Pg.prod ∣ K → ∀ y ∈ certs, ∀ (ξ : L) (M : ℕ), 0 < M →
      ξ ^ M = 1 → (∀ q : ℕ, q.Prime → q ∣ M → q ∣ N * ((N * k) ^ 2 + 4 * N)) →
      evalF y (coords (gFold ω K w Pg) ξ) ≤ 1)
    (hP : ∀ t : ℤ, (t : ℂ) = D.t 2 → P t)
    (hbr : ∀ ε ν t : ℤ, (ε = 1 ∨ ε = -1) → (ν = 1 ∨ ν = -1) → |t| ≤ N →
      tAdmissible N t = true → P t → ∃ y ∈ certs, massW N k < certVal k f s y ε ν t) :
    False := by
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
  obtain ⟨y, hy, hval⟩ := hbr ε ν t hε hν htb hadm (hP t htc)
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

/-- Executable branch check restricted to the branches with `t ≥ 1`. -/
def branchCheckPos (N k f s : ℕ) (certs : List Q4) : Bool :=
  [(1 : ℤ), -1].all fun ε => [(1 : ℤ), -1].all fun ν =>
    (List.range (2 * N + 1)).all fun i =>
      let t : ℤ := (i : ℤ) - N
      !(tAdmissible N t) || decide (t < 1) ||
        certs.any fun y => decide (massW N k < certVal k f s y ε ν t)

theorem branchCheckPos_spec {N k f s : ℕ} {certs : List Q4}
    (hc : branchCheckPos N k f s certs = true) (ε ν t : ℤ) (hε : ε = 1 ∨ ε = -1)
    (hν : ν = 1 ∨ ν = -1) (ht : |t| ≤ N) (hadm : tAdmissible N t = true) (hpos : 1 ≤ t) :
    ∃ y ∈ certs, massW N k < certVal k f s y ε ν t := by
  simp only [branchCheckPos, List.all_eq_true, List.mem_cons, List.not_mem_nil, or_false,
    forall_eq_or_imp, forall_eq, List.mem_range, Bool.or_eq_true, Bool.not_eq_true',
    List.any_eq_true, decide_eq_true_eq] at hc
  have key : ∀ ε' ν', (ε' = 1 ∨ ε' = -1) → (ν' = 1 ∨ ν' = -1) →
      ∀ i < 2 * N + 1, (tAdmissible N ((i : ℤ) - N) = false ∨ (i : ℤ) - N < 1) ∨
        ∃ y ∈ certs, massW N k < certVal k f s y ε' ν' ((i : ℤ) - N) := by
    rintro ε' ν' (rfl | rfl) (rfl | rfl)
    · exact hc.1.1
    · exact hc.1.2
    · exact hc.2.1
    · exact hc.2.2
  have hi : (t + N).toNat < 2 * N + 1 := by
    rw [abs_le] at ht
    omega
  have e : ((t + N).toNat : ℤ) - N = t := by
    rw [abs_le] at ht
    omega
  rcases key ε ν hε hν _ hi with (h | h) | h
  · rw [e, hadm] at h
    exact absurd h (by simp)
  · rw [e] at h; omega
  · rwa [e] at h

namespace SphericalRealization

variable (E : SphericalRealization R) {X : ι}

/-- **`t₂ ≥ 1` for a pointed integral part.** If `d_c = 1` for every `c ≠ X` and the indicators
of `D` are the Frobenius–Schur indicators, then the integer `t₂ = ∑_{c ≠ X} d_c ν₂(c)` is the
number of self-dual `c ≠ X`, hence at least one. -/
theorem t_two_pos_of_pointed (h : R.IsRankOneExtension X) (D : CentreDataEven E X)
    (hDν : D.ν = E.fsInd) (hpt : ∀ c, c ≠ X → R.N X X c = 1) :
    ∀ t : ℤ, (t : ℂ) = D.t 2 → 1 ≤ t := by
  classical
  intro t ht
  have hterm : ∀ c ∈ univ.erase X, (R.N X X c : ℂ) * D.ν 2 c =
      ((if R.dual c = c then 1 else 0 : ℕ) : ℂ) := by
    intro c hc
    have hcX := Finset.ne_of_mem_erase hc
    rw [hpt c hcX, hDν]
    by_cases hd : R.dual c = c
    · rw [E.fsInd_two_eq_one_of_coeff_one h c hcX (hpt c hcX) hd]; simp [hd]
    · rw [E.fsInd_two_not_selfDual c hd]; simp [hd]
  have hsum : D.t 2 = ((∑ c ∈ univ.erase X, (if R.dual c = c then 1 else 0 : ℕ) : ℕ) : ℂ) := by
    rw [CentreDataEven.t, Finset.sum_congr rfl hterm]; push_cast; rfl
  rw [hsum] at ht
  have htn : t = ((∑ c ∈ univ.erase X, (if R.dual c = c then 1 else 0 : ℕ) : ℕ) : ℤ) := by
    exact_mod_cast ht
  rw [htn]
  have hunit : R.unit ∈ univ.erase X := Finset.mem_erase.mpr ⟨h.ne_unit.symm, mem_univ _⟩
  have : 1 ≤ ∑ c ∈ univ.erase X, (if R.dual c = c then 1 else 0 : ℕ) := by
    calc 1 = (if R.dual R.unit = R.unit then 1 else 0 : ℕ) := by simp [R.dual_unit]
      _ ≤ _ := Finset.single_le_sum (f := fun c => (if R.dual c = c then 1 else 0 : ℕ))
          (fun _ _ => Nat.zero_le _) hunit
  exact_mod_cast this

end SphericalRealization

/-- For `N ≤ 4` the integral part of a rank-one extension is pointed. -/
theorem FusionRingData.IsRankOneExtension.pointed_of_rankOneN_le_four {R : FusionRingData ι}
    {X : ι} (h : R.IsRankOneExtension X) (hN : R.rankOneN X ≤ 4) :
    ∀ c, c ≠ X → R.N X X c = 1 := by
  classical
  intro c hc
  have hdu : R.N X X R.unit = 1 := by rw [R.pairing, h.self_dual]; simp
  by_cases hcu : c = R.unit
  · rw [hcu, hdu]
  have h1 := h.one_le_coeff c hc
  have hle : R.N X X R.unit ^ 2 + R.N X X c ^ 2 ≤ R.rankOneN X := by
    unfold FusionRingData.rankOneN
    rw [← Finset.sum_pair (f := fun c => R.N X X c ^ 2) (Ne.symm hcu)]
    exact Finset.sum_le_sum_of_subset (by
      intro x hx
      simp only [Finset.mem_insert, Finset.mem_singleton] at hx
      rcases hx with rfl | rfl
      · exact Finset.mem_erase.mpr ⟨h.ne_unit.symm, Finset.mem_univ _⟩
      · exact Finset.mem_erase.mpr ⟨hc, Finset.mem_univ _⟩)
  rw [hdu] at hle
  by_contra hne
  have h2 : 2 ≤ R.N X X c := by omega
  nlinarith

/-- **Per-pair certificate exclusion for a pointed integral part.** As
`no_sphericalRealization_of_pairCert`, with the branch check required only for `t ≥ 1`, under
the hypothesis that `d_c = 1` for every `c ≠ X`. -/
theorem no_sphericalRealization_of_pairCertPointed (E : SphericalRealization R) (F : FPDim R)
    (X : ι) (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) {N k f s e : ℕ}
    (w : TwoPart) (Pg Pe : List ℕ) (certs : List Q4)
    (hN : R.rankOneN X = N) (hκ : R.rankOneKappa X = N * k)
    (hdisc : (N * k) ^ 2 + 4 * N = f ^ 2 * s) (hs : Squarefree s)
    (hprime : ∀ p ∈ Pg ++ Pe, p.Prime) (hodd : ∀ p ∈ Pg ++ Pe, p ≠ 2) (hnd : (Pg ++ Pe).Nodup)
    (hsg : w.sq * chi4 Pg.prod * (Pg.prod : ℤ) = s)
    (hcover : N * ((N * k) ^ 2 + 4 * N) ∣ (2 * Pg.prod * Pe.prod) ^ e)
    (hpt : ∀ c, c ≠ X → R.N X X c = 1)
    (hloc : localCheck certs (profL w Pg Pe) = true)
    (hbranch : branchCheckPos N k f s certs = true) : False := by
  have hPg0 : ∀ p ∈ Pg, p.Prime ∧ p ≠ 2 := fun p hp =>
    ⟨hprime p (List.mem_append_left _ hp), hodd p (List.mem_append_left _ hp)⟩
  have hPe : ∀ q ∈ Pe, q.Prime ∧ q ≠ 2 := fun q hq =>
    ⟨hprime q (List.mem_append_right _ hq), hodd q (List.mem_append_right _ hq)⟩
  obtain ⟨D, hDν, -, -⟩ := E.centreDataEven_exists_fs h (E.dimS_not_rational F h hirr)
    (c := f) (s := s) (by rw [hN, hκ]; exact hdisc) hs
  refine false_of_coordBound_pred E F X h hirr D w Pg certs (fun t => 1 ≤ t) hN hκ hdisc hPg0
    hsg ?_ (E.t_two_pos_of_pointed h D hDν hpt)
    (fun ε ν t hε hν ht hadm hpos => branchCheckPos_spec hbranch ε ν t hε hν ht hadm hpos)
  intro L _ _ ω K hK hω hCK y hy ξ M hM hξ hcov
  have h16 : 16 ∣ K := (dvd_mul_right 16 _).trans hCK
  have hPg : ∀ p ∈ Pg, p.Prime ∧ p ≠ 2 ∧ p ∣ K := fun p hp =>
    ⟨(hPg0 p hp).1, (hPg0 p hp).2, ((List.dvd_prod hp).trans (dvd_mul_left _ 16)).trans hCK⟩
  have hcov' : ∀ q : ℕ, q.Prime → q ∣ M → q ∣ 2 * Pg.prod * Pe.prod := fun q hq hqM =>
    hq.dvd_of_dvd_pow ((hcov q hq hqM).trans hcover)
  exact localCheck_spec hloc hy (coords_mem_profL hK hω h16 w Pg Pe hPg hPe hnd hM hξ hcov')

end AutoTQFT
