import IntegratedBranch

/-!
# `Z/6 + 24`: character branches excluded by the integrated identities alone

See `IntegratedBranch.lean` for the system `NormSystem` and the summary of results.
-/

namespace AutoTQFT.IntegratedBranch

/-- The branch `e = [0, 0, 1, 5]`, involution `[0, 1, 3, 2]` (`ε = +1`) is excluded by the
integrated identities alone, for any `t` with `6 * t ^ 2 + 24 * t - 1 = 0` (no positivity needed). -/
theorem lin_excluded_p_0015 {t : ℂ} (ht : 6 * t ^ 2 + 24 * t - 1 = 0)
    (v : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℂ) :
    ¬ NormSystem (n := 6) ![0, 0, 1, 5] ![0, 1, 3, 2] t v := by
  intro H
  have e0 := H.p4 0 3
  norm_num [Fin.sum_univ_four] at e0
  have e1 := H.p4 1 2
  norm_num [Fin.sum_univ_four] at e1
  have e2 := H.p4 2 2
  norm_num [Fin.sum_univ_four] at e2
  have e3 := H.p4 2 3
  norm_num [Fin.sum_univ_four] at e3
  have z0 : v 0 0 0 3 = 0 := H.sel 0 0 0 3 (by decide)
  have z1 : v 0 0 1 3 = 0 := H.sel 0 0 1 3 (by decide)
  have z3 : v 0 0 3 3 = 0 := H.sel 0 0 3 3 (by decide)
  have z4 : v 0 1 0 2 = 0 := H.sel 0 1 0 2 (by decide)
  have z5 : v 0 1 1 2 = 0 := H.sel 0 1 1 2 (by decide)
  have z6 : v 0 1 2 2 = 0 := H.sel 0 1 2 2 (by decide)
  have h8 : v 0 2 0 2 = v 0 0 2 3 := (H.p7 0 2 0 2).trans ((H.p1 0 0 2 3).symm)
  have z9 : v 0 2 0 3 = 0 := H.sel 0 2 0 3 (by decide)
  have h10 : v 0 2 1 2 = v 0 1 2 3 := (H.p7 0 2 1 2).trans ((H.p1 0 1 2 3).symm)
  have z11 : v 0 2 1 3 = 0 := H.sel 0 2 1 3 (by decide)
  have z12 : v 0 2 2 2 = 0 := H.sel 0 2 2 2 (by decide)
  have z13 : v 0 2 2 3 = 0 := H.sel 0 2 2 3 (by decide)
  have z14 : v 0 2 3 2 = 0 := H.sel 0 2 3 2 (by decide)
  have z15 : v 0 2 3 3 = 0 := H.sel 0 2 3 3 (by decide)
  have z16 : v 1 0 0 3 = 0 := H.sel 1 0 0 3 (by decide)
  have z17 : v 1 0 1 3 = 0 := H.sel 1 0 1 3 (by decide)
  have h18 : v 1 0 2 3 = v 0 1 3 2 := (H.p1 3 1 0 3).symm.trans ((H.p7 0 1 3 2).symm)
  have z19 : v 1 0 3 3 = 0 := H.sel 1 0 3 3 (by decide)
  have z20 : v 1 1 0 2 = 0 := H.sel 1 1 0 2 (by decide)
  have z21 : v 1 1 1 2 = 0 := H.sel 1 1 1 2 (by decide)
  have z22 : v 1 1 2 2 = 0 := H.sel 1 1 2 2 (by decide)
  have h23 : v 1 1 3 2 = v 1 1 2 3 := (H.p1 2 1 1 2).symm.trans ((H.p7 1 1 2 3).symm)
  have h24 : v 1 2 0 2 = v 0 1 3 2 := (H.p1 0 1 3 2).symm
  have z25 : v 1 2 0 3 = 0 := H.sel 1 2 0 3 (by decide)
  have h26 : v 1 2 1 2 = v 1 1 2 3 := (H.p7 1 2 1 2).trans ((H.p1 1 1 2 3).symm)
  have z27 : v 1 2 1 3 = 0 := H.sel 1 2 1 3 (by decide)
  have z28 : v 1 2 2 2 = 0 := H.sel 1 2 2 2 (by decide)
  have z29 : v 1 2 2 3 = 0 := H.sel 1 2 2 3 (by decide)
  have z30 : v 1 2 3 2 = 0 := H.sel 1 2 3 2 (by decide)
  have z31 : v 1 2 3 3 = 0 := H.sel 1 2 3 3 (by decide)
  have z32 : v 2 0 0 3 = 0 := H.sel 2 0 0 3 (by decide)
  have z33 : v 2 0 1 3 = 0 := H.sel 2 0 1 3 (by decide)
  have z34 : v 2 0 2 3 = 0 := H.sel 2 0 2 3 (by decide)
  have z35 : v 2 0 3 3 = 0 := H.sel 2 0 3 3 (by decide)
  have h36 : v 2 1 0 2 = v 0 1 2 3 := (H.p7 0 1 2 3).symm
  have h37 : v 2 1 1 2 = v 1 1 2 3 := (H.p7 1 1 2 3).symm
  have z38 : v 2 1 2 2 = 0 := H.sel 2 1 2 2 (by decide)
  have z39 : v 2 1 3 2 = 0 := H.sel 2 1 3 2 (by decide)
  have z40 : v 2 2 0 2 = 0 := H.sel 2 2 0 2 (by decide)
  have z41 : v 2 2 0 3 = 0 := H.sel 2 2 0 3 (by decide)
  have z42 : v 2 2 1 2 = 0 := H.sel 2 2 1 2 (by decide)
  have z43 : v 2 2 1 3 = 0 := H.sel 2 2 1 3 (by decide)
  have z45 : v 2 2 2 3 = 0 := H.sel 2 2 2 3 (by decide)
  have z46 : v 2 2 3 2 = 0 := H.sel 2 2 3 2 (by decide)
  have z47 : v 2 2 3 3 = 0 := H.sel 2 2 3 3 (by decide)
  have h48 : v 3 0 0 3 = v 0 0 2 3 := (H.p1 3 0 0 3)
  have h49 : v 3 0 1 3 = v 0 1 2 3 := (H.p1 3 0 1 3)
  have z50 : v 3 0 2 3 = 0 := H.sel 3 0 2 3 (by decide)
  have z51 : v 3 0 3 3 = 0 := H.sel 3 0 3 3 (by decide)
  have z52 : v 3 1 0 2 = 0 := H.sel 3 1 0 2 (by decide)
  have z53 : v 3 1 1 2 = 0 := H.sel 3 1 1 2 (by decide)
  have z54 : v 3 1 2 2 = 0 := H.sel 3 1 2 2 (by decide)
  have z55 : v 3 1 3 2 = 0 := H.sel 3 1 3 2 (by decide)
  have z56 : v 3 2 0 2 = 0 := H.sel 3 2 0 2 (by decide)
  have z57 : v 3 2 0 3 = 0 := H.sel 3 2 0 3 (by decide)
  have z58 : v 3 2 1 2 = 0 := H.sel 3 2 1 2 (by decide)
  have z59 : v 3 2 1 3 = 0 := H.sel 3 2 1 3 (by decide)
  have z60 : v 3 2 2 2 = 0 := H.sel 3 2 2 2 (by decide)
  have h61 : v 3 2 2 3 = v 2 2 2 2 := (H.p7 2 3 3 2).symm.trans ((H.p1 2 2 2 2).symm)
  have h62 : v 3 2 3 2 = v 2 2 2 2 := (H.p8 2 2 2 2).symm
  have z63 : v 3 2 3 3 = 0 := H.sel 3 2 3 3 (by decide)
  have key : t = (-2) := by
    linear_combination (-1/2) * e0 + (-1/2) * e1 + (1) * e2 + (-2) * e3 + (1/2) * z0 + (1/2) * z1 + (1/2) * z3 + (1/2) * z4 + (1/2) * z5 + (1/2) * z6 + (-1) * h8 + (2) * z9 + (-1) * h10 + (2) * z11 + (-1) * z12 + (2) * z13 + (-1) * z14 + (2) * z15 + (1/2) * z16 + (1/2) * z17 + (1/2) * h18 + (1/2) * z19 + (1/2) * z20 + (1/2) * z21 + (1/2) * z22 + (1/2) * h23 + (-1) * h24 + (2) * z25 + (-1) * h26 + (2) * z27 + (-1) * z28 + (2) * z29 + (-1) * z30 + (2) * z31 + (1/2) * z32 + (1/2) * z33 + (1/2) * z34 + (1/2) * z35 + (1/2) * h36 + (1/2) * h37 + (1/2) * z38 + (1/2) * z39 + (-1) * z40 + (2) * z41 + (-1) * z42 + (2) * z43 + (2) * z45 + (-1) * z46 + (2) * z47 + (1/2) * h48 + (1/2) * h49 + (1/2) * z50 + (1/2) * z51 + (1/2) * z52 + (1/2) * z53 + (1/2) * z54 + (1/2) * z55 + (-1) * z56 + (2) * z57 + (-1) * z58 + (2) * z59 + (-1) * z60 + (2) * h61 + (-1) * h62 + (2) * z63
  rw [key] at ht
  norm_num at ht

