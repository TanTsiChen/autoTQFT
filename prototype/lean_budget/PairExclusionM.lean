import PairCertificateM
import CentreDataEvenFS
import FSIndRoots
import PairExclusion

/-!
# Exclusion from certificates with higher-indicator coordinates

`no_sphericalRealization_of_pairCertM`: as `no_sphericalRealization_of_pairCert`
(`PairExclusion.lean`), with additional moments `P_J`, `J ∈ Js`. For each such `J`,
`ν_J = Tr E^{(J)}` is a sum of `J`-th roots of unity (`FSIndRoots.lean`, Ng–Schauenburg's
`(E^{(J)})^J = id`), so the square-moment identity
`P_J = (2d − κ)(ν_J(X) − k t_J / 2) − k²/2` has normalized trace `T(P_J) = −k²/2` whenever some
odd prime `p ∣ s` does not divide `J` (`ntr_gFold_mul_eq_zero`). The coordinates `T(ξ^J)` of the
twists enter the closed-form local tuples (`coordsM_mem_profLM`).

The theorem concludes `False` from a spherical realization (not `IsEmpty` of the abstract centre
data), because it uses that the indicators of the constructed centre data are the
Frobenius–Schur indicators (`centreDataEven_exists_fs`).
-/

namespace AutoTQFT

open Finset EvenCert EvenCert.PairCert

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

namespace CentreDataEven

variable {E : SphericalRealization R} {X : ι} (D : CentreDataEven E X)

attribute [local instance] Classical.propDecidable

/-- Weak duality for a list of moment functionals `(m, Λ)`: if `∑ Λ (ξ ^ m) ≤ 1` on every
`M`-th root of unity, then `∑ Λ (P_m)` is at most the remaining mass. -/
theorem weak_dualityL (h : R.IsRankOneExtension X) (hN : 0 < R.rankOneN X)
    (hirr : E.dimS X ∉ Set.range (algebraMap ℚ ℂ))
    (terms : List (ℕ × ((IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)) →ₗ[ℚ] ℚ)))
    (hΛ : ∀ ξ : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ),
      ξ ^ D.M = 1 → (terms.map fun t => t.2 (ξ ^ t.1)).sum ≤ 1) :
    (terms.map fun t => t.2 (D.P t.1)).sum ≤
      2 * (R.rankOneN X : ℚ) + ((R.rankOneN X : ℚ) ^ 2 - 1) * (D.k : ℚ) ^ 2 / 2 := by
  let F : IntermediateField ℚ ℂ := IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)
  let θ : D.Z → F := fun z => ⟨D.θ z, D.mem_θ z⟩
  have hpow (z : D.Z) (m : ℕ) :
      (⟨D.θ z ^ m, D.mem_θ_pow z m⟩ : F) = θ z ^ m := rfl
  have hmap (Λ : F →ₗ[ℚ] ℚ) (m : ℕ) :
      Λ (D.P m) = ∑ z ∈ (univ.erase D.z₁).erase D.zV,
        D.wq z * Λ (θ z ^ m) := by
    simp only [D.P_eq_sum, map_sum, map_smul, hpow, smul_eq_mul]
  have hmass : (∑ z ∈ (univ.erase D.z₁).erase D.zV, D.wq z) =
      2 * (R.rankOneN X : ℚ) + ((R.rankOneN X : ℚ) ^ 2 - 1) * (D.k : ℚ) ^ 2 / 2 := by
    apply (Rat.cast_injective (α := ℂ))
    push_cast
    simpa only [D.coe_wq] using D.mass h hN hirr
  have hswap : ∀ l : List (ℕ × (F →ₗ[ℚ] ℚ)), (l.map fun t => t.2 (D.P t.1)).sum =
      ∑ z ∈ (univ.erase D.z₁).erase D.zV, D.wq z * (l.map fun t => t.2 (θ z ^ t.1)).sum := by
    intro l
    induction l with
    | nil => simp
    | cons t l ih =>
      rw [List.map_cons, List.sum_cons, ih, hmap, ← sum_add_distrib]
      refine sum_congr rfl fun z _ => ?_
      simp only [List.map_cons, List.sum_cons, mul_add]
  calc (terms.map fun t => t.2 (D.P t.1)).sum
      = ∑ z ∈ (univ.erase D.z₁).erase D.zV,
          D.wq z * (terms.map fun t => t.2 (θ z ^ t.1)).sum := hswap terms
    _ ≤ ∑ z ∈ (univ.erase D.z₁).erase D.zV, D.wq z := by
      apply sum_le_sum
      intro z _
      have hroot : θ z ^ D.M = 1 := Subtype.ext (D.hθ z)
      simpa only [mul_one] using
        mul_le_mul_of_nonneg_left (hΛ (θ z) hroot) (D.wq_nonneg z)
    _ = _ := hmass

