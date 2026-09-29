# Are the session-28 twisted-double audit rows distinct fusion rings? Regenerate N exactly
# (session-28 method code, unchanged except returning N) and test ring isomorphism by backtracking.
import sys, itertools as it
sys.path.insert(0, '.')
from dpr_regen import double
def iso(N1, d1, N2, d2):
    r = len(N1)
    if r != len(N2) or sorted(d1) != sorted(d2): return False
    # candidate images by dimension and self-fusion signature
    sig = lambda N, d, a: (d[a], N[a][a][a], sorted(N[a][b][c] for b in range(r) for c in range(r)))
    s1 = [sig(N1, d1, a) for a in range(r)]; s2 = [sig(N2, d2, a) for a in range(r)]
    order = sorted(range(r), key=lambda a: sum(1 for b in range(r) if s2[b] == s1[a]))
    def ok(p):
        ks = list(p)
        for a in ks:
            for b in ks:
                for c in ks:
                    if N1[a][b][c] != N2[p[a]][p[b]][p[c]]: return False
        return True
    def bt(i, p, used):
        if i == r: return True
        a = order[i]
        for b in range(r):
            if b in used or s2[b] != s1[a]: continue
            p[a] = b
            if ok(p) and bt(i + 1, p, used | {b}): return True
            del p[a]
        return False
    return bt(0, {}, set())
res = {}
for g, ks in (('S3', (0, 1)), ('A4', (0, 1, 2))):
    rings = [double(g, k) for k in ks]
    for (i, (Na, da)), (j, (Nb, db)) in it.combinations(list(enumerate(rings)), 2):
        print(g, 'omega', ks[i], 'vs', ks[j], 'isomorphic as fusion rings:', iso(Na, da, Nb, db), flush=True)
# sanity: self-isomorphism and a simple distinguishing invariant
from collections import Counter
for g, ks in (('S3', (0, 1)), ('A4', (0, 1, 2))):
    for k in ks:
        N, d = double(g, k); r = len(N)
        assert iso(N, d, N, d)
        inv = (sorted(d), Counter(N[a][b][c] for a in range(r) for b in range(r) for c in range(r)),
               sorted((d[a], N[a][a][a]) for a in range(r)), sum(1 for a in range(r) if all(N[a][b][c] == N[b][a][c] for b in range(r) for c in range(r))))
        print(g, k, 'dims', sorted(d), 'entry histogram', dict(sorted(inv[1].items())), 'self-fusion N_aa^a by dim', inv[2])
