import SphericalRealization

/-!
# Nonvanishing of the global dimension

The spherical dimensions form a character `χ` of the fusion ring with `χ(i*) = χ(i)`.
Frobenius reciprocity makes the left multiplication matrices satisfy `L_{i*} = L_iᵀ`, so the
character vector `v = (χ_j)_j` gives `χ(i*) ‖v‖² = conj(χ(i)) ‖v‖²`. Hence `χ` is real and
`∑ χ_i² = ‖v‖² ≥ |χ(1)|² = 1`.
-/

namespace AutoTQFT

open CategoryTheory

namespace SphericalRealization

variable {ι : Type} [Fintype ι] [DecidableEq ι] {R : FusionRingData ι}
    (E : SphericalRealization R)

theorem dimS_mul_normSq (i : ι) :
    E.dimS (R.dual i) * ∑ j, (starRingEnd ℂ) (E.dimS j) * E.dimS j =
      (starRingEnd ℂ) (E.dimS i) * ∑ j, (starRingEnd ℂ) (E.dimS j) * E.dimS j := by
  have h1 : E.dimS (R.dual i) * ∑ j, (starRingEnd ℂ) (E.dimS j) * E.dimS j =
      ∑ j, ∑ k, (R.N i k j : ℂ) * (starRingEnd ℂ) (E.dimS j) * E.dimS k := by
    rw [Finset.mul_sum]
    refine Finset.sum_congr rfl fun j _ => ?_
    rw [mul_left_comm, E.dimS_mul, Finset.mul_sum]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [R.frob_left (R.dual i) j k, R.dual_dual]
    ring
  have h2 : (starRingEnd ℂ) (E.dimS i) * ∑ j, (starRingEnd ℂ) (E.dimS j) * E.dimS j =
      ∑ j, ∑ k, (R.N i k j : ℂ) * (starRingEnd ℂ) (E.dimS j) * E.dimS k := by
    rw [Finset.mul_sum, Finset.sum_comm]
    refine Finset.sum_congr rfl fun k _ => ?_
    rw [← mul_assoc, ← map_mul, E.dimS_mul, map_sum, Finset.sum_mul]
    refine Finset.sum_congr rfl fun j _ => ?_
    simp [map_mul]
  rw [h1, h2]

theorem normSq_sum_pos :
    0 < ∑ j, Complex.normSq (E.dimS j) := by
  have h : Complex.normSq (E.dimS R.unit) ≤ ∑ j, Complex.normSq (E.dimS j) :=
    Finset.single_le_sum (f := fun j => Complex.normSq (E.dimS j))
      (fun j _ => Complex.normSq_nonneg _) (Finset.mem_univ _)
  rw [E.dimS_unit, Complex.normSq_one] at h
  linarith

theorem dimS_real (i : ι) : (starRingEnd ℂ) (E.dimS i) = E.dimS i := by
  have h := E.dimS_mul_normSq i
  rw [E.dimS_dual] at h
  have hne : ∑ j, (starRingEnd ℂ) (E.dimS j) * E.dimS j ≠ 0 := by
    have : ∑ j, (starRingEnd ℂ) (E.dimS j) * E.dimS j =
        ((∑ j, Complex.normSq (E.dimS j) : ℝ) : ℂ) := by
      push_cast
      refine Finset.sum_congr rfl fun j _ => ?_
      rw [mul_comm, Complex.mul_conj]
    rw [this]
    exact_mod_cast (E.normSq_sum_pos).ne'
  exact (mul_right_cancel₀ hne h).symm

theorem globalDim_eq_normSq :
    (∑ i, E.dimS i ^ 2) = ((∑ j, Complex.normSq (E.dimS j) : ℝ) : ℂ) := by
  push_cast
  refine Finset.sum_congr rfl fun j _ => ?_
  rw [← Complex.mul_conj, E.dimS_real, sq]

theorem globalDim_ne_zero' : (∑ i, E.dimS i ^ 2) ≠ 0 := by
  rw [E.globalDim_eq_normSq]
  exact_mod_cast (E.normSq_sum_pos).ne'

end SphericalRealization

end AutoTQFT
