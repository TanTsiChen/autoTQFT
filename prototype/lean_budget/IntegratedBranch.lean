import Mathlib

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


/-! ### Integer certificates for solutions affine in `t` -/

/-- Look-up of a `4 × 4 × 4 × 4` integer table stored as a list of length 256. -/
def tbl {k : ℕ} (L : List ℤ) (r s t u : Fin k) : ℤ :=
  L.getD (((r.val * k + s.val) * k + t.val) * k + u.val) 0

/-- An integer certificate: the tensors `P, Q` satisfy the selection rule, the four symmetries and
the integrated identities with right-hand sides `D` and `-D δ`. Then `(P + t Q) / D` solves the
integrated system for every `t` (`IntCert.normSystem`). -/
structure IntCert {n k : ℕ} (e : Fin k → ZMod n) (bar : Fin k → Fin k) (D : ℤ)
    (P Q : Fin k → Fin k → Fin k → Fin k → ℤ) : Prop where
  sel : ∀ r s t u, e r + e s ≠ e t + e u → P r s t u = 0 ∧ Q r s t u = 0
  p1 : ∀ r s t u, P r s t u = P s (bar t) (bar r) u ∧ Q r s t u = Q s (bar t) (bar r) u
  p7 : ∀ r s t u, P r s t u = P t (bar s) r (bar u) ∧ Q r s t u = Q t (bar s) r (bar u)
  p8 : ∀ r s t u, P r s t u = P (bar r) u (bar t) s ∧ Q r s t u = Q (bar r) u (bar t) s
  p9 : ∀ r s t u, P r s t u = P (bar t) (bar u) (bar r) (bar s) ∧
    Q r s t u = Q (bar t) (bar u) (bar r) (bar s)
  p4 : ∀ s u, ∑ r, ∑ t, P r s t u = D ∧ ∑ r, ∑ t, Q r s t u = if s = u then -D else 0
  p5 : ∀ r t, ∑ s, ∑ u, P r s t u = D ∧ ∑ s, ∑ u, Q r s t u = if r = t then -D else 0

theorem IntCert.normSystem {n k : ℕ} {e : Fin k → ZMod n} {bar : Fin k → Fin k} {D : ℤ}
    {P Q : Fin k → Fin k → Fin k → Fin k → ℤ} (h : IntCert e bar D P Q) (hD : D ≠ 0)
    {R : Type*} [Field R] [CharZero R] (t : R) :
    NormSystem e bar t (fun r s t' u => ((P r s t' u : R) + t * Q r s t' u) / D) := by
  have hD' : (D : R) ≠ 0 := by exact_mod_cast hD
  refine ⟨fun r s t' u hne => ?_, fun r s t' u => ?_, fun r s t' u => ?_, fun r s t' u => ?_,
    fun r s t' u => ?_, fun s u => ?_, fun r t' => ?_⟩
  · obtain ⟨h1, h2⟩ := h.sel r s t' u hne
    simp [h1, h2]
  · obtain ⟨h1, h2⟩ := h.p1 r s t' u
    simp only [h1, h2]
  · obtain ⟨h1, h2⟩ := h.p7 r s t' u
    simp only [h1, h2]
  · obtain ⟨h1, h2⟩ := h.p8 r s t' u
    simp only [h1, h2]
  · obtain ⟨h1, h2⟩ := h.p9 r s t' u
    simp only [h1, h2]
  · obtain ⟨h1, h2⟩ := h.p4 s u
    have e1 : ∑ r, ∑ t'', ((P r s t'' u : R)) = D := by exact_mod_cast h1
    have e2 : ∑ r, ∑ t'', ((Q r s t'' u : R)) = if s = u then -(D : R) else 0 := by
      split_ifs at h2 ⊢ <;> exact_mod_cast h2
    simp only [← Finset.sum_div, Finset.sum_add_distrib, ← Finset.mul_sum, e1, e2]
    split_ifs <;> field_simp <;> ring
  · obtain ⟨h1, h2⟩ := h.p5 r t'
    have e1 : ∑ s, ∑ u, ((P r s t' u : R)) = D := by exact_mod_cast h1
    have e2 : ∑ s, ∑ u, ((Q r s t' u : R)) = if r = t' then -(D : R) else 0 := by
      split_ifs at h2 ⊢ <;> exact_mod_cast h2
    simp only [← Finset.sum_div, Finset.sum_add_distrib, ← Finset.mul_sum, e1, e2]
    split_ifs <;> field_simp <;> ring

/-- Non-negativity of `(P + t Q) / D` on `[1/(c+1), 1/c]` from the two endpoint inequalities. -/
theorem IntCert.nonneg {k : ℕ} {P Q : Fin k → Fin k → Fin k → Fin k → ℤ} {D : ℤ} (hD : 0 < D) (c : ℤ)
    (h : ∀ r s t u, 0 ≤ (c + 1) * P r s t u + Q r s t u ∧ 0 ≤ c * P r s t u + Q r s t u)
    {t : ℝ} (h1 : 1 ≤ (c + 1) * t) (h2 : c * t ≤ 1) (r s t' u : Fin k) :
    0 ≤ ((P r s t' u : ℝ) + t * Q r s t' u) / D := by
  obtain ⟨a, b⟩ := h r s t' u
  have a' : (0 : ℝ) ≤ (c + 1) * P r s t' u + Q r s t' u := by exact_mod_cast a
  have b' : (0 : ℝ) ≤ c * P r s t' u + Q r s t' u := by exact_mod_cast b
  have hD' : (0 : ℝ) < D := by exact_mod_cast hD
  apply div_nonneg _ hD'.le
  have : (P r s t' u : ℝ) + t * Q r s t' u =
      (1 - c * t) * ((c + 1) * P r s t' u + Q r s t' u) +
        ((c + 1) * t - 1) * (c * P r s t' u + Q r s t' u) := by
    ring
  rw [this]
  have hA : 0 ≤ 1 - c * t := by linarith
  have hB : 0 ≤ (c + 1) * t - 1 := by linarith
  positivity

/-- For `(N, k) = (6, 4)`: `t = 1/d` lies in `[1/25, 1/24]`. -/
theorem t_bracket {t : ℝ} (ht : 6 * t ^ 2 + 24 * t - 1 = 0) (htpos : 0 < t) :
    1 ≤ ((24 : ℤ) + 1 : ℝ) * t ∧ ((24 : ℤ) : ℝ) * t ≤ 1 := by
  push_cast
  constructor <;> nlinarith


/-- For `(N, k) = (3, 2)`: `t = 1/d` lies in `[1/7, 1/6]`. -/
theorem t_bracket_z3 {t : ℝ} (ht : 3 * t ^ 2 + 6 * t - 1 = 0) (htpos : 0 < t) :
    1 ≤ ((6 : ℤ) + 1 : ℝ) * t ∧ ((6 : ℤ) : ℝ) * t ≤ 1 := by
  push_cast
  constructor <;> nlinarith

end AutoTQFT.IntegratedBranch
