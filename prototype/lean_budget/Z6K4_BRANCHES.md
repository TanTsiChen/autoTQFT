# Pointed `(N, k) = (6, 4)` (`G = Z/6`, `κ = 24`): character branches

This file records the branch-by-branch analysis of Izumi's C* system for `Z/6 + 24`. "Verified" means
there is a Lean proof with no `sorry` (axioms: `propext`, `Classical.choice`, `Quot.sound`). Results
marked "script" are exact or numerical computations outside Lean. They are evidence only.

## Setting

Izumi's normal form (Izumi, *A Cuntz algebra approach to the classification of near-group
categories*, Lemma `ACJ`, Theorem `irrpe`) for an irrational near-group category over `Z/n` with
`m = nk` uses the following data:

* a non-degenerate symmetric bicharacter `⟨g,h⟩ = ζ₆^{αgh}`, with `α ∈ {1, 5}`;
* a quadratic refinement `a`;
* `k = 4` labels with characters `χ_t = ζ₆^{e_t}`, an involution `t ↦ t̄` (`χ_{t̄} = χ_t⁻¹`) and a sign `ε = J²`;
* rotation phases `c_t`, with `c_t⁻³ = 6^{-1/2} Σ_g a(g)χ_t(g)` (three choices per label pair);
* unknowns `b^{rs}_{tu}(g)` that satisfy (p1)–(p10).

A **character branch** is the triple `(ε, e, bar)` up to relabelling. There are 24 of them:
14 with `ε = +1` and 10 with `ε = -1`. Shifting `e ↦ e + 3` (that is, changing `a` by the order-2
character) leaves every equation invariant.

## Level 1: integrated (norm-orbit) identities. Verified, all 24 branches

Lean files: `IntegratedBranch.lean` (the system `NormSystem` and helper lemmas),
`IntegratedBranchZ6K4Lin.lean`, `IntegratedBranchZ6K4Pos.lean`, `IntegratedBranchZ6K4Surv.lean`.

`NormSystem` contains:
* the selection rule (p6);
* the label permutations induced by (p1) Fourier/Parseval, (p7), (p8) and (p9);
* the integrated diagonal (p4) and (p5): `Σ_{r,t} v = 1 - δ_{su}/d` and `Σ_{s,u} v = 1 - δ_{rt}/d`;
* `6t² + 24t - 1 = 0`, where `t = 1/d`.

| `ε` | `e` (bar) | integrated, no positivity | with positivity (C*) | Lean |
|---|---|---|---|---|
| +1 | (0,0,1,5) | **excluded** | excluded | `lin_excluded_p_0015` |
| +1 | (3,3,2,4) | **excluded** | excluded | `lin_excluded_p_3324` |
| +1 | (1,5,1,5) | **excluded** | excluded | `lin_excluded_p_1515` |
| +1 | (1,5,2,4) | **excluded** (forces `t = -2`; this is the `ROUTE_codex3` branch) | excluded | `lin_excluded_p_1524` |
| +1 | (2,4,2,4) | **excluded** | excluded | `lin_excluded_p_2424` |
| −1 | (0,0,1,5) | **excluded** | excluded | `lin_excluded_m_0015` |
| −1 | (1,5,1,5) | **excluded** | excluded | `lin_excluded_m_1515` |
| −1 | (1,5,2,4) | **excluded** | excluded | `lin_excluded_m_1524` |
| −1 | (2,4,2,4) | **excluded** | excluded | `lin_excluded_m_2424` |
| −1 | (2,4,3,3) | **excluded** | excluded | `lin_excluded_m_2433` |
| +1 | (0,0,0,3) | survives (`_solution`) | **excluded** | `pos_excluded_p_0003` |
| +1 | (0,3,3,3) | survives | **excluded** | `pos_excluded_p_0333` |
| +1 | (0,3,1,5) | survives | **excluded** | `pos_excluded_p_0315` |
| +1 | (0,3,2,4) | survives | **excluded** | `pos_excluded_p_0324` |
| +1 | (0,0,0,0) | survives | **survives** | `surv_p_0000_solution_nonneg` |
| +1 | (3,3,3,3) | survives | **survives** | `surv_p_3333_solution_nonneg` |
| +1 | (0,0,3,3) | survives | **survives** | `surv_p_0033_solution_nonneg` |
| +1 | (0,0,2,4) | survives | **survives** | `surv_p_0024_solution_nonneg` |
| +1 | (3,3,1,5) | survives | **survives** | `surv_p_3315_solution_nonneg` |
| −1 | (0,0,0,0) | survives | **survives** | `surv_m_0000_solution_nonneg` |
| −1 | (3,3,3,3) | survives | **survives** | `surv_m_3333_solution_nonneg` |
| −1 | (0,0,3,3) | survives | **survives** | `surv_m_0033_solution_nonneg` |
| −1 | (0,0,2,4) | survives | **survives** | `surv_m_0024_solution_nonneg` |
| −1 | (1,5,3,3) | survives | **survives** | `surv_m_1533_solution_nonneg` |

