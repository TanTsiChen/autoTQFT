import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.LinearAlgebra.Matrix.Determinant.Basic
import Mathlib.Data.Matrix.Basis
import Mathlib.Analysis.Complex.Basic
import Mathlib.Tactic.Module

/-!
# Automorphisms of `M₂(ℂ)` of order dividing four have non-scalar fixed points

`false_of_aut4` : there is no `ℂ`-algebra endomorphism `τ` of `M₂(ℂ)` with `τ⁴ = id` whose fixed
points are only the scalars.

Proof (elementary, without Skolem–Noether): `τ` preserves the trace (Cayley–Hamilton).  Every
eigenvector `x` with eigenvalue `λ ≠ 1` pairs (trace form) with an eigenvector `y` of eigenvalue
`λ⁻¹`, and `x y` is a nonzero fixed scalar; hence `x² = c ≠ 0` and `λ = -1`.  Then `τ` acts by
`-1` on a nonzero eigenvector inside the anticommutant of such an `x`, which forces it to vanish.
-/

noncomputable section

namespace AutoTQFT

namespace M2Aut

open Matrix Complex

/-- `2 × 2` complex matrices. -/
abbrev M2 := Matrix (Fin 2) (Fin 2) ℂ

theorem cayley_hamilton2 (x : M2) : x * x = x.trace • x - x.det • (1 : M2) := by
  ext i j
  fin_cases i <;> fin_cases j <;>
    simp [Matrix.mul_apply, Fin.sum_univ_two, Matrix.trace_fin_two, Matrix.det_fin_two] <;> ring

theorem scalar_of_commute (x : M2) (h : ∀ y : M2, x * y = y * x) : ∃ s : ℂ, x = s • 1 := by
  have h01 := congrFun (congrFun (h (single 0 1 1)) 0) 1
  have h10 := congrFun (congrFun (h (single 1 0 1)) 1) 0
  have h01' := congrFun (congrFun (h (single 0 1 1)) 0) 0
  have h10' := congrFun (congrFun (h (single 1 0 1)) 1) 1
  simp [Matrix.mul_apply, Matrix.single_apply] at h01 h10 h01' h10'
  refine ⟨x 0 0, ?_⟩
  ext i j
  fin_cases i <;> fin_cases j <;> simp <;> grind

theorem exists_trace_ne (x : M2) (hx : x ≠ 0) : ∃ y : M2, (x * y).trace ≠ 0 := by
  by_contra hcon
  push Not at hcon
  apply hx
  ext i j
  have := hcon (single j i 1)
  fin_cases i <;> fin_cases j <;>
    simpa [Matrix.trace_fin_two, Matrix.mul_apply, Fin.sum_univ_two, Matrix.single_apply]
      using this

theorem trace_smul_one (s : ℂ) : (s • (1 : M2)).trace = 2 * s := by
  simp; ring

section

variable (τ : M2 →ₐ[ℂ] M2) (h4 : ∀ x, τ (τ (τ (τ x))) = x)
  (hfix : ∀ x, τ x = x → ∃ s : ℂ, x = s • 1)

include h4

theorem τ_injective : Function.Injective τ := by
  intro a b hab
  rw [← h4 a, ← h4 b, hab]

omit h4 in
theorem τ_smul_one (s : ℂ) : τ (s • 1) = s • 1 := by rw [map_smul, map_one]

theorem trace_τ (x : M2) : (τ x).trace = x.trace := by
  by_contra hne
  have h1 := cayley_hamilton2 x
  have h2 := cayley_hamilton2 (τ x)
  have h3 : τ x * τ x = x.trace • τ x - x.det • 1 := by
    rw [← map_mul, h1, map_sub, map_smul, map_smul, map_one]
  have h5 : (x.trace - (τ x).trace) • τ x = (x.det - (τ x).det) • (1 : M2) := by
    have := h3.symm.trans h2
    linear_combination (norm := module) this
  have hd : x.trace - (τ x).trace ≠ 0 := sub_ne_zero.2 (Ne.symm hne)
  have h6 : τ x = ((x.trace - (τ x).trace)⁻¹ * (x.det - (τ x).det)) • (1 : M2) := by
    rw [mul_smul, ← h5, smul_smul, inv_mul_cancel₀ hd, one_smul]
  obtain ⟨c, hc⟩ : ∃ c : ℂ, τ x = c • 1 := ⟨_, h6⟩
  have hxc : x = c • 1 := τ_injective τ h4 (by rw [hc, τ_smul_one])
  apply hne
  rw [hc, hxc]

