import FirstMomentExclusion
import JointGaussProfile

/-!
# A two-moment exclusion criterion for even centre data

`FirstMomentExclusion` uses only the `√s`-coordinate of the first square moment `P₁`. Here we
also use the **rational coordinates of both moments**: with `T` the normalized trace and `g` a
square root of `s` with `T g = 0`,

* `T(P₁) = -k²/2` and `T(P₁ g) = -(k f ε / 2) s` (`CentreDataEven.coe_P_one`);
* `T(P₂) = -k²/2` for **every** branch `ν = ±1`, `|t| ≤ N` of the second moment
  (`CentreDataEven.exists_branch`: `P₂ = ε f g (ν - k t / 2) - k² / 2`).

The functional `Λ(ξ) = -ε c T(ξ g) - T(ξ) - T(ξ²)` takes the value `c k f s / 2 + k²` on the
moments. If it is `≤ 1` on all roots of unity (a *joint Gauss bound* `EvenCert.JointBound g c`),
weak duality (`CentreDataEven.weak_duality`) bounds this value by the remaining mass
`W = 2N + (N² - 1) k² / 2`.

**Theorem** (`isEmpty_centreDataEven_of_jointBound`). If a joint Gauss bound with constant `c`
exists for `√s` (in every cyclotomic field containing the `C`-th roots of unity) and
`4 N³ + (N² - 1) κ² < c κ f s N + 2 κ²` (for `κ = N k`: `4 N + (N² - 1) k² < c k f s + 2 k²`), there
are no even centre data.

The joint bounds for `s = 2` and `s = 3` (with `c = H(s)/s`, the first-moment constant) are
proved in `JointGaussBound.lean`; they give the full `N = 2` case of `budget_core`
(`NTwoExclusion.lean`).
-/

namespace AutoTQFT

open Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- **Two-moment exclusion** from a joint Gauss bound. -/
theorem isEmpty_centreDataEven_of_jointBound (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) (s f : ℕ)
    (hsq : ∀ r : ℚ, r ^ 2 ≠ (s : ℚ)) (C : ℕ) (hC : 0 < C) (c B : ℚ) (hc : 0 ≤ c) (hB : 0 < B)
    (hJ : ∀ (L : Type) [Field L] [NumberField L] (ω : L) (K : ℕ), 0 < K →
      IsPrimitiveRoot ω K → C ∣ K → ∃ g : L, g ^ 2 = (s : L) ∧ EvenCert.JointBound g c B)
    (hdisc : R.rankOneKappa X ^ 2 + 4 * R.rankOneN X = f ^ 2 * s)
    (hineq : B * (4 * (R.rankOneN X : ℚ) ^ 3 + ((R.rankOneN X : ℚ) ^ 2 - 1) * (R.rankOneKappa X : ℚ) ^ 2) <
      c * R.rankOneKappa X * f * s * R.rankOneN X + 2 * (R.rankOneKappa X : ℚ) ^ 2) :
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
  -- the cyclotomic field `ℚ(ζ_{C M})`
  set K' := C * M with hK'def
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
  -- the square root `g` of `s` with its joint bound
  obtain ⟨g, hgsq, hgb⟩ := hJ Lb ζb K' hK' hζb (dvd_mul_right C M)
  have hg0 : EvenCert.ntr g = 0 :=
    EvenCert.ntr_eq_zero_of_sq_rat (q := (s : ℚ)) (by rw [hgsq]; push_cast; rfl) hsq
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
  have h2 : ((2 : Lb) : ℂ) = 2 := map_ofNat Lb.val 2
  -- the first moment in the coordinates `a + b g`
  have hP1 : ι (D.P 1) = ((-((D.k : ℚ) ^ 2) / 2 : ℚ) : Lb) +
      ((-((D.k : ℚ) * (f : ℚ) * (ε : ℚ)) / 2 : ℚ) : Lb) * g := by
    apply Subtype.ext
    rw [hιc, D.coe_P_one h hN0' hirrS]
    push_cast [h2]
    linear_combination (-(D.k : ℂ) / 2) * hθεc
  -- the second moment in the coordinates `a + b g`
  obtain ⟨ν, -, t, -, hP2c⟩ := D.exists_branch h hN0' hirrS
  have hP2 : ι (D.P 2) = ((-((D.k : ℚ) ^ 2) / 2 : ℚ) : Lb) +
      (((ε : ℚ) * (f : ℚ) * ((ν : ℚ) - (D.k : ℚ) * (t : ℚ) / 2) : ℚ) : Lb) * g := by
    apply Subtype.ext
    rw [hιc, hP2c]
    push_cast [h2]
    rw [hθεc]
    ring
  obtain ⟨c1, c2⟩ := EvenCert.ntr_coords hgsq hg0 (-((D.k : ℚ) ^ 2) / 2)
    (-((D.k : ℚ) * (f : ℚ) * (ε : ℚ)) / 2)
  obtain ⟨d1, -⟩ := EvenCert.ntr_coords hgsq hg0 (-((D.k : ℚ) ^ 2) / 2)
    ((ε : ℚ) * (f : ℚ) * ((ν : ℚ) - (D.k : ℚ) * (t : ℚ) / 2))
  -- the functional
  let T : Lb →ₗ[ℚ] ℚ := EvenCert.ntr
  let Tg : Lb →ₗ[ℚ] ℚ := T ∘ₗ LinearMap.mulRight ℚ g
  have hεq : (ε : ℚ) = 1 ∨ (ε : ℚ) = -1 := by
    rcases hε with rfl | rfl <;> simp
  let Λ₁ := (B⁻¹ • ((-(ε : ℚ) * c) • Tg - T)) ∘ₗ ι.toLinearMap
  let Λ₂ := (B⁻¹ • (-T)) ∘ₗ ι.toLinearMap
  have hΛ : ∀ ξ : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ),
      ξ ^ D.M = 1 → Λ₁ ξ + Λ₂ (ξ ^ 2) ≤ 1 := by
    intro ξ hξ
    have hroot : (ι ξ) ^ M = 1 := by rw [← map_pow, hξ, map_one]
    have hb := hgb (ι ξ) M hM hroot
    simp only [Λ₁, Λ₂, Tg, T, LinearMap.comp_apply, LinearMap.sub_apply, LinearMap.neg_apply,
      LinearMap.smul_apply, AlgHom.toLinearMap_apply, LinearMap.mulRight_apply, smul_eq_mul,
      map_pow]
    have hle1 : -(ε : ℚ) * c * EvenCert.ntr (ι ξ * g) ≤ c * |EvenCert.ntr (ι ξ * g)| := by
      rcases hεq with h1 | h1 <;> rw [h1]
      · have := mul_le_mul_of_nonneg_left (neg_abs_le (EvenCert.ntr (ι ξ * g))) hc
        linarith
      · have := mul_le_mul_of_nonneg_left (le_abs_self (EvenCert.ntr (ι ξ * g))) hc
        linarith
    have hBi : 0 < B⁻¹ := inv_pos.mpr hB
    have e : B⁻¹ * (-(ε : ℚ) * c * EvenCert.ntr (ι ξ * g) - EvenCert.ntr (ι ξ)) +
        B⁻¹ * -EvenCert.ntr (ι ξ ^ 2) =
        B⁻¹ * (-(ε : ℚ) * c * EvenCert.ntr (ι ξ * g) - EvenCert.ntr (ι ξ) -
          EvenCert.ntr (ι ξ ^ 2)) := by ring
    rw [e, inv_mul_le_one₀ hB]
    linarith
  have hdual := D.weak_duality h hN0' hirrS Λ₁ Λ₂ hΛ
  have hval : Λ₁ (D.P 1) + Λ₂ (D.P 2) = B⁻¹ * (c * (D.k : ℚ) * f * s / 2 + (D.k : ℚ) ^ 2) := by
    simp only [Λ₁, Λ₂, Tg, T, LinearMap.comp_apply, LinearMap.sub_apply, LinearMap.neg_apply,
      LinearMap.smul_apply, AlgHom.toLinearMap_apply, LinearMap.mulRight_apply, smul_eq_mul]
    rw [hP1, hP2, c2, c1, d1]
    have hε2 : (ε : ℚ) * ε = 1 := by rcases hεq with h1 | h1 <;> rw [h1] <;> norm_num
    linear_combination (B⁻¹ * (c * (D.k : ℚ) * f * s / 2)) * hε2
  rw [hval, inv_mul_le_iff₀ hB] at hdual
  -- compare with the hypothesis
  have hκQ : (κ : ℚ) = N * D.k := by exact_mod_cast hkk
  rw [hκQ] at hineq
  have hN2 : (0 : ℚ) < (N : ℚ) ^ 2 := by positivity
  have key : (N : ℚ) ^ 2 * (B * (4 * N + ((N : ℚ) ^ 2 - 1) * (D.k : ℚ) ^ 2)) <
      (N : ℚ) ^ 2 * (c * (D.k : ℚ) * f * s + 2 * (D.k : ℚ) ^ 2) := by nlinarith
  have key' := lt_of_mul_lt_mul_left key hN2.le
  linarith

