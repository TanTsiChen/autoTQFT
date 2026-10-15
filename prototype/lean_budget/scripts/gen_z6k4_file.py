"""Assemble IntegratedBranchZ6K4.lean."""
import sys
from fractions import Fraction as F
sys.path.insert(0, '.')
import gen_branch_lean as G
from z6k4_branches import patterns

HEADER = r'''import Mathlib

/-!
# Character branches of a pointed near-group category `Z/6 + 24` (`N = 6`, `k = 4`)

This file classifies the **character branches** of the Izumi system for `G = Z/6`, multiplicity
`m = κ = 24` (`k = m / |G| = 4`), at the level of the **integrated (norm-orbit) identities**.

A character branch is the discrete datum of Izumi's normal form (Izumi, *A Cuntz algebra approach
to the classification of near-group categories*, Lemma `ACJ`): an index set `Λ = Fin k` of the
multiplicity space `𝒦₀`, characters `χ_t = ζ₆^{e t}` (`e : Fin k → ZMod 6`), the involution
`t ↦ t̄` of the antiunitary `J` (`χ_{t̄} = χ_t⁻¹`), and the sign `ε = J²`. For `ε = +1` the
labels are fixed points with `χ² = 1` or pairs `{χ, χ⁻¹}` with `χ² ≠ 1`; for `ε = -1` all labels
are paired. Up to relabelling there are 24 branches (14 with `ε = +1`, 10 with `ε = -1`).

`NormSystem e bar t v` collects, for the integrated quantities
`v[r,s,t,u] = ∑_g b^{rs}_{tu}(g) · b̌^{rs}_{tu}(g)` (in the C* setting `∑_g |b^{rs}_{tu}(g)|²`):
* the selection rule (p6): `v = 0` unless `χ_r χ_s = χ_t χ_u`;
* the Fourier/reflection symmetries (p1), (p7), (p8), (p9), which permute the four labels;
* the integrated diagonal orthogonality relations (p4), (p5):
  `∑_{r,t} v[r,s,t,u] = 1 - δ_{su} t`, `∑_{s,u} v[r,s,t,u] = 1 - δ_{rt} t`, with `t = 1/d`.
For `(N, k) = (6, 4)`, `d² = 24 d + 6`, i.e. `6 t² + 24 t - 1 = 0`.

## Results (all 24 branches)

* **Excluded by the integrated identities alone** (no positivity; these work over `ℂ` for every
  root `t` of `6t² + 24t - 1`): the 10 branches `lin_excluded_*`.
* **Excluded with positivity** (C* setting, `v ≥ 0`): 4 further branches `pos_excluded_*`.
  They are *not* excluded without positivity (`*_solution` gives a solution over any field of
  characteristic zero).
* **Surviving** every integrated identity, even with positivity: the 10 branches `surv_*`
  (`*_solution_nonneg`). Up to the shift `e ↦ e + 3` (changing the quadratic refinement `a` by the
  order-two character, which leaves Izumi's equations invariant) these are 6 classes:
  `ε = +1`: `(0,0,0,0)`, `(0,0,3,3)`, `(0,0,2,4)`; `ε = -1`: `(0,0,0,0)`, `(0,0,3,3)`, `(0,0,2,4)`.

The branch `e = (1,5,2,4)` of `ROUTE_codex3.md` / `z6_branch_false` is `lin_excluded_p_1524`.

**Calibration** (`Z/3 + 6`, `N = 3`, `k = 2`, `3t² + 6t - 1 = 0`): the same system excludes exactly
the two branches `e = (1, 2)` (Izumi's Case IV) and keeps both trivial-character branches
(Izumi's Cases I and II); the actual `Z/3 + 6` categories lie in Case I.

**Scope.** These are statements about the integrated linear system. The passage from a
near-group category to Izumi's coordinates (and hence to `NormSystem`) is Izumi's C* normal form;
it is not formalized here.
-/

namespace AutoTQFT.IntegratedBranch

/-- The integrated (norm-orbit) identities of a character branch `(e, bar)` of the Izumi system, for
the integrated quantities `v` and `t = 1/d`. -/
structure NormSystem {n k : ℕ} (e : Fin k → ZMod n) (bar : Fin k → Fin k) {R : Type*} [Field R]
    (t : R) (v : Fin k → Fin k → Fin k → Fin k → R) : Prop where
  /-- (p6) selection rule. -/
  sel : ∀ r s t' u, e r + e s ≠ e t' + e u → v r s t' u = 0
  /-- (p1) Fourier symmetry (Parseval). -/
  p1 : ∀ r s t' u, v r s t' u = v s (bar t') (bar r) u
  /-- (p7) reflection. -/
  p7 : ∀ r s t' u, v r s t' u = v t' (bar s) r (bar u)
  /-- (p8) reflection. -/
  p8 : ∀ r s t' u, v r s t' u = v (bar r) u (bar t') s
  /-- (p9) Frobenius symmetry. -/
  p9 : ∀ r s t' u, v r s t' u = v (bar t') (bar u) (bar r) (bar s)
  /-- (p4) integrated diagonal orthogonality. -/
  p4 : ∀ s u, ∑ r, ∑ t', v r s t' u = 1 - (if s = u then t else 0)
  /-- (p5) integrated diagonal orthogonality. -/
  p5 : ∀ r t', ∑ s, ∑ u, v r s t' u = 1 - (if r = t' then t else 0)
'''


