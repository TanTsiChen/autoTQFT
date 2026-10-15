import IntegratedBranch

/-!
# Calibration: `Z/3 + 6` (`N = 3`, `k = 2`, `3 t² + 6 t - 1 = 0`)

See `IntegratedBranch.lean` for the system `NormSystem` and the summary of results.
-/

namespace AutoTQFT.IntegratedBranch

/-- Table `P` of the witness for the branch `e = [0, 0]`, `bar = [0, 1]`. -/
def z3_surv_p_00_P : Fin 2 → Fin 2 → Fin 2 → Fin 2 → ℤ := tbl
  [-16, 15, 15, -8, 15, -8, -8, 7, 15, -8, -8, 7, -8, 7, 7, 0]
/-- Table `Q` of the witness for the branch `e = [0, 0]`, `bar = [0, 1]`. -/
def z3_surv_p_00_Q : Fin 2 → Fin 2 → Fin 2 → Fin 2 → ℤ := tbl
  [112, -90, -90, 62, -90, 62, 62, -34, -90, 62, 62, -34, 62, -34, -34, 0]
theorem z3_surv_p_00_cert : IntCert (n := 3) ![0, 0] ![0, 1] 6 z3_surv_p_00_P z3_surv_p_00_Q := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> decide
/-- The branch `e = [0, 0]`, involution `[0, 1]` (`ε = +1`) survives the integrated
identities: an explicit solution, affine in `t`, over any field of characteristic zero. -/
theorem z3_surv_p_00_solution {R : Type*} [Field R] [CharZero R] (t : R) :
    ∃ v, NormSystem (n := 3) ![0, 0] ![0, 1] t v :=
  ⟨_, z3_surv_p_00_cert.normSystem (by norm_num) t⟩
theorem z3_surv_p_00_endpoints : ∀ r s t u, 0 ≤ (6 + 1) * z3_surv_p_00_P r s t u + z3_surv_p_00_Q r s t u ∧
    0 ≤ 6 * z3_surv_p_00_P r s t u + z3_surv_p_00_Q r s t u := by decide
/-- The branch `e = [0, 0]`, involution `[0, 1]` (`ε = +1`) survives the integrated
identities with positivity (C* setting) at `t = 1/d`. -/
theorem z3_surv_p_00_solution_nonneg {t : ℝ} (ht : 3 * t ^ 2 + 6 * t - 1 = 0) (htpos : 0 < t) :
    ∃ v : Fin 2 → Fin 2 → Fin 2 → Fin 2 → ℝ, (∀ r s t' u, 0 ≤ v r s t' u) ∧
      NormSystem (n := 3) ![0, 0] ![0, 1] t v := by
  obtain ⟨h1, h2⟩ := t_bracket_z3 ht htpos
  exact ⟨_, IntCert.nonneg (by norm_num) 6 z3_surv_p_00_endpoints h1 h2,
    z3_surv_p_00_cert.normSystem (by norm_num) t⟩

/-- The branch `e = [1, 2]`, involution `[1, 0]` (`ε = +1`) is excluded by the
integrated identities alone, for any `t` with `3 * t ^ 2 + 6 * t - 1 = 0` (no positivity needed). -/
theorem z3_lin_excluded_p_12 {t : ℂ} (ht : 3 * t ^ 2 + 6 * t - 1 = 0)
    (v : Fin 2 → Fin 2 → Fin 2 → Fin 2 → ℂ) :
    ¬ NormSystem (n := 3) ![1, 2] ![1, 0] t v := by
  intro H
  have e0 := H.p4 0 0
  norm_num [Fin.sum_univ_four] at e0
  have e1 := H.p4 0 1
  norm_num [Fin.sum_univ_four] at e1
  have z1 : v 0 0 0 1 = 0 := H.sel 0 0 0 1 (by decide)
  have z2 : v 0 0 1 0 = 0 := H.sel 0 0 1 0 (by decide)
  have z3 : v 0 0 1 1 = 0 := H.sel 0 0 1 1 (by decide)
  have z4 : v 1 0 0 0 = 0 := H.sel 1 0 0 0 (by decide)
  have h5 : v 1 0 0 1 = v 0 0 0 0 := (H.p7 0 1 1 0).symm.trans ((H.p1 0 0 0 0).symm)
  have h6 : v 1 0 1 0 = v 0 0 0 0 := (H.p8 0 0 0 0).symm
  have z7 : v 1 0 1 1 = 0 := H.sel 1 0 1 1 (by decide)
  have key : t = (-1) := by
    linear_combination (1) * e0 + (-2) * e1 + (2) * z1 + (-1) * z2 + (2) * z3 + (-1) * z4 + (2) * h5 + (-1) * h6 + (2) * z7
  rw [key] at ht
  norm_num at ht

