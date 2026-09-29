"""Post-process enumerated fusion rings: exact-where-needed budget check vs the
near-integral reduction predicate.  Usage: python post.py r dual0 dual1 ... file"""
import sys, numpy as np, sympy as sp
r = int(sys.argv[1]); dual = [int(x) for x in sys.argv[2:2+r]]; fn = sys.argv[2+r]
lines = open(fn).read().split('\n')
hdr = lines[0].split()[2:]
reps = [tuple(int(ch) for ch in h) for h in hdr]
# rebuild orbit map with same BFS rule
orb = {}
for i, (a, b, c) in enumerate(reps):
    st = [(a, b, c)]; orb[(a, b, c)] = i
    while st:
        x, y, z = st.pop()
        for w in [(dual[x], z, y), (z, dual[y], x)]:
            if w not in orb: orb[w] = i; st.append(w)
def build(vals):
    N = np.zeros((r, r, r), dtype=np.int64)
    for a in range(r):
        for b in range(r):
            for c in range(r):
                if a == 0: N[a, b, c] = (b == c)
                elif b == 0: N[a, b, c] = (a == c)
                elif c == 0: N[a, b, c] = (b == dual[a])
                else: N[a, b, c] = vals[orb[(a, b, c)]]
    return N
def fpdims(N):
    S = sum(N[a].astype(float) for a in range(r))  # L_a[b,c] = N[a,b,c]; row vector d: d_a d = d L_a? use right action
    # d_a d_b = sum_c N_ab^c d_c  => (L_a d)_b = sum_c N[a,b,c] d_c = d_a d_b
    w, V = np.linalg.eig(S)
    i = np.argmax(w.real); v = np.abs(V[:, i].real); v = v / v[0]
    return v
def exact_slack_sign(N, M):
    # exact: find each d_a as the PF root of charpoly of L_a, then decide sign of sum(d^2-1)-(M-1)(M+2)
    x = sp.symbols('x')
    dnum = fpdims(N)
    ds = []
    for a in range(r):
        La = sp.Matrix(N[a].tolist())
        rts = sp.Poly(La.charpoly(x).as_expr(), x).real_roots() if False else sp.real_roots(sp.Poly(La.charpoly(x).as_expr(), x))
        best = min(rts, key=lambda z: abs(float(z) - dnum[a]))
        ds.append(best)
    expr = sum(d**2 - 1 for d in ds) - (M - 1)*(M + 2)
    val = sp.nsimplify(sp.simplify(expr)) if False else sp.simplify(expr)
    # decide sign with high-precision evaluation then exact zero test
    if sp.simplify(sp.radsimp(expr)) == 0 or sp.minimal_polynomial(expr, x).subs(x, 0) == 0:
        return 0
    v = sp.N(expr, 60)
    return 1 if v > 0 else -1
def near_integral_violator(N, d):
    for X in range(1, r):
        if dual[X] != X: continue
        others = [Y for Y in range(r) if Y != X]
        if any(N[Y, Z, X] != 0 for Y in others for Z in others): continue
        # structure forced: d_Y = N[Y,X,X]
        Nd = sum(int(N[Y, X, X])**2 for Y in others)
        kappa = int(N[X, X, X]); rA = r - 1
        if kappa >= 3*Nd - rA + 1: return (X, kappa, Nd, rA)
    return None
stats = dict(total=0, viol=0, pred=0, mismatch=0, exact=0)
viols = []
for ln in lines[1:]:
    if not ln.strip(): continue
    vals = [int(t) for t in ln.split()]
    N = build(vals)
    stats['total'] += 1
    M = int(N.max())
    d = fpdims(N)
    slack = float(np.sum(d**2 - 1) - (M - 1)*(M + 2))
    if abs(slack) < 1e-6:
        stats['exact'] += 1
        sg = exact_slack_sign(N, M)
    else:
        sg = 1 if slack > 0 else -1
    viol = sg < 0
    pred = near_integral_violator(N, d)
    stats['viol'] += viol; stats['pred'] += (pred is not None)
    if viol != (pred is not None):
        stats['mismatch'] += 1; print("MISMATCH", vals, slack, pred)
    if viol: viols.append((vals, round(slack, 6), pred))
print(fn, stats)
seen = set()
for v in viols:
    key = (v[2][1], v[2][2]) if v[2] else None
    if key not in seen:
        seen.add(key); print("  violator class (kappa, FPdim A) =", key, "example", v[0], "slack", v[1])
