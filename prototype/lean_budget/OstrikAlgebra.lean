import Mathlib

/-!
# Algebraic lemmas for the induced-unit summand

* `QuadConj.aeval_conj`: an integer polynomial vanishing at an irrational root `d` of
  `x² = N + κ x` also vanishes at the conjugate root `κ - d`.
* `CharRow.exists_row`: a nonzero multiplicative function for structure constants whose
  rows form an invertible multiplicative matrix is one of the rows (Dedekind-type
  uniqueness of characters).
* `geomSumRoot`: the sum of the powers of a root of unity over a full period.
-/

noncomputable section

open Polynomial Finset

namespace AutoTQFT

namespace QuadConj

variable {N κ : ℕ} {d : ℂ}

/-- Integer linear independence of `1, d` for irrational `d`. -/
theorem int_lin (hirr : d ∉ Set.range (algebraMap ℚ ℂ)) (a b : ℤ)
    (h : (a : ℂ) + b * d = 0) : a = 0 ∧ b = 0 := by
  by_cases hb : b = 0
  · subst hb
    simp at h
    exact ⟨by exact_mod_cast h, rfl⟩
  · exfalso
    apply hirr
    refine ⟨-(a : ℚ) / b, ?_⟩
    have hb' : (b : ℂ) ≠ 0 := by exact_mod_cast hb
    simp only [eq_ratCast, Rat.cast_div, Rat.cast_neg, Rat.cast_intCast]
    field_simp
    linear_combination (-1 : ℂ) * h

/-- The quadratic `X² - κ X - N`. -/
def quad (N κ : ℕ) : ℤ[X] := X ^ 2 - C (κ : ℤ) * X - C (N : ℤ)

theorem quad_monic : (quad N κ).Monic := by unfold quad; monicity!

theorem quad_natDegree : (quad N κ).natDegree = 2 := by unfold quad; compute_degree!

theorem aeval_quad (x : ℂ) : aeval x (quad N κ) = x ^ 2 - κ * x - N := by
  simp [quad]

