import Mathlib

/-!
# The Frobenius congruence in cyclotomic fields

For a prime `p` and the automorphism `σ_p : ζ ↦ ζ^p` of `ℚ(ζ_M)`, every algebraic integer `x`
of the field satisfies `σ_p(x) ≡ x^p (mod p)`: `σ_p(x) - x^p = p · w` with `w` an algebraic
integer (`frobenius_congr`). The proof uses only that the ring of integers is `ℤ[ζ]`
(`IsCyclotomicExtension.Rat.isIntegralClosure_adjoin_singleton`) and the polynomial identity
`f(X)^p ≡ f(X^p) (mod p)` in `ℤ[X]` (`ZMod.expand_card`).

Consequence (`quadratic_frobenius`): if `y` is an algebraic integer of `ℚ(ζ_M)` with `y² = Δ ∈ ℤ`,
`p ∤ Δ`, and `σ_p(y) = ε y` with `ε = ±1`, then `p ∣ Δ^{(p-1)/2} - ε` (Euler's criterion
decides the Galois action of `σ_p` on `√Δ`).
-/

namespace AutoTQFT

open Polynomial

/-- `f^p - f(X^p)` is divisible by `p` in `ℤ[X]`. -/
theorem exists_pow_sub_expand (p : ℕ) [hp : Fact p.Prime] (f : ℤ[X]) :
    ∃ g : ℤ[X], f ^ p - expand ℤ p f = C (p : ℤ) * g := by
  have hmap : (f ^ p - expand ℤ p f).map (Int.castRingHom (ZMod p)) = 0 := by
    rw [Polynomial.map_sub, Polynomial.map_pow, Polynomial.map_expand, ZMod.expand_card, sub_self]
  have hmem : f ^ p - expand ℤ p f ∈ RingHom.ker (Polynomial.mapRingHom (Int.castRingHom (ZMod p))) :=
    hmap
  rw [Polynomial.ker_mapRingHom, ZMod.ker_intCastRingHom, Ideal.map_span, Set.image_singleton,
    Ideal.mem_span_singleton] at hmem
  obtain ⟨g, hg⟩ := hmem
  exact ⟨g, hg⟩

/-- **Frobenius congruence.** In a cyclotomic field `K = ℚ(ζ)` (`ζ` primitive `M`-th root of
unity), for an automorphism `σ` with `σ ζ = ζ^p` (`p` prime) and an algebraic integer `x ∈ K`,
`σ x - x^p = p · w` with `w` an algebraic integer of `K`. -/
theorem frobenius_congr {K : Type*} [Field K] [CharZero K] {M : ℕ} [NeZero M]
    [IsCyclotomicExtension {M} ℚ K] {ζ : K} (hζ : IsPrimitiveRoot ζ M) (p : ℕ) [Fact p.Prime]
    (σ : K ≃ₐ[ℚ] K) (hσ : σ ζ = ζ ^ p) {x : K} (hx : IsIntegral ℤ x) :
    ∃ w : K, IsIntegral ℤ w ∧ σ x - x ^ p = (p : K) * w := by
  have hcl := IsCyclotomicExtension.Rat.isIntegralClosure_adjoin_singleton hζ
  obtain ⟨y, hy⟩ := hcl.isIntegral_iff.1 hx
  have hy' : (algebraMap (Algebra.adjoin ℤ ({ζ} : Set K)) K y) ∈ Algebra.adjoin ℤ ({ζ} : Set K) :=
    y.2
  rw [hy, Algebra.adjoin_singleton_eq_range_aeval] at hy'
  obtain ⟨f, hf⟩ := hy'
  obtain ⟨g, hg⟩ := exists_pow_sub_expand p f
  refine ⟨-(aeval ζ g), ?_, ?_⟩
  · have hz : ζ ∈ integralClosure ℤ K := hζ.isIntegral (NeZero.pos M)
    have : aeval ζ g ∈ integralClosure ℤ K := by
      rw [aeval_eq_sum_range]
      exact Subalgebra.sum_mem _ fun i _ => Subalgebra.smul_mem _ (Subalgebra.pow_mem _ hz _) _
    exact IsIntegral.neg this
  · have hσx : σ x = aeval ζ (expand ℤ p f) := by
      rw [← hf]
      change σ.toAlgHom.restrictScalars ℤ (aeval ζ f) = _
      rw [← Polynomial.aeval_algHom_apply, expand_aeval]
      congr 1
      simp [hσ]
    have h2 : aeval ζ (f ^ p - expand ℤ p f) = aeval ζ (C (p : ℤ) * g) := by rw [hg]
    rw [map_sub, map_pow, map_mul, aeval_C] at h2
    simp only [eq_intCast, Int.cast_natCast] at h2
    rw [hσx, ← hf]
    simp only [AlgHom.toRingHom_eq_coe, RingHom.coe_coe] at h2 ⊢
    linear_combination -h2

