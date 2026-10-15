import PointedExclusion
import FirstMomentExclusion

/-!
# Uniform exclusions for a pointed integral part

For a rank-one extension `X` whose integral part `K = {c ≠ X}` is pointed (`N_{XX}^c = 1` for
every `c ≠ X`, i.e. `K = Vec_G^ω` as a fusion ring with `|G| = N`):

* `rankOneN_eq_card_of_pointed`: `N = |K|`;
* `t_two_eq_card_of_pointed`: the aggregate second indicator `t₂ = ∑_{c ≠ X} d_c ν₂(c)` is
  exactly the number `T` of self-dual `c ≠ X` (`ν₂(c) = 1` for every self-dual invertible `c`,
  `InvertibleIndicator.lean`);
* `two_le_card_selfDual_of_pointed`: for even `N`, `T ≥ 2` (the unit and, by parity, at least one
  more self-dual object).

The new exclusion criterion uses the `√s`-coordinate of the **second** square moment, whose value
`ε f s (ν - k t₂ / 2)` grows with `t₂`:

**Theorem** (`false_of_tMoment`). If `t₂ ≥ t₀` for the integer value of `t₂` and
`4N + (N² - 1) k² < H(s) f (k t₀ - 2)` (with `κ = N k`, `κ² + 4N = f² s`, `s > 1` squarefree), there
are no even centre data. The functional is `Λ(ξ) = -ε (H(s)/s) T(ξ² h)`, `≤ 1` on all roots of
unity by the Gauss bound (`exists_sqrt_gaussBound`); its value on the moments is
`H(s) f (k t₂/2 - ν₂(X)) ≥ H(s) f (k t₀ - 2)/2`.

`no_sphericalRealization_pointed_of_tMoment` is the spherical form for a pointed integral part
with `t₀ = T`; for even `N` one may take `t₀ = 2`
(`no_sphericalRealization_pointed_even_of_tMoment`). Nothing is enumerated: these hold for every
`N` and `k` satisfying the inequality.
-/

namespace AutoTQFT

open Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- **The `t₂`-moment exclusion.** -/
theorem false_of_tMoment (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) (D : CentreDataEven E X)
    {N k : ℕ} (s f : ℕ) (hs : Squarefree s) (hs1 : 1 < s)
    (hN : R.rankOneN X = N) (hκ : R.rankOneKappa X = N * k)
    (hdisc : (N * k) ^ 2 + 4 * N = f ^ 2 * s) (t₀ : ℤ)
    (ht₀ : ∀ t : ℤ, (t : ℂ) = D.t 2 → t₀ ≤ t)
    (hineq : 4 * (N : ℚ) + ((N : ℚ) ^ 2 - 1) * (k : ℚ) ^ 2 <
      (EvenCert.sqrtCost s : ℚ) * f * ((k : ℚ) * t₀ - 2)) : False := by
  classical
  have hN0' : 0 < R.rankOneN X := h.one_le_rankOneN
  have hN0 : 0 < N := hN ▸ hN0'
  have hirrS := E.dimS_not_rational F h hirr
  have hk : D.k = k := by
    have := D.hk
    rw [hN, hκ] at this
    exact (Nat.eq_of_mul_eq_mul_left hN0 this).symm
  set M := D.M with hMdef
  have hM : 0 < M := NeZero.pos _
  -- the cyclotomic field `ℚ(ζ_{8 s M})`
  set K' := 8 * s * M with hK'def
  have hK' : 0 < K' := by positivity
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
    have hprim : IsPrimitiveRoot (ζ' ^ (8 * s)) M := hζ'.pow hK' hK'def
    obtain ⟨i, -, hi⟩ := hprim.eq_pow_of_pow_eq_one D.hζ.pow_eq_one
    rw [← hi]
    apply pow_mem
    apply pow_mem
    exact IntermediateField.mem_adjoin_simple_self ℚ ζ'
  have hle : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ) ≤ Lb :=
    IntermediateField.adjoin_simple_le_iff.mpr hmem
  let ι := IntermediateField.inclusion hle
  have hιc (x : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)) : ((ι x : Lb) : ℂ) = (x : ℂ) := rfl
  -- the square root `g` of `s` with the Gauss bound
  obtain ⟨g, hgsq, hg0, hgb⟩ := EvenCert.exists_sqrt_gaussBound hK' hζb hs hs1
    (dvd_mul_right (8 * s) M)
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
  -- the indicator `ν₂(X)` and the integer `t₂`
  obtain ⟨ν, hν, hνc⟩ : ∃ ν : ℤ, (ν = 1 ∨ ν = -1) ∧ (ν : ℂ) = D.ν 2 X := by
    rcases D.ν2_selfdual X h.self_dual with h1 | h1
    · exact ⟨1, Or.inl rfl, by simp [h1]⟩
    · exact ⟨-1, Or.inr rfl, by simp [h1]⟩
  obtain ⟨t, htc, -, -⟩ := D.exists_t_two h
  have htt₀ := ht₀ t htc
  -- the second moment in the coordinates `a + b g`
  have htwo : ((2 : Lb) : ℂ) = 2 := map_ofNat Lb.val 2
  have hP2 : ι (D.P 2) = ((-(k : ℚ) ^ 2 / 2 : ℚ) : Lb) +
      (((ε : ℚ) * f * ((ν : ℚ) - (k : ℚ) * t / 2) : ℚ) : Lb) * g := by
    apply Subtype.ext
    rw [hιc, D.coe_P, D.moments_at h hN0' hirrS 2, hk, hκ, ← hνc, ← htc]
    push_cast [htwo]
    push_cast at hθεc
    linear_combination ((ν : ℂ) - (k : ℂ) * (t : ℂ) / 2) * hθεc
  obtain ⟨-, c4⟩ := EvenCert.ntr_coords hgsq hg0 (-(k : ℚ) ^ 2 / 2)
    ((ε : ℚ) * f * ((ν : ℚ) - (k : ℚ) * t / 2))
  -- the functional
  let T : Lb →ₗ[ℚ] ℚ := EvenCert.ntr
  let Tg : Lb →ₗ[ℚ] ℚ := T ∘ₗ LinearMap.mulRight ℚ g
  have hεq : (ε : ℚ) = 1 ∨ (ε : ℚ) = -1 := by
    rcases hε with rfl | rfl <;> simp
  set H : ℚ := (EvenCert.sqrtCost s : ℚ) with hHdef
  have hH : 0 < H := by rw [hHdef]; exact_mod_cast EvenCert.sqrtCost_pos s
  have hs0 : (0 : ℚ) < s := by exact_mod_cast (by omega : 0 < s)
  let Λ₁ : (IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)) →ₗ[ℚ] ℚ := 0
  let Λ₂ := ((-(ε : ℚ) * H / s) • Tg) ∘ₗ ι.toLinearMap
  have hΛ : ∀ ξ : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ),
      ξ ^ D.M = 1 → Λ₁ ξ + Λ₂ (ξ ^ 2) ≤ 1 := by
    intro ξ hξ
    have hroot : (ι (ξ ^ 2)) ^ M = 1 := by
      rw [← map_pow, ← pow_mul, mul_comm, pow_mul, hξ, one_pow, map_one]
    have hb := hgb (ι (ξ ^ 2)) M hM hroot
    simp only [Λ₁, Λ₂, Tg, T, LinearMap.zero_apply, LinearMap.comp_apply,
      LinearMap.smul_apply, AlgHom.toLinearMap_apply, LinearMap.mulRight_apply, smul_eq_mul,
      zero_add]
    set u := EvenCert.ntr (ι (ξ ^ 2) * g)
    have hHs : 0 ≤ H / s := by positivity
    have hle1 : -(ε : ℚ) * H / s * u ≤ H / s * |u| := by
      rcases hεq with h1 | h1 <;> rw [h1]
      · have := mul_le_mul_of_nonneg_left (neg_abs_le u) hHs
        have e : -(1 : ℚ) * H / s * u = -(H / s * u) := by ring
        rw [e]
        linarith
      · have := mul_le_mul_of_nonneg_left (le_abs_self u) hHs
        have e : -(-1 : ℚ) * H / s * u = H / s * u := by ring
        rw [e]
        exact this
    have hle2 : H / s * |u| ≤ H / s * (s / H) := mul_le_mul_of_nonneg_left hb hHs
    have hle3 : H / s * (s / H) = 1 := by field_simp
    linarith
  have hdual := D.weak_duality h hN0' hirrS Λ₁ Λ₂ hΛ
  have hval : Λ₁ (D.P 1) + Λ₂ (D.P 2) = H * f * ((k : ℚ) * t / 2 - ν) := by
    simp only [Λ₁, Λ₂, Tg, T, LinearMap.zero_apply, LinearMap.comp_apply,
      LinearMap.smul_apply, AlgHom.toLinearMap_apply, LinearMap.mulRight_apply, smul_eq_mul,
      zero_add]
    rw [hP2, c4]
    have hε2 : (ε : ℚ) * ε = 1 := by rcases hεq with h1 | h1 <;> rw [h1] <;> norm_num
    field_simp
    linear_combination (-(2 * (f : ℚ) * ((ν : ℚ) * 2 - (k : ℚ) * t)) / 2) * hε2
  rw [hval, hN, hk] at hdual
  -- the value is at least `H f (k t₀ - 2) / 2`
  have hνle : (ν : ℚ) ≤ 1 := by rcases hν with rfl | rfl <;> norm_num
  have htq : (t₀ : ℚ) ≤ t := by exact_mod_cast htt₀
  have hHf : 0 ≤ H * f := by positivity
  have hk0 : (0 : ℚ) ≤ k := by positivity
  have hmono : H * f * ((k : ℚ) * t₀ - 2) / 2 ≤ H * f * ((k : ℚ) * t / 2 - ν) := by
    have : ((k : ℚ) * t₀ - 2) / 2 ≤ (k : ℚ) * t / 2 - ν := by nlinarith
    nlinarith
  linarith