/-- The branch `e = [3, 3, 2, 4]`, involution `[0, 1, 3, 2]` (`ε = +1`) is excluded by the
integrated identities alone, for any `t` with `6 * t ^ 2 + 24 * t - 1 = 0` (no positivity needed). -/
theorem lin_excluded_p_3324 {t : ℂ} (ht : 6 * t ^ 2 + 24 * t - 1 = 0)
    (v : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℂ) :
    ¬ NormSystem (n := 6) ![3, 3, 2, 4] ![0, 1, 3, 2] t v := by
  intro H
  have e0 := H.p4 0 3
  norm_num [Fin.sum_univ_four] at e0
  have e1 := H.p4 1 2
  norm_num [Fin.sum_univ_four] at e1
  have e2 := H.p4 2 2
  norm_num [Fin.sum_univ_four] at e2
  have e3 := H.p4 2 3
  norm_num [Fin.sum_univ_four] at e3
  have z0 : v 0 0 0 3 = 0 := H.sel 0 0 0 3 (by decide)
  have z1 : v 0 0 1 3 = 0 := H.sel 0 0 1 3 (by decide)
  have z3 : v 0 0 3 3 = 0 := H.sel 0 0 3 3 (by decide)
  have z4 : v 0 1 0 2 = 0 := H.sel 0 1 0 2 (by decide)
  have z5 : v 0 1 1 2 = 0 := H.sel 0 1 1 2 (by decide)
  have z6 : v 0 1 2 2 = 0 := H.sel 0 1 2 2 (by decide)
  have h8 : v 0 2 0 2 = v 0 0 2 3 := (H.p7 0 2 0 2).trans ((H.p1 0 0 2 3).symm)
  have z9 : v 0 2 0 3 = 0 := H.sel 0 2 0 3 (by decide)
  have h10 : v 0 2 1 2 = v 0 1 2 3 := (H.p7 0 2 1 2).trans ((H.p1 0 1 2 3).symm)
  have z11 : v 0 2 1 3 = 0 := H.sel 0 2 1 3 (by decide)
  have z12 : v 0 2 2 2 = 0 := H.sel 0 2 2 2 (by decide)
  have z13 : v 0 2 2 3 = 0 := H.sel 0 2 2 3 (by decide)
  have z14 : v 0 2 3 2 = 0 := H.sel 0 2 3 2 (by decide)
  have z15 : v 0 2 3 3 = 0 := H.sel 0 2 3 3 (by decide)
  have z16 : v 1 0 0 3 = 0 := H.sel 1 0 0 3 (by decide)
  have z17 : v 1 0 1 3 = 0 := H.sel 1 0 1 3 (by decide)
  have h18 : v 1 0 2 3 = v 0 1 3 2 := (H.p1 3 1 0 3).symm.trans ((H.p7 0 1 3 2).symm)
  have z19 : v 1 0 3 3 = 0 := H.sel 1 0 3 3 (by decide)
  have z20 : v 1 1 0 2 = 0 := H.sel 1 1 0 2 (by decide)
  have z21 : v 1 1 1 2 = 0 := H.sel 1 1 1 2 (by decide)
  have z22 : v 1 1 2 2 = 0 := H.sel 1 1 2 2 (by decide)
  have h23 : v 1 1 3 2 = v 1 1 2 3 := (H.p1 2 1 1 2).symm.trans ((H.p7 1 1 2 3).symm)
  have h24 : v 1 2 0 2 = v 0 1 3 2 := (H.p1 0 1 3 2).symm
  have z25 : v 1 2 0 3 = 0 := H.sel 1 2 0 3 (by decide)
  have h26 : v 1 2 1 2 = v 1 1 2 3 := (H.p7 1 2 1 2).trans ((H.p1 1 1 2 3).symm)
  have z27 : v 1 2 1 3 = 0 := H.sel 1 2 1 3 (by decide)
  have z28 : v 1 2 2 2 = 0 := H.sel 1 2 2 2 (by decide)
  have z29 : v 1 2 2 3 = 0 := H.sel 1 2 2 3 (by decide)
  have z30 : v 1 2 3 2 = 0 := H.sel 1 2 3 2 (by decide)
  have z31 : v 1 2 3 3 = 0 := H.sel 1 2 3 3 (by decide)
  have z32 : v 2 0 0 3 = 0 := H.sel 2 0 0 3 (by decide)
  have z33 : v 2 0 1 3 = 0 := H.sel 2 0 1 3 (by decide)
  have z34 : v 2 0 2 3 = 0 := H.sel 2 0 2 3 (by decide)
  have z35 : v 2 0 3 3 = 0 := H.sel 2 0 3 3 (by decide)
  have h36 : v 2 1 0 2 = v 0 1 2 3 := (H.p7 0 1 2 3).symm
  have h37 : v 2 1 1 2 = v 1 1 2 3 := (H.p7 1 1 2 3).symm
  have z38 : v 2 1 2 2 = 0 := H.sel 2 1 2 2 (by decide)
  have z39 : v 2 1 3 2 = 0 := H.sel 2 1 3 2 (by decide)
  have z40 : v 2 2 0 2 = 0 := H.sel 2 2 0 2 (by decide)
  have z41 : v 2 2 0 3 = 0 := H.sel 2 2 0 3 (by decide)
  have z42 : v 2 2 1 2 = 0 := H.sel 2 2 1 2 (by decide)
  have z43 : v 2 2 1 3 = 0 := H.sel 2 2 1 3 (by decide)
  have z45 : v 2 2 2 3 = 0 := H.sel 2 2 2 3 (by decide)
  have z46 : v 2 2 3 2 = 0 := H.sel 2 2 3 2 (by decide)
  have z47 : v 2 2 3 3 = 0 := H.sel 2 2 3 3 (by decide)
  have h48 : v 3 0 0 3 = v 0 0 2 3 := (H.p1 3 0 0 3)
  have h49 : v 3 0 1 3 = v 0 1 2 3 := (H.p1 3 0 1 3)
  have z50 : v 3 0 2 3 = 0 := H.sel 3 0 2 3 (by decide)
  have z51 : v 3 0 3 3 = 0 := H.sel 3 0 3 3 (by decide)
  have z52 : v 3 1 0 2 = 0 := H.sel 3 1 0 2 (by decide)
  have z53 : v 3 1 1 2 = 0 := H.sel 3 1 1 2 (by decide)
  have z54 : v 3 1 2 2 = 0 := H.sel 3 1 2 2 (by decide)
  have z55 : v 3 1 3 2 = 0 := H.sel 3 1 3 2 (by decide)
  have z56 : v 3 2 0 2 = 0 := H.sel 3 2 0 2 (by decide)
  have z57 : v 3 2 0 3 = 0 := H.sel 3 2 0 3 (by decide)
  have z58 : v 3 2 1 2 = 0 := H.sel 3 2 1 2 (by decide)
  have z59 : v 3 2 1 3 = 0 := H.sel 3 2 1 3 (by decide)
  have z60 : v 3 2 2 2 = 0 := H.sel 3 2 2 2 (by decide)
  have h61 : v 3 2 2 3 = v 2 2 2 2 := (H.p7 2 3 3 2).symm.trans ((H.p1 2 2 2 2).symm)
  have h62 : v 3 2 3 2 = v 2 2 2 2 := (H.p8 2 2 2 2).symm
  have z63 : v 3 2 3 3 = 0 := H.sel 3 2 3 3 (by decide)
  have key : t = (-2) := by
    linear_combination (-1/2) * e0 + (-1/2) * e1 + (1) * e2 + (-2) * e3 + (1/2) * z0 + (1/2) * z1 + (1/2) * z3 + (1/2) * z4 + (1/2) * z5 + (1/2) * z6 + (-1) * h8 + (2) * z9 + (-1) * h10 + (2) * z11 + (-1) * z12 + (2) * z13 + (-1) * z14 + (2) * z15 + (1/2) * z16 + (1/2) * z17 + (1/2) * h18 + (1/2) * z19 + (1/2) * z20 + (1/2) * z21 + (1/2) * z22 + (1/2) * h23 + (-1) * h24 + (2) * z25 + (-1) * h26 + (2) * z27 + (-1) * z28 + (2) * z29 + (-1) * z30 + (2) * z31 + (1/2) * z32 + (1/2) * z33 + (1/2) * z34 + (1/2) * z35 + (1/2) * h36 + (1/2) * h37 + (1/2) * z38 + (1/2) * z39 + (-1) * z40 + (2) * z41 + (-1) * z42 + (2) * z43 + (2) * z45 + (-1) * z46 + (2) * z47 + (1/2) * h48 + (1/2) * h49 + (1/2) * z50 + (1/2) * z51 + (1/2) * z52 + (1/2) * z53 + (1/2) * z54 + (1/2) * z55 + (-1) * z56 + (2) * z57 + (-1) * z58 + (2) * z59 + (-1) * z60 + (2) * h61 + (-1) * h62 + (2) * z63
  rw [key] at ht
  norm_num at ht

