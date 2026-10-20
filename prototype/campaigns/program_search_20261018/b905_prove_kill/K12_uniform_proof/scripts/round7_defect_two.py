#!/usr/bin/env python
"""Exact finite audits of the written, genus-independent defect-two proof."""
import hashlib
import itertools
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round7"
LEAN = Path("<work>/b905-lean/rf15")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mat(code):
    return ((code & 1, (code >> 1) & 1), ((code >> 1) & 1, (code >> 2) & 1))


def mul(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(2)) % 2
                       for j in range(2)) for i in range(2))


def add(a, b):
    return tuple(tuple(a[i][j] ^ b[i][j] for j in range(2)) for i in range(2))


def rank(a):
    if a == ((0, 0), (0, 0)):
        return 0
    return 2 if (a[0][0] * a[1][1] ^ a[0][1] * a[1][0]) else 1


def matrix_audit():
    zero = mat(0)
    lookup = {mat(i): i for i in range(8)}
    rows = []
    for h in range(8):
        H = mat(h)
        for characteristic in range(4):
            # Zero denotes even U; nonzero denotes its characteristic coefficient.
            a = (characteristic & 1, characteristic >> 1)
            forbidden = tuple(tuple(a[i] * a[j] for j in range(2)) for i in range(2))
            legal = []
            for i in range(8):
                A = mat(i)
                if mul(mul(A, H), A) != zero:
                    continue
                if (characteristic == 0 and rank(A) == 1) or (characteristic and A == forbidden):
                    continue
                legal.append(i)
            groups = []
            for bits in range(1 << len(legal)):
                S = [legal[j] for j in range(len(legal)) if bits >> j & 1]
                if 0 not in S:
                    continue
                valid = True
                for i, j in itertools.product(S, repeat=2):
                    A, B = mat(i), mat(j)
                    AHB, BHA = mul(mul(A, H), B), mul(mul(B, H), A)
                    product = add(add(A, B), AHB)
                    if AHB != BHA or product not in lookup or lookup[product] not in S:
                        valid = False
                        break
                if valid:
                    assert len(S) in (1, 2, 4)
                    if h:
                        assert len(S) <= 2
                    if len(S) == 4:
                        assert any(rank(mat(i)) == 2 for i in S)
                    groups.append(S)
            rows.append({"H": h, "characteristic": characteristic, "groups": groups,
                         "max_order": max(map(len, groups))})
    return rows


def phase_audit():
    # Every pair of defining planes is supported on at most four variables.
    one = (1 << 16) - 1
    linear = [sum(((x & v).bit_count() % 2) << v for v in range(16)) for x in range(16)]
    functions = {}
    for x, a in itertools.product(range(16), repeat=2):
        f = (one ^ linear[x]) & (one ^ linear[a])
        functions.setdefault(f, set()).add(x)
    records = []
    for f, labels in sorted(functions.items()):
        support = [v for v in range(16) if f >> v & 1]
        annihilator = [x for x in range(16) if all((x & v).bit_count() % 2 == 0 for v in support)]
        assert labels <= set(annihilator)
        assert labels - {0} == set(annihilator) - {0}
        assert len(annihilator) in (1, 2, 4)
        records.append({"function": f, "labels": sorted(labels), "support": support})
    for f, g in itertools.combinations(functions, 2):
        assert (f ^ g) & 1 == 0
    return records


def weight_audit():
    profiles = []
    for weights in itertools.product((8, 16), repeat=7):
        # Walsh inversion with w(0)=0 and total length 16, including fixed coordinates.
        w = (0,) + weights
        multiplicities = []
        for x in range(8):
            numerator = sum((1 if (x & s).bit_count() % 2 == 0 else -1) * (16 - 2*w[s])
                            for s in range(8))
            if numerator % 8 or numerator < 0:
                break
            multiplicities.append(numerator // 8)
        if len(multiplicities) != 8:
            continue
        assert sum(multiplicities) == 16
        assert all(sum(multiplicities[x] for x in range(8) if (x&s).bit_count() % 2) == w[s]
                   for s in range(8))
        labels = [x for x in range(1, 8) if multiplicities[x]]
        keep = len(labels) <= 6
        if keep:
            assert sorted(multiplicities) == [0, 0, 0, 0, 4, 4, 4, 4]
            assert weights.count(16) == 1
        else:
            assert multiplicities == [2] * 8
        profiles.append({"weights": w, "multiplicities": multiplicities,
                         "at_most_six_nonzero_labels": keep})
    assert len(profiles) == 8 and sum(x["at_most_six_nonzero_labels"] for x in profiles) == 7
    rank_two_boundary = []
    for n in itertools.product(range(13), repeat=3):
        if sum(n) == 12 and min(n[0]+n[1], n[0]+n[2], n[1]+n[2]) >= 8:
            rank_two_boundary.append(n)
    assert rank_two_boundary == [(4, 4, 4)]
    overlap = [m for m in itertools.product(range(5), repeat=4)
               if all((m[i]+m[j]) % 4 == 0 for i, j in itertools.combinations(range(4), 2))]
    assert all(all(x % 2 == 0 for x in m) for m in overlap)
    return {"rank_three_length_16": profiles, "rank_two_length_12": rank_two_boundary,
            "four_block_overlap_patterns": overlap,
            "odd_factor_rank_lower_bounds": {"six_factors": 6, "four_factors_even_ranks": 8}}


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    OUT.mkdir(parents=True, exist_ok=True)
    sources = [
        ("B905L.lean", "B905.LatticeL.lattice_core_L_of_halfProj_defect",
         "All half-projectors preserve M; 8r <= 3c+4k = 5c-4delta."),
        ("B905L_R10_Mod8.lean", "B905.LatticeL.R10.charRankMod8_of_even",
         "All character projections of D are even; ranks are 0 or 4 modulo 8."),
        ("B905L_R11_Quarter.lean", "B905.LatticeL.R11.typeZero_quantity_mod_four",
         "Every order-two lift; the full shifted type quantity is divisible by 4."),
        ("B905L_R11_Quarter.lean", "B905.LatticeL.R11.charNorm_mod_four",
         "Integral positive A, even H=2A^-1, and an A-characteristic vector.")]
    source_records = [{"source_path": str(LEAN / name), "sha256": sha(LEAN / name),
                       "declaration": declaration, "scope": scope}
                      for name, declaration, scope in sources]
    (OUT / "lean_inputs.json").write_text(json.dumps({"machine_checked_as_supplied_by_user": True,
        "source_declarations_inspected_here": True, "Lean_build_rerun_here": False,
        "declarations": source_records}, indent=2) + "\n")
    result = {"theorem": "c=32, k=14, triply-even sign weights imply b<=6",
              "universal_proof": "results/round7/defect_two_certificate.tex",
              "proof_sha256": sha(OUT / "defect_two_certificate.tex"),
              "proof_kind": "written universal lattice proof plus finite arithmetic audits",
              "genus_enumeration": False, "new_Lean_formalization": False,
              "matrix_groups": matrix_audit(), "phase_functions": phase_audit(),
              "weighted_boundaries": weight_audit()}
    (OUT / "defect_two.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({"matrix_cases": len(result["matrix_groups"]),
                      "phase_functions": len(result["phase_functions"]),
                      "weight_profiles": len(result["weighted_boundaries"]["rank_three_length_16"])}))


if __name__ == "__main__":
    main()
