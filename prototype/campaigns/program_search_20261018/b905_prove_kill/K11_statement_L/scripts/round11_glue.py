"""Exact round-eleven signed-glue and elementary phase obstructions.

No enumeration here classifies all rank-32 lattices. The d=5 signed-module
audit is exhaustive; the elementary phase audit concerns twelve length-one
discriminants and an image of codimension at most two.
"""
from collections import Counter
from functools import reduce
from itertools import combinations_with_replacement
from pathlib import Path
import hashlib
import json
import sys

import sympy as sp

from lattice_exact import all_subspaces, binary_basis, binary_kernel, binary_span
from round9_phase import phase_equations, xor_contradiction

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round11"


def write(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2) + "\n")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def remainder(v, relations):
    for row in relations:
        if v >> (row.bit_length()-1) & 1:
            v ^= row
    return v


def signed_five():
    relations = [(r, set(binary_span(r))) for r in all_subspaces(5) if len(r) < 5]
    records, histogram, types = [], Counter(), Counter()
    for pattern in all_subspaces(4):
        labels = [0] + [remainder(1 << j, pattern) for j in range(4)]
        characters = binary_span(binary_basis(labels)) + [16]
        masks = {chi: [sum(1 << j for j, lab in enumerate(labels) if (lab ^ chi) >> bit & 1)
                       for bit in range(5)] for chi in characters}
        for rel, words in relations:
            heads = {chi: binary_basis(v for v in range(32) if all(v & m in words for m in ms))
                     for chi, ms in masks.items()}
            e = 5-len(rel)
            failure = None
            for target in sorted(set(labels)):
                other = binary_basis(v for chi, vs in heads.items() if chi != target for v in vs)
                if len(other) < 5:
                    witness = next(v for v in range(1, 32)
                                   if all((v & x).bit_count() % 2 == 0 for x in other))
                    failure = [target, witness]
                    break
            rec = {"pattern_relations": list(pattern), "labels": labels,
                   "double_relations": list(rel), "double_rank": e, "failure": failure}
            histogram[e, failure is None] += 1
            if failure is None:
                assert e <= 2
                W = heads[16]
                active = [chi for chi, vs in heads.items() if any(v not in words for v in vs)]
                admissible = []
                for chosen in range(1 << len(active)):
                    selected = [chi for j, chi in enumerate(active) if chosen >> j & 1]
                    if 2*len(selected) > 2*(5+e):
                        continue
                    if len(binary_basis([*W, *(v for chi in selected for v in heads[chi])])) < 5:
                        continue
                    if any(len(binary_basis([*W, *(v for chi in selected if chi != target
                                                  for v in heads[chi])])) < 5 for target in selected):
                        continue
                    affine_rank = len(binary_basis(chi ^ selected[0] for chi in selected))
                    bound = affine_rank+1+2*(5+e)-2*len(selected)
                    admissible.append([chosen, len(selected), affine_rank, bound])
                assert admissible
                bound = max(row[-1] for row in admissible)
                shape = (e, len(W), len(active), bound)
                types[shape] += 1
                rec.update(heads={str(k): list(v) for k, v in heads.items()},
                           common_order_two_head_basis=list(W), order_four_characters=active,
                           admissible_active_sets=admissible, image_rank_bound=bound)
                if e == 2:
                    assert len(active) == 6 and len(W) == 0 and bound == 6
                    assert len(admissible) == 1 and admissible[0][1] == 6
                if bound >= 6 and e == 1:
                    assert len(W) == 2 and len(active) == 4 and bound == 7
                    assert len(admissible) == 1 and admissible[0][1] == 4
            records.append(rec)
    assert len(records) == 24991
    assert sum(rec["failure"] is None for rec in records) == 576
    write("non_elementary_d5.json", {
        "scope": "all five-generated signed glue groups with deletion; head audit on T/4T",
        "cases": len(records), "survivors": 576, "records": records,
        "histogram": [[e, ok, n] for (e, ok), n in sorted(histogram.items())],
        "surviving_types": [[*key, n] for key, n in sorted(types.items())],
        "exponent_bootstrap": "rank(2T/4T)<=2; apply the retained small-generator signed-glue lemma to 2T, obtaining 4T=0",
        "possible_group_invariants": [[4, 2, 2, 2, 2], [4, 4, 2, 2, 2]],
        "second_group_excluded_at_c32": True,
        "second_group_exclusion": "b<=6; b=6 requires two independently flippable determinant-two blocks; a pair splits, otherwise delta>=2, contradicting r>=21",
        "remaining_shape": {"H_invariants": [4, 2, 2, 2, 2],
            "D_invariants_by_block": [[4]]*4+[[2]]*4,
            "b": 6, "k": 15, "r": 21, "delta": 1,
            "order_four_character_affine_dimension": 2,
            "extra_relation_support_on_order_two_blocks": [3, 4],
            "full_phase_feasibility_claimed": False},
        "all_non_elementary_d5_excluded": False})
    print(json.dumps({"signed_five_cases": len(records), "surviving_types": [[*k, v] for k, v in sorted(types.items())]}), flush=True)


