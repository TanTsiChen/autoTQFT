"""Generate Lean certificates for the integrated norm systems of the Z/6, k = 4 character branches.

Output: IntegratedBranchZ6K4.lean (exclusions; survivors' witnesses).
"""
from fractions import Fraction as F
import itertools, sys
from collections import deque
from z6k4_branches import patterns, system, rref_solve
from exact_lp import feasible, check_cert

N, K = 6, 4
TEQ = '6 * t ^ 2 + 24 * t - 1 = 0'
TLO, THI = F(412414, 10**7), F(412415, 10**7)
CB = 24
TBR = 't_bracket'


def setparams(n, k, teq, tlo, thi, cb, tbr):
    global N, K, TEQ, TLO, THI, CB, TBR
    N, K, TEQ, TLO, THI, CB, TBR = n, k, teq, tlo, thi, cb, tbr
SYMS = ['p1', 'p7', 'p8', 'p9']


def symimg(name, x, bar):
    r, s, t, u = x
    b = bar
    return {'p1': (s, b[t], b[r], u), 'p7': (t, b[s], r, b[u]),
            'p8': (b[r], u, b[t], s), 'p9': (b[t], b[u], b[r], b[s])}[name]


def orbit_paths(e, bar):
    idx = list(itertools.product(range(K), repeat=4))
    adj = {x: [] for x in idx}
    for x in idx:
        for nm in SYMS:
            y = symimg(nm, x, bar)
            adj[x].append((y, nm, False))   # H.nm x : v x = v y
            adj[y].append((x, nm, True))    # (H.nm x).symm : v y = v x
    rep, proof = {}, {}
    for x0 in idx:
        if x0 in rep: continue
        # BFS from x0 as representative
        rep[x0] = x0; proof[x0] = None
        dq = deque([x0])
        while dq:
            y = dq.popleft()
            for (z, nm, rev) in adj[y]:
                if z in rep: continue
                rep[z] = x0
                # proof of v z = v x0: step z -> y then proof[y]
                if rev:
                    # edge y --nm(z)--> ... we stored (z, nm, True) in adj[y] meaning sym(z) = y : H.nm z : v z = v y
                    step = f"(H.{nm} {lit(z)})"
                else:
                    # sym(y) = z : H.nm y : v y = v z, so v z = v y is .symm
                    step = f"(H.{nm} {lit(y)}).symm"
                proof[z] = step if proof[y] is None else f"{step}.trans {paren(proof[y])}"
                dq.append(z)
    return rep, proof


def paren(s):
    return s if s.startswith('(') and s.endswith(')') and balanced(s[1:-1]) else f"({s})"


def balanced(s):
    d = 0
    for ch in s:
        if ch == '(':
            d += 1
        elif ch == ')':
            d -= 1
            if d < 0: return False
    return d == 0


def lit(x):
    return ' '.join(str(i) for i in x)


def vec(xs):
    return '![' + ', '.join(str(x) for x in xs) + ']'


def rows_index():
    out = []
    for s in range(K):
        for u in range(K):
            out.append(('p4', s, u))
    for r in range(K):
        for t in range(K):
            out.append(('p5', r, t))
    return out


def row_terms(row):
    kind, a, b = row
    if kind == 'p4':
        return [(r, a, t, b) for r in range(K) for t in range(K)]
    return [(a, s, b, u) for s in range(K) for u in range(K)]


def fr(q):
    q = F(q)
    if q.denominator == 1:
        return f"({q.numerator})"
    return f"({q.numerator}/{q.denominator})"


def hyp_block(e, bar, used_rows, coeff_of_row):
    """Return lean lines declaring e_i, hx, hz and the linear_combination coefficient map."""
    rep, proof = orbit_paths(e, bar)
    zero = lambda x: (e[x[0]] + e[x[1]] - e[x[2]] - e[x[3]]) % N != 0
    lines = []
    names = []
    acoef = {}
    for i, row in enumerate(used_rows):
        kind, a, b = row
        lines.append(f"  have e{i} := H.{kind} {a} {b}")
        lines.append(f"  norm_num [Fin.sum_univ_four] at e{i}")
        for x in row_terms(row):
            acoef[x] = acoef.get(x, F(0)) + coeff_of_row[i]
    hx = []
    for j, (x, a) in enumerate(sorted(acoef.items())):
        if a == 0: continue
        if zero(x):
            lines.append(f"  have z{j} : v {lit(x)} = 0 := H.sel {lit(x)} (by decide)")
            hx.append((f"z{j}", a, x, None))
        elif rep[x] != x:
            lines.append(f"  have h{j} : v {lit(x)} = v {lit(rep[x])} := {proof[x]}")
            hx.append((f"h{j}", a, x, rep[x]))
    return lines, hx, rep


def certificate_lin(e, bar):
    live, A, b0, b1, _ = system(N, K, e, bar)
    res, _ = rref_solve(A, [b0, b1])
    for kind, val in res:
        if kind == 'cert':
            y = val
            yb0 = sum(F(yi) * bi for yi, bi in zip(y, b0))
            yb1 = sum(F(yi) * bi for yi, bi in zip(y, b1))
            return y, yb0, yb1
    return None


