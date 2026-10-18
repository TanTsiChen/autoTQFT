"""Exhaust a specified Barnes--Wall quadratic-sign family, not O(BW32).

Every subspace of <1,x0,x1,x2,x0*x1,x0*x2,x1*x2,x3> is included
(417,199 subspaces), including those omitting negation. Toral, mixed polar and the
proved maximal-toral theorem give necessary upper bounds for arbitrary lifts.
"""
from collections import Counter
from pathlib import Path
import json
import hashlib
import sys
import numpy as np
import sympy as sp
from lattice_exact import (all_subspaces, assert_even_unimodular, binary_basis,
    binary_kernel, binary_span, bits, bw32_basis, integral, matrix_json)
from check_certificates import bounded_i64

ROOT = Path(__file__).resolve().parents[1]


def f2_rows(A):
    return [sum((int(x) & 1) << j for j, x in enumerate(row)) for row in A]


def witt_index(G):
    """Maximum dimension of a totally singular subspace of an even Gram form."""
    d = G.rows
    assert max([abs(int(x)) for x in G] + [0]) < 2 ** 62
    beta = np.array(G.tolist(), dtype=np.int64) % 2
    rows = f2_rows(beta)
    rad = binary_kernel(rows, d)
    q = lambda x: int((bits(x, d).T * G * bits(x, d))[0] / 2) & 1
    rank = len(binary_basis(rows))
    assert rank % 2 == 0
    if any(q(x) for x in rad):
        return d - rank // 2 - 1
    # Symplectic basis for the quotient, retaining values of q on lifts.
    vecs = [1 << i for i in range(d)]
    pair = lambda x, y: sum(((x >> i) & 1) * ((rows[i] & y).bit_count() & 1)
                             for i in range(d)) & 1
    arf = 0
    pairs = 0
    while True:
        hit = next(((i, j) for i in range(len(vecs)) for j in range(i + 1, len(vecs))
                    if pair(vecs[i], vecs[j])), None)
        if hit is None:
            break
        i, j = hit
        x, y = vecs[i], vecs[j]
        arf ^= q(x) & q(y)
        vecs = [z ^ (x if pair(z, y) else 0) ^ (y if pair(z, x) else 0)
                for h, z in enumerate(vecs) if h not in [i, j]]
        pairs += 1
    assert pairs == rank // 2
    return d - rank // 2 - arf


def bound_image(G, images, Srows, basis):
    b = len(basis)
    if b <= 4:
        return {"b": b, "upper_rank": b + 16, "reason": "toral bound k<=16"}
    # A rank-5 image cannot coexist with k=16, by the proved theorem.
    if b == 5:
        return {"b": b, "upper_rank": 20, "reason": "maximal-toral theorem"}
    rows = [row for x in basis for row in Srows[x]]
    F = binary_kernel(rows, 32)
    V = sp.Matrix.hstack(*(bits(x, 32) for x in F)) if F else sp.zeros(32, 0)
    q_bound = witt_index(V.T * G * V)
    upper_k = min(15, len(F), q_bound)
    best_rank = 0
    tested = []
    for x in binary_span(basis):
        for sign in [1]:
            W = (sp.eye(32) + sign * images[x]) * V / 2
            assert integral(W)
            gram = W.T * G * W
            rows_form = f2_rows(gram.tolist())
            rank = len(binary_basis(rows_form))
            # The diagonal need not vanish on F: evenness of L ensures it does.
            assert all(gram[j, j] % 2 == 0 for j in range(gram.rows))
            assert rank % 2 == 0
            upper_k = min(upper_k, len(F) - rank // 2)
            best_rank = max(best_rank, rank)
            tested.append({"word": x, "sign": sign, "polar_rank": rank})
            if b + upper_k <= 20:
                break
        if b + upper_k <= 20:
            break
    return {"b": b, "F_dimension": len(F), "F_basis": F,
            "quadratic_singular_index": q_bound, "maximum_polar_rank_tested": best_rank,
            "upper_k": upper_k, "upper_rank": b + upper_k,
            "reason": "toral and mixed polar necessary conditions",
            "polar_tests": tested}


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    B = bw32_basis()
    Bi = B.inv()
    G = B.T * B / 8
    assert_even_unimodular(G)
    monomials = [(), (0,), (1,), (2,), (0, 1), (0, 2), (1, 2), (3,)]
    signwords = [sum((int(all((j >> t) & 1 for t in mon))) << j for j in range(32))
                 for mon in monomials]
    images, rows = [], []
    for x in range(1 << len(monomials)):
        word = 0
        for i, mon in enumerate(signwords):
            if (x >> i) & 1:
                word ^= mon
        S = Bi * sp.diag(*[(-1 if (word >> j) & 1 else 1) for j in range(32)]) * B
        assert integral(S) and S.T * G * S == G and S * S == sp.eye(32)
        images.append(S)
        rows.append(f2_rows((S - sp.eye(32)).tolist()))
    records = []
    dimensions, bounds = Counter(), Counter()
    number = 0
    basis_hash = hashlib.sha256()
    for basis in all_subspaces(len(monomials)):
        assert binary_basis(basis) == basis
        number += 1
        basis_hash.update(bytes([len(basis), *basis]))
        record = bound_image(G, images, rows, basis)
        record["basis_mod_negation"] = list(basis)
        if len(basis) >= 6:
            record["basis_masks"] = record.pop("basis_mod_negation")
            records.append(record)
        dimensions[record["b"]] += 1
        bounds[record["upper_rank"]] += 1
    assert number == 417199
    survivors = [x for x in records if x["upper_rank"] > 20]
    result = {"python": sys.executable,
              "scope": "all subspaces of the eight specified monomials, including those omitting negation; arbitrary lifts allowed in necessary bounds",
              "monomials": [list(x) for x in monomials],
              "negation_always_adjoined": False, "subspace_count": number,
              "basis_enumeration_sha256": basis_hash.hexdigest(),
              "stored_records": "all image ranks >=6; lower ranks excluded uniformly by proved bounds",
              "image_rank_counts": dict(sorted(dimensions.items())),
              "upper_rank_counts": dict(sorted(bounds.items())),
              "not_excluded_count": len(survivors), "records": records}
    path = ROOT / "results/bw32_search.json"
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: v for k, v in result.items() if k != "records"}, indent=2))


if __name__ == "__main__":
    main()
