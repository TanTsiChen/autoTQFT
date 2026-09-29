"""SU(3)_k and PSU(3)_k (triality-zero part, 3 does not divide k) fusion rings:
exact integer fusion by the Begin-Mathieu-Walton BZ-triangle formula, cross-checked against
the Verlinde formula (float64 Kac-Peterson S-matrix, rounded) for small k.
Budget slack, S2 (local self-multiplicity) and stabilizer-bound tests with integer certificates:
  * D - r >= L := sum_i ( sum_c N_{i i*}^c - 1 )   (every d_c >= 1)
  * FPdim(X X* - M_X X) >= sum_{Z != X} N_{X X*}^Z
Exact quantum dimensions are sympy expressions in sin(pi/(k+3)).
"""
import itertools, json, sys
import numpy as np
import sympy as sp


def weights(k):
    return [(a, b) for a in range(k + 1) for b in range(k + 1 - a)]


def dual(l):
    return (l[1], l[0])


def bz(l, m, n, k=None):
    """multiplicity of the invariant in V_l (x) V_m (x) V_n  (level k fusion if k given)"""
    s1 = l[0] + m[0] + n[0]; s2 = l[1] + m[1] + n[1]
    if (2*s1 + s2) % 3 or (s1 + 2*s2) % 3:
        return 0
    A = (2*s1 + s2)//3; B = (s1 + 2*s2)//3
    kmin = max(l[0] + l[1], m[0] + m[1], n[0] + n[1], A - min(l[0], m[0], n[0]), B - min(l[1], m[1], n[1]))
    kmax = min(A, B)
    if k is not None:
        kmax = min(kmax, k)
    return max(0, kmax - kmin + 1)


def fusion(k):
    W = weights(k); idx = {w: i for i, w in enumerate(W)}; r = len(W)
    N = np.zeros((r, r, r), dtype=np.int64)
    for a, b, c in itertools.product(range(r), repeat=3):
        N[a, b, c] = bz(W[a], W[b], dual(W[c]), k)
    return W, N


def verlinde(k):
    W = weights(k); r = len(W); kap = k + 3
    def vec(l):
        v = np.array([l[0] + l[1] + 2, l[1] + 1, 0], dtype=float)
        return v - v.mean()
    perms = list(itertools.permutations(range(3)))
    sgn = [np.linalg.det(np.eye(3)[list(p)]) for p in perms]
    S = np.zeros((r, r), dtype=complex)
    for i, l in enumerate(W):
        for j, m in enumerate(W):
            vl, vm = vec(l), vec(m)
            S[i, j] = sum(s * np.exp(-2j*np.pi*np.dot(vl[list(p)], vm)/kap) for p, s in zip(perms, sgn))
    S = S / np.sqrt(np.real(np.sum(S[0] * S[0].conj())))
    if S[0, 0].real < 0:
        S = -S
    N = np.zeros((r, r, r), dtype=np.int64)
    Sd = S.conj()
    for a, b, c in itertools.product(range(r), repeat=3):
        val = np.sum(S[a] * S[b] * Sd[c] / S[0])
        N[a, b, c] = int(round(val.real))
        assert abs(val - round(val.real)) < 1e-8
    return W, N


def qdim_exact(l, k):
    kap = k + 3
    q = lambda n: sp.sin(n*sp.pi/kap)/sp.sin(sp.pi/kap)
    return q(l[0] + 1)*q(l[1] + 1)*q(l[0] + l[1] + 2)/q(2)


def analyse(W, N, k, label, sub=None):
    r_all = len(W)
    keep = list(range(r_all)) if sub is None else sub
    W2 = [W[i] for i in keep]; N2 = N[np.ix_(keep, keep, keep)]
    idx = {w: i for i, w in enumerate(W2)}
    r = len(W2)
    dualidx = [idx[dual(w)] for w in W2]
    M = int(N2.max())
    argmax = [(W2[a], W2[b], W2[c]) for a, b, c in itertools.product(range(r), repeat=3) if N2[a, b, c] == M]
    xxx_sd = sorted({t[0] for t in argmax if t[0] == t[1] == t[2] and dualidx[idx[t[0]]] == idx[t[0]]})
    # integer certificate for the budget
    L = sum(int(N2[i, dualidx[i], :].sum()) - 1 for i in range(r))
    need = M*M + M - 2
    # exact D (sympy) and float value
    dims = [qdim_exact(w, k) for w in W2]
    D = sum(dd**2 for dd in dims)
    Df = float(sp.N(D, 30))
    kap = k + 3
    Dformula = 3*kap**2/(64*sp.sin(sp.pi/kap)**4*sp.sin(2*sp.pi/kap)**2)
    if sub is not None:
        Dformula = Dformula/3
    assert abs(float(sp.N(Dformula - D, 40))) < 1e-25, (label, Df)
    slack_f = Df - r + 2 - M*M - M
    # S2 test per simple X
    s2_fail = []; s2_uncertified = []
    stab_viol = []
    inv = [i for i in range(r) if abs(float(sp.N(dims[i], 20)) - 1) < 1e-12]
    for X in range(1, r):
        Xs = dualidx[X]
        MX = int(N2[X, Xs, X])
        if MX == 0:
            continue
        cert = int(N2[X, Xs, :].sum()) - MX
        if 2*cert >= MX:
            pass
        else:
            dX = dims[X]
            val = sp.N(dX**2 - MX*dX - sp.Rational(MX, 2), 40)
            (s2_fail if val < 0 else s2_uncertified).append((W2[X], MX, str(val)))
        stab = [g for g in inv if N2[g, X, X] == 1]
        if dualidx[X] == X and N2[X, X, X] > 2*len(stab):
            stab_viol.append((W2[X], int(N2[X, X, X]), len(stab)))
    return dict(label=label, rank=r, M=M, Dformula=str(Dformula), argmax_selfdual_XXX=xxx_sd, n_argmax=len(argmax),
                budget_need=need, integer_lower_bound_D_minus_r=L, budget_certified_by_integers=L >= need,
                D_float=Df, slack_float=slack_f, S2_failures=s2_fail, S2_needing_exact=s2_uncertified,
                stabilizer_bound_violations=stab_viol[:6], n_stab_viol=len(stab_viol))


if __name__ == '__main__':
    kmax = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    # cross-check BZ vs Verlinde
    for k in range(1, 8):
        W1, N1 = fusion(k); W2, N2 = verlinde(k)
        assert W1 == W2 and np.array_equal(N1, N2), k
    print('BZ fusion == Verlinde fusion for k=1..7')
    out = []
    for k in range(1, kmax + 1):
        W, N = fusion(k)
        out.append(analyse(W, N, k, f'SU(3)_{k}'))
        if k % 3:
            sub = [i for i, w in enumerate(W) if (w[0] - w[1]) % 3 == 0]
            out.append(analyse(W, N, k, f'PSU(3)_{k}', sub))
    for o in out:
        print(json.dumps(o, default=str))