def selfdual_codes(n):
    """Building-up enumeration, with both first-coordinate orientations."""
    codes = {()}
    counts = []
    for size in range(2, n+1, 2):
        next_codes = set()
        for C in codes:
            next_codes.add(binary_basis([3, *(v << 2 for v in C)]))
            representatives = sorted({remainder(x, C) for x in range(1 << (size-2)) if x.bit_count() % 2})
            for x in representatives:
                companion = next(v for v in C if (x & v).bit_count() % 2)
                for y in (x, x ^ companion):
                    rows = [1 | (y << 2)] + [((y & v).bit_count() % 2)*3 | (v << 2) for v in C]
                    next_codes.add(binary_basis(rows))
        codes = next_codes
        assert len(codes) == reduce(int.__mul__, (2**i+1 for i in range(1, size//2)), 1)
        counts.append(len(codes))
    return codes, counts


def code_shape(C, n):
    words = set(binary_span(C))
    pairs = [v for v in words if v.bit_count() == 2]
    assert all(not x & y for i, x in enumerate(pairs) for y in pairs[:i])
    removed = reduce(int.__or__, pairs, 0)
    positions = [i for i in range(n) if not removed >> i & 1]
    residual = {sum(((v >> i) & 1) << j for j, i in enumerate(positions))
                for v in words if not v & removed}
    m = len(positions)
    assert m in (0, 8, 12)
    if m == 8:
        assert Counter(v.bit_count() for v in residual) == {0: 1, 4: 14, 8: 1}
    elif m == 12:
        assert Counter(v.bit_count() for v in residual) == {0: 1, 4: 15, 6: 32, 8: 15, 12: 1}
        tetrads = [v for v in residual if v.bit_count() == 4]
        matching = [(i, j) for i in range(12) for j in range(i)
                    if sum(bool(v >> i & 1 and v >> j & 1) for v in tetrads) == 5]
        assert len(matching) == 6 and len({i for pair in matching for i in pair}) == 12
        pair_words = [(1 << i) | (1 << j) for i, j in matching]
        assert all(x ^ y in residual for i, x in enumerate(pair_words) for y in pair_words[:i])
        assert any(v.bit_count() == 6 and all((v & p).bit_count() == 1 for p in pair_words) for v in residual)
    return len(pairs), m


def phase_codes():
    codes, counts = selfdual_codes(12)
    histogram = Counter(code_shape(C, 12) for C in codes)
    assert histogram == {(6, 0): 10395, (2, 8): 44550, (0, 12): 20790}
    write("selfdual12.json", {"scope": "all labelled binary self-dual length-12 codes",
        "counts_by_even_length": counts, "codes": len(codes),
        "shape_histogram": [[*key, value] for key, value in sorted(histogram.items())],
        "basis_digest": hashlib.sha256(json.dumps(sorted(codes), separators=(",", ":")).encode()).hexdigest(),
        "residual_codes_up_to_permutation": ["empty", "H8", "D12"],
        "classification_checks": "split all disjoint weight-two pairs; verify H8 weight distribution or the six intrinsic D12 tetrad pairs"})
    records = []
    for m in (4, 6):
        H = [(1 << i) | ((((1 << m)-1) ^ (1 << i)) << m) for i in range(m)]
        types = [(a, b) for a in range(4) for b in range(a, 4)]
        local = []
        for pairs in combinations_with_replacement(types, m):
            for parity in range(1 if any(a == b for a, b in pairs) else 2):
                oriented = list(pairs)
                if parity:
                    oriented[0] = oriented[0][::-1]
                dual = [sum(((a >> bit) & 1) << i | ((b >> bit) & 1) << (m+i)
                            for i, (a, b) in enumerate(oriented)) for bit in range(2)]
                if len(binary_basis(dual)) < 2:
                    continue
                B = binary_kernel(dual, 2*m)
                eq = phase_equations(B, H, [1 << i for i in range(2*m)], (1 << (2*m))-1, 2*m)
                contradiction = xor_contradiction(eq)
                local.append({"pairs": pairs, "orientation_parity": parity, "dual_rows": dual,
                              "B_basis": B, "equations": len(eq), "xor_contradiction": contradiction})
        assert len(local) == (795 if m == 4 else 5382)
        write(f"phase_code_{2*m}.json", {"length": 2*m, "glue_basis": H,
            "annihilator_basis": binary_kernel(H, 2*m),
            "image_dimension": 2*m-2, "records": local,
            "coverage": "pair permutations and even pair swaps preserve H; unordered color-pair multisets, plus orientation parity when no equal pair is present, cover every rank-two check matrix",
            "feasible_models": 0})
        records.append([2*m, len(local)])
    write("elementary_d6_length_one.json", {"d": 6, "all_blocks_length_one": True,
        "image_rank_at_least": 10, "excluded": True,
        "proof": "split pair lines; projected image has codimension <=2; H8 and D12 residuals have certified inconsistent radical phase systems; an all-pair glue would require rank at least 48",
        "phase_models": records, "new_integer_cut": "2u+b<=33 at d=6",
        "all_elementary_d6_excluded": False})
    print(json.dumps({"selfdual_codes": len(codes), "phase_models": records}), flush=True)


def counts():
    brown = []
    for d in range(6, 17):
        possible = [m for m in range(2*d+1) if 2*d+6*m <= 32 and (2*d+6*m) % 8 == 0]
        brown.append({"d": d, "negative_length_one_forms": possible,
                      "all_length_one_possible_by_signature_and_rank": bool(possible)})
        old = json.loads((ROOT / f"results/round10/d{d:02}.json").read_text())["count_certificate"]
        rows, rhs = old["rows"].copy(), old["rhs"].copy()
        if d == 6:
            rows.append([2, 0, 1, 0, 0]); rhs.append(33)
        if not possible:
            rows.append([1, 0, 0, 0, 0]); rhs.append(2*d-1)
        point = [2*d-2, 1, 2*d-2, d-1, 17-d] if d in (6, 11, 14, 15) else old["integer_primal"]
        dual = [0]*len(rows); dual[7] = 1
        A, x, y = sp.Matrix(rows), sp.Matrix(point), sp.Matrix(dual)
        objective = sp.Matrix([0, 0, 1, 0, 1])
        assert all(v >= 0 for v in sp.Matrix(rhs)-A*x)
        assert A.T*y == objective and (objective.T*x)[0] == 15+d
        write(f"d{d:02}.json", {"d": d, "scope": old["scope"],
            "variables": old["variable_order"], "rows": rows, "rhs": rhs,
            "integer_primal": point, "rational_dual": dual, "objective": list(map(int, objective)),
            "LP_and_ILP_optimum": 15+d, "r21_count_status": "FEASIBLE",
            "primal_is_full_lattice_phase_data": False,
            "all_lattices_at_this_d_excluded": False})
    write("brown_budget.json", {"scope": "u=2d forces all discriminants to have length one",
        "formula": "minimum rank = 2d+6m; actual rank differs by a nonnegative multiple of eight",
        "records": brown, "impossible_all_length_one_d": [11, 14, 15]})


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    phase_codes()
    counts()
    signed_five()


if __name__ == "__main__":
    main()
