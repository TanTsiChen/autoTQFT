#!/usr/bin/env python
"""Partial exclusions for the next tuple; does not change its OPEN verdict."""
import hashlib
import itertools
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round7"
PAIRS = [(i, j) for i in range(3) for j in range(i, 3)]


def matrix(code):
    rows = [0]*3
    for k, (i, j) in enumerate(PAIRS):
        if code >> k & 1:
            rows[i] ^= 1 << j
            if i != j:
                rows[j] ^= 1 << i
    return tuple(rows)


def mul(a, b):
    return tuple((b[0] if x & 1 else 0) ^ (b[1] if x & 2 else 0) ^
                 (b[2] if x & 4 else 0) for x in a)


def add(a, b):
    return tuple(x ^ y for x, y in zip(a, b))


def span(generators):
    words = {0}
    for g in generators:
        words |= {x ^ g for x in list(words)}
    return words


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    matrices = [matrix(a) for a in range(64)]
    lookup = {a: i for i, a in enumerate(matrices)}
    ranks = [len(span(a)).bit_length()-1 for a in matrices]
    records = []
    for h, H in enumerate(matrices):
        if any(H[i] >> i & 1 for i in range(3)):
            continue
        legal = [a for a, A in enumerate(matrices) if ranks[a] % 2 == 0
                 and mul(mul(A, H), A) == matrices[0]]
        products = {}
        for a, b in itertools.product(legal, repeat=2):
            term = mul(mul(matrices[a], H), matrices[b])
            if term == mul(mul(matrices[b], H), matrices[a]):
                products[a, b] = lookup[add(add(matrices[a], matrices[b]), term)]
        groups = {frozenset([0])}
        queue = list(groups)
        while queue:
            group = queue.pop()
            for a in legal:
                if a in group or any((a, b) not in products for b in group):
                    continue
                extended = group | {products[a, b] for b in group}
                if not extended <= set(legal):
                    continue
                if extended not in groups:
                    groups.add(extended)
                    queue.append(extended)
        groups = sorted((sorted(g) for g in groups), key=lambda g: (len(g), g))
        maximum = max(map(len, groups))
        assert maximum == (8 if h == 0 else 4)
        records.append({"H": h, "legal_matrices": legal, "groups": groups, "max_order": maximum})
    affine = [x for x in range(32) if x & 1]
    assert len(affine) == 16
    assert all(sum((s & x).bit_count() % 2 for x in affine) in (8, 16) for s in range(1, 32))
    odd_relaxation = list(range(0, 64, 8))
    assert all(1 not in span(matrices[a]) for a in odd_relaxation)
    result = {"tuple": [21, 8, 13, 3], "verdict": "OPEN", "full_exclusion": False,
              "integral_character_envelope_b_bound": 7,
              "even_unimodular_half_cut_b_bound": 7,
              "proof_path": "results/round7/tuple_03_boundary.tex",
              "proof_sha256": hashlib.sha256((OUT / "tuple_03_boundary.tex").read_bytes()).hexdigest(),
              "even_cut_matrix_groups": records,
              "rank_five_length_16_affine_labels": affine,
              "independent_phase_pair_polar_ranks": [2, 4, 6],
              "odd_matrix_relaxation": {"H": 0, "characteristic": 1, "codes": odd_relaxation,
                                        "dimension": 3, "is_lattice_action": False},
              "remaining": ["nonintegral envelope with odd unimodular half cuts",
                            "nonintegral envelope with all half-cut indices at most four"]}
    (OUT / "tuple_03_boundary.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"tuple": result["tuple"], "verdict": "OPEN",
                      "even_cut_cases": len(records), "groups": sum(len(x["groups"]) for x in records)}))


if __name__ == "__main__":
    main()
