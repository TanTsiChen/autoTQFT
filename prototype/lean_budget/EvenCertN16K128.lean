import EvenExclusion
import GaussTrace257

/-!
# The exclusion `(N, κ) = (16, 128)` (test case `(N, k) = (16, 8)` of `budget_core`)

A kernel-checked symbolic argument (no `native_decide`, no enumeration of roots of unity).

Here `κ² + 4N = 16448 = 8² · 257` and `N (κ² + 4N) = 2¹⁰ · 257`, so by the Cauchy theorem
every twist is a root of unity whose order involves only the primes `2` and `257`.
Write `g` for the quadratic Gauss sum of `257` (`g² = 257`) and, for a root of unity `y`,
`u y = T(y)`, `v y = T(y g) / 257`, with `T` the normalized trace (`GaussTrace257.lean`):
`u = v = 0` unless `y = ± ζ₂₅₇ᵇ`, in which case `u, v ∈ {± 1, ± 1/256, 0}` explicitly.

With `2 d_X - κ = ε · 8 g`, the first two moments of the remaining square mass `W = 8192` are
`P₁ = -32 - 32 ε g` and `P₂ = -32 + 8 ε (ν - 4t) g`, where `ν = ν₂(X) = ±1` and `t ∈ ℤ`.
Since `|v| ≤ 1/256`, the first moment needs mass `≥ 32 · 256 = 8192 = W`: the bound is tight.
Two dual functionals turn the tie into a contradiction:

* `Λ = -3/2 u(ξ) - ε 511/2 v(ξ) - 1/2 u(ξ²) + ε 3/2 v(ξ²)` is `≤ 1` on all roots of unity
  (`EvenCert.P257.cert_one`) and has value `8240 + 12 (ν - 4t)` on the moments, which
  exceeds `W` when `ν - 4t > -4`;
* `Λ' = -256 ε v(ξ²)` is `≤ 1` (`cert_two`) and has value `-2048 (ν - 4t)`, which exceeds `W`
  when `ν - 4t < -4`.

As `ν = ±1`, `ν - 4t ≠ -4`, so weak duality (`CentreDataEven.weak_duality`) fails in both cases.
-/

namespace AutoTQFT

open Finset

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}

