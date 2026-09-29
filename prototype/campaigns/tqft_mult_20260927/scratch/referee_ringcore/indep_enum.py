# Independent referee enumerator (does not import the author's code).
# Enumerate fusion rings of rank r, all duality involutions, non-unit orbit values in [0,B].
# For each ring (deduplicated up to iso): exact BI sign, exact test of the classification
# "violator <=> R(K,M) with M >= 3kappa-k+1", Lemma (b) on maximizing triples, and
# Proposition W on weakly integral rings.  Decisions are exact (rational isolating intervals).
import itertools, sys, time
import sympy as sp

x = sp.Symbol('x')


def involutions(r):
    # involutions on {1..r-1}
    elems = list(range(1, r))
    res = []
    def rec(rem, cur):
        if not rem:
            res.append([0] + [cur[i] for i in range(1, r)])
            return
        a = rem[0]
        # fixed
        cur[a] = a
        rec(rem[1:], cur)
        for b in rem[1:]:
            cur[a] = b; cur[b] = a
            rec([e for e in rem[1:] if e != b], cur)
            cur[b] = None
        cur[a] = None
    rec(elems, [None] * r)
    return res


def orbits(r, du):
    orb = {}
    reps = []
    for a in range(1, r):
        for b in range(1, r):
            for c in range(1, r):
                if (a, b, c) in orb:
                    continue
                o = len(reps); reps.append((a, b, c))
                stack = [(a, b, c)]; orb[(a, b, c)] = o
                while stack:
                    p, q, s = stack.pop()
                    for w in ((du[p], s, q), (s, du[q], p)):
                        if w not in orb:
                            orb[w] = o; stack.append(w)
    return orb, reps


def enumerate_rings(r, B, du):
    orb, reps = orbits(r, du)
    no = len(reps)
    def fixed(a, b, c):
        if a == 0: return 1 if b == c else 0
        if b == 0: return 1 if a == c else 0
        return 1 if b == du[a] else 0
    # equations bucketed by max orbit
    idx = {}
    for a in range(r):
        for b in range(r):
            for c in range(r):
                idx[(a, b, c)] = orb.get((a, b, c), -1) if (a and b and c) else -1
    eqs = [[] for _ in range(no)]
    for a in range(1, r):
        for b in range(1, r):
            for c in range(1, r):
                for f in range(r):
                    m = -1
                    for t in range(r):
                        m = max(m, idx[(a, b, t)], idx[(t, c, f)], idx[(b, c, t)], idx[(a, t, f)])
                    if m >= 0:
                        eqs[m].append((a, b, c, f))
    val = [0] * no
    def N(a, b, c):
        o = idx[(a, b, c)]
        return fixed(a, b, c) if o < 0 else val[o]
    out = []
    def rec(i):
        if i == no:
            out.append([[[N(a, b, c) for c in range(r)] for b in range(r)] for a in range(r)])
            return
        for v in range(B + 1):
            val[i] = v
            ok = True
            for (a, b, c, f) in eqs[i]:
                s = 0
                for t in range(r):
                    s += N(a, b, t) * N(t, c, f) - N(b, c, t) * N(a, t, f)
                if s:
                    ok = False; break
            if ok:
                rec(i + 1)
    rec(0)
    return out


def canon_key(N, du):
    r = len(du)
    best = None
    for perm in itertools.permutations(range(1, r)):
        p = (0,) + perm
        inv = [0] * r
        for a in range(r): inv[p[a]] = a
        dnew = tuple(p[du[inv[a]]] for a in range(r))
        key = (dnew, tuple(N[inv[a]][inv[b]][inv[c]] for a in range(r) for b in range(r) for c in range(r)))
        if best is None or key < best:
            best = key
    return best


def lam_max_sign(Mat, t):
    """exact sign of lambda_max(Mat) - t for symmetric integer Mat, rational t."""
    p = sp.Poly(sp.sqf_part(Mat.charpoly(x).as_expr()), x)
    t = sp.Rational(t)
    if p.eval(t) == 0:
        # t is an eigenvalue; is it the largest?
        roots_gt = p.count_roots(t, None) - 1
        return 1 if roots_gt > 0 else 0
    return 1 if p.count_roots(t, None) > 0 else -1


def mats(N):
    r = len(N)
    L = [sp.Matrix(r, r, lambda c, b: N[a][b][c]) for a in range(r)]
    return L


