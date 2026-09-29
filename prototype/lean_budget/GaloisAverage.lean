import CyclotomicTrace

/-!+# Normalized traces over intermediate fields

For a number field `L` and an intermediate field `F` of `L / ℚ`,
`galoisAverage F` is the `F`-linear map `Tr_{L/F} / [L : F]`. It fixes `F`,
and its normalized rational trace agrees with that of its input. No Galois
hypothesis is needed for these normalized-trace identities.

For a primitive root of unity, the normalized trace is the Möbius function
divided by Euler's totient. In a quadratic intermediate field, any expression
of its average as `a + b • θ`, with `θ` of trace zero, therefore has this
value as its rational coordinate `a`.
-/

namespace AutoTQFT

variable {L : Type*} [Field L] [NumberField L] (F : IntermediateField ℚ L)

/-- The normalized relative trace, regarded as an `F`-linear map. -/
noncomputable def galoisAverage : L →ₗ[F] F :=
  (Module.finrank F L : F)⁻¹ • Algebra.trace F L

/-- The Galois average is the relative trace divided by the relative degree. -/
theorem galoisAverage_apply (x : L) :
    galoisAverage F x = (Algebra.trace F L x) / (Module.finrank F L : F) := by
  simp [galoisAverage, div_eq_mul_inv, mul_comm]

/-- The normalized relative trace fixes every element of the intermediate field. -/
theorem galoisAverage_algebraMap (y : F) :
    galoisAverage F (algebraMap F L y) = y := by
  have hdegree : (Module.finrank F L : F) ≠ 0 := by
    exact_mod_cast (Module.finrank_pos (R := F) (M := L)).ne'
  rw [galoisAverage_apply, Algebra.trace_algebraMap, nsmul_eq_mul]
  exact mul_div_cancel_left₀ y hdegree

/-- Normalized traces are compatible with the tower `L / F / ℚ`. -/
theorem trace_galoisAverage (x : L) :
    (Algebra.trace ℚ F (galoisAverage F x)) / (Module.finrank ℚ F : ℚ) =
      (Algebra.trace ℚ L x) / (Module.finrank ℚ L : ℚ) := by
  have havg : galoisAverage F x =
      (Module.finrank F L : ℚ)⁻¹ • Algebra.trace F L x := by
    rw [galoisAverage_apply, Algebra.smul_def, map_inv₀, map_natCast,
      div_eq_mul_inv, mul_comm]
  rw [havg, map_smul, Algebra.trace_trace, smul_eq_mul,
    ← Module.finrank_mul_finrank ℚ F L, Nat.cast_mul]
  simp [div_eq_mul_inv, mul_comm, mul_assoc]

/-- The normalized rational trace of the average of a primitive root is `μ(m) / φ(m)`. -/
theorem trace_galoisAverage_primitiveRoot {ξ : L} {m : ℕ}
    (hξ : IsPrimitiveRoot ξ m) (hm : 0 < m) :
    (Algebra.trace ℚ F (galoisAverage F ξ)) / (Module.finrank ℚ F : ℚ) =
      (ArithmeticFunction.moebius m : ℚ) / (Nat.totient m : ℚ) := by
  rw [trace_galoisAverage]
  exact trace_primitiveRoot_div_finrank hm hξ

/-- In degree two, a decomposition along a trace-zero element determines the rational
coordinate of the average. The asserted decomposition suffices; no basis is required. -/
theorem rational_coordinate_galoisAverage (hF : Module.finrank ℚ F = 2)
    (θ : F) (hθ : Algebra.trace ℚ F θ = 0) {ξ : L} {m : ℕ}
    (hξ : IsPrimitiveRoot ξ m) (hm : 0 < m) (a b : ℚ)
    (hab : galoisAverage F ξ = algebraMap ℚ F a + b • θ) :
    a = (ArithmeticFunction.moebius m : ℚ) / (Nat.totient m : ℚ) := by
  have htrace := trace_galoisAverage_primitiveRoot F hξ hm
  rw [hab, map_add, Algebra.trace_algebraMap, map_smul, hθ, hF] at htrace
  simpa [nsmul_eq_mul] using htrace

/-- Rational scalar multiplication passes through the `F`-linear average. -/
theorem galoisAverage_smul_ratCast (q : ℚ) (x : L) :
    galoisAverage F ((q : L) * x) = (q : F) * galoisAverage F x := by
  simpa only [Algebra.smul_def, map_ratCast] using (galoisAverage F).map_smul (q : F) x

end AutoTQFT

#print axioms AutoTQFT.galoisAverage
#print axioms AutoTQFT.galoisAverage_apply
#print axioms AutoTQFT.galoisAverage_algebraMap
#print axioms AutoTQFT.trace_galoisAverage
#print axioms AutoTQFT.trace_galoisAverage_primitiveRoot
#print axioms AutoTQFT.rational_coordinate_galoisAverage
#print axioms AutoTQFT.galoisAverage_smul_ratCast