/-- The branch `e = [1, 5, 1, 5]`, involution `[1, 0, 3, 2]` (`ε = +1`) is excluded by the
integrated identities alone, for any `t` with `6 * t ^ 2 + 24 * t - 1 = 0` (no positivity needed). -/
theorem lin_excluded_p_1515 {t : ℂ} (ht : 6 * t ^ 2 + 24 * t - 1 = 0)
    (v : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℂ) :
    ¬ NormSystem (n := 6) ![1, 5, 1, 5] ![1, 0, 3, 2] t v := by
  intro H
  have e0 := H.p4 0 0
  norm_num [Fin.sum_univ_four] at e0
  have e1 := H.p4 0 1
  norm_num [Fin.sum_univ_four] at e1
  have e2 := H.p4 0 2
  norm_num [Fin.sum_univ_four] at e2
  have e3 := H.p4 1 2
  norm_num [Fin.sum_univ_four] at e3
  have z1 : v 0 0 0 1 = 0 := H.sel 0 0 0 1 (by decide)
  have z3 : v 0 0 1 0 = 0 := H.sel 0 0 1 0 (by decide)
  have z4 : v 0 0 1 1 = 0 := H.sel 0 0 1 1 (by decide)
  have z5 : v 0 0 1 2 = 0 := H.sel 0 0 1 2 (by decide)
  have h6 : v 0 0 2 0 = v 0 0 0 2 := (H.p1 0 0 2 0).trans ((H.p9 0 1 1 2).symm.trans ((H.p1 0 0 0 2).symm))
  have z7 : v 0 0 2 1 = 0 := H.sel 0 0 2 1 (by decide)
  have z9 : v 0 0 3 0 = 0 := H.sel 0 0 3 0 (by decide)
  have z10 : v 0 0 3 1 = 0 := H.sel 0 0 3 1 (by decide)
  have z11 : v 0 0 3 2 = 0 := H.sel 0 0 3 2 (by decide)
  have z12 : v 0 1 0 2 = 0 := H.sel 0 1 0 2 (by decide)
  have h13 : v 0 1 1 2 = v 0 0 0 2 := (H.p1 0 0 0 2).symm
  have z14 : v 0 1 2 2 = 0 := H.sel 0 1 2 2 (by decide)
  have h15 : v 0 1 3 2 = v 0 1 2 3 := (H.p1 2 0 0 2).symm.trans ((H.p7 0 1 2 3).symm)
  have z16 : v 1 0 0 0 = 0 := H.sel 1 0 0 0 (by decide)
  have h17 : v 1 0 0 1 = v 0 0 0 0 := (H.p7 0 1 1 0).symm.trans ((H.p1 0 0 0 0).symm)
  have z18 : v 1 0 0 2 = 0 := H.sel 1 0 0 2 (by decide)
  have h19 : v 1 0 1 0 = v 0 0 0 0 := (H.p8 0 0 0 0).symm
  have z20 : v 1 0 1 1 = 0 := H.sel 1 0 1 1 (by decide)
  have h21 : v 1 0 1 2 = v 0 0 0 2 := (H.p1 1 0 1 2)
  have z22 : v 1 0 2 0 = 0 := H.sel 1 0 2 0 (by decide)
  have h23 : v 1 0 2 1 = v 0 0 0 2 := (H.p8 0 1 3 0).symm.trans ((H.p1 0 1 3 0).trans ((H.p8 0 0 0 2).symm))
  have z24 : v 1 0 2 2 = 0 := H.sel 1 0 2 2 (by decide)
  have h25 : v 1 0 3 0 = v 0 0 0 2 := (H.p1 1 0 3 0).trans ((H.p8 0 2 0 0).trans (H.p1 1 0 1 2))
  have z26 : v 1 0 3 1 = 0 := H.sel 1 0 3 1 (by decide)
  have h27 : v 1 0 3 2 = v 0 1 2 3 := (H.p1 1 0 3 2).trans ((H.p9 0 2 0 2).trans ((H.p1 0 1 2 3).symm))
  have z28 : v 1 1 0 2 = 0 := H.sel 1 1 0 2 (by decide)
  have z29 : v 1 1 1 2 = 0 := H.sel 1 1 1 2 (by decide)
  have z30 : v 1 1 2 2 = 0 := H.sel 1 1 2 2 (by decide)
  have z31 : v 1 1 3 2 = 0 := H.sel 1 1 3 2 (by decide)
  have h32 : v 2 0 0 0 = v 0 0 0 2 := (H.p1 1 2 1 0).symm.trans ((H.p8 0 0 0 2).symm)
  have z33 : v 2 0 0 1 = 0 := H.sel 2 0 0 1 (by decide)
  have h34 : v 2 0 0 2 = v 0 1 2 3 := (H.p7 0 1 2 3).symm
  have z35 : v 2 0 1 0 = 0 := H.sel 2 0 1 0 (by decide)
  have z36 : v 2 0 1 1 = 0 := H.sel 2 0 1 1 (by decide)
  have z37 : v 2 0 1 2 = 0 := H.sel 2 0 1 2 (by decide)
  have h38 : v 2 0 2 0 = v 0 1 2 3 := (H.p1 3 2 1 0).symm.trans ((H.p9 0 1 2 3).symm)
  have z39 : v 2 0 2 1 = 0 := H.sel 2 0 2 1 (by decide)
  have h40 : v 2 0 2 2 = v 0 2 2 2 := (H.p1 2 0 2 2).trans ((H.p9 0 3 3 2).trans ((H.p1 0 2 2 2).symm))
  have z41 : v 2 0 3 0 = 0 := H.sel 2 0 3 0 (by decide)
  have z42 : v 2 0 3 1 = 0 := H.sel 2 0 3 1 (by decide)
  have z43 : v 2 0 3 2 = 0 := H.sel 2 0 3 2 (by decide)
  have z44 : v 2 1 0 2 = 0 := H.sel 2 1 0 2 (by decide)
  have h45 : v 2 1 1 2 = v 0 1 2 3 := (H.p1 0 2 0 2).symm.trans ((H.p9 0 2 0 2).trans ((H.p1 0 1 2 3).symm))
  have z46 : v 2 1 2 2 = 0 := H.sel 2 1 2 2 (by decide)
  have h47 : v 2 1 3 2 = v 0 2 2 2 := (H.p1 2 1 3 2).trans ((H.p8 0 2 2 2).symm)
  have z48 : v 3 0 0 0 = 0 := H.sel 3 0 0 0 (by decide)
  have h49 : v 3 0 0 1 = v 0 0 0 2 := (H.p1 1 3 1 1).symm.trans ((H.p9 0 0 0 2).symm)
  have z50 : v 3 0 0 2 = 0 := H.sel 3 0 0 2 (by decide)
  have h51 : v 3 0 1 0 = v 0 0 0 2 := (H.p1 0 3 1 0).symm.trans ((H.p9 0 1 1 2).symm.trans ((H.p1 0 0 0 2).symm))
  have z52 : v 3 0 1 1 = 0 := H.sel 3 0 1 1 (by decide)
  have h53 : v 3 0 1 2 = v 0 0 2 2 := (H.p1 3 0 1 2)
  have z54 : v 3 0 2 0 = 0 := H.sel 3 0 2 0 (by decide)
  have h55 : v 3 0 2 1 = v 0 0 2 2 := (H.p1 3 3 1 1).symm.trans ((H.p9 0 0 2 2).symm)
  have z56 : v 3 0 2 2 = 0 := H.sel 3 0 2 2 (by decide)
  have h57 : v 3 0 3 0 = v 0 1 2 3 := (H.p9 2 1 2 1).symm.trans ((H.p1 2 1 2 1).trans ((H.p8 0 1 2 3).symm))
  have z58 : v 3 0 3 1 = 0 := H.sel 3 0 3 1 (by decide)
  have h59 : v 3 0 3 2 = v 0 2 2 2 := (H.p1 3 0 3 2)
  have z60 : v 3 1 0 2 = 0 := H.sel 3 1 0 2 (by decide)
  have z61 : v 3 1 1 2 = 0 := H.sel 3 1 1 2 (by decide)
  have z62 : v 3 1 2 2 = 0 := H.sel 3 1 2 2 (by decide)
  have z63 : v 3 1 3 2 = 0 := H.sel 3 1 3 2 (by decide)
  have key : t = (-2) := by
    linear_combination (1) * e0 + (-2) * e1 + (1) * e2 + (-2) * e3 + (2) * z1 + (-1) * z3 + (2) * z4 + (-1) * z5 + (-1) * h6 + (2) * z7 + (-1) * z9 + (2) * z10 + (-1) * z11 + (2) * z12 + (2) * h13 + (2) * z14 + (2) * h15 + (-1) * z16 + (2) * h17 + (-1) * z18 + (-1) * h19 + (2) * z20 + (-1) * h21 + (-1) * z22 + (2) * h23 + (-1) * z24 + (-1) * h25 + (2) * z26 + (-1) * h27 + (2) * z28 + (2) * z29 + (2) * z30 + (2) * z31 + (-1) * h32 + (2) * z33 + (-1) * h34 + (-1) * z35 + (2) * z36 + (-1) * z37 + (-1) * h38 + (2) * z39 + (-1) * h40 + (-1) * z41 + (2) * z42 + (-1) * z43 + (2) * z44 + (2) * h45 + (2) * z46 + (2) * h47 + (-1) * z48 + (2) * h49 + (-1) * z50 + (-1) * h51 + (2) * z52 + (-1) * h53 + (-1) * z54 + (2) * h55 + (-1) * z56 + (-1) * h57 + (2) * z58 + (-1) * h59 + (2) * z60 + (2) * z61 + (2) * z62 + (2) * z63
  rw [key] at ht
  norm_num at ht

/-- The branch `e = [1, 5, 2, 4]`, involution `[1, 0, 3, 2]` (`ε = +1`) is excluded by the
integrated identities alone, for any `t` with `6 * t ^ 2 + 24 * t - 1 = 0` (no positivity needed). -/
theorem lin_excluded_p_1524 {t : ℂ} (ht : 6 * t ^ 2 + 24 * t - 1 = 0)
    (v : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℂ) :
    ¬ NormSystem (n := 6) ![1, 5, 2, 4] ![1, 0, 3, 2] t v := by
  intro H
  have e0 := H.p4 0 0
  norm_num [Fin.sum_univ_four] at e0
  have e1 := H.p4 0 1
  norm_num [Fin.sum_univ_four] at e1
  have e2 := H.p4 0 2
  norm_num [Fin.sum_univ_four] at e2
  have e3 := H.p4 1 2
  norm_num [Fin.sum_univ_four] at e3
  have z1 : v 0 0 0 1 = 0 := H.sel 0 0 0 1 (by decide)
  have z2 : v 0 0 0 2 = 0 := H.sel 0 0 0 2 (by decide)
  have z3 : v 0 0 1 0 = 0 := H.sel 0 0 1 0 (by decide)
  have z4 : v 0 0 1 1 = 0 := H.sel 0 0 1 1 (by decide)
  have z5 : v 0 0 1 2 = 0 := H.sel 0 0 1 2 (by decide)
  have z6 : v 0 0 2 0 = 0 := H.sel 0 0 2 0 (by decide)
  have z7 : v 0 0 2 1 = 0 := H.sel 0 0 2 1 (by decide)
  have z8 : v 0 0 2 2 = 0 := H.sel 0 0 2 2 (by decide)
  have z9 : v 0 0 3 0 = 0 := H.sel 0 0 3 0 (by decide)
  have z10 : v 0 0 3 1 = 0 := H.sel 0 0 3 1 (by decide)
  have z11 : v 0 0 3 2 = 0 := H.sel 0 0 3 2 (by decide)
  have z12 : v 0 1 0 2 = 0 := H.sel 0 1 0 2 (by decide)
  have z13 : v 0 1 1 2 = 0 := H.sel 0 1 1 2 (by decide)
  have z14 : v 0 1 2 2 = 0 := H.sel 0 1 2 2 (by decide)
  have h15 : v 0 1 3 2 = v 0 1 2 3 := (H.p1 2 0 0 2).symm.trans ((H.p7 0 1 2 3).symm)
  have z16 : v 1 0 0 0 = 0 := H.sel 1 0 0 0 (by decide)
  have h17 : v 1 0 0 1 = v 0 0 0 0 := (H.p7 0 1 1 0).symm.trans ((H.p1 0 0 0 0).symm)
  have z18 : v 1 0 0 2 = 0 := H.sel 1 0 0 2 (by decide)
  have h19 : v 1 0 1 0 = v 0 0 0 0 := (H.p8 0 0 0 0).symm
  have z20 : v 1 0 1 1 = 0 := H.sel 1 0 1 1 (by decide)
  have z21 : v 1 0 1 2 = 0 := H.sel 1 0 1 2 (by decide)
  have z22 : v 1 0 2 0 = 0 := H.sel 1 0 2 0 (by decide)
  have z23 : v 1 0 2 1 = 0 := H.sel 1 0 2 1 (by decide)
  have z24 : v 1 0 2 2 = 0 := H.sel 1 0 2 2 (by decide)
  have z25 : v 1 0 3 0 = 0 := H.sel 1 0 3 0 (by decide)
  have z26 : v 1 0 3 1 = 0 := H.sel 1 0 3 1 (by decide)
  have h27 : v 1 0 3 2 = v 0 1 2 3 := (H.p1 1 0 3 2).trans ((H.p9 0 2 0 2).trans ((H.p1 0 1 2 3).symm))
  have z28 : v 1 1 0 2 = 0 := H.sel 1 1 0 2 (by decide)
  have z29 : v 1 1 1 2 = 0 := H.sel 1 1 1 2 (by decide)
  have h30 : v 1 1 2 2 = v 0 0 3 3 := (H.p1 3 1 0 2).symm.trans ((H.p7 0 0 3 3).symm)
  have z31 : v 1 1 3 2 = 0 := H.sel 1 1 3 2 (by decide)
  have z32 : v 2 0 0 0 = 0 := H.sel 2 0 0 0 (by decide)
  have z33 : v 2 0 0 1 = 0 := H.sel 2 0 0 1 (by decide)
  have h34 : v 2 0 0 2 = v 0 1 2 3 := (H.p7 0 1 2 3).symm
  have z35 : v 2 0 1 0 = 0 := H.sel 2 0 1 0 (by decide)
  have z36 : v 2 0 1 1 = 0 := H.sel 2 0 1 1 (by decide)
  have z37 : v 2 0 1 2 = 0 := H.sel 2 0 1 2 (by decide)
  have h38 : v 2 0 2 0 = v 0 1 2 3 := (H.p1 3 2 1 0).symm.trans ((H.p9 0 1 2 3).symm)
  have z39 : v 2 0 2 1 = 0 := H.sel 2 0 2 1 (by decide)
  have z40 : v 2 0 2 2 = 0 := H.sel 2 0 2 2 (by decide)
  have z41 : v 2 0 3 0 = 0 := H.sel 2 0 3 0 (by decide)
  have h42 : v 2 0 3 1 = v 0 0 3 3 := (H.p1 2 2 1 1).symm.trans ((H.p9 0 0 3 3).symm)
  have z43 : v 2 0 3 2 = 0 := H.sel 2 0 3 2 (by decide)
  have z44 : v 2 1 0 2 = 0 := H.sel 2 1 0 2 (by decide)
  have h45 : v 2 1 1 2 = v 0 1 2 3 := (H.p1 0 2 0 2).symm.trans ((H.p9 0 2 0 2).trans ((H.p1 0 1 2 3).symm))
  have z46 : v 2 1 2 2 = 0 := H.sel 2 1 2 2 (by decide)
  have z47 : v 2 1 3 2 = 0 := H.sel 2 1 3 2 (by decide)
  have z48 : v 3 0 0 0 = 0 := H.sel 3 0 0 0 (by decide)
  have z49 : v 3 0 0 1 = 0 := H.sel 3 0 0 1 (by decide)
  have z50 : v 3 0 0 2 = 0 := H.sel 3 0 0 2 (by decide)
  have z51 : v 3 0 1 0 = 0 := H.sel 3 0 1 0 (by decide)
  have z52 : v 3 0 1 1 = 0 := H.sel 3 0 1 1 (by decide)
  have z53 : v 3 0 1 2 = 0 := H.sel 3 0 1 2 (by decide)
  have z54 : v 3 0 2 0 = 0 := H.sel 3 0 2 0 (by decide)
  have z55 : v 3 0 2 1 = 0 := H.sel 3 0 2 1 (by decide)
  have z56 : v 3 0 2 2 = 0 := H.sel 3 0 2 2 (by decide)
  have h57 : v 3 0 3 0 = v 0 1 2 3 := (H.p9 2 1 2 1).symm.trans ((H.p1 2 1 2 1).trans ((H.p8 0 1 2 3).symm))
  have z58 : v 3 0 3 1 = 0 := H.sel 3 0 3 1 (by decide)
  have z59 : v 3 0 3 2 = 0 := H.sel 3 0 3 2 (by decide)
  have h60 : v 3 1 0 2 = v 0 0 3 3 := (H.p7 0 0 3 3).symm
  have z61 : v 3 1 1 2 = 0 := H.sel 3 1 1 2 (by decide)
  have z62 : v 3 1 2 2 = 0 := H.sel 3 1 2 2 (by decide)
  have z63 : v 3 1 3 2 = 0 := H.sel 3 1 3 2 (by decide)
  have key : t = (-2) := by
    linear_combination (1) * e0 + (-2) * e1 + (-2) * e2 + (1) * e3 + (2) * z1 + (2) * z2 + (-1) * z3 + (2) * z4 + (2) * z5 + (-1) * z6 + (2) * z7 + (2) * z8 + (-1) * z9 + (2) * z10 + (2) * z11 + (-1) * z12 + (-1) * z13 + (-1) * z14 + (-1) * h15 + (-1) * z16 + (2) * h17 + (2) * z18 + (-1) * h19 + (2) * z20 + (2) * z21 + (-1) * z22 + (2) * z23 + (2) * z24 + (-1) * z25 + (2) * z26 + (2) * h27 + (-1) * z28 + (-1) * z29 + (-1) * h30 + (-1) * z31 + (-1) * z32 + (2) * z33 + (2) * h34 + (-1) * z35 + (2) * z36 + (2) * z37 + (-1) * h38 + (2) * z39 + (2) * z40 + (-1) * z41 + (2) * h42 + (2) * z43 + (-1) * z44 + (-1) * h45 + (-1) * z46 + (-1) * z47 + (-1) * z48 + (2) * z49 + (2) * z50 + (-1) * z51 + (2) * z52 + (2) * z53 + (-1) * z54 + (2) * z55 + (2) * z56 + (-1) * h57 + (2) * z58 + (2) * z59 + (-1) * h60 + (-1) * z61 + (-1) * z62 + (-1) * z63
  rw [key] at ht
  norm_num at ht