def rkm(N, du):
    r = len(N)
    for X in range(1, r):
        if du[X] != X: continue
        K = [c for c in range(r) if c != X]
        n = {c: N[X][X][c] for c in K}
        ok = all(n[c] >= 1 and N[X][c][X] == n[c] and N[c][X][X] == n[c] for c in K)
        ok = ok and all(N[X][c][e] == 0 and N[c][X][e] == 0 for c in K for e in K)
        ok = ok and all(N[c][cc][X] == 0 for c in K for cc in K)
        ok = ok and all(n[a] * n[b] == sum(N[a][b][e] * n[e] for e in K) for a in K for b in K)
        if ok:
            kappa = sum(n[c] ** 2 for c in K)
            return (X, kappa, len(K), N[X][X][X])
    return None


def is_perfect_square_dim(La):
    # d_a^2 = lambda_max(La La^T); decide whether d_a^2 is an integer square, and whether an integer
    Mat = La * La.T
    p = sp.Poly(sp.sqf_part(Mat.charpoly(x).as_expr()), x)
    ints = [rt for rt in sp.roots(p, filter='Z').keys()] if p.degree() > 0 else []
    # largest root
    lm = max(sp.Poly(p).real_roots())
    return lm


def analyse(r, B, verbose=False):
    t0 = time.time()
    seen = set(); tot = 0; viol = []; mism = []; lemb_fail = 0; pw_fail = 0; wi = 0
    integral_rank = []
    for du in involutions(r):
        for N in enumerate_rings(r, B, du):
            key = canon_key(N, du)
            if key in seen: continue
            seen.add(key); tot += 1
            M = max(N[a][b][c] for a in range(r) for b in range(r) for c in range(r))
            L = mats(N)
            C = sp.zeros(r, r)
            for a in range(r): C += L[a] * L[a].T
            sgn = lam_max_sign(C, r - 2 + M * M + M)
            violates = sgn < 0
            f = rkm(N, du)
            predicted = f is not None and f[3] >= 3 * f[1] - f[2] + 1
            if violates != predicted:
                mism.append((N, du, f))
            if violates:
                viol.append((du, f))
            # lemma (b): every element in maximizing triple has d >= M
            elems = set()
            for a in range(r):
                for b in range(r):
                    for c in range(r):
                        if N[a][b][c] == M: elems |= {a, b, c}
            for u in elems:
                if lam_max_sign(L[u] * L[u].T, M * M) < 0:
                    lemb_fail += 1
            # weakly integral / PW : d_a^2 integer for all a
            dsq = []
            weak = True
            for a in range(r):
                Mat = L[a] * L[a].T
                p = sp.Poly(sp.sqf_part(Mat.charpoly(x).as_expr()), x)
                zr = [z for z in sp.roots(p, filter='Z').keys()]
                cand = [z for z in zr if z > 0 and lam_max_sign(Mat, z) == 0]
                if cand:
                    dsq.append(cand[0])
                else:
                    weak = False; break
            if weak:
                wi += 1
                for X in range(r):
                    if N[X][X][X] >= 1 and sp.sqrt(dsq[X]).is_integer is not True:
                        pw_fail += 1
                if all(sp.sqrt(q).is_integer for q in dsq):
                    integral_rank.append((du, [int(sp.sqrt(q)) for q in dsq], N))
    return dict(r=r, B=B, rings=tot, violators=viol, mismatches=len(mism), lemb_fail=lemb_fail,
                weakly_integral=wi, pw_fail=pw_fail, integral=integral_rank, secs=time.time() - t0,
                mism_list=mism[:3])


if __name__ == '__main__':
    r = int(sys.argv[1]); B = int(sys.argv[2])
    res = analyse(r, B)
    print(f"rank {r} B<={B}: rings {res['rings']}, violators {len(res['violators'])}, "
          f"classification mismatches {res['mismatches']}, lemma(b) failures {res['lemb_fail']}, "
          f"weakly integral {res['weakly_integral']}, PW failures {res['pw_fail']}, {res['secs']:.1f}s")
    for v in res['violators']:
        print('  violator dual', v[0], 'R(K,M) data (X,kappa,k,M) =', v[1])
    print('  integral rings (dims):', [(i[0], i[1]) for i in res['integral']])
    for m in res['mism_list']:
        print('  MISMATCH', m)