/-- The spectral projector to the eigenvalue `μ` (for `μ⁴ = 1`), up to the factor `4`. -/
def P (μ : ℂ) (w : M2) : M2 := w + μ ^ 3 • τ w + μ ^ 2 • τ (τ w) + μ • τ (τ (τ w))

omit h4 in
theorem P_eq (μ : ℂ) (w : M2) :
    P τ μ w = w + μ ^ 3 • τ w + μ ^ 2 • τ (τ w) + μ • τ (τ (τ w)) := rfl

theorem τ_P (μ : ℂ) (hμ : μ ^ 4 = 1) (w : M2) : τ (P τ μ w) = μ • P τ μ w := by
  simp only [P, map_add, map_smul, h4, smul_add, smul_smul]
  have e1 : μ * μ ^ 3 = 1 := by rw [← pow_succ']; exact hμ
  have e2 : μ * μ ^ 2 = μ ^ 3 := by ring
  have e3 : μ * μ = μ ^ 2 := by ring
  rw [e1, e2, e3, one_smul]
  abel

omit h4 in
theorem sum_P (w : M2) :
    P τ 1 w + P τ I w + P τ (-1) w + P τ (-I) w = (4 : ℂ) • w := by
  simp only [P, one_pow, one_smul]
  have i2 : I ^ 2 = -1 := I_sq
  have i3 : I ^ 3 = -I := by rw [pow_succ, i2]; ring
  have n2 : (-I) ^ 2 = -1 := by rw [neg_sq, i2]
  have n3 : (-I) ^ 3 = I := by rw [pow_succ, n2]; ring
  have m2 : (-1 : ℂ) ^ 2 = 1 := by norm_num
  have m3 : (-1 : ℂ) ^ 3 = -1 := by norm_num
  rw [i2, i3, n2, n3, m2, m3]
  module

omit h4 in
theorem τ_iter_smul (x : M2) (lam : ℂ) (hx : τ x = lam • x) :
    τ (τ x) = lam ^ 2 • x ∧ τ (τ (τ x)) = lam ^ 3 • x := by
  have h2 : τ (τ x) = lam ^ 2 • x := by rw [hx, map_smul, hx, smul_smul, sq]
  refine ⟨h2, ?_⟩
  rw [h2, map_smul, hx, smul_smul]
  congr 1

theorem pow_four_of_eigen (x : M2) (hx0 : x ≠ 0) (lam : ℂ) (hx : τ x = lam • x) :
    lam ^ 4 = 1 := by
  have h := h4 x
  obtain ⟨_, h3⟩ := τ_iter_smul τ x lam hx
  rw [h3, map_smul, hx, smul_smul, ← pow_succ] at h
  by_contra hne
  apply hx0
  have : (lam ^ 4 - 1) • x = 0 := by rw [sub_smul, h, one_smul, sub_self]
  exact (smul_eq_zero.1 this).resolve_left (sub_ne_zero.2 hne)

include hfix

/-- **Eigenvectors for `λ ≠ 1`**: `λ = -1`, `tr x = 0` and `x² = c` with `c ≠ 0`. -/
theorem eigen_props (x : M2) (hx0 : x ≠ 0) (lam : ℂ) (hlam : lam ≠ 1) (hx : τ x = lam • x) :
    lam = -1 ∧ x.trace = 0 ∧ ∃ c : ℂ, c ≠ 0 ∧ x * x = c • 1 := by
  have h4l := pow_four_of_eigen τ h4 x hx0 lam hx
  have htr : x.trace = 0 := by
    have := trace_τ τ h4 x
    rw [hx, Matrix.trace_smul, smul_eq_mul] at this
    have : (lam - 1) * x.trace = 0 := by rw [sub_mul, this, one_mul, sub_self]
    exact (mul_eq_zero.1 this).resolve_left (sub_ne_zero.2 hlam)
  -- a partner `y` with eigenvalue `λ³` and `tr (x y) ≠ 0`
  obtain ⟨y0, hy0⟩ := exists_trace_ne x hx0
  have hl3 : (lam ^ 3) ^ 4 = 1 := by rw [← pow_mul, mul_comm, pow_mul, h4l, one_pow]
  set y := P τ (lam ^ 3) y0 with hy
  have hτy : τ y = lam ^ 3 • y := τ_P τ h4 _ hl3 y0
  obtain ⟨h2x, h3x⟩ := τ_iter_smul τ x lam hx
  have l4 : lam ^ 4 = 1 := h4l
  have htr1 : (x * τ y0).trace = lam ^ 3 * (x * y0).trace := by
    have : τ (x * y0) = lam • (x * τ y0) := by rw [map_mul, hx, smul_mul_assoc]
    have h' := trace_τ τ h4 (x * y0)
    rw [this, Matrix.trace_smul, smul_eq_mul] at h'
    calc (x * τ y0).trace = lam ^ 4 * (x * τ y0).trace := by rw [l4, one_mul]
      _ = lam ^ 3 * (lam * (x * τ y0).trace) := by ring
      _ = _ := by rw [h']
  have htr2 : (x * τ (τ y0)).trace = lam ^ 2 * (x * y0).trace := by
    have : τ (τ (x * y0)) = lam ^ 2 • (x * τ (τ y0)) := by
      rw [map_mul, map_mul, h2x, smul_mul_assoc]
    have h' : (τ (τ (x * y0))).trace = (x * y0).trace := by
      rw [trace_τ τ h4, trace_τ τ h4]
    rw [this, Matrix.trace_smul, smul_eq_mul] at h'
    calc (x * τ (τ y0)).trace = lam ^ 4 * (x * τ (τ y0)).trace := by rw [l4, one_mul]
      _ = lam ^ 2 * (lam ^ 2 * (x * τ (τ y0)).trace) := by ring
      _ = _ := by rw [h']
  have htr3 : (x * τ (τ (τ y0))).trace = lam * (x * y0).trace := by
    have : τ (τ (τ (x * y0))) = lam ^ 3 • (x * τ (τ (τ y0))) := by
      rw [map_mul, map_mul, map_mul, h3x, smul_mul_assoc]
    have h' : (τ (τ (τ (x * y0)))).trace = (x * y0).trace := by
      rw [trace_τ τ h4, trace_τ τ h4, trace_τ τ h4]
    rw [this, Matrix.trace_smul, smul_eq_mul] at h'
    calc (x * τ (τ (τ y0))).trace = lam ^ 4 * (x * τ (τ (τ y0))).trace := by rw [l4, one_mul]
      _ = lam * (lam ^ 3 * (x * τ (τ (τ y0))).trace) := by ring
      _ = _ := by rw [h']
  have htrxy : (x * y).trace = 4 * (x * y0).trace := by
    rw [hy, P_eq, mul_add, mul_add, mul_add, Matrix.trace_add, Matrix.trace_add,
      Matrix.trace_add, mul_smul_comm, mul_smul_comm, mul_smul_comm, Matrix.trace_smul,
      Matrix.trace_smul, Matrix.trace_smul, htr1, htr2, htr3, smul_eq_mul, smul_eq_mul,
      smul_eq_mul]
    linear_combination (x * y0).trace * (lam ^ 8 + 2 * lam ^ 4 + 3) * l4
  -- `x y` is a fixed nonzero scalar
  have hfxy : τ (x * y) = x * y := by
    rw [map_mul, hx, hτy, smul_mul_smul_comm, ← pow_succ', l4, one_smul]
  obtain ⟨s, hs⟩ := hfix _ hfxy
  have hs0 : s ≠ 0 := by
    intro h0
    apply hy0
    have := htrxy
    rw [hs, h0, zero_smul, Matrix.trace_zero] at this
    have h4' : (4 : ℂ) ≠ 0 := by norm_num
    exact ((mul_eq_zero.1 this.symm).resolve_left h4')
  have hcx : x * x = (-x.det) • (1 : M2) := by
    rw [cayley_hamilton2, htr, zero_smul, zero_sub, neg_smul]
  have hc0 : -x.det ≠ 0 := by
    intro h0
    apply hx0
    have : x * (x * y) = 0 := by rw [← mul_assoc, hcx, h0, zero_smul, zero_mul]
    rw [hs, mul_smul_comm, mul_one] at this
    exact (smul_eq_zero.1 this).resolve_left hs0
  refine ⟨?_, htr, -x.det, hc0, hcx⟩
  have hfxx : τ (x * x) = lam ^ 2 • (x * x) := by
    rw [map_mul, hx, smul_mul_smul_comm, sq]
  rw [hcx, τ_smul_one, smul_smul] at hfxx
  have h00 := congrFun (congrFun hfxx 0) 0
  simp only [Matrix.smul_apply, Matrix.one_apply_eq, smul_eq_mul, mul_one] at h00
  have hl2 : lam ^ 2 = 1 := by
    have : (lam ^ 2 - 1) * (-x.det) = 0 := by rw [sub_mul, ← h00, one_mul, sub_self]
    exact sub_eq_zero.1 ((mul_eq_zero.1 this).resolve_right hc0)
  have : (lam - 1) * (lam + 1) = 0 := by linear_combination hl2
  rcases mul_eq_zero.1 this with h | h
  · exact absurd (sub_eq_zero.1 h) hlam
  · exact eq_neg_of_add_eq_zero_left h

/-- A non-scalar vector has a nonzero spectral component for some eigenvalue `μ ≠ 1`. -/
theorem exists_eigen (w : M2) (hw : ¬ ∃ s : ℂ, w = s • 1) :
    ∃ μ : ℂ, μ ≠ 1 ∧ μ ^ 4 = 1 ∧ P τ μ w ≠ 0 := by
  by_contra hcon
  push Not at hcon
  have hI : P τ I w = 0 := hcon I (by
    intro h; have := congrArg Complex.im h; simp at this) (by
    rw [show (4 : ℕ) = 2 * 2 by rfl, pow_mul, I_sq]; norm_num)
  have hm : P τ (-1) w = 0 := hcon (-1) (by norm_num) (by norm_num)
  have hmI : P τ (-I) w = 0 := hcon (-I) (by
    intro h; have := congrArg Complex.im h; simp at this) (by
    rw [show (4 : ℕ) = 2 * 2 by rfl, pow_mul, neg_sq, I_sq]; norm_num)
  have hsum := sum_P τ w
  rw [hI, hm, hmI, add_zero, add_zero, add_zero] at hsum
  have hfix1 : τ (P τ 1 w) = P τ 1 w := by rw [τ_P τ h4 1 (one_pow _), one_smul]
  obtain ⟨s, hs⟩ := hfix _ hfix1
  apply hw
  refine ⟨s / 4, ?_⟩
  have : (4 : ℂ) • w = s • 1 := by rw [← hsum, hs]
  calc w = (4 : ℂ)⁻¹ • ((4 : ℂ) • w) := by rw [smul_smul, inv_mul_cancel₀ (by norm_num), one_smul]
    _ = (s / 4) • 1 := by rw [this, smul_smul, div_eq_inv_mul]

/-- **No automorphism of `M₂(ℂ)` with `τ⁴ = id` has only scalar fixed points.** -/
theorem false_of_aut4 : False := by
  have hns : ¬ ∃ s : ℂ, (single 0 1 1 : M2) = s • 1 := by
    rintro ⟨s, hs⟩
    have := congrFun (congrFun hs 0) 1
    simp at this
  obtain ⟨μ, hμ1, hμ4, hx0⟩ := exists_eigen τ h4 hfix _ hns
  set x := P τ μ (single 0 1 1)
  have hτx0 : τ x = μ • x := τ_P τ h4 μ hμ4 _
  clear_value x
  obtain ⟨hμ, htr, c, hc0, hcx⟩ := eigen_props τ h4 hfix x hx0 μ hμ1 hτx0
  have hτx : τ x = -x := by rw [hτx0, hμ, neg_one_smul]
  -- an element anticommuting with `x`
  have hnc : ∃ y0 : M2, x * y0 ≠ y0 * x := by
    by_contra hcon
    push Not at hcon
    obtain ⟨s, hs⟩ := scalar_of_commute x hcon
    apply hx0
    rw [hs, trace_smul_one] at htr
    rw [hs, (mul_eq_zero.1 htr).resolve_left two_ne_zero, zero_smul]
  obtain ⟨y0, hy0⟩ := hnc
  set w := c • y0 - x * y0 * x with hw
  have hAC : ∀ y : M2, x * y = -(y * x) → x * τ y = -(τ y * x) := by
    intro y hy
    have := congrArg τ hy
    rw [map_mul, map_neg, map_mul, hτx, neg_mul, mul_neg, neg_neg] at this
    exact neg_eq_iff_eq_neg.1 this
  have k1 : x * (x * y0 * x) = c • (y0 * x) := by
    rw [← mul_assoc, ← mul_assoc, hcx, smul_mul_assoc, smul_mul_assoc, one_mul]
  have k2 : x * y0 * x * x = c • (x * y0) := by
    rw [mul_assoc (x * y0) x x, hcx, mul_smul_comm, mul_one]
  have e1 : x * w = c • (x * y0) - c • (y0 * x) := by rw [hw, mul_sub, mul_smul_comm, k1]
  have e2 : w * x = c • (y0 * x) - c • (x * y0) := by rw [hw, sub_mul, smul_mul_assoc, k2]
  have hACw : x * w = -(w * x) := by rw [e1, e2, neg_sub]
  have hw0 : ¬ ∃ s : ℂ, w = s • 1 := by
    rintro ⟨s, hs⟩
    apply hy0
    have h1 : x * w = s • x := by rw [hs, mul_smul_comm, mul_one]
    have h2 : w * x = s • x := by rw [hs, smul_mul_assoc, one_mul]
    rw [h1, h2] at hACw
    have hs0 : s = 0 := by
      have : (2 * s) • x = 0 := by rw [two_mul, add_smul]; nth_rw 1 [hACw]; abel
      rcases smul_eq_zero.1 this with h | h
      · exact (mul_eq_zero.1 h).resolve_left two_ne_zero
      · exact absurd h hx0
    rw [hs0, zero_smul] at hs
    have hw' : c • y0 = x * y0 * x := sub_eq_zero.1 (hw ▸ hs)
    have h3 : c • (x * y0) = c • (y0 * x) := by
      calc c • (x * y0) = x * (c • y0) := by rw [mul_smul_comm]
        _ = (x * x) * y0 * x := by rw [hw']; simp only [mul_assoc]
        _ = c • (y0 * x) := by rw [hcx, smul_mul_assoc, smul_mul_assoc, one_mul]
    exact smul_right_injective _ hc0 h3
  obtain ⟨μ', hμ'1, hμ'4, hv0⟩ := exists_eigen τ h4 hfix w hw0
  have hτv0 : τ (P τ μ' w) = μ' • P τ μ' w := τ_P τ h4 μ' hμ'4 w
  have a1 := hAC w hACw
  have a2 := hAC _ a1
  have a3 := hAC _ a2
  have hACv : x * P τ μ' w = -(P τ μ' w * x) := by
    simp only [P_eq, mul_add, add_mul, mul_smul_comm, smul_mul_assoc, hACw, a1, a2, a3,
      neg_add, smul_neg]
  set v := P τ μ' w
  clear_value v
  obtain ⟨hμ', -⟩ := eigen_props τ h4 hfix v hv0 μ' hμ'1 hτv0
  have hτv : τ v = -v := by rw [hτv0, hμ', neg_one_smul]
  have hfxv : τ (x * v) = x * v := by rw [map_mul, hτx, hτv, neg_mul_neg]
  obtain ⟨s, hs⟩ := hfix _ hfxv
  have h1 : c • v = s • x := by
    calc c • v = (x * x) * v := by rw [hcx, smul_mul_assoc, one_mul]
      _ = x * (x * v) := mul_assoc _ _ _
      _ = s • x := by rw [hs, mul_smul_comm, mul_one]
  have h2 : c • (v * x) = (s * c) • (1 : M2) := by
    rw [← smul_mul_assoc, h1, smul_mul_assoc, hcx, smul_smul]
  have h3 : c • (v * x) = -((c * s) • (1 : M2)) := by
    have : v * x = -(x * v) := by rw [hACv, neg_neg]
    rw [this, hs, smul_neg, smul_smul]
  have hs0 : s = 0 := by
    have h00 := congrFun (congrFun (h2.symm.trans h3) 0) 0
    simp only [Matrix.smul_apply, Matrix.one_apply_eq, smul_eq_mul, mul_one,
      Matrix.neg_apply] at h00
    have : (2 * c) * s = 0 := by linear_combination h00
    exact (mul_eq_zero.1 this).resolve_left (mul_ne_zero two_ne_zero hc0)
  apply hv0
  rw [hs0, zero_smul] at h1
  exact (smul_eq_zero.1 h1).resolve_left hc0

end

end M2Aut

end AutoTQFT