/-- **Two-moment exclusion, spherical form.** -/
theorem no_sphericalRealization_of_jointBound (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) (s f : ℕ)
    (hsq : ∀ r : ℚ, r ^ 2 ≠ (s : ℚ)) (C : ℕ) (hC : 0 < C) (c B : ℚ) (hc : 0 ≤ c) (hB : 0 < B)
    (hJ : ∀ (L : Type) [Field L] [NumberField L] (ω : L) (K : ℕ), 0 < K →
      IsPrimitiveRoot ω K → C ∣ K → ∃ g : L, g ^ 2 = (s : L) ∧ EvenCert.JointBound g c B)
    (hdisc : R.rankOneKappa X ^ 2 + 4 * R.rankOneN X = f ^ 2 * s)
    (hineq : B * (4 * (R.rankOneN X : ℚ) ^ 3 + ((R.rankOneN X : ℚ) ^ 2 - 1) * (R.rankOneKappa X : ℚ) ^ 2) <
      c * R.rankOneKappa X * f * s * R.rankOneN X + 2 * (R.rankOneKappa X : ℚ) ^ 2) : False := by
  obtain ⟨D⟩ := E.centreDataEven_nonempty h (E.dimS_not_rational F h hirr)
  exact (isEmpty_centreDataEven_of_jointBound E F X h hirr s f hsq C hC c B hc hB hJ hdisc
    hineq).false D

/-- A squarefree `s > 1` is not the square of a rational. -/
theorem not_sq_rat_of_squarefree {s : ℕ} (hs : Squarefree s) (hs1 : 1 < s) :
    ∀ r : ℚ, r ^ 2 ≠ (s : ℚ) := by
  intro r hr
  have hsq' : IsSquare (s : ℚ) := ⟨r, by rw [← hr]; ring⟩
  obtain ⟨m, hm⟩ := Rat.isSquare_natCast_iff.mp hsq'
  have hu := hs m ⟨1, by rw [hm, mul_one]⟩
  rw [Nat.isUnit_iff] at hu
  subst hu
  omega

/-- **Uniform two-moment exclusion.** Write `κ² + 4N = f² s` with `s > 1` squarefree. If
`jointCost s · (4 N³ + (N² - 1) κ²) < H(s) κ f N + 2 κ²` (for `κ = N k`:
`jointCost s · (4N + (N² - 1) k²) < H(s) k f + 2 k²`), there are no even centre data. Here
`jointCost s = 1` for even `s`, `1 + max(0, ρ)` for `s ≡ 3 (mod 4)` and `1 + max(0, -2ρ)` for
`s ≡ 1 (mod 4)`, with `ρ = ∏_{p ∣ s} (-1/(p - 1))`. -/
theorem isEmpty_centreDataEven_of_twoMoment (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) (s f : ℕ) (hs : Squarefree s)
    (hs1 : 1 < s) (hdisc : R.rankOneKappa X ^ 2 + 4 * R.rankOneN X = f ^ 2 * s)
    (hineq : EvenCert.jointCost s * (4 * (R.rankOneN X : ℚ) ^ 3 +
        ((R.rankOneN X : ℚ) ^ 2 - 1) * (R.rankOneKappa X : ℚ) ^ 2) <
      (EvenCert.sqrtCost s : ℚ) * R.rankOneKappa X * f * R.rankOneN X +
        2 * (R.rankOneKappa X : ℚ) ^ 2) :
    IsEmpty (CentreDataEven E X) := by
  have hs0 : (s : ℚ) ≠ 0 := by exact_mod_cast (by omega : s ≠ 0)
  refine isEmpty_centreDataEven_of_jointBound E F X h hirr s f (not_sq_rat_of_squarefree hs hs1)
    (8 * s) (by omega) ((EvenCert.sqrtCost s : ℚ) / s) (EvenCert.jointCost s) (by positivity)
    (lt_of_lt_of_le one_pos (EvenCert.one_le_jointCost s)) ?_ hdisc ?_
  · intro L _ _ ω K hK hω hC
    exact EvenCert.exists_sqrt_jointBound hK hω hs hs1 hC
  · have e : (EvenCert.sqrtCost s : ℚ) / s * R.rankOneKappa X * f * s * R.rankOneN X =
        (EvenCert.sqrtCost s : ℚ) * R.rankOneKappa X * f * R.rankOneN X := by
      field_simp
    rw [e]; exact hineq

/-- **Uniform two-moment exclusion, spherical form.** -/
theorem no_sphericalRealization_of_twoMoment (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X)) (s f : ℕ) (hs : Squarefree s)
    (hs1 : 1 < s) (hdisc : R.rankOneKappa X ^ 2 + 4 * R.rankOneN X = f ^ 2 * s)
    (hineq : EvenCert.jointCost s * (4 * (R.rankOneN X : ℚ) ^ 3 +
        ((R.rankOneN X : ℚ) ^ 2 - 1) * (R.rankOneKappa X : ℚ) ^ 2) <
      (EvenCert.sqrtCost s : ℚ) * R.rankOneKappa X * f * R.rankOneN X +
        2 * (R.rankOneKappa X : ℚ) ^ 2) : False := by
  obtain ⟨D⟩ := E.centreDataEven_nonempty h (E.dimS_not_rational F h hirr)
  exact (isEmpty_centreDataEven_of_twoMoment E F X h hirr s f hs hs1 hdisc hineq).false D

end AutoTQFT
