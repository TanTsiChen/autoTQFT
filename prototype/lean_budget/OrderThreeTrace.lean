import Mathlib

/-!
# Traces of operators of order three

Let `e` and `f` be operators with `e f = f e = f` and `f³ = e` (for `e = 1`:
`f³ = 1`). With a primitive cube root of unity `ω`, the operators
`E_i = (e + ω^{2i} f + ω^{i} f²)/3` are idempotents with `∑ E_i = e` and `f E_i = ω^i E_i`.
Writing `r_i = rank E_i ∈ ℕ` (`trace_idem`):
`∑ r_i = tr e`, `tr f = ∑ r_i ω^i`, `tr f² = ∑ r_i ω^{2i}` (`order_three_trace`).

No inner product or conjugation is used; this is the algebraic replacement for "the eigenvalues of
a unitary of order three".
-/

namespace AutoTQFT

open Module Finset

variable {V : Type*} [AddCommGroup V] [Module ℂ V] [FiniteDimensional ℂ V]

/-- The trace of an idempotent is the dimension of its range. -/
theorem trace_idem {e : Module.End ℂ V} (he : IsIdempotentElem e) :
    LinearMap.trace ℂ V e = (finrank ℂ (LinearMap.range e) : ℂ) :=
  ((LinearMap.isProj_range_iff_isIdempotentElem e).mpr he).trace

/-- Algebra of the projectors in a commutative ring: if `a² = b`, `b² = a`, `ab = 1` and `3t = 1`,
then `E = t (F³ + a F + b F²)` satisfies `E² - E = t²(F² + 3a + 2bF)(F⁴ - F)`. -/
theorem proj_idem {A : Type*} [CommRing A] {F a b t : A} (e1 : a ^ 2 = b)
    (e2 : b ^ 2 = a) (e3 : a * b = 1) (e4 : t * 3 = 1) :
    (t * (F ^ 3 + a * F + b * F ^ 2)) * (t * (F ^ 3 + a * F + b * F ^ 2)) =
      t * (F ^ 3 + a * F + b * F ^ 2) + t ^ 2 * (F ^ 2 + 3 * a + 2 * b * F) * (F ^ 4 - F) := by
  linear_combination t ^ 2 * F ^ 2 * e1 +
    2 * t ^ 2 * F ^ 3 * e3 + t ^ 2 * F ^ 4 * e2 + t * (F ^ 3 + a * F + b * F ^ 2) * e4

theorem proj_eig {A : Type*} [CommRing A] {F a b t : A} (e2 : b ^ 2 = a) (e3 : a * b = 1) :
    F * (t * (F ^ 3 + a * F + b * F ^ 2)) =
      b * (t * (F ^ 3 + a * F + b * F ^ 2)) + t * (F ^ 4 - F) := by
  linear_combination (-t) * F * e3 - t * F ^ 2 * e2

