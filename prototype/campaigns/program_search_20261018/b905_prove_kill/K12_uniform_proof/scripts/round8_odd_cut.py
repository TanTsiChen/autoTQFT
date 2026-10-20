#!/usr/bin/env python
"""Exact finite lemmas for the universal odd-unimodular-half-cut proof."""
import hashlib
import itertools
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round8"
PAIRS = [(i, j) for i in range(3) for j in range(i, 3)]


def matrix(code):
    rows = [0] * 3
    for bit, (i, j) in enumerate(PAIRS):
        if code >> bit & 1:
            rows[i] |= 1 << j
            rows[j] |= 1 << i
    return tuple(rows)


def mul(a, b):
    return tuple((b[0] if x & 1 else 0) ^ (b[1] if x & 2 else 0) ^
                 (b[2] if x & 4 else 0) for x in a)


def add(*args):
    return tuple(x ^ y ^ z for x, y, z in zip(*args))


def apply(a, v):
    return sum(((r & v).bit_count() % 2) << i for i, r in enumerate(a))


def span(rows):
    words = {0}
    for row in rows:
        words |= {v ^ row for v in list(words)}
    return words


def groups(legal, product):
    found = {frozenset([0])}
    queue = list(found)
    while queue:
        group = queue.pop()
        for a in legal:
            if a in group or any((a, b) not in product for b in group):
                continue
            extended = group | {product[a, b] for b in group}
            if extended <= set(legal) and extended not in found:
                found.add(extended)
                queue.append(extended)
    return sorted((sorted(g) for g in found), key=lambda g: (len(g), g))


def matrix_cases():
    matrices = [matrix(a) for a in range(64)]
    lookup = {m: i for i, m in enumerate(matrices)}
    images = [span(m) for m in matrices]
    ranks = [len(s).bit_length() - 1 for s in images]
    records = []
    for h, H in enumerate(matrices):
        if H[0] & 1 or any((H[i] >> i & 1) != (H[i] & 1) for i in range(3)):
            continue
        for bits in range(4):
            qi = (0, (H[1] >> 1 & 1) + 2 * (bits & 1),
                  (H[2] >> 2 & 1) + 2 * (bits >> 1))
            Q = [sum(qi[i] * (v >> i & 1) for i in range(3)) +
                 2 * sum((H[i] >> j & 1) * (v >> i & 1) * (v >> j & 1)
                         for i in range(3) for j in range(i + 1, 3)) for v in range(8)]
            Q = [q % 4 for q in Q]
            legal = [a for a, A in enumerate(matrices)
                     if mul(mul(A, H), A) == matrices[0]
                     and not (1 in images[a] and ranks[a] % 2)
                     and all(Q[apply(A, u)] == 2 * (sum((A[i] >> i & 1) * (u >> i & 1)
                                 for i in range(3)) % 2) for u in range(8))]
            product = {(a, b): lookup[add(matrices[a], matrices[b], mul(mul(matrices[a], H), matrices[b]))]
                       for a in legal for b in legal
                       if mul(mul(matrices[a], H), matrices[b]) == mul(mul(matrices[b], H), matrices[a])}
            all_groups = groups(legal, product)
            avoiding = [g for g in all_groups if all(1 not in images[a] for a in g)]
            assert max(map(len, all_groups)) <= 8
            assert max(map(len, avoiding)) <= 4
            witnesses = []
            for group in avoiding:
                if len(group) != 4:
                    continue
                rank_one = [a for a in group if ranks[a] == 1]
                assert h == 0 and len(rank_one) == 2
                v, w = [next(iter(images[a] - {0})) for a in rank_one]
                assert len(span([v, w])) == 4 and 1 not in span([v, w])
                assert set(group) == {0, *rank_one, rank_one[0] ^ rank_one[1]}
                witnesses.append({"group": group, "rank_one_vectors": [v, w]})
            records.append({"H": h, "quadratic_values": Q, "legal": legal,
                            "groups": all_groups, "avoiding_groups": avoiding,
                            "order_four_witnesses": witnesses})
    assert len(records) == 32
    return records