BRZ3 = '''
/-- For `(N, k) = (3, 2)`: `t = 1/d` lies in `[1/7, 1/6]`. -/
theorem t_bracket_z3 {t : ℝ} (ht : 3 * t ^ 2 + 6 * t - 1 = 0) (htpos : 0 < t) :
    1 ≤ ((6 : ℤ) + 1 : ℝ) * t ∧ ((6 : ℤ) : ℝ) * t ≤ 1 := by
  push_cast
  constructor <;> nlinarith
'''


def tag(prefix, eps, e):
    return f"{prefix}_{'p' if eps == 1 else 'm'}_{''.join(map(str, e))}"


def sub_header(title, imports='IntegratedBranch'):
    return f"import {imports}\n\n/-!\n# {title}\n\nSee `IntegratedBranch.lean` for the system `NormSystem` and the summary of results.\n-/\n\nnamespace AutoTQFT.IntegratedBranch\n"


def main():
    base = [HEADER, G.WITNESS_PRELUDE, BRZ3, 'end AutoTQFT.IntegratedBranch\n']
    open('../IntegratedBranch.lean', 'w').write('\n'.join(base))
    out = [sub_header('`Z/6 + 24`: character branches excluded by the integrated identities alone')]
    lin, pos, surv = [], [], []
    for eps, e, bar in patterns(6, 4):
        if G.certificate_lin(e, bar) is not None:
            lin.append((eps, e, bar))
        elif G.certificate_pos(e, bar) is not None:
            pos.append((eps, e, bar))
        else:
            surv.append((eps, e, bar))
    for eps, e, bar in lin:
        out.append(G.gen_lin_exclusion(tag('lin_excluded', eps, e), eps, e, bar)); out.append('')
    out.append('end AutoTQFT.IntegratedBranch\n')
    open('../IntegratedBranchZ6K4Lin.lean', 'w').write('\n'.join(out))
    out = [sub_header('`Z/6 + 24`: character branches excluded only with positivity (C* setting)')]
    for eps, e, bar in pos:
        out.append(G.gen_pos_exclusion(tag('pos_excluded', eps, e), eps, e, bar)); out.append('')
        out.append(G.gen_witness_thm(tag('pos_excluded', eps, e), eps, e, bar, False)); out.append('')
    out.append('end AutoTQFT.IntegratedBranch\n')
    open('../IntegratedBranchZ6K4Pos.lean', 'w').write('\n'.join(out))
    out = [sub_header('`Z/6 + 24`: surviving character branches (explicit non-negative solutions)')]
    for eps, e, bar in surv:
        out.append(G.gen_witness_thm(tag('surv', eps, e), eps, e, bar, True)); out.append('')
    out.append('end AutoTQFT.IntegratedBranch\n')
    open('../IntegratedBranchZ6K4Surv.lean', 'w').write('\n'.join(out))
    out = [sub_header('Calibration: `Z/3 + 6` (`N = 3`, `k = 2`, `3 t² + 6 t - 1 = 0`)')]
    G.setparams(3, 2, '3 * t ^ 2 + 6 * t - 1 = 0', F(1547, 10000), F(1548, 10000), 6, 't_bracket_z3')
    for eps, e, bar in patterns(3, 2):
        if G.certificate_lin(e, bar) is not None:
            out.append(G.gen_lin_exclusion(tag('z3_lin_excluded', eps, e), eps, e, bar)); out.append('')
        else:
            assert G.certificate_pos(e, bar) is None
            out.append(G.gen_witness_thm(tag('z3_surv', eps, e), eps, e, bar, True)); out.append('')
    out.append('end AutoTQFT.IntegratedBranch\n')
    open('../IntegratedBranchZ3Calib.lean', 'w').write('\n'.join(out))
    print('lin', len(lin), 'pos', len(pos), 'surv', len(surv))


main()
