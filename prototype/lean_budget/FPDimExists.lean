import MultiplicityBudget
import PerronFrobenius

/-!
# Existence of the Frobenius–Perron dimension

Every fusion ring `R : FusionRingData ι` has an FP dimension (`FusionRingData.exists_fpDim`),
so the quantifier `∀ F : FPDim R` in `ConjectureFor` ranges over a nonempty type, and by
`FPDim.d_eq_of_unique` over exactly one function.

Proof (EGNO Prop. 3.3.6, via Perron–Frobenius). Let `A c e = ∑_b N_{cb}^e`, the transpose of the
sum of the right-multiplication matrices. It is entrywise positive (`fpMatrix_pos`). The weak
Perron–Frobenius theorem (`Matrix.exists_nonneg_mulVec_eq_spectralRadius_smul`, ported from
TNLean) gives a nonnegative eigenvector `v ≠ 0`, which is positive because `A` is. For each
`a`, `b ↦ ∑_c N_{ab}^c v_c` is again an eigenvector for the same eigenvalue (associativity), so
by uniqueness for positive matrices (`Matrix.exists_eq_smul_of_pos_of_mulVec_eq`) it is a
multiple of `v`; normalizing at the unit gives multiplicativity. Duality invariance follows
from the same uniqueness applied to `a ↦ d a*`.
-/

open Finset Matrix

namespace AutoTQFT
namespace FusionRingData

variable {ι : Type*} [Fintype ι] [DecidableEq ι] (R : FusionRingData ι)

/-- `A c e = ∑_b N_{cb}^e`. -/
def fpMatrix : Matrix ι ι ℝ := fun c e => ∑ b, (R.N c b e : ℝ)

/-- `x_c x_b ∋ x_e` for some `b`: `x_{c*} x_e ≠ 0`, by associativity, pairing and unit. -/
theorem exists_N_pos (c e : ι) : ∃ b, 1 ≤ R.N c b e := by
  by_contra h
  push Not at h
  have h0 : ∀ g, R.N (R.dual c) e g = 0 := fun g => by
    have := h g
    rw [R.frob_left] at this
    omega
  have hassoc := R.assoc (R.dual c) e (R.dual e) (R.dual c)
  have hl : ∑ g, R.N (R.dual c) e g * R.N g (R.dual e) (R.dual c) = 0 :=
    Finset.sum_eq_zero fun g _ => by rw [h0 g, zero_mul]
  have hr : 1 ≤ ∑ g, R.N e (R.dual e) g * R.N (R.dual c) g (R.dual c) := by
    have hterm : R.N e (R.dual e) R.unit * R.N (R.dual c) R.unit (R.dual c) = 1 := by
      rw [R.pairing, R.unit_right]; simp
    calc 1 = R.N e (R.dual e) R.unit * R.N (R.dual c) R.unit (R.dual c) := hterm.symm
      _ ≤ _ := Finset.single_le_sum (f := fun g => R.N e (R.dual e) g * R.N (R.dual c) g (R.dual c))
          (fun _ _ => Nat.zero_le _) (mem_univ _)
  omega

theorem fpMatrix_pos (c e : ι) : 0 < R.fpMatrix c e := by
  obtain ⟨b, hb⟩ := R.exists_N_pos c e
  have hb' : (1 : ℝ) ≤ R.N c b e := by exact_mod_cast hb
  have : (R.N c b e : ℝ) ≤ R.fpMatrix c e :=
    Finset.single_le_sum (f := fun b => (R.N c b e : ℝ)) (fun _ _ => Nat.cast_nonneg _) (mem_univ b)
  linarith

/-- A function that is multiplicative on the basis is an eigenvector of `fpMatrix` with
eigenvalue `∑_b φ_b`. -/
theorem fpMatrix_mulVec_of_mul {φ : ι → ℝ} (hφ : ∀ a b, φ a * φ b = ∑ c, (R.N a b c : ℝ) * φ c) :
    R.fpMatrix *ᵥ φ = (∑ b, φ b) • φ := by
  funext c
  simp only [mulVec, dotProduct, fpMatrix, Pi.smul_apply, smul_eq_mul, Finset.sum_mul]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun b _ => ?_
  rw [mul_comm (φ b) (φ c), hφ c b]

/-- The transpose of the matrix of left multiplication by `x_a`: `leftMat a b c = N_{ab}^c`, so
`leftMat a *ᵥ v = fun b => ∑ c, N_{ab}^c * v c` is the action on functions on the basis (such as
dimension functions), not the action on coefficient vectors. -/
def leftMat (a : ι) : Matrix ι ι ℝ := fun b c => (R.N a b c : ℝ)

/-- `fpMatrix` commutes with every `leftMat a` (associativity, summed over the middle index). -/
theorem fpMatrix_comm (a : ι) : R.fpMatrix * R.leftMat a = R.leftMat a * R.fpMatrix := by
  ext c' h
  simp only [Matrix.mul_apply, fpMatrix, leftMat, Finset.sum_mul, Finset.mul_sum]
  rw [Finset.sum_comm]
  conv_rhs => rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun b _ => ?_
  have := R.assoc a c' b h
  have h' : ∑ e, R.N c' b e * R.N a e h = ∑ g, R.N a c' g * R.N g b h := by
    rw [this]
  exact_mod_cast h'

