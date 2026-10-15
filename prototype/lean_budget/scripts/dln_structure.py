#!/usr/bin/env python3
"""Exploratory (NOT machine-checked): integral programme of `integral_program.py` with the
Dong-Lin-Ng Galois symmetry of the T-matrix imposed.

For a Galois automorphism sigma_u of Q(zeta_n) (u a unit mod n), the Galois permutation of the
simples of Z(C) satisfies theta_{sigma^(Z)} = theta_Z^(u^2) (Dong-Lin-Ng, Congruence property of
modular categories, Thm II(iii); the central charge of a Drinfeld centre is trivial) and acts on
types by (a, b) -> (a, k a - b) when sigma_u moves sqrt(s), (a, b) -> (a, b) otherwise
(`exists_galois_ab_perm`).  Hence:
  (i)  m(w) = m(w^(u^2)) for the square masses m(w) = sum_{theta_Z = w} b_Z^2;
  (ii) the multiset of a>0 types at exponent e*u^2 is the image of that at e.
(i) is imposed in the moment search (ip.DLN = True), (ii) in the structure search below."""
import sys, time
from math import gcd
from collections import Counter
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import integral_program as ip


def flips(P, u):
    rs = ip.sqrt_sqfree(P.F, P.s)
    g = rs.galois(u)
    if g == rs:
        return False
    assert g == rs * (-1)
    return True


def structure_search_dln(P, m, mmax=8, max_states=200000, ansatz=False):
    from verlinde_v import verlinde_V
    N, k, n = P.N, P.k, P.n
    units = [u for u in range(1, n) if gcd(u, n) == 1]
    fl = {u: flips(P, u) for u in units}
    phi = lambda S: tuple(sorted((a, k * a - b) for a, b in S))
    # orbits of exponents under e -> e u^2
    seen, orbits = set(), []
    for e in range(n):
        if e in seen:
            continue
        orb = {}
        for u in units:
            orb.setdefault(e * u * u % n, []).append(fl[u])
        seen |= set(orb)
        orbits.append((e, orb))
    states = {(): None}
    choice = {}
    for e, orb in orbits:
        opts = ip.multisets_at(N, k, P.mK.get(e, 0), e == 0, int(m[e]))
        if not opts:
            return None, f"no structure at e={e}"
        good_opts = []
        if ansatz:
            dims = sorted(dY for (dY, r) in P.ZK if int(r * n) % n == e)
            opts = [o for o in opts if sorted(a for a, b in o) == sorted(dims * 2)
                    and tuple(sorted(o)) == phi(o)]
        for o in opts:
            o = tuple(sorted(o))
            assign, ok = {}, True
            for e2, fls in orb.items():
                imgs = {phi(o) if f else o for f in fls}
                if len(imgs) != 1:
                    ok = False
                    break
                img = imgs.pop()
                if sum(b * b for a, b in img) > int(m[e2]):
                    ok = False
                    break
                assign[e2] = img
            if ok:
                good_opts.append(assign)
        if not good_opts:
            return None, f"no DLN-symmetric structure on orbit of e={e}"
        if all(all(len(v) == 0 for v in a.values()) for a in good_opts) and len(good_opts) == 1:
            continue
        new = {}
        for st in states:
            for a in good_opts:
                c = Counter(dict(st))
                for v in a.values():
                    c.update(v)
                key = tuple(sorted(c.items()))
                if key not in new:
                    new[key] = (st, a)
                    choice[key] = (st, a)
                if len(new) > max_states:
                    return None, "too many states"
        states = new
    total = sum(int(v) for v in m)
    good = []
    for st in states:
        c = dict(st)
        if any(c.get((a, b), 0) != c.get((a, k * a - b), 0) for (a, b) in c):
            continue
        used = sum(cnt * b * b for (a, b), cnt in c.items())
        pure = total - used
        lst = [(a, b, cnt) for (a, b), cnt in c.items()] + [(0, 1, pure)]
        for sgn in [1, -1]:
            hs, okv, eig = verlinde_V(N, k, lst, mmax, sgn)
            if okv and eig:
                per = {}
                key = st
                while key in choice:
                    prev, a = choice[key]
                    per.update(a)
                    key = prev
                good.append((c, pure, sgn, [str(h.p) for h in hs[:6]], per))
                break
    return good, f"{len(states)} states"


def run(N, k, cands, n, want=200, timeout=3000, ansatz=False):
    ip.DLN = True
    for label, ZK in cands:
        for eps in [1, -1]:
            for nu2 in [1, -1]:
                t0 = time.time()
                try:
                    res = ip.csearch(N, k, ZK, n, eps, nu2, want=want, timeout=timeout)
                except Exception as ex:
                    print(label, eps, nu2, "error", repr(ex)[:200], flush=True)
                    continue
                if res[0] != "feasible":
                    print(label, eps, nu2, res[0], str(res[1])[:200], round(time.time() - t0, 1), flush=True)
                    continue
                P = res[3]
                found = None
                why = Counter()
                for lam, m in res[1]:
                    good, info = structure_search_dln(P, m, ansatz=ansatz)
                    if good:
                        found = (m, good[0])
                        break
                    why[info.split(' on')[0] if info else info] += 1
                if found:
                    m, (c, pure, sgn, hom, per) = found
                    print(label, eps, nu2, "FEASIBLE(DLN)", {f"{a},{b}": v for (a, b), v in c.items()},
                          "pure", pure, "m", {e: int(v) for e, v in enumerate(m) if v},
                          "per", {e: o for e, o in sorted(per.items()) if o}, round(time.time() - t0, 1), flush=True)
                else:
                    print(label, eps, nu2, f"m-feasible ({len(res[1])} m), no DLN structure:", dict(why),
                          round(time.time() - t0, 1), flush=True)


if __name__ == "__main__":
    from metric_groups import metric_groups
    N, k, n = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    primes = tuple(int(x) for x in sys.argv[4].split(',')) if len(sys.argv) > 4 else (N,)
    cands = []
    for i, tw in enumerate(metric_groups(primes)):
        if all((r * n).denominator == 1 for r in tw):
            cands.append((f"centre#{i}", [(1, r) for r in tw]))
    run(N, k, cands, n, ansatz=('ansatz' in sys.argv))