**Why.**
* Each `lin_excluded_*` proof is a rational left null vector of the orbit matrix. It forces a rational
  value of `t`, which is impossible for a root of `6t² + 24t - 1`. These ten exclusions also hold over
  `ℂ`, with no positivity.
* Each `pos_excluded_*` proof is a Farkas certificate. It is valid for `t` in
  `(0.0412414, 0.0412415)`, an interval that contains `1/d`.
* Each survivor has an explicit solution `(P + tQ)/D`, where `P` and `Q` are integer tables. The
  solution is valid in every field of characteristic 0, for every `t`, and is non-negative for
  `t ∈ [1/25, 1/24]`.

**Surviving classes.** Up to the shift by 3 the survivors form 6 classes:

| `ε` | classes |
|---|---|
| +1 | `(0,0,0,0)`, `(0,0,3,3)`, `(0,0,2,4)` |
| −1 | `(0,0,0,0)`, `(0,0,3,3)`, `(0,0,2,4)` |

`NearGroupIntegrated.trivial_branch_solution` already showed that the all-trivial branch survives
for every `k`.

**Calibration.** `IntegratedBranchZ3Calib.lean` treats `N = 3`, `k = 2`, `3t² + 6t - 1 = 0`. The same
system excludes exactly `e = (1, 2)` (Izumi's Case IV, both signs). It keeps both trivial branches
(Izumi's Cases I and II), each with a non-negative solution. The actual `Z/3 + 6` categories lie in
Case I.

## Level 2: pointwise norms and rotation phases. Script, exact rational LP

Script: `scripts/z6k4_pointwise.py`. Results: `scripts/results/z6k4_pointwise_lp.jsonl`.

The LP works with `w_x(g) = |b_x(g)|² ≥ 0` and imposes:
* the selection rule, plus the (p9) support constraints `χ_rχ_s(g) = 1` at (p9)-fixed indices;
* (p7), (p8), (p9) identifications with `g ↦ ±g`;
* (p4) and (p5) diagonal entries at every `g`;
* Parseval;
* the eigenspace bound at Fourier-fixed indices: `w_x(g) ≤ P_u(g,g) Σ_h w_x(h)`, where `P_u` is the
  projector onto the eigenvalue-1 space of the order-3 unitary `R_u`. A rational upper bound of
  `P_u(g,g)` is used;
* an uncertainty bound coming from the support of the Fourier partner.

The LP was run for every discrete datum `(α, c_t)` of the 6 surviving classes: 186 data in total.
The phases are written `c_t = γ_t^{-1/3} ζ₃^{j_t}`, with the principal cube root. Results:

* `(0,0,2,4)`, `ε = -1`: 6 of 9 phase choices excluded for each `α`. The survivors are
  `j = (0,0,·,·)` for `α = 1` and `j = (1,1,·,·)` for `α = 5`.
* `(0,0,2,4)`, `ε = +1`: 6 of 18 phase choices excluded for each `α`.
* Every phase choice of the other four classes survives.

The LP is solved exactly over `ℚ`. Its input bounds `P_u(g,g)` come from floating point and are
rounded up, so the exclusions are sound modulo that rounding. They are **not** formalized.

## Level 3: the full quadratic system (p1)–(p9). Script, numerical; not a proof

Program: `scripts/izumi_lm.cpp`, driven by `scripts/izumi_survey.py`. Results:
`scripts/results/z6k4_izumi_lm.jsonl`.

Method:
* The real-linear equations (p1), (p2), (p3), (p6), (p7), (p8), (p9) are solved exactly in double
  precision, giving the affine form `b = b₀ + Ny`.
* The quadratic equations (p4) and (p5) are then minimised by Levenberg–Marquardt.
* (p10) is evaluated at the best point.

Calibration (`scripts/results/z3k2_izumi_lm_calibration.txt`):
* `Z/3 + 6`, Case I, `j = (0,0)`: solution found, residual `3.6e-15`, (p10) satisfied to `1.8e-15`.
* `Z/3 + 3`: solution found, residual `1.8e-16`. Its wrong rotation branch is linearly inconsistent.
* Case II: no solution found, matching Izumi's theorem that Case II never occurs.

`(6,4)`: all 186 discrete data of the 6 surviving classes were run, with 20 random starts and up to
300 iterations each. **No solution was found.** For every datum the affine linear system is consistent:
no "trace" obstruction from (p2) together with the Fourier eigenstructure. The best residuals of
(p4)/(p5) are:

| class (`ε`, `e`) | `α = 1` | `α = 5` |
|---|---|---|
| +1 (0,0,0,0) | 0.292 | 0.298 |
| +1 (0,0,3,3) | 0.336 | 0.280 |
| +1 (0,0,2,4) | 0.322 | 0.278 |
| −1 (0,0,0,0) | 0.337 | 0.344 |
| −1 (0,0,3,3) | 0.273 | 0.302 |
| −1 (0,0,2,4) | 0.322 | 0.340 |

These are local minima of a non-convex problem, so they are not lower bounds.

Four data were re-run more deeply, with 120 starts and 1000 iterations each
(`scripts/results/z6k4_izumi_lm_deep_*.log`):

| class (`ε`, `e`) | `α` | `j` | best residual |
|---|---|---|---|
| −1 (0,0,3,3) | 1 | (0,0,2,2) | 0.2733 |
| +1 (0,0,2,4) | 5 | (1,1,0,0) | 0.3066 |
| +1 (0,0,0,0) | 1 | (0,0,0,0) | 0.2834 |
| +1 (0,0,3,3) | 5 | (1,1,0,0) | 0.3244 |

The same minima recur across starts.

## Conclusion

* **Excluded, verified in Lean:** 14 of the 24 branches. Ten of these need no positivity.
* **Survive every linear or positivity identity used** (integrated, pointwise, eigenspace,
  uncertainty, and the affine (p1)/(p2)/(p3)/(p6)–(p9) system): 6 classes.
  * `ε = ±1`, `e = (0,0,0,0)`, every phase.
  * `ε = ±1`, `e = (0,0,3,3)`, every phase.
  * `ε = ±1`, `e = (0,0,2,4)`, only some phases.
* For these classes only the quadratic orthogonality relations (p4)/(p5) remain, and possibly the
  cubic (p10). No exact exclusion was found. A calibrated numerical search found no solution: the best
  residual is 0.27 or more, while the same code solves `Z/3 + 6` to `1e-15`.
* So (6,4) is **not** excluded, and nothing was wired into `budget_core_N_ge_five`. The numerical data
  give **no** evidence for a `k ≥ 3` near-group candidate. They are also not a proof that none exists.
* **(5,8), script only** (`scripts/results/z5k8_integrated_linear.txt`): of 30 branches, 10 survive
  the integrated identities without positivity. They include the trivial branches, which survive for
  every `k` by `trivial_branch_solution`.
