#!/usr/bin/env python
"""Independent checks of every selected weighted image and neighbour.

No search producer is imported. The universal claims about all II_32
actions remain explicitly false in the certificate.
"""
import hashlib
import itertools
import json
import os
from collections import Counter
from pathlib import Path

import numpy as np
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round4"


def binary_rank(rows):
    pivots = {}
    for x in rows:
        while x:
            p = (x & -x).bit_length() - 1
            if p in pivots:
                x ^= pivots[p]
            else:
                pivots[p] = x
                break
    return len(pivots)


def kernel(rows, n):
    work = rows[:]
    pivots = []
    k = 0
    for j in range(n):
        index = next((i for i in range(k, len(work)) if work[i] >> j & 1), None)
        if index is None:
            continue
        work[index], work[k] = work[k], work[index]
        for i in range(len(work)):
            if i != k and work[i] >> j & 1:
                work[i] ^= work[k]
        pivots.append(j)
        k += 1
    result = []
    for j in range(n):
        if j not in pivots:
            result.append((1 << j) | sum(((work[i] >> j) & 1) << p for i, p in enumerate(pivots)))
    return result


def span(rows):
    out = {0}
    for x in rows:
        out |= {x ^ y for y in list(out)}
    return out


def combine(rows, x):
    result = 0
    for i, row in enumerate(rows):
        if x >> i & 1:
            result ^= row
    return result


def integer(M):
    assert all(x.q == 1 for x in M)
    return np.array(M.tolist(), dtype=np.int64)


def binary(M):
    return [sum((int(x) % 2) << j for j, x in enumerate(row)) for row in M.tolist()]


