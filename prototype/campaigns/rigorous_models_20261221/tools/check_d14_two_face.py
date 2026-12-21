"""Main-workflow check: oriented H3 plaquettes of D14 (D/MODEL.md eq. (1)) on two adjacent faces.

Geometry (MODEL §1): face centres on the triangular lattice, corner j of a face at angle 30+60j
degrees, b_j the side from corner j to j+1, a_j the exterior leg at corner j.  Physical arrows
point odd -> even vertices, so logical b_j = dual(physical) for even j and logical a_j =
dual(physical) for odd j.  Faces 0 and e1 share face-0 b_5 = face-e1 b_2; also face-0 a_0 =
e1 b_1, face-0 a_5 = e1 b_3, e1 a_2 = face-0 b_0, e1 a_3 = face-0 b_4 (19 distinct edges).

For sampled exterior words (8 true exterior legs) on the admissible space of all 10 vertices
(each checked from every incident face; agreement of the two views is itself reported):
  P_f = D^-2 sum_s d_s X_s^{(f)} Hermitian, idempotent, and [P_0, P_e1] = 0;
  also the stronger [X_s^{(0)}, X_t^{(e1)}] = 0 for all s, t.
Adverse control (--adverse): treat face-e1 labels without the even-j duals (the D13 failure).
Uses only B/results/r2/h3.json and the conventions stated in MODEL.md.
"""
import argparse
import itertools
import sys
import time
from pathlib import Path

import numpy as np
import scipy.sparse as sp

sys.path.insert(0, str(Path(__file__).parent))
from check_d14_contacts import DIM, D2, F, N, dual  # noqa: E402  (h3.json loader only)

EDGES = ["b0", "b1", "b2", "b3", "b4", "b5", "g0", "g1", "g3", "g4", "g5",
         "x1", "x2", "x3", "x4", "y0", "y1", "y4", "y5"]
EI = {e: i for i, e in enumerate(EDGES)}
INNER = EDGES[:11]
OUTER = EDGES[11:]
FACES = {
    0: dict(b=["b0", "b1", "b2", "b3", "b4", "b5"], a=["g1", "x1", "x2", "x3", "x4", "g3"]),
    1: dict(b=["g0", "g1", "b5", "g3", "g4", "g5"], a=["y0", "y1", "b0", "b4", "y4", "y5"]),
}


def to_logical(face, role, j, lab, adverse):
    if adverse and face == 1:
        return lab
    if role == "b":
        return dual(lab) if j % 2 == 0 else lab
    return dual(lab) if j % 2 == 1 else lab


def vertex_constraints(adverse):
    cons = []
    for f, fd in FACES.items():
        for j in range(6):
            cons.append((f, j, EI[fd["b"][j - 1]], EI[fd["a"][j]], EI[fd["b"][j]]))
    return cons


def enumerate_configs(ext, adverse):
    """backtracking over the 11 inner edges; ext gives labels of OUTER."""
    cons = vertex_constraints(adverse)
    order = [EI[e] for e in INNER]
    lab = [-1] * 19
    for e, x in zip(OUTER, ext):
        lab[EI[e]] = x
    out = []

    def ok():
        for (f, j, i1, i2, i3) in cons:
            if lab[i1] < 0 or lab[i2] < 0 or lab[i3] < 0:
                continue
            x = to_logical(f, "b", (j - 1) % 6, lab[i1], adverse)
            y = to_logical(f, "a", j, lab[i2], adverse)
            z = to_logical(f, "b", j, lab[i3], adverse)
            if not N[x, y, z]:
                return False
        return True

    def rec(k):
        if k == len(order):
            out.append(tuple(lab))
            return
        for v in range(6):
            lab[order[k]] = v
            if ok():
                rec(k + 1)
        lab[order[k]] = -1

    rec(0)
    return out


def view_disagreement(configs, adverse):
    """the shared corners are seen from both faces; count configurations where views differ."""
    bad = 0
    pairs = [((0, 0), (1, 2)), ((0, 5), (1, 3))]
    for cfg in configs:
        for (f1, j1), (f2, j2) in pairs:
            vals = []
            for f, j in ((f1, j1), (f2, j2)):
                fd = FACES[f]
                x = to_logical(f, "b", (j - 1) % 6, cfg[EI[fd["b"][j - 1]]], adverse)
                y = to_logical(f, "a", j, cfg[EI[fd["a"][j]]], adverse)
                z = to_logical(f, "b", j, cfg[EI[fd["b"][j]]], adverse)
                vals.append(N[x, y, z])
            bad += vals[0] != vals[1]
    return bad


