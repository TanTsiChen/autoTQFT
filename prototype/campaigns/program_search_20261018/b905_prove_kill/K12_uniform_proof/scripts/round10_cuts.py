#!/usr/bin/env python
"""Finite lemmas for the conditional balanced-cut theorem; not tuple closure."""
import hashlib
import itertools
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round10"


def basis(rows):
    pivots = {}
    for v in rows:
        for j in sorted(pivots, reverse=True):
            if v >> j & 1:
                v ^= pivots[j]
        if v:
            j = v.bit_length() - 1
            for k in pivots:
                if pivots[k] >> j & 1:
                    pivots[k] ^= v
            pivots[j] = v
    return tuple(pivots[j] for j in sorted(pivots, reverse=True))


def span(rows):
    words = [0]
    for row in rows:
        words += [w ^ row for w in words]
    return words


def perp(rows, n):
    return basis(v for v in range(1 << n)
                 if all((v & w).bit_count() % 2 == 0 for w in rows))


def self_dual(n):
    if n == 0:
        return [()]
    spaces = {((1 << n) - 1,)}
    for dim in range(1, n // 2):
        following = set()
        for rows in spaces:
            old = set(span(rows))
            for v in range(1, 1 << n):
                if v in old or v.bit_count() % 2:
                    continue
                if any((v & w).bit_count() % 2 for w in rows):
                    continue
                following.add(basis(rows + (v,)))
        spaces = following
    return sorted(spaces)


def products(rows):
    return basis(a & b for a in rows for b in rows)


def code_record(rows, n):
    words = span(rows)
    pairs = [w for w in words if w.bit_count() == 2]
    pair_span = basis(pairs)
    expected_pair_dim = n // 2 if len(pair_span) == n // 2 else n // 2 - 4
    assert len(pair_span) == expected_pair_dim
    covered = 0
    for w in pairs:
        assert not (covered & w)
        covered |= w
    remaining = ((1 << n) - 1) ^ covered
    if remaining:
        assert remaining.bit_count() == 8
        residual = [w for w in words if w & covered == 0]
        assert len(residual) == 16
        assert sorted(w.bit_count() for w in residual) == [0] + [4]*14 + [8]
    mask_code = perp(products(rows), n)
    assert len(mask_code) <= n // 2
    if len(mask_code) == n // 2:
        assert len(pairs) == n // 2
    return {"basis": rows, "pair_generators": pairs, "hamming_support": remaining,
            "mask_basis": mask_code, "mask_dimension": len(mask_code)}


def weight_profiles(b, even=True):
    result = []
    for chosen in range(1 << ((1 << b) - 1)):
        weights = [0] + [8 + 8*((chosen >> (s-1)) & 1) for s in range(1, 1 << b)]
        traces = [16 - 2*w for w in weights]
        multiplicities = []
        for x in range(1 << b):
            num = sum((-1 if (s & x).bit_count() % 2 else 1)*traces[s]
                      for s in range(1 << b))
            if num < 0 or num % ((2 if even else 1) << b):
                break
            multiplicities.append(num >> b)
        else:
            assert sum(multiplicities) == 16
            result.append({"weights": weights, "multiplicities": multiplicities})
    return result


def alternating_subspaces():
    edges = list(itertools.combinations(range(4), 2))
    matrices = []
    for code in range(64):
        rows = [0]*4
        for j, (a, b) in enumerate(edges):
            if code >> j & 1:
                rows[a] |= 1 << b
                rows[b] |= 1 << a
        matrices.append(rows)
    records = []
    # Low-pivot reduced row echelon generators for every subspace of F_2^6.
    for q in range(7):
        for pivots in itertools.combinations(range(6), q):
            free = [(i, j) for i, p in enumerate(pivots)
                    for j in range(p+1, 6) if j not in pivots]
            for mask in range(1 << len(free)):
                gens = [1 << p for p in pivots]
                for bit, (i, j) in enumerate(free):
                    if mask >> bit & 1:
                        gens[i] |= 1 << j
                image = basis(row for g in gens for row in matrices[g])
                w = len(image)
                assert w in (0, 2, 3, 4) and q <= w*(w-1)//2
                assert q < 4 or w == 4
                records.append({"basis": gens, "quotient_rank": q,
                                "common_image_basis": image, "common_image_rank": w})
    assert len(records) == 2825
    return {"matrices": matrices, "subspaces": records,
            "zero_norm_half_cut_image_bound": 8,
            "saved_rank_six_relaxation_has_no_violating_lattice_realization": True}


def signed_product(a, b):
    # Images of the standard basis vectors; compose a after b.
    return tuple((1 if x > 0 else -1)*a[abs(x)-1] for x in b)


def permutation_bit(a):
    p = [abs(x) for x in a]
    return sum(p[i] > p[j] for i in range(4) for j in range(i+1, 4)) % 2


def signed_four():
    identity = (1, 2, 3, 4)
    group = [tuple(p[i]*(-1 if signs >> i & 1 else 1) for i in range(4))
             for p in itertools.permutations(range(1, 5)) for signs in range(16)]
    left = [a for a in group if tuple(map(abs, a)) == (2, 1, 3, 4)
            and signed_product(a, a) == identity]
    right = [a for a in group if tuple(map(abs, a)) == (1, 2, 4, 3)
             and signed_product(a, a) == identity]
    cases = []
    for a, b in itertools.product(left, right):
        if signed_product(a, b) != signed_product(b, a):
            continue
        centralizer = [t for t in group
                       if signed_product(a, t) == signed_product(t, a)
                       and signed_product(b, t) == signed_product(t, b)]
        for t in centralizer:
            assert sum(x < 0 for x in t) % 2 == 0
            assert signed_product(t, t) == identity
            # det(t) = (-1)^negative_rank for an involution.
            det_bit = (permutation_bit(t) + sum(x < 0 for x in t)) % 2
            flags = int(abs(t[0]) == 2) + int(abs(t[2]) == 4)
            assert det_bit == flags % 2
        cases.append({"left": a, "right": b, "centralizer": centralizer})
    assert len(cases) == 16
    return cases


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    all_codes = {}
    for n in range(0, 11, 2):
        records = [code_record(rows, n) for rows in self_dual(n)]
        expected = 1
        for i in range(1, n // 2):
            expected *= (1 << i) + 1
        assert len(records) == expected
        all_codes[str(n)] = records
        print(f"self_dual_length={n} count={len(records)}", flush=True)
    hamming = basis([255, 170, 204, 240])
    linear = basis([170, 204, 240])
    even_four = basis(sum(((x & s).bit_count() % 2) << i
                         for i, x in enumerate((1, 2, 4, 7))) for s in (1, 2, 4))
    product_checks = {name: {"basis": rows, "products": products(rows),
                            "annihilator": perp(products(rows), n)}
                      for name, rows, n in (("hamming", hamming, 8),
                                            ("linear_cube", linear, 8),
                                            ("even_four", even_four, 4))}
    assert span(product_checks["hamming"]["annihilator"]) == [0, 255]
    assert not any(w.bit_count() == 2 for w in span(product_checks["linear_cube"]["annihilator"]))
    assert not product_checks["even_four"]["annihilator"]
    profiles = {str(b): weight_profiles(b) for b in (3, 4)}
    assert [len(profiles[str(b)]) for b in (3, 4)] == [8, 15]
    for row in profiles["3"]:
        counts = sorted(v for v in row["multiplicities"] if v)
        assert counts in ([2]*8, [4]*4)
    assert all(sorted(v for v in r["multiplicities"] if v) == [2]*8 for r in profiles["4"])
    general_four = weight_profiles(4, even=False)
    assert len(general_four) == 16
    assert all(sorted(v for v in r["multiplicities"] if v) in ([1]*16, [2]*8)
               for r in general_four)
    rank_rows = []
    for m in (3, 4, 5):
        for n, h, t, q in itertools.product(range(0, 33, 8), range(5), range(m+1), range(m+1)):
            if n < 4*m or 8*h + n > 32 or q+h+t <= m+4:
                continue
            if m == 3:
                assert (n, h, t, q) == (16, 2, 3, 3)
                reason = "self-dual split pairs force three independent labels of length >=24"
            elif m == 4:
                if (n, t) == (16, 4):
                    reason = "H8 triple overlap forces quotient rank <=1"
                elif (n, h, t, q) == (24, 1, 4, 4):
                    reason = "self-dual split pairs or H8, both excluded"
                else:
                    assert (n, h, t, q) == (16, 2, 3, 4)
                    reason = "rank-three profiles; flag pairs; 30 not divisible by 8"
            else:
                if n == 24:
                    reason = "rank-six/rank-eight odd-piece gaps"
                else:
                    assert (n, h, t, q) == (32, 0, 5, 5)
                    reason = "pair quotient; split H8 forbidden; independent labels need length40"
            rank_rows.append({"m": m, "odd_rank": n, "even_factors": h,
                              "odd_label_rank": t, "quotient_rank": q, "exclusion": reason})
    transpositions = [(1 << a) | (1 << b) for a, b in itertools.combinations(range(8), 2)]
    assert all(v ^ w != 255 for v in transpositions for w in transpositions)
    even_det_two_ranks = [n for n in range(1, 33) if n % 8 in (1, 7)]
    assert not any(a+b == 6 for a in even_det_two_ranks for b in even_det_two_ranks)
    pair_overlap = [list(ms) for ms in itertools.product(range(5), repeat=4)
                    if all((ms[i]+ms[j]) % 4 == 0 for i, j in itertools.combinations(range(4), 2))]
    assert [ms for ms in pair_overlap if 2 in ms] == [[2]*4]
    fiber_dimensions = []
    for delta in (4, 5):
        for a in range((delta-1)//2+1):
            d = delta-1-a
            for n in (8, 16, 24):
                left, right = n//2-a, (32-n)//2-d
                if left > 0 and right > 0:
                    assert left+right-1 == 16-delta
                    fiber_dimensions.append({"delta": delta, "a": a, "d": d, "left_rank": n,
                        "left_toral_rank": left, "right_toral_rank": right, "kernel_rank": left+right-1})
    proof = OUT / "cut_certificate.tex"
    data = {"round": 10, "active_tuple": [21, 9, 12, 4], "verdict": "OPEN",
        "full_exclusion": False, "KILL": False, "tuples_closed": 12,
        "status_line": "tuples_closed=12/15", "new_Lean_formalization": False,
        "scope": "Conditional balanced-cut obstruction for delta 3,4,5; no exhaustive cut normal form.",
        "proof_path": str(proof.relative_to(ROOT)),
        "proof_sha256": hashlib.sha256(proof.read_bytes()).hexdigest(),
        "self_dual_codes": all_codes, "product_checks": product_checks,
        "even_weight_profiles": profiles, "signed_rank_four": signed_four(),
        "all_integral_rank_four_profiles": general_four,
        "alternating_four_spaces": alternating_subspaces(),
        "rank_budget_boundaries": rank_rows, "rank_eight_transposition_vectors": transpositions,
        "even_determinant_two_rank_residues": [1, 7], "pair_overlap_solutions": pair_overlap,
        "odd_index_two_fiber_dimensions": fiber_dimensions,
        "equidistant_contradiction": {"quotient_rank": 4, "dimension": 4,
            "nonzero_weight": 2, "weight_sum": 30, "multiplicity_divisor": 8},
        "remaining_active_cases": ["index-two (4,16), both parities",
            "index-four (1,16)/(4,4), without a proved balanced refinement",
            "index-eight (1,4), both parities",
            "index-sixteen (1,1), nonzero projected norm function, both parities"]}
    (OUT / "cut_certificate.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps({"finite_certificate_written": True, "self_dual_codes": sum(map(len, all_codes.values())),
                      "rank_boundaries": len(rank_rows), "status_line": data["status_line"]}))


if __name__ == "__main__":
    main()