/-- The branch `e = [2, 4, 2, 4]`, involution `[1, 0, 3, 2]` (`ε = +1`) is excluded by the
integrated identities alone, for any `t` with `6 * t ^ 2 + 24 * t - 1 = 0` (no positivity needed). -/
theorem lin_excluded_p_2424 {t : ℂ} (ht : 6 * t ^ 2 + 24 * t - 1 = 0)
    (v : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℂ) :
    ¬ NormSystem (n := 6) ![2, 4, 2, 4] ![1, 0, 3, 2] t v := by
  intro H
  have e0 := H.p4 0 0
  norm_num [Fin.sum_univ_four] at e0
  have e1 := H.p4 0 1
  norm_num [Fin.sum_univ_four] at e1
  have e2 := H.p4 0 2
  norm_num [Fin.sum_univ_four] at e2
  have e3 := H.p4 1 2
  norm_num [Fin.sum_univ_four] at e3
  have z1 : v 0 0 0 1 = 0 := H.sel 0 0 0 1 (by decide)
  have z3 : v 0 0 1 0 = 0 := H.sel 0 0 1 0 (by decide)
  have z4 : v 0 0 1 1 = 0 := H.sel 0 0 1 1 (by decide)
  have z5 : v 0 0 1 2 = 0 := H.sel 0 0 1 2 (by decide)
  have h6 : v 0 0 2 0 = v 0 0 0 2 := (H.p1 0 0 2 0).trans ((H.p9 0 1 1 2).symm.trans ((H.p1 0 0 0 2).symm))
  have z7 : v 0 0 2 1 = 0 := H.sel 0 0 2 1 (by decide)
  have z9 : v 0 0 3 0 = 0 := H.sel 0 0 3 0 (by decide)
  have z10 : v 0 0 3 1 = 0 := H.sel 0 0 3 1 (by decide)
  have z11 : v 0 0 3 2 = 0 := H.sel 0 0 3 2 (by decide)
  have z12 : v 0 1 0 2 = 0 := H.sel 0 1 0 2 (by decide)
  have h13 : v 0 1 1 2 = v 0 0 0 2 := (H.p1 0 0 0 2).symm
  have z14 : v 0 1 2 2 = 0 := H.sel 0 1 2 2 (by decide)
  have h15 : v 0 1 3 2 = v 0 1 2 3 := (H.p1 2 0 0 2).symm.trans ((H.p7 0 1 2 3).symm)
  have z16 : v 1 0 0 0 = 0 := H.sel 1 0 0 0 (by decide)
  have h17 : v 1 0 0 1 = v 0 0 0 0 := (H.p7 0 1 1 0).symm.trans ((H.p1 0 0 0 0).symm)
  have z18 : v 1 0 0 2 = 0 := H.sel 1 0 0 2 (by decide)
  have h19 : v 1 0 1 0 = v 0 0 0 0 := (H.p8 0 0 0 0).symm
  have z20 : v 1 0 1 1 = 0 := H.sel 1 0 1 1 (by decide)
  have h21 : v 1 0 1 2 = v 0 0 0 2 := (H.p1 1 0 1 2)
  have z22 : v 1 0 2 0 = 0 := H.sel 1 0 2 0 (by decide)
  have h23 : v 1 0 2 1 = v 0 0 0 2 := (H.p8 0 1 3 0).symm.trans ((H.p1 0 1 3 0).trans ((H.p8 0 0 0 2).symm))
  have z24 : v 1 0 2 2 = 0 := H.sel 1 0 2 2 (by decide)
  have h25 : v 1 0 3 0 = v 0 0 0 2 := (H.p1 1 0 3 0).trans ((H.p8 0 2 0 0).trans (H.p1 1 0 1 2))
  have z26 : v 1 0 3 1 = 0 := H.sel 1 0 3 1 (by decide)
  have h27 : v 1 0 3 2 = v 0 1 2 3 := (H.p1 1 0 3 2).trans ((H.p9 0 2 0 2).trans ((H.p1 0 1 2 3).symm))
  have z28 : v 1 1 0 2 = 0 := H.sel 1 1 0 2 (by decide)
  have z29 : v 1 1 1 2 = 0 := H.sel 1 1 1 2 (by decide)
  have z30 : v 1 1 2 2 = 0 := H.sel 1 1 2 2 (by decide)
  have z31 : v 1 1 3 2 = 0 := H.sel 1 1 3 2 (by decide)
  have h32 : v 2 0 0 0 = v 0 0 0 2 := (H.p1 1 2 1 0).symm.trans ((H.p8 0 0 0 2).symm)
  have z33 : v 2 0 0 1 = 0 := H.sel 2 0 0 1 (by decide)
  have h34 : v 2 0 0 2 = v 0 1 2 3 := (H.p7 0 1 2 3).symm
  have z35 : v 2 0 1 0 = 0 := H.sel 2 0 1 0 (by decide)
  have z36 : v 2 0 1 1 = 0 := H.sel 2 0 1 1 (by decide)
  have z37 : v 2 0 1 2 = 0 := H.sel 2 0 1 2 (by decide)
  have h38 : v 2 0 2 0 = v 0 1 2 3 := (H.p1 3 2 1 0).symm.trans ((H.p9 0 1 2 3).symm)
  have z39 : v 2 0 2 1 = 0 := H.sel 2 0 2 1 (by decide)
  have h40 : v 2 0 2 2 = v 0 2 2 2 := (H.p1 2 0 2 2).trans ((H.p9 0 3 3 2).trans ((H.p1 0 2 2 2).symm))
  have z41 : v 2 0 3 0 = 0 := H.sel 2 0 3 0 (by decide)
  have z42 : v 2 0 3 1 = 0 := H.sel 2 0 3 1 (by decide)
  have z43 : v 2 0 3 2 = 0 := H.sel 2 0 3 2 (by decide)
  have z44 : v 2 1 0 2 = 0 := H.sel 2 1 0 2 (by decide)
  have h45 : v 2 1 1 2 = v 0 1 2 3 := (H.p1 0 2 0 2).symm.trans ((H.p9 0 2 0 2).trans ((H.p1 0 1 2 3).symm))
  have z46 : v 2 1 2 2 = 0 := H.sel 2 1 2 2 (by decide)
  have h47 : v 2 1 3 2 = v 0 2 2 2 := (H.p1 2 1 3 2).trans ((H.p8 0 2 2 2).symm)
  have z48 : v 3 0 0 0 = 0 := H.sel 3 0 0 0 (by decide)
  have h49 : v 3 0 0 1 = v 0 0 0 2 := (H.p1 1 3 1 1).symm.trans ((H.p9 0 0 0 2).symm)
  have z50 : v 3 0 0 2 = 0 := H.sel 3 0 0 2 (by decide)
  have h51 : v 3 0 1 0 = v 0 0 0 2 := (H.p1 0 3 1 0).symm.trans ((H.p9 0 1 1 2).symm.trans ((H.p1 0 0 0 2).symm))
  have z52 : v 3 0 1 1 = 0 := H.sel 3 0 1 1 (by decide)
  have h53 : v 3 0 1 2 = v 0 0 2 2 := (H.p1 3 0 1 2)
  have z54 : v 3 0 2 0 = 0 := H.sel 3 0 2 0 (by decide)
  have h55 : v 3 0 2 1 = v 0 0 2 2 := (H.p1 3 3 1 1).symm.trans ((H.p9 0 0 2 2).symm)
  have z56 : v 3 0 2 2 = 0 := H.sel 3 0 2 2 (by decide)
  have h57 : v 3 0 3 0 = v 0 1 2 3 := (H.p9 2 1 2 1).symm.trans ((H.p1 2 1 2 1).trans ((H.p8 0 1 2 3).symm))
  have z58 : v 3 0 3 1 = 0 := H.sel 3 0 3 1 (by decide)
  have h59 : v 3 0 3 2 = v 0 2 2 2 := (H.p1 3 0 3 2)
  have z60 : v 3 1 0 2 = 0 := H.sel 3 1 0 2 (by decide)
  have z61 : v 3 1 1 2 = 0 := H.sel 3 1 1 2 (by decide)
  have z62 : v 3 1 2 2 = 0 := H.sel 3 1 2 2 (by decide)
  have z63 : v 3 1 3 2 = 0 := H.sel 3 1 3 2 (by decide)
  have key : t = (-2) := by
    linear_combination (1) * e0 + (-2) * e1 + (1) * e2 + (-2) * e3 + (2) * z1 + (-1) * z3 + (2) * z4 + (-1) * z5 + (-1) * h6 + (2) * z7 + (-1) * z9 + (2) * z10 + (-1) * z11 + (2) * z12 + (2) * h13 + (2) * z14 + (2) * h15 + (-1) * z16 + (2) * h17 + (-1) * z18 + (-1) * h19 + (2) * z20 + (-1) * h21 + (-1) * z22 + (2) * h23 + (-1) * z24 + (-1) * h25 + (2) * z26 + (-1) * h27 + (2) * z28 + (2) * z29 + (2) * z30 + (2) * z31 + (-1) * h32 + (2) * z33 + (-1) * h34 + (-1) * z35 + (2) * z36 + (-1) * z37 + (-1) * h38 + (2) * z39 + (-1) * h40 + (-1) * z41 + (2) * z42 + (-1) * z43 + (2) * z44 + (2) * h45 + (2) * z46 + (2) * h47 + (-1) * z48 + (2) * h49 + (-1) * z50 + (-1) * h51 + (2) * z52 + (-1) * h53 + (-1) * z54 + (2) * h55 + (-1) * z56 + (-1) * h57 + (2) * z58 + (-1) * h59 + (2) * z60 + (2) * z61 + (2) * z62 + (2) * z63
  rw [key] at ht
  norm_num at ht

