import IntegratedBranch

/-!
# `Z/6 + 24`: character branches excluded only with positivity (C* setting)

See `IntegratedBranch.lean` for the system `NormSystem` and the summary of results.
-/

namespace AutoTQFT.IntegratedBranch

/-- The branch `e = [0, 0, 0, 3]`, involution `[0, 1, 2, 3]` (`ε = +1`) has no non-negative
solution of the integrated identities (C* setting) for `t = 1/d`, `6 * t ^ 2 + 24 * t - 1 = 0`, `t > 0`. -/
theorem pos_excluded_p_0003 {t : ℝ} (ht : 6 * t ^ 2 + 24 * t - 1 = 0) (htpos : 0 < t)
    (v : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ) (hv : ∀ r s t' u, 0 ≤ v r s t' u) :
    ¬ NormSystem (n := 6) ![0, 0, 0, 3] ![0, 1, 2, 3] t v := by
  intro H
  have htlo : ((206207/5000000) : ℝ) < t := by nlinarith
  have hthi : t < ((82483/2000000) : ℝ) := by nlinarith
  have e0 := H.p4 0 0
  norm_num [Fin.sum_univ_four] at e0
  have e1 := H.p4 0 1
  norm_num [Fin.sum_univ_four] at e1
  have e2 := H.p4 0 2
  norm_num [Fin.sum_univ_four] at e2
  have e3 := H.p4 0 3
  norm_num [Fin.sum_univ_four] at e3
  have e4 := H.p4 1 0
  norm_num [Fin.sum_univ_four] at e4
  have e5 := H.p4 1 1
  norm_num [Fin.sum_univ_four] at e5
  have e6 := H.p4 1 2
  norm_num [Fin.sum_univ_four] at e6
  have e7 := H.p4 1 3
  norm_num [Fin.sum_univ_four] at e7
  have e8 := H.p4 2 0
  norm_num [Fin.sum_univ_four] at e8
  have e9 := H.p4 2 1
  norm_num [Fin.sum_univ_four] at e9
  have e10 := H.p4 2 2
  norm_num [Fin.sum_univ_four] at e10
  have e11 := H.p4 2 3
  norm_num [Fin.sum_univ_four] at e11
  have e12 := H.p4 3 0
  norm_num [Fin.sum_univ_four] at e12
  have e13 := H.p4 3 1
  norm_num [Fin.sum_univ_four] at e13
  have e14 := H.p4 3 2
  norm_num [Fin.sum_univ_four] at e14
  have e15 := H.p4 3 3
  norm_num [Fin.sum_univ_four] at e15
  have e16 := H.p5 0 0
  norm_num [Fin.sum_univ_four] at e16
  have e17 := H.p5 0 1
  norm_num [Fin.sum_univ_four] at e17
  have e18 := H.p5 0 2
  norm_num [Fin.sum_univ_four] at e18
  have e19 := H.p5 0 3
  norm_num [Fin.sum_univ_four] at e19
  have e20 := H.p5 1 0
  norm_num [Fin.sum_univ_four] at e20
  have e21 := H.p5 1 1
  norm_num [Fin.sum_univ_four] at e21
  have e22 := H.p5 1 2
  norm_num [Fin.sum_univ_four] at e22
  have e23 := H.p5 1 3
  norm_num [Fin.sum_univ_four] at e23
  have e24 := H.p5 2 0
  norm_num [Fin.sum_univ_four] at e24
  have e25 := H.p5 2 1
  norm_num [Fin.sum_univ_four] at e25
  have e26 := H.p5 2 2
  norm_num [Fin.sum_univ_four] at e26
  have e27 := H.p5 2 3
  norm_num [Fin.sum_univ_four] at e27
  have e28 := H.p5 3 0
  norm_num [Fin.sum_univ_four] at e28
  have e29 := H.p5 3 1
  norm_num [Fin.sum_univ_four] at e29
  have e30 := H.p5 3 2
  norm_num [Fin.sum_univ_four] at e30
  have e31 := H.p5 3 3
  norm_num [Fin.sum_univ_four] at e31
  have z3 : v 0 0 0 3 = 0 := H.sel 0 0 0 3 (by decide)
  have z7 : v 0 0 1 3 = 0 := H.sel 0 0 1 3 (by decide)
  have h9 : v 0 0 2 1 = v 0 0 1 2 := (H.p1 0 0 2 1).trans ((H.p8 0 1 0 2).symm.trans ((H.p1 0 0 1 2).symm))
  have z11 : v 0 0 2 3 = 0 := H.sel 0 0 2 3 (by decide)
  have z13 : v 0 0 3 1 = 0 := H.sel 0 0 3 1 (by decide)
  have z14 : v 0 0 3 2 = 0 := H.sel 0 0 3 2 (by decide)
  have h16 : v 0 1 0 0 = v 0 0 0 1 := (H.p8 0 0 0 1).symm
  have h18 : v 0 1 0 2 = v 0 0 1 2 := (H.p1 0 0 1 2).symm
  have z19 : v 0 1 0 3 = 0 := H.sel 0 1 0 3 (by decide)
  have h20 : v 0 1 1 0 = v 0 0 1 1 := (H.p8 0 0 1 1).symm
  have z23 : v 0 1 1 3 = 0 := H.sel 0 1 1 3 (by decide)
  have h24 : v 0 1 2 0 = v 0 0 1 2 := (H.p1 0 1 2 0).trans ((H.p9 0 0 1 2).symm)
  have z27 : v 0 1 2 3 = 0 := H.sel 0 1 2 3 (by decide)
  have z28 : v 0 1 3 0 = 0 := H.sel 0 1 3 0 (by decide)
  have z30 : v 0 1 3 2 = 0 := H.sel 0 1 3 2 (by decide)
  have h32 : v 0 2 0 0 = v 0 0 0 2 := (H.p8 0 0 0 2).symm
  have h33 : v 0 2 0 1 = v 0 0 1 2 := (H.p8 0 1 0 2).symm.trans ((H.p1 0 0 1 2).symm)
  have z35 : v 0 2 0 3 = 0 := H.sel 0 2 0 3 (by decide)
  have h36 : v 0 2 1 0 = v 0 0 1 2 := (H.p8 0 0 1 2).symm
  have h37 : v 0 2 1 1 = v 0 1 1 2 := (H.p8 0 1 1 2).symm
  have z39 : v 0 2 1 3 = 0 := H.sel 0 2 1 3 (by decide)
  have h40 : v 0 2 2 0 = v 0 0 2 2 := (H.p8 0 0 2 2).symm
  have h41 : v 0 2 2 1 = v 0 1 2 2 := (H.p8 0 1 2 2).symm
  have z43 : v 0 2 2 3 = 0 := H.sel 0 2 2 3 (by decide)
  have z44 : v 0 2 3 0 = 0 := H.sel 0 2 3 0 (by decide)
  have z45 : v 0 2 3 1 = 0 := H.sel 0 2 3 1 (by decide)
  have z48 : v 0 3 0 0 = 0 := H.sel 0 3 0 0 (by decide)
  have z49 : v 0 3 0 1 = 0 := H.sel 0 3 0 1 (by decide)
  have z50 : v 0 3 0 2 = 0 := H.sel 0 3 0 2 (by decide)
  have h51 : v 0 3 0 3 = v 0 0 3 3 := (H.p1 0 0 3 3).symm
  have z52 : v 0 3 1 0 = 0 := H.sel 0 3 1 0 (by decide)
  have z53 : v 0 3 1 1 = 0 := H.sel 0 3 1 1 (by decide)
  have z54 : v 0 3 1 2 = 0 := H.sel 0 3 1 2 (by decide)
  have h55 : v 0 3 1 3 = v 0 1 3 3 := (H.p7 0 3 1 3).trans ((H.p1 0 1 3 3).symm)
  have z56 : v 0 3 2 0 = 0 := H.sel 0 3 2 0 (by decide)
  have z57 : v 0 3 2 1 = 0 := H.sel 0 3 2 1 (by decide)
  have z58 : v 0 3 2 2 = 0 := H.sel 0 3 2 2 (by decide)
  have h59 : v 0 3 2 3 = v 0 2 3 3 := (H.p7 0 3 2 3).trans ((H.p1 0 2 3 3).symm)
  have h60 : v 0 3 3 0 = v 0 0 3 3 := (H.p8 0 0 3 3).symm
  have h61 : v 0 3 3 1 = v 0 1 3 3 := (H.p8 0 1 3 3).symm
  have h62 : v 0 3 3 2 = v 0 2 3 3 := (H.p8 0 2 3 3).symm
  have z63 : v 0 3 3 3 = 0 := H.sel 0 3 3 3 (by decide)
  have h65 : v 1 0 0 1 = v 0 0 1 1 := (H.p7 0 0 1 1).symm
  have h66 : v 1 0 0 2 = v 0 0 1 2 := (H.p7 0 0 1 2).symm
  have z67 : v 1 0 0 3 = 0 := H.sel 1 0 0 3 (by decide)
  have h69 : v 1 0 1 1 = v 0 1 1 1 := (H.p1 1 0 1 1)
  have h70 : v 1 0 1 2 = v 0 1 1 2 := (H.p1 1 0 1 2)
  have z71 : v 1 0 1 3 = 0 := H.sel 1 0 1 3 (by decide)
  have h73 : v 1 0 2 1 = v 0 1 1 2 := (H.p1 1 0 2 1).trans ((H.p8 0 1 1 2).symm)
  have h74 : v 1 0 2 2 = v 0 1 2 2 := (H.p1 2 1 0 2).symm.trans ((H.p7 0 1 2 2).symm)
  have z75 : v 1 0 2 3 = 0 := H.sel 1 0 2 3 (by decide)
  have z77 : v 1 0 3 1 = 0 := H.sel 1 0 3 1 (by decide)
  have z78 : v 1 0 3 2 = 0 := H.sel 1 0 3 2 (by decide)
  have h79 : v 1 0 3 3 = v 0 1 3 3 := (H.p1 3 1 0 3).symm.trans ((H.p7 0 1 3 3).symm)
  have h80 : v 1 1 0 0 = v 0 0 1 1 := (H.p9 0 0 1 1).symm
  have h82 : v 1 1 0 2 = v 0 1 1 2 := (H.p1 0 1 1 2).symm
  have z83 : v 1 1 0 3 = 0 := H.sel 1 1 0 3 (by decide)
  have h84 : v 1 1 1 0 = v 0 1 1 1 := (H.p8 1 0 1 1).symm.trans (H.p1 1 0 1 1)
  have z87 : v 1 1 1 3 = 0 := H.sel 1 1 1 3 (by decide)
  have h88 : v 1 1 2 0 = v 0 1 1 2 := (H.p8 1 0 2 1).symm.trans ((H.p1 1 0 2 1).trans ((H.p8 0 1 1 2).symm))
  have z91 : v 1 1 2 3 = 0 := H.sel 1 1 2 3 (by decide)
  have z92 : v 1 1 3 0 = 0 := H.sel 1 1 3 0 (by decide)
  have z94 : v 1 1 3 2 = 0 := H.sel 1 1 3 2 (by decide)
  have h96 : v 1 2 0 0 = v 0 0 1 2 := (H.p9 0 0 1 2).symm
  have h97 : v 1 2 0 1 = v 0 1 1 2 := (H.p9 0 1 1 2).symm
  have z99 : v 1 2 0 3 = 0 := H.sel 1 2 0 3 (by decide)
  have h100 : v 1 2 1 0 = v 0 1 1 2 := (H.p8 1 0 1 2).symm.trans (H.p1 1 0 1 2)
  have h101 : v 1 2 1 1 = v 1 1 1 2 := (H.p8 1 1 1 2).symm
  have z103 : v 1 2 1 3 = 0 := H.sel 1 2 1 3 (by decide)
  have h104 : v 1 2 2 0 = v 0 1 2 2 := (H.p9 1 2 2 0).trans (H.p1 2 0 1 2)
  have h105 : v 1 2 2 1 = v 1 1 2 2 := (H.p8 1 1 2 2).symm
  have z107 : v 1 2 2 3 = 0 := H.sel 1 2 2 3 (by decide)
  have z108 : v 1 2 3 0 = 0 := H.sel 1 2 3 0 (by decide)
  have z109 : v 1 2 3 1 = 0 := H.sel 1 2 3 1 (by decide)
  have z112 : v 1 3 0 0 = 0 := H.sel 1 3 0 0 (by decide)
  have z113 : v 1 3 0 1 = 0 := H.sel 1 3 0 1 (by decide)
  have z114 : v 1 3 0 2 = 0 := H.sel 1 3 0 2 (by decide)
  have h115 : v 1 3 0 3 = v 0 1 3 3 := (H.p1 0 1 3 3).symm
  have z116 : v 1 3 1 0 = 0 := H.sel 1 3 1 0 (by decide)
  have z117 : v 1 3 1 1 = 0 := H.sel 1 3 1 1 (by decide)
  have z118 : v 1 3 1 2 = 0 := H.sel 1 3 1 2 (by decide)
  have h119 : v 1 3 1 3 = v 1 1 3 3 := (H.p1 1 1 3 3).symm
  have z120 : v 1 3 2 0 = 0 := H.sel 1 3 2 0 (by decide)
  have z121 : v 1 3 2 1 = 0 := H.sel 1 3 2 1 (by decide)
  have z122 : v 1 3 2 2 = 0 := H.sel 1 3 2 2 (by decide)
  have h123 : v 1 3 2 3 = v 1 2 3 3 := (H.p7 1 3 2 3).trans ((H.p1 1 2 3 3).symm)
  have h124 : v 1 3 3 0 = v 0 1 3 3 := (H.p9 1 3 3 0).trans (H.p1 3 0 1 3)
  have h125 : v 1 3 3 1 = v 1 1 3 3 := (H.p8 1 1 3 3).symm
  have h126 : v 1 3 3 2 = v 1 2 3 3 := (H.p8 1 2 3 3).symm
  have z127 : v 1 3 3 3 = 0 := H.sel 1 3 3 3 (by decide)
  have h129 : v 2 0 0 1 = v 0 0 1 2 := (H.p1 0 2 0 1).symm.trans ((H.p8 0 1 0 2).symm.trans ((H.p1 0 0 1 2).symm))
  have h130 : v 2 0 0 2 = v 0 0 2 2 := (H.p7 0 0 2 2).symm
  have z131 : v 2 0 0 3 = 0 := H.sel 2 0 0 3 (by decide)
  have h133 : v 2 0 1 1 = v 0 1 1 2 := (H.p1 1 2 0 1).symm.trans ((H.p9 0 1 1 2).symm)
  have h134 : v 2 0 1 2 = v 0 1 2 2 := (H.p1 2 0 1 2)
  have z135 : v 2 0 1 3 = 0 := H.sel 2 0 1 3 (by decide)
  have h137 : v 2 0 2 1 = v 0 1 2 2 := (H.p1 2 0 2 1).trans ((H.p8 0 1 2 2).symm)
  have h138 : v 2 0 2 2 = v 0 2 2 2 := (H.p1 2 0 2 2)
  have z139 : v 2 0 2 3 = 0 := H.sel 2 0 2 3 (by decide)
  have z141 : v 2 0 3 1 = 0 := H.sel 2 0 3 1 (by decide)
  have z142 : v 2 0 3 2 = 0 := H.sel 2 0 3 2 (by decide)
  have h143 : v 2 0 3 3 = v 0 2 3 3 := (H.p1 3 2 0 3).symm.trans ((H.p7 0 2 3 3).symm)
  have h144 : v 2 1 0 0 = v 0 0 1 2 := (H.p1 0 2 1 0).symm.trans ((H.p8 0 0 1 2).symm)
  have h146 : v 2 1 0 2 = v 0 1 2 2 := (H.p7 0 1 2 2).symm
  have z147 : v 2 1 0 3 = 0 := H.sel 2 1 0 3 (by decide)
  have h148 : v 2 1 1 0 = v 0 1 1 2 := (H.p9 1 0 2 1).symm.trans ((H.p1 1 0 2 1).trans ((H.p8 0 1 1 2).symm))
  have h150 : v 2 1 1 2 = v 1 1 2 2 := (H.p7 1 1 2 2).symm
  have z151 : v 2 1 1 3 = 0 := H.sel 2 1 1 3 (by decide)
  have h152 : v 2 1 2 0 = v 0 1 2 2 := (H.p8 2 0 2 1).symm.trans ((H.p1 2 0 2 1).trans ((H.p8 0 1 2 2).symm))
  have h154 : v 2 1 2 2 = v 1 2 2 2 := (H.p1 2 1 2 2)
  have z155 : v 2 1 2 3 = 0 := H.sel 2 1 2 3 (by decide)
  have z156 : v 2 1 3 0 = 0 := H.sel 2 1 3 0 (by decide)
  have z158 : v 2 1 3 2 = 0 := H.sel 2 1 3 2 (by decide)
  have h159 : v 2 1 3 3 = v 1 2 3 3 := (H.p1 3 2 1 3).symm.trans ((H.p7 1 2 3 3).symm)
  have h160 : v 2 2 0 0 = v 0 0 2 2 := (H.p9 0 0 2 2).symm
  have h161 : v 2 2 0 1 = v 0 1 2 2 := (H.p9 0 1 2 2).symm
  have z163 : v 2 2 0 3 = 0 := H.sel 2 2 0 3 (by decide)
  have h164 : v 2 2 1 0 = v 0 1 2 2 := (H.p8 2 0 1 2).symm.trans (H.p1 2 0 1 2)
  have h165 : v 2 2 1 1 = v 1 1 2 2 := (H.p9 1 1 2 2).symm
  have z167 : v 2 2 1 3 = 0 := H.sel 2 2 1 3 (by decide)
  have h168 : v 2 2 2 0 = v 0 2 2 2 := (H.p8 2 0 2 2).symm.trans (H.p1 2 0 2 2)
  have h169 : v 2 2 2 1 = v 1 2 2 2 := (H.p8 2 1 2 2).symm.trans (H.p1 2 1 2 2)
  have z171 : v 2 2 2 3 = 0 := H.sel 2 2 2 3 (by decide)
  have z172 : v 2 2 3 0 = 0 := H.sel 2 2 3 0 (by decide)
  have z173 : v 2 2 3 1 = 0 := H.sel 2 2 3 1 (by decide)
  have z176 : v 2 3 0 0 = 0 := H.sel 2 3 0 0 (by decide)
  have z177 : v 2 3 0 1 = 0 := H.sel 2 3 0 1 (by decide)
  have z178 : v 2 3 0 2 = 0 := H.sel 2 3 0 2 (by decide)
  have h179 : v 2 3 0 3 = v 0 2 3 3 := (H.p1 0 2 3 3).symm
  have z180 : v 2 3 1 0 = 0 := H.sel 2 3 1 0 (by decide)
  have z181 : v 2 3 1 1 = 0 := H.sel 2 3 1 1 (by decide)
  have z182 : v 2 3 1 2 = 0 := H.sel 2 3 1 2 (by decide)
  have h183 : v 2 3 1 3 = v 1 2 3 3 := (H.p1 1 2 3 3).symm
  have z184 : v 2 3 2 0 = 0 := H.sel 2 3 2 0 (by decide)
  have z185 : v 2 3 2 1 = 0 := H.sel 2 3 2 1 (by decide)
  have z186 : v 2 3 2 2 = 0 := H.sel 2 3 2 2 (by decide)
  have h187 : v 2 3 2 3 = v 2 2 3 3 := (H.p1 2 2 3 3).symm
  have h188 : v 2 3 3 0 = v 0 2 3 3 := (H.p9 2 3 3 0).trans (H.p1 3 0 2 3)
  have h189 : v 2 3 3 1 = v 1 2 3 3 := (H.p9 2 3 3 1).trans (H.p1 3 1 2 3)
  have h190 : v 2 3 3 2 = v 2 2 3 3 := (H.p8 2 2 3 3).symm
  have z191 : v 2 3 3 3 = 0 := H.sel 2 3 3 3 (by decide)
  have z193 : v 3 0 0 1 = 0 := H.sel 3 0 0 1 (by decide)
  have z194 : v 3 0 0 2 = 0 := H.sel 3 0 0 2 (by decide)
  have h195 : v 3 0 0 3 = v 0 0 3 3 := (H.p7 0 0 3 3).symm
  have z197 : v 3 0 1 1 = 0 := H.sel 3 0 1 1 (by decide)
  have z198 : v 3 0 1 2 = 0 := H.sel 3 0 1 2 (by decide)
  have h199 : v 3 0 1 3 = v 0 1 3 3 := (H.p1 3 0 1 3)
  have z201 : v 3 0 2 1 = 0 := H.sel 3 0 2 1 (by decide)
  have z202 : v 3 0 2 2 = 0 := H.sel 3 0 2 2 (by decide)
  have h203 : v 3 0 2 3 = v 0 2 3 3 := (H.p1 3 0 2 3)
  have h205 : v 3 0 3 1 = v 0 1 3 3 := (H.p1 3 0 3 1).trans ((H.p8 0 1 3 3).symm)
  have h206 : v 3 0 3 2 = v 0 2 3 3 := (H.p1 3 0 3 2).trans ((H.p8 0 2 3 3).symm)
  have z207 : v 3 0 3 3 = 0 := H.sel 3 0 3 3 (by decide)
  have z208 : v 3 1 0 0 = 0 := H.sel 3 1 0 0 (by decide)
  have z210 : v 3 1 0 2 = 0 := H.sel 3 1 0 2 (by decide)
  have h211 : v 3 1 0 3 = v 0 1 3 3 := (H.p7 0 1 3 3).symm
  have z212 : v 3 1 1 0 = 0 := H.sel 3 1 1 0 (by decide)
  have z214 : v 3 1 1 2 = 0 := H.sel 3 1 1 2 (by decide)
  have h215 : v 3 1 1 3 = v 1 1 3 3 := (H.p7 1 1 3 3).symm
  have z216 : v 3 1 2 0 = 0 := H.sel 3 1 2 0 (by decide)
  have z218 : v 3 1 2 2 = 0 := H.sel 3 1 2 2 (by decide)
  have h219 : v 3 1 2 3 = v 1 2 3 3 := (H.p1 3 1 2 3)
  have h220 : v 3 1 3 0 = v 0 1 3 3 := (H.p8 3 0 3 1).symm.trans ((H.p1 3 0 3 1).trans ((H.p8 0 1 3 3).symm))
  have h222 : v 3 1 3 2 = v 1 2 3 3 := (H.p1 3 1 3 2).trans ((H.p8 1 2 3 3).symm)
  have z223 : v 3 1 3 3 = 0 := H.sel 3 1 3 3 (by decide)
  have z224 : v 3 2 0 0 = 0 := H.sel 3 2 0 0 (by decide)
  have z225 : v 3 2 0 1 = 0 := H.sel 3 2 0 1 (by decide)
  have h227 : v 3 2 0 3 = v 0 2 3 3 := (H.p7 0 2 3 3).symm
  have z228 : v 3 2 1 0 = 0 := H.sel 3 2 1 0 (by decide)
  have z229 : v 3 2 1 1 = 0 := H.sel 3 2 1 1 (by decide)
  have h231 : v 3 2 1 3 = v 1 2 3 3 := (H.p7 1 2 3 3).symm
  have z232 : v 3 2 2 0 = 0 := H.sel 3 2 2 0 (by decide)
  have z233 : v 3 2 2 1 = 0 := H.sel 3 2 2 1 (by decide)
  have h235 : v 3 2 2 3 = v 2 2 3 3 := (H.p7 2 2 3 3).symm
  have h236 : v 3 2 3 0 = v 0 2 3 3 := (H.p8 3 0 3 2).symm.trans ((H.p1 3 0 3 2).trans ((H.p8 0 2 3 3).symm))
  have h237 : v 3 2 3 1 = v 1 2 3 3 := (H.p8 3 1 3 2).symm.trans ((H.p1 3 1 3 2).trans ((H.p8 1 2 3 3).symm))
  have z239 : v 3 2 3 3 = 0 := H.sel 3 2 3 3 (by decide)
  have h240 : v 3 3 0 0 = v 0 0 3 3 := (H.p9 0 0 3 3).symm
  have h241 : v 3 3 0 1 = v 0 1 3 3 := (H.p9 0 1 3 3).symm
  have h242 : v 3 3 0 2 = v 0 2 3 3 := (H.p9 0 2 3 3).symm
  have z243 : v 3 3 0 3 = 0 := H.sel 3 3 0 3 (by decide)
  have h244 : v 3 3 1 0 = v 0 1 3 3 := (H.p8 3 0 1 3).symm.trans (H.p1 3 0 1 3)
  have h245 : v 3 3 1 1 = v 1 1 3 3 := (H.p9 1 1 3 3).symm
  have h246 : v 3 3 1 2 = v 1 2 3 3 := (H.p9 1 2 3 3).symm
  have z247 : v 3 3 1 3 = 0 := H.sel 3 3 1 3 (by decide)
  have h248 : v 3 3 2 0 = v 0 2 3 3 := (H.p8 3 0 2 3).symm.trans (H.p1 3 0 2 3)
  have h249 : v 3 3 2 1 = v 1 2 3 3 := (H.p8 3 1 2 3).symm.trans (H.p1 3 1 2 3)
  have h250 : v 3 3 2 2 = v 2 2 3 3 := (H.p9 2 2 3 3).symm
  have z251 : v 3 3 2 3 = 0 := H.sel 3 3 2 3 (by decide)
  have z252 : v 3 3 3 0 = 0 := H.sel 3 3 3 0 (by decide)
  have z253 : v 3 3 3 1 = 0 := H.sel 3 3 3 1 (by decide)
  have z254 : v 3 3 3 2 = 0 := H.sel 3 3 3 2 (by decide)
  have key : (8) * v 3 3 3 3 = (-4) + (-8) * t := by
    linear_combination (1) * e0 + (3) * e1 + (3) * e2 + (-1) * e3 + (-1) * e4 + (1) * e5 + (3) * e6 + (-1) * e7 + (-1) * e8 + (-1) * e9 + (1) * e10 + (-1) * e11 + (-1) * e12 + (-1) * e13 + (-1) * e14 + (9) * e15 + (-1) * e16 + (-1) * e17 + (-1) * e18 + (-1) * e19 + (-1) * e20 + (-1) * e21 + (-1) * e22 + (-1) * e23 + (-1) * e24 + (-1) * e25 + (-1) * e26 + (-1) * e27 + (-1) * e28 + (-1) * e29 + (-1) * e30 + (-1) * e31 + (2) * z3 + (2) * z7 + (-2) * h9 + (2) * z11 + (-2) * z13 + (-2) * z14 + (2) * h16 + (-2) * h18 + (2) * z19 + (2) * h20 + (2) * z23 + (2) * h24 + (2) * z27 + (2) * z28 + (-2) * z30 + (2) * h32 + (2) * h33 + (2) * z35 + (2) * h36 + (2) * h37 + (2) * z39 + (2) * h40 + (2) * h41 + (2) * z43 + (2) * z44 + (2) * z45 + (2) * z48 + (2) * z49 + (2) * z50 + (-8) * h51 + (2) * z52 + (2) * z53 + (2) * z54 + (-8) * h55 + (2) * z56 + (2) * z57 + (2) * z58 + (-8) * h59 + (2) * h60 + (2) * h61 + (2) * h62 + (-8) * z63 + (-2) * h65 + (-2) * h66 + (2) * z67 + (-2) * h69 + (-2) * h70 + (2) * z71 + (-2) * h73 + (-2) * h74 + (2) * z75 + (-2) * z77 + (-2) * z78 + (2) * h79 + (2) * h80 + (-2) * h82 + (2) * z83 + (2) * h84 + (2) * z87 + (2) * h88 + (2) * z91 + (2) * z92 + (-2) * z94 + (2) * h96 + (2) * h97 + (2) * z99 + (2) * h100 + (2) * h101 + (2) * z103 + (2) * h104 + (2) * h105 + (2) * z107 + (2) * z108 + (2) * z109 + (2) * z112 + (2) * z113 + (2) * z114 + (-8) * h115 + (2) * z116 + (2) * z117 + (2) * z118 + (-8) * h119 + (2) * z120 + (2) * z121 + (2) * z122 + (-8) * h123 + (2) * h124 + (2) * h125 + (2) * h126 + (-8) * z127 + (-2) * h129 + (-2) * h130 + (2) * z131 + (-2) * h133 + (-2) * h134 + (2) * z135 + (-2) * h137 + (-2) * h138 + (2) * z139 + (-2) * z141 + (-2) * z142 + (2) * h143 + (2) * h144 + (-2) * h146 + (2) * z147 + (2) * h148 + (-2) * h150 + (2) * z151 + (2) * h152 + (-2) * h154 + (2) * z155 + (2) * z156 + (-2) * z158 + (2) * h159 + (2) * h160 + (2) * h161 + (2) * z163 + (2) * h164 + (2) * h165 + (2) * z167 + (2) * h168 + (2) * h169 + (2) * z171 + (2) * z172 + (2) * z173 + (2) * z176 + (2) * z177 + (2) * z178 + (-8) * h179 + (2) * z180 + (2) * z181 + (2) * z182 + (-8) * h183 + (2) * z184 + (2) * z185 + (2) * z186 + (-8) * h187 + (2) * h188 + (2) * h189 + (2) * h190 + (-8) * z191 + (-2) * z193 + (-2) * z194 + (2) * h195 + (-2) * z197 + (-2) * z198 + (2) * h199 + (-2) * z201 + (-2) * z202 + (2) * h203 + (-2) * h205 + (-2) * h206 + (2) * z207 + (2) * z208 + (-2) * z210 + (2) * h211 + (2) * z212 + (-2) * z214 + (2) * h215 + (2) * z216 + (-2) * z218 + (2) * h219 + (2) * h220 + (-2) * h222 + (2) * z223 + (2) * z224 + (2) * z225 + (2) * h227 + (2) * z228 + (2) * z229 + (2) * h231 + (2) * z232 + (2) * z233 + (2) * h235 + (2) * h236 + (2) * h237 + (2) * z239 + (2) * h240 + (2) * h241 + (2) * h242 + (-8) * z243 + (2) * h244 + (2) * h245 + (2) * h246 + (-8) * z247 + (2) * h248 + (2) * h249 + (2) * h250 + (-8) * z251 + (2) * z252 + (2) * z253 + (2) * z254
  linarith [key, hv 3 3 3 3, htlo, hthi]