def weight_cases():
    profiles = []
    for full in [0] + list(range(1, 16)):
        weights = [0] + [16 if s == full else 8 for s in range(1, 16)]
        n = [sum((-1 if (x & s).bit_count() % 2 else 1) * (16 - 2 * weights[s])
                 for s in range(16)) // 16 for x in range(16)]
        assert sum(n) == 16 and min(n) >= 0
        keep = sum(n[x] > 0 for x in range(1, 16)) <= 12
        assert keep == (full != 0)
        if keep:
            assert n.count(2) == 8 and n.count(0) == 8
        profiles.append({"full_word": full, "weights": weights, "multiplicities": n,
                         "within_phase_label_bound": keep})
    triangle = []
    # In F2^5, u1=e1, u2=e2, u3=e1+e2; vi=e_(i+3).
    labels = [(1, 4, 5), (2, 8, 10), (3, 16, 19)]
    for c in itertools.product(range(9), repeat=3):
        if any((c[i] + c[j]) % 8 for i, j in itertools.combinations(range(3), 2)):
            continue
        multiplicities = [[0, 8 - ci, ci] for ci in c]
        active = [x for xs, ns in zip(labels, multiplicities) for x, n in zip(xs, ns) if n]
        rank = len(span(active)).bit_length() - 1
        assert all(sum(n for xs, ns in zip(labels, multiplicities) for x, n in zip(xs, ns)
                       if (x & s).bit_count() % 2) % 8 == 0 for s in range(32))
        triangle.append({"c": c, "rank": rank})
    assert [r["c"] for r in triangle if r["rank"] == 5] == [(4, 4, 4)]
    columns = {}
    for x, a in itertools.product(range(32), repeat=2):
        f = sum(int(not ((x & s).bit_count() % 2) and not ((a & s).bit_count() % 2)) << s
                for s in range(32))
        columns.setdefault(f, set()).add(x)
    assert all(len(labels - {0}) <= 3 for labels in columns.values())
    return {"rank_four_length_16": profiles, "triangle_length_24": triangle,
            "phase_columns": [{"function": f, "labels": sorted(xs)} for f, xs in sorted(columns.items())],
            "pair_overlap_mod4": [m for m in itertools.product(range(4), repeat=3)
                                  if all((m[i] + m[j]) % 4 == 0 for i, j in itertools.combinations(range(3), 2))]}


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    OUT.mkdir(parents=True, exist_ok=True)
    proof = OUT / "odd_cut_certificate.tex"
    even_proof = OUT / "even_cut_certificate.tex"
    two_by_two = []
    for d in range(4):
        invertible = []
        for x, y, z in itertools.product(range(2), repeat=3):
            if (x, z) != (x * (d & 1) ^ y * (d >> 1), y * (d & 1) ^ z * (d >> 1)):
                continue
            if x * z ^ y:
                invertible.append([x, y, z])
        assert len(invertible) == 1
        two_by_two.append({"norm_coefficient": d, "invertible_matrices": invertible})
    small_proof = OUT / "odd_small_cut_boundary.tex"
    odd_two_by_two = []
    for h in (0, 6):
        H = ((h & 1, h >> 1 & 1), (h >> 1 & 1, h >> 2 & 1))
        for q2 in range(h >> 2 & 1, 4, 2):
            values = [(q2 * (u >> 1) + 2 * H[0][1] * (u & 1) * (u >> 1)) % 4 for u in range(4)]
            legal = []
            for code in range(8):
                A = ((code & 1, code >> 1 & 1), (code >> 1 & 1, code >> 2 & 1))
                aha = tuple(tuple(sum(A[i][k] * H[k][l] * A[l][j] for k in range(2) for l in range(2)) % 2
                                  for j in range(2)) for i in range(2))
                if aha != ((0, 0), (0, 0)):
                    continue
                if all(values[sum((sum(A[i][j] * (u >> j & 1) for j in range(2)) % 2) << i for i in range(2))]
                       == 2 * ((A[0][0] * (u & 1) + A[1][1] * (u >> 1)) % 2) for u in range(4)):
                    legal.append(code)
            assert len(legal) <= 4
            if len(legal) == 4:
                assert h == 0 and values == [0, 0, 2, 2] and legal == [0, 3, 4, 7]
            odd_two_by_two.append({"H": h, "quadratic_values": values, "legal": legal})
    result = {"tuple": [21, 8, 13, 3], "verdict": "OPEN", "full_exclusion": False,
              "theorem": "c=32, k=13, weighted, odd unimodular half-cut implies b<=7",
              "proof_path": str(proof.relative_to(ROOT)), "proof_sha256": hashlib.sha256(proof.read_bytes()).hexdigest(),
              "even_cut_proof_path": str(even_proof.relative_to(ROOT)),
              "even_cut_proof_sha256": hashlib.sha256(even_proof.read_bytes()).hexdigest(),
              "odd_small_cut_proof_path": str(small_proof.relative_to(ROOT)),
              "odd_small_cut_proof_sha256": hashlib.sha256(small_proof.read_bytes()).hexdigest(),
              "even_cut_two_by_two": two_by_two,
              "odd_cut_two_by_two": odd_two_by_two,
              "new_Lean_formalization": False, "matrix_cases": matrix_cases(), "weight_cases": weight_cases()}
    (OUT / "odd_cut.json").write_text(json.dumps(result, indent=2) + "\n")
    local_example()
    print(json.dumps({"matrix_cases": len(result["matrix_cases"]),
                      "groups": sum(len(c["groups"]) for c in result["matrix_cases"]),
                      "avoiding_groups": sum(len(c["avoiding_groups"]) for c in result["matrix_cases"]),
                      "phase_columns": len(result["weight_cases"]["phase_columns"])}))


def local_example():
    from sympy import Matrix, eye

    def saved(M):
        return [[int(x) if x.q == 1 else str(x) for x in M.row(i)] for i in range(M.rows)]

    B = eye(16)
    B[0, 0] = 2
    for j in range(1, 4):
        B[0, j] = -1
    S = eye(16)
    for j in (0, 1, 4, 5):
        S[j, j] = -1
    T = eye(16)
    for i, j in ((0, 1), (2, 3)):
        T[i, i] = T[j, j] = 0
        T[i, j] = T[j, i] = 1
    T[4, 4] = T[6, 6] = -1
    G = B.T * B
    image = [eye(16), S, T, S * T]
    assert G.det() == 4 and all(G.inv()[i, i].q == 1 for i in range(16))
    in_basis = [B.inv() * A * B for A in image]
    assert all(x.q == 1 for A in in_basis for x in A)
    assert all(x.q == 1 for A in in_basis for x in G * (eye(16) + A) / 2)
    x = Matrix([int(i in (0, 2)) for i in range(16)])
    projected = (eye(16) - S) * (eye(16) + T) * x / 4
    assert (projected.T * projected)[0] == Matrix([[1]])[0] / 2
    data = {"scope": "Odd determinant-four auxiliary polar data; no phases and no KILL.",
            "basis_columns": saved(B), "gram": saved(G), "dual_gram": saved(G.inv()),
            "euclidean_isometries": [saved(A) for A in image],
            "basis_isometries": [saved(A) for A in in_basis],
            "negative_ranks": [int((16 - A.trace()) / 2) for A in image],
            "test_vector": saved(x), "character_projection": saved(projected),
            "projected_norm": "1/2", "is_complete_Statement_L_data": False}
    (OUT / "odd_local_boundary.json").write_text(json.dumps(data, indent=2) + "\n")


if __name__ == "__main__":
    main()