/-- The branch `e = [0, 0, 1, 5]`, involution `[1, 0, 3, 2]` (`ε = -1`) is excluded by the
integrated identities alone, for any `t` with `6 * t ^ 2 + 24 * t - 1 = 0` (no positivity needed). -/
theorem lin_excluded_m_0015 {t : ℂ} (ht : 6 * t ^ 2 + 24 * t - 1 = 0)
    (v : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℂ) :
    ¬ NormSystem (n := 6) ![0, 0, 1, 5] ![1, 0, 3, 2] t v := by
  intro H
  have e0 := H.p4 0 2
  norm_num [Fin.sum_univ_four] at e0
  have e1 := H.p4 2 2
  norm_num [Fin.sum_univ_four] at e1
  have e2 := H.p4 2 3
  norm_num [Fin.sum_univ_four] at e2
  have z0 : v 0 0 0 2 = 0 := H.sel 0 0 0 2 (by decide)
  have z1 : v 0 0 1 2 = 0 := H.sel 0 0 1 2 (by decide)
  have z2 : v 0 0 2 2 = 0 := H.sel 0 0 2 2 (by decide)
  have h3 : v 0 0 3 2 = v 0 0 2 3 := (H.p1 0 0 3 2).trans ((H.p9 0 2 1 2).trans ((H.p1 0 0 2 3).symm))
  have h4 : v 0 2 0 2 = v 0 1 2 3 := (H.p9 0 2 0 2).trans ((H.p1 0 1 2 3).symm)
  have z5 : v 0 2 0 3 = 0 := H.sel 0 2 0 3 (by decide)
  have h6 : v 0 2 1 2 = v 0 0 2 3 := (H.p9 0 2 1 2).trans ((H.p1 0 0 2 3).symm)
  have z7 : v 0 2 1 3 = 0 := H.sel 0 2 1 3 (by decide)
  have z8 : v 0 2 2 2 = 0 := H.sel 0 2 2 2 (by decide)
  have z9 : v 0 2 2 3 = 0 := H.sel 0 2 2 3 (by decide)
  have z10 : v 0 2 3 2 = 0 := H.sel 0 2 3 2 (by decide)
  have z11 : v 0 2 3 3 = 0 := H.sel 0 2 3 3 (by decide)
  have z12 : v 1 0 0 2 = 0 := H.sel 1 0 0 2 (by decide)
  have z13 : v 1 0 1 2 = 0 := H.sel 1 0 1 2 (by decide)
  have z14 : v 1 0 2 2 = 0 := H.sel 1 0 2 2 (by decide)
  have h15 : v 1 0 3 2 = v 0 1 2 3 := (H.p1 1 0 3 2).trans ((H.p9 0 2 0 2).trans ((H.p1 0 1 2 3).symm))
  have h16 : v 1 2 0 2 = v 0 0 2 3 := (H.p7 0 3 1 3).symm.trans ((H.p1 0 0 2 3).symm)
  have z17 : v 1 2 0 3 = 0 := H.sel 1 2 0 3 (by decide)
  have h18 : v 1 2 1 2 = v 0 1 2 3 := (H.p7 1 2 1 2).trans ((H.p1 0 1 2 3).symm)
  have z19 : v 1 2 1 3 = 0 := H.sel 1 2 1 3 (by decide)
  have z20 : v 1 2 2 2 = 0 := H.sel 1 2 2 2 (by decide)
  have z21 : v 1 2 2 3 = 0 := H.sel 1 2 2 3 (by decide)
  have z22 : v 1 2 3 2 = 0 := H.sel 1 2 3 2 (by decide)
  have z23 : v 1 2 3 3 = 0 := H.sel 1 2 3 3 (by decide)
  have h24 : v 2 0 0 2 = v 0 1 2 3 := (H.p7 0 1 2 3).symm
  have h25 : v 2 0 1 2 = v 0 0 2 3 := (H.p1 0 2 1 2).symm.trans ((H.p9 0 2 1 2).trans ((H.p1 0 0 2 3).symm))
  have z26 : v 2 0 2 2 = 0 := H.sel 2 0 2 2 (by decide)
  have z27 : v 2 0 3 2 = 0 := H.sel 2 0 3 2 (by decide)
  have z28 : v 2 2 0 2 = 0 := H.sel 2 2 0 2 (by decide)
  have z29 : v 2 2 0 3 = 0 := H.sel 2 2 0 3 (by decide)
  have z30 : v 2 2 1 2 = 0 := H.sel 2 2 1 2 (by decide)
  have z31 : v 2 2 1 3 = 0 := H.sel 2 2 1 3 (by decide)
  have z33 : v 2 2 2 3 = 0 := H.sel 2 2 2 3 (by decide)
  have z34 : v 2 2 3 2 = 0 := H.sel 2 2 3 2 (by decide)
  have z35 : v 2 2 3 3 = 0 := H.sel 2 2 3 3 (by decide)
  have z36 : v 3 0 0 2 = 0 := H.sel 3 0 0 2 (by decide)
  have z37 : v 3 0 1 2 = 0 := H.sel 3 0 1 2 (by decide)
  have z38 : v 3 0 2 2 = 0 := H.sel 3 0 2 2 (by decide)
  have z39 : v 3 0 3 2 = 0 := H.sel 3 0 3 2 (by decide)
  have z40 : v 3 2 0 2 = 0 := H.sel 3 2 0 2 (by decide)
  have z41 : v 3 2 0 3 = 0 := H.sel 3 2 0 3 (by decide)
  have z42 : v 3 2 1 2 = 0 := H.sel 3 2 1 2 (by decide)
  have z43 : v 3 2 1 3 = 0 := H.sel 3 2 1 3 (by decide)
  have z44 : v 3 2 2 2 = 0 := H.sel 3 2 2 2 (by decide)
  have h45 : v 3 2 2 3 = v 2 2 2 2 := (H.p7 2 3 3 2).symm.trans ((H.p1 2 2 2 2).symm)
  have h46 : v 3 2 3 2 = v 2 2 2 2 := (H.p8 2 2 2 2).symm
  have z47 : v 3 2 3 3 = 0 := H.sel 3 2 3 3 (by decide)
  have key : t = (-2) := by
    linear_combination (-1) * e0 + (1) * e1 + (-2) * e2 + (1) * z0 + (1) * z1 + (1) * z2 + (1) * h3 + (-1) * h4 + (2) * z5 + (-1) * h6 + (2) * z7 + (-1) * z8 + (2) * z9 + (-1) * z10 + (2) * z11 + (1) * z12 + (1) * z13 + (1) * z14 + (1) * h15 + (-1) * h16 + (2) * z17 + (-1) * h18 + (2) * z19 + (-1) * z20 + (2) * z21 + (-1) * z22 + (2) * z23 + (1) * h24 + (1) * h25 + (1) * z26 + (1) * z27 + (-1) * z28 + (2) * z29 + (-1) * z30 + (2) * z31 + (2) * z33 + (-1) * z34 + (2) * z35 + (1) * z36 + (1) * z37 + (1) * z38 + (1) * z39 + (-1) * z40 + (2) * z41 + (-1) * z42 + (2) * z43 + (-1) * z44 + (2) * h45 + (-1) * h46 + (2) * z47
  rw [key] at ht
  norm_num at ht