/-- Left multiplication by `x_a` preserves the eigenspaces of `fpMatrix`. -/
theorem fpMatrix_mulVec_leftMul (a : ι) {v : ι → ℝ} {ρ : ℝ} (hv : R.fpMatrix *ᵥ v = ρ • v) :
    R.fpMatrix *ᵥ (R.leftMat a *ᵥ v) = ρ • (R.leftMat a *ᵥ v) := by
  rw [Matrix.mulVec_mulVec, R.fpMatrix_comm, ← Matrix.mulVec_mulVec, hv, Matrix.mulVec_smul]

/-- **Existence of the FP dimension** of a fusion ring. -/
theorem exists_fpDim : Nonempty (FPDim R) := by
  have : Nonempty ι := ⟨R.unit⟩
  have hApos := R.fpMatrix_pos
  obtain ⟨v, hv0, hvnn, hAv⟩ :=
    Matrix.exists_nonneg_mulVec_eq_spectralRadius_smul (M := R.fpMatrix) fun i j => (hApos i j).le
  set ρ := (spectralRadius ℂ (R.fpMatrix.map ((↑) : ℝ → ℂ))).toReal with hρ
  have hρ0 : 0 ≤ ρ := ENNReal.toReal_nonneg
  -- `v` is positive
  obtain ⟨j, hj⟩ : ∃ j, v j ≠ 0 := by
    by_contra h; push Not at h; exact hv0 (funext h)
  have hvj : 0 < v j := lt_of_le_of_ne (hvnn j) (Ne.symm hj)
  have hvpos : ∀ i, 0 < v i := fun i => by
    have hsum : 0 < ∑ k, R.fpMatrix i k * v k := by
      have hle : R.fpMatrix i j * v j ≤ ∑ k, R.fpMatrix i k * v k :=
        Finset.single_le_sum (f := fun k => R.fpMatrix i k * v k)
          (fun k _ => mul_nonneg (hApos i k).le (hvnn k)) (mem_univ j)
      nlinarith [hApos i j]
    have h := congrFun hAv i
    simp only [mulVec, dotProduct, Pi.smul_apply, smul_eq_mul] at h
    rw [h] at hsum
    rcases (hvnn i).lt_or_eq with hlt | heq
    · exact hlt
    · rw [← heq, mul_zero] at hsum; exact absurd hsum (lt_irrefl 0)
  -- left multiplication gives multiples of `v`
  have hmul : ∀ a, ∃ t : ℝ, R.leftMat a *ᵥ v = t • v := fun a =>
    Matrix.exists_eq_smul_of_pos_of_mulVec_eq hApos hvpos hAv (R.fpMatrix_mulVec_leftMul a hAv)
  choose t ht using hmul
  have hvu := hvpos R.unit
  -- normalize
  set χ : ι → ℝ := fun i => v i / v R.unit with hχ
  have hunit_row : ∀ a, ∑ c, (R.N a R.unit c : ℝ) * v c = v a := fun a => by
    simp [R.unit_right]
  have ht_eq : ∀ a, t a = χ a := fun a => by
    have := congrFun (ht a) R.unit
    simp only [mulVec, dotProduct, leftMat, Pi.smul_apply, smul_eq_mul] at this
    rw [hunit_row] at this
    simp only [hχ]
    field_simp
    try linarith
  have hχmul : ∀ a b, χ a * χ b = ∑ c, (R.N a b c : ℝ) * χ c := fun a b => by
    have := congrFun (ht a) b
    simp only [mulVec, dotProduct, leftMat, Pi.smul_apply, smul_eq_mul] at this
    simp only [hχ, ← Finset.sum_div, mul_div_assoc']
    rw [this, ht_eq a]
  have hχpos : ∀ a, 0 < χ a := fun a => div_pos (hvpos a) hvu
  have hχunit : χ R.unit = 1 := div_self hvu.ne'
  -- duality invariance
  set ψ : ι → ℝ := fun i => χ (R.dual i) with hψ
  have hψmul : ∀ a b, ψ a * ψ b = ∑ c, (R.N a b c : ℝ) * ψ c := fun a b => by
    simp only [hψ]
    rw [mul_comm, hχmul]
    have e : Function.Involutive R.dual := R.dual_dual
    rw [← Equiv.sum_comp e.toPerm]
    refine Finset.sum_congr rfl fun c _ => ?_
    simp only [Function.Involutive.coe_toPerm]
    rw [← R.dual_anti_mult]
  have hsumψ : ∑ b, ψ b = ∑ b, χ b := by
    simp only [hψ]
    exact Equiv.sum_comp (Function.Involutive.toPerm _ R.dual_dual) χ
  have hAχ := R.fpMatrix_mulVec_of_mul hχmul
  have hAψ := R.fpMatrix_mulVec_of_mul hψmul
  rw [hsumψ] at hAψ
  obtain ⟨s, hs⟩ := Matrix.exists_eq_smul_of_pos_of_mulVec_eq hApos hχpos hAχ hAψ
  have hs1 : s = 1 := by
    have := congrFun hs R.unit
    simp only [hψ, Pi.smul_apply, smul_eq_mul, R.dual_unit, hχunit, mul_one] at this
    exact this.symm
  exact ⟨{ d := χ, d_unit := hχunit, pos := hχpos, mul := hχmul,
           d_dual := fun a => by
             have := congrFun hs a
             simp only [hψ, Pi.smul_apply, smul_eq_mul, hs1, one_mul] at this
             exact this }⟩

/-- The FP dimension of a fusion ring (unique by `FPDim.d_eq_of_unique`). -/
noncomputable def fpDim : FPDim R := Classical.choice R.exists_fpDim

end FusionRingData
end AutoTQFT

#print axioms AutoTQFT.FusionRingData.exists_fpDim