def gen_lin_exclusion(name, eps, e, bar):
    y, yb0, yb1 = certificate_lin(e, bar)
    rows = rows_index()
    used = [(rows[i], y[i]) for i in range(len(y)) if y[i] != 0]
    used_rows = [r for r, _ in used]
    cr = [c for _, c in used]
    lines, hx, rep = hyp_block(e, bar, used_rows, cr)
    # sum_i y_i (LHS_i - RHS_i) = -(yb0 + t yb1); we cancel v x - v rep with coefficient -a_x
    if yb1 != 0:
        q = -yb0 / yb1
        goal = f"  have key : t = {fr(q)} := by\n    linear_combination "
        sc = -1 / yb1
    else:
        goal = f"  have key : ({fr(yb0)} : ℂ) = 0 := by\n    linear_combination "
        sc = F(-1)
    terms = [f"{fr(sc * c)} * e{i}" for i, c in enumerate(cr)]
    terms += [f"{fr(-sc * a)} * {nm}" for nm, a, _, _ in hx]
    goal += ' + '.join(terms)
    out = [f"/-- The branch `e = {list(e)}`, involution `{list(bar)}` (`ε = {eps:+d}`) is excluded by the",
           f"integrated identities alone, for any `t` with `{TEQ}` (no positivity needed). -/",
           f"theorem {name} {{t : ℂ}} (ht : {TEQ})",
           f"    (v : Fin {K} → Fin {K} → Fin {K} → Fin {K} → ℂ) :",
           f"    ¬ NormSystem (n := {N}) {vec(e)} {vec(bar)} t v := by",
           "  intro H"]
    out += lines
    out.append(goal)
    if yb1 != 0:
        out.append("  rw [key] at ht")
        out.append("  norm_num at ht")
    else:
        out.append("  norm_num at key")
    return '\n'.join(out)


if __name__ == '__main__':
    pass





def certificate_pos(e, bar):
    live, A, b0, b1, _ = system(N, K, e, bar)
    bt = lambda t: [x + t * y for x, y in zip(b0, b1)]
    for tv in (TLO, THI):
        r = feasible(A, bt(tv))
        if r[0] == 'infeasible':
            y = r[1]
            if check_cert(A, bt(TLO), y) and check_cert(A, bt(THI), y):
                return y, live, A
    return None


def gen_pos_exclusion(name, eps, e, bar):
    y, live, A = certificate_pos(e, bar)
    rows = rows_index()
    used = [(rows[i], y[i]) for i in range(len(y)) if y[i] != 0]
    used_rows = [r for r, _ in used]
    cr = [c for _, c in used]
    lines, hx, rep = hyp_block(e, bar, used_rows, cr)
    # reps with positive aggregated coefficient need nonnegativity
    yA = [sum(F(y[i]) * A[i][j] for i in range(len(y))) for j in range(len(live))]
    nonneg = []
    for j, o in enumerate(live):
        if yA[j] > 0:
            r_ = rep[o[0]]
            nonneg.append(f"hv {lit(r_)}")
    live2, A2, b0, b1, _ = system(N, K, e, bar)
    yb0 = sum(F(y[i]) * b0[i] for i in range(len(y)))
    yb1 = sum(F(y[i]) * b1[i] for i in range(len(y)))
    lhs = ' + '.join(f"{fr(yA[j])} * v {lit(rep[o[0]])}" for j, o in enumerate(live) if yA[j] != 0) or "0"
    keyl = f"  have key : {lhs} = {fr(yb0)} + {fr(yb1)} * t := by\n    linear_combination "
    terms = [f"{fr(c)} * e{i}" for i, c in enumerate(cr)] + [f"{fr(-a)} * {nm}" for nm, a, _, _ in hx]
    keyl += ' + '.join(terms)
    hyps = ["key"] + nonneg + ["htlo", "hthi"]
    out = [f"/-- The branch `e = {list(e)}`, involution `{list(bar)}` (`ε = {eps:+d}`) has no non-negative",
           f"solution of the integrated identities (C* setting) for `t = 1/d`, `{TEQ}`, `t > 0`. -/",
           f"theorem {name} {{t : ℝ}} (ht : {TEQ}) (htpos : 0 < t)",
           f"    (v : Fin {K} → Fin {K} → Fin {K} → Fin {K} → ℝ) (hv : ∀ r s t' u, 0 ≤ v r s t' u) :",
           f"    ¬ NormSystem (n := {N}) {vec(e)} {vec(bar)} t v := by",
           "  intro H",
           f"  have htlo : ({fr(TLO)} : ℝ) < t := by nlinarith",
           f"  have hthi : t < ({fr(THI)} : ℝ) := by nlinarith"]
    out += lines
    out.append(keyl)
    out.append("  linarith [" + ', '.join(hyps) + "]")
    return '\n'.join(out)


