Created [GaloisAverage.lean]($AUTOTQFT_WORK/multiplicity-budget/codex/pkg20/GaloisAverage.lean) and updated `TODO.md`. Compilation succeeded in `instrMCPdev` using your specified command, with no errors or warnings.

Every declaration below printed exactly `[propext, Classical.choice, Quot.sound]`. All targets are proved; no deviations or blockers.

Exact declaration statements, with proofs omitted:

```lean
namespace AutoTQFT

variable {L : Type*} [Field L] [NumberField L]
    (F : IntermediateField ℚ L)

noncomputable def galoisAverage : L →ₗ[F] F :=
  (Module.finrank F L : F)⁻¹ • Algebra.trace F L

theorem galoisAverage_apply (x : L) :
    galoisAverage F x =
      (Algebra.trace F L x) / (Module.finrank F L : F)

theorem galoisAverage_algebraMap (y : F) :
    galoisAverage F (algebraMap F L y) = y

theorem trace_galoisAverage (x : L) :
    (Algebra.trace ℚ F (galoisAverage F x)) / (Module.finrank ℚ F : ℚ) =
      (Algebra.trace ℚ L x) / (Module.finrank ℚ L : ℚ)

theorem trace_galoisAverage_primitiveRoot {ξ : L} {m : ℕ}
    (hξ : IsPrimitiveRoot ξ m) (hm : 0 < m) :
    (Algebra.trace ℚ F (galoisAverage F ξ)) / (Module.finrank ℚ F : ℚ) =
      (ArithmeticFunction.moebius m : ℚ) / (Nat.totient m : ℚ)

theorem rational_coordinate_galoisAverage (hF : Module.finrank ℚ F = 2)
    (θ : F) (hθ : Algebra.trace ℚ F θ = 0) {ξ : L} {m : ℕ}
    (hξ : IsPrimitiveRoot ξ m) (hm : 0 < m) (a b : ℚ)
    (hab : galoisAverage F ξ = algebraMap ℚ F a + b • θ) :
    a = (ArithmeticFunction.moebius m : ℚ) / (Nat.totient m : ℚ)

theorem galoisAverage_smul_ratCast (q : ℚ) (x : L) :
    galoisAverage F ((q : L) * x) = (q : F) * galoisAverage F x

end AutoTQFT
```