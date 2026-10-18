"""Exclude every image subgroup of RM(2,5) on BW32, with arbitrary phases.

This is a finite algebra certificate, not an enumeration of 10^20 subgroups.
The proof using its filtration and annihilator audit is in K11_REPORT.tex.
It does not classify all elementary subgroups of O(BW32).
"""
from collections import Counter
from itertools import combinations
from math import prod
from pathlib import Path
import hashlib
import json
import sys
import time

import numpy as np
import sympy as sp

from lattice_exact import (assert_even_unimodular, binary_basis, binary_kernel,
    binary_span, bits, bw32_basis, integral, matrix_json)
from search_bw32 import f2_rows

ROOT = Path(__file__).resolve().parents[1]
MONOMIALS = [(i,) for i in range(5)] + list(combinations(range(5), 2))


def gaussian(n, k):
    return prod(2**(n-i)-1 for i in range(k)) // prod(2**(k-i)-1 for i in range(k))


def model():
    basis = bw32_basis()
    gram = basis.T*basis/8
    assert_even_unimodular(gram)
    inverse = basis.inv()
    signs = [sum(int(all(x >> i & 1 for i in m)) << x for x in range(32))
             for m in MONOMIALS]

    def image(word):
        sign = 0
        for j, s in enumerate(signs):
            if word >> j & 1:
                sign ^= s
        S = inverse*sp.diag(*[-1 if sign >> x & 1 else 1 for x in range(32)])*basis
        assert integral(S)
        return S

    generators = [image(1 << i) for i in range(15)]
    for S in generators:
        assert S.T*gram*S == gram and S*S == sp.eye(32)
    return basis, gram, generators, image


def filtration(generators):
    identity = np.eye(32, dtype=np.int64)
    nil = [np.array(S.tolist(), dtype=np.int64) % 2 ^ identity for S in generators]
    # The following products are binary matrices, so each entry is bounded by 32.
    pairs = [(i, 5) for i in range(5)] + list(combinations(range(5), 2))
    subsets = sorted([s for s in range(64) if s.bit_count() % 2 == 0],
                     key=lambda s: (s.bit_count(), s))
    columns = []
    for s in subsets:
        indices = [i for i in range(6) if s >> i & 1]
        v = identity[:, 31]
        for j in range(0, len(indices), 2):
            pair = set(indices[j:j+2])
            h = next(h for h, p in enumerate(pairs) if set(p) == pair)
            v = nil[h] @ v % 2
        columns.append(v)
    T = sp.Matrix(np.column_stack(columns).tolist())
    Ti = np.array(T.inv_mod(2).tolist(), dtype=np.int64)
    t = np.array(T.tolist(), dtype=np.int64)
    rs = [(Ti @ n @ t) % 2 for n in nil]
    for r in rs:
        assert not np.any(r[:1, :])
        assert not np.any(r[:16, 1:])
        assert not np.any(r[:31, 16:])
    first = sp.Matrix(np.column_stack([r[1:16, 0] for r in rs]).tolist())
    pairing = sp.Matrix(np.vstack([r[31, 16:31] for r in rs]).tolist())
    first.inv_mod(2)
    pairing.inv_mod(2)
    # Coordinates on the 15-dimensional first layer are generator coordinates.
    multiplication = [np.array((pairing*sp.Matrix(r[16:31, 1:16].tolist())*first % 2).tolist(),
                               dtype=np.int64) for r in rs]
    for i, a in enumerate(multiplication):
        assert np.array_equal(a, a.T)
        assert not np.any(np.diag(a))
        for j, b in enumerate(multiplication):
            assert np.array_equal(a[:, j], b[:, i])
    rows = [f2_rows(a.tolist()) for a in multiplication]
    return T, first, pairing, rows