def face_X(configs, face, s, index, adverse):
    """sparse X_s for one face on the admissible basis (MODEL eq. (1))."""
    fd = FACES[face]
    bi = [EI[e] for e in fd["b"]]
    ai = [EI[e] for e in fd["a"]]
    C = np.array(configs)
    n = len(C)
    bl = np.stack([np.vectorize(lambda x, j=j: to_logical(face, "b", j, x, adverse))(C[:, bi[j]])
                   for j in range(6)], axis=1)
    al = np.stack([np.vectorize(lambda x, j=j: to_logical(face, "a", j, x, adverse))(C[:, ai[j]])
                   for j in range(6)], axis=1)
    rows, cols, vals = [], [], []
    for b5n in range(6):
        cur = [(np.arange(n), np.ones(n), np.full(n, b5n))]  # (cfg, amp, previous new label)
        news = []
        idxs, amps, prev = np.arange(n), np.ones(n), np.full(n, b5n)
        newlabs = []
        for j in range(6):
            ni, na, npv, nl = [], [], [], []
            for bn in range(6):
                if j == 5 and bn != b5n:
                    continue
                coef = F[s, bl[idxs, j - 1], al[idxs, j], bn, prev, bl[idxs, j]]
                m = coef != 0
                if m.any():
                    ni.append(idxs[m])
                    na.append(amps[m] * coef[m])
                    npv.append(np.full(m.sum(), bn))
                    nl.append([x[m] for x in newlabs] + [np.full(m.sum(), bn)])
            if not ni:
                idxs = None
                break
            idxs = np.concatenate(ni)
            amps = np.concatenate(na)
            prev = np.concatenate(npv)
            newlabs = [np.concatenate([g[k] for g in nl]) for k in range(j + 1)]
        if idxs is None:
            continue
        # physical new labels
        newphys = C[idxs].copy()
        for j in range(6):
            lj = newlabs[j]
            phys = np.vectorize(lambda x, j=j: to_logical(face, "b", j, x, adverse))(lj)  # dual is an involution
            newphys[:, bi[j]] = phys
        keys = [tuple(r) for r in newphys]
        for k, i, a in zip(keys, idxs, amps):
            if k not in index:
                raise RuntimeError(f"face {face} X_{s} leaves the admissible space")
            rows.append(index[k])
            cols.append(i)
            vals.append(a)
    return sp.csr_matrix((vals, (rows, cols)), shape=(n, n))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nrand", type=int, default=200)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--max-configs", type=int, default=40000)
    ap.add_argument("--adverse", action="store_true")
    args = ap.parse_args()
    rng = np.random.default_rng(args.seed)
    words = [tuple(int(x) for x in rng.integers(0, 6, 8)) for _ in range(args.nrand)]
    words += [tuple(int(x) for x in 3 + rng.integers(0, 3, 8)) for _ in range(args.nrand // 4)]
    t0 = time.time()
    worst = dict(herm=0.0, idem=0.0, comm=0.0, commX=0.0)
    tested, skipped, empty, views, nconf = 0, 0, 0, 0, 0
    for w in words:
        cfgs = enumerate_configs(w, args.adverse)
        if not cfgs:
            empty += 1
            continue
        if len(cfgs) > args.max_configs:
            skipped += 1
            continue
        views += view_disagreement(cfgs, args.adverse)
        index = {c: i for i, c in enumerate(cfgs)}
        try:
            X0 = [face_X(cfgs, 0, s, index, args.adverse) for s in range(6)]
            X1 = [face_X(cfgs, 1, s, index, args.adverse) for s in range(6)]
        except RuntimeError as exc:
            print(f"word {w}: {exc}", flush=True)
            worst["comm"] = max(worst["comm"], 1.0)
            tested += 1
            continue
        P0 = sum(DIM[s] * X0[s] for s in range(6)) / D2
        P1 = sum(DIM[s] * X1[s] for s in range(6)) / D2
        for P in (P0, P1):
            worst["herm"] = max(worst["herm"], abs(P - P.T).max())
            worst["idem"] = max(worst["idem"], abs(P @ P - P).max())
        worst["comm"] = max(worst["comm"], abs(P0 @ P1 - P1 @ P0).max())
        for s, t in itertools.product(range(6), repeat=2):
            worst["commX"] = max(worst["commX"], abs(X0[s] @ X1[t] - X1[t] @ X0[s]).max())
        tested += 1
        nconf += len(cfgs)
        if tested % 25 == 0:
            print(f"[{tested}] {worst} configs {nconf} skipped {skipped} empty {empty} "
                  f"view mismatches {views}; {time.time() - t0:.0f}s", flush=True)
    print(f"done{' ADVERSE' if args.adverse else ''}: tested {tested} words ({nconf} configurations), "
          f"skipped {skipped} above {args.max_configs}, empty {empty}; view mismatches {views}; {worst}; "
          f"{time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