end CentreDataEven

theorem zipWith_map_eq_zip {β : Type*} (g : ℕ → ℚ) :
    ∀ (Js : List ℕ) (ys : List ℚ),
      (List.zipWith (· * ·) ys (Js.map g)).sum = ((List.zip Js ys).map fun p => p.2 * g p.1).sum
  | [], ys => by cases ys <;> simp
  | J :: Js, [] => by simp
  | J :: Js, y :: ys => by
      simp only [List.map_cons, List.zipWith_cons_cons, List.sum_cons, List.zip_cons_cons]
      rw [zipWith_map_eq_zip (β := β) g Js ys]

theorem zip_sum_congr (g g' : ℕ → ℚ) :
    ∀ (Js : List ℕ) (ys : List ℚ), (∀ J ∈ Js, g J = g' J) →
      ((List.zip Js ys).map fun p => p.2 * g p.1).sum =
        ((List.zip Js ys).map fun p => p.2 * g' p.1).sum
  | [], ys, _ => by simp
  | J :: Js, [], _ => by simp
  | J :: Js, y :: ys, h => by
      simp only [List.zip_cons_cons, List.map_cons, List.sum_cons]
      rw [h J List.mem_cons_self,
        zip_sum_congr g g' Js ys (fun J' hJ' => h J' (List.mem_cons_of_mem _ hJ'))]

/-- A multiset of `J`-th roots of unity in `ℂ`, with `J ∣ K` and `ζ` a primitive `K`-th root of
unity, sums to an element of the span of the `J`-th roots of unity in `ℚ(ζ)`. -/
theorem exists_rootSpan_of_multiset {K J : ℕ} (hK : 0 < K) (hJK : J ∣ K) {ζ : ℂ}
    (hζ : IsPrimitiveRoot ζ K) [NumberField (IntermediateField.adjoin ℚ ({ζ} : Set ℂ))]
    (S : Multiset ℂ) (hS : ∀ z ∈ S, z ^ J = 1) :
    ∃ x ∈ rootSpan (IntermediateField.adjoin ℚ ({ζ} : Set ℂ)) J, (x : ℂ) = S.sum := by
  induction S using Multiset.induction_on with
  | empty => exact ⟨0, Submodule.zero_mem _, by simp⟩
  | cons a S ih =>
    have : NeZero K := ⟨hK.ne'⟩
    obtain ⟨x, hx, hxS⟩ := ih fun z hz => hS z (Multiset.mem_cons_of_mem hz)
    have ha : a ^ J = 1 := hS a (Multiset.mem_cons_self a S)
    have haK : a ^ K = 1 := by
      obtain ⟨c, rfl⟩ := hJK
      rw [pow_mul, ha, one_pow]
    obtain ⟨i, -, hi⟩ := hζ.eq_pow_of_pow_eq_one haK
    have hmem : a ∈ IntermediateField.adjoin ℚ ({ζ} : Set ℂ) := by
      rw [← hi]
      exact pow_mem (IntermediateField.mem_adjoin_simple_self ℚ ζ) _
    refine ⟨⟨a, hmem⟩ + x, Submodule.add_mem _ (root_mem_rootSpan (Subtype.ext ?_)) hx, ?_⟩
    · simpa using ha
    · simp [hxS]

/-- **Per-pair certificate exclusion with higher-indicator moments.** Let `κ = N k`,
`κ² + 4N = f² s` with `s` squarefree, `Pg`, `Pe`, `w` as in
`no_sphericalRealization_of_pairCert`, and `Js` a list of exponents each avoiding some prime of
`Pg` (`jsCheck`). If every functional of `certs` is `≤ 1` on each closed-form coordinate tuple
(`localCheckM`) and every admissible branch of the moments has a functional exceeding the
remaining mass (`branchCheckM`), there is no spherical realization. -/
theorem no_sphericalRealization_of_pairCertM (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) {N k f s e E₀ : ℕ} (w : TwoPart)
    (Pg Pe Js : List ℕ) (certs : List QM)
    (hN : R.rankOneN X = N) (hκ : R.rankOneKappa X = N * k)
    (hdisc : (N * k) ^ 2 + 4 * N = f ^ 2 * s) (hsf : Squarefree s)
    (hprime : ∀ p ∈ Pg ++ Pe, p.Prime) (hodd : ∀ p ∈ Pg ++ Pe, p ≠ 2) (hnd : (Pg ++ Pe).Nodup)
    (hsg : w.sq * chi4 Pg.prod * (Pg.prod : ℤ) = s)
    (hcover : N * ((N * k) ^ 2 + 4 * N) ∣ (2 * Pg.prod * Pe.prod) ^ e)
    (hjs : jsCheck Pg Pe Js E₀ = true)
    (hloc : localCheckM certs (profLM w Pg Pe Js E₀) = true)
    (hbranch : branchCheckM N k f s Js certs = true) : False := by
  classical
  -- the checks on the exponents
  simp only [jsCheck, Bool.and_eq_true, decide_eq_true_eq, List.all_eq_true, List.any_eq_true,
    Bool.not_eq_true', decide_eq_false_iff_not] at hjs
  obtain ⟨hE₀, hjs⟩ := hjs
  have hJ0 : ∀ J ∈ Js, 0 < J := fun J hJ => (hjs J hJ).1.1
  have hJp : ∀ J ∈ Js, ∃ p ∈ Pg, ¬ p ∣ J := fun J hJ => (hjs J hJ).1.2
  have hJE : ∀ J ∈ Js, ∀ p ∈ 2 :: (Pg ++ Pe), ¬ p ^ E₀ ∣ J := fun J hJ => (hjs J hJ).2
  have hPg0 : ∀ p ∈ Pg, p.Prime ∧ p ≠ 2 := fun p hp =>
    ⟨hprime p (List.mem_append_left _ hp), hodd p (List.mem_append_left _ hp)⟩
  have hPe : ∀ q ∈ Pe, q.Prime ∧ q ≠ 2 := fun q hq =>
    ⟨hprime q (List.mem_append_right _ hq), hodd q (List.mem_append_right _ hq)⟩
  have hndg : Pg.Nodup := (List.nodup_append.mp hnd).1
  -- the centre data, with the Frobenius–Schur indicators
  have hirrS := E.dimS_not_rational F h hirr
  have hcs : R.rankOneKappa X ^ 2 + 4 * R.rankOneN X = f ^ 2 * s := by rw [hN, hκ]; exact hdisc
  obtain ⟨D, hDν, -, -⟩ := E.centreDataEven_exists_fs h hirrS hcs hsf
  have hN0' : 0 < R.rankOneN X := h.one_le_rankOneN
  have hN0 : 0 < N := hN ▸ hN0'
  have hk : D.k = k := by
    have := D.hk
    rw [hN, hκ] at this
    exact (Nat.eq_of_mul_eq_mul_left hN0 this).symm
  -- the cyclotomic field `ℚ(ζ_{C P M})`, `C = 16 ∏ Pg`, `P = ∏ Js`
  set M := D.M with hMdef
  have hM : 0 < M := NeZero.pos _
  set C := 16 * Pg.prod * Js.prod with hCdef
  have hC : 0 < C := Nat.mul_pos (Nat.mul_pos (by norm_num)
    (List.prod_pos fun q hq => (hPg0 q hq).1.pos)) (List.prod_pos fun J hJ => hJ0 J hJ)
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
  have h16 : 16 ∣ K' := ((dvd_mul_right 16 _).trans (dvd_mul_right _ _)).trans (dvd_mul_right C M)
  have hPg : ∀ p ∈ Pg, p.Prime ∧ p ≠ 2 ∧ p ∣ K' := fun p hp =>
    ⟨(hPg0 p hp).1, (hPg0 p hp).2,
      (((List.dvd_prod hp).trans (dvd_mul_left _ 16)).trans (dvd_mul_right _ _)).trans
        (dvd_mul_right C M)⟩
  have hJK : ∀ J ∈ Js, J ∣ K' := fun J hJ =>
    ((List.dvd_prod hJ).trans (dvd_mul_left _ _)).trans (dvd_mul_right C M)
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
  have hθεc : 2 * E.dimS X - ((N * k : ℕ) : ℂ) = (ε : ℂ) * ((f : ℂ) * (g : ℂ)) := by
    have := congrArg (fun x : Lb => (x : ℂ)) hθε
    push_cast at this
    rw [hθc] at this
    push_cast
    exact this
  have htwo : ((2 : Lb) : ℂ) = 2 := map_ofNat Lb.val 2
  -- the branch
  obtain ⟨ν, hν, hνc⟩ : ∃ ν : ℤ, (ν = 1 ∨ ν = -1) ∧ (ν : ℂ) = D.ν 2 X := by
    rcases D.ν2_selfdual X h.self_dual with h1 | h1
    · exact ⟨1, Or.inl rfl, by simp [h1]⟩
    · exact ⟨-1, Or.inr rfl, by simp [h1]⟩
  obtain ⟨t, htc, htb, hadm⟩ := D.exists_t_two h
  rw [hN] at htb hadm
  obtain ⟨y, hy, hval⟩ := branchCheckM_spec hbranch ε ν t hε hν htb hadm
  -- the higher moments have normalized trace `-k²/2`
  have hPJ : ∀ J ∈ Js, ntr (ι (D.P J)) = -(k : ℚ) ^ 2 / 2 := by
    intro J hJ
    obtain ⟨n, rfl⟩ : ∃ n, J = n + 1 := ⟨J - 1, by have := hJ0 J hJ; omega⟩
    have hroots : ∀ i, ∃ x ∈ rootSpan Lb (n + 1), (x : ℂ) = D.ν (n + 1) i := by
      intro i
      obtain ⟨S, hS, hSs⟩ := E.fsInd_eq_sum_roots n i
      obtain ⟨x, hx, hxc⟩ := exists_rootSpan_of_multiset hK' (hJK _ hJ) hζ' S hS
      exact ⟨x, hx, by rw [hxc, hDν, hSs]⟩
    choose xs hxs hxsc using hroots
    set z : Lb := xs X - ((k : ℚ) / 2 : ℚ) • ∑ c ∈ univ.erase X, (R.N X X c : ℚ) • xs c with hz
    have hzmem : z ∈ rootSpan Lb (n + 1) :=
      Submodule.sub_mem _ (hxs X) (Submodule.smul_mem _ _
        (Submodule.sum_mem _ fun c _ => Submodule.smul_mem _ _ (hxs c)))
    have hzc : (z : ℂ) = D.ν (n + 1) X - (k : ℂ) * D.t (n + 1) / 2 := by
      change Lb.val (xs X - ((k : ℚ) / 2 : ℚ) • ∑ c ∈ univ.erase X, (R.N X X c : ℚ) • xs c) = _
      simp only [map_sub, map_sum, IntermediateField.coe_val, hxsc, CentreDataEven.t,
        Rat.smul_def, Finset.mul_sum]
      push_cast
      simp only [hxsc, htwo]
      ring_nf
      rw [Finset.sum_mul, sub_eq_add_neg, ← Finset.sum_neg_distrib]
      congr 1
      exact Finset.sum_congr rfl fun x _ => by ring
    have hPJe : ι (D.P (n + 1)) = ((-(k : ℚ) ^ 2 / 2 : ℚ) : Lb) +
        (((ε : ℚ) * f : ℚ) : Lb) * (g * z) := by
      apply Subtype.ext
      rw [hιc, D.coe_P, D.moments_at h hN0' hirrS (n + 1), hk, hκ]
      push_cast [htwo]
      rw [hzc]
      push_cast at hθεc
      linear_combination (D.ν (n + 1) X - (k : ℂ) * D.t (n + 1) / 2) * hθεc
    obtain ⟨p, hp, hpJ⟩ := hJp _ hJ
    have hgz : ntr (g * z) = 0 :=
      ntr_gFold_mul_eq_zero hK' hζb h16 w Pg hPg hndg hp (hJ0 _ hJ) hpJ hzmem
    rw [hPJe, map_add, ntr_ratCast_mul, hgz, mul_zero, add_zero, ← eq_ratCast (algebraMap ℚ Lb),
      ntr_algebraMap]
  -- the functionals
  let T : Lb →ₗ[ℚ] ℚ := ntr
  let Tg : Lb →ₗ[ℚ] ℚ := T ∘ₗ LinearMap.mulRight ℚ g
  let Λ₁ := (y.1.1 • T + y.1.2.1 • Tg) ∘ₗ ι.toLinearMap
  let Λ₂ := (y.1.2.2.1 • T + y.1.2.2.2 • Tg) ∘ₗ ι.toLinearMap
  let terms : List (ℕ × ((IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)) →ₗ[ℚ] ℚ)) :=
    (1, Λ₁) :: (2, Λ₂) :: (List.zip Js y.2).map fun p => (p.1, p.2 • (T ∘ₗ ι.toLinearMap))
  have hcov : ∀ q : ℕ, q.Prime → q ∣ M → q ∣ N * ((N * k) ^ 2 + 4 * N) := by
    intro q hq hqM
    have := D.hM_cauchy q hq hqM
    rwa [hN, hκ] at this
  have hcov' : ∀ q : ℕ, q.Prime → q ∣ M → q ∣ 2 * Pg.prod * Pe.prod := fun q hq hqM =>
    hq.dvd_of_dvd_pow ((hcov q hq hqM).trans hcover)
  have hΛ : ∀ ξ : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ),
      ξ ^ D.M = 1 → (terms.map fun t => t.2 (ξ ^ t.1)).sum ≤ 1 := by
    intro ξ hξ
    have hη : (ι ξ) ^ M = 1 := by rw [← map_pow, hξ, map_one]
    have hc := coordsM_mem_profLM hK' hζb h16 w Pg Pe hPg hPe hnd Js E₀ hJ0 hJE hE₀ hM hη hcov'
    have := localCheckM_spec hloc hy hc
    simp only [evalM, evalF, coordsM, coords] at this
    rw [zipWith_map_eq_zip (β := ℚ)] at this
    simp only [terms, List.map_cons, List.sum_cons, List.map_map]
    simp only [Λ₁, Λ₂, T, Tg, LinearMap.comp_apply, LinearMap.add_apply, LinearMap.smul_apply,
      AlgHom.toLinearMap_apply, LinearMap.mulRight_apply, smul_eq_mul, map_pow, pow_one,
      Function.comp_def]
    linarith
  have hdual := D.weak_dualityL h hN0' hirrS terms hΛ
  -- the moments in the coordinates `a + b g`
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
  have hvalue : (terms.map fun t => t.2 (D.P t.1)).sum = certValM k f s Js y ε ν t := by
    simp only [terms, List.map_cons, List.sum_cons, List.map_map]
    simp only [Λ₁, Λ₂, Tg, T, LinearMap.comp_apply, LinearMap.add_apply, LinearMap.smul_apply,
      AlgHom.toLinearMap_apply, LinearMap.mulRight_apply, smul_eq_mul, Function.comp_def]
    rw [hP1, hP2, c1, c2, c3, c4, certValM, certVal,
      zip_sum_congr (fun J => ntr (ι (D.P J))) (fun _ => -(k : ℚ) ^ 2 / 2) Js y.2 hPJ]
    ring
  rw [hvalue, hN, hk] at hdual
  have : massW N k = 2 * (N : ℚ) + ((N : ℚ) ^ 2 - 1) * (k : ℚ) ^ 2 / 2 := rfl
  linarith

end AutoTQFT