def witness(e, bar, pos=True):
    """P, Q per orbit with A P = b0, A Q = b1 and (if pos) P + tQ >= 0 on [1/25, 1/24]."""
    live, A, b0, b1, _ = system(N, K, e, bar)
    m, nv = len(A), len(live)
    if pos:
        # a = P + Q/(CB+1) >= 0, b = P + Q/CB >= 0 ; P = (CB+1)a - CB b ; Q = CB(CB+1)(b - a)
        c1, c0 = CB + 1, CB
        rows, rhs = [], []
        for i in range(m):
            rows.append([c1 * A[i][j] for j in range(nv)] + [-c0 * A[i][j] for j in range(nv)]); rhs.append(b0[i])
        for i in range(m):
            rows.append([-c0 * c1 * A[i][j] for j in range(nv)] + [c0 * c1 * A[i][j] for j in range(nv)]); rhs.append(b1[i])
        # drop dependent rows
        keep = []
        for i in range(len(rows)):
            if rref_solve([rows[j] for j in keep + [i]], [[0] * (len(keep) + 1)])[1] > len(keep): keep.append(i)
        res = feasible([rows[i] for i in keep], [rhs[i] for i in keep])
        if res[0] != 'feasible': return None
        x = res[1]
        a, b = x[:nv], x[nv:]
        P = [c1 * a[j] - c0 * b[j] for j in range(nv)]
        Q = [c0 * c1 * (b[j] - a[j]) for j in range(nv)]
    else:
        res, _ = rref_solve(A, [b0, b1])
        P, Q = res[0][1], res[1][1]
    return live, P, Q


def gen_witness(name, eps, e, bar, pos=True):
    from math import lcm
    w = witness(e, bar, pos)
    live, P, Q = w
    val = {}
    for j, o in enumerate(live):
        for x in o: val[x] = (P[j], Q[j])
    idx = list(itertools.product(range(K), repeat=4))
    D = 1
    for x in idx:
        p, q = val.get(x, (F(0), F(0)))
        D = lcm(D, F(p).denominator, F(q).denominator)
    Pz = [int(val.get(x, (F(0), F(0)))[0] * D) for x in idx]
    Qz = [int(val.get(x, (F(0), F(0)))[1] * D) for x in idx]
    return D, Pz, Qz


WITNESS_PRELUDE = r'''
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
'''


def gen_witness_thm(name, eps, e, bar, pos):
    D, Pz, Qz = gen_witness(name, eps, e, bar, pos)
    Pl = '[' + ', '.join(map(str, Pz)) + ']'
    Ql = '[' + ', '.join(map(str, Qz)) + ']'
    out = []
    tag = name
    out.append(f"/-- Table `P` of the witness for the branch `e = {list(e)}`, `bar = {list(bar)}`. -/")
    out.append(f"def {tag}_P : Fin {K} → Fin {K} → Fin {K} → Fin {K} → ℤ := tbl\n  {Pl}")
    out.append(f"/-- Table `Q` of the witness for the branch `e = {list(e)}`, `bar = {list(bar)}`. -/")
    out.append(f"def {tag}_Q : Fin {K} → Fin {K} → Fin {K} → Fin {K} → ℤ := tbl\n  {Ql}")
    out.append(f"theorem {tag}_cert : IntCert (n := {N}) {vec(e)} {vec(bar)} {D} {tag}_P {tag}_Q := by\n"
               f"  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_⟩ <;> decide")
    out.append(f"/-- The branch `e = {list(e)}`, involution `{list(bar)}` (`ε = {eps:+d}`) survives the integrated\n"
               f"identities: an explicit solution, affine in `t`, over any field of characteristic zero. -/")
    out.append(f"theorem {tag}_solution {{R : Type*}} [Field R] [CharZero R] (t : R) :\n"
               f"    ∃ v, NormSystem (n := {N}) {vec(e)} {vec(bar)} t v :=\n"
               f"  ⟨_, {tag}_cert.normSystem (by norm_num) t⟩")
    if pos:
        out.append(f"theorem {tag}_endpoints : ∀ r s t u, 0 ≤ ({CB} + 1) * {tag}_P r s t u + {tag}_Q r s t u ∧\n"
                   f"    0 ≤ {CB} * {tag}_P r s t u + {tag}_Q r s t u := by decide")
        out.append(f"/-- The branch `e = {list(e)}`, involution `{list(bar)}` (`ε = {eps:+d}`) survives the integrated\n"
                   f"identities with positivity (C* setting) at `t = 1/d`. -/")
        out.append(f"theorem {tag}_solution_nonneg {{t : ℝ}} (ht : {TEQ}) (htpos : 0 < t) :\n"
                   f"    ∃ v : Fin {K} → Fin {K} → Fin {K} → Fin {K} → ℝ, (∀ r s t' u, 0 ≤ v r s t' u) ∧\n"
                   f"      NormSystem (n := {N}) {vec(e)} {vec(bar)} t v := by\n"
                   f"  obtain ⟨h1, h2⟩ := {TBR} ht htpos\n"
                   f"  exact ⟨_, IntCert.nonneg (by norm_num) {CB} {tag}_endpoints h1 h2,\n"
                   f"    {tag}_cert.normSystem (by norm_num) t⟩")
    return '\n'.join(out)