def quadratic(gram):
    n = gram.shape[0]
    linear = sum((int(gram[i, i]) // 2 % 2) << i for i in range(n))
    lower = [sum((int(gram[i, j]) % 2) << j for j in range(i)) for i in range(n)]
    def q(x):
        return ((x & linear).bit_count() + sum((row & x).bit_count()
                for i, row in enumerate(lower) if x >> i & 1)) % 2
    return q


def witt(rows, polar, q):
    def pairing(x, y):
        return (combine(polar, x) & y).bit_count() % 2
    pending = rows[:]
    radical = []
    arf = half_rank = 0
    while pending:
        i, j = next(((i, j) for i in range(len(pending)) for j in range(i + 1, len(pending))
                     if pairing(pending[i], pending[j])), (None, None))
        if i is None:
            radical = pending
            break
        a, b = pending[i], pending[j]
        remaining = [v for index, v in enumerate(pending) if index not in (i, j)]
        arf ^= q(a) * q(b)
        half_rank += 1
        pending = [v ^ (b if pairing(v, a) else 0) ^ (a if pairing(v, b) else 0) for v in remaining]
    return len(radical) + half_rank - (1 if any(q(x) for x in radical) else arf)


def check_screen(G, signs, get_sign, code_basis, record):
    F = record["F_basis"]
    n = len(F)
    V = np.array([[(f >> i) & 1 for f in F] for i in range(32)], dtype=np.int64)
    constraints = [row for S in signs for row in binary(S - np.eye(32, dtype=np.int64))]
    assert binary_rank(F) == n == 32 - binary_rank(constraints)
    assert all(not (x & f).bit_count() % 2 for x in constraints for f in F)
    gf = V.T @ G @ V
    assert np.all(np.diag(gf) % 2 == 0)
    polar, q = binary(gf), quadratic(gf)
    kw = witt([1 << j for j in range(n)], polar, q)
    assert kw == record["toral_witt_index"]
    word = combine(code_basis, record["mixed_word"])
    S = get_sign(word)
    P2 = (np.eye(32, dtype=np.int64) + S) @ V
    assert np.all(P2 % 2 == 0)
    P = P2 // 2
    m = binary(P.T @ G @ P)
    mrank = binary_rank(m)
    assert mrank == record["mixed_polar_rank"]
    bound = min(15, kw, n - mrank // 2)
    assert bound == record["k_upper_bound"]
    assert record["r_upper_bound"] == len(code_basis) + bound
    assert record["rank21_excluded"] == (len(code_basis) + bound <= 20)
    return V, polar, q


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    data = json.loads((OUT / "weighted_search.json").read_text())
    final = json.loads((OUT / "weighted_exclusions.json").read_text())
    radical = json.loads((OUT / "weighted_radical_screen.json").read_text())
    assert data["complete"] and not final["all_fifteen_count_points_excluded"]
    counts = Counter()
    stored_neighbours = {}
    for seed in data["seeds"]:
        E = sp.Matrix(seed["euclidean_basis"])
        scale = sp.Rational(seed["inner_product_scale"])
        assert scale > 0
        G = E * E.T * scale
        Gn = integer(G)
        assert G.det() == 1 and all(G[i, i] % 2 == 0 for i in range(32))
        Ei = E.inv()
        cache = {0: np.eye(32, dtype=np.int64)}
        def sign(w):
            if w not in cache:
                S = (E * sp.diag(*[1 - 2 * (w >> j & 1) for j in range(32)]) * Ei).T
                cache[w] = integer(S)
                assert np.array_equal(cache[w].T @ Gn @ cache[w], Gn)
            return cache[w]
        for trial in seed["trials"]:
            B = trial["code_basis_masks"]
            assert len(B) == trial["b"] and binary_rank(B) == trial["b"]
            assert all(x.bit_count() % 8 == 0 for x in span(B))
            signs = [sign(w) for w in B]
            check_screen(Gn, signs, sign, B, trial["toral_screen"])
            counts["seed_image_trials"] += 1
            if trial["toral_screen"]["rank21_excluded"]:
                counts["initial_screen"] += 1
            else:
                assert seed["seed"] in ("E8^4", "D32+")
                # Recognize the actual Euclidean lattice via the standard
                # D_n roots and half-spin glue, not merely its stored name.
                groups = [list(range(8 * j, 8 * j + 8)) for j in range(4)] if seed["seed"] == "E8^4" else [list(range(32))]
                for group in groups:
                    for j in range(len(group) - 1):
                        v = sp.zeros(1, 32)
                        v[group[j]], v[group[j + 1]] = 1, -1
                        assert all(x.q == 1 for x in v * Ei)
                    v = sp.zeros(1, 32)
                    v[group[-2]], v[group[-1]] = 1, 1
                    assert all(x.q == 1 for x in v * Ei)
                    h = sp.Matrix(1, 32, [sp.Rational(1, 2) if j in group else 0 for j in range(32)])
                    assert all(x.q == 1 for x in h * Ei)
                counts["known_seed_theorem"] += 1
            for neighbour in trial["neighbours"]:
                P = sp.Matrix(neighbour["basis"])
                assert abs(P.det()) == 1 and all(x.q == 1 for x in 2 * P)
                assert binary_rank(binary(integer(2 * P))) == 1
                H = P.T * G * P
                Hn = integer(H)
                assert all(H[i, i] % 2 == 0 for i in range(32))
                Pi = P.inv()
                ncache = {0: np.eye(32, dtype=np.int64)}
                def nsign(w):
                    if w not in ncache:
                        ncache[w] = integer(Pi * sp.Matrix(sign(w).tolist()) * P)
                    return ncache[w]
                ns = [nsign(w) for w in B]
                V, polar, q = check_screen(Hn, ns, nsign, B, neighbour["toral_screen"])
                counts["neighbour_image_trials"] += 1
                if neighbour["toral_screen"]["rank21_excluded"]:
                    counts["initial_screen"] += 1
                else:
                    stored_neighbours[neighbour["singular_residue"]] = (E, P, Hn, B, ns, V, polar, q)
        print(json.dumps({"verified_seed": seed["seed"], "images_so_far": counts["seed_image_trials"] + counts["neighbour_image_trials"]}), flush=True)
    assert counts["seed_image_trials"] == 555 and counts["neighbour_image_trials"] == 300
    # The one successful combined-radical exclusion, independently rebuilt.
    successful = [r for r in radical["models"] if r["all_excluded"]]
    assert len(successful) == 1
    for rec in successful:
        E, P, H, B, signs, V, polar, q = stored_neighbours[rec["singular_residue"]]
        n = len(polar)
        R = kernel(polar, n)
        assert len(R) == rec["required_intersection_dimension"] == 9
        assert all(q(x) == 0 for x in R)
        forms = [polar]
        for S in signs:
            W = (np.eye(32, dtype=np.int64) + S) @ V
            assert np.all(W % 2 == 0)
            W //= 2
            forms.append(binary(W.T @ H @ W))
        checks = [combine(form, r) for form in forms for r in R]
        common = kernel(checks, n)
        assert witt(common, polar, q) == 13 < rec["target_k"] == 14
        counts["combined_radical"] += 1
    # The other two neighbours split integrally into D16+ factors and
    # have a partial coordinate sign on each; the paper lemma applies.
    for model in final["split_models"]:
        E, P, H, B, signs, V, polar, q = stored_neighbours[model["singular_residue"]]
        N = E.T * P
        Ni = N.inv()
        groups = model["coordinate_factors"]
        assert sorted(groups[0] + groups[1]) == list(range(32))
        for group, saved, partial, roots in zip(groups, model["integral_projectors"], model["partial_sign_words"],
                                                model["D16_simple_roots_in_neighbour_basis"]):
            assert len(group) == 16
            Q = sp.diag(*[int(j in group) for j in range(32)])
            A = Ni * Q * N
            assert A == sp.Matrix(saved) and all(x.q == 1 for x in A)
            assert A * A == A and A.rank() == 16
            assert partial in span(B) and 0 < sum(partial >> j & 1 for j in group) < 16
            I = sp.eye(32)
            expected = [I[:, group[j]] - I[:, group[j + 1]] for j in range(15)] + [I[:, group[-2]] + I[:, group[-1]]]
            assert [list(Ni * r) for r in expected] == roots
        counts["split_semispin"] += 1
    assert counts == Counter(seed_image_trials=555, neighbour_image_trials=300, initial_screen=802,
                             known_seed_theorem=50, combined_radical=1, split_semispin=2)
    for row in final["ledger"]:
        expected = 75 if row["b"] == 10 else 195
        assert row["r"] == row["b"] + row["k"] and row["delta"] == 16 - row["k"]
        assert row["excluded_after_all_stages"] == expected and row["surviving_after_all_stages"] == 0
    result = {"status": "PASS", "conda_environment": os.environ["CONDA_DEFAULT_ENV"],
              "counts": dict(counts), "all_selected_trials_excluded": True,
              "all_fifteen_count_points_excluded": False, "KILL": False,
              "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in
                         [OUT / "weighted_search.json", OUT / "weighted_exclusions.json",
                          OUT / "weighted_radical_screen.json", Path(__file__)]}}
    (OUT / "weighted_verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