/-- The branch `e = [1, 5, 1, 5]`, involution `[1, 0, 3, 2]` (`ε = -1`) is excluded by the
integrated identities alone, for any `t` with `6 * t ^ 2 + 24 * t - 1 = 0` (no positivity needed). -/
theorem lin_excluded_m_1515 {t : ℂ} (ht : 6 * t ^ 2 + 24 * t - 1 = 0)
    (v : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℂ) :
    ¬ NormSystem (n := 6) ![1, 5, 1, 5] ![1, 0, 3, 2] t v := by
  intro H
  have e0 := H.p4 0 0
  norm_num [Fin.sum_univ_four] at e0
  have e1 := H.p4 0 1
  norm_num [Fin.sum_univ_four] at e1
  have e2 := H.p4 0 2
  norm_num [Fin.sum_univ_four] at e2
  have e3 := H.p4 1 2
  norm_num [Fin.sum_univ_four] at e3
  have z1 : v 0 0 0 1 = 0 := H.sel 0 0 0 1 (by decide)
  have z3 : v 0 0 1 0 = 0 := H.sel 0 0 1 0 (by decide)
  have z4 : v 0 0 1 1 = 0 := H.sel 0 0 1 1 (by decide)
  have z5 : v 0 0 1 2 = 0 := H.sel 0 0 1 2 (by decide)
  have h6 : v 0 0 2 0 = v 0 0 0 2 := (H.p1 0 0 2 0).trans ((H.p9 0 1 1 2).symm.trans ((H.p1 0 0 0 2).symm))
  have z7 : v 0 0 2 1 = 0 := H.sel 0 0 2 1 (by decide)
  have z9 : v 0 0 3 0 = 0 := H.sel 0 0 3 0 (by decide)
  have z10 : v 0 0 3 1 = 0 := H.sel 0 0 3 1 (by decide)
  have z11 : v 0 0 3 2 = 0 := H.sel 0 0 3 2 (by decide)
  have z12 : v 0 1 0 2 = 0 := H.sel 0 1 0 2 (by decide)
  have h13 : v 0 1 1 2 = v 0 0 0 2 := (H.p1 0 0 0 2).symm
  have z14 : v 0 1 2 2 = 0 := H.sel 0 1 2 2 (by decide)
  have h15 : v 0 1 3 2 = v 0 1 2 3 := (H.p1 2 0 0 2).symm.trans ((H.p7 0 1 2 3).symm)
  have z16 : v 1 0 0 0 = 0 := H.sel 1 0 0 0 (by decide)
  have h17 : v 1 0 0 1 = v 0 0 0 0 := (H.p7 0 1 1 0).symm.trans ((H.p1 0 0 0 0).symm)
  have z18 : v 1 0 0 2 = 0 := H.sel 1 0 0 2 (by decide)
  have h19 : v 1 0 1 0 = v 0 0 0 0 := (H.p8 0 0 0 0).symm
  have z20 : v 1 0 1 1 = 0 := H.sel 1 0 1 1 (by decide)
  have h21 : v 1 0 1 2 = v 0 0 0 2 := (H.p1 1 0 1 2)
  have z22 : v 1 0 2 0 = 0 := H.sel 1 0 2 0 (by decide)
  have h23 : v 1 0 2 1 = v 0 0 0 2 := (H.p8 0 1 3 0).symm.trans ((H.p1 0 1 3 0).trans ((H.p8 0 0 0 2).symm))
  have z24 : v 1 0 2 2 = 0 := H.sel 1 0 2 2 (by decide)
  have h25 : v 1 0 3 0 = v 0 0 0 2 := (H.p1 1 0 3 0).trans ((H.p8 0 2 0 0).trans (H.p1 1 0 1 2))
  have z26 : v 1 0 3 1 = 0 := H.sel 1 0 3 1 (by decide)
  have h27 : v 1 0 3 2 = v 0 1 2 3 := (H.p1 1 0 3 2).trans ((H.p9 0 2 0 2).trans ((H.p1 0 1 2 3).symm))
  have z28 : v 1 1 0 2 = 0 := H.sel 1 1 0 2 (by decide)
  have z29 : v 1 1 1 2 = 0 := H.sel 1 1 1 2 (by decide)
  have z30 : v 1 1 2 2 = 0 := H.sel 1 1 2 2 (by decide)
  have z31 : v 1 1 3 2 = 0 := H.sel 1 1 3 2 (by decide)
  have h32 : v 2 0 0 0 = v 0 0 0 2 := (H.p1 1 2 1 0).symm.trans ((H.p8 0 0 0 2).symm)
  have z33 : v 2 0 0 1 = 0 := H.sel 2 0 0 1 (by decide)
  have h34 : v 2 0 0 2 = v 0 1 2 3 := (H.p7 0 1 2 3).symm
  have z35 : v 2 0 1 0 = 0 := H.sel 2 0 1 0 (by decide)
  have z36 : v 2 0 1 1 = 0 := H.sel 2 0 1 1 (by decide)
  have z37 : v 2 0 1 2 = 0 := H.sel 2 0 1 2 (by decide)
  have h38 : v 2 0 2 0 = v 0 1 2 3 := (H.p1 3 2 1 0).symm.trans ((H.p9 0 1 2 3).symm)
  have z39 : v 2 0 2 1 = 0 := H.sel 2 0 2 1 (by decide)
  have h40 : v 2 0 2 2 = v 0 2 2 2 := (H.p1 2 0 2 2).trans ((H.p9 0 3 3 2).trans ((H.p1 0 2 2 2).symm))
  have z41 : v 2 0 3 0 = 0 := H.sel 2 0 3 0 (by decide)
  have z42 : v 2 0 3 1 = 0 := H.sel 2 0 3 1 (by decide)
  have z43 : v 2 0 3 2 = 0 := H.sel 2 0 3 2 (by decide)
  have z44 : v 2 1 0 2 = 0 := H.sel 2 1 0 2 (by decide)
  have h45 : v 2 1 1 2 = v 0 1 2 3 := (H.p1 0 2 0 2).symm.trans ((H.p9 0 2 0 2).trans ((H.p1 0 1 2 3).symm))
  have z46 : v 2 1 2 2 = 0 := H.sel 2 1 2 2 (by decide)
  have h47 : v 2 1 3 2 = v 0 2 2 2 := (H.p1 2 1 3 2).trans ((H.p8 0 2 2 2).symm)
  have z48 : v 3 0 0 0 = 0 := H.sel 3 0 0 0 (by decide)
  have h49 : v 3 0 0 1 = v 0 0 0 2 := (H.p1 1 3 1 1).symm.trans ((H.p9 0 0 0 2).symm)
  have z50 : v 3 0 0 2 = 0 := H.sel 3 0 0 2 (by decide)
  have h51 : v 3 0 1 0 = v 0 0 0 2 := (H.p1 0 3 1 0).symm.trans ((H.p9 0 1 1 2).symm.trans ((H.p1 0 0 0 2).symm))
  have z52 : v 3 0 1 1 = 0 := H.sel 3 0 1 1 (by decide)
  have h53 : v 3 0 1 2 = v 0 0 2 2 := (H.p1 3 0 1 2)
  have z54 : v 3 0 2 0 = 0 := H.sel 3 0 2 0 (by decide)
  have h55 : v 3 0 2 1 = v 0 0 2 2 := (H.p1 3 3 1 1).symm.trans ((H.p9 0 0 2 2).symm)
  have z56 : v 3 0 2 2 = 0 := H.sel 3 0 2 2 (by decide)
  have h57 : v 3 0 3 0 = v 0 1 2 3 := (H.p9 2 1 2 1).symm.trans ((H.p1 2 1 2 1).trans ((H.p8 0 1 2 3).symm))
  have z58 : v 3 0 3 1 = 0 := H.sel 3 0 3 1 (by decide)
  have h59 : v 3 0 3 2 = v 0 2 2 2 := (H.p1 3 0 3 2)
  have z60 : v 3 1 0 2 = 0 := H.sel 3 1 0 2 (by decide)
  have z61 : v 3 1 1 2 = 0 := H.sel 3 1 1 2 (by decide)
  have z62 : v 3 1 2 2 = 0 := H.sel 3 1 2 2 (by decide)
  have z63 : v 3 1 3 2 = 0 := H.sel 3 1 3 2 (by decide)
  have key : t = (-2) := by
    linear_combination (1) * e0 + (-2) * e1 + (1) * e2 + (-2) * e3 + (2) * z1 + (-1) * z3 + (2) * z4 + (-1) * z5 + (-1) * h6 + (2) * z7 + (-1) * z9 + (2) * z10 + (-1) * z11 + (2) * z12 + (2) * h13 + (2) * z14 + (2) * h15 + (-1) * z16 + (2) * h17 + (-1) * z18 + (-1) * h19 + (2) * z20 + (-1) * h21 + (-1) * z22 + (2) * h23 + (-1) * z24 + (-1) * h25 + (2) * z26 + (-1) * h27 + (2) * z28 + (2) * z29 + (2) * z30 + (2) * z31 + (-1) * h32 + (2) * z33 + (-1) * h34 + (-1) * z35 + (2) * z36 + (-1) * z37 + (-1) * h38 + (2) * z39 + (-1) * h40 + (-1) * z41 + (2) * z42 + (-1) * z43 + (2) * z44 + (2) * h45 + (2) * z46 + (2) * h47 + (-1) * z48 + (2) * h49 + (-1) * z50 + (-1) * h51 + (2) * z52 + (-1) * h53 + (-1) * z54 + (2) * h55 + (-1) * z56 + (-1) * h57 + (2) * z58 + (-1) * h59 + (2) * z60 + (2) * z61 + (2) * z62 + (2) * z63
  rw [key] at ht
  norm_num at ht