/-- A rational number whose image in a characteristic-zero field is an algebraic integer is an
integer. -/
theorem exists_int_of_isIntegral_ratCast {K : Type*} [Field K] [CharZero K] (q : ℚ)
    (hq : IsIntegral ℤ (q : K)) : ∃ z : ℤ, (z : ℚ) = q := by
  have h1 : IsIntegral ℤ q := by
    have hinj : Function.Injective ((algebraMap ℚ K).toIntAlgHom : ℚ →ₐ[ℤ] K) :=
      (algebraMap ℚ K).injective
    rw [← isIntegral_algHom_iff _ hinj]
    simpa using hq
  obtain ⟨z, hz⟩ := IsIntegrallyClosed.isIntegral_iff.1 h1
  exact ⟨z, by simpa using hz⟩

/-- **Euler's criterion for the Frobenius.** Let `y` be an algebraic integer of `ℚ(ζ_M)` with
`y² = Δ ∈ ℤ`, let `p` be an odd prime not dividing `Δ`, and `σ ζ = ζ^p`. If `σ y = ε y` with
`ε ∈ ℤ`, then `p ∣ Δ^{(p-1)/2} - ε`. -/
theorem quadratic_frobenius {K : Type*} [Field K] [CharZero K] {M : ℕ} [NeZero M]
    [IsCyclotomicExtension {M} ℚ K] {ζ : K} (hζ : IsPrimitiveRoot ζ M) (p : ℕ) [hp : Fact p.Prime]
    (hp2 : p ≠ 2) (σ : K ≃ₐ[ℚ] K) (hσ : σ ζ = ζ ^ p) {y : K} (hy : IsIntegral ℤ y) (Δ ε : ℤ)
    (hyΔ : y ^ 2 = (Δ : K)) (hpΔ : ¬ (p : ℤ) ∣ Δ) (hσy : σ y = (ε : K) * y) :
    (p : ℤ) ∣ Δ ^ ((p - 1) / 2) - ε := by
  obtain ⟨w, hw, hwy⟩ := frobenius_congr hζ p σ hσ hy
  have hodd : p = 2 * ((p - 1) / 2) + 1 := by
    rcases hp.out.eq_two_or_odd with h | h
    · exact absurd h hp2
    · omega
  set m := (p - 1) / 2
  have hyp : y ^ p = (Δ : K) ^ m * y := by
    rw [hodd, pow_succ, pow_mul, hyΔ]
  have key : ((ε - Δ ^ m) * Δ : ℤ) = ((p : K) * (w * y)) := by
    push_cast
    linear_combination y * hwy - y * hσy + y * hyp - ((ε : K) - (Δ : K) ^ m) * hyΔ
  have hint : IsIntegral ℤ (w * y) := hw.mul hy
  have hp0 : (p : K) ≠ 0 := by exact_mod_cast hp.out.ne_zero
  have hq : (w * y) = ((((ε - Δ ^ m) * Δ : ℤ) : ℚ) / p : ℚ) := by
    push_cast at key ⊢
    rw [eq_div_iff hp0]
    linear_combination -key
  rw [hq] at hint
  obtain ⟨z, hz⟩ := exists_int_of_isIntegral_ratCast _ hint
  have hz' : (ε - Δ ^ m) * Δ = p * z := by
    have hp0' : (p : ℚ) ≠ 0 := by exact_mod_cast hp.out.ne_zero
    rw [eq_div_iff hp0'] at hz
    exact_mod_cast (by linear_combination -hz : (((ε - Δ ^ m) * Δ : ℤ) : ℚ) = p * z)
  have hdvd : (p : ℤ) ∣ (ε - Δ ^ m) * Δ := ⟨z, hz'⟩
  have hpp : Prime (p : ℤ) := Nat.prime_iff_prime_int.mp hp.out
  rcases hpp.dvd_or_dvd hdvd with h | h
  · rw [← dvd_neg]; simpa using h
  · exact absurd h hpΔ

end AutoTQFT