/-- Table `P` of the witness for the branch `e = [0, 0, 0, 3]`, `bar = [0, 1, 2, 3]`. -/
def pos_excluded_p_0003_P : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℤ := tbl
  [23, -7, -7, 0, -7, 2, 2, 0, -7, 2, 2, 0, 0, 0, 0, -1, -7, 2, 2, 0, 2, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 1, -7, 2, 2, 0, 2, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, -1, 0, 0, 0, 1, 0, 0, 0, 1, -1, 1, 1, 0, -7, 2, 2, 0, 2, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 1, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, -7, 2, 2, 0, 2, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 1, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, -1, 0, 0, 0, 1, 0, 0, 0, 1, -1, 1, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, -1, 1, 1, 0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, -1]
/-- Table `Q` of the witness for the branch `e = [0, 0, 0, 3]`, `bar = [0, 1, 2, 3]`. -/
def pos_excluded_p_0003_Q : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℤ := tbl
  [-14, 4, 4, 0, 4, -2, 0, 0, 4, 0, -2, 0, 0, 0, 0, 0, 4, -2, 0, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 4, 0, -2, 0, 0, 0, 0, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 4, -2, 0, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 4, 0, -2, 0, 0, 0, 0, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -2]
theorem pos_excluded_p_0003_cert : IntCert (n := 6) ![0, 0, 0, 3] ![0, 1, 2, 3] 2 pos_excluded_p_0003_P pos_excluded_p_0003_Q := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> decide
/-- The branch `e = [0, 0, 0, 3]`, involution `[0, 1, 2, 3]` (`ε = +1`) survives the integrated
identities: an explicit solution, affine in `t`, over any field of characteristic zero. -/
theorem pos_excluded_p_0003_solution {R : Type*} [Field R] [CharZero R] (t : R) :
    ∃ v, NormSystem (n := 6) ![0, 0, 0, 3] ![0, 1, 2, 3] t v :=
  ⟨_, pos_excluded_p_0003_cert.normSystem (by norm_num) t⟩

