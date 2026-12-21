"""Main-workflow check: the plaquette operators X of FLAGSHIP_A23.md eq. (3) commute on two
adjacent hexagons, and each satisfies X^2 = 1 + X, on the admissible two-face subspace.

Geometry (regular hexagons, identical CCW labels, translation invariant): the neighbour across
our edge b_0 has b'_3 = b_0 (reversed), b'_4 = a_0, b'_2 = a_1, a'_4 = b_5, a'_3 = b_1.
Fibonacci labels are self-dual; eq. (3) is used verbatim on each face.
"""
import itertools
import sys
from pathlib import Path

import numpy as np
from scipy import sparse

sys.path.insert(0, str(Path(__file__).parent))
import check_a23_identity4 as ref  # noqa: E402

Fm = ref.fmat(ref.t)
NAMES = ([f"b{j}" for j in range(6)] + [f"a{j}" for j in range(6)]
         + ["c0", "c1", "c5"] + ["x0", "x1", "x2", "x5"])  # c = neighbour boundary, x = neighbour exterior
IDX = {n: i for i, n in enumerate(NAMES)}
FACE1_B = [f"b{j}" for j in range(6)]
FACE1_A = [f"a{j}" for j in range(6)]
FACE2_B = ["c0", "c1", "a1", "b0", "a0", "c5"]
FACE2_A = ["x0", "x1", "x2", "b1", "b5", "x5"]


def adm(x, y, z):
    return x + y + z != 1


def vertices_ok(cfg):
    for B, A in ((FACE1_B, FACE1_A), (FACE2_B, FACE2_A)):
        b = [cfg[IDX[n]] for n in B]
        a = [cfg[IDX[n]] for n in A]
        if not all(adm(b[j - 1], a[j], b[j]) for j in range(6)):
            return False
    return True


def X_entry(b, bp, a, Fm):
    val = 1.0
    for j in range(6):
        bb, cc, zz, e, f = b[j - 1], a[j], bp[j], bp[j - 1], b[j]
        if not (adm(1, bb, e) and adm(e, cc, zz) and adm(bb, cc, f) and adm(1, f, zz)):
            return 0.0
        if bb == 1 and cc == 1 and zz == 1:
            val *= Fm[e, f]
    return val


def build(Fms):
    configs = [c for c in itertools.product((0, 1), repeat=len(NAMES)) if vertices_ok(c)]
    index = {c: i for i, c in enumerate(configs)}
    N = len(configs)
    if Fms[0] is Fm: print("admissible two-face configurations:", N)
    mats = []
    for k, (B, A) in enumerate(((FACE1_B, FACE1_A), (FACE2_B, FACE2_A))):
        rows, cols, vals = [], [], []
        for i, c in enumerate(configs):
            b = [c[IDX[n]] for n in B]
            a = [c[IDX[n]] for n in A]
            for bp in itertools.product((0, 1), repeat=6):
                v = X_entry(b, bp, a, Fms[k])
                if v == 0.0:
                    continue
                new = list(c)
                for n, val in zip(B, bp):
                    new[IDX[n]] = val
                new = tuple(new)
                assert new in index, "X left the admissible subspace"
                rows.append(index[new]); cols.append(i); vals.append(v)
        mats.append(sparse.csr_matrix((vals, (rows, cols)), shape=(N, N)))
    X1, X2 = mats
    I = sparse.identity(N, format="csr")
    def mx(M):
        return abs(M).max() if M.nnz else 0.0
    r = {
        "X1 herm": mx(X1 - X1.T), "X2 herm": mx(X2 - X2.T),
        "X1^2-1-X1": mx(X1 @ X1 - I - X1), "X2^2-1-X2": mx(X2 @ X2 - I - X2),
        "[X1,X2]": mx(X1 @ X2 - X2 @ X1),
    }
    return r


def main():
    r = build([Fm, Fm])
    print("A23 eq. (3):", {k: f"{v:.2e}" for k, v in r.items()})
    th = 0.7  # adverse: a real orthogonal reflection that is not the Fibonacci F
    Fbad = np.array([[np.cos(th), np.sin(th)], [np.sin(th), -np.cos(th)]])
    rb = build([Fbad, Fbad])
    print("adverse F(theta=0.7):", {k: f"{v:.2e}" for k, v in rb.items()})
    ok = all(v < 1e-12 for v in r.values()) and rb["[X1,X2]"] + rb["X1^2-1-X1"] > 1e-6
    print("PASS" if ok else "FAIL")


if __name__ == "__main__":
    main()
