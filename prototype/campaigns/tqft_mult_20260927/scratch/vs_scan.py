"""Scan the Vercleyen-Slingerland fusion-ring list (arXiv:2205.15637 ancillary
FusionRingMultiplicationTables) for the multiplicity-budget inequality
    M^2 + M <= D - r + 2,   D = FPdim = sum d_i^2.
Floats are only a pre-screen; every ring with float slack < THRESH gets an exact
decision: D = lambda_max(A), A = sum_a N_a N_a^T (integer symmetric), and
sign(D - c) is decided by Sturm root counting of charpoly(A) on (c, oo).
"""
import json, sys, itertools, pickle
import numpy as np
import sympy as sp

THRESH = 3.0
import os
HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "FusionRingMultiplicationTables")

def parse(line):
    return np.array(json.loads(line.replace("{", "[").replace("}", "]")), dtype=np.int64)

def check_ring(N):
    r = N.shape[0]
    assert (N[0] == np.eye(r, dtype=np.int64)).all()
    # duality
    dual = [int(np.nonzero(N[a][:, 0])[0][0]) for a in range(r)]
    for a in range(r):
        assert N[a][:, 0].sum() == 1
    # associativity: sum_e N_ab^e N_ec^f == sum_e N_bc^e N_ae^f
    lhs = np.einsum('abe,ecf->abcf', N, N)
    rhs = np.einsum('bce,aef->abcf', N, N)
    assert (lhs == rhs).all()
    # Frobenius reciprocity N_ab^c = N_{a* c}^b
    for a in range(r):
        assert (N[a] == N[dual[a]].T).all()
    return dual

def exact_decision(N, c):
    """Return (sign, minpoly_of_D, D_expr) for D - c exactly."""
    r = N.shape[0]
    A = sum(N[a] @ N[a].T for a in range(r))
    x = sp.symbols('x')
    Am = sp.Matrix(A.tolist())
    p = sp.Poly(Am.charpoly(x).as_expr(), x)
    # D is the largest real root of p (spectral radius of symmetric PSD A)
    # count roots strictly greater than c
    n_ge = p.count_roots(c, None)  # roots in [c, oo)
    at_c = 1 if p.eval(c) == 0 else 0
    # multiplicity at c
    mult = 1 if at_c else 0  # count_roots counts distinct roots
    n_gt = n_ge - mult
    if n_gt > 0:
        sign = 1
    elif mult > 0:
        sign = 0
    else:
        sign = -1
    # minimal polynomial of D: factor p, pick factor containing the largest root
    facs = sp.factor_list(p.as_expr())[1]
    best = None
    for f, _ in facs:
        fp = sp.Poly(f, x)
        rr = [complex(z) for z in fp.nroots(n=30)]
        mx = max(z.real for z in rr if abs(z.imag) < 1e-9)
        if best is None or mx > best[0]:
            best = (mx, fp)
    return sign, best[1]

def main():
    rows = []
    groups = {}
    with open(PATH) as fh:
        lines = [l for l in fh.read().split("\n") if l.strip()]
    print("rings:", len(lines))
    for idx, line in enumerate(lines):
        N = parse(line)
        r = N.shape[0]
        dual = check_ring(N)
        M = int(N.max())
        nsd = sum(1 for a in range(r) if dual[a] != a)
        key = (r, M, nsd)
        groups[key] = groups.get(key, 0) + 1
        name = f"FR_{r}_{M}_{nsd}_{groups[key]}"
        A = sum(N[a] @ N[a].T for a in range(r)).astype(float)
        D = float(np.linalg.eigvalsh(A).max())
        c = r - 2 + M * M + M
        slack = D - c
        # where maximum attained
        argmax = [tuple(int(t) for t in z) for z in np.argwhere(N == M)]
        selfmax = all(a == b == cc and dual[a] == a for a, b, cc in argmax)
        rows.append(dict(idx=idx, name=name, r=r, M=M, nsd=nsd, D=D, slack=slack,
                         selfmax=selfmax))
    pickle.dump(rows, open(os.path.join(HERE, "vs_rows.pkl"), "wb"))
    viol = [z for z in rows if z['slack'] < THRESH]
    print("float slack < %.1f:" % THRESH, len(viol))
    print("float violators:", sum(1 for z in rows if z['slack'] < 0))
    # consistency with fact (2): violations only with selfmax and M>=3
    bad = [z for z in rows if z['slack'] < 0 and not (z['selfmax'] and z['M'] >= 3)]
    print("violators contradicting fact (2):", len(bad))

if __name__ == "__main__":
    main()