/-- The branch `e = [1, 5, 2, 4]`, involution `[1, 0, 3, 2]` (`ε = -1`) is excluded by the
integrated identities alone, for any `t` with `6 * t ^ 2 + 24 * t - 1 = 0` (no positivity needed). -/
theorem lin_excluded_m_1524 {t : ℂ} (ht : 6 * t ^ 2 + 24 * t - 1 = 0)
    (v : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℂ) :
    ¬ NormSystem (n := 6) ![1, 5, 2, 4] ![1, 0, 3, 2] t v := by
  intro H
  have e0 := H.p4 0 0
  norm_num [Fin.sum_univ_four] at e0
  have e1 := H.p4 0 1
  norm_num [Fin.sum_univ_four] at e1
  have e2 := H.p4 0 2
  norm_num [Fin.sum_univ_four] at e2
  have e3 := H.p4 1 2
  norm_num [Fin.sum_univ_four] at e3
  have z1 : v 0 0 0 1 = 0 := H.sel 0 0 0 1 (by decide)
  have z2 : v 0 0 0 2 = 0 := H.sel 0 0 0 2 (by decide)
  have z3 : v 0 0 1 0 = 0 := H.sel 0 0 1 0 (by decide)
  have z4 : v 0 0 1 1 = 0 := H.sel 0 0 1 1 (by decide)
  have z5 : v 0 0 1 2 = 0 := H.sel 0 0 1 2 (by decide)
  have z6 : v 0 0 2 0 = 0 := H.sel 0 0 2 0 (by decide)
  have z7 : v 0 0 2 1 = 0 := H.sel 0 0 2 1 (by decide)
  have z8 : v 0 0 2 2 = 0 := H.sel 0 0 2 2 (by decide)
  have z9 : v 0 0 3 0 = 0 := H.sel 0 0 3 0 (by decide)
  have z10 : v 0 0 3 1 = 0 := H.sel 0 0 3 1 (by decide)
  have z11 : v 0 0 3 2 = 0 := H.sel 0 0 3 2 (by decide)
  have z12 : v 0 1 0 2 = 0 := H.sel 0 1 0 2 (by decide)
  have z13 : v 0 1 1 2 = 0 := H.sel 0 1 1 2 (by decide)
  have z14 : v 0 1 2 2 = 0 := H.sel 0 1 2 2 (by decide)
  have h15 : v 0 1 3 2 = v 0 1 2 3 := (H.p1 2 0 0 2).symm.trans ((H.p7 0 1 2 3).symm)
  have z16 : v 1 0 0 0 = 0 := H.sel 1 0 0 0 (by decide)
  have h17 : v 1 0 0 1 = v 0 0 0 0 := (H.p7 0 1 1 0).symm.trans ((H.p1 0 0 0 0).symm)
  have z18 : v 1 0 0 2 = 0 := H.sel 1 0 0 2 (by decide)
  have h19 : v 1 0 1 0 = v 0 0 0 0 := (H.p8 0 0 0 0).symm
  have z20 : v 1 0 1 1 = 0 := H.sel 1 0 1 1 (by decide)
  have z21 : v 1 0 1 2 = 0 := H.sel 1 0 1 2 (by decide)
  have z22 : v 1 0 2 0 = 0 := H.sel 1 0 2 0 (by decide)
  have z23 : v 1 0 2 1 = 0 := H.sel 1 0 2 1 (by decide)
  have z24 : v 1 0 2 2 = 0 := H.sel 1 0 2 2 (by decide)
  have z25 : v 1 0 3 0 = 0 := H.sel 1 0 3 0 (by decide)
  have z26 : v 1 0 3 1 = 0 := H.sel 1 0 3 1 (by decide)
  have h27 : v 1 0 3 2 = v 0 1 2 3 := (H.p1 1 0 3 2).trans ((H.p9 0 2 0 2).trans ((H.p1 0 1 2 3).symm))
  have z28 : v 1 1 0 2 = 0 := H.sel 1 1 0 2 (by decide)
  have z29 : v 1 1 1 2 = 0 := H.sel 1 1 1 2 (by decide)
  have h30 : v 1 1 2 2 = v 0 0 3 3 := (H.p1 3 1 0 2).symm.trans ((H.p7 0 0 3 3).symm)
  have z31 : v 1 1 3 2 = 0 := H.sel 1 1 3 2 (by decide)
  have z32 : v 2 0 0 0 = 0 := H.sel 2 0 0 0 (by decide)
  have z33 : v 2 0 0 1 = 0 := H.sel 2 0 0 1 (by decide)
  have h34 : v 2 0 0 2 = v 0 1 2 3 := (H.p7 0 1 2 3).symm
  have z35 : v 2 0 1 0 = 0 := H.sel 2 0 1 0 (by decide)
  have z36 : v 2 0 1 1 = 0 := H.sel 2 0 1 1 (by decide)
  have z37 : v 2 0 1 2 = 0 := H.sel 2 0 1 2 (by decide)
  have h38 : v 2 0 2 0 = v 0 1 2 3 := (H.p1 3 2 1 0).symm.trans ((H.p9 0 1 2 3).symm)
  have z39 : v 2 0 2 1 = 0 := H.sel 2 0 2 1 (by decide)
  have z40 : v 2 0 2 2 = 0 := H.sel 2 0 2 2 (by decide)
  have z41 : v 2 0 3 0 = 0 := H.sel 2 0 3 0 (by decide)
  have h42 : v 2 0 3 1 = v 0 0 3 3 := (H.p1 2 2 1 1).symm.trans ((H.p9 0 0 3 3).symm)
  have z43 : v 2 0 3 2 = 0 := H.sel 2 0 3 2 (by decide)
  have z44 : v 2 1 0 2 = 0 := H.sel 2 1 0 2 (by decide)
  have h45 : v 2 1 1 2 = v 0 1 2 3 := (H.p1 0 2 0 2).symm.trans ((H.p9 0 2 0 2).trans ((H.p1 0 1 2 3).symm))
  have z46 : v 2 1 2 2 = 0 := H.sel 2 1 2 2 (by decide)
  have z47 : v 2 1 3 2 = 0 := H.sel 2 1 3 2 (by decide)
  have z48 : v 3 0 0 0 = 0 := H.sel 3 0 0 0 (by decide)
  have z49 : v 3 0 0 1 = 0 := H.sel 3 0 0 1 (by decide)
  have z50 : v 3 0 0 2 = 0 := H.sel 3 0 0 2 (by decide)
  have z51 : v 3 0 1 0 = 0 := H.sel 3 0 1 0 (by decide)
  have z52 : v 3 0 1 1 = 0 := H.sel 3 0 1 1 (by decide)
  have z53 : v 3 0 1 2 = 0 := H.sel 3 0 1 2 (by decide)
  have z54 : v 3 0 2 0 = 0 := H.sel 3 0 2 0 (by decide)
  have z55 : v 3 0 2 1 = 0 := H.sel 3 0 2 1 (by decide)
  have z56 : v 3 0 2 2 = 0 := H.sel 3 0 2 2 (by decide)
  have h57 : v 3 0 3 0 = v 0 1 2 3 := (H.p9 2 1 2 1).symm.trans ((H.p1 2 1 2 1).trans ((H.p8 0 1 2 3).symm))
  have z58 : v 3 0 3 1 = 0 := H.sel 3 0 3 1 (by decide)
  have z59 : v 3 0 3 2 = 0 := H.sel 3 0 3 2 (by decide)
  have h60 : v 3 1 0 2 = v 0 0 3 3 := (H.p7 0 0 3 3).symm
  have z61 : v 3 1 1 2 = 0 := H.sel 3 1 1 2 (by decide)
  have z62 : v 3 1 2 2 = 0 := H.sel 3 1 2 2 (by decide)
  have z63 : v 3 1 3 2 = 0 := H.sel 3 1 3 2 (by decide)
  have key : t = (-2) := by
    linear_combination (1) * e0 + (-2) * e1 + (-2) * e2 + (1) * e3 + (2) * z1 + (2) * z2 + (-1) * z3 + (2) * z4 + (2) * z5 + (-1) * z6 + (2) * z7 + (2) * z8 + (-1) * z9 + (2) * z10 + (2) * z11 + (-1) * z12 + (-1) * z13 + (-1) * z14 + (-1) * h15 + (-1) * z16 + (2) * h17 + (2) * z18 + (-1) * h19 + (2) * z20 + (2) * z21 + (-1) * z22 + (2) * z23 + (2) * z24 + (-1) * z25 + (2) * z26 + (2) * h27 + (-1) * z28 + (-1) * z29 + (-1) * h30 + (-1) * z31 + (-1) * z32 + (2) * z33 + (2) * h34 + (-1) * z35 + (2) * z36 + (2) * z37 + (-1) * h38 + (2) * z39 + (2) * z40 + (-1) * z41 + (2) * h42 + (2) * z43 + (-1) * z44 + (-1) * h45 + (-1) * z46 + (-1) * z47 + (-1) * z48 + (2) * z49 + (2) * z50 + (-1) * z51 + (2) * z52 + (2) * z53 + (-1) * z54 + (2) * z55 + (2) * z56 + (-1) * h57 + (2) * z58 + (2) * z59 + (-1) * h60 + (-1) * z61 + (-1) * z62 + (-1) * z63
  rw [key] at ht
  norm_num at ht

/-- The branch `e = [2, 4, 2, 4]`, involution `[1, 0, 3, 2]` (`ε = -1`) is excluded by the
integrated identities alone, for any `t` with `6 * t ^ 2 + 24 * t - 1 = 0` (no positivity needed). -/
theorem lin_excluded_m_2424 {t : ℂ} (ht : 6 * t ^ 2 + 24 * t - 1 = 0)
    (v : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℂ) :
    ¬ NormSystem (n := 6) ![2, 4, 2, 4] ![1, 0, 3, 2] t v := by
  intro H
  have e0 := H.p4 0 0
  norm_num [Fin.sum_univ_four] at e0
  have e1 := H.p4 0 1
  norm_num [Fin.sum_univ_four] at e1
  have e2 := H.p4 0 2
  norm_num [Fin.sum_univ_four] at e2
  have e3 := H.p4 1 2
  norm_num [Fin.sum_univ_four] at e3
  have z1 : v 0 0 0 1 = 0 := H.sel 0 0 0 1 (by decide)
  have z3 : v 0 0 1 0 = 0 := H.sel 0 0 1 0 (by decide)
  have z4 : v 0 0 1 1 = 0 := H.sel 0 0 1 1 (by decide)
  have z5 : v 0 0 1 2 = 0 := H.sel 0 0 1 2 (by decide)
  have h6 : v 0 0 2 0 = v 0 0 0 2 := (H.p1 0 0 2 0).trans ((H.p9 0 1 1 2).symm.trans ((H.p1 0 0 0 2).symm))
  have z7 : v 0 0 2 1 = 0 := H.sel 0 0 2 1 (by decide)
  have z9 : v 0 0 3 0 = 0 := H.sel 0 0 3 0 (by decide)
  have z10 : v 0 0 3 1 = 0 := H.sel 0 0 3 1 (by decide)
  have z11 : v 0 0 3 2 = 0 := H.sel 0 0 3 2 (by decide)
  have z12 : v 0 1 0 2 = 0 := H.sel 0 1 0 2 (by decide)
  have h13 : v 0 1 1 2 = v 0 0 0 2 := (H.p1 0 0 0 2).symm
  have z14 : v 0 1 2 2 = 0 := H.sel 0 1 2 2 (by decide)
  have h15 : v 0 1 3 2 = v 0 1 2 3 := (H.p1 2 0 0 2).symm.trans ((H.p7 0 1 2 3).symm)
  have z16 : v 1 0 0 0 = 0 := H.sel 1 0 0 0 (by decide)
  have h17 : v 1 0 0 1 = v 0 0 0 0 := (H.p7 0 1 1 0).symm.trans ((H.p1 0 0 0 0).symm)
  have z18 : v 1 0 0 2 = 0 := H.sel 1 0 0 2 (by decide)
  have h19 : v 1 0 1 0 = v 0 0 0 0 := (H.p8 0 0 0 0).symm
  have z20 : v 1 0 1 1 = 0 := H.sel 1 0 1 1 (by decide)
  have h21 : v 1 0 1 2 = v 0 0 0 2 := (H.p1 1 0 1 2)
  have z22 : v 1 0 2 0 = 0 := H.sel 1 0 2 0 (by decide)
  have h23 : v 1 0 2 1 = v 0 0 0 2 := (H.p8 0 1 3 0).symm.trans ((H.p1 0 1 3 0).trans ((H.p8 0 0 0 2).symm))
  have z24 : v 1 0 2 2 = 0 := H.sel 1 0 2 2 (by decide)
  have h25 : v 1 0 3 0 = v 0 0 0 2 := (H.p1 1 0 3 0).trans ((H.p8 0 2 0 0).trans (H.p1 1 0 1 2))
  have z26 : v 1 0 3 1 = 0 := H.sel 1 0 3 1 (by decide)
  have h27 : v 1 0 3 2 = v 0 1 2 3 := (H.p1 1 0 3 2).trans ((H.p9 0 2 0 2).trans ((H.p1 0 1 2 3).symm))
  have z28 : v 1 1 0 2 = 0 := H.sel 1 1 0 2 (by decide)
  have z29 : v 1 1 1 2 = 0 := H.sel 1 1 1 2 (by decide)
  have z30 : v 1 1 2 2 = 0 := H.sel 1 1 2 2 (by decide)
  have z31 : v 1 1 3 2 = 0 := H.sel 1 1 3 2 (by decide)
  have h32 : v 2 0 0 0 = v 0 0 0 2 := (H.p1 1 2 1 0).symm.trans ((H.p8 0 0 0 2).symm)
  have z33 : v 2 0 0 1 = 0 := H.sel 2 0 0 1 (by decide)
  have h34 : v 2 0 0 2 = v 0 1 2 3 := (H.p7 0 1 2 3).symm
  have z35 : v 2 0 1 0 = 0 := H.sel 2 0 1 0 (by decide)
  have z36 : v 2 0 1 1 = 0 := H.sel 2 0 1 1 (by decide)
  have z37 : v 2 0 1 2 = 0 := H.sel 2 0 1 2 (by decide)
  have h38 : v 2 0 2 0 = v 0 1 2 3 := (H.p1 3 2 1 0).symm.trans ((H.p9 0 1 2 3).symm)
  have z39 : v 2 0 2 1 = 0 := H.sel 2 0 2 1 (by decide)
  have h40 : v 2 0 2 2 = v 0 2 2 2 := (H.p1 2 0 2 2).trans ((H.p9 0 3 3 2).trans ((H.p1 0 2 2 2).symm))
  have z41 : v 2 0 3 0 = 0 := H.sel 2 0 3 0 (by decide)
  have z42 : v 2 0 3 1 = 0 := H.sel 2 0 3 1 (by decide)
  have z43 : v 2 0 3 2 = 0 := H.sel 2 0 3 2 (by decide)
  have z44 : v 2 1 0 2 = 0 := H.sel 2 1 0 2 (by decide)
  have h45 : v 2 1 1 2 = v 0 1 2 3 := (H.p1 0 2 0 2).symm.trans ((H.p9 0 2 0 2).trans ((H.p1 0 1 2 3).symm))
  have z46 : v 2 1 2 2 = 0 := H.sel 2 1 2 2 (by decide)
  have h47 : v 2 1 3 2 = v 0 2 2 2 := (H.p1 2 1 3 2).trans ((H.p8 0 2 2 2).symm)
  have z48 : v 3 0 0 0 = 0 := H.sel 3 0 0 0 (by decide)
  have h49 : v 3 0 0 1 = v 0 0 0 2 := (H.p1 1 3 1 1).symm.trans ((H.p9 0 0 0 2).symm)
  have z50 : v 3 0 0 2 = 0 := H.sel 3 0 0 2 (by decide)
  have h51 : v 3 0 1 0 = v 0 0 0 2 := (H.p1 0 3 1 0).symm.trans ((H.p9 0 1 1 2).symm.trans ((H.p1 0 0 0 2).symm))
  have z52 : v 3 0 1 1 = 0 := H.sel 3 0 1 1 (by decide)
  have h53 : v 3 0 1 2 = v 0 0 2 2 := (H.p1 3 0 1 2)
  have z54 : v 3 0 2 0 = 0 := H.sel 3 0 2 0 (by decide)
  have h55 : v 3 0 2 1 = v 0 0 2 2 := (H.p1 3 3 1 1).symm.trans ((H.p9 0 0 2 2).symm)
  have z56 : v 3 0 2 2 = 0 := H.sel 3 0 2 2 (by decide)
  have h57 : v 3 0 3 0 = v 0 1 2 3 := (H.p9 2 1 2 1).symm.trans ((H.p1 2 1 2 1).trans ((H.p8 0 1 2 3).symm))
  have z58 : v 3 0 3 1 = 0 := H.sel 3 0 3 1 (by decide)
  have h59 : v 3 0 3 2 = v 0 2 2 2 := (H.p1 3 0 3 2)
  have z60 : v 3 1 0 2 = 0 := H.sel 3 1 0 2 (by decide)
  have z61 : v 3 1 1 2 = 0 := H.sel 3 1 1 2 (by decide)
  have z62 : v 3 1 2 2 = 0 := H.sel 3 1 2 2 (by decide)
  have z63 : v 3 1 3 2 = 0 := H.sel 3 1 3 2 (by decide)
  have key : t = (-2) := by
    linear_combination (1) * e0 + (-2) * e1 + (1) * e2 + (-2) * e3 + (2) * z1 + (-1) * z3 + (2) * z4 + (-1) * z5 + (-1) * h6 + (2) * z7 + (-1) * z9 + (2) * z10 + (-1) * z11 + (2) * z12 + (2) * h13 + (2) * z14 + (2) * h15 + (-1) * z16 + (2) * h17 + (-1) * z18 + (-1) * h19 + (2) * z20 + (-1) * h21 + (-1) * z22 + (2) * h23 + (-1) * z24 + (-1) * h25 + (2) * z26 + (-1) * h27 + (2) * z28 + (2) * z29 + (2) * z30 + (2) * z31 + (-1) * h32 + (2) * z33 + (-1) * h34 + (-1) * z35 + (2) * z36 + (-1) * z37 + (-1) * h38 + (2) * z39 + (-1) * h40 + (-1) * z41 + (2) * z42 + (-1) * z43 + (2) * z44 + (2) * h45 + (2) * z46 + (2) * h47 + (-1) * z48 + (2) * h49 + (-1) * z50 + (-1) * h51 + (2) * z52 + (-1) * h53 + (-1) * z54 + (2) * h55 + (-1) * z56 + (-1) * h57 + (2) * z58 + (-1) * h59 + (2) * z60 + (2) * z61 + (2) * z62 + (2) * z63
  rw [key] at ht
  norm_num at ht

