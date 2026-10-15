import Mathlib

/-!
# Arithmetic of the reductions of the non-pointed route

Formalization targets 11 and 12 of `NONPOINTED_ROUTE.tex` (arithmetic parts).

* `budget_defect_eq`, `budget_defect_pos` (target 12): for a rank-one extension with integral
  part of global dimension `N`, `s` simple objects, maximal multiplicity `M = κ` and
  `x = FPdim X` (`x² = N + κ x`), the budget defect
  `𝓑 = M² + M - (FPdim - rank + 2)` equals `κ - 2N + s - 1 - κN/x`, and it is
  `> κ - 3N + s - 1 ≥ 0` as soon as `κ ≥ 3N`.
* `budget_defect_morita` : a pointed Morita reduction with the same `N, κ, x` changes the defect
  by `s' - s` (`= N - s` when the dual integral part is pointed).
* `budget_defect_deequivariant` : the transformation formula of the defect under a rank-one
  central quotient `N' = N/e²`, `κ' = κ/e`, `x' = x/e`.
* `deequivariant_parameters` (target 11, arithmetic core): if a complementary simple of the
  quotient has irrational FP dimension `δ = x / m` (`m = r e`) and `δ² = a + b δ` with integers
  `a, b`, then `N = a m²` and `κ = b m`; in particular `m² ∣ N`
  (`deequivariant_sq_dvd`), and for squarefree `N` necessarily `m = 1`
  (`deequivariant_trivial_of_squarefree`).
-/

namespace AutoTQFT

namespace RankOneReductions

/-- **The budget defect of a rank-one extension.**  With `FPdim = N + x²`, `rank = s + 1`,
`M = κ` and `x² = N + κ x`, `x > 0`:
`M² + M - (FPdim - rank + 2) = κ - 2N + s - 1 - κ N / x`. -/
theorem budget_defect_eq {N κ s x : ℝ} (hx : 0 < x) (hquad : x ^ 2 = N + κ * x) :
    κ ^ 2 + κ - ((N + x ^ 2) - (s + 1) + 2) = κ - 2 * N + s - 1 - κ * N / x := by
  have hxN : x - κ = N / x := by
    field_simp
    nlinarith [hquad]
  have : κ * N / x = κ * (x - κ) := by rw [hxN]; ring
  rw [this, hquad]
  ring

/-- **Positivity of the defect in the violating range** (`κ ≥ 3N`, `N > 0`, `s ≥ 1`):
`𝓑 > κ - 3N + s - 1 ≥ s - 1 ≥ 0`. -/
theorem budget_defect_pos {N κ s x : ℝ} (hN : 0 < N) (hx : 0 < x) (hquad : x ^ 2 = N + κ * x)
    (hκ : 3 * N ≤ κ) (hs : 1 ≤ s) :
    κ - 3 * N + s - 1 < κ - 2 * N + s - 1 - κ * N / x ∧ 0 ≤ κ - 3 * N + s - 1 := by
  have hκpos : 0 < κ := by linarith
  have hxk : κ < x := by nlinarith
  have hlt : κ * N / x < N := by
    rw [div_lt_iff₀ hx]
    nlinarith
  constructor <;> linarith

/-- A pointed Morita reduction preserving `N`, `κ`, `x` changes the defect by `s' - s`. -/
theorem budget_defect_morita {N κ s s' x : ℝ} :
    (κ - 2 * N + s' - 1 - κ * N / x) - (κ - 2 * N + s - 1 - κ * N / x) = s' - s := by ring

/-- **The defect under a rank-one central quotient** `N' = N/e²`, `κ' = κ/e`, `x' = x/e`:
`𝓑' = 𝓑/e² + κ (1/e - 1/e²) + (s' - 1) - (s - 1)/e²`. -/
theorem budget_defect_deequivariant {N κ s s' x e : ℝ} (hx : x ≠ 0) (he : e ≠ 0) :
    (κ / e - 2 * (N / e ^ 2) + s' - 1 - (κ / e) * (N / e ^ 2) / (x / e)) =
      (κ - 2 * N + s - 1 - κ * N / x) / e ^ 2 + κ * (1 / e - 1 / e ^ 2) + (s' - 1) -
        (s - 1) / e ^ 2 := by
  field_simp
  ring

/-- **Parameters of a central quotient (arithmetic core of target 11).**  Let `x² = N + κ x`
and let `δ = x / m` (`m = r e > 0`) be irrational with `δ² = a + b δ` for natural numbers
`a, b` (integral part of `Y Y*` of dimension `a`, `b` the remaining multiplicities).  Then
`N = a m²` and `κ = b m`. -/
theorem deequivariant_parameters {N κ a b m : ℕ} {x δ : ℝ} (hm : 0 < m)
    (hquad : x ^ 2 = N + κ * x) (hδ : x = m * δ) (hirr : Irrational δ)
    (hY : δ ^ 2 = a + b * δ) : N = a * m ^ 2 ∧ κ = b * m := by
  have hm' : (m : ℝ) ≠ 0 := by exact_mod_cast hm.ne'
  -- `m² δ² = N + κ m δ`, compare with `m² (a + b δ)`
  have h1 : ((N : ℝ) - a * m ^ 2) + (κ - b * m) * m * δ = 0 := by
    rw [hδ] at hquad
    have : (m : ℝ) ^ 2 * δ ^ 2 = N + κ * (m * δ) := by rw [← hquad]; ring
    rw [hY] at this
    linarith
  by_cases hb : (κ : ℝ) - b * m = 0
  · have hN : (N : ℝ) = a * m ^ 2 := by rw [hb] at h1; linarith
    refine ⟨by exact_mod_cast hN, ?_⟩
    have : (κ : ℝ) = b * m := by linarith
    exact_mod_cast this
  · exfalso
    have hden : ((κ : ℝ) - b * m) * m ≠ 0 := mul_ne_zero hb hm'
    have hδq : δ = -(((N : ℤ) - a * m ^ 2 : ℤ) : ℝ) / (((κ : ℤ) - b * m) * m : ℤ) := by
      rw [eq_div_iff (by push_cast; exact hden)]
      push_cast
      linarith
    exact hirr ⟨-(((N : ℤ) - a * m ^ 2 : ℤ) : ℚ) / ((((κ : ℤ) - b * m) * m : ℤ) : ℚ), by
      rw [hδq]; push_cast; ring⟩

/-- `qr = (re)² ∣ N`. -/
theorem deequivariant_sq_dvd {N κ a b m : ℕ} {x δ : ℝ} (hm : 0 < m)
    (hquad : x ^ 2 = N + κ * x) (hδ : x = m * δ) (hirr : Irrational δ)
    (hY : δ ^ 2 = a + b * δ) : m ^ 2 ∣ N := by
  obtain ⟨hN, -⟩ := deequivariant_parameters hm hquad hδ hirr hY
  exact ⟨a, by rw [hN, mul_comm]⟩

/-- **Squarefree `N` forbids any nontrivial compatible central quotient**: `m = r e = 1`. -/
theorem deequivariant_trivial_of_squarefree {N κ a b m : ℕ} {x δ : ℝ} (hm : 0 < m)
    (hquad : x ^ 2 = N + κ * x) (hδ : x = m * δ) (hirr : Irrational δ)
    (hY : δ ^ 2 = a + b * δ) (hsq : Squarefree N) : m = 1 := by
  have hdvd := deequivariant_sq_dvd hm hquad hδ hirr hY
  have := hsq m (by rw [← sq]; exact hdvd)
  exact Nat.isUnit_iff.mp this

end RankOneReductions

end AutoTQFT
