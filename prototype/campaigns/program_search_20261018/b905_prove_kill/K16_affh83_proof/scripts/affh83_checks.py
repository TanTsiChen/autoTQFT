#!/usr/bin/env python
"""Exact finite support for the PAPER proof in ../AffH83_result.md.

This is not an enumeration of lifted E8 actions.  The universal reduction
and the code dimension argument are proved in the paper.  All decisions
here use integers.  Run in conda environment instrMCPdev, without python -O.
"""

from collections import Counter, deque
from itertools import combinations, product
import json
from pathlib import Path
import resource
import sys

import numpy as np
import sympy as sp


OUT = Path(__file__).resolve().parent


def span(rows):
    words = {0}
    for v in rows:
        words |= {x ^ v for x in tuple(words)}
    return sorted(words)


def basis(words):
    rows, seen = [], {0}
    for v in words:
        if v not in seen:
            rows.append(v)
            seen |= {x ^ v for x in tuple(seen)}
    return rows


def radical(words):
    # The paper proves the equivalence with the affine derivative of wt/4.
    return [d for d in words if all((c & d).bit_count() % 4 == 0 for c in words)]


def clifford_sign(x, y):
    # gamma_i^2 = -1, and gamma_i gamma_j = -gamma_j gamma_i.
    exponent = (x & y).bit_count()
    while x:
        low = x & -x
        exponent += (y & (low - 1)).bit_count()
        x ^= low
    return -1 if exponent % 2 else 1


