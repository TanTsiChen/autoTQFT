# Exhaustive enumeration of fusion rings of rank r with all multiplicities <= B (every duality
# pattern), by backtracking on the orbit variables tau(i,j,k) = N_{ij}^{k*}.  For each ring,
# up to isomorphism: exact budget sign, exact check of Lemma (b) on every maximizing triple,
# and comparison of the violation set with the classification theorem.
import sys, itertools, time
sys.path.insert(0, '$AUTOTQFT_WORK/multiplicity-budget/scratch')
from fring import FusionRing, budget_sign, rkm_form, dim_ge

def duality_patterns(r):
    n = r - 1
    pats = []
    for p in range(n // 2 + 1):
        du = [0] * r
        i = 1
        for _ in range(p):
            du[i] = i + 1; du[i + 1] = i; i += 2
        while i < r:
            du[i] = i; i += 1
        pats.append(du)
    return pats

def enumerate_rings(r, B):
    for du in duality_patterns(r):
        nu = range(1, r)
        orb = {}
        orbits = []
        for t in itertools.product(nu, repeat=3):
            if t in orb:
                continue
            o = set(); stack = [t]
            while stack:
                u = stack.pop()
                if u in o: continue
                o.add(u)
                a, b, c = u
                stack.append((b, c, a))
                stack.append((du[c], du[b], du[a]))
            for u in o: orb[u] = len(orbits)
            orbits.append(sorted(o))
        nv = len(orbits)
        # N_{ab}^c as ('c', value) or ('v', var)
        def ent(a, b, c):
            if a == 0: return ('c', 1 if b == c else 0)
            if b == 0: return ('c', 1 if a == c else 0)
            if c == 0: return ('c', 1 if b == du[a] else 0)
            return ('v', orb[(a, b, du[c])])
        R = range(r)
        # associativity equations with nonunit a,b,c and any e
        eqs_by_last = [[] for _ in range(nv)]
        const_ok = True
        for a, b, c in itertools.product(nu, repeat=3):
            for e in R:
                terms = []
                for f in R:
                    terms.append((1, ent(a, b, f), ent(f, c, e)))
                    terms.append((-1, ent(b, c, f), ent(a, f, e)))
                vars_in = [t[1] for t in (x for tt in terms for x in tt[1:]) if t[0] == 'v']
                if not vars_in:
                    continue
                eqs_by_last[max(vars_in)].append(terms)
        vals = [0] * nv
        def ev(x):
            return x[1] if x[0] == 'c' else vals[x[1]]
        def rec(i):
            if i == nv:
                yield list(vals); return
            for v in range(B + 1):
                vals[i] = v
                good = True
                for terms in eqs_by_last[i]:
                    s = 0
                    for sg, x1, x2 in terms:
                        s += sg * ev(x1) * ev(x2)
                    if s != 0:
                        good = False; break
                if good:
                    yield from rec(i + 1)
            vals[i] = 0
        for sol in rec(0):
            N = [[[0] * r for _ in R] for _ in R]
            for a in R:
                for b in R:
                    for c in R:
                        e_ = ent(a, b, c)
                        N[a][b][c] = e_[1] if e_[0] == 'c' else sol[e_[1]]
            yield FusionRing(N, du)

def canon(Rg):
    r = Rg.r; best = None
    for perm in itertools.permutations(range(1, r)):
        p = [0] + list(perm)  # new index p[i] for old i
        du2 = [0] * r
        for i in range(r): du2[p[i]] = p[Rg.dual[i]]
        N2 = [[[0] * r for _ in range(r)] for _ in range(r)]
        for a in range(r):
            for b in range(r):
                for c in range(r):
                    N2[p[a]][p[b]][p[c]] = Rg.N[a][b][c]
        key = (tuple(du2), tuple(v for A in N2 for Bb in A for v in Bb))
        if best is None or key < best: best = key
    return best

if __name__ == '__main__':
    r = int(sys.argv[1]); B = int(sys.argv[2])
    t0 = time.time()
    seen = set(); nring = 0; nviol = 0; mism = 0; lemma_fail = 0
    viol_list = []
    for Rg in enumerate_rings(r, B):
        key = canon(Rg)
        if key in seen: continue
        seen.add(key)
        Rg.check_axioms()
        nring += 1
        M = Rg.maxmult()
        sgn = budget_sign(Rg)
        form = rkm_form(Rg)
        pred = (form is not None and form[3] >= 3 * form[1] - form[2] + 1)
        if (sgn < 0) != pred:
            mism += 1; print('MISMATCH', Rg.N, Rg.dual, sgn, form)
        if sgn < 0:
            nviol += 1; viol_list.append((M, form))
        # Lemma (b): every maximizing triple has all three dims >= M
        for a in range(r):
            for b in range(r):
                for c in range(r):
                    if Rg.N[a][b][c] == M:
                        for u in {a, b, c}:
                            if not dim_ge(Rg, u, M):
                                lemma_fail += 1
    print(f'rank {r}, B={B}: {nring} fusion rings up to iso; violations {nviol}; '
          f'classification mismatches {mism}; lemma(b) failures {lemma_fail}; {time.time()-t0:.1f}s')
    for v in viol_list: print('  violator: M =', v[0], ' R(K,M) data (X,kappa,k,M) =', v[1])
