import Mathlib

/-!
# Linear algebra helpers for Frobenius–Schur indicators

Traces of endomorphisms of vector spaces of dimension `0` and `1`.
-/

namespace AutoTQFT

variable {M : Type*} [AddCommGroup M] [Module ℂ M] [FiniteDimensional ℂ M]

/-- On a zero-dimensional space every endomorphism has trace zero. -/
theorem trace_eq_zero_of_finrank_eq_zero (h : Module.finrank ℂ M = 0) (L : M →ₗ[ℂ] M) :
    LinearMap.trace ℂ M L = 0 := by
  rw [LinearMap.trace_eq_matrix_trace ℂ (Module.finBasis ℂ M)]
  have : IsEmpty (Fin (Module.finrank ℂ M)) := by rw [h]; infer_instance
  exact Matrix.trace_eq_zero_of_isEmpty _

/-- On a one-dimensional space an endomorphism is a scalar, equal to its trace. -/
theorem eq_trace_smul_of_finrank_eq_one (h : Module.finrank ℂ M = 1) (L : M →ₗ[ℂ] M) (v : M) :
    L v = LinearMap.trace ℂ M L • v := by
  obtain ⟨c, hc, -⟩ := L.existsUnique_eq_smul_id_of_finrank_eq_one h
  rw [hc]
  simp [h]

/-- On a one-dimensional space, an endomorphism fixing a nonzero vector has trace one. -/
theorem trace_eq_one_of_fixed (h : Module.finrank ℂ M = 1) (L : M →ₗ[ℂ] M) (v : M)
    (hv : v ≠ 0) (hL : L v = v) : LinearMap.trace ℂ M L = 1 := by
  have := eq_trace_smul_of_finrank_eq_one h L v
  rw [hL] at this
  have h2 : (1 - LinearMap.trace ℂ M L) • v = 0 := by
    rw [sub_smul, one_smul, ← this, sub_self]
  rcases smul_eq_zero.mp h2 with h3 | h3
  · linear_combination -h3
  · exact absurd h3 hv

/-- On a one-dimensional space, an endomorphism with `L (L v) = v` for a nonzero `v` has
trace `±1`. -/
theorem trace_eq_pm_one_of_sq (h : Module.finrank ℂ M = 1) (L : M →ₗ[ℂ] M) (v : M)
    (hv : v ≠ 0) (hL : L (L v) = v) :
    LinearMap.trace ℂ M L = 1 ∨ LinearMap.trace ℂ M L = -1 := by
  have h1 := eq_trace_smul_of_finrank_eq_one h L v
  rw [h1, map_smul, h1, smul_smul] at hL
  have h2 : (1 - LinearMap.trace ℂ M L * LinearMap.trace ℂ M L) • v = 0 := by
    rw [sub_smul, one_smul, hL, sub_self]
  rcases smul_eq_zero.mp h2 with h3 | h3
  · have : (LinearMap.trace ℂ M L - 1) * (LinearMap.trace ℂ M L + 1) = 0 := by
      linear_combination -h3
    rcases mul_eq_zero.mp this with h4 | h4
    · left; linear_combination h4
    · right; linear_combination h4
  · exact absurd h3 hv

end AutoTQFT
