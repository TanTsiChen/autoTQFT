"""From exhaustive rank-2/3 enumerations (multiplicities <= L), list the integral rings
(all FP dims integers) up to relabeling, to cross-check: integral rank<=3 = Z1,Z2,Z3,K(Rep S3)."""
import sys, numpy as np, itertools
sys.path.insert(0, '..')
def load(fn, r, dual):
    lines = open(fn).read().split('\n'); hdr = lines[0].split()[2:]
    reps = [tuple(int(ch) for ch in h) for h in hdr]; orb = {}
    for i, (a, b, c) in enumerate(reps):
        st = [(a, b, c)]; orb[(a, b, c)] = i
        while st:
            x, y, z = st.pop()
            for w in [(dual[x], z, y), (z, dual[y], x)]:
                if w not in orb: orb[w] = i; st.append(w)
    out = []
    for ln in lines[1:]:
        if not ln.strip(): continue
        vals = [int(t) for t in ln.split()]
        N = np.zeros((r, r, r), dtype=np.int64)
        for a in range(r):
            for b in range(r):
                for c in range(r):
                    if a == 0: N[a, b, c] = (b == c)
                    elif b == 0: N[a, b, c] = (a == c)
                    elif c == 0: N[a, b, c] = (b == dual[a])
                    else: N[a, b, c] = vals[orb[(a, b, c)]]
        out.append(N)
    return out
def dims(N):
    r = N.shape[0]; S = N.sum(axis=0).astype(float); w, V = np.linalg.eig(S)
    v = np.abs(V[:, np.argmax(w.real)].real); return v / v[0]
for fn, r, dual in [('r2.txt', 2, [0, 1]), ('r3sd.txt', 3, [0, 1, 2]), ('r3p.txt', 3, [0, 2, 1])]:
    rings = load(fn, r, dual); integ = set()
    for N in rings:
        d = dims(N)
        if np.allclose(d, np.round(d), atol=1e-9):
            # exact confirm: L_a d = d_a d with integer d
            di = np.round(d).astype(np.int64)
            assert all((N[a] @ di == di[a] * di).all() for a in range(r))
            integ.add(tuple(sorted(di.tolist())) + (int(N.max()),))
    print(fn, "rings:", len(rings), "integral (sorted dims, M):", sorted(integ))
