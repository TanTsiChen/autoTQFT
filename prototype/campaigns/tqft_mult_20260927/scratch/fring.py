# Exact fusion-ring utilities: axioms, exact FP-dimension comparisons, budget slack sign,
# generalized near-group R(K,M) detection.  Floats are never used for decisions.
import itertools
import sympy as sp

x = sp.Symbol('x')

class FusionRing:
    def __init__(self, N, dual):
        # N[a][b][c] = N_{ab}^c, basis index 0 is the unit; dual[a] = a*
        self.N = [[list(map(int, row)) for row in Na] for Na in N]
        self.dual = list(dual)
        self.r = len(dual)

    def check_axioms(self):
        N, du, r = self.N, self.dual, self.r
        R = range(r)
        assert du[0] == 0
        for a in R:
            assert du[du[a]] == a
            for b in R:
                assert N[0][a][b] == (1 if a == b else 0), 'left unit'
                assert N[a][0][b] == (1 if a == b else 0), 'right unit'
                assert N[a][b][0] == (1 if b == du[a] else 0), 'N^1'
                for c in R:
                    v = N[a][b][c]
                    assert v >= 0
                    assert v == N[du[a]][c][b], 'Frob1'
                    assert v == N[c][du[b]][a], 'Frob2'
        for a in R:
            for b in R:
                for c in R:
                    for e in R:
                        lhs = sum(N[a][b][f] * N[f][c][e] for f in R)
                        rhs = sum(N[b][c][f] * N[a][f][e] for f in R)
                        assert lhs == rhs, 'assoc'
        return True

    def L(self, a):
        # (L_a)_{c,b} = N_{ab}^c ; d^T L_a = d_a d^T
        return sp.Matrix(self.r, self.r, lambda c, b: self.N[a][b][c])

    def maxmult(self):
        return max(self.N[a][b][c] for a in range(self.r) for b in range(self.r) for c in range(self.r))

    def casimir(self):
        C = sp.zeros(self.r, self.r)
        for a in range(self.r):
            La = self.L(a)
            C += La * La.T
        return C  # symmetric, PF eigenvalue = D = sum d_i^2

def sign_lambda_max_minus(Msym, c):
    """Exact sign of (largest eigenvalue of the real symmetric integer matrix Msym) - c,
    c rational.  Uses square-free characteristic polynomial and exact real-root counting."""
    p = sp.Poly(Msym.charpoly(x).as_expr(), x)
    psf = sp.Poly(sp.sqf_part(p.as_expr()), x)
    c = sp.Rational(c)
    bound = 1 + sum(abs(co) for co in psf.all_coeffs())  # Cauchy bound on roots
    n_ge = psf.count_roots(c, bound)
    at = 1 if psf.eval(c) == 0 else 0
    n_gt = n_ge - at
    if n_gt > 0:
        return 1
    if at:
        return 0
    return -1

def budget_sign(R):
    """Exact sign of D - r + 2 - M^2 - M."""
    M = R.maxmult()
    return sign_lambda_max_minus(R.casimir(), R.r - 2 + M * M + M)

def dim_ge(R, a, m):
    """Exact decision d_a >= m, via d_a^2 = lambda_max(L_a L_a^T)."""
    La = R.L(a)
    return sign_lambda_max_minus(La * La.T, m * m) >= 0

def rkm_form(R):
    """Return (X, kappa, k, M) if R is a generalized near-group R(K,M) with X self-dual,
    N_XX^X = M the global maximum, X c = c X = n_c X, X^2 = sum n_c c + M X; else None."""
    N, du, r = R.N, R.dual, R.r
    Mg = R.maxmult()
    for X in range(1, r):
        if du[X] != X or N[X][X][X] != Mg:
            continue
        ok = True
        ns = {}
        for c in range(r):
            if c == X:
                continue
            nc = N[X][c][X]
            if nc < 1 or N[c][X][X] != nc or N[X][X][c] != nc:
                ok = False; break
            if any(N[X][c][e] for e in range(r) if e != X) or any(N[c][X][e] for e in range(r) if e != X):
                ok = False; break
            ns[c] = nc
        if ok:
            kappa = sum(v * v for v in ns.values())
            return (X, kappa, r - 1, Mg)
    return None

def from_rules(names, rules, dual):
    """Build N from a dict {(a,b): {c: mult}} on names; unspecified products filled by
    unit rules only (caller must give all nonunit products)."""
    idx = {n: i for i, n in enumerate(names)}
    r = len(names)
    N = [[[0] * r for _ in range(r)] for _ in range(r)]
    for a in range(r):
        N[0][a][a] = 1; N[a][0][a] = 1
    for (a, b), prod in rules.items():
        for c, m in prod.items():
            N[idx[a]][idx[b]][idx[c]] = m
    return FusionRing(N, [idx[dual[n]] for n in names])