/-- The branch `e = [0, 3, 3, 3]`, involution `[0, 1, 2, 3]` (`ε = +1`) has no non-negative
solution of the integrated identities (C* setting) for `t = 1/d`, `6 * t ^ 2 + 24 * t - 1 = 0`, `t > 0`. -/
theorem pos_excluded_p_0333 {t : ℝ} (ht : 6 * t ^ 2 + 24 * t - 1 = 0) (htpos : 0 < t)
    (v : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ) (hv : ∀ r s t' u, 0 ≤ v r s t' u) :
    ¬ NormSystem (n := 6) ![0, 3, 3, 3] ![0, 1, 2, 3] t v := by
  intro H
  have htlo : ((206207/5000000) : ℝ) < t := by nlinarith
  have hthi : t < ((82483/2000000) : ℝ) := by nlinarith
  have e0 := H.p4 0 0
  norm_num [Fin.sum_univ_four] at e0
  have e1 := H.p4 0 1
  norm_num [Fin.sum_univ_four] at e1
  have e2 := H.p4 0 2
  norm_num [Fin.sum_univ_four] at e2
  have e3 := H.p4 0 3
  norm_num [Fin.sum_univ_four] at e3
  have e4 := H.p4 1 0
  norm_num [Fin.sum_univ_four] at e4
  have e5 := H.p4 1 1
  norm_num [Fin.sum_univ_four] at e5
  have e6 := H.p4 1 2
  norm_num [Fin.sum_univ_four] at e6
  have e7 := H.p4 1 3
  norm_num [Fin.sum_univ_four] at e7
  have e8 := H.p4 2 0
  norm_num [Fin.sum_univ_four] at e8
  have e9 := H.p4 2 1
  norm_num [Fin.sum_univ_four] at e9
  have e10 := H.p4 2 2
  norm_num [Fin.sum_univ_four] at e10
  have e11 := H.p4 2 3
  norm_num [Fin.sum_univ_four] at e11
  have e12 := H.p4 3 0
  norm_num [Fin.sum_univ_four] at e12
  have e13 := H.p4 3 1
  norm_num [Fin.sum_univ_four] at e13
  have e14 := H.p4 3 2
  norm_num [Fin.sum_univ_four] at e14
  have e15 := H.p4 3 3
  norm_num [Fin.sum_univ_four] at e15
  have e16 := H.p5 0 0
  norm_num [Fin.sum_univ_four] at e16
  have e17 := H.p5 0 1
  norm_num [Fin.sum_univ_four] at e17
  have e18 := H.p5 0 2
  norm_num [Fin.sum_univ_four] at e18
  have e19 := H.p5 0 3
  norm_num [Fin.sum_univ_four] at e19
  have e20 := H.p5 1 0
  norm_num [Fin.sum_univ_four] at e20
  have e21 := H.p5 1 1
  norm_num [Fin.sum_univ_four] at e21
  have e22 := H.p5 1 2
  norm_num [Fin.sum_univ_four] at e22
  have e23 := H.p5 1 3
  norm_num [Fin.sum_univ_four] at e23
  have e24 := H.p5 2 0
  norm_num [Fin.sum_univ_four] at e24
  have e25 := H.p5 2 1
  norm_num [Fin.sum_univ_four] at e25
  have e26 := H.p5 2 2
  norm_num [Fin.sum_univ_four] at e26
  have e27 := H.p5 2 3
  norm_num [Fin.sum_univ_four] at e27
  have e28 := H.p5 3 0
  norm_num [Fin.sum_univ_four] at e28
  have e29 := H.p5 3 1
  norm_num [Fin.sum_univ_four] at e29
  have e30 := H.p5 3 2
  norm_num [Fin.sum_univ_four] at e30
  have e31 := H.p5 3 3
  norm_num [Fin.sum_univ_four] at e31
  have z1 : v 0 0 0 1 = 0 := H.sel 0 0 0 1 (by decide)
  have z2 : v 0 0 0 2 = 0 := H.sel 0 0 0 2 (by decide)
  have z3 : v 0 0 0 3 = 0 := H.sel 0 0 0 3 (by decide)
  have z4 : v 0 0 1 0 = 0 := H.sel 0 0 1 0 (by decide)
  have z8 : v 0 0 2 0 = 0 := H.sel 0 0 2 0 (by decide)
  have h9 : v 0 0 2 1 = v 0 0 1 2 := (H.p1 0 0 2 1).trans ((H.p8 0 1 0 2).symm.trans ((H.p1 0 0 1 2).symm))
  have z12 : v 0 0 3 0 = 0 := H.sel 0 0 3 0 (by decide)
  have h13 : v 0 0 3 1 = v 0 0 1 3 := (H.p1 0 0 3 1).trans ((H.p8 0 1 0 3).symm.trans ((H.p1 0 0 1 3).symm))
  have h14 : v 0 0 3 2 = v 0 0 2 3 := (H.p1 0 0 3 2).trans ((H.p8 0 2 0 3).symm.trans ((H.p1 0 0 2 3).symm))
  have z16 : v 0 1 0 0 = 0 := H.sel 0 1 0 0 (by decide)
  have h18 : v 0 1 0 2 = v 0 0 1 2 := (H.p1 0 0 1 2).symm
  have h19 : v 0 1 0 3 = v 0 0 1 3 := (H.p1 0 0 1 3).symm
  have h20 : v 0 1 1 0 = v 0 0 1 1 := (H.p8 0 0 1 1).symm
  have z22 : v 0 1 1 2 = 0 := H.sel 0 1 1 2 (by decide)
  have z23 : v 0 1 1 3 = 0 := H.sel 0 1 1 3 (by decide)
  have h24 : v 0 1 2 0 = v 0 0 1 2 := (H.p1 0 1 2 0).trans ((H.p9 0 0 1 2).symm)
  have z26 : v 0 1 2 2 = 0 := H.sel 0 1 2 2 (by decide)
  have z27 : v 0 1 2 3 = 0 := H.sel 0 1 2 3 (by decide)
  have h28 : v 0 1 3 0 = v 0 0 1 3 := (H.p1 0 1 3 0).trans ((H.p9 0 0 1 3).symm)
  have z30 : v 0 1 3 2 = 0 := H.sel 0 1 3 2 (by decide)
  have z31 : v 0 1 3 3 = 0 := H.sel 0 1 3 3 (by decide)
  have z32 : v 0 2 0 0 = 0 := H.sel 0 2 0 0 (by decide)
  have h33 : v 0 2 0 1 = v 0 0 1 2 := (H.p8 0 1 0 2).symm.trans ((H.p1 0 0 1 2).symm)
  have h35 : v 0 2 0 3 = v 0 0 2 3 := (H.p1 0 0 2 3).symm
  have h36 : v 0 2 1 0 = v 0 0 1 2 := (H.p8 0 0 1 2).symm
  have z37 : v 0 2 1 1 = 0 := H.sel 0 2 1 1 (by decide)
  have z39 : v 0 2 1 3 = 0 := H.sel 0 2 1 3 (by decide)
  have h40 : v 0 2 2 0 = v 0 0 2 2 := (H.p8 0 0 2 2).symm
  have z41 : v 0 2 2 1 = 0 := H.sel 0 2 2 1 (by decide)
  have z43 : v 0 2 2 3 = 0 := H.sel 0 2 2 3 (by decide)
  have h44 : v 0 2 3 0 = v 0 0 2 3 := (H.p1 0 2 3 0).trans ((H.p9 0 0 2 3).symm)
  have z45 : v 0 2 3 1 = 0 := H.sel 0 2 3 1 (by decide)
  have z47 : v 0 2 3 3 = 0 := H.sel 0 2 3 3 (by decide)
  have z48 : v 0 3 0 0 = 0 := H.sel 0 3 0 0 (by decide)
  have h49 : v 0 3 0 1 = v 0 0 1 3 := (H.p8 0 1 0 3).symm.trans ((H.p1 0 0 1 3).symm)
  have h50 : v 0 3 0 2 = v 0 0 2 3 := (H.p8 0 2 0 3).symm.trans ((H.p1 0 0 2 3).symm)
  have h52 : v 0 3 1 0 = v 0 0 1 3 := (H.p8 0 0 1 3).symm
  have z53 : v 0 3 1 1 = 0 := H.sel 0 3 1 1 (by decide)
  have z54 : v 0 3 1 2 = 0 := H.sel 0 3 1 2 (by decide)
  have h56 : v 0 3 2 0 = v 0 0 2 3 := (H.p8 0 0 2 3).symm
  have z57 : v 0 3 2 1 = 0 := H.sel 0 3 2 1 (by decide)
  have z58 : v 0 3 2 2 = 0 := H.sel 0 3 2 2 (by decide)
  have h60 : v 0 3 3 0 = v 0 0 3 3 := (H.p8 0 0 3 3).symm
  have z61 : v 0 3 3 1 = 0 := H.sel 0 3 3 1 (by decide)
  have z62 : v 0 3 3 2 = 0 := H.sel 0 3 3 2 (by decide)
  have z64 : v 1 0 0 0 = 0 := H.sel 1 0 0 0 (by decide)
  have h65 : v 1 0 0 1 = v 0 0 1 1 := (H.p7 0 0 1 1).symm
  have h66 : v 1 0 0 2 = v 0 0 1 2 := (H.p7 0 0 1 2).symm
  have h67 : v 1 0 0 3 = v 0 0 1 3 := (H.p7 0 0 1 3).symm
  have h68 : v 1 0 1 0 = v 0 0 1 1 := (H.p1 1 0 1 0).trans ((H.p8 0 0 1 1).symm)
  have z69 : v 1 0 1 1 = 0 := H.sel 1 0 1 1 (by decide)
  have z70 : v 1 0 1 2 = 0 := H.sel 1 0 1 2 (by decide)
  have z71 : v 1 0 1 3 = 0 := H.sel 1 0 1 3 (by decide)
  have h72 : v 1 0 2 0 = v 0 0 1 2 := (H.p1 1 0 2 0).trans ((H.p8 0 0 1 2).symm)
  have z73 : v 1 0 2 1 = 0 := H.sel 1 0 2 1 (by decide)
  have z74 : v 1 0 2 2 = 0 := H.sel 1 0 2 2 (by decide)
  have z75 : v 1 0 2 3 = 0 := H.sel 1 0 2 3 (by decide)
  have h76 : v 1 0 3 0 = v 0 0 1 3 := (H.p1 1 0 3 0).trans ((H.p8 0 0 1 3).symm)
  have z77 : v 1 0 3 1 = 0 := H.sel 1 0 3 1 (by decide)
  have z78 : v 1 0 3 2 = 0 := H.sel 1 0 3 2 (by decide)
  have z79 : v 1 0 3 3 = 0 := H.sel 1 0 3 3 (by decide)
  have h80 : v 1 1 0 0 = v 0 0 1 1 := (H.p9 0 0 1 1).symm
  have z82 : v 1 1 0 2 = 0 := H.sel 1 1 0 2 (by decide)
  have z83 : v 1 1 0 3 = 0 := H.sel 1 1 0 3 (by decide)
  have z84 : v 1 1 1 0 = 0 := H.sel 1 1 1 0 (by decide)
  have z88 : v 1 1 2 0 = 0 := H.sel 1 1 2 0 (by decide)
  have z92 : v 1 1 3 0 = 0 := H.sel 1 1 3 0 (by decide)
  have h94 : v 1 1 3 2 = v 1 1 2 3 := (H.p1 1 1 3 2).trans ((H.p8 1 2 1 3).symm.trans ((H.p1 1 1 2 3).symm))
  have h96 : v 1 2 0 0 = v 0 0 1 2 := (H.p9 0 0 1 2).symm
  have z97 : v 1 2 0 1 = 0 := H.sel 1 2 0 1 (by decide)
  have z99 : v 1 2 0 3 = 0 := H.sel 1 2 0 3 (by decide)
  have z100 : v 1 2 1 0 = 0 := H.sel 1 2 1 0 (by decide)
  have h101 : v 1 2 1 1 = v 1 1 1 2 := (H.p8 1 1 1 2).symm
  have h103 : v 1 2 1 3 = v 1 1 2 3 := (H.p1 1 1 2 3).symm
  have z104 : v 1 2 2 0 = 0 := H.sel 1 2 2 0 (by decide)
  have h105 : v 1 2 2 1 = v 1 1 2 2 := (H.p8 1 1 2 2).symm
  have z108 : v 1 2 3 0 = 0 := H.sel 1 2 3 0 (by decide)
  have h109 : v 1 2 3 1 = v 1 1 2 3 := (H.p1 1 2 3 1).trans ((H.p9 1 1 2 3).symm)
  have h112 : v 1 3 0 0 = v 0 0 1 3 := (H.p9 0 0 1 3).symm
  have z113 : v 1 3 0 1 = 0 := H.sel 1 3 0 1 (by decide)
  have z114 : v 1 3 0 2 = 0 := H.sel 1 3 0 2 (by decide)
  have z116 : v 1 3 1 0 = 0 := H.sel 1 3 1 0 (by decide)
  have h117 : v 1 3 1 1 = v 1 1 1 3 := (H.p8 1 1 1 3).symm
  have h118 : v 1 3 1 2 = v 1 1 2 3 := (H.p8 1 2 1 3).symm.trans ((H.p1 1 1 2 3).symm)
  have z120 : v 1 3 2 0 = 0 := H.sel 1 3 2 0 (by decide)
  have h121 : v 1 3 2 1 = v 1 1 2 3 := (H.p8 1 1 2 3).symm
  have h122 : v 1 3 2 2 = v 1 2 2 3 := (H.p8 1 2 2 3).symm
  have z124 : v 1 3 3 0 = 0 := H.sel 1 3 3 0 (by decide)
  have h125 : v 1 3 3 1 = v 1 1 3 3 := (H.p8 1 1 3 3).symm
  have h126 : v 1 3 3 2 = v 1 2 3 3 := (H.p8 1 2 3 3).symm
  have z128 : v 2 0 0 0 = 0 := H.sel 2 0 0 0 (by decide)
  have h129 : v 2 0 0 1 = v 0 0 1 2 := (H.p1 0 2 0 1).symm.trans ((H.p8 0 1 0 2).symm.trans ((H.p1 0 0 1 2).symm))
  have h130 : v 2 0 0 2 = v 0 0 2 2 := (H.p7 0 0 2 2).symm
  have h131 : v 2 0 0 3 = v 0 0 2 3 := (H.p7 0 0 2 3).symm
  have h132 : v 2 0 1 0 = v 0 0 1 2 := (H.p1 1 2 0 0).symm.trans ((H.p9 0 0 1 2).symm)
  have z133 : v 2 0 1 1 = 0 := H.sel 2 0 1 1 (by decide)
  have z134 : v 2 0 1 2 = 0 := H.sel 2 0 1 2 (by decide)
  have z135 : v 2 0 1 3 = 0 := H.sel 2 0 1 3 (by decide)
  have h136 : v 2 0 2 0 = v 0 0 2 2 := (H.p1 2 0 2 0).trans ((H.p8 0 0 2 2).symm)
  have z137 : v 2 0 2 1 = 0 := H.sel 2 0 2 1 (by decide)
  have z138 : v 2 0 2 2 = 0 := H.sel 2 0 2 2 (by decide)
  have z139 : v 2 0 2 3 = 0 := H.sel 2 0 2 3 (by decide)
  have h140 : v 2 0 3 0 = v 0 0 2 3 := (H.p1 2 0 3 0).trans ((H.p8 0 0 2 3).symm)
  have z141 : v 2 0 3 1 = 0 := H.sel 2 0 3 1 (by decide)
  have z142 : v 2 0 3 2 = 0 := H.sel 2 0 3 2 (by decide)
  have z143 : v 2 0 3 3 = 0 := H.sel 2 0 3 3 (by decide)
  have h144 : v 2 1 0 0 = v 0 0 1 2 := (H.p1 0 2 1 0).symm.trans ((H.p8 0 0 1 2).symm)
  have z146 : v 2 1 0 2 = 0 := H.sel 2 1 0 2 (by decide)
  have z147 : v 2 1 0 3 = 0 := H.sel 2 1 0 3 (by decide)
  have z148 : v 2 1 1 0 = 0 := H.sel 2 1 1 0 (by decide)
  have h150 : v 2 1 1 2 = v 1 1 2 2 := (H.p7 1 1 2 2).symm
  have h151 : v 2 1 1 3 = v 1 1 2 3 := (H.p7 1 1 2 3).symm
  have z152 : v 2 1 2 0 = 0 := H.sel 2 1 2 0 (by decide)
  have h154 : v 2 1 2 2 = v 1 2 2 2 := (H.p1 2 1 2 2)
  have h155 : v 2 1 2 3 = v 1 2 2 3 := (H.p1 2 1 2 3)
  have z156 : v 2 1 3 0 = 0 := H.sel 2 1 3 0 (by decide)
  have h158 : v 2 1 3 2 = v 1 2 2 3 := (H.p1 2 1 3 2).trans ((H.p8 1 2 2 3).symm)
  have h159 : v 2 1 3 3 = v 1 2 3 3 := (H.p1 3 2 1 3).symm.trans ((H.p7 1 2 3 3).symm)
  have h160 : v 2 2 0 0 = v 0 0 2 2 := (H.p9 0 0 2 2).symm
  have z161 : v 2 2 0 1 = 0 := H.sel 2 2 0 1 (by decide)
  have z163 : v 2 2 0 3 = 0 := H.sel 2 2 0 3 (by decide)
  have z164 : v 2 2 1 0 = 0 := H.sel 2 2 1 0 (by decide)
  have h165 : v 2 2 1 1 = v 1 1 2 2 := (H.p9 1 1 2 2).symm
  have h167 : v 2 2 1 3 = v 1 2 2 3 := (H.p1 1 2 2 3).symm
  have z168 : v 2 2 2 0 = 0 := H.sel 2 2 2 0 (by decide)
  have h169 : v 2 2 2 1 = v 1 2 2 2 := (H.p8 2 1 2 2).symm.trans (H.p1 2 1 2 2)
  have z172 : v 2 2 3 0 = 0 := H.sel 2 2 3 0 (by decide)
  have h173 : v 2 2 3 1 = v 1 2 2 3 := (H.p8 2 1 3 2).symm.trans ((H.p1 2 1 3 2).trans ((H.p8 1 2 2 3).symm))
  have h176 : v 2 3 0 0 = v 0 0 2 3 := (H.p9 0 0 2 3).symm
  have z177 : v 2 3 0 1 = 0 := H.sel 2 3 0 1 (by decide)
  have z178 : v 2 3 0 2 = 0 := H.sel 2 3 0 2 (by decide)
  have z180 : v 2 3 1 0 = 0 := H.sel 2 3 1 0 (by decide)
  have h181 : v 2 3 1 1 = v 1 1 2 3 := (H.p9 1 1 2 3).symm
  have h182 : v 2 3 1 2 = v 1 2 2 3 := (H.p9 1 2 2 3).symm
  have z184 : v 2 3 2 0 = 0 := H.sel 2 3 2 0 (by decide)
  have h185 : v 2 3 2 1 = v 1 2 2 3 := (H.p8 2 1 2 3).symm.trans (H.p1 2 1 2 3)
  have h186 : v 2 3 2 2 = v 2 2 2 3 := (H.p8 2 2 2 3).symm
  have z188 : v 2 3 3 0 = 0 := H.sel 2 3 3 0 (by decide)
  have h189 : v 2 3 3 1 = v 1 2 3 3 := (H.p9 2 3 3 1).trans (H.p1 3 1 2 3)
  have h190 : v 2 3 3 2 = v 2 2 3 3 := (H.p8 2 2 3 3).symm
  have z192 : v 3 0 0 0 = 0 := H.sel 3 0 0 0 (by decide)
  have h193 : v 3 0 0 1 = v 0 0 1 3 := (H.p1 0 3 0 1).symm.trans ((H.p8 0 1 0 3).symm.trans ((H.p1 0 0 1 3).symm))
  have h194 : v 3 0 0 2 = v 0 0 2 3 := (H.p1 0 3 0 2).symm.trans ((H.p8 0 2 0 3).symm.trans ((H.p1 0 0 2 3).symm))
  have h195 : v 3 0 0 3 = v 0 0 3 3 := (H.p7 0 0 3 3).symm
  have h196 : v 3 0 1 0 = v 0 0 1 3 := (H.p1 1 3 0 0).symm.trans ((H.p9 0 0 1 3).symm)
  have z197 : v 3 0 1 1 = 0 := H.sel 3 0 1 1 (by decide)
  have z198 : v 3 0 1 2 = 0 := H.sel 3 0 1 2 (by decide)
  have z199 : v 3 0 1 3 = 0 := H.sel 3 0 1 3 (by decide)
  have h200 : v 3 0 2 0 = v 0 0 2 3 := (H.p1 2 3 0 0).symm.trans ((H.p9 0 0 2 3).symm)
  have z201 : v 3 0 2 1 = 0 := H.sel 3 0 2 1 (by decide)
  have z202 : v 3 0 2 2 = 0 := H.sel 3 0 2 2 (by decide)
  have z203 : v 3 0 2 3 = 0 := H.sel 3 0 2 3 (by decide)
  have h204 : v 3 0 3 0 = v 0 0 3 3 := (H.p1 3 0 3 0).trans ((H.p8 0 0 3 3).symm)
  have z205 : v 3 0 3 1 = 0 := H.sel 3 0 3 1 (by decide)
  have z206 : v 3 0 3 2 = 0 := H.sel 3 0 3 2 (by decide)
  have z207 : v 3 0 3 3 = 0 := H.sel 3 0 3 3 (by decide)
  have h208 : v 3 1 0 0 = v 0 0 1 3 := (H.p1 0 3 1 0).symm.trans ((H.p8 0 0 1 3).symm)
  have z210 : v 3 1 0 2 = 0 := H.sel 3 1 0 2 (by decide)
  have z211 : v 3 1 0 3 = 0 := H.sel 3 1 0 3 (by decide)
  have z212 : v 3 1 1 0 = 0 := H.sel 3 1 1 0 (by decide)
  have h214 : v 3 1 1 2 = v 1 1 2 3 := (H.p1 1 3 1 2).symm.trans ((H.p8 1 2 1 3).symm.trans ((H.p1 1 1 2 3).symm))
  have h215 : v 3 1 1 3 = v 1 1 3 3 := (H.p7 1 1 3 3).symm
  have z216 : v 3 1 2 0 = 0 := H.sel 3 1 2 0 (by decide)
  have h218 : v 3 1 2 2 = v 1 2 2 3 := (H.p1 2 3 1 2).symm.trans ((H.p9 1 2 2 3).symm)
  have h219 : v 3 1 2 3 = v 1 2 3 3 := (H.p1 3 1 2 3)
  have z220 : v 3 1 3 0 = 0 := H.sel 3 1 3 0 (by decide)
  have h222 : v 3 1 3 2 = v 1 2 3 3 := (H.p1 3 1 3 2).trans ((H.p8 1 2 3 3).symm)
  have h223 : v 3 1 3 3 = v 1 3 3 3 := (H.p1 3 1 3 3)
  have h224 : v 3 2 0 0 = v 0 0 2 3 := (H.p1 0 3 2 0).symm.trans ((H.p8 0 0 2 3).symm)
  have z225 : v 3 2 0 1 = 0 := H.sel 3 2 0 1 (by decide)
  have z227 : v 3 2 0 3 = 0 := H.sel 3 2 0 3 (by decide)
  have z228 : v 3 2 1 0 = 0 := H.sel 3 2 1 0 (by decide)
  have h229 : v 3 2 1 1 = v 1 1 2 3 := (H.p1 1 3 2 1).symm.trans ((H.p8 1 1 2 3).symm)
  have h231 : v 3 2 1 3 = v 1 2 3 3 := (H.p7 1 2 3 3).symm
  have z232 : v 3 2 2 0 = 0 := H.sel 3 2 2 0 (by decide)
  have h233 : v 3 2 2 1 = v 1 2 2 3 := (H.p9 2 1 3 2).symm.trans ((H.p1 2 1 3 2).trans ((H.p8 1 2 2 3).symm))
  have h235 : v 3 2 2 3 = v 2 2 3 3 := (H.p7 2 2 3 3).symm
  have z236 : v 3 2 3 0 = 0 := H.sel 3 2 3 0 (by decide)
  have h237 : v 3 2 3 1 = v 1 2 3 3 := (H.p8 3 1 3 2).symm.trans ((H.p1 3 1 3 2).trans ((H.p8 1 2 3 3).symm))
  have h239 : v 3 2 3 3 = v 2 3 3 3 := (H.p1 3 2 3 3)
  have h240 : v 3 3 0 0 = v 0 0 3 3 := (H.p9 0 0 3 3).symm
  have z241 : v 3 3 0 1 = 0 := H.sel 3 3 0 1 (by decide)
  have z242 : v 3 3 0 2 = 0 := H.sel 3 3 0 2 (by decide)
  have z244 : v 3 3 1 0 = 0 := H.sel 3 3 1 0 (by decide)
  have h245 : v 3 3 1 1 = v 1 1 3 3 := (H.p9 1 1 3 3).symm
  have h246 : v 3 3 1 2 = v 1 2 3 3 := (H.p9 1 2 3 3).symm
  have z248 : v 3 3 2 0 = 0 := H.sel 3 3 2 0 (by decide)
  have h249 : v 3 3 2 1 = v 1 2 3 3 := (H.p8 3 1 2 3).symm.trans (H.p1 3 1 2 3)
  have h250 : v 3 3 2 2 = v 2 2 3 3 := (H.p9 2 2 3 3).symm
  have z252 : v 3 3 3 0 = 0 := H.sel 3 3 3 0 (by decide)
  have h253 : v 3 3 3 1 = v 1 3 3 3 := (H.p8 3 1 3 3).symm.trans (H.p1 3 1 3 3)
  have h254 : v 3 3 3 2 = v 2 3 3 3 := (H.p8 3 2 3 3).symm.trans (H.p1 3 2 3 3)
  have key : (8) * v 0 0 0 0 = (-4) + (-8) * t := by
    linear_combination (9) * e0 + (-1) * e1 + (-1) * e2 + (-1) * e3 + (-1) * e4 + (1) * e5 + (3) * e6 + (3) * e7 + (-1) * e8 + (-1) * e9 + (1) * e10 + (3) * e11 + (-1) * e12 + (-1) * e13 + (-1) * e14 + (1) * e15 + (-1) * e16 + (-1) * e17 + (-1) * e18 + (-1) * e19 + (-1) * e20 + (-1) * e21 + (-1) * e22 + (-1) * e23 + (-1) * e24 + (-1) * e25 + (-1) * e26 + (-1) * e27 + (-1) * e28 + (-1) * e29 + (-1) * e30 + (-1) * e31 + (2) * z1 + (2) * z2 + (2) * z3 + (-8) * z4 + (-8) * z8 + (2) * h9 + (-8) * z12 + (2) * h13 + (2) * h14 + (2) * z16 + (-2) * h18 + (-2) * h19 + (2) * h20 + (-2) * z22 + (-2) * z23 + (2) * h24 + (-2) * z26 + (-2) * z27 + (2) * h28 + (-2) * z30 + (-2) * z31 + (2) * z32 + (2) * h33 + (-2) * h35 + (2) * h36 + (2) * z37 + (-2) * z39 + (2) * h40 + (2) * z41 + (-2) * z43 + (2) * h44 + (2) * z45 + (-2) * z47 + (2) * z48 + (2) * h49 + (2) * h50 + (2) * h52 + (2) * z53 + (2) * z54 + (2) * h56 + (2) * z57 + (2) * z58 + (2) * h60 + (2) * z61 + (2) * z62 + (-8) * z64 + (2) * h65 + (2) * h66 + (2) * h67 + (-8) * h68 + (2) * z69 + (2) * z70 + (2) * z71 + (-8) * h72 + (2) * z73 + (2) * z74 + (2) * z75 + (-8) * h76 + (2) * z77 + (2) * z78 + (2) * z79 + (2) * h80 + (-2) * z82 + (-2) * z83 + (2) * z84 + (2) * z88 + (2) * z92 + (-2) * h94 + (2) * h96 + (2) * z97 + (-2) * z99 + (2) * z100 + (2) * h101 + (-2) * h103 + (2) * z104 + (2) * h105 + (2) * z108 + (2) * h109 + (2) * h112 + (2) * z113 + (2) * z114 + (2) * z116 + (2) * h117 + (2) * h118 + (2) * z120 + (2) * h121 + (2) * h122 + (2) * z124 + (2) * h125 + (2) * h126 + (-8) * z128 + (2) * h129 + (2) * h130 + (2) * h131 + (-8) * h132 + (2) * z133 + (2) * z134 + (2) * z135 + (-8) * h136 + (2) * z137 + (2) * z138 + (2) * z139 + (-8) * h140 + (2) * z141 + (2) * z142 + (2) * z143 + (2) * h144 + (-2) * z146 + (-2) * z147 + (2) * z148 + (-2) * h150 + (-2) * h151 + (2) * z152 + (-2) * h154 + (-2) * h155 + (2) * z156 + (-2) * h158 + (-2) * h159 + (2) * h160 + (2) * z161 + (-2) * z163 + (2) * z164 + (2) * h165 + (-2) * h167 + (2) * z168 + (2) * h169 + (2) * z172 + (2) * h173 + (2) * h176 + (2) * z177 + (2) * z178 + (2) * z180 + (2) * h181 + (2) * h182 + (2) * z184 + (2) * h185 + (2) * h186 + (2) * z188 + (2) * h189 + (2) * h190 + (-8) * z192 + (2) * h193 + (2) * h194 + (2) * h195 + (-8) * h196 + (2) * z197 + (2) * z198 + (2) * z199 + (-8) * h200 + (2) * z201 + (2) * z202 + (2) * z203 + (-8) * h204 + (2) * z205 + (2) * z206 + (2) * z207 + (2) * h208 + (-2) * z210 + (-2) * z211 + (2) * z212 + (-2) * h214 + (-2) * h215 + (2) * z216 + (-2) * h218 + (-2) * h219 + (2) * z220 + (-2) * h222 + (-2) * h223 + (2) * h224 + (2) * z225 + (-2) * z227 + (2) * z228 + (2) * h229 + (-2) * h231 + (2) * z232 + (2) * h233 + (-2) * h235 + (2) * z236 + (2) * h237 + (-2) * h239 + (2) * h240 + (2) * z241 + (2) * z242 + (2) * z244 + (2) * h245 + (2) * h246 + (2) * z248 + (2) * h249 + (2) * h250 + (2) * z252 + (2) * h253 + (2) * h254
  linarith [key, hv 0 0 0 0, htlo, hthi]

