#!/usr/bin/env python
"""Exact, bounded realization screen for the fifteen weighted count points.

This is deliberately NOT an exhaustive classification of II_32 or its
elementary subgroups.  Each rejection uses phase-independent toral bounds.
"""
import itertools
import json
import os
import random
from pathlib import Path

import numpy as np
import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form

from round4_explore import linear_solve, rank, span

ROOT = Path(__file__).resolve().parents[1]


def d_basis(n):
    E = sp.zeros(n)
    for j in range(n - 1):
        E[j, j], E[j, j + 1] = 1, -1
    E[n - 1, n - 2] = E[n - 1, n - 1] = 1
    return E


def d_plus(n):
    return hermite_normal_form(sp.Matrix.vstack(2 * d_basis(n), sp.ones(1, n)).T).T / 2


def seeds():
    BW = sp.Matrix([[2 ** ((6 - i.bit_count()) // 2) if j & i == j else 0
                     for j in range(32)] for i in range(32)])
    yield "BW32", BW, sp.Rational(1, 8), None
    yield "E8^4", sp.diag(*[d_plus(8)] * 4), sp.Integer(1), None
    yield "D32+", d_plus(32), sp.Integer(1), None
    rng = random.Random(90500432)
    for index in range(12):
        graph = sp.zeros(8)
        for j in range(1, 8):
            graph[0, j] = graph[j, 0] = 1
        for _ in range(2 * index):
            triangle = rng.sample(range(8), 3)
            for i, j in itertools.combinations(triangle, 2):
                graph[i, j] = graph[j, i] = 1 - graph[i, j]
        D4 = d_basis(4)
        J = sp.diag(*[D4] * 8)
        dual = (D4 * D4.T).inv() * D4
        glue = sp.zeros(8, 32)
        for i in range(8):
            for j in range(8):
                glue[i, 4 * j:4 * j + 4] = graph[i, j] * dual[0, :] + int(i == j) * dual[3, :]
        generators = sp.Matrix.vstack(2 * J, 2 * glue)
        assert all(x.q == 1 for x in generators)
        generators = sp.Matrix([[int(x) for x in row] for row in generators.tolist()])
        E = hermite_normal_form(generators.T).T / 2
        yield f"D4^8_graph_{index:02d}", E, sp.Integer(1), [[int(x) for x in row] for row in graph.tolist()]


CODE = [sum(1 << j for j in range(32) if (j >> 4) == half and (var is None or j >> var & 1))
        for half in range(2) for var in (None, 0, 1, 2, 3)]
assert len(span(CODE)) == 1024 and all(w.bit_count() % 8 == 0 for w in span(CODE))


def sign_word(row):
    w = 0
    for j, c in enumerate(CODE):
        if row >> j & 1:
            w ^= c
    return w


def image_basis(b, rng, count):
    rows = []
    for j in range(b):
        rows.append(1 << ([0, 1, 2, 5, 6, 7, 3, 8, 4, 9][j]))
    yield rows
    for _ in range(count):
        rows = []
        while len(rows) < b:
            r = rng.randrange(1, 1024)
            if rank(rows + [r]) > len(rows):
                rows.append(r)
        yield rows


def np_integer(M):
    assert all(x.q == 1 for x in M)
    return np.array(M.tolist(), dtype=np.int64)


def binary_rows(M):
    return [sum((int(M[i, j]) % 2) << j for j in range(M.shape[1])) for i in range(M.shape[0])]


def fixed_basis(signs):
    eq = [(r, 0) for S in signs for r in binary_rows(S - np.eye(32, dtype=np.int64))]
    return linear_solve(eq, 32)[1]


def qeval(G, x):
    indices = [i for i in range(32) if x >> i & 1]
    return (sum(int(G[i, i]) // 2 for i in indices)
            + sum(int(G[i, j]) for i, j in itertools.combinations(indices, 2))) % 2


def bound(G, signs, b):
    F = fixed_basis(signs)
    V = np.array([[(x >> j) & 1 for x in F] for j in range(32)], dtype=np.int64)
    polar = binary_rows(V.T @ G @ V)
    # Exact maximal singular dimension via symplectic elimination.
    fs = [1 << j for j in range(len(F))]
    def pairing(x, y):
        return sum((polar[i] & y).bit_count() for i in range(len(F)) if x >> i & 1) % 2
    def q(x):
        original = 0
        for i, f in enumerate(F):
            if x >> i & 1:
                original ^= f
        return qeval(G, original)
    arf = pairs = 0
    radical = []
    while fs:
        a = fs.pop(0)
        partner = next((j for j, f in enumerate(fs) if pairing(a, f)), None)
        if partner is None:
            radical.append(a)
            continue
        v = fs.pop(partner)
        arf ^= q(a) & q(v)
        pairs += 1
        fs = [f ^ (a if pairing(v, f) else 0) ^ (v if pairing(a, f) else 0) for f in fs]
    odd_radical = any(q(x) for x in radical)
    witt = len(radical) + pairs - (1 if odd_radical else arf)
    k_bound = min(15, witt)
    # Mixed polar forms are affine-linear in the image word.
    forms = []
    for S in signs:
        numerator = (np.eye(32, dtype=np.int64) + S) @ V
        assert np.all(numerator % 2 == 0)
        P = numerator // 2
        forms.append(binary_rows(P.T @ G @ P))
    best_word, best_rank = 0, rank(polar)
    mixed = polar[:]
    previous = 0
    for j in range(1, 1 << b):
        word = j ^ (j >> 1)
        changed = (word ^ previous).bit_length() - 1
        mixed = [x ^ y ^ z for x, y, z in zip(mixed, forms[changed], polar)]
        previous = word
        mrank = rank(mixed)
        if mrank > best_rank:
            best_word, best_rank = word, mrank
        k_bound = min(k_bound, len(F) - mrank // 2)
        if k_bound <= 20 - b:
            break
    return {"F_basis": F, "F_dimension": len(F), "toral_witt_index": witt,
            "q_radical_odd": odd_radical, "mixed_word": best_word,
            "mixed_polar_rank": best_rank, "k_upper_bound": k_bound,
            "r_upper_bound": b + k_bound, "rank21_excluded": b + k_bound <= 20}


def neighbour(G, signs, u):
    # Column-coordinate model; u is a singular common-fixed residue.
    v = sp.Matrix([(u >> i) & 1 for i in range(32)])
    pairing = G * v
    pivot = next(i for i in range(32) if pairing[i] % 2)
    if (v.T * G * v)[0] % 8:
        v[pivot] += 2
    assert (v.T * G * v)[0] % 8 == 0
    D = sp.eye(32)
    D[pivot, pivot] = 2
    for j in range(32):
        if j != pivot:
            D[pivot, j] = -int(pairing[j] % 2)
    P = hermite_normal_form(sp.Matrix.hstack(2 * D, v)) / 2
    H = P.T * G * P
    assert H.det() == 1 and all(H[i, i] % 2 == 0 for i in range(32))
    Hn = np_integer(H)
    Pi = P.inv()
    return P, Hn, [np_integer(Pi * sp.Matrix(S.tolist()) * P) for S in signs]


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    rng = random.Random(90500433)
    records = []
    for name, E, scale, graph in seeds():
        G = E * E.T * scale
        assert G.det() == 1 and all(G[i, i] % 2 == 0 for i in range(32))
        Gn = np_integer(G)
        Ei = E.inv()
        trials = []
        for b in range(6, 11):
            for trial, rows in enumerate(image_basis(b, rng, 8 if b < 10 else 0)):
                codewords = [sign_word(x) for x in rows]
                signs = [np_integer((E * sp.diag(*[-1 if w >> j & 1 else 1 for j in range(32)]) * Ei).T)
                         for w in codewords]
                result = bound(Gn, signs, b)
                row = {"b": b, "code_basis_masks": codewords, "toral_screen": result, "neighbours": []}
                if trial == 0:
                    F = result["F_basis"]
                    candidates = []
                    attempts = 0
                    while len(candidates) < 4 and attempts < 500:
                        attempts += 1
                        coefficients = rng.randrange(1, 1 << len(F))
                        u = 0
                        for i, f in enumerate(F):
                            if coefficients >> i & 1:
                                u ^= f
                        if u and u not in candidates and qeval(Gn, u) == 0:
                            candidates.append(u)
                    for u in candidates:
                        P, H, ns = neighbour(G, signs, u)
                        row["neighbours"].append({"singular_residue": u,
                                                  "basis": [[str(x) for x in line] for line in P.tolist()],
                                                  "toral_screen": bound(H, ns, b)})
                trials.append(row)
        records.append({"seed": name, "euclidean_basis": [[str(x) for x in row] for row in E.tolist()],
                        "inner_product_scale": str(scale), "graph": graph, "trials": trials})
        screens = [t["toral_screen"] for t in trials] + [n["toral_screen"] for t in trials for n in t["neighbours"]]
        print(json.dumps({"seed": name, "images": len(trials), "neighbours": sum(len(t["neighbours"]) for t in trials),
                          "unresolved_by_screen": sum(not s["rank21_excluded"] for s in screens)}), flush=True)
        # Keep progress recoverable if interrupted.
        (ROOT / "results/round4/weighted_search.json").write_text(json.dumps({"complete": False, "seeds": records}, indent=2) + "\n")
    ledger = json.loads((ROOT / "results/round3/weighted_rank_ledger.json").read_text())["rows"]
    for row in ledger:
        b, k = row["b"], row["k"]
        trials = [t for seed in records for t in seed["trials"] if t["b"] == b]
        screens = [t["toral_screen"] for t in trials] + [n["toral_screen"] for t in trials for n in t["neighbours"]]
        row["image_trials"] = len(screens)
        row["excluded_by_toral_screen"] = sum(s["k_upper_bound"] < k for s in screens)
        row["surviving_screen_trials"] = sum(s["k_upper_bound"] >= k for s in screens)
        row["universal_status"] = "OPEN; this bounded search does not classify all lattices or actions"
    result = {"complete": True, "scope": "15 seeds, selected triply-even sign images and invariant two-neighbours only",
              "random_seed": 90500433, "seeds": records, "ledger": ledger,
              "KILL": False, "all_fifteen_count_points_excluded": False}
    (ROOT / "results/round4/weighted_search.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
