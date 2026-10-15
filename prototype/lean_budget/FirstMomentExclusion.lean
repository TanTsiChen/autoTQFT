import EvenExclusion
import SqrtGaussBound
import CentreDataEvenBuild

/-!
# A parametric first-moment exclusion for even centre data

Let `X` be a rank-one maximizer with `N = rankOneN X`, `κ = rankOneKappa X = N k`, and write
`κ² + 4N = f² s` with `s > 1` squarefree. Let `H(s) = ∏_{p ∣ s} H_p` (`H_2 = 2`,
`H_p = p - 1`; `EvenCert.sqrtCost`).

**Theorem** (`isEmpty_centreDataEven_of_firstMoment`). If
`4 N³ + (N² - 1) κ² < H(s) κ f N` (equivalently `4N + (N² - 1) k² < H(s) k f`), there are no even
centre data, hence (`no_sphericalRealization_of_firstMoment`) no spherical realization with
irrational `d_X` at these parameters.

*Proof.* `2 d_X - κ = ε f h` with `h² = s` the element of `exists_sqrt_gaussBound`, for which
`|T(y h)| ≤ s / H(s)` for every root of unity `y`. The first moment is
`P₁ = -(k/2)(ε f h + k)`. The functional `Λ(ξ) = -ε (H(s)/s) T(ξ h)` is `≤ 1` on all roots of
unity and takes the value `H(s) k f / 2` on `P₁`, which exceeds the total remaining mass
`W = 2N + (N² - 1) k² / 2`, contradicting weak duality (`CentreDataEven.weak_duality`).

This generalizes the first half of the `(16, 8)` argument (where the inequality is an equality)
to all parameters; no root of unity is enumerated and no `native_decide` is used.
-/

namespace AutoTQFT

open Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- **Parametric first-moment exclusion.** -/
theorem isEmpty_centreDataEven_of_firstMoment (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) (s f : ℕ) (hs : Squarefree s)
    (hs1 : 1 < s)
    (hdisc : R.rankOneKappa X ^ 2 + 4 * R.rankOneN X = f ^ 2 * s)
    (hineq : 4 * R.rankOneN X ^ 3 + (R.rankOneN X ^ 2 - 1) * R.rankOneKappa X ^ 2 <
      EvenCert.sqrtCost s * R.rankOneKappa X * f * R.rankOneN X) :
    IsEmpty (CentreDataEven E X) := by
  refine ⟨fun D => ?_⟩
  classical
  have hN0' : 0 < R.rankOneN X := h.one_le_rankOneN
  have hirrS := E.dimS_not_rational F h hirr
  set N := R.rankOneN X with hNdef
  set κ := R.rankOneKappa X with hκdef
  have hkk : κ = N * D.k := D.hk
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
  -- the field of the centre data embeds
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
  -- the square root `g` of `s`
  obtain ⟨g, hgsq, hg0, hgb⟩ := EvenCert.exists_sqrt_gaussBound hK' hζb hs hs1
    (dvd_mul_right (8 * s) M)
  -- the spherical dimension and the sign `ε`
  set θ : Lb := ι ⟨E.dimS X, D.mem_d⟩ with hθdef
  have hθc : (θ : ℂ) = E.dimS X := rfl
  have hquad : θ ^ 2 = (N : Lb) + (κ : Lb) * θ := by
    apply Subtype.ext
    have := E.dimS_X_quadratic h
    push_cast
    rw [hθc]
    exact this
  have hdiscL : ((κ : Lb) ^ 2 + 4 * (N : Lb)) = (f : Lb) ^ 2 * (s : Lb) := by
    exact_mod_cast congrArg (fun n : ℕ => (n : Lb)) hdisc
  have hθ0 : (2 * θ - κ) ^ 2 = ((f : Lb) * g) ^ 2 := by
    rw [mul_pow, hgsq]
    linear_combination 4 * hquad + hdiscL
  obtain ⟨ε, hε, hθε⟩ : ∃ ε : ℤ, (ε = 1 ∨ ε = -1) ∧
      2 * θ - κ = (ε : Lb) * ((f : Lb) * g) := by
    rcases sq_eq_sq_iff_eq_or_eq_neg.mp hθ0 with h1 | h1
    · exact ⟨1, Or.inl rfl, by rw [h1]; simp⟩
    · exact ⟨-1, Or.inr rfl, by rw [h1]; simp⟩
  have hθεc : 2 * E.dimS X - κ = (ε : ℂ) * ((f : ℂ) * (g : ℂ)) := by
    have := congrArg (fun x : Lb => (x : ℂ)) hθε
    push_cast at this
    rw [hθc] at this
    exact this
  -- the first moment in the coordinates `a + b g`
  have hP1 : ι (D.P 1) = ((-((D.k : ℚ) ^ 2) / 2 : ℚ) : Lb) +
      ((-((D.k : ℚ) * (f : ℚ) * (ε : ℚ)) / 2 : ℚ) : Lb) * g := by
    apply Subtype.ext
    have h2 : ((2 : Lb) : ℂ) = 2 := map_ofNat Lb.val 2
    rw [hιc, D.coe_P_one h hN0' hirrS]
    push_cast [h2]
    linear_combination (-(D.k : ℂ) / 2) * hθεc
  obtain ⟨-, c2⟩ := EvenCert.ntr_coords hgsq hg0 (-((D.k : ℚ) ^ 2) / 2)
    (-((D.k : ℚ) * (f : ℚ) * (ε : ℚ)) / 2)
  -- the functional
  let T : Lb →ₗ[ℚ] ℚ := EvenCert.ntr
  let Tg : Lb →ₗ[ℚ] ℚ := T ∘ₗ LinearMap.mulRight ℚ g
  have hεq : (ε : ℚ) = 1 ∨ (ε : ℚ) = -1 := by
    rcases hε with rfl | rfl <;> simp
  set H : ℚ := (EvenCert.sqrtCost s : ℚ) with hHdef
  have hH : 0 < H := by rw [hHdef]; exact_mod_cast EvenCert.sqrtCost_pos s
  have hs0 : (0 : ℚ) < s := by exact_mod_cast (by omega : 0 < s)
  let Λ₁ := ((-(ε : ℚ) * H / s) • Tg) ∘ₗ ι.toLinearMap
  let Λ₂ : (IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)) →ₗ[ℚ] ℚ := 0
  have hΛ : ∀ ξ : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ),
      ξ ^ D.M = 1 → Λ₁ ξ + Λ₂ (ξ ^ 2) ≤ 1 := by
    intro ξ hξ
    have hroot : (ι ξ) ^ M = 1 := by rw [← map_pow, hξ, map_one]
    have hb := hgb (ι ξ) M hM hroot
    simp only [Λ₁, Λ₂, Tg, T, LinearMap.zero_apply, LinearMap.comp_apply,
      LinearMap.smul_apply, AlgHom.toLinearMap_apply, LinearMap.mulRight_apply, smul_eq_mul,
      add_zero]
    have hle1 : -(ε : ℚ) * H / s * EvenCert.ntr (ι ξ * g) ≤
        H / s * |EvenCert.ntr (ι ξ * g)| := by
      have hHs : 0 ≤ H / s := by positivity
      rcases hεq with h1 | h1 <;> rw [h1]
      · have := mul_le_mul_of_nonneg_left (neg_abs_le (EvenCert.ntr (ι ξ * g))) hHs
        have e : -(1 : ℚ) * H / s * EvenCert.ntr (ι ξ * g) = -(H / s * EvenCert.ntr (ι ξ * g)) := by
          ring
        rw [e]
        linarith
      · have := mul_le_mul_of_nonneg_left (le_abs_self (EvenCert.ntr (ι ξ * g))) hHs
        have e : -(-1 : ℚ) * H / s * EvenCert.ntr (ι ξ * g) = H / s * EvenCert.ntr (ι ξ * g) := by
          ring
        rw [e]
        exact this
    have hle2 : H / s * |EvenCert.ntr (ι ξ * g)| ≤ H / s * (s / H) :=
      mul_le_mul_of_nonneg_left hb (by positivity)
    have hle3 : H / s * (s / H) = 1 := by field_simp
    linarith
  have hdual := D.weak_duality h hN0' hirrS Λ₁ Λ₂ hΛ
  have hval : Λ₁ (D.P 1) + Λ₂ (D.P 2) = H * (D.k : ℚ) * f / 2 := by
    simp only [Λ₁, Λ₂, Tg, T, LinearMap.zero_apply, LinearMap.comp_apply,
      LinearMap.smul_apply, AlgHom.toLinearMap_apply, LinearMap.mulRight_apply, smul_eq_mul,
      add_zero]
    rw [hP1, c2]
    have hε2 : (ε : ℚ) * ε = 1 := by rcases hεq with h1 | h1 <;> rw [h1] <;> norm_num
    field_simp
    linear_combination ((D.k : ℚ) * f) * hε2
  rw [hval] at hdual
  -- compare with the hypothesis
  have hN1 : (1 : ℚ) ≤ N := by exact_mod_cast hN0'
  have hineqQ : 4 * (N : ℚ) ^ 3 + ((N : ℚ) ^ 2 - 1) * (κ : ℚ) ^ 2 <
      H * κ * f * N := by
    have h1 : (1 : ℕ) ≤ N ^ 2 := Nat.one_le_pow _ _ hN0'
    have := hineq
    rw [← Nat.cast_lt (α := ℚ)] at this
    push_cast [Nat.cast_sub h1] at this
    exact this
  have hκQ : (κ : ℚ) = N * D.k := by exact_mod_cast hkk
  rw [hκQ] at hineqQ
  have hN2 : (0 : ℚ) < (N : ℚ) ^ 2 := by positivity
  have key : (N : ℚ) ^ 2 * (4 * N + ((N : ℚ) ^ 2 - 1) * (D.k : ℚ) ^ 2) <
      (N : ℚ) ^ 2 * (H * (D.k : ℚ) * f) := by nlinarith
  have key' := lt_of_mul_lt_mul_left key hN2.le
  linarith

/-- **Parametric first-moment exclusion, spherical form.** No spherical realization with
irrational `d_X` has parameters satisfying the first-moment inequality. -/
theorem no_sphericalRealization_of_firstMoment (E : SphericalRealization R) (F : FPDim R)
    (X : ι) (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) (s f : ℕ)
    (hs : Squarefree s) (hs1 : 1 < s)
    (hdisc : R.rankOneKappa X ^ 2 + 4 * R.rankOneN X = f ^ 2 * s)
    (hineq : 4 * R.rankOneN X ^ 3 + (R.rankOneN X ^ 2 - 1) * R.rankOneKappa X ^ 2 <
      EvenCert.sqrtCost s * R.rankOneKappa X * f * R.rankOneN X) : False := by
  obtain ⟨D⟩ := E.centreDataEven_nonempty h (E.dimS_not_rational F h hirr)
  exact (isEmpty_centreDataEven_of_firstMoment E F X h hirr s f hs hs1 hdisc hineq).false D

end AutoTQFT