namespace SphericalRealization

variable (E : SphericalRealization R) {X : ι}

/-- For a pointed integral part, `N = |K|`. -/
theorem rankOneN_eq_card_of_pointed (hpt : ∀ c, c ≠ X → R.N X X c = 1) :
    R.rankOneN X = (univ.erase X).card := by
  unfold FusionRingData.rankOneN
  rw [Finset.card_eq_sum_ones]
  apply Finset.sum_congr rfl
  intro c hc
  rw [hpt c (Finset.ne_of_mem_erase hc)]
  norm_num

/-- **`t₂` for a pointed integral part**: the number of self-dual `c ≠ X`. -/
theorem t_two_eq_card_of_pointed (h : R.IsRankOneExtension X) (D : CentreDataEven E X)
    (hDν : D.ν = E.fsInd) (hpt : ∀ c, c ≠ X → R.N X X c = 1) :
    D.t 2 = (((univ.erase X).filter fun c => R.dual c = c).card : ℂ) := by
  classical
  have hterm : ∀ c ∈ univ.erase X, (R.N X X c : ℂ) * D.ν 2 c =
      ((if R.dual c = c then 1 else 0 : ℕ) : ℂ) := by
    intro c hc
    have hcX := Finset.ne_of_mem_erase hc
    rw [hpt c hcX, hDν]
    by_cases hd : R.dual c = c
    · rw [E.fsInd_two_eq_one_of_coeff_one h c hcX (hpt c hcX) hd]; simp [hd]
    · rw [E.fsInd_two_not_selfDual c hd]; simp [hd]
  rw [CentreDataEven.t, Finset.sum_congr rfl hterm, Finset.card_filter]
  push_cast
  rfl