def annihilator_audit(generator_rows):
    rows = [(0,)*15]
    ranks = [0]
    histogram = Counter()
    low = set()
    digest = hashlib.sha256()
    for word in range(1, 1 << 15):
        bit = word & -word
        value = tuple(a ^ b for a, b in zip(rows[word ^ bit], generator_rows[bit.bit_length()-1]))
        rows.append(value)
        rank = len(binary_basis(value))
        ranks.append(rank)
        histogram[rank] += 1
        digest.update(bytes([rank]))
        if rank == 6:
            low.add(word)
    assert histogram == {6: 651, 10: 18228, 14: 13888}
    double_histogram = Counter()
    for word in range(1, 1 << 15):
        if ranks[word] == 10:
            ann = binary_kernel(rows[word], 15)
            double = binary_kernel([r for u in ann for r in rows[u]], 15)
            double_histogram[len(double)] += 1
    assert double_histogram == {1: 18228}
    low.add(0)
    level = {(): ()}
    counts = []
    closures = set()
    for dim in range(1, 5):
        new = {}
        for U, R in level.items():
            allowed = low.copy()
            for u in U:
                allowed.intersection_update(x ^ u for x in low)
            span = binary_span(U)
            representatives = set()
            for x in allowed:
                for p in U:
                    if x >> (p.bit_length()-1) & 1:
                        x ^= p
                if x:
                    representatives.add(x)
            for x in representatives:
                if any(x ^ u not in low for u in span):
                    continue
                V = binary_basis((*U, x))
                if V in new:
                    continue
                Q = binary_basis((*R, *rows[x]))
                if len(Q) <= 10:  # Necessary: the annihilator contains a five-space.
                    new[V] = Q
        level = new
        counts.append(len(level))
        if dim == 4:
            closures = {binary_basis(binary_kernel(r, 15)) for r in level.values()}
    assert counts == [651, 9765, 9765, 1953]
    assert len(closures) == 63 and all(len(a) == 5 for a in closures)
    assert all(all(x in low for x in binary_span(a)) for a in closures)
    return {"multiplication_rank_histogram": dict(sorted(histogram.items())),
            "rank_ten_double_annihilator_dimension_counts": dict(double_histogram),
            "low_rank_subspaces_with_annihilator_at_least_five": counts,
            "multiplication_rank_sha256": digest.hexdigest()}, sorted(closures)


def exceptional_check(gram, image, closure):
    gens = [image(w) for w in closure]
    F = binary_kernel([r for S in gens for r in f2_rows((S-sp.eye(32)).tolist())], 32)
    assert len(F) == 16
    V = sp.Matrix.hstack(*(bits(w, 32) for w in F))
    S = gens[0]
    W = (sp.eye(32)+S)*V/2
    assert integral(W)
    polar = W.T*gram*W
    assert all(polar[i, i] % 2 == 0 for i in range(polar.rows))
    rank = len(binary_basis(f2_rows(polar.tolist())))
    assert rank == 8
    return {"nonconstant_image_basis": list(closure), "negation_adjoined": True,
            "b": 6, "fixed_basis": F, "fixed_dimension": 16,
            "polar_witness_word": closure[0], "polar_rank": 8,
            "upper_k": 12, "upper_rank": 18}


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    started = time.monotonic()
    basis, gram, generators, image = model()
    T, first, pairing, rows = filtration(generators)
    audit, closures = annihilator_audit(rows)
    exceptions = [exceptional_check(gram, image, a) for a in closures]
    result = {"status": "passed: all RM(2,5) image subgroups excluded for r>=21",
        "python": sys.executable, "scope": "all subspaces of RM(2,5) on this BW32 model; arbitrary phases and toral kernels",
        "not_claimed": "all O(BW32) elementary subgroups or all rank-32 lattices",
        "ambient_image_rank": 16, "nonconstant_monomials": [list(m) for m in MONOMIALS],
        "basis": matrix_json(basis), "gram": matrix_json(gram),
        "filtration_basis_mod_two": matrix_json(T), "filtration_layer_dimensions": [1, 15, 15, 1],
        "first_layer_coordinate_matrix": matrix_json(first), "top_pairing_matrix": matrix_json(pairing),
        "multiplication_generator_rows": rows, **audit,
        "exceptional_images": exceptions, "exceptional_image_count": len(exceptions),
        "exceptional_upper_rank": 18, "general_upper_rank": 20, "not_excluded": 0,
        "subspaces_covered_by_proof": sum(gaussian(16, b) for b in range(17)),
        "subspace_rank_counts": {b: gaussian(16, b) for b in range(17)},
        "subgroups_individually_enumerated": False,
        "elapsed_seconds": round(time.monotonic()-started, 3),
        "universal_L": "OPEN; no KILL; rank 32 remains open"}
    (ROOT/"results/round6_bw_full.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({k: v for k, v in result.items() if k not in {
        "basis", "gram", "filtration_basis_mod_two", "first_layer_coordinate_matrix", "top_pairing_matrix",
        "multiplication_generator_rows", "exceptional_images"}}, indent=2))


if __name__ == "__main__":
    main()