/-- The branch `e = [2, 4, 3, 3]`, involution `[1, 0, 3, 2]` (`ε = -1`) is excluded by the
integrated identities alone, for any `t` with `6 * t ^ 2 + 24 * t - 1 = 0` (no positivity needed). -/
theorem lin_excluded_m_2433 {t : ℂ} (ht : 6 * t ^ 2 + 24 * t - 1 = 0)
    (v : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℂ) :
    ¬ NormSystem (n := 6) ![2, 4, 3, 3] ![1, 0, 3, 2] t v := by
  intro H
  have e0 := H.p4 0 0
  norm_num [Fin.sum_univ_four] at e0
  have e1 := H.p4 0 1
  norm_num [Fin.sum_univ_four] at e1
  have e2 := H.p4 1 2
  norm_num [Fin.sum_univ_four] at e2
  have z1 : v 0 0 0 1 = 0 := H.sel 0 0 0 1 (by decide)
  have z2 : v 0 0 1 0 = 0 := H.sel 0 0 1 0 (by decide)
  have z3 : v 0 0 1 1 = 0 := H.sel 0 0 1 1 (by decide)
  have z4 : v 0 0 2 0 = 0 := H.sel 0 0 2 0 (by decide)
  have z5 : v 0 0 2 1 = 0 := H.sel 0 0 2 1 (by decide)
  have z6 : v 0 0 3 0 = 0 := H.sel 0 0 3 0 (by decide)
  have z7 : v 0 0 3 1 = 0 := H.sel 0 0 3 1 (by decide)
  have z8 : v 0 1 0 2 = 0 := H.sel 0 1 0 2 (by decide)
  have z9 : v 0 1 1 2 = 0 := H.sel 0 1 1 2 (by decide)
  have h11 : v 0 1 3 2 = v 0 1 2 3 := (H.p1 2 0 0 2).symm.trans ((H.p7 0 1 2 3).symm)
  have z12 : v 1 0 0 0 = 0 := H.sel 1 0 0 0 (by decide)
  have h13 : v 1 0 0 1 = v 0 0 0 0 := (H.p7 0 1 1 0).symm.trans ((H.p1 0 0 0 0).symm)
  have h14 : v 1 0 1 0 = v 0 0 0 0 := (H.p8 0 0 0 0).symm
  have z15 : v 1 0 1 1 = 0 := H.sel 1 0 1 1 (by decide)
  have z16 : v 1 0 2 0 = 0 := H.sel 1 0 2 0 (by decide)
  have z17 : v 1 0 2 1 = 0 := H.sel 1 0 2 1 (by decide)
  have z18 : v 1 0 3 0 = 0 := H.sel 1 0 3 0 (by decide)
  have z19 : v 1 0 3 1 = 0 := H.sel 1 0 3 1 (by decide)
  have z20 : v 1 1 0 2 = 0 := H.sel 1 1 0 2 (by decide)
  have z21 : v 1 1 1 2 = 0 := H.sel 1 1 1 2 (by decide)
  have z22 : v 1 1 2 2 = 0 := H.sel 1 1 2 2 (by decide)
  have z23 : v 1 1 3 2 = 0 := H.sel 1 1 3 2 (by decide)
  have z24 : v 2 0 0 0 = 0 := H.sel 2 0 0 0 (by decide)
  have z25 : v 2 0 0 1 = 0 := H.sel 2 0 0 1 (by decide)
  have z26 : v 2 0 1 0 = 0 := H.sel 2 0 1 0 (by decide)
  have z27 : v 2 0 1 1 = 0 := H.sel 2 0 1 1 (by decide)
  have h28 : v 2 0 2 0 = v 0 1 2 3 := (H.p1 3 2 1 0).symm.trans ((H.p9 0 1 2 3).symm)
  have z29 : v 2 0 2 1 = 0 := H.sel 2 0 2 1 (by decide)
  have h30 : v 2 0 3 0 = v 0 1 2 2 := (H.p9 2 0 3 0).trans ((H.p1 2 1 3 1).trans ((H.p8 0 1 2 2).symm))
  have z31 : v 2 0 3 1 = 0 := H.sel 2 0 3 1 (by decide)
  have z32 : v 2 1 0 2 = 0 := H.sel 2 1 0 2 (by decide)
  have h33 : v 2 1 1 2 = v 0 1 2 3 := (H.p1 0 2 0 2).symm.trans ((H.p9 0 2 0 2).trans ((H.p1 0 1 2 3).symm))
  have z34 : v 2 1 2 2 = 0 := H.sel 2 1 2 2 (by decide)
  have z35 : v 2 1 3 2 = 0 := H.sel 2 1 3 2 (by decide)
  have z36 : v 3 0 0 0 = 0 := H.sel 3 0 0 0 (by decide)
  have z37 : v 3 0 0 1 = 0 := H.sel 3 0 0 1 (by decide)
  have z38 : v 3 0 1 0 = 0 := H.sel 3 0 1 0 (by decide)
  have z39 : v 3 0 1 1 = 0 := H.sel 3 0 1 1 (by decide)
  have h40 : v 3 0 2 0 = v 0 1 2 2 := (H.p1 3 3 1 0).symm.trans ((H.p9 0 1 2 2).symm)
  have z41 : v 3 0 2 1 = 0 := H.sel 3 0 2 1 (by decide)
  have h42 : v 3 0 3 0 = v 0 1 2 3 := (H.p9 2 1 2 1).symm.trans ((H.p1 2 1 2 1).trans ((H.p8 0 1 2 3).symm))
  have z43 : v 3 0 3 1 = 0 := H.sel 3 0 3 1 (by decide)
  have z44 : v 3 1 0 2 = 0 := H.sel 3 1 0 2 (by decide)
  have h45 : v 3 1 1 2 = v 0 1 2 2 := (H.p1 0 3 0 2).symm.trans ((H.p9 0 3 0 2).trans ((H.p1 0 1 2 2).symm))
  have z46 : v 3 1 2 2 = 0 := H.sel 3 1 2 2 (by decide)
  have z47 : v 3 1 3 2 = 0 := H.sel 3 1 3 2 (by decide)
  have key : t = (-2) := by
    linear_combination (1) * e0 + (-2) * e1 + (-1) * e2 + (2) * z1 + (-1) * z2 + (2) * z3 + (-1) * z4 + (2) * z5 + (-1) * z6 + (2) * z7 + (1) * z8 + (1) * z9 + (1) * h11 + (-1) * z12 + (2) * h13 + (-1) * h14 + (2) * z15 + (-1) * z16 + (2) * z17 + (-1) * z18 + (2) * z19 + (1) * z20 + (1) * z21 + (1) * z22 + (1) * z23 + (-1) * z24 + (2) * z25 + (-1) * z26 + (2) * z27 + (-1) * h28 + (2) * z29 + (-1) * h30 + (2) * z31 + (1) * z32 + (1) * h33 + (1) * z34 + (1) * z35 + (-1) * z36 + (2) * z37 + (-1) * z38 + (2) * z39 + (-1) * h40 + (2) * z41 + (-1) * h42 + (2) * z43 + (1) * z44 + (1) * h45 + (1) * z46 + (1) * z47
  rw [key] at ht
  norm_num at ht

end AutoTQFT.IntegratedBranch