/-- Table `P` of the witness for the branch `e = [0, 3, 3, 3]`, `bar = [0, 1, 2, 3]`. -/
def pos_excluded_p_0333_P : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℤ := tbl
  [-1, 0, 0, 0, 0, 7, -3, -3, 0, -3, 2, 2, 0, -3, 2, 2, 0, 7, -3, -3, 7, 0, 0, 0, -3, 0, 0, 0, -3, 0, 0, 0, 0, -3, 2, 2, -3, 0, 0, 0, 2, 0, 0, 0, 2, 0, 0, 0, 0, -3, 2, 2, -3, 0, 0, 0, 2, 0, 0, 0, 2, 0, 0, 0, 0, 7, -3, -3, 7, 0, 0, 0, -3, 0, 0, 0, -3, 0, 0, 0, 7, 0, 0, 0, 0, -25, 5, 5, 0, 5, 0, 0, 0, 5, 0, 0, -3, 0, 0, 0, 0, 5, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -3, 0, 0, 0, 0, 5, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -3, 2, 2, -3, 0, 0, 0, 2, 0, 0, 0, 2, 0, 0, 0, -3, 0, 0, 0, 0, 5, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -3, 2, 2, -3, 0, 0, 0, 2, 0, 0, 0, 2, 0, 0, 0, -3, 0, 0, 0, 0, 5, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
/-- Table `Q` of the witness for the branch `e = [0, 3, 3, 3]`, `bar = [0, 1, 2, 3]`. -/
def pos_excluded_p_0333_Q : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℤ := tbl
  [-2, 0, 0, 0, 0, -4, 2, 2, 0, 2, -2, 0, 0, 2, 0, -2, 0, -4, 2, 2, -4, 0, 0, 0, 2, 0, 0, 0, 2, 0, 0, 0, 0, 2, -2, 0, 2, 0, 0, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, -2, 2, 0, 0, 0, 0, 0, 0, 0, -2, 0, 0, 0, 0, -4, 2, 2, -4, 0, 0, 0, 2, 0, 0, 0, 2, 0, 0, 0, -4, 0, 0, 0, 0, 10, -2, -2, 0, -2, 0, 0, 0, -2, 0, 0, 2, 0, 0, 0, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, -2, 0, 2, 0, 0, 0, -2, 0, 0, 0, 0, 0, 0, 0, 2, 0, 0, 0, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, -2, 2, 0, 0, 0, 0, 0, 0, 0, -2, 0, 0, 0, 2, 0, 0, 0, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
theorem pos_excluded_p_0333_cert : IntCert (n := 6) ![0, 3, 3, 3] ![0, 1, 2, 3] 2 pos_excluded_p_0333_P pos_excluded_p_0333_Q := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> decide
/-- The branch `e = [0, 3, 3, 3]`, involution `[0, 1, 2, 3]` (`ε = +1`) survives the integrated
identities: an explicit solution, affine in `t`, over any field of characteristic zero. -/
theorem pos_excluded_p_0333_solution {R : Type*} [Field R] [CharZero R] (t : R) :
    ∃ v, NormSystem (n := 6) ![0, 3, 3, 3] ![0, 1, 2, 3] t v :=
  ⟨_, pos_excluded_p_0333_cert.normSystem (by norm_num) t⟩

/-- The branch `e = [0, 3, 1, 5]`, involution `[0, 1, 3, 2]` (`ε = +1`) has no non-negative
solution of the integrated identities (C* setting) for `t = 1/d`, `6 * t ^ 2 + 24 * t - 1 = 0`, `t > 0`. -/
theorem pos_excluded_p_0315 {t : ℝ} (ht : 6 * t ^ 2 + 24 * t - 1 = 0) (htpos : 0 < t)
    (v : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ) (hv : ∀ r s t' u, 0 ≤ v r s t' u) :
    ¬ NormSystem (n := 6) ![0, 3, 1, 5] ![0, 1, 3, 2] t v := by
  intro H
  have htlo : ((206207/5000000) : ℝ) < t := by nlinarith
  have hthi : t < ((82483/2000000) : ℝ) := by nlinarith
  have e0 := H.p4 0 0
  norm_num [Fin.sum_univ_four] at e0
  have e1 := H.p4 0 1
  norm_num [Fin.sum_univ_four] at e1
  have e2 := H.p4 0 2
  norm_num [Fin.sum_univ_four] at e2
  have e3 := H.p4 0 3
  norm_num [Fin.sum_univ_four] at e3
  have e4 := H.p4 1 0
  norm_num [Fin.sum_univ_four] at e4
  have e5 := H.p4 1 1
  norm_num [Fin.sum_univ_four] at e5
  have e6 := H.p4 1 2
  norm_num [Fin.sum_univ_four] at e6
  have e7 := H.p4 1 3
  norm_num [Fin.sum_univ_four] at e7
  have e8 := H.p4 2 0
  norm_num [Fin.sum_univ_four] at e8
  have e9 := H.p4 2 1
  norm_num [Fin.sum_univ_four] at e9
  have e10 := H.p4 2 2
  norm_num [Fin.sum_univ_four] at e10
  have e11 := H.p4 2 3
  norm_num [Fin.sum_univ_four] at e11
  have e12 := H.p4 3 0
  norm_num [Fin.sum_univ_four] at e12
  have e13 := H.p4 3 1
  norm_num [Fin.sum_univ_four] at e13
  have e14 := H.p4 3 2
  norm_num [Fin.sum_univ_four] at e14
  have e15 := H.p4 3 3
  norm_num [Fin.sum_univ_four] at e15
  have e16 := H.p5 0 0
  norm_num [Fin.sum_univ_four] at e16
  have e17 := H.p5 0 1
  norm_num [Fin.sum_univ_four] at e17
  have e18 := H.p5 0 2
  norm_num [Fin.sum_univ_four] at e18
  have e19 := H.p5 0 3
  norm_num [Fin.sum_univ_four] at e19
  have e20 := H.p5 1 0
  norm_num [Fin.sum_univ_four] at e20
  have e21 := H.p5 1 1
  norm_num [Fin.sum_univ_four] at e21
  have e22 := H.p5 1 2
  norm_num [Fin.sum_univ_four] at e22
  have e23 := H.p5 1 3
  norm_num [Fin.sum_univ_four] at e23
  have e24 := H.p5 2 0
  norm_num [Fin.sum_univ_four] at e24
  have e25 := H.p5 2 1
  norm_num [Fin.sum_univ_four] at e25
  have e26 := H.p5 2 2
  norm_num [Fin.sum_univ_four] at e26
  have e27 := H.p5 2 3
  norm_num [Fin.sum_univ_four] at e27
  have e28 := H.p5 3 0
  norm_num [Fin.sum_univ_four] at e28
  have e29 := H.p5 3 1
  norm_num [Fin.sum_univ_four] at e29
  have e30 := H.p5 3 2
  norm_num [Fin.sum_univ_four] at e30
  have e31 := H.p5 3 3
  norm_num [Fin.sum_univ_four] at e31
  have z1 : v 0 0 0 1 = 0 := H.sel 0 0 0 1 (by decide)
  have z2 : v 0 0 0 2 = 0 := H.sel 0 0 0 2 (by decide)
  have z3 : v 0 0 0 3 = 0 := H.sel 0 0 0 3 (by decide)
  have z4 : v 0 0 1 0 = 0 := H.sel 0 0 1 0 (by decide)
  have z6 : v 0 0 1 2 = 0 := H.sel 0 0 1 2 (by decide)
  have z7 : v 0 0 1 3 = 0 := H.sel 0 0 1 3 (by decide)
  have z8 : v 0 0 2 0 = 0 := H.sel 0 0 2 0 (by decide)
  have z9 : v 0 0 2 1 = 0 := H.sel 0 0 2 1 (by decide)
  have z10 : v 0 0 2 2 = 0 := H.sel 0 0 2 2 (by decide)
  have z12 : v 0 0 3 0 = 0 := H.sel 0 0 3 0 (by decide)
  have z13 : v 0 0 3 1 = 0 := H.sel 0 0 3 1 (by decide)
  have h14 : v 0 0 3 2 = v 0 0 2 3 := (H.p1 2 0 0 2).symm.trans ((H.p7 0 0 2 3).symm)
  have z15 : v 0 0 3 3 = 0 := H.sel 0 0 3 3 (by decide)
  have z16 : v 0 1 0 0 = 0 := H.sel 0 1 0 0 (by decide)
  have z18 : v 0 1 0 2 = 0 := H.sel 0 1 0 2 (by decide)
  have z19 : v 0 1 0 3 = 0 := H.sel 0 1 0 3 (by decide)
  have h20 : v 0 1 1 0 = v 0 0 1 1 := (H.p8 0 0 1 1).symm
  have z22 : v 0 1 1 2 = 0 := H.sel 0 1 1 2 (by decide)
  have z23 : v 0 1 1 3 = 0 := H.sel 0 1 1 3 (by decide)
  have z24 : v 0 1 2 0 = 0 := H.sel 0 1 2 0 (by decide)
  have z26 : v 0 1 2 2 = 0 := H.sel 0 1 2 2 (by decide)
  have z27 : v 0 1 2 3 = 0 := H.sel 0 1 2 3 (by decide)
  have z28 : v 0 1 3 0 = 0 := H.sel 0 1 3 0 (by decide)
  have z30 : v 0 1 3 2 = 0 := H.sel 0 1 3 2 (by decide)
  have z31 : v 0 1 3 3 = 0 := H.sel 0 1 3 3 (by decide)
  have z32 : v 0 2 0 0 = 0 := H.sel 0 2 0 0 (by decide)
  have z33 : v 0 2 0 1 = 0 := H.sel 0 2 0 1 (by decide)
  have h34 : v 0 2 0 2 = v 0 0 2 3 := (H.p7 0 2 0 2).trans ((H.p1 0 0 2 3).symm)
  have z35 : v 0 2 0 3 = 0 := H.sel 0 2 0 3 (by decide)
  have z36 : v 0 2 1 0 = 0 := H.sel 0 2 1 0 (by decide)
  have z37 : v 0 2 1 1 = 0 := H.sel 0 2 1 1 (by decide)
  have z38 : v 0 2 1 2 = 0 := H.sel 0 2 1 2 (by decide)
  have z39 : v 0 2 1 3 = 0 := H.sel 0 2 1 3 (by decide)
  have h40 : v 0 2 2 0 = v 0 0 2 3 := (H.p9 0 2 2 0).trans (H.p1 3 0 0 3)
  have z41 : v 0 2 2 1 = 0 := H.sel 0 2 2 1 (by decide)
  have z42 : v 0 2 2 2 = 0 := H.sel 0 2 2 2 (by decide)
  have z43 : v 0 2 2 3 = 0 := H.sel 0 2 2 3 (by decide)
  have z44 : v 0 2 3 0 = 0 := H.sel 0 2 3 0 (by decide)
  have z45 : v 0 2 3 1 = 0 := H.sel 0 2 3 1 (by decide)
  have z46 : v 0 2 3 2 = 0 := H.sel 0 2 3 2 (by decide)
  have z47 : v 0 2 3 3 = 0 := H.sel 0 2 3 3 (by decide)
  have z48 : v 0 3 0 0 = 0 := H.sel 0 3 0 0 (by decide)
  have z49 : v 0 3 0 1 = 0 := H.sel 0 3 0 1 (by decide)
  have z50 : v 0 3 0 2 = 0 := H.sel 0 3 0 2 (by decide)
  have h51 : v 0 3 0 3 = v 0 0 2 3 := (H.p1 0 0 2 3).symm
  have z52 : v 0 3 1 0 = 0 := H.sel 0 3 1 0 (by decide)
  have z53 : v 0 3 1 1 = 0 := H.sel 0 3 1 1 (by decide)
  have z54 : v 0 3 1 2 = 0 := H.sel 0 3 1 2 (by decide)
  have z55 : v 0 3 1 3 = 0 := H.sel 0 3 1 3 (by decide)
  have z56 : v 0 3 2 0 = 0 := H.sel 0 3 2 0 (by decide)
  have z57 : v 0 3 2 1 = 0 := H.sel 0 3 2 1 (by decide)
  have z58 : v 0 3 2 2 = 0 := H.sel 0 3 2 2 (by decide)
  have z59 : v 0 3 2 3 = 0 := H.sel 0 3 2 3 (by decide)
  have h60 : v 0 3 3 0 = v 0 0 2 3 := (H.p8 0 0 2 3).symm
  have z61 : v 0 3 3 1 = 0 := H.sel 0 3 3 1 (by decide)
  have z62 : v 0 3 3 2 = 0 := H.sel 0 3 3 2 (by decide)
  have z63 : v 0 3 3 3 = 0 := H.sel 0 3 3 3 (by decide)
  have z64 : v 1 0 0 0 = 0 := H.sel 1 0 0 0 (by decide)
  have h65 : v 1 0 0 1 = v 0 0 1 1 := (H.p7 0 0 1 1).symm
  have z66 : v 1 0 0 2 = 0 := H.sel 1 0 0 2 (by decide)
  have z67 : v 1 0 0 3 = 0 := H.sel 1 0 0 3 (by decide)
  have h68 : v 1 0 1 0 = v 0 0 1 1 := (H.p1 1 0 1 0).trans ((H.p8 0 0 1 1).symm)
  have z69 : v 1 0 1 1 = 0 := H.sel 1 0 1 1 (by decide)
  have z70 : v 1 0 1 2 = 0 := H.sel 1 0 1 2 (by decide)
  have z71 : v 1 0 1 3 = 0 := H.sel 1 0 1 3 (by decide)
  have z72 : v 1 0 2 0 = 0 := H.sel 1 0 2 0 (by decide)
  have z73 : v 1 0 2 1 = 0 := H.sel 1 0 2 1 (by decide)
  have z74 : v 1 0 2 2 = 0 := H.sel 1 0 2 2 (by decide)
  have z75 : v 1 0 2 3 = 0 := H.sel 1 0 2 3 (by decide)
  have z76 : v 1 0 3 0 = 0 := H.sel 1 0 3 0 (by decide)
  have z77 : v 1 0 3 1 = 0 := H.sel 1 0 3 1 (by decide)
  have z78 : v 1 0 3 2 = 0 := H.sel 1 0 3 2 (by decide)
  have z79 : v 1 0 3 3 = 0 := H.sel 1 0 3 3 (by decide)
  have h80 : v 1 1 0 0 = v 0 0 1 1 := (H.p9 0 0 1 1).symm
  have z82 : v 1 1 0 2 = 0 := H.sel 1 1 0 2 (by decide)
  have z83 : v 1 1 0 3 = 0 := H.sel 1 1 0 3 (by decide)
  have z84 : v 1 1 1 0 = 0 := H.sel 1 1 1 0 (by decide)
  have z86 : v 1 1 1 2 = 0 := H.sel 1 1 1 2 (by decide)
  have z87 : v 1 1 1 3 = 0 := H.sel 1 1 1 3 (by decide)
  have z88 : v 1 1 2 0 = 0 := H.sel 1 1 2 0 (by decide)
  have z90 : v 1 1 2 2 = 0 := H.sel 1 1 2 2 (by decide)
  have z92 : v 1 1 3 0 = 0 := H.sel 1 1 3 0 (by decide)
  have h94 : v 1 1 3 2 = v 1 1 2 3 := (H.p1 2 1 1 2).symm.trans ((H.p7 1 1 2 3).symm)
  have z95 : v 1 1 3 3 = 0 := H.sel 1 1 3 3 (by decide)
  have z96 : v 1 2 0 0 = 0 := H.sel 1 2 0 0 (by decide)
  have z97 : v 1 2 0 1 = 0 := H.sel 1 2 0 1 (by decide)
  have z98 : v 1 2 0 2 = 0 := H.sel 1 2 0 2 (by decide)
  have z99 : v 1 2 0 3 = 0 := H.sel 1 2 0 3 (by decide)
  have z100 : v 1 2 1 0 = 0 := H.sel 1 2 1 0 (by decide)
  have z101 : v 1 2 1 1 = 0 := H.sel 1 2 1 1 (by decide)
  have h102 : v 1 2 1 2 = v 1 1 2 3 := (H.p7 1 2 1 2).trans ((H.p1 1 1 2 3).symm)
  have z103 : v 1 2 1 3 = 0 := H.sel 1 2 1 3 (by decide)
  have z104 : v 1 2 2 0 = 0 := H.sel 1 2 2 0 (by decide)
  have h105 : v 1 2 2 1 = v 1 1 2 3 := (H.p9 1 2 2 1).trans (H.p1 3 1 1 3)
  have z106 : v 1 2 2 2 = 0 := H.sel 1 2 2 2 (by decide)
  have z107 : v 1 2 2 3 = 0 := H.sel 1 2 2 3 (by decide)
  have z108 : v 1 2 3 0 = 0 := H.sel 1 2 3 0 (by decide)
  have z109 : v 1 2 3 1 = 0 := H.sel 1 2 3 1 (by decide)
  have z110 : v 1 2 3 2 = 0 := H.sel 1 2 3 2 (by decide)
  have z112 : v 1 3 0 0 = 0 := H.sel 1 3 0 0 (by decide)
  have z113 : v 1 3 0 1 = 0 := H.sel 1 3 0 1 (by decide)
  have z114 : v 1 3 0 2 = 0 := H.sel 1 3 0 2 (by decide)
  have z115 : v 1 3 0 3 = 0 := H.sel 1 3 0 3 (by decide)
  have z116 : v 1 3 1 0 = 0 := H.sel 1 3 1 0 (by decide)
  have z117 : v 1 3 1 1 = 0 := H.sel 1 3 1 1 (by decide)
  have z118 : v 1 3 1 2 = 0 := H.sel 1 3 1 2 (by decide)
  have h119 : v 1 3 1 3 = v 1 1 2 3 := (H.p1 1 1 2 3).symm
  have z120 : v 1 3 2 0 = 0 := H.sel 1 3 2 0 (by decide)
  have z121 : v 1 3 2 1 = 0 := H.sel 1 3 2 1 (by decide)
  have h122 : v 1 3 2 2 = v 1 2 3 3 := (H.p8 1 2 3 3).symm
  have z123 : v 1 3 2 3 = 0 := H.sel 1 3 2 3 (by decide)
  have z124 : v 1 3 3 0 = 0 := H.sel 1 3 3 0 (by decide)
  have h125 : v 1 3 3 1 = v 1 1 2 3 := (H.p8 1 1 2 3).symm
  have z126 : v 1 3 3 2 = 0 := H.sel 1 3 3 2 (by decide)
  have z127 : v 1 3 3 3 = 0 := H.sel 1 3 3 3 (by decide)
  have z128 : v 2 0 0 0 = 0 := H.sel 2 0 0 0 (by decide)
  have z129 : v 2 0 0 1 = 0 := H.sel 2 0 0 1 (by decide)
  have h130 : v 2 0 0 2 = v 0 0 2 3 := (H.p7 0 0 2 3).symm
  have z131 : v 2 0 0 3 = 0 := H.sel 2 0 0 3 (by decide)
  have z132 : v 2 0 1 0 = 0 := H.sel 2 0 1 0 (by decide)
  have z133 : v 2 0 1 1 = 0 := H.sel 2 0 1 1 (by decide)
  have z134 : v 2 0 1 2 = 0 := H.sel 2 0 1 2 (by decide)
  have z135 : v 2 0 1 3 = 0 := H.sel 2 0 1 3 (by decide)
  have h136 : v 2 0 2 0 = v 0 0 2 3 := (H.p1 2 0 2 0).trans ((H.p8 0 0 2 3).symm)
  have z137 : v 2 0 2 1 = 0 := H.sel 2 0 2 1 (by decide)
  have z138 : v 2 0 2 2 = 0 := H.sel 2 0 2 2 (by decide)
  have z139 : v 2 0 2 3 = 0 := H.sel 2 0 2 3 (by decide)
  have z140 : v 2 0 3 0 = 0 := H.sel 2 0 3 0 (by decide)
  have z141 : v 2 0 3 1 = 0 := H.sel 2 0 3 1 (by decide)
  have z142 : v 2 0 3 2 = 0 := H.sel 2 0 3 2 (by decide)
  have z143 : v 2 0 3 3 = 0 := H.sel 2 0 3 3 (by decide)
  have z144 : v 2 1 0 0 = 0 := H.sel 2 1 0 0 (by decide)
  have z146 : v 2 1 0 2 = 0 := H.sel 2 1 0 2 (by decide)
  have z147 : v 2 1 0 3 = 0 := H.sel 2 1 0 3 (by decide)
  have z148 : v 2 1 1 0 = 0 := H.sel 2 1 1 0 (by decide)
  have h150 : v 2 1 1 2 = v 1 1 2 3 := (H.p7 1 1 2 3).symm
  have z151 : v 2 1 1 3 = 0 := H.sel 2 1 1 3 (by decide)
  have z152 : v 2 1 2 0 = 0 := H.sel 2 1 2 0 (by decide)
  have z154 : v 2 1 2 2 = 0 := H.sel 2 1 2 2 (by decide)
  have z155 : v 2 1 2 3 = 0 := H.sel 2 1 2 3 (by decide)
  have z156 : v 2 1 3 0 = 0 := H.sel 2 1 3 0 (by decide)
  have z158 : v 2 1 3 2 = 0 := H.sel 2 1 3 2 (by decide)
  have h159 : v 2 1 3 3 = v 1 2 3 3 := (H.p1 2 1 3 3)
  have z160 : v 2 2 0 0 = 0 := H.sel 2 2 0 0 (by decide)
  have z161 : v 2 2 0 1 = 0 := H.sel 2 2 0 1 (by decide)
  have z162 : v 2 2 0 2 = 0 := H.sel 2 2 0 2 (by decide)
  have z163 : v 2 2 0 3 = 0 := H.sel 2 2 0 3 (by decide)
  have z164 : v 2 2 1 0 = 0 := H.sel 2 2 1 0 (by decide)
  have z165 : v 2 2 1 1 = 0 := H.sel 2 2 1 1 (by decide)
  have z166 : v 2 2 1 2 = 0 := H.sel 2 2 1 2 (by decide)
  have h167 : v 2 2 1 3 = v 1 2 3 3 := (H.p1 1 2 3 3).symm
  have z168 : v 2 2 2 0 = 0 := H.sel 2 2 2 0 (by decide)
  have z169 : v 2 2 2 1 = 0 := H.sel 2 2 2 1 (by decide)
  have z171 : v 2 2 2 3 = 0 := H.sel 2 2 2 3 (by decide)
  have z172 : v 2 2 3 0 = 0 := H.sel 2 2 3 0 (by decide)
  have h173 : v 2 2 3 1 = v 1 2 3 3 := (H.p9 2 1 3 3).symm.trans (H.p1 2 1 3 3)
  have z174 : v 2 2 3 2 = 0 := H.sel 2 2 3 2 (by decide)
  have z175 : v 2 2 3 3 = 0 := H.sel 2 2 3 3 (by decide)
  have h176 : v 2 3 0 0 = v 0 0 2 3 := (H.p8 2 3 0 0).trans (H.p1 3 0 0 3)
  have z177 : v 2 3 0 1 = 0 := H.sel 2 3 0 1 (by decide)
  have z178 : v 2 3 0 2 = 0 := H.sel 2 3 0 2 (by decide)
  have z179 : v 2 3 0 3 = 0 := H.sel 2 3 0 3 (by decide)
  have z180 : v 2 3 1 0 = 0 := H.sel 2 3 1 0 (by decide)
  have h181 : v 2 3 1 1 = v 1 1 2 3 := (H.p8 2 3 1 1).trans (H.p1 3 1 1 3)
  have z182 : v 2 3 1 2 = 0 := H.sel 2 3 1 2 (by decide)
  have z183 : v 2 3 1 3 = 0 := H.sel 2 3 1 3 (by decide)
  have z184 : v 2 3 2 0 = 0 := H.sel 2 3 2 0 (by decide)
  have z185 : v 2 3 2 1 = 0 := H.sel 2 3 2 1 (by decide)
  have z186 : v 2 3 2 2 = 0 := H.sel 2 3 2 2 (by decide)
  have h187 : v 2 3 2 3 = v 2 2 2 2 := (H.p7 2 2 2 2).symm
  have z188 : v 2 3 3 0 = 0 := H.sel 2 3 3 0 (by decide)
  have z189 : v 2 3 3 1 = 0 := H.sel 2 3 3 1 (by decide)
  have h190 : v 2 3 3 2 = v 2 2 2 2 := (H.p1 2 2 2 2).symm
  have z191 : v 2 3 3 3 = 0 := H.sel 2 3 3 3 (by decide)
  have z192 : v 3 0 0 0 = 0 := H.sel 3 0 0 0 (by decide)
  have z193 : v 3 0 0 1 = 0 := H.sel 3 0 0 1 (by decide)
  have z194 : v 3 0 0 2 = 0 := H.sel 3 0 0 2 (by decide)
  have h195 : v 3 0 0 3 = v 0 0 2 3 := (H.p1 3 0 0 3)
  have z196 : v 3 0 1 0 = 0 := H.sel 3 0 1 0 (by decide)
  have z197 : v 3 0 1 1 = 0 := H.sel 3 0 1 1 (by decide)
  have z198 : v 3 0 1 2 = 0 := H.sel 3 0 1 2 (by decide)
  have z199 : v 3 0 1 3 = 0 := H.sel 3 0 1 3 (by decide)
  have z200 : v 3 0 2 0 = 0 := H.sel 3 0 2 0 (by decide)
  have z201 : v 3 0 2 1 = 0 := H.sel 3 0 2 1 (by decide)
  have z202 : v 3 0 2 2 = 0 := H.sel 3 0 2 2 (by decide)
  have z203 : v 3 0 2 3 = 0 := H.sel 3 0 2 3 (by decide)
  have h204 : v 3 0 3 0 = v 0 0 2 3 := (H.p8 2 0 2 0).symm.trans ((H.p1 2 0 2 0).trans ((H.p8 0 0 2 3).symm))
  have z205 : v 3 0 3 1 = 0 := H.sel 3 0 3 1 (by decide)
  have z206 : v 3 0 3 2 = 0 := H.sel 3 0 3 2 (by decide)
  have z207 : v 3 0 3 3 = 0 := H.sel 3 0 3 3 (by decide)
  have z208 : v 3 1 0 0 = 0 := H.sel 3 1 0 0 (by decide)
  have z210 : v 3 1 0 2 = 0 := H.sel 3 1 0 2 (by decide)
  have z211 : v 3 1 0 3 = 0 := H.sel 3 1 0 3 (by decide)
  have z212 : v 3 1 1 0 = 0 := H.sel 3 1 1 0 (by decide)
  have z214 : v 3 1 1 2 = 0 := H.sel 3 1 1 2 (by decide)
  have h215 : v 3 1 1 3 = v 1 1 2 3 := (H.p1 3 1 1 3)
  have z216 : v 3 1 2 0 = 0 := H.sel 3 1 2 0 (by decide)
  have h218 : v 3 1 2 2 = v 1 2 3 3 := (H.p1 3 3 1 2).symm.trans ((H.p7 1 2 3 3).symm)
  have z219 : v 3 1 2 3 = 0 := H.sel 3 1 2 3 (by decide)
  have z220 : v 3 1 3 0 = 0 := H.sel 3 1 3 0 (by decide)
  have z222 : v 3 1 3 2 = 0 := H.sel 3 1 3 2 (by decide)
  have z223 : v 3 1 3 3 = 0 := H.sel 3 1 3 3 (by decide)
  have h224 : v 3 2 0 0 = v 0 0 2 3 := (H.p9 0 0 2 3).symm
  have z225 : v 3 2 0 1 = 0 := H.sel 3 2 0 1 (by decide)
  have z226 : v 3 2 0 2 = 0 := H.sel 3 2 0 2 (by decide)
  have z227 : v 3 2 0 3 = 0 := H.sel 3 2 0 3 (by decide)
  have z228 : v 3 2 1 0 = 0 := H.sel 3 2 1 0 (by decide)
  have h229 : v 3 2 1 1 = v 1 1 2 3 := (H.p9 1 1 2 3).symm
  have z230 : v 3 2 1 2 = 0 := H.sel 3 2 1 2 (by decide)
  have z231 : v 3 2 1 3 = 0 := H.sel 3 2 1 3 (by decide)
  have z232 : v 3 2 2 0 = 0 := H.sel 3 2 2 0 (by decide)
  have z233 : v 3 2 2 1 = 0 := H.sel 3 2 2 1 (by decide)
  have z234 : v 3 2 2 2 = 0 := H.sel 3 2 2 2 (by decide)
  have h235 : v 3 2 2 3 = v 2 2 2 2 := (H.p7 2 3 3 2).symm.trans ((H.p1 2 2 2 2).symm)
  have z236 : v 3 2 3 0 = 0 := H.sel 3 2 3 0 (by decide)
  have z237 : v 3 2 3 1 = 0 := H.sel 3 2 3 1 (by decide)
  have h238 : v 3 2 3 2 = v 2 2 2 2 := (H.p8 2 2 2 2).symm
  have z239 : v 3 2 3 3 = 0 := H.sel 3 2 3 3 (by decide)
  have z240 : v 3 3 0 0 = 0 := H.sel 3 3 0 0 (by decide)
  have z241 : v 3 3 0 1 = 0 := H.sel 3 3 0 1 (by decide)
  have z242 : v 3 3 0 2 = 0 := H.sel 3 3 0 2 (by decide)
  have z243 : v 3 3 0 3 = 0 := H.sel 3 3 0 3 (by decide)
  have z244 : v 3 3 1 0 = 0 := H.sel 3 3 1 0 (by decide)
  have z245 : v 3 3 1 1 = 0 := H.sel 3 3 1 1 (by decide)
  have h246 : v 3 3 1 2 = v 1 2 3 3 := (H.p7 1 2 3 3).symm
  have z247 : v 3 3 1 3 = 0 := H.sel 3 3 1 3 (by decide)
  have z248 : v 3 3 2 0 = 0 := H.sel 3 3 2 0 (by decide)
  have h249 : v 3 3 2 1 = v 1 2 3 3 := (H.p8 2 1 3 3).symm.trans (H.p1 2 1 3 3)
  have z250 : v 3 3 2 2 = 0 := H.sel 3 3 2 2 (by decide)
  have z251 : v 3 3 2 3 = 0 := H.sel 3 3 2 3 (by decide)
  have z252 : v 3 3 3 0 = 0 := H.sel 3 3 3 0 (by decide)
  have z253 : v 3 3 3 1 = 0 := H.sel 3 3 3 1 (by decide)
  have z254 : v 3 3 3 2 = 0 := H.sel 3 3 3 2 (by decide)
  have h255 : v 3 3 3 3 = v 2 2 2 2 := (H.p9 2 2 2 2).symm
  have key : (8) * v 0 0 0 0 = (-4) + (-8) * t := by
    linear_combination (9) * e0 + (-1) * e1 + (-1) * e2 + (-1) * e3 + (-1) * e4 + (1) * e5 + (7) * e6 + (-1) * e7 + (-1) * e8 + (-1) * e9 + (3) * e10 + (3) * e11 + (-1) * e12 + (-1) * e13 + (-1) * e14 + (-1) * e15 + (-1) * e16 + (-1) * e17 + (-1) * e18 + (-1) * e19 + (-1) * e20 + (-1) * e21 + (-1) * e22 + (-1) * e23 + (-1) * e24 + (-1) * e25 + (-1) * e26 + (-1) * e27 + (-1) * e28 + (-1) * e29 + (-1) * e30 + (-1) * e31 + (2) * z1 + (2) * z2 + (2) * z3 + (-8) * z4 + (2) * z6 + (2) * z7 + (-8) * z8 + (2) * z9 + (2) * z10 + (-8) * z12 + (2) * z13 + (2) * h14 + (2) * z15 + (2) * z16 + (-6) * z18 + (2) * z19 + (2) * h20 + (-6) * z22 + (2) * z23 + (2) * z24 + (-6) * z26 + (2) * z27 + (2) * z28 + (-6) * z30 + (2) * z31 + (2) * z32 + (2) * z33 + (-2) * h34 + (-2) * z35 + (2) * z36 + (2) * z37 + (-2) * z38 + (-2) * z39 + (2) * h40 + (2) * z41 + (-2) * z42 + (-2) * z43 + (2) * z44 + (2) * z45 + (-2) * z46 + (-2) * z47 + (2) * z48 + (2) * z49 + (2) * z50 + (2) * h51 + (2) * z52 + (2) * z53 + (2) * z54 + (2) * z55 + (2) * z56 + (2) * z57 + (2) * z58 + (2) * z59 + (2) * h60 + (2) * z61 + (2) * z62 + (2) * z63 + (-8) * z64 + (2) * h65 + (2) * z66 + (2) * z67 + (-8) * h68 + (2) * z69 + (2) * z70 + (2) * z71 + (-8) * z72 + (2) * z73 + (2) * z74 + (2) * z75 + (-8) * z76 + (2) * z77 + (2) * z78 + (2) * z79 + (2) * h80 + (-6) * z82 + (2) * z83 + (2) * z84 + (-6) * z86 + (2) * z87 + (2) * z88 + (-6) * z90 + (2) * z92 + (-6) * h94 + (2) * z95 + (2) * z96 + (2) * z97 + (-2) * z98 + (-2) * z99 + (2) * z100 + (2) * z101 + (-2) * h102 + (-2) * z103 + (2) * z104 + (2) * h105 + (-2) * z106 + (-2) * z107 + (2) * z108 + (2) * z109 + (-2) * z110 + (2) * z112 + (2) * z113 + (2) * z114 + (2) * z115 + (2) * z116 + (2) * z117 + (2) * z118 + (2) * h119 + (2) * z120 + (2) * z121 + (2) * h122 + (2) * z123 + (2) * z124 + (2) * h125 + (2) * z126 + (2) * z127 + (-8) * z128 + (2) * z129 + (2) * h130 + (2) * z131 + (-8) * z132 + (2) * z133 + (2) * z134 + (2) * z135 + (-8) * h136 + (2) * z137 + (2) * z138 + (2) * z139 + (-8) * z140 + (2) * z141 + (2) * z142 + (2) * z143 + (2) * z144 + (-6) * z146 + (2) * z147 + (2) * z148 + (-6) * h150 + (2) * z151 + (2) * z152 + (-6) * z154 + (2) * z155 + (2) * z156 + (-6) * z158 + (2) * h159 + (2) * z160 + (2) * z161 + (-2) * z162 + (-2) * z163 + (2) * z164 + (2) * z165 + (-2) * z166 + (-2) * h167 + (2) * z168 + (2) * z169 + (-2) * z171 + (2) * z172 + (2) * h173 + (-2) * z174 + (-2) * z175 + (2) * h176 + (2) * z177 + (2) * z178 + (2) * z179 + (2) * z180 + (2) * h181 + (2) * z182 + (2) * z183 + (2) * z184 + (2) * z185 + (2) * z186 + (2) * h187 + (2) * z188 + (2) * z189 + (2) * h190 + (2) * z191 + (-8) * z192 + (2) * z193 + (2) * z194 + (2) * h195 + (-8) * z196 + (2) * z197 + (2) * z198 + (2) * z199 + (-8) * z200 + (2) * z201 + (2) * z202 + (2) * z203 + (-8) * h204 + (2) * z205 + (2) * z206 + (2) * z207 + (2) * z208 + (-6) * z210 + (2) * z211 + (2) * z212 + (-6) * z214 + (2) * h215 + (2) * z216 + (-6) * h218 + (2) * z219 + (2) * z220 + (-6) * z222 + (2) * z223 + (2) * h224 + (2) * z225 + (-2) * z226 + (-2) * z227 + (2) * z228 + (2) * h229 + (-2) * z230 + (-2) * z231 + (2) * z232 + (2) * z233 + (-2) * z234 + (-2) * h235 + (2) * z236 + (2) * z237 + (-2) * h238 + (-2) * z239 + (2) * z240 + (2) * z241 + (2) * z242 + (2) * z243 + (2) * z244 + (2) * z245 + (2) * h246 + (2) * z247 + (2) * z248 + (2) * h249 + (2) * z250 + (2) * z251 + (2) * z252 + (2) * z253 + (2) * z254 + (2) * h255
  linarith [key, hv 0 0 0 0, htlo, hthi]

/-- Table `P` of the witness for the branch `e = [0, 3, 1, 5]`, `bar = [0, 1, 3, 2]`. -/
def pos_excluded_p_0315_P : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℤ := tbl
  [-9, 0, 0, 0, 0, 9, 0, 0, 0, 0, 0, 9, 0, 0, 9, 0, 0, 9, 0, 0, 9, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 9, 0, 0, 0, 0, 0, 9, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 9, 0, 0, 0, 0, 0, 0, 0, 0, 9, 0, 0, 0, 0, 9, 0, 0, 9, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 9, 0, 0, 0, 0, -1, 0, 0, 0, 0, 0, 5, 0, 0, 5, 0, 0, 0, 0, 0, 0, 0, 5, 0, 0, 5, 0, 0, 0, 0, 0, 8, 0, 0, 0, 0, 0, 0, 0, 5, 0, 0, 8, 0, 0, 5, 0, 0, 0, 0, 9, 0, 0, 0, 0, 0, 9, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 5, 0, 0, 5, 0, 0, 0, 0, 0, 8, 0, 0, 0, 0, 0, 0, 0, 8, 0, 0, 2, 0, 0, 8, 0, 0, 9, 0, 0, 0, 0, 5, 0, 0, 0, 0, 0, 2, 0, 0, 2, 0, 0, 0, 0, 9, 0, 0, 0, 0, 0, 0, 0, 0, 9, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 5, 0, 0, 8, 0, 0, 5, 0, 0, 9, 0, 0, 0, 0, 5, 0, 0, 0, 0, 0, 2, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 8, 0, 0, 8, 0, 0, 0, 0, 0, 2]
/-- Table `Q` of the witness for the branch `e = [0, 3, 1, 5]`, `bar = [0, 1, 3, 2]`. -/
def pos_excluded_p_0315_Q : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℤ := tbl
  [-18, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -14, 0, 0, 0, 0, 0, -2, 0, 0, -2, 0, 0, 0, 0, 0, 0, 0, -2, 0, 0, -2, 0, 0, 0, 0, 0, 4, 0, 0, 0, 0, 0, 0, 0, -2, 0, 0, 4, 0, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -2, 0, 0, -2, 0, 0, 0, 0, 0, 4, 0, 0, 0, 0, 0, 0, 0, 4, 0, 0, -8, 0, 0, 4, 0, 0, 0, 0, 0, 0, 0, -2, 0, 0, 0, 0, 0, -8, 0, 0, -8, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -2, 0, 0, 4, 0, 0, -2, 0, 0, 0, 0, 0, 0, 0, -2, 0, 0, 0, 0, 0, -8, 0, 0, -8, 0, 0, 0, 0, 0, 0, 0, 4, 0, 0, 4, 0, 0, 0, 0, 0, -8]
theorem pos_excluded_p_0315_cert : IntCert (n := 6) ![0, 3, 1, 5] ![0, 1, 3, 2] 18 pos_excluded_p_0315_P pos_excluded_p_0315_Q := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> decide
/-- The branch `e = [0, 3, 1, 5]`, involution `[0, 1, 3, 2]` (`ε = +1`) survives the integrated
identities: an explicit solution, affine in `t`, over any field of characteristic zero. -/
theorem pos_excluded_p_0315_solution {R : Type*} [Field R] [CharZero R] (t : R) :
    ∃ v, NormSystem (n := 6) ![0, 3, 1, 5] ![0, 1, 3, 2] t v :=
  ⟨_, pos_excluded_p_0315_cert.normSystem (by norm_num) t⟩

/-- The branch `e = [0, 3, 2, 4]`, involution `[0, 1, 3, 2]` (`ε = +1`) has no non-negative
solution of the integrated identities (C* setting) for `t = 1/d`, `6 * t ^ 2 + 24 * t - 1 = 0`, `t > 0`. -/
theorem pos_excluded_p_0324 {t : ℝ} (ht : 6 * t ^ 2 + 24 * t - 1 = 0) (htpos : 0 < t)
    (v : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℝ) (hv : ∀ r s t' u, 0 ≤ v r s t' u) :
    ¬ NormSystem (n := 6) ![0, 3, 2, 4] ![0, 1, 3, 2] t v := by
  intro H
  have htlo : ((206207/5000000) : ℝ) < t := by nlinarith
  have hthi : t < ((82483/2000000) : ℝ) := by nlinarith
  have e0 := H.p4 0 0
  norm_num [Fin.sum_univ_four] at e0
  have e1 := H.p4 0 1
  norm_num [Fin.sum_univ_four] at e1
  have e2 := H.p4 0 2
  norm_num [Fin.sum_univ_four] at e2
  have e3 := H.p4 0 3
  norm_num [Fin.sum_univ_four] at e3
  have e4 := H.p4 1 0
  norm_num [Fin.sum_univ_four] at e4
  have e5 := H.p4 1 1
  norm_num [Fin.sum_univ_four] at e5
  have e6 := H.p4 1 2
  norm_num [Fin.sum_univ_four] at e6
  have e7 := H.p4 1 3
  norm_num [Fin.sum_univ_four] at e7
  have e8 := H.p4 2 0
  norm_num [Fin.sum_univ_four] at e8
  have e9 := H.p4 2 1
  norm_num [Fin.sum_univ_four] at e9
  have e10 := H.p4 2 2
  norm_num [Fin.sum_univ_four] at e10
  have e11 := H.p4 2 3
  norm_num [Fin.sum_univ_four] at e11
  have e12 := H.p4 3 0
  norm_num [Fin.sum_univ_four] at e12
  have e13 := H.p4 3 1
  norm_num [Fin.sum_univ_four] at e13
  have e14 := H.p4 3 2
  norm_num [Fin.sum_univ_four] at e14
  have e15 := H.p4 3 3
  norm_num [Fin.sum_univ_four] at e15
  have e16 := H.p5 0 0
  norm_num [Fin.sum_univ_four] at e16
  have e17 := H.p5 0 1
  norm_num [Fin.sum_univ_four] at e17
  have e18 := H.p5 0 2
  norm_num [Fin.sum_univ_four] at e18
  have e19 := H.p5 0 3
  norm_num [Fin.sum_univ_four] at e19
  have e20 := H.p5 1 0
  norm_num [Fin.sum_univ_four] at e20
  have e21 := H.p5 1 1
  norm_num [Fin.sum_univ_four] at e21
  have e22 := H.p5 1 2
  norm_num [Fin.sum_univ_four] at e22
  have e23 := H.p5 1 3
  norm_num [Fin.sum_univ_four] at e23
  have e24 := H.p5 2 0
  norm_num [Fin.sum_univ_four] at e24
  have e25 := H.p5 2 1
  norm_num [Fin.sum_univ_four] at e25
  have e26 := H.p5 2 2
  norm_num [Fin.sum_univ_four] at e26
  have e27 := H.p5 2 3
  norm_num [Fin.sum_univ_four] at e27
  have e28 := H.p5 3 0
  norm_num [Fin.sum_univ_four] at e28
  have e29 := H.p5 3 1
  norm_num [Fin.sum_univ_four] at e29
  have e30 := H.p5 3 2
  norm_num [Fin.sum_univ_four] at e30
  have e31 := H.p5 3 3
  norm_num [Fin.sum_univ_four] at e31
  have z1 : v 0 0 0 1 = 0 := H.sel 0 0 0 1 (by decide)
  have z2 : v 0 0 0 2 = 0 := H.sel 0 0 0 2 (by decide)
  have z3 : v 0 0 0 3 = 0 := H.sel 0 0 0 3 (by decide)
  have z6 : v 0 0 1 2 = 0 := H.sel 0 0 1 2 (by decide)
  have z7 : v 0 0 1 3 = 0 := H.sel 0 0 1 3 (by decide)
  have z9 : v 0 0 2 1 = 0 := H.sel 0 0 2 1 (by decide)
  have z10 : v 0 0 2 2 = 0 := H.sel 0 0 2 2 (by decide)
  have z13 : v 0 0 3 1 = 0 := H.sel 0 0 3 1 (by decide)
  have h14 : v 0 0 3 2 = v 0 0 2 3 := (H.p1 2 0 0 2).symm.trans ((H.p7 0 0 2 3).symm)
  have z15 : v 0 0 3 3 = 0 := H.sel 0 0 3 3 (by decide)
  have z16 : v 0 1 0 0 = 0 := H.sel 0 1 0 0 (by decide)
  have h17 : v 0 1 0 1 = v 0 0 1 1 := (H.p1 0 0 1 1).symm
  have z18 : v 0 1 0 2 = 0 := H.sel 0 1 0 2 (by decide)
  have z19 : v 0 1 0 3 = 0 := H.sel 0 1 0 3 (by decide)
  have h20 : v 0 1 1 0 = v 0 0 1 1 := (H.p8 0 0 1 1).symm
  have z21 : v 0 1 1 1 = 0 := H.sel 0 1 1 1 (by decide)
  have z22 : v 0 1 1 2 = 0 := H.sel 0 1 1 2 (by decide)
  have z23 : v 0 1 1 3 = 0 := H.sel 0 1 1 3 (by decide)
  have z24 : v 0 1 2 0 = 0 := H.sel 0 1 2 0 (by decide)
  have z25 : v 0 1 2 1 = 0 := H.sel 0 1 2 1 (by decide)
  have z26 : v 0 1 2 2 = 0 := H.sel 0 1 2 2 (by decide)
  have z27 : v 0 1 2 3 = 0 := H.sel 0 1 2 3 (by decide)
  have z28 : v 0 1 3 0 = 0 := H.sel 0 1 3 0 (by decide)
  have z29 : v 0 1 3 1 = 0 := H.sel 0 1 3 1 (by decide)
  have z30 : v 0 1 3 2 = 0 := H.sel 0 1 3 2 (by decide)
  have z31 : v 0 1 3 3 = 0 := H.sel 0 1 3 3 (by decide)
  have z32 : v 0 2 0 0 = 0 := H.sel 0 2 0 0 (by decide)
  have z33 : v 0 2 0 1 = 0 := H.sel 0 2 0 1 (by decide)
  have h34 : v 0 2 0 2 = v 0 0 2 3 := (H.p7 0 2 0 2).trans ((H.p1 0 0 2 3).symm)
  have z35 : v 0 2 0 3 = 0 := H.sel 0 2 0 3 (by decide)
  have z36 : v 0 2 1 0 = 0 := H.sel 0 2 1 0 (by decide)
  have z37 : v 0 2 1 1 = 0 := H.sel 0 2 1 1 (by decide)
  have z38 : v 0 2 1 2 = 0 := H.sel 0 2 1 2 (by decide)
  have z39 : v 0 2 1 3 = 0 := H.sel 0 2 1 3 (by decide)
  have h40 : v 0 2 2 0 = v 0 0 2 3 := (H.p9 0 2 2 0).trans (H.p1 3 0 0 3)
  have z41 : v 0 2 2 1 = 0 := H.sel 0 2 2 1 (by decide)
  have z42 : v 0 2 2 2 = 0 := H.sel 0 2 2 2 (by decide)
  have z43 : v 0 2 2 3 = 0 := H.sel 0 2 2 3 (by decide)
  have z44 : v 0 2 3 0 = 0 := H.sel 0 2 3 0 (by decide)
  have z45 : v 0 2 3 1 = 0 := H.sel 0 2 3 1 (by decide)
  have z46 : v 0 2 3 2 = 0 := H.sel 0 2 3 2 (by decide)
  have z48 : v 0 3 0 0 = 0 := H.sel 0 3 0 0 (by decide)
  have z49 : v 0 3 0 1 = 0 := H.sel 0 3 0 1 (by decide)
  have z50 : v 0 3 0 2 = 0 := H.sel 0 3 0 2 (by decide)
  have h51 : v 0 3 0 3 = v 0 0 2 3 := (H.p1 0 0 2 3).symm
  have z52 : v 0 3 1 0 = 0 := H.sel 0 3 1 0 (by decide)
  have z53 : v 0 3 1 1 = 0 := H.sel 0 3 1 1 (by decide)
  have z54 : v 0 3 1 2 = 0 := H.sel 0 3 1 2 (by decide)
  have z55 : v 0 3 1 3 = 0 := H.sel 0 3 1 3 (by decide)
  have z56 : v 0 3 2 0 = 0 := H.sel 0 3 2 0 (by decide)
  have z57 : v 0 3 2 1 = 0 := H.sel 0 3 2 1 (by decide)
  have h58 : v 0 3 2 2 = v 0 2 3 3 := (H.p8 0 2 3 3).symm
  have z59 : v 0 3 2 3 = 0 := H.sel 0 3 2 3 (by decide)
  have h60 : v 0 3 3 0 = v 0 0 2 3 := (H.p8 0 0 2 3).symm
  have z61 : v 0 3 3 1 = 0 := H.sel 0 3 3 1 (by decide)
  have z62 : v 0 3 3 2 = 0 := H.sel 0 3 3 2 (by decide)
  have z63 : v 0 3 3 3 = 0 := H.sel 0 3 3 3 (by decide)
  have h65 : v 1 0 0 1 = v 0 0 1 1 := (H.p7 0 0 1 1).symm
  have z66 : v 1 0 0 2 = 0 := H.sel 1 0 0 2 (by decide)
  have z67 : v 1 0 0 3 = 0 := H.sel 1 0 0 3 (by decide)
  have z69 : v 1 0 1 1 = 0 := H.sel 1 0 1 1 (by decide)
  have z70 : v 1 0 1 2 = 0 := H.sel 1 0 1 2 (by decide)
  have z71 : v 1 0 1 3 = 0 := H.sel 1 0 1 3 (by decide)
  have z73 : v 1 0 2 1 = 0 := H.sel 1 0 2 1 (by decide)
  have z74 : v 1 0 2 2 = 0 := H.sel 1 0 2 2 (by decide)
  have z75 : v 1 0 2 3 = 0 := H.sel 1 0 2 3 (by decide)
  have z77 : v 1 0 3 1 = 0 := H.sel 1 0 3 1 (by decide)
  have z78 : v 1 0 3 2 = 0 := H.sel 1 0 3 2 (by decide)
  have z79 : v 1 0 3 3 = 0 := H.sel 1 0 3 3 (by decide)
  have h80 : v 1 1 0 0 = v 0 0 1 1 := (H.p9 0 0 1 1).symm
  have z81 : v 1 1 0 1 = 0 := H.sel 1 1 0 1 (by decide)
  have z82 : v 1 1 0 2 = 0 := H.sel 1 1 0 2 (by decide)
  have z83 : v 1 1 0 3 = 0 := H.sel 1 1 0 3 (by decide)
  have z84 : v 1 1 1 0 = 0 := H.sel 1 1 1 0 (by decide)
  have z86 : v 1 1 1 2 = 0 := H.sel 1 1 1 2 (by decide)
  have z87 : v 1 1 1 3 = 0 := H.sel 1 1 1 3 (by decide)
  have z88 : v 1 1 2 0 = 0 := H.sel 1 1 2 0 (by decide)
  have z89 : v 1 1 2 1 = 0 := H.sel 1 1 2 1 (by decide)
  have z90 : v 1 1 2 2 = 0 := H.sel 1 1 2 2 (by decide)
  have z92 : v 1 1 3 0 = 0 := H.sel 1 1 3 0 (by decide)
  have z93 : v 1 1 3 1 = 0 := H.sel 1 1 3 1 (by decide)
  have h94 : v 1 1 3 2 = v 1 1 2 3 := (H.p1 2 1 1 2).symm.trans ((H.p7 1 1 2 3).symm)
  have z95 : v 1 1 3 3 = 0 := H.sel 1 1 3 3 (by decide)
  have z96 : v 1 2 0 0 = 0 := H.sel 1 2 0 0 (by decide)
  have z97 : v 1 2 0 1 = 0 := H.sel 1 2 0 1 (by decide)
  have z98 : v 1 2 0 2 = 0 := H.sel 1 2 0 2 (by decide)
  have z99 : v 1 2 0 3 = 0 := H.sel 1 2 0 3 (by decide)
  have z100 : v 1 2 1 0 = 0 := H.sel 1 2 1 0 (by decide)
  have z101 : v 1 2 1 1 = 0 := H.sel 1 2 1 1 (by decide)
  have h102 : v 1 2 1 2 = v 1 1 2 3 := (H.p7 1 2 1 2).trans ((H.p1 1 1 2 3).symm)
  have z103 : v 1 2 1 3 = 0 := H.sel 1 2 1 3 (by decide)
  have z104 : v 1 2 2 0 = 0 := H.sel 1 2 2 0 (by decide)
  have h105 : v 1 2 2 1 = v 1 1 2 3 := (H.p9 1 2 2 1).trans (H.p1 3 1 1 3)
  have z106 : v 1 2 2 2 = 0 := H.sel 1 2 2 2 (by decide)
  have z107 : v 1 2 2 3 = 0 := H.sel 1 2 2 3 (by decide)
  have z108 : v 1 2 3 0 = 0 := H.sel 1 2 3 0 (by decide)
  have z109 : v 1 2 3 1 = 0 := H.sel 1 2 3 1 (by decide)
  have z110 : v 1 2 3 2 = 0 := H.sel 1 2 3 2 (by decide)
  have z111 : v 1 2 3 3 = 0 := H.sel 1 2 3 3 (by decide)
  have z112 : v 1 3 0 0 = 0 := H.sel 1 3 0 0 (by decide)
  have z113 : v 1 3 0 1 = 0 := H.sel 1 3 0 1 (by decide)
  have z114 : v 1 3 0 2 = 0 := H.sel 1 3 0 2 (by decide)
  have z115 : v 1 3 0 3 = 0 := H.sel 1 3 0 3 (by decide)
  have z116 : v 1 3 1 0 = 0 := H.sel 1 3 1 0 (by decide)
  have z117 : v 1 3 1 1 = 0 := H.sel 1 3 1 1 (by decide)
  have z118 : v 1 3 1 2 = 0 := H.sel 1 3 1 2 (by decide)
  have h119 : v 1 3 1 3 = v 1 1 2 3 := (H.p1 1 1 2 3).symm
  have z120 : v 1 3 2 0 = 0 := H.sel 1 3 2 0 (by decide)
  have z121 : v 1 3 2 1 = 0 := H.sel 1 3 2 1 (by decide)
  have z122 : v 1 3 2 2 = 0 := H.sel 1 3 2 2 (by decide)
  have z123 : v 1 3 2 3 = 0 := H.sel 1 3 2 3 (by decide)
  have z124 : v 1 3 3 0 = 0 := H.sel 1 3 3 0 (by decide)
  have h125 : v 1 3 3 1 = v 1 1 2 3 := (H.p8 1 1 2 3).symm
  have z126 : v 1 3 3 2 = 0 := H.sel 1 3 3 2 (by decide)
  have z127 : v 1 3 3 3 = 0 := H.sel 1 3 3 3 (by decide)
  have z129 : v 2 0 0 1 = 0 := H.sel 2 0 0 1 (by decide)
  have h130 : v 2 0 0 2 = v 0 0 2 3 := (H.p7 0 0 2 3).symm
  have z131 : v 2 0 0 3 = 0 := H.sel 2 0 0 3 (by decide)
  have z133 : v 2 0 1 1 = 0 := H.sel 2 0 1 1 (by decide)
  have z134 : v 2 0 1 2 = 0 := H.sel 2 0 1 2 (by decide)
  have z135 : v 2 0 1 3 = 0 := H.sel 2 0 1 3 (by decide)
  have z137 : v 2 0 2 1 = 0 := H.sel 2 0 2 1 (by decide)
  have z138 : v 2 0 2 2 = 0 := H.sel 2 0 2 2 (by decide)
  have z139 : v 2 0 2 3 = 0 := H.sel 2 0 2 3 (by decide)
  have z141 : v 2 0 3 1 = 0 := H.sel 2 0 3 1 (by decide)
  have z142 : v 2 0 3 2 = 0 := H.sel 2 0 3 2 (by decide)
  have h143 : v 2 0 3 3 = v 0 2 3 3 := (H.p1 2 0 3 3)
  have z144 : v 2 1 0 0 = 0 := H.sel 2 1 0 0 (by decide)
  have z145 : v 2 1 0 1 = 0 := H.sel 2 1 0 1 (by decide)
  have z146 : v 2 1 0 2 = 0 := H.sel 2 1 0 2 (by decide)
  have z147 : v 2 1 0 3 = 0 := H.sel 2 1 0 3 (by decide)
  have z148 : v 2 1 1 0 = 0 := H.sel 2 1 1 0 (by decide)
  have z149 : v 2 1 1 1 = 0 := H.sel 2 1 1 1 (by decide)
  have h150 : v 2 1 1 2 = v 1 1 2 3 := (H.p7 1 1 2 3).symm
  have z151 : v 2 1 1 3 = 0 := H.sel 2 1 1 3 (by decide)
  have z152 : v 2 1 2 0 = 0 := H.sel 2 1 2 0 (by decide)
  have h153 : v 2 1 2 1 = v 1 1 2 3 := (H.p1 2 1 2 1).trans ((H.p8 1 1 2 3).symm)
  have z154 : v 2 1 2 2 = 0 := H.sel 2 1 2 2 (by decide)
  have z155 : v 2 1 2 3 = 0 := H.sel 2 1 2 3 (by decide)
  have z156 : v 2 1 3 0 = 0 := H.sel 2 1 3 0 (by decide)
  have z157 : v 2 1 3 1 = 0 := H.sel 2 1 3 1 (by decide)
  have z158 : v 2 1 3 2 = 0 := H.sel 2 1 3 2 (by decide)
  have z159 : v 2 1 3 3 = 0 := H.sel 2 1 3 3 (by decide)
  have z160 : v 2 2 0 0 = 0 := H.sel 2 2 0 0 (by decide)
  have z161 : v 2 2 0 1 = 0 := H.sel 2 2 0 1 (by decide)
  have z162 : v 2 2 0 2 = 0 := H.sel 2 2 0 2 (by decide)
  have h163 : v 2 2 0 3 = v 0 2 3 3 := (H.p1 0 2 3 3).symm
  have z164 : v 2 2 1 0 = 0 := H.sel 2 2 1 0 (by decide)
  have z165 : v 2 2 1 1 = 0 := H.sel 2 2 1 1 (by decide)
  have z166 : v 2 2 1 2 = 0 := H.sel 2 2 1 2 (by decide)
  have z167 : v 2 2 1 3 = 0 := H.sel 2 2 1 3 (by decide)
  have z168 : v 2 2 2 0 = 0 := H.sel 2 2 2 0 (by decide)
  have z169 : v 2 2 2 1 = 0 := H.sel 2 2 2 1 (by decide)
  have z171 : v 2 2 2 3 = 0 := H.sel 2 2 2 3 (by decide)
  have h172 : v 2 2 3 0 = v 0 2 3 3 := (H.p9 2 0 3 3).symm.trans (H.p1 2 0 3 3)
  have z173 : v 2 2 3 1 = 0 := H.sel 2 2 3 1 (by decide)
  have z174 : v 2 2 3 2 = 0 := H.sel 2 2 3 2 (by decide)
  have z175 : v 2 2 3 3 = 0 := H.sel 2 2 3 3 (by decide)
  have h176 : v 2 3 0 0 = v 0 0 2 3 := (H.p8 2 3 0 0).trans (H.p1 3 0 0 3)
  have z177 : v 2 3 0 1 = 0 := H.sel 2 3 0 1 (by decide)
  have z178 : v 2 3 0 2 = 0 := H.sel 2 3 0 2 (by decide)
  have z179 : v 2 3 0 3 = 0 := H.sel 2 3 0 3 (by decide)
  have z180 : v 2 3 1 0 = 0 := H.sel 2 3 1 0 (by decide)
  have h181 : v 2 3 1 1 = v 1 1 2 3 := (H.p8 2 3 1 1).trans (H.p1 3 1 1 3)
  have z182 : v 2 3 1 2 = 0 := H.sel 2 3 1 2 (by decide)
  have z183 : v 2 3 1 3 = 0 := H.sel 2 3 1 3 (by decide)
  have z184 : v 2 3 2 0 = 0 := H.sel 2 3 2 0 (by decide)
  have z185 : v 2 3 2 1 = 0 := H.sel 2 3 2 1 (by decide)
  have z186 : v 2 3 2 2 = 0 := H.sel 2 3 2 2 (by decide)
  have h187 : v 2 3 2 3 = v 2 2 2 2 := (H.p7 2 2 2 2).symm
  have z188 : v 2 3 3 0 = 0 := H.sel 2 3 3 0 (by decide)
  have z189 : v 2 3 3 1 = 0 := H.sel 2 3 3 1 (by decide)
  have h190 : v 2 3 3 2 = v 2 2 2 2 := (H.p1 2 2 2 2).symm
  have z191 : v 2 3 3 3 = 0 := H.sel 2 3 3 3 (by decide)
  have z193 : v 3 0 0 1 = 0 := H.sel 3 0 0 1 (by decide)
  have z194 : v 3 0 0 2 = 0 := H.sel 3 0 0 2 (by decide)
  have h195 : v 3 0 0 3 = v 0 0 2 3 := (H.p1 3 0 0 3)
  have z197 : v 3 0 1 1 = 0 := H.sel 3 0 1 1 (by decide)
  have z198 : v 3 0 1 2 = 0 := H.sel 3 0 1 2 (by decide)
  have z199 : v 3 0 1 3 = 0 := H.sel 3 0 1 3 (by decide)
  have z201 : v 3 0 2 1 = 0 := H.sel 3 0 2 1 (by decide)
  have h202 : v 3 0 2 2 = v 0 2 3 3 := (H.p1 3 3 0 2).symm.trans ((H.p7 0 2 3 3).symm)
  have z203 : v 3 0 2 3 = 0 := H.sel 3 0 2 3 (by decide)
  have z205 : v 3 0 3 1 = 0 := H.sel 3 0 3 1 (by decide)
  have z206 : v 3 0 3 2 = 0 := H.sel 3 0 3 2 (by decide)
  have z207 : v 3 0 3 3 = 0 := H.sel 3 0 3 3 (by decide)
  have z208 : v 3 1 0 0 = 0 := H.sel 3 1 0 0 (by decide)
  have z209 : v 3 1 0 1 = 0 := H.sel 3 1 0 1 (by decide)
  have z210 : v 3 1 0 2 = 0 := H.sel 3 1 0 2 (by decide)
  have z211 : v 3 1 0 3 = 0 := H.sel 3 1 0 3 (by decide)
  have z212 : v 3 1 1 0 = 0 := H.sel 3 1 1 0 (by decide)
  have z213 : v 3 1 1 1 = 0 := H.sel 3 1 1 1 (by decide)
  have z214 : v 3 1 1 2 = 0 := H.sel 3 1 1 2 (by decide)
  have h215 : v 3 1 1 3 = v 1 1 2 3 := (H.p1 3 1 1 3)
  have z216 : v 3 1 2 0 = 0 := H.sel 3 1 2 0 (by decide)
  have z217 : v 3 1 2 1 = 0 := H.sel 3 1 2 1 (by decide)
  have z218 : v 3 1 2 2 = 0 := H.sel 3 1 2 2 (by decide)
  have z219 : v 3 1 2 3 = 0 := H.sel 3 1 2 3 (by decide)
  have z220 : v 3 1 3 0 = 0 := H.sel 3 1 3 0 (by decide)
  have h221 : v 3 1 3 1 = v 1 1 2 3 := (H.p8 2 1 2 1).symm.trans ((H.p1 2 1 2 1).trans ((H.p8 1 1 2 3).symm))
  have z222 : v 3 1 3 2 = 0 := H.sel 3 1 3 2 (by decide)
  have z223 : v 3 1 3 3 = 0 := H.sel 3 1 3 3 (by decide)
  have h224 : v 3 2 0 0 = v 0 0 2 3 := (H.p9 0 0 2 3).symm
  have z225 : v 3 2 0 1 = 0 := H.sel 3 2 0 1 (by decide)
  have z226 : v 3 2 0 2 = 0 := H.sel 3 2 0 2 (by decide)
  have z227 : v 3 2 0 3 = 0 := H.sel 3 2 0 3 (by decide)
  have z228 : v 3 2 1 0 = 0 := H.sel 3 2 1 0 (by decide)
  have h229 : v 3 2 1 1 = v 1 1 2 3 := (H.p9 1 1 2 3).symm
  have z230 : v 3 2 1 2 = 0 := H.sel 3 2 1 2 (by decide)
  have z231 : v 3 2 1 3 = 0 := H.sel 3 2 1 3 (by decide)
  have z232 : v 3 2 2 0 = 0 := H.sel 3 2 2 0 (by decide)
  have z233 : v 3 2 2 1 = 0 := H.sel 3 2 2 1 (by decide)
  have z234 : v 3 2 2 2 = 0 := H.sel 3 2 2 2 (by decide)
  have h235 : v 3 2 2 3 = v 2 2 2 2 := (H.p7 2 3 3 2).symm.trans ((H.p1 2 2 2 2).symm)
  have z236 : v 3 2 3 0 = 0 := H.sel 3 2 3 0 (by decide)
  have z237 : v 3 2 3 1 = 0 := H.sel 3 2 3 1 (by decide)
  have h238 : v 3 2 3 2 = v 2 2 2 2 := (H.p8 2 2 2 2).symm
  have z239 : v 3 2 3 3 = 0 := H.sel 3 2 3 3 (by decide)
  have z240 : v 3 3 0 0 = 0 := H.sel 3 3 0 0 (by decide)
  have z241 : v 3 3 0 1 = 0 := H.sel 3 3 0 1 (by decide)
  have h242 : v 3 3 0 2 = v 0 2 3 3 := (H.p7 0 2 3 3).symm
  have z243 : v 3 3 0 3 = 0 := H.sel 3 3 0 3 (by decide)
  have z244 : v 3 3 1 0 = 0 := H.sel 3 3 1 0 (by decide)
  have z245 : v 3 3 1 1 = 0 := H.sel 3 3 1 1 (by decide)
  have z246 : v 3 3 1 2 = 0 := H.sel 3 3 1 2 (by decide)
  have z247 : v 3 3 1 3 = 0 := H.sel 3 3 1 3 (by decide)
  have h248 : v 3 3 2 0 = v 0 2 3 3 := (H.p8 2 0 3 3).symm.trans (H.p1 2 0 3 3)
  have z249 : v 3 3 2 1 = 0 := H.sel 3 3 2 1 (by decide)
  have z250 : v 3 3 2 2 = 0 := H.sel 3 3 2 2 (by decide)
  have z251 : v 3 3 2 3 = 0 := H.sel 3 3 2 3 (by decide)
  have z252 : v 3 3 3 0 = 0 := H.sel 3 3 3 0 (by decide)
  have z253 : v 3 3 3 1 = 0 := H.sel 3 3 3 1 (by decide)
  have z254 : v 3 3 3 2 = 0 := H.sel 3 3 3 2 (by decide)
  have h255 : v 3 3 3 3 = v 2 2 2 2 := (H.p9 2 2 2 2).symm
  have key : (8) * v 1 1 1 1 = (-4) + (-8) * t := by
    linear_combination (1) * e0 + (-1) * e1 + (7) * e2 + (-1) * e3 + (-1) * e4 + (9) * e5 + (-1) * e6 + (-1) * e7 + (-1) * e8 + (-1) * e9 + (3) * e10 + (3) * e11 + (-1) * e12 + (-1) * e13 + (-1) * e14 + (-1) * e15 + (-1) * e16 + (-1) * e17 + (-1) * e18 + (-1) * e19 + (-1) * e20 + (-1) * e21 + (-1) * e22 + (-1) * e23 + (-1) * e24 + (-1) * e25 + (-1) * e26 + (-1) * e27 + (-1) * e28 + (-1) * e29 + (-1) * e30 + (-1) * e31 + (2) * z1 + (-6) * z2 + (2) * z3 + (-6) * z6 + (2) * z7 + (2) * z9 + (-6) * z10 + (2) * z13 + (-6) * h14 + (2) * z15 + (2) * z16 + (-8) * h17 + (2) * z18 + (2) * z19 + (2) * h20 + (-8) * z21 + (2) * z22 + (2) * z23 + (2) * z24 + (-8) * z25 + (2) * z26 + (2) * z27 + (2) * z28 + (-8) * z29 + (2) * z30 + (2) * z31 + (2) * z32 + (2) * z33 + (-2) * h34 + (-2) * z35 + (2) * z36 + (2) * z37 + (-2) * z38 + (-2) * z39 + (2) * h40 + (2) * z41 + (-2) * z42 + (-2) * z43 + (2) * z44 + (2) * z45 + (-2) * z46 + (2) * z48 + (2) * z49 + (2) * z50 + (2) * h51 + (2) * z52 + (2) * z53 + (2) * z54 + (2) * z55 + (2) * z56 + (2) * z57 + (2) * h58 + (2) * z59 + (2) * h60 + (2) * z61 + (2) * z62 + (2) * z63 + (2) * h65 + (-6) * z66 + (2) * z67 + (2) * z69 + (-6) * z70 + (2) * z71 + (2) * z73 + (-6) * z74 + (2) * z75 + (2) * z77 + (-6) * z78 + (2) * z79 + (2) * h80 + (-8) * z81 + (2) * z82 + (2) * z83 + (2) * z84 + (2) * z86 + (2) * z87 + (2) * z88 + (-8) * z89 + (2) * z90 + (2) * z92 + (-8) * z93 + (2) * h94 + (2) * z95 + (2) * z96 + (2) * z97 + (-2) * z98 + (-2) * z99 + (2) * z100 + (2) * z101 + (-2) * h102 + (-2) * z103 + (2) * z104 + (2) * h105 + (-2) * z106 + (-2) * z107 + (2) * z108 + (2) * z109 + (-2) * z110 + (-2) * z111 + (2) * z112 + (2) * z113 + (2) * z114 + (2) * z115 + (2) * z116 + (2) * z117 + (2) * z118 + (2) * h119 + (2) * z120 + (2) * z121 + (2) * z122 + (2) * z123 + (2) * z124 + (2) * h125 + (2) * z126 + (2) * z127 + (2) * z129 + (-6) * h130 + (2) * z131 + (2) * z133 + (-6) * z134 + (2) * z135 + (2) * z137 + (-6) * z138 + (2) * z139 + (2) * z141 + (-6) * z142 + (2) * h143 + (2) * z144 + (-8) * z145 + (2) * z146 + (2) * z147 + (2) * z148 + (-8) * z149 + (2) * h150 + (2) * z151 + (2) * z152 + (-8) * h153 + (2) * z154 + (2) * z155 + (2) * z156 + (-8) * z157 + (2) * z158 + (2) * z159 + (2) * z160 + (2) * z161 + (-2) * z162 + (-2) * h163 + (2) * z164 + (2) * z165 + (-2) * z166 + (-2) * z167 + (2) * z168 + (2) * z169 + (-2) * z171 + (2) * h172 + (2) * z173 + (-2) * z174 + (-2) * z175 + (2) * h176 + (2) * z177 + (2) * z178 + (2) * z179 + (2) * z180 + (2) * h181 + (2) * z182 + (2) * z183 + (2) * z184 + (2) * z185 + (2) * z186 + (2) * h187 + (2) * z188 + (2) * z189 + (2) * h190 + (2) * z191 + (2) * z193 + (-6) * z194 + (2) * h195 + (2) * z197 + (-6) * z198 + (2) * z199 + (2) * z201 + (-6) * h202 + (2) * z203 + (2) * z205 + (-6) * z206 + (2) * z207 + (2) * z208 + (-8) * z209 + (2) * z210 + (2) * z211 + (2) * z212 + (-8) * z213 + (2) * z214 + (2) * h215 + (2) * z216 + (-8) * z217 + (2) * z218 + (2) * z219 + (2) * z220 + (-8) * h221 + (2) * z222 + (2) * z223 + (2) * h224 + (2) * z225 + (-2) * z226 + (-2) * z227 + (2) * z228 + (2) * h229 + (-2) * z230 + (-2) * z231 + (2) * z232 + (2) * z233 + (-2) * z234 + (-2) * h235 + (2) * z236 + (2) * z237 + (-2) * h238 + (-2) * z239 + (2) * z240 + (2) * z241 + (2) * h242 + (2) * z243 + (2) * z244 + (2) * z245 + (2) * z246 + (2) * z247 + (2) * h248 + (2) * z249 + (2) * z250 + (2) * z251 + (2) * z252 + (2) * z253 + (2) * z254 + (2) * h255
  linarith [key, hv 1 1 1 1, htlo, hthi]

/-- Table `P` of the witness for the branch `e = [0, 3, 2, 4]`, `bar = [0, 1, 3, 2]`. -/
def pos_excluded_p_0324_P : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℤ := tbl
  [-1, 0, 0, 0, 0, 9, 0, 0, 0, 0, 0, 5, 0, 0, 5, 0, 0, 9, 0, 0, 9, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 5, 0, 0, 0, 0, 0, 5, 0, 0, 0, 0, 0, 0, 8, 0, 0, 0, 5, 0, 0, 0, 0, 0, 0, 8, 0, 5, 0, 0, 0, 0, 9, 0, 0, 9, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 9, 0, 0, 0, 0, -9, 0, 0, 0, 0, 0, 9, 0, 0, 9, 0, 0, 0, 0, 0, 0, 0, 9, 0, 0, 9, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 9, 0, 0, 0, 0, 0, 9, 0, 0, 0, 0, 5, 0, 0, 0, 0, 0, 5, 0, 0, 0, 0, 0, 0, 8, 0, 0, 0, 0, 0, 0, 9, 0, 0, 9, 0, 0, 0, 0, 0, 0, 0, 0, 0, 8, 0, 0, 0, 0, 0, 0, 2, 0, 8, 0, 0, 0, 5, 0, 0, 0, 0, 9, 0, 0, 0, 0, 0, 2, 0, 0, 2, 0, 0, 0, 0, 5, 0, 0, 0, 0, 0, 0, 8, 0, 5, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 9, 0, 0, 0, 0, 0, 9, 0, 0, 5, 0, 0, 0, 0, 9, 0, 0, 0, 0, 0, 2, 0, 0, 2, 0, 0, 0, 8, 0, 0, 0, 0, 0, 8, 0, 0, 0, 0, 0, 0, 2]
/-- Table `Q` of the witness for the branch `e = [0, 3, 2, 4]`, `bar = [0, 1, 3, 2]`. -/
def pos_excluded_p_0324_Q : Fin 4 → Fin 4 → Fin 4 → Fin 4 → ℤ := tbl
  [-14, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -2, 0, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -2, 0, 0, 0, 0, 0, -2, 0, 0, 0, 0, 0, 0, 4, 0, 0, 0, -2, 0, 0, 0, 0, 0, 0, 4, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -18, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -2, 0, 0, 0, 0, 0, -2, 0, 0, 0, 0, 0, 0, 4, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 4, 0, 0, 0, 0, 0, 0, -8, 0, 4, 0, 0, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -8, 0, 0, -8, 0, 0, 0, 0, -2, 0, 0, 0, 0, 0, 0, 4, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -8, 0, 0, -8, 0, 0, 0, 4, 0, 0, 0, 0, 0, 4, 0, 0, 0, 0, 0, 0, -8]
theorem pos_excluded_p_0324_cert : IntCert (n := 6) ![0, 3, 2, 4] ![0, 1, 3, 2] 18 pos_excluded_p_0324_P pos_excluded_p_0324_Q := by
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> decide
/-- The branch `e = [0, 3, 2, 4]`, involution `[0, 1, 3, 2]` (`ε = +1`) survives the integrated
identities: an explicit solution, affine in `t`, over any field of characteristic zero. -/
theorem pos_excluded_p_0324_solution {R : Type*} [Field R] [CharZero R] (t : R) :
    ∃ v, NormSystem (n := 6) ![0, 3, 2, 4] ![0, 1, 3, 2] t v :=
  ⟨_, pos_excluded_p_0324_cert.normSystem (by norm_num) t⟩

end AutoTQFT.IntegratedBranch