/-- Table `P` of the witness for the branch `e = [0, 0]`, `bar = [1, 0]`. -/
def z3_surv_m_00_P : Fin 2 → Fin 2 → Fin 2 → Fin 2 → ℤ := tbl
  [0, 1, 1, 0, 1, 0, 0, 1, 1, 0, 0, 1, 0, 1, 1, 0]
/-- Table `Q` of the witness for the branch `e = [0, 0]`, `bar = [1, 0]`. -/
def z3_surv_m_00_Q : Fin 2 → Fin 2 → Fin 2 → Fin 2 → ℤ := tbl
  [0, -1, -1, 2, -1, 0, 0, -1, -1, 0, 0, -1, 2, -1, -1, 0]
theorem z3_surv_m_00_cert : IntCert (n := 3) ![0, 0] ![1, 0] 2 z3_surv_m_00_P z3_surv_m_00_Q := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> decide
/-- The branch `e = [0, 0]`, involution `[1, 0]` (`ε = -1`) survives the integrated
identities: an explicit solution, affine in `t`, over any field of characteristic zero. -/
theorem z3_surv_m_00_solution {R : Type*} [Field R] [CharZero R] (t : R) :
    ∃ v, NormSystem (n := 3) ![0, 0] ![1, 0] t v :=
  ⟨_, z3_surv_m_00_cert.normSystem (by norm_num) t⟩
theorem z3_surv_m_00_endpoints : ∀ r s t u, 0 ≤ (6 + 1) * z3_surv_m_00_P r s t u + z3_surv_m_00_Q r s t u ∧
    0 ≤ 6 * z3_surv_m_00_P r s t u + z3_surv_m_00_Q r s t u := by decide
/-- The branch `e = [0, 0]`, involution `[1, 0]` (`ε = -1`) survives the integrated
identities with positivity (C* setting) at `t = 1/d`. -/
theorem z3_surv_m_00_solution_nonneg {t : ℝ} (ht : 3 * t ^ 2 + 6 * t - 1 = 0) (htpos : 0 < t) :
    ∃ v : Fin 2 → Fin 2 → Fin 2 → Fin 2 → ℝ, (∀ r s t' u, 0 ≤ v r s t' u) ∧
      NormSystem (n := 3) ![0, 0] ![1, 0] t v := by
  obtain ⟨h1, h2⟩ := t_bracket_z3 ht htpos
  exact ⟨_, IntCert.nonneg (by norm_num) 6 z3_surv_m_00_endpoints h1 h2,
    z3_surv_m_00_cert.normSystem (by norm_num) t⟩

/-- The branch `e = [1, 2]`, involution `[1, 0]` (`ε = -1`) is excluded by the
integrated identities alone, for any `t` with `3 * t ^ 2 + 6 * t - 1 = 0` (no positivity needed). -/
theorem z3_lin_excluded_m_12 {t : ℂ} (ht : 3 * t ^ 2 + 6 * t - 1 = 0)
    (v : Fin 2 → Fin 2 → Fin 2 → Fin 2 → ℂ) :
    ¬ NormSystem (n := 3) ![1, 2] ![1, 0] t v := by
  intro H
  have e0 := H.p4 0 0
  norm_num [Fin.sum_univ_four] at e0
  have e1 := H.p4 0 1
  norm_num [Fin.sum_univ_four] at e1
  have z1 : v 0 0 0 1 = 0 := H.sel 0 0 0 1 (by decide)
  have z2 : v 0 0 1 0 = 0 := H.sel 0 0 1 0 (by decide)
  have z3 : v 0 0 1 1 = 0 := H.sel 0 0 1 1 (by decide)
  have z4 : v 1 0 0 0 = 0 := H.sel 1 0 0 0 (by decide)
  have h5 : v 1 0 0 1 = v 0 0 0 0 := (H.p7 0 1 1 0).symm.trans ((H.p1 0 0 0 0).symm)
  have h6 : v 1 0 1 0 = v 0 0 0 0 := (H.p8 0 0 0 0).symm
  have z7 : v 1 0 1 1 = 0 := H.sel 1 0 1 1 (by decide)
  have key : t = (-1) := by
    linear_combination (1) * e0 + (-2) * e1 + (2) * z1 + (-1) * z2 + (2) * z3 + (-1) * z4 + (2) * h5 + (-1) * h6 + (2) * z7
  rw [key] at ht
  norm_num at ht

end AutoTQFT.IntegratedBranch