/-- No even centre data exist for `(N, κ) = (16, 128)`, i.e. `(N, k) = (16, 8)`. -/
theorem isEmpty_centreDataEven_N16_K128 (E : SphericalRealization R) (F : FPDim R) (X : ι)
    (h : R.IsRankOneExtension X) (hirr : Irrational (F.d X))
    (hN : R.rankOneN X = 16) (hκ : R.rankOneKappa X = 128) :
    IsEmpty (CentreDataEven E X) := by
  refine ⟨fun D => ?_⟩
  classical
  have hN0' : 0 < R.rankOneN X := h.one_le_rankOneN
  have hirrS := E.dimS_not_rational F h hirr
  have hk : D.k = 8 := by
    have := D.hk
    rw [hN, hκ] at this
    omega
  set M := D.M with hMdef
  have hM : 0 < M := NeZero.pos _
  -- the primes of the twist orders
  have hprime : ∀ p : ℕ, p.Prime → p ∣ 257 * M → p ∣ 514 := by
    intro p hp hpd
    rcases (Nat.Prime.dvd_mul hp).mp hpd with h257 | hpM
    · exact h257.trans (by norm_num)
    · have := D.hM_cauchy p hp hpM
      rw [hN, hκ] at this
      have h' : p ∣ 2 ^ 10 * 257 := by norm_num at this ⊢; exact this
      rcases (Nat.Prime.dvd_mul hp).mp h' with h2 | h2
      · exact (hp.dvd_of_dvd_pow h2).trans (by norm_num)
      · exact h2.trans (by norm_num)
  -- the cyclotomic field `ℚ(ζ_{257 M})`
  set K' := 257 * M with hK'def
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
  set ζ : Lb := ζb ^ M with hζdef
  have hζ : IsPrimitiveRoot ζ 257 := hζb.pow hK' (by rw [hK'def, mul_comm])
  -- the field of the centre data embeds
  have hmem : D.ζ ∈ Lb := by
    have hprim : IsPrimitiveRoot (ζ' ^ 257) M := hζ'.pow hK' hK'def
    obtain ⟨i, -, hi⟩ := hprim.eq_pow_of_pow_eq_one D.hζ.pow_eq_one
    rw [← hi]
    apply pow_mem
    apply pow_mem
    exact IntermediateField.mem_adjoin_simple_self ℚ ζ'
  have hle : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ) ≤ Lb :=
    IntermediateField.adjoin_simple_le_iff.mpr hmem
  let ι := IntermediateField.inclusion hle
  have hιc (x : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)) : ((ι x : Lb) : ℂ) = (x : ℂ) := rfl
  -- the Gauss sum `g`
  set g : Lb := EvenCert.P257.gs ζ with hgdef
  have hgsq : g ^ 2 = ((257 : ℕ) : Lb) := by
    rw [EvenCert.P257.gs_sq hζ]; norm_num
  have hg0 : EvenCert.ntr g = 0 := by
    obtain ⟨-, h2, -, -⟩ := EvenCert.P257.uv_pm hζ 1 (Or.inl rfl) 0 (by norm_num)
    simp only [Int.cast_one, pow_zero, mul_one, one_mul, EvenCert.P257.leg_zero,
      Int.cast_zero] at h2
    rw [← hgdef] at h2
    linarith
  -- the spherical dimension and the sign `ε`
  set θ : Lb := ι ⟨E.dimS X, D.mem_d⟩ with hθdef
  have hθc : (θ : ℂ) = E.dimS X := rfl
  have hquad : θ ^ 2 = (16 : Lb) + (128 : Lb) * θ := by
    apply Subtype.ext
    have := E.dimS_X_quadratic h
    rw [hN, hκ] at this
    push_cast
    rw [hθc]
    exact this
  have hθ0 : (2 * θ - 128) ^ 2 = ((8 : Lb) * g) ^ 2 := by
    rw [mul_pow, hgsq]
    push_cast
    linear_combination 4 * hquad
  obtain ⟨ε, hε, hθε⟩ : ∃ ε : ℤ, (ε = 1 ∨ ε = -1) ∧ 2 * θ - 128 = (ε : Lb) * ((8 : Lb) * g) := by
    rcases sq_eq_sq_iff_eq_or_eq_neg.mp hθ0 with h1 | h1
    · exact ⟨1, Or.inl rfl, by rw [h1]; simp⟩
    · exact ⟨-1, Or.inr rfl, by rw [h1]; simp⟩
  have hθεc : 2 * E.dimS X - 128 = (ε : ℂ) * (8 * (g : ℂ)) := by
    have := congrArg (fun x : Lb => (x : ℂ)) hθε
    push_cast at this
    rw [hθc] at this
    exact this
  -- the branch `(ν, t)`
  obtain ⟨ν, hν, t, -, hP2c⟩ := D.exists_branch h hN0' hirrS
  -- the moments in the coordinates `a + b g`
  have h32 : ((32 : Lb) : ℂ) = 32 := map_ofNat Lb.val 32
  have h8 : ((8 : Lb) : ℂ) = 8 := map_ofNat Lb.val 8
  have h4 : ((4 : Lb) : ℂ) = 4 := map_ofNat Lb.val 4
  have hP1 : ι (D.P 1) = ((-32 : ℚ) : Lb) + ((-32 * (ε : ℚ) : ℚ) : Lb) * g := by
    apply Subtype.ext
    rw [hιc, D.coe_P_one h hN0' hirrS, hk, hκ]
    push_cast [h32, h8, h4]
    linear_combination (-4 : ℂ) * hθεc
  have hP2 : ι (D.P 2) = ((-32 : ℚ) : Lb) + ((8 * (ε : ℚ) * ((ν : ℚ) - 4 * t) : ℚ) : Lb) * g := by
    apply Subtype.ext
    rw [hιc, hP2c, hk, hκ]
    push_cast [h32, h8, h4]
    linear_combination ((ν : ℂ) - 4 * (t : ℂ)) * hθεc
  obtain ⟨c1, c2⟩ := EvenCert.ntr_coords hgsq hg0 (-32) (-32 * (ε : ℚ))
  obtain ⟨c3, c4⟩ := EvenCert.ntr_coords hgsq hg0 (-32) (8 * (ε : ℚ) * ((ν : ℚ) - 4 * t))
  -- the functionals
  let T : Lb →ₗ[ℚ] ℚ := EvenCert.ntr
  let Tg : Lb →ₗ[ℚ] ℚ := T ∘ₗ LinearMap.mulRight ℚ g
  have hεq : (ε : ℚ) = 1 ∨ (ε : ℚ) = -1 := by
    rcases hε with rfl | rfl <;> simp
  have hroot (ξ : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)) (hξ : ξ ^ D.M = 1) :
      (ι ξ) ^ (257 * M) = 1 := by
    rw [pow_mul', ← map_pow, hξ, map_one, one_pow]
  have hW : (2 * (R.rankOneN X : ℚ) + ((R.rankOneN X : ℚ) ^ 2 - 1) * (D.k : ℚ) ^ 2 / 2) =
      8192 := by
    rw [hN, hk]; norm_num
  have hνt : (ν : ℚ) - 4 * t ≠ -4 := by
    intro hc
    have : ν - 4 * t = -4 := by exact_mod_cast hc
    omega
  rcases lt_or_gt_of_ne hνt with hlt | hgt
  · -- `ν - 4t < -4`: the functional `Λ' = -256 ε v(ξ²)`
    let Λ₁ : (IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ)) →ₗ[ℚ] ℚ := 0
    let Λ₂ := ((-256 * (ε : ℚ) / 257) • Tg) ∘ₗ ι.toLinearMap
    have hΛ : ∀ ξ : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ),
        ξ ^ D.M = 1 → Λ₁ ξ + Λ₂ (ξ ^ 2) ≤ 1 := by
      intro ξ hξ
      have := EvenCert.P257.cert_two hζ (by positivity) (dvd_mul_right 257 M) hprime
        (hroot ξ hξ) (ε : ℚ) hεq
      simp only [Λ₁, Λ₂, Tg, T, LinearMap.zero_apply, LinearMap.comp_apply,
        LinearMap.smul_apply, AlgHom.toLinearMap_apply, LinearMap.mulRight_apply, smul_eq_mul,
        map_pow, zero_add]
      linarith
    have hdual := D.weak_duality h hN0' hirrS Λ₁ Λ₂ hΛ
    have hval : Λ₁ (D.P 1) + Λ₂ (D.P 2) = -2048 * ((ν : ℚ) - 4 * t) := by
      simp only [Λ₁, Λ₂, Tg, T, LinearMap.zero_apply, LinearMap.comp_apply,
        LinearMap.smul_apply, AlgHom.toLinearMap_apply, LinearMap.mulRight_apply, smul_eq_mul,
        zero_add]
      rw [hP2, c4]
      rcases hεq with h1 | h1 <;> rw [h1] <;> push_cast <;> ring
    rw [hval, hW] at hdual
    linarith
  · -- `ν - 4t > -4`: the functional `Λ`
    let Λ₁ := ((-3 / 2 : ℚ) • T + (-(ε : ℚ) * 511 / (2 * 257)) • Tg) ∘ₗ ι.toLinearMap
    let Λ₂ := ((-1 / 2 : ℚ) • T + ((ε : ℚ) * 3 / (2 * 257)) • Tg) ∘ₗ ι.toLinearMap
    have hΛ : ∀ ξ : IntermediateField.adjoin ℚ ({D.ζ} : Set ℂ),
        ξ ^ D.M = 1 → Λ₁ ξ + Λ₂ (ξ ^ 2) ≤ 1 := by
      intro ξ hξ
      have := EvenCert.P257.cert_one hζ (by positivity) (dvd_mul_right 257 M) hprime
        (hroot ξ hξ) (ε : ℚ) hεq
      simp only [Λ₁, Λ₂, Tg, T, LinearMap.comp_apply, LinearMap.add_apply,
        LinearMap.smul_apply, AlgHom.toLinearMap_apply, LinearMap.mulRight_apply, smul_eq_mul,
        map_pow]
      rcases hεq with h1 | h1 <;> rw [h1] at this ⊢ <;> linarith
    have hdual := D.weak_duality h hN0' hirrS Λ₁ Λ₂ hΛ
    have hval : Λ₁ (D.P 1) + Λ₂ (D.P 2) = 8240 + 12 * ((ν : ℚ) - 4 * t) := by
      simp only [Λ₁, Λ₂, Tg, T, LinearMap.comp_apply, LinearMap.add_apply,
        LinearMap.smul_apply, AlgHom.toLinearMap_apply, LinearMap.mulRight_apply, smul_eq_mul]
      rw [hP1, hP2, c1, c2, c3, c4]
      rcases hεq with h1 | h1 <;> rw [h1] <;> push_cast <;> ring
    rw [hval, hW] at hdual
    linarith

end AutoTQFT
