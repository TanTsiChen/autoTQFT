import Mathlib

open scoped BigOperators

namespace AutoTQFT

open Polynomial

/- The divisor sums of primitive roots are the sums of all roots of unity. -/
private theorem sum_divisors_sum_primitiveRoots {E : Type*} [Field E]
    {n : ℕ} (hn : 0 < n) {ξ : E} (hξ : IsPrimitiveRoot ξ n) :
    (∑ d ∈ n.divisors, ∑ x ∈ primitiveRoots d E, x) =
      if n = 1 then 1 else 0 := by
  classical
  rw [← Finset.sum_biUnion (fun _ _ _ _ h => IsPrimitiveRoot.disjoint h),
    ← IsPrimitiveRoot.nthRoots_one_eq_biUnion_primitiveRoots]
  rw [nthRootsFinset, ← Multiset.toFinset_eq hξ.nthRoots_one_nodup]
  simp only [Finset.sum_mk, Multiset.map_id']
  rw [hξ.nthRoots_eq (one_pow n)]
  simp only [mul_one]
  change (∑ i ∈ Finset.range n, ξ ^ i) = if n = 1 then 1 else 0
  by_cases h : n = 1
  · simp [h]
  · rw [ite_eq_right h]
    exact hξ.geom_sum_eq_zero (by omega)

/-- The sum of all primitive roots of a given positive order is the Möbius function. -/
theorem sum_primitiveRoots_eq_moebius {E : Type*} [Field E] [CharZero E]
    {n : ℕ} (hn : 0 < n) {ξ : E} (hξ : IsPrimitiveRoot ξ n) :
    ∑ x ∈ primitiveRoots n E, x = (ArithmeticFunction.moebius n : E) := by
  classical
  have hsum : ∀ m > 0, m ∣ n →
      (∑ d ∈ m.divisors, ∑ x ∈ primitiveRoots d E, x) =
        if m = 1 then (1 : E) else 0 := by
    intro m hm hmn
    exact sum_divisors_sum_primitiveRoots hm
      (hξ.pow hn (Nat.div_mul_cancel hmn).symm)
  have hinv := (ArithmeticFunction.sum_eq_iff_sum_mul_moebius_eq_on
    (f := fun d => ∑ x ∈ primitiveRoots d E, x)
    (g := fun m => if m = 1 then (1 : E) else 0)
    {m | m ∣ n} (fun _ _ h₁ h₂ => h₁.trans h₂)).mp hsum n hn dvd_rfl
  rw [Nat.sum_divisorsAntidiagonal'
    (fun a b => (ArithmeticFunction.moebius a : E) * if b = 1 then 1 else 0)] at hinv
  simpa [mul_ite, hn.ne'] using hinv.symm

open IntermediateField

/-- The trace of a primitive root, divided by the field degree, is `μ(n) / φ(n)`. -/
theorem trace_primitiveRoot_div_finrank {E : Type*} [Field E] [NumberField E]
    {n : ℕ} (hn : 0 < n) {ξ : E} (hξ : IsPrimitiveRoot ξ n) :
    (Algebra.trace ℚ E ξ) / (Module.finrank ℚ E : ℚ) =
      (ArithmeticFunction.moebius n : ℚ) / (Nat.totient n : ℚ) := by
  classical
  have hcoeff : -(cyclotomic n ℚ).nextCoeff = (ArithmeticFunction.moebius n : ℚ) := by
    apply (algebraMap ℚ E).injective
    rw [map_neg, ← nextCoeff_map_eq, map_cyclotomic,
      cyclotomic_eq_prod_X_sub_primitiveRoots hξ, prod_X_sub_C_nextCoeff, neg_neg,
      sum_primitiveRoots_eq_moebius hn hξ]
    simp only [map_intCast]
  have hdegree : Module.finrank ℚ ℚ⟮ξ⟯ = n.totient := by
    rw [IntermediateField.adjoin.finrank (IsIntegral.of_finite ℚ ξ),
      ← cyclotomic_eq_minpoly_rat hξ hn, natDegree_cyclotomic]
  have hdim : Module.finrank ℚ E = Module.finrank ℚ⟮ξ⟯ E * n.totient := by
    rw [← Module.finrank_mul_finrank ℚ ℚ⟮ξ⟯ E, hdegree, Nat.mul_comm]
  have hnonzero : (Module.finrank ℚ⟮ξ⟯ E : ℚ) ≠ 0 := by
    exact_mod_cast (Module.finrank_pos (R := ℚ⟮ξ⟯) (M := E)).ne'
  rw [trace_eq_finrank_mul_minpoly_nextCoeff, ← cyclotomic_eq_minpoly_rat hξ hn,
    hcoeff, hdim, Nat.cast_mul]
  exact mul_div_mul_left _ _ hnonzero

end AutoTQFT

#print axioms AutoTQFT.trace_primitiveRoot_div_finrank
#print axioms AutoTQFT.sum_primitiveRoots_eq_moebius
