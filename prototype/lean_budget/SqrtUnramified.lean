import Mathlib

/-!
# Square roots ramified at `p` are not in `ℚ(ζ_m)` for `p ∤ m`

If `p` is a prime with `p ∥ s` and `p ∤ m`, then `s` has no square root in `ℚ(ζ_m)`: the prime `p`
is unramified in `ℚ(ζ_m)` (`IsCyclotomicExtension.Rat.ramificationIdx_eq_of_not_dvd`), while a
square root `y` of `s` would give `y ∈ P`, `s ∈ P²` for every prime `P ∣ p`, hence `p ∈ P²`
(`P²` is `P`-primary and `s / p ∉ P`).

* `not_sq_eq_of_not_dvd`: the statement in a cyclotomic number field.
* `not_sq_eq_of_mem_adjoin`: the same inside `ℚ(ζ) ⊂ ℂ` for a primitive `m`-th root `ζ`.
-/

namespace AutoTQFT

open Ideal NumberField

/-- **`√s ∉ ℚ(ζ_m)` when `p ∥ s`, `p ∤ m`.** -/
theorem not_sq_eq_of_not_dvd {m : ℕ} [NeZero m] (K : Type*) [Field K] [NumberField K]
    [IsCyclotomicExtension {m} ℚ K] (p : ℕ) [hp : Fact p.Prime] (hm : ¬ p ∣ m) (s : ℤ)
    (hps : (p : ℤ) ∣ s) (hp2 : ¬ (p : ℤ) ^ 2 ∣ s) (x : K) (hx : x ^ 2 = s) : False := by
  obtain ⟨⟨P, hPp, hPl⟩⟩ := (span {(p : ℤ)}).nonempty_primesOver (S := 𝓞 K)
  have he := IsCyclotomicExtension.Rat.ramificationIdx_eq_of_not_dvd p K P hm
  have hp0 : span {(p : ℤ)} ≠ ⊥ := by simp [hp.out.ne_zero]
  rw [← Ideal.ramificationIdx'_eq_ramificationIdx (span {(p : ℤ)}) P hp0] at he
  have hxi : IsIntegral ℤ x := by
    refine ⟨Polynomial.X ^ 2 - Polynomial.C s, Polynomial.monic_X_pow_sub_C _ two_ne_zero, ?_⟩
    rw [Polynomial.eval₂_sub, Polynomial.eval₂_X_pow, Polynomial.eval₂_C, hx]
    simp
  obtain ⟨y, hyx⟩ : ∃ y : 𝓞 K, (y : K) = x := ⟨⟨x, hxi⟩, rfl⟩
  have hy : y ^ 2 = (s : 𝓞 K) := by
    apply RingOfIntegers.ext
    subst hyx
    simpa using hx
  have hunder : P.under ℤ = span {(p : ℤ)} := hPl.over.symm
  have hmemP : ∀ z : ℤ, (z : 𝓞 K) ∈ P ↔ (p : ℤ) ∣ z := by
    intro z
    rw [← mem_span_singleton, ← hunder]
    simp
  obtain ⟨t, rfl⟩ := hps
  have hsP : ((p * t : ℤ) : 𝓞 K) ∈ P := (hmemP _).mpr (dvd_mul_right _ _)
  have hyP : y ∈ P := hPp.mem_of_pow_mem 2 (by rw [hy]; exact hsP)
  have hsP2 : ((p * t : ℤ) : 𝓞 K) ∈ P ^ 2 := by rw [← hy]; exact pow_mem_pow hyP 2
  have htP : (t : 𝓞 K) ∉ P := by
    intro htP
    obtain ⟨t', rfl⟩ := (hmemP t).mp htP
    exact hp2 ⟨t', by ring⟩
  have hP0 : P ≠ ⊥ := by
    intro h0
    have : ((p : ℤ) : 𝓞 K) ∈ P := (hmemP _).mpr dvd_rfl
    rw [h0, mem_bot] at this
    exact hp.out.ne_zero (by exact_mod_cast this)
  have hPmax : P.IsMaximal := hPp.isMaximal hP0
  have hprim : (P ^ 2).IsPrimary := by
    apply isPrimary_of_isMaximal_radical
    rw [Ideal.radical_pow _ two_ne_zero, hPp.radical]
    exact hPmax
  have hpP2 : ((p : ℤ) : 𝓞 K) ∈ P ^ 2 := by
    have hmul : (t : 𝓞 K) • ((p : ℤ) : 𝓞 K) ∈ P ^ 2 := by
      rw [smul_eq_mul, mul_comm]; push_cast at hsP2 ⊢; exact hsP2
    rcases hprim.2 hmul with h1 | ⟨n, hn⟩
    · exact h1
    · exfalso
      have : (t : 𝓞 K) ^ n ∈ P ^ 2 := by
        have := hn (Submodule.smul_mem_pointwise_smul (1 : 𝓞 K) ((t : 𝓞 K) ^ n) ⊤ trivial)
        simpa using this
      exact htP (hPp.mem_of_pow_mem n (pow_le_self two_ne_zero this))
  have hle : map (algebraMap ℤ (𝓞 K)) (span {(p : ℤ)}) ≤ P := by
    rw [map_le_iff_le_comap, span_le, Set.singleton_subset_iff]
    exact (hmemP _).mpr dvd_rfl
  have hle2 : map (algebraMap ℤ (𝓞 K)) (span {(p : ℤ)}) ≤ P ^ 2 := by
    rw [map_le_iff_le_comap, span_le, Set.singleton_subset_iff]
    simpa using hpP2
  exact ((Ideal.ramificationIdx'_ne_one_iff hle).mpr hle2) he

/-- **`√s ∉ ℚ(ζ)` inside `ℂ`** for a primitive `m`-th root of unity `ζ`, when `p ∥ s` and
`p ∤ m`. -/
theorem not_sq_eq_of_mem_adjoin {m : ℕ} (hm0 : 0 < m) {ζ : ℂ} (hζ : IsPrimitiveRoot ζ m)
    (p : ℕ) [Fact p.Prime] (hm : ¬ p ∣ m) (s : ℤ) (hps : (p : ℤ) ∣ s)
    (hp2 : ¬ (p : ℤ) ^ 2 ∣ s) {x : ℂ} (hxK : x ∈ IntermediateField.adjoin ℚ ({ζ} : Set ℂ))
    (hx : x ^ 2 = s) : False := by
  have : NeZero m := ⟨hm0.ne'⟩
  let K := IntermediateField.adjoin ℚ ({ζ} : Set ℂ)
  have hcyc : IsCyclotomicExtension {m} ℚ K := by
    have hi : IsIntegral ℚ ζ := (hζ.isIntegral hm0).tower_top
    change IsCyclotomicExtension {m} ℚ (IntermediateField.adjoin ℚ ({ζ} : Set ℂ)).toSubalgebra
    rw [IntermediateField.adjoin_simple_toSubalgebra_of_isAlgebraic hi.isAlgebraic]
    exact hζ.adjoin_isCyclotomicExtension ℚ
  have : NumberField K := IsCyclotomicExtension.numberField {m} ℚ K
  exact not_sq_eq_of_not_dvd K p hm s hps hp2 ⟨x, hxK⟩ (Subtype.ext (by
    rw [IntermediateField.coe_pow]; simpa using hx))

end AutoTQFT
