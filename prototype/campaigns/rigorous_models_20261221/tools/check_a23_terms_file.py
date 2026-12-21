"""Main-workflow check that A/results/r3_a23_terms.json realizes FLAGSHIP_A23 eq. (4).

Reads only the coefficient file (entry convention of FLAGSHIP_A23.md section 8):
  hop:  adds -|v><u| (x) D/sqrt2 + h.c., D a one-site matrix (polynomial in t)
  test: level projector times failure matrix on one data site
  transfer / reservation: V = 1.
Composes the physical V = sum_hops D / sqrt2 along the tree path root..62, pulls back the three
label-62 successes, applies the label-4 anchor tests as K0, and compares K0 R Qv with
P_net (x) |0><0| from eq. (3) (reused from check_a23_identity4.py) for all 64 exterior words.
"""
import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import check_a23_identity4 as ref  # noqa: E402

t = ref.t
SITE = {f"b{j}": j for j in range(6)}


def poly(coeffs):
    return sum(float(Fraction(c)) * t ** k for k, c in enumerate(coeffs))


def mat(spec):
    m = np.zeros((4, 4), dtype=complex)
    for key, (re, im) in spec.items():
        r, c = map(int, key.split(","))
        m[r, c] = poly(re) + 1j * poly(im)
    return m


def load(path):
    j = json.loads(Path(path).read_text())
    hops, tests, parent = {}, {}, {}
    for e in j["entries"]:
        k = e["kind"]
        if k == "hop":
            u, v = e["uv"]
            data = [s for s in e["support"] if not s.startswith("c")]
            assert len(data) == 1
            hops.setdefault((u, v), []).append((data[0], mat(e["D"])))
            parent[v] = u
        elif k == "test":
            data = [s for s in e["support"] if not s.startswith("c")]
            tests.setdefault(e["level"], []).append((data[0], mat(e["failure"])))
        elif k in ("transfer", "reservation"):
            (s0, s1), (d0, d1) = e["joint"]
            u = s0 if s0 >= 0 else s1
            v = d1 if d1 >= 0 else d0
            if k == "reservation":
                u, v = e["joint"][0][0], e["joint"][1][0]
            parent.setdefault(v, u)
    return hops, tests, parent


def path_to(parent, target):
    p = [target]
    while p[-1] in parent:
        p.append(parent[p[-1]])
    return p[::-1]


def run_phys(T, edges, hops, a, adjoint=False):
    seq = reversed(edges) if adjoint else edges
    for e in seq:
        if e not in hops:
            continue  # V = 1 transfer
        out = np.zeros_like(T)
        for site, Dm in hops[e]:
            Dm = Dm.conj().T if adjoint else Dm
            if site in SITE:
                out += ref.apply1(T, Dm, SITE[site])
            else:  # exterior a_j: must be diagonal; logical bit a_j, spare 0
                assert np.abs(Dm - np.diag(np.diag(Dm))).max() < 1e-14
                out += Dm[a[int(site[1])], a[int(site[1])]] * T
        T = out / np.sqrt(2)
    return T


def main(path):
    hops, tests, parent = load(path)
    route = path_to(parent, 62)
    edges = list(zip(route[:-1], route[1:]))
    ndata = sum(e in hops for e in edges)
    print("route", route[0], "->", route[-1], "positions", len(route), "data steps", ndata)
    anchor = tests[4]
    assert sorted(s for s, _ in anchor) == [f"b{j}" for j in range(6)]
    term = tests[62]
    print("terminal tests on", [s for s, _ in term])
    worst_id4, worst_unit = 0.0, 0.0
    for ai in range(64):
        a = [(ai >> j) & 1 for j in range(6)]
        X = ref.X_matrix(a)
        goodw = [bi for bi in range(64) if ref.good(a, [(bi >> j) & 1 for j in range(6)])]
        Pg = np.diag([1.0 if bi in goodw else 0.0 for bi in range(64)])
        Pn = (Pg + ref.d * Pg @ X @ Pg) / ref.D
        cols, meta = [], []
        for bi in goodw:
            for si in range(64):
                cols.append([ref.lev((bi >> j) & 1, (si >> j) & 1) for j in range(6)])
                meta.append((bi, si))
        for start in range(0, len(cols), 512):
            T0 = ref.basis_tensor(cols[start:start + 512])
            T = run_phys(T0, edges, hops, a)
            n0 = np.linalg.norm(T0.reshape(-1, T0.shape[-1]), axis=0)
            n1 = np.linalg.norm(T.reshape(-1, T.shape[-1]), axis=0)
            worst_unit = max(worst_unit, np.abs(n1 - n0).max())
            for site, fail in term:
                T = ref.apply1(T, np.eye(4) - fail, SITE[site])
            T = run_phys(T, edges, hops, a, adjoint=True)
            for site, fail in anchor:
                T = ref.apply1(T, np.eye(4) - fail, SITE[site])
            got = T[(slice(0, 2),) * 6].reshape(64, -1, order="F")
            rest = T.copy()
            rest[(slice(0, 2),) * 6] = 0
            worst_id4 = max(worst_id4, np.abs(rest).max())
            exp = np.zeros_like(got)
            for n, (bi, si) in enumerate(meta[start:start + 512]):
                if si == 0:
                    exp[:, n] = Pn[:, bi]
            worst_id4 = max(worst_id4, np.abs(got - exp).max())
    print(f"path unitarity residual {worst_unit:.2e}; K0 R Qv vs P_net residual {worst_id4:.2e}")
    ok = worst_id4 < 1e-12 and worst_unit < 1e-12
    print("PASS" if ok else "FAIL")
    return ok


if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1]) else 1)