/-- **Traces of an operator of order three** (relative to an idempotent `e`). -/
theorem order_three_trace {ω : ℂ} (hω : IsPrimitiveRoot ω 3) {e f : Module.End ℂ V}
    (hfe : f * e = f) (hef : e * f = f) (hf3 : f ^ 3 = e) :
    ∃ r : Fin 3 → ℕ, ((∑ i, r i : ℕ) : ℂ) = LinearMap.trace ℂ V e ∧
      LinearMap.trace ℂ V f = ∑ i : Fin 3, (r i : ℂ) * ω ^ (i : ℕ) ∧
      LinearMap.trace ℂ V (f ^ 2) = ∑ i : Fin 3, (r i : ℂ) * ω ^ (2 * (i : ℕ)) := by
  classical
  have hω3 : ω ^ 3 = 1 := hω.pow_eq_one
  have hsum : 1 + ω + ω ^ 2 = 0 := by
    have := hω.geom_sum_eq_zero (by norm_num)
    simpa [Finset.sum_range_succ] using this
  have hf4 : f ^ 4 = f := by rw [pow_succ, hf3, hef]
  have hω4 : ∀ i : ℕ, (ω ^ (2 * i)) ^ 2 = ω ^ i ∧ (ω ^ i) ^ 2 = ω ^ (2 * i) ∧
      ω ^ (2 * i) * ω ^ i = 1 := by
    intro i
    refine ⟨?_, ?_, ?_⟩
    · rw [← pow_mul, show 2 * i * 2 = i + 3 * i by ring, pow_add, pow_mul, hω3, one_pow,
        mul_one]
    · rw [← pow_mul, mul_comm]
    · rw [← pow_add, show 2 * i + i = 3 * i by ring, pow_mul, hω3, one_pow]
  -- polynomial calculus
  open Polynomial in
  let φ : ℂ[X] →ₐ[ℂ] Module.End ℂ V := Polynomial.aeval f
  have hφX : φ X = f := Polynomial.aeval_X f
  have hφ4 : φ (X ^ 4 - X) = 0 := by simp [φ, hf4]
  let a : Fin 3 → ℂ := fun i => ω ^ (2 * (i : ℕ))
  let b : Fin 3 → ℂ := fun i => ω ^ (i : ℕ)
  let EP : Fin 3 → ℂ[X] := fun i =>
    C (1 / 3) * (X ^ 3 + C (a i) * X + C (b i) * X ^ 2)
  let Ev : Fin 3 → Module.End ℂ V := fun i => φ (EP i)
  have e4 : (C (1 / 3 : ℂ) : ℂ[X]) * 3 = 1 := by
    rw [← map_ofNat C 3, ← C_mul]; norm_num
  have hEv_idem : ∀ i, IsIdempotentElem (Ev i) := by
    intro i
    obtain ⟨h1, h2, h3⟩ := hω4 i
    have := proj_idem (F := (X : ℂ[X])) (show C (a i) ^ 2 = C (b i) by rw [← C_pow, h1])
      (show C (b i) ^ 2 = C (a i) by rw [← C_pow, h2])
      (show C (a i) * C (b i) = 1 by rw [← C_mul, show a i * b i = 1 from h3, C_1]) e4
    change EP i * EP i = EP i + _ at this
    have h' := congrArg φ this
    rw [map_mul, map_add, map_mul (f := φ) _ (X ^ 4 - X), hφ4, mul_zero, add_zero] at h'
    exact h'
  have hfEv : ∀ i, f * Ev i = b i • Ev i := by
    intro i
    obtain ⟨h1, h2, h3⟩ := hω4 i
    have := proj_eig (F := (X : ℂ[X])) (t := C (1 / 3 : ℂ))
      (show C (b i) ^ 2 = C (a i) by rw [← C_pow, h2])
      (show C (a i) * C (b i) = 1 by rw [← C_mul, show a i * b i = 1 from h3, C_1])
    change X * EP i = C (b i) * EP i + _ at this
    have h' := congrArg φ this
    rw [map_add, map_mul (f := φ) _ (X ^ 4 - X), hφ4, mul_zero, add_zero, map_mul φ X,
      map_mul φ (C (b i)), hφX] at h'
    have hC : φ (C (b i)) = algebraMap ℂ _ (b i) := Polynomial.aeval_C f (b i)
    rw [hC] at h'
    rw [Algebra.smul_def]
    exact h'
  have hsumE : ∑ i, Ev i = e := by
    have s1 : C (a 0) + C (a 1) + C (a 2) = (0 : ℂ[X]) := by
      rw [← C_add, ← C_add]
      have : a 0 + a 1 + a 2 = 0 := by
        simp only [a, Fin.val_zero, Fin.val_one, Fin.val_two]
        rw [show 2 * 2 = 1 + 3 by norm_num, pow_add, hω3]
        linear_combination hsum
      rw [this, C_0]
    have s2 : C (b 0) + C (b 1) + C (b 2) = (0 : ℂ[X]) := by
      rw [← C_add, ← C_add]
      have : b 0 + b 1 + b 2 = 0 := by
        simp only [b, Fin.val_zero, Fin.val_one, Fin.val_two, pow_zero, pow_one]; exact hsum
      rw [this, C_0]
    have hP : ∑ i, EP i = X ^ 3 := by
      simp only [EP, Fin.sum_univ_three]
      linear_combination C (1 / 3 : ℂ) * X * s1 + C (1 / 3 : ℂ) * X ^ 2 * s2 + X ^ 3 * e4
    have := congrArg φ hP
    rw [map_sum, map_pow, hφX, hf3] at this
    exact this
  have hf_eq : f = ∑ i, b i • Ev i := by
    rw [← Finset.sum_congr rfl (fun i _ => hfEv i), ← Finset.mul_sum, hsumE, hfe]
  have hf2_eq : f ^ 2 = ∑ i, a i • Ev i := by
    have : ∀ i, f ^ 2 * Ev i = a i • Ev i := by
      intro i
      obtain ⟨h1, h2, h3⟩ := hω4 i
      rw [pow_two, mul_assoc, hfEv, mul_smul_comm, hfEv, smul_smul, ← pow_two]
      exact congrArg (· • Ev i) h2
    rw [← Finset.sum_congr rfl (fun i _ => this i), ← Finset.mul_sum, hsumE, pow_two, mul_assoc,
      hfe]
  refine ⟨fun i => finrank ℂ (LinearMap.range (Ev i)), ?_, ?_, ?_⟩
  · rw [← hsumE, map_sum]; push_cast
    exact Finset.sum_congr rfl fun i _ => (trace_idem (hEv_idem i)).symm
  · rw [hf_eq, map_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [map_smul, trace_idem (hEv_idem i), smul_eq_mul, mul_comm]
  · rw [hf2_eq, map_sum]
    refine Finset.sum_congr rfl fun i _ => ?_
    rw [map_smul, trace_idem (hEv_idem i), smul_eq_mul, mul_comm]

end AutoTQFT