/-- **The unit and one more**: for a pointed integral part with `N` even, at least two `c ≠ X`
are self-dual. -/
theorem two_le_card_selfDual_of_pointed (h : R.IsRankOneExtension X) (D : CentreDataEven E X)
    (hDν : D.ν = E.fsInd) (hpt : ∀ c, c ≠ X → R.N X X c = 1) (hev : Even (R.rankOneN X)) :
    2 ≤ ((univ.erase X).filter fun c => R.dual c = c).card := by
  classical
  obtain ⟨t, htc, -, hadm⟩ := D.exists_t_two h
  have h1 := E.t_two_pos_of_pointed h D hDν hpt t htc
  have heq := E.t_two_eq_card_of_pointed h D hDν hpt
  rw [heq] at htc
  have ht : t = (((univ.erase X).filter fun c => R.dual c = c).card : ℤ) := by
    exact_mod_cast htc
  have hN2 : R.rankOneN X % 2 = 0 := Nat.even_iff.mp hev
  have hpar : t % 2 = 0 := by
    simpa [EvenCert.tAdmissible, hN2] using hadm
  omega

end SphericalRealization

/-- **Pointed `t₂`-moment exclusion.** Let the integral part be pointed and let `T` be the number
of self-dual `c ≠ X` (the number of `g ∈ G` with `g² = 1`). If
`4N + (N² - 1) k² < H(s) f (k T - 2)`, there is no spherical realization with irrational `d_X`. -/
theorem no_sphericalRealization_pointed_of_tMoment (E : SphericalRealization R) (F : FPDim R)
    (X : ι) (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) {N k : ℕ} (s f : ℕ)
    (hs : Squarefree s) (hs1 : 1 < s)
    (hN : R.rankOneN X = N) (hκ : R.rankOneKappa X = N * k)
    (hdisc : (N * k) ^ 2 + 4 * N = f ^ 2 * s) (hpt : ∀ c, c ≠ X → R.N X X c = 1)
    (hineq : 4 * (N : ℚ) + ((N : ℚ) ^ 2 - 1) * (k : ℚ) ^ 2 <
      (EvenCert.sqrtCost s : ℚ) * f *
        ((k : ℚ) * (((univ.erase X).filter fun c => R.dual c = c).card : ℚ) - 2)) : False := by
  obtain ⟨D, hDν, -, -⟩ := E.centreDataEven_exists_fs h (E.dimS_not_rational F h hirr)
    (c := f) (s := s) (by rw [hN, hκ]; exact hdisc) hs
  refine false_of_tMoment E F X h hirr D s f hs hs1 hN hκ hdisc
    (((univ.erase X).filter fun c => R.dual c = c).card : ℤ) ?_ (by exact_mod_cast hineq)
  intro t ht
  rw [E.t_two_eq_card_of_pointed h D hDν hpt] at ht
  exact le_of_eq (by exact_mod_cast ht.symm)

/-- **Pointed `t₂`-moment exclusion, even `N`.** For a pointed integral part with `N` even and
`4N + (N² - 1) k² < H(s) f (2k - 2)`, there is no spherical realization with irrational `d_X`. -/
theorem no_sphericalRealization_pointed_even_of_tMoment (E : SphericalRealization R)
    (F : FPDim R) (X : ι) (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) {N k : ℕ}
    (s f : ℕ) (hs : Squarefree s) (hs1 : 1 < s)
    (hN : R.rankOneN X = N) (hκ : R.rankOneKappa X = N * k)
    (hdisc : (N * k) ^ 2 + 4 * N = f ^ 2 * s) (hpt : ∀ c, c ≠ X → R.N X X c = 1)
    (hev : Even N)
    (hineq : 4 * (N : ℚ) + ((N : ℚ) ^ 2 - 1) * (k : ℚ) ^ 2 <
      (EvenCert.sqrtCost s : ℚ) * f * (2 * (k : ℚ) - 2)) : False := by
  obtain ⟨D, hDν, -, -⟩ := E.centreDataEven_exists_fs h (E.dimS_not_rational F h hirr)
    (c := f) (s := s) (by rw [hN, hκ]; exact hdisc) hs
  refine false_of_tMoment E F X h hirr D s f hs hs1 hN hκ hdisc 2 ?_
    (by push_cast; linarith)
  intro t ht
  have h2 := E.two_le_card_selfDual_of_pointed h D hDν hpt (hN ▸ hev)
  rw [E.t_two_eq_card_of_pointed h D hDν hpt] at ht
  have : t = (((univ.erase X).filter fun c => R.dual c = c).card : ℤ) := by exact_mod_cast ht
  omega

end AutoTQFT