/-- **Conjugation**: an integer polynomial vanishing at an irrational root `d` of
`x² = N + κ x` vanishes at `κ - d`. -/
theorem aeval_conj (hd : d ^ 2 = N + κ * d) (hirr : d ∉ Set.range (algebraMap ℚ ℂ))
    (p : ℤ[X]) (hp : aeval d p = 0) : aeval ((κ : ℂ) - d) p = 0 := by
  have hq : aeval d (quad N κ) = 0 := by rw [aeval_quad]; linear_combination hd
  have hq' : aeval ((κ : ℂ) - d) (quad N κ) = 0 := by rw [aeval_quad]; linear_combination hd
  have hdecomp := modByMonic_add_div p (quad N κ)
  have hrdeg : (p %ₘ quad N κ).natDegree ≤ 1 := by
    have h1 := natDegree_modByMonic_lt p (quad_monic (N := N) (κ := κ))
      (by intro h1; have := congrArg natDegree h1; rw [quad_natDegree] at this; simp at this)
    rw [quad_natDegree] at h1
    omega
  set r := p %ₘ quad N κ with hr
  have hrform := eq_X_add_C_of_natDegree_le_one hrdeg
  have hr0 : aeval d r = 0 := by
    have := congrArg (aeval d) hdecomp
    rw [map_add, map_mul, hq, zero_mul, add_zero, hp] at this
    exact this
  rw [hrform] at hr0
  simp at hr0
  obtain ⟨h0, h1⟩ := int_lin hirr (r.coeff 0) (r.coeff 1) (by linear_combination hr0)
  have hrz : r = 0 := by rw [hrform, h0, h1]; simp
  rw [← hdecomp, hrz, map_add, map_mul, hq']
  simp

/-- Evaluation of a linear integer polynomial. -/
theorem aeval_lin (a b : ℤ) (x : ℂ) : aeval x (C a + C b * X) = (a : ℂ) + b * x := by
  simp

end QuadConj

namespace CharRow

variable {n : ℕ}

/-- **Rows of an invertible character matrix exhaust the characters.** -/
theorem exists_row (O : Matrix (Fin n) (Fin n) ℂ) (hO : O.det ≠ 0)
    (Nc : Fin n → Fin n → Fin n → ℂ)
    (hrow : ∀ k a b, O k a * O k b = ∑ m, Nc a b m * O k m)
    (ψ : Fin n → ℂ) (hψ : ∀ a b, ψ a * ψ b = ∑ m, Nc a b m * ψ m)
    (hne : ∃ a, ψ a ≠ 0) : ∃ k, ∀ a, ψ a = O k a := by
  classical
  have hU : IsUnit O.det := isUnit_iff_ne_zero.mpr hO
  set c : Fin n → ℂ := Matrix.vecMul ψ O⁻¹ with hc
  have hψc : ∀ a, ψ a = ∑ k, c k * O k a := by
    intro a
    have : Matrix.vecMul c O = ψ := by
      rw [hc, Matrix.vecMul_vecMul, Matrix.nonsing_inv_mul _ hU, Matrix.vecMul_one]
    rw [← this]
    rfl
  -- the matrix `c cᵀ - diag c`
  set M : Matrix (Fin n) (Fin n) ℂ :=
    Matrix.of fun k k' => c k * c k' - if k = k' then c k else 0 with hMdef
  have hkey : O.transpose * M * O = 0 := by
    ext a b
    simp only [Matrix.mul_apply, Matrix.transpose_apply, Matrix.zero_apply, hMdef,
      Matrix.of_apply]
    have h1 := hψ a b
    rw [hψc a, hψc b] at h1
    have h2 : ∑ m, Nc a b m * ψ m = ∑ k, c k * (O k a * O k b) := by
      simp only [hψc, Finset.mul_sum]
      rw [Finset.sum_comm]
      refine Finset.sum_congr rfl fun k _ => ?_
      rw [hrow k a b, Finset.mul_sum]
      refine Finset.sum_congr rfl fun m _ => ?_
      ring
    rw [h2] at h1
    have h3 : ∀ j, (∑ k, O k a * (c k * c j - if k = j then c k else 0)) * O j b =
        (∑ k, c k * O k a) * (c j * O j b) - c j * (O j a * O j b) := by
      intro j
      simp only [mul_sub, sub_mul, Finset.sum_sub_distrib, Finset.sum_mul, mul_ite, mul_zero,
        Finset.sum_ite_eq', Finset.mem_univ, ite_true]
      congr 1
      · refine Finset.sum_congr rfl fun k _ => ?_
        ring
      · ring
    simp only [h3, Finset.sum_sub_distrib, ← Finset.mul_sum]
    rw [h1, sub_self]
  have hM : M = 0 := by
    have hUt : IsUnit O.transpose.det := by rw [Matrix.det_transpose]; exact hU
    calc M = (O.transpose⁻¹ * O.transpose) * M * (O * O⁻¹) := by
          rw [Matrix.nonsing_inv_mul _ hUt, Matrix.mul_nonsing_inv _ hU, Matrix.one_mul,
            Matrix.mul_one]
      _ = O.transpose⁻¹ * (O.transpose * M * O) * O⁻¹ := by
          simp only [Matrix.mul_assoc]
      _ = 0 := by rw [hkey, Matrix.mul_zero, Matrix.zero_mul]
  have hMe : ∀ k k', c k * c k' = if k = k' then c k else 0 := by
    intro k k'
    have := congrFun (congrFun hM k) k'
    simp only [hMdef, Matrix.zero_apply, Matrix.of_apply] at this
    exact sub_eq_zero.mp this
  obtain ⟨a, ha⟩ := hne
  have : ∃ k, c k ≠ 0 := by
    by_contra hall
    push Not at hall
    apply ha
    rw [hψc a]
    simp [hall]
  obtain ⟨k, hk⟩ := this
  have hk1 : c k = 1 := by
    have := hMe k k
    rw [ite_eq_left_of_eq_true _ _ (eq_true rfl)] at this
    have h2 : c k * (c k - 1) = 0 := by linear_combination this
    rcases mul_eq_zero.mp h2 with h | h
    · exact absurd h hk
    · linear_combination h
  have hk0 : ∀ k', k' ≠ k → c k' = 0 := by
    intro k' hk'
    have := hMe k k'
    rw [ite_eq_right_of_eq_false _ _ (eq_false (Ne.symm hk')), hk1, one_mul] at this
    exact this
  refine ⟨k, fun b => ?_⟩
  rw [hψc b, Finset.sum_eq_single k]
  · rw [hk1, one_mul]
  · intro k' _ hk'
    rw [hk0 k' hk', zero_mul]
  · simp

end CharRow

/-- The sum of the powers of an `M`-th root of unity over a full period. -/
theorem geomSumRoot {θ : ℂ} {M : ℕ} (hθ : θ ^ M = 1) :
    ∑ j ∈ range M, θ ^ j = if θ = 1 then (M : ℂ) else 0 := by
  split_ifs with h
  · subst h; simp
  · have h1 : θ - 1 ≠ 0 := sub_ne_zero.mpr h
    have := geom_sum_mul θ M
    rw [hθ, sub_self] at this
    exact (mul_eq_zero.mp this).resolve_right h1

end AutoTQFT