def code_checks(cert, counts):
    cert["weight_rows"] = [
        [w, ((16 - 2 * w) ** 2 - 16) // 2,
         (-1) ** (w * (w + 1) // 2), (w // 4) % 2]
        for w in range(17)
    ]
    for x in range(1 << 16):
        w = x.bit_count()
        assert clifford_sign(x, x) == (-1) ** (w * (w + 1) // 2)
    counts["clifford_square_masks"] = 1 << 16
    cert["four_coordinate_patterns"] = [x for x in range(16) if x.bit_count() % 4 == 0]
    assert cert["four_coordinate_patterns"] == [0, 15]
    for x in cert["four_coordinate_patterns"]:
        assert (x & 3).bit_count() % 2 == 0

    # Every doubly-even self-dual length-8 code contains the all-one word.
    # Breadth-first enumeration of all its doubly-even extensions.
    allowed = [x for x in range(256) if x.bit_count() % 4 == 0]
    levels = [{(0, 255)}]
    for _ in range(3):
        nxt = set()
        for words in levels[-1]:
            for v in allowed:
                if v not in words and all((v ^ x).bit_count() % 4 == 0 for x in words):
                    nxt.add(tuple(sorted(words + tuple(v ^ x for x in words))))
        levels.append(nxt)
    counts["length8_extension_level_sizes"] = [len(s) for s in levels]
    assert counts["length8_extension_level_sizes"] == [1, 35, 105, 30]
    cert["length8_code_bases"] = [basis(c) for c in sorted(levels[-1])]
    for words in levels[-1]:
        assert radical(words) == [0, 255]
        dual = [v for v in range(256) if all((v & c).bit_count() % 2 == 0 for c in words)]
        assert dual == list(words)
    counts["length8_codes"] = 30
    counts["length8_affine_derivative_pairs"] = 30 * 16 * 16

    h8 = [255, 15, 51, 85]
    examples = {
        "H8_direct_sum_H8": h8 + [v << 8 for v in h8],
        "paired_D16_plus": [(3 << (2 * j)) ^ 3 for j in range(1, 8)] + [0x5555],
    }
    cert["length16_examples"] = []
    for name, rows in examples.items():
        words = span(rows)
        assert len(words) == 256 and 65535 in words
        assert all(w.bit_count() % 4 == 0 for w in words)
        assert all((u & v).bit_count() % 2 == 0 for u in rows for v in rows)
        rad = radical(words)
        for c in words:
            for d in words:
                assert ((c ^ d).bit_count() // 4 - c.bit_count() // 4 - d.bit_count() // 4) % 2 == ((c & d).bit_count() // 2) % 2
                assert clifford_sign(c, d) == clifford_sign(d, c)
        assert len(rad) == (4 if name == "H8_direct_sum_H8" else 2)
        cert["length16_examples"].append({
            "name": name, "basis": rows, "radical": rad,
            "weight_distribution": dict(sorted(Counter(w.bit_count() for w in words).items())),
        })
    counts["length16_example_pairs"] = 2 * 256 * 256


def root_checks(cert, counts):
    # Columns are twice the Bourbaki simple roots, in Euclidean coordinates.
    b2 = np.array([
        [1, 2, -2, 0, 0, 0, 0, 0],
        [-1, 2, 2, -2, 0, 0, 0, 0],
        [-1, 0, 0, 2, -2, 0, 0, 0],
        [-1, 0, 0, 0, 2, -2, 0, 0],
        [-1, 0, 0, 0, 0, 2, -2, 0],
        [-1, 0, 0, 0, 0, 0, 2, -2],
        [-1, 0, 0, 0, 0, 0, 0, 2],
        [1, 0, 0, 0, 0, 0, 0, 0],
    ], dtype=np.int64)
    g4 = b2.T @ b2
    assert np.all(g4 % 4 == 0)
    g = g4 // 4
    assert sp.Matrix(g).det() == 1
    invg = np.array(sp.Matrix(g).inv()).astype(np.int64)
    assert np.array_equal(g @ invg, np.eye(8, dtype=np.int64))
    invb2 = sp.Matrix(b2).inv()
    doubled = []
    for i, j in combinations(range(8), 2):
        for si, sj in product([-2, 2], repeat=2):
            y = [0] * 8
            y[i], y[j] = si, sj
            doubled.append(tuple(y))
    doubled += [t for t in product([-1, 1], repeat=8) if t.count(-1) % 2 == 0]
    doubled.sort()
    roots = []
    for y in doubled:
        x = invb2 * sp.Matrix(y)
        assert all(v.q == 1 for v in x)
        roots.append(tuple(map(int, x)))
    r = np.array(roots, dtype=np.int64)
    assert len(set(roots)) == 240
    assert np.all(np.sum((r @ g) * r, axis=1) == 2)
    lookup = {x: i for i, x in enumerate(roots)}
    neg = [lookup[tuple(-v for v in x)] for x in roots]
    lower = np.tril(g, -1) + np.eye(8, dtype=np.int64)
    eps = 1 - 2 * ((r @ lower @ r.T) % 2)
    cert["gram"] = g.tolist()
    cert["basis_twice"] = b2.tolist()
    cert["roots"] = [list(x) for x in roots]
    counts["roots"] = len(roots)

    # Sparse brackets of all 248 basis vectors, with exactly the K15 signs.
    bracket = [[() for _ in range(248)] for _ in range(248)]
    for i in range(8):
        for a in range(240):
            t = int((g @ r[a])[i])
            if t:
                bracket[i][8 + a] = ((8 + a, t),)
                bracket[8 + a][i] = ((8 + a, -t),)
    for a, x in enumerate(roots):
        for b, y in enumerate(roots):
            if b == neg[a]:
                value = tuple((i, -v) for i, v in enumerate(x) if v)
            else:
                c = lookup.get(tuple(u + v for u, v in zip(x, y)))
                value = () if c is None else ((8 + c, int(eps[a, b])),)
            bracket[8 + a][8 + b] = value
    for i in range(248):
        for j in range(248):
            assert dict(bracket[i][j]) == {k: -v for k, v in bracket[j][i]}
    counts["bracket_antisymmetry_pairs"] = 248 ** 2
    print("Root list and bracket antisymmetry checked; checking Jacobi.", flush=True)
    n_jacobi = 0
    for i, j, k in combinations(range(248), 3):
        terms = {}
        for a, b, c in ((i, j, k), (j, k, i), (k, i, j)):
            for v, s in bracket[b][c]:
                for w, t in bracket[a][v]:
                    terms[w] = terms.get(w, 0) + s * t
        assert not any(terms.values()), (i, j, k, terms)
        n_jacobi += 1
    counts["jacobi_distinct_triples"] = n_jacobi

    # The trilinear tensor B([i,j],k) must be cyclic. Zero entries included
    # through cyclic coverage of its entire possible nonzero support.
    tensor = {}
    for i in range(248):
        for j in range(248):
            for v, s in bracket[i][j]:
                if v < 8:
                    for k in range(8):
                        t = int(g[v, k])
                        if t:
                            key = (i, j, k)
                            tensor[key] = tensor.get(key, 0) + s * t
                else:
                    key = (i, j, 8 + neg[v - 8])
                    tensor[key] = tensor.get(key, 0) - s
    for (i, j, k), v in tensor.items():
        assert v == tensor.get((j, k, i), 0)
    counts["invariant_form_support_triples"] = len(tensor)
    sigma_index = list(range(8)) + [8 + a for a in neg]
    sigma_sign = [-1] * 8 + [1] * 240
    for i in range(248):
        for j in range(248):
            lhs = {sigma_index[k]: s * sigma_sign[k] for k, s in bracket[i][j]}
            rhs = {k: s * sigma_sign[i] * sigma_sign[j]
                   for k, s in bracket[sigma_index[i]][sigma_index[j]]}
            assert lhs == rhs
    counts["compact_conjugation_pairs"] = 248 ** 2

    # All toral characters and the singular orbit needed by normalization.
    traces, singular = [], []
    for v in range(256):
        bits = np.array([(v >> i) & 1 for i in range(8)], dtype=np.int64)
        q = int(bits @ invg @ bits)
        assert q % 2 == 0
        tr = int(8 + np.sum(1 - 2 * ((r @ bits) % 2)))
        assert tr == (248 if v == 0 else (-8 if q % 4 == 0 else 24))
        traces.append(tr)
        if v and q % 4 == 0:
            singular.append(v)
    adj = [sum((int(g[j, i]) % 2) << j for j in range(8)) for i in range(8)]
    tree, queue, seen = [[1, 1, -1]], deque([1]), {1}
    while queue:
        v = queue.popleft()
        for i in range(8):
            w = v ^ adj[i] if (v >> i) & 1 else v
            assert traces[w] == -8
            if w not in seen:
                seen.add(w)
                queue.append(w)
                tree.append([w, v, i])
    assert sorted(seen) == singular and len(seen) == 135
    cert["toral_traces"] = traces
    cert["singular_orbit_tree"] = tree
    counts["toral_trace_distribution"] = dict(sorted(Counter(traces).items()))
    counts["singular_orbit_edges_checked"] = 135 * 8

    d8_spin_checks(cert, counts, doubled, roots, lookup, eps)


def d8_spin_checks(cert, counts, doubled, roots, lookup, eps):
    d8 = [a for a, y in enumerate(doubled) if all(v % 2 == 0 for v in y)]
    half = [a for a in range(240) if a not in d8]
    yindex = {y: a for a, y in enumerate(doubled)}
    mats = {}
    for a in d8:
        y = doubled[a]
        support = [i for i, v in enumerate(y) if v]
        i, j = support
        mat = np.zeros((16, 16), dtype=np.int64)
        if y[i] == y[j] == 2:
            mat[i, 8 + j], mat[j, 8 + i] = 1, -1
        elif y[i] == y[j] == -2:
            mat[8 + j, i], mat[8 + i, j] = 1, -1
        else:
            if y[i] < 0:
                i, j = j, i
            mat[i, j], mat[8 + j, 8 + i] = 1, -1
        mats[a] = mat

    def root_sum(a, b):
        return lookup.get(tuple(x + y for x, y in zip(roots[a], roots[b])))

    signs = {}
    simples = []
    for i in range(7):
        y = [0] * 8
        y[i], y[i + 1] = 2, -2
        simples.append(tuple(y))
    simples.append((0, 0, 0, 0, 0, 0, 2, 2))
    for y in simples:
        signs[yindex[y]] = 1
        signs[yindex[tuple(-v for v in y)]] = -1
    while len(signs) < 112:
        before = len(signs)
        for a, b in product(tuple(signs), repeat=2):
            c = root_sum(a, b)
            if c is None or c in signs:
                continue
            comm = mats[a] @ mats[b] - mats[b] @ mats[a]
            pos = tuple(np.argwhere(mats[c] != 0)[0])
            n = int(comm[pos] * mats[c][pos])
            assert n in (-1, 1) and np.array_equal(comm, n * mats[c])
            signs[c] = signs[a] * signs[b] * n * int(eps[a, b])
        assert len(signs) > before
    for a, b in product(d8, repeat=2):
        comm = signs[a] * signs[b] * (mats[a] @ mats[b] - mats[b] @ mats[a])
        c = root_sum(a, b)
        if c is not None:
            rhs = int(eps[a, b]) * signs[c] * mats[c]
        elif all(x + y == 0 for x, y in zip(roots[a], roots[b])):
            euclidean = np.array(doubled[a], dtype=np.int64) // 2
            rhs = np.diag(np.concatenate([-euclidean, euclidean]))
        else:
            rhs = np.zeros((16, 16), dtype=np.int64)
        assert np.array_equal(comm, rhs)
    cert["d8_root_signs"] = [[a, signs[a]] for a in d8]
    counts["d8_bracket_pairs"] = 112 ** 2

    def exterior_op(mask, i, create):
        if bool((mask >> i) & 1) == create:
            return None
        sign = -1 if (mask & ((1 << i) - 1)).bit_count() % 2 else 1
        return mask ^ (1 << i), sign

    def spin_op(a, mask):
        y = doubled[a]
        i, j = [k for k, v in enumerate(y) if v]
        if y[i] == y[j] == 2:
            ops = [(j, True), (i, True)]
        elif y[i] == y[j] == -2:
            ops = [(i, False), (j, False)]
        else:
            if y[i] < 0:
                i, j = j, i
            ops = [(j, False), (i, True)]
        s = 1
        for k, create in ops:
            result = exterior_op(mask, k, create)
            if result is None:
                return None
            mask, t = result
            s *= t
        return mask, s

    mask_of = {a: sum((v > 0) << i for i, v in enumerate(doubled[a])) for a in half}
    root_of = {m: a for a, m in mask_of.items()}
    lsign = {half[0]: 1}
    queue = deque([half[0]])
    edges = 0
    while queue:
        b = queue.popleft()
        for a in d8:
            result = spin_op(a, mask_of[b])
            c = root_sum(a, b)
            if result is None:
                assert c is None
                continue
            dest, s = result
            assert c == root_of[dest]
            value = signs[a] * lsign[b] * s * int(eps[a, b])
            if c in lsign:
                assert lsign[c] == value
            else:
                lsign[c] = value
                queue.append(c)
            edges += 1
    assert len(lsign) == 128 and edges == 3584
    for a, b in product(d8, half):
        result, c = spin_op(a, mask_of[b]), root_sum(a, b)
        if result is None:
            assert c is None
        else:
            dest, s = result
            assert c == root_of[dest]
            assert signs[a] * lsign[b] * s == int(eps[a, b]) * lsign[c]
    cert["half_spin_signs"] = [[a, lsign[a]] for a in half]
    counts["half_spin_pairs"] = 112 * 128
    counts["half_spin_graph_edges"] = edges


def main():
    if not __debug__:
        raise RuntimeError("Do not run this checker with python -O")
    cert = {"format": "AffH83-paper-support-v1"}
    counts = {}
    code_checks(cert, counts)
    print("Binary-code and Clifford checks passed.", flush=True)
    root_checks(cert, counts)
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    counts["peak_rss_bytes"] = rss if sys.platform == "darwin" else rss * 1024
    assert counts["peak_rss_bytes"] < 4_000_000_000
    (OUT / "affh83_certificate.json").write_text(json.dumps(cert, indent=2) + "\n")
    (OUT / "affh83_check_output.json").write_text(json.dumps(counts, indent=2) + "\n")
    print(json.dumps(counts, indent=2))
    print("All exact checks passed. This supports the paper proof; it is not a Lean proof.")


if __name__ == "__main__":
    main()
