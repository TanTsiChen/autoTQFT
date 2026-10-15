"""Twist data of centres Z(K) used by the integral programme (exploratory, not machine-checked).

* `metric_groups(A)`: for an abelian group A = Z_{m1} x ... (given as a tuple of orders), all
  twist multisets of pointed modular categories D (|D| = |A|^2) with a Lagrangian subgroup
  isomorphic to A.  For rank(A) <= 2 these are exactly the centres Z(Vec_A^omega), omega in
  H^3(A, U(1)) (cocycles of type I and II only, so every Z(Vec_A^omega) is pointed).
* `double_cyclic_centralizers(G)`: centres D^omega(G) for groups all of whose centralizers of
  nontrivial elements are cyclic-or-handled, built from flux classes.

Twists are returned as a list of (dim, Fraction r) meaning theta = exp(2 pi i r).
"""
from fractions import Fraction as Fr
from itertools import product
from math import gcd


def elements(orders):
    return list(product(*[range(m) for m in orders]))


def metric_groups(A):
    """All twist multisets (as sorted tuples of Fractions mod 1) of nondegenerate quadratic
    forms on abelian groups of order |A|^2 that admit a Lagrangian subgroup isomorphic to A."""
    n = 1
    for m in A:
        n *= m
    results = set()
    for D in abelian_groups(n * n):
        for q in quadratic_forms(D):
            if has_lagrangian(D, q, A):
                results.add(tuple(sorted(q.values())))
    return sorted(results)


def abelian_groups(n):
    """Abelian groups of order n as tuples of prime-power cyclic orders."""
    fac = {}
    m, p = n, 2
    while m > 1:
        while m % p == 0:
            fac[p] = fac.get(p, 0) + 1
            m //= p
        p += 1
    per_prime = []
    for p, e in fac.items():
        per_prime.append([tuple(p ** a for a in part) for part in partitions(e)])
    return [sum(c, ()) for c in product(*per_prime)]


def partitions(e, mx=None):
    if mx is None:
        mx = e
    if e == 0:
        yield ()
        return
    for a in range(min(e, mx), 0, -1):
        for rest in partitions(e - a, a):
            yield (a,) + rest


def quadratic_forms(D):
    """Nondegenerate quadratic forms q: D -> Q/Z, D = prod Z_{m_i} (prime powers)."""
    r = len(D)
    els = elements(D)
    # q(g_i) in (1/(2 m_i)) Z / Z (needs 2 m_i q(g_i) in Z and m_i^2 q(g_i) in Z)
    diag_choices = []
    for m in D:
        ch = []
        for t in range(2 * m):
            v = Fr(t, 2 * m)
            if (v * m * m).denominator == 1:
                ch.append(v)
        diag_choices.append(ch)
    pairs = [(i, j) for i in range(r) for j in range(i + 1, r)]
    off_choices = []
    for (i, j) in pairs:
        g = gcd(D[i], D[j])
        off_choices.append([Fr(t, g) for t in range(g)])
    seen = []
    for diag in product(*diag_choices):
        for off in product(*off_choices):
            b = {}
            for (i, j), v in zip(pairs, off):
                b[(i, j)] = v
            q = {}
            for x in els:
                v = sum(x[i] * x[i] * diag[i] for i in range(r))
                v += sum(x[i] * x[j] * b[(i, j)] for (i, j) in pairs)
                q[x] = v - (v.numerator // v.denominator)
            if not well_defined(D, q, diag, b, pairs):
                continue
            if not nondegenerate(D, q):
                continue
            yield q


def addv(D, x, y):
    return tuple((a + c) % m for a, c, m in zip(x, y, D))


def well_defined(D, q, diag, b, pairs):
    # check q(x + m_i e_i) = q(x) via the formula: need periodicity; test directly
    r = len(D)
    for i in range(r):
        m = D[i]
        # q(x) formula with x_i -> x_i + m must agree
        for x in [tuple(0 for _ in D)] + [tuple(1 if t == j else 0 for t in range(r)) for j in range(r)]:
            y = list(x)
            y[i] += m
            v = sum(y[a] * y[a] * diag[a] for a in range(r))
            v += sum(y[a] * y[c] * b[(a, c)] for (a, c) in pairs)
            v = v - (v.numerator // v.denominator)
            if v != q[x]:
                return False
    return True


def bil(D, q, x, y):
    v = q[addv(D, x, y)] - q[x] - q[y]
    return v - (v.numerator // v.denominator)


def nondegenerate(D, q):
    els = list(q.keys())
    gens = [tuple(1 if t == j else 0 for t in range(len(D))) for j in range(len(D))]
    zero = tuple(0 for _ in D)
    for x in els:
        if x == zero:
            continue
        if all(bil(D, q, x, g) == 0 for g in gens):
            return False
    return True


def subgroup_gen(D, gens):
    zero = tuple(0 for _ in D)
    S = {zero}
    frontier = [zero]
    while frontier:
        nf = []
        for x in frontier:
            for g in gens:
                y = addv(D, x, g)
                if y not in S:
                    S.add(y)
                    nf.append(y)
        frontier = nf
    return S


def iso_type(D, S):
    """invariant: multiset of element orders"""
    def order(x):
        k, y = 1, x
        zero = tuple(0 for _ in D)
        while y != zero:
            y = addv(D, y, x)
            k += 1
        return k
    return tuple(sorted(order(x) for x in S))


def has_lagrangian(D, q, A):
    n = 1
    for m in A:
        n *= m
    zero = tuple(0 for _ in D)
    iso = [x for x in q if q[x] == 0]
    target = iso_type(A, set(elements(A)))
    # search subgroups generated by <= len(A) isotropic elements
    for gens in product(iso, repeat=len(A)):
        S = subgroup_gen(D, gens)
        if len(S) == n and all(q[x] == 0 for x in S):
            if iso_type(D, S) == target:
                return True
    return False


def twisted_cyclic(nn, p):
    """Z(Vec_{Z_n}^{omega_p}) twists exp(2 pi i (ab/n + p a^2 / n^2))."""
    out = []
    for a in range(nn):
        for b in range(nn):
            v = Fr(a * b, nn) + Fr(p * a * a, nn * nn)
            out.append(v - (v.numerator // v.denominator))
    return tuple(sorted(out))


if __name__ == "__main__":
    for A in [(4,), (2, 2), (5,)]:
        ms = metric_groups(A)
        print(A, len(ms))
        for t in ms:
            from collections import Counter
            print("  ", sorted(Counter(t).items()))
