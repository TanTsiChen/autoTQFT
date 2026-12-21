"""Main-workflow check of FLAGSHIP_A23.md section 6 (A43), written from the text.

A43 circuit: A23 flux circuit with step 7 of the fourth list deleted, last involution B',
terminal tests: logical b3 = 0, logical b4 = 0, h in v0 v0^T / D.
Checks:
 (i)  R43 preserves cleanliness: (1-K0) R43 K0 = 0, and K0 R43 K0 == K0 R23 K0 (claimed "same R_i");
 (ii) the row-span table: with illegal odd vertices supplied as forbidden rows, the illegal even-vertex
      patterns (a_j, b_j, b_{j-1}) that can survive in ran(K0 R K0), union over exterior words;
      then pass 2 with the excluded vertex-0 patterns transported to positions 2 and 4 by tuple rotation
      (both rotation directions tried, since the geometry fixes only one).
Floating point binary64 with SVD rank tolerance 1e-9; a spot check, not the exact elimination.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import check_a23_identity4 as ref  # noqa: E402

t = ref.t
BP = np.array([[0, 0, 1, 0], [0, -t, 0, t * t], [1, 0, 0, 0], [0, t * t, 0, t]])
Q4L = np.diag([1.0, 0, 1, 0])  # logical b4 = 0


def steps43(a):
    s = ref.build_steps(a)
    assert s[30][2] == 4 and s[30][1] is ref.FLIP_SPARE  # list 3, step 7: flip spare of z = b4
    s = s[:30] + s[31:]
    ctrl, _, k = s[-1]
    s[-1] = (ctrl, BP, k)
    assert len(s) == 35
    return s


def R43(T, steps):
    T = ref.run(T, steps)
    T = ref.apply1(T, ref.Q3, 3)
    T = ref.apply1(T, Q4L, 4)
    T = ref.apply1(T, ref.Qh, ref.H)
    return ref.run(T, steps, adjoint=True)


def bits(i):
    return [(i >> j) & 1 for j in range(6)]


def pattern(a, b, j):
    return (a[j], b[j], b[j - 1])


ILLEGAL = [(0, 0, 1), (0, 1, 0), (1, 0, 0)]


def rotl(p):
    return (p[1], p[2], p[0])


def rotr(p):
    return (p[2], p[0], p[1])


def survivors(V, a, forbid):
    """forbid: dict vertex -> set of patterns supplied as zero rows. Return {vertex: surviving illegal patterns}."""
    Bidx = [bi for bi in range(64) if any(pattern(a, bits(bi), j) in forbid.get(j, ()) for j in range(6))]
    if Bidx:
        Brows = V[Bidx, :]
        u, s, vh = np.linalg.svd(Brows)
        rk = int((s > 1e-9).sum())
        span = vh[:rk, :]
    else:
        span = np.zeros((0, V.shape[1]))
    out = {0: set(), 2: set(), 4: set()}
    for bi in range(64):
        row = V[bi, :]
        resid = row - (row @ span.conj().T) @ span
        if np.linalg.norm(resid) > 1e-9:
            for j in (0, 2, 4):
                p = pattern(a, bits(bi), j)
                if p in ILLEGAL:
                    out[j].add(p)
    return out


def main():
    worst_clean, worst_same = 0.0, 0.0
    ranks = set()
    Vs = {}
    for ai in range(64):
        a = bits(ai)
        cols = [bits(bi) for bi in range(64)]
        T43 = R43(ref.basis_tensor(cols), steps43(a))
        T23 = ref.R_apply(ref.basis_tensor(cols), ref.build_steps(a))
        dirty = T43.copy()
        dirty[(slice(0, 2),) * 6] = 0
        worst_clean = max(worst_clean, np.abs(dirty).max())
        M43 = T43[(slice(0, 2),) * 6].reshape(64, 64, order="F")
        M23 = T23[(slice(0, 2),) * 6].reshape(64, 64, order="F")
        worst_same = max(worst_same, np.abs(M43 - M23).max())
        w, U = np.linalg.eigh(M43)
        V = U[:, w > 0.5]
        ranks.add(V.shape[1])
        Vs[ai] = V
    print(f"(1-K0) R43 K0 max {worst_clean:.2e};  |K0R43K0 - K0R23K0| max {worst_same:.2e}; ranks {sorted(ranks)}")
    show = lambda d: {j: sorted("".join(map(str, p)) for p in d[j]) for j in d}
    odd = {j: set(ILLEGAL) for j in (1, 3, 5)}
    pass1 = {0: set(), 2: set(), 4: set()}
    for ai, V in Vs.items():
        s = survivors(V, bits(ai), odd)
        for j in s:
            pass1[j] |= s[j]
    print("pass 1 surviving illegal patterns:", show(pass1), " claimed {0:[001], 2:[001,010,100], 4:[001,010,100]}")
    excl0 = set(ILLEGAL) - pass1[0]
    for name, rot in (("left", rotl), ("right", rotr)):
        f = dict(odd)
        f[0] = set(excl0)
        f[2] = {rot(p) for p in excl0}
        f[4] = {rot(rot(p)) for p in excl0}
        pass2 = {0: set(), 2: set(), 4: set()}
        for ai, V in Vs.items():
            s = survivors(V, bits(ai), f)
            for j in s:
                pass2[j] |= s[j]
        print(f"pass 2 ({name} rotation) supplied even {show({j: f[j] for j in (0, 2, 4)})} -> surviving", show(pass2),
              " claimed {0:[001], 2:[], 4:[100]}")


if __name__ == "__main__":
    main()
