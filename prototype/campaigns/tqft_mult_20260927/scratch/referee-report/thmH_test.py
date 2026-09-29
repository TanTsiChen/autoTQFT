# Referee pre-screen: test the Theorem H forward structure (violator = rank-one extension of an
# integral ring K) on every enumerated ring in the campaign's exhaustive small-rank files.
import itertools, numpy as np, sys
from itertools import permutations
S = '$AUTOTQFT_WORK/multiplicity-budget/scratch/'
def orbits(r, dual):
    orb = {}; reps = []
    for a in range(1, r):
        for b in range(1, r):
            for c in range(1, r):
                if (a, b, c) in orb: continue
                k = len(reps); reps.append((a, b, c)); st = [(a, b, c)]; orb[(a, b, c)] = k
                while st:
                    x, y, z = st.pop()
                    for w in ((dual[x], z, y), (z, dual[y], x)):
                        if w not in orb: orb[w] = k; st.append(w)
    return orb, reps
def find_dual(r, header):
    want = header.split(':')[1].split()
    for perm in itertools.product(range(r), repeat=r):
        dual = list(perm)
        if dual[0] != 0 or any(dual[dual[i]] != i for i in range(r)): continue
        orb, reps = orbits(r, dual)
        if [''.join(map(str, t)) for t in reps] == want: return dual, orb
    raise SystemExit('no dual for ' + header)
def ring(r, dual, orb, vals):
    N = np.zeros((r, r, r), dtype=np.int64)
    for a in range(r):
        for b in range(r):
            for c in range(r):
                if a == 0: N[a, b, c] = (b == c)
                elif b == 0: N[a, b, c] = (a == c)
                elif c == 0: N[a, b, c] = (b == dual[a])
                else: N[a, b, c] = vals[orb[(a, b, c)]]
    return N
def fpdim(N):
    r = N.shape[0]; A = N.sum(axis=0).astype(float)  # A[b,c] = sum_a N_ab^c
    w, v = np.linalg.eig(A.T @ np.eye(r)) if False else np.linalg.eig(N.sum(axis=0).T.astype(float))
    # d satisfies d_a d_b = sum_c N_ab^c d_c ; use left-multiplication matrix of sum of basis
    Lm = sum(N[a].astype(float) for a in range(r))  # Lm[b,c]
    w, v = np.linalg.eig(Lm)
    i = np.argmax(w.real); d = np.abs(v[:, i].real); d = d / d[0]
    return d
tot = 0; viol = 0; bad = []
for f in ['r3sd_L30.txt', 'r3p_L30.txt', 'r4sd_L17.txt', 'r4pair_L20.txt', 'r5sd_L4.txt', 'r5p1_L4.txt', 'r5p2_L5.txt']:
    lines = open(S + f).read().split('\n')
    r = int(f[1]); dual, orb = find_dual(r, lines[0])
    for ln in lines[1:]:
        if not ln.strip(): continue
        vals = list(map(int, ln.split())); N = ring(r, dual, orb, vals); d = fpdim(N)
        # sanity: FP homomorphism
        assert np.allclose(np.outer(d, d), np.tensordot(N, d, axes=([2], [0])), atol=1e-6), (f, ln)
        tot += 1
        M = N[1:, 1:, 1:].max() if r > 1 else 1; M = max(M, 1)
        D = (d ** 2).sum(); slack = D - r + 2 - M * M - M
        if slack > 1e-7: continue
        viol += 1
        # Theorem H structure
        maxers = [t for t in itertools.product(range(r), repeat=3) if N[t] == M]
        X = maxers[0][0]
        ok = all(t == (X, X, X) for t in maxers) and dual[X] == X
        K = [c for c in range(r) if c != X]
        ok = ok and all(abs(d[c] - round(d[c])) < 1e-7 for c in K)
        ok = ok and all(N[X, X, c] == round(d[c]) for c in K)
        ok = ok and all(N[X, c, e] == (round(d[c]) if e == X else 0) for c in K for e in range(r))
        ok = ok and all(N[a, b, X] == 0 for a in K for b in K)
        kappa = round(sum(d[c] ** 2 for c in K)); k = len(K)
        ok = ok and (M >= 3 * kappa - k + 1)
        if not ok: bad.append((f, ln, float(slack), M))
print('rings', tot, 'violators (slack <= 1e-7)', viol, 'violators NOT of rank-one-extension shape:', len(bad))
for b in bad[:20]: print(b)
