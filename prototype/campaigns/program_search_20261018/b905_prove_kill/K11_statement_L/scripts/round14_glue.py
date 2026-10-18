"""Pairing, deletion, and fixed-toral certificates at non-elementary d=6.

The input is the exhaustive round-13 head audit. This adds necessary
discriminant isotropy; it does not identify head feasibility with an action.
"""
from collections import Counter
from itertools import product
from pathlib import Path
import json
import sys

import numpy as np
import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form

from lattice_exact import (all_subspaces, binary_basis, binary_kernel,
    binary_span, bits, integral, mask, matrix_json)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round14"


def write(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2) + "\n")


def pairing_failure(heads, R, W=()):
    """Find a,b annihilating R,W with sum (a.v)(b.v)=1."""
    for a in binary_span(binary_kernel(R, 6)):
        for b in binary_span(binary_kernel(W, 6)):
            if sum(((a & v).bit_count() % 2) * ((b & v).bit_count() % 2)
                   for v in heads) % 2:
                return [a, b]
    return None


def signed_reduction():
    data = json.loads((ROOT / "results/round13/non_elementary_d6_heads.json").read_text())
    records, tally = [], Counter()
    for index, rec in enumerate(data["survivors"]):
        e, W = rec["double_rank"], rec["common_order_two_head_basis"]
        active = rec["active_characters"]
        R = data["double_relations"][rec["relations"]]
        if e == 3:
            continue  # Already excluded with explicit pairing witnesses in round 13.
        out = {"input_survivor": index, "double_rank": e, "common_head_dimension": len(W)}
        if e == 1:
            # The quotient heads are all points of an affine hyperplane.
            Q = []
            for c in active:
                v = next(v for v in rec["heads"][str(c)] if v not in binary_span(R))
                for w in binary_basis(W):
                    if v >> (w.bit_length()-1) & 1:
                        v ^= w
                Q.append(v)
            assert len(set(Q)) == 2**(5-len(W))
            assert len(binary_basis(Q)) == 6-len(W)
            a = binary_kernel(R, 6)[0]
            assert all((a & v).bit_count() % 2 for v in Q)
            assert not any((a & v).bit_count() % 2 for v in W)
            # Every active block costs >=2 bits, so at most seven can occur.
            if len(W) in (0, 2):
                if len(W) == 2:
                    assert len(Q) == 8
                    assert not __import__("functools").reduce(int.__xor__, Q, 0)
                out.update(status="EXCLUDED_BY_PAIRING_AND_ORDER", quotient_heads=Q,
                           generic_parity=a, active_block_budget=7)
            else:
                assert len(W) in (1, 3)
                out.update(status="OPEN", image_rank_bound=7 if len(W) == 1 else 8,
                           necessary_active_blocks=6 if len(W) == 1 else 4)
        elif W:
            assert len(W) == 1 and len(active) == 6
            heads = [next(v for v in rec["heads"][str(c)] if v not in binary_span(R)) for c in active]
            assert all(len(binary_basis([*W, *heads[:j], *heads[j+1:]])) == 6 for j in range(6))
            assert all(len(binary_basis([*W, *[v for k, v in enumerate(heads) if k not in (i, j)]])) < 6
                       for i in range(6) for j in range(i))
            witness = pairing_failure(heads, R, W)
            assert witness is not None
            out.update(status="EXCLUDED_BY_PAIRING", heads=heads, pairing_witness=witness)
        else:
            options = []
            for c in active:
                full = rec["heads"][str(c)]
                words = binary_span(full)
                assert len(full) in (1, 2)
                options.append([tuple(words[v] for v in basis) for basis in all_subspaces(len(full))])
            admitted = []
            for choice in product(*options):
                cost = sum(map(len, choice))
                if cost > 8:
                    continue
                selected = [j for j, U in enumerate(choice) if U]
                if not selected or any(len(binary_basis(v for k, U in enumerate(choice) if k != j for v in U)) < 6
                                       for j in selected):
                    continue
                ar = len(binary_basis(active[j] ^ active[selected[0]] for j in selected))
                bound = ar+1+16-2*cost
                row = {"head_subspaces": choice, "cyclic_four_rank_sum": cost,
                       "active_affine_rank": ar, "image_rank_bound": bound}
                if bound <= 5:
                    row["status"] = "SMALL_IMAGE"
                else:
                    assert all(len(choice[j]) == 1 for j in selected)
                    heads = [choice[j][0] for j in selected]
                    witness = pairing_failure(heads, R)
                    if witness:
                        row.update(status="PAIRING_CONTRADICTION", pairing_witness=witness)
                    else:
                        assert cost == len(selected) == 8 and bound == 6
                        # All sixteen discriminant bits are used by eight Z/4 blocks.
                        # The relation code is also the parity image of H.
                        Hrows = [sum(((heads[j] >> i) & 1) << j for j in range(8)) for i in range(6)]
                        C = binary_kernel(Hrows, 8)
                        assert len(C) == 2
                        assert all(not (x & y).bit_count() % 2 for x in C for y in C)
                        square = binary_basis(x & y for x in C for y in C)
                        assert len(square) == 2
                        words = [v for v in binary_span(C) if v]
                        assert sorted(v.bit_count() for v in words) == [4, 4, 8]
                        row.update(status="TWO_TETRADS_TORAL_BOUND", residue_code=C,
                                   toral_defect_at_least=2, rank32_total_rank_bound=20)
                admitted.append(row)
            assert admitted
            out.update(status="EXCLUDED_AT_C32", admitted_head_models=admitted)
        tally[e, len(W), out["status"]] += 1
        records.append(out)
        if len(records) % 4000 == 0:
            print(json.dumps({"signed_records_checked": len(records)}), flush=True)
    result = {"scope": "all round-13 d=6 non-elementary head survivors except the already excluded double-rank-three cases",
              "records": records, "tally": [[*key, n] for key, n in sorted(tally.items())],
              "pairing_rule": "on heads modulo W, sum_i (a.v_i)(b.v_i)=0 for a in R-perp and b in W-perp whenever each active block has one cyclic-four factor",
              "non_elementary_group_excluded_at_c32": [4, 4, 2, 2, 2, 2],
              "remaining_group_at_c32": [4, 2, 2, 2, 2, 2],
              "remaining_common_head_dimensions": [1, 3],
              "remaining_image_rank_range": [6, 8], "KILL": False}
    write("non_elementary_d6_reduction.json", result)
    print(json.dumps({"signed_reduction": result["tally"]}), flush=True)


def two_tetrads():
    I = sp.eye(8)
    images = [3, 5, 9, 48, 80, 255]
    records = []
    for coupling in (0, 1):
        glue = [sp.Matrix([1, 1, 1, 1, 2*coupling, 0, 0, 0]),
                sp.Matrix([2*coupling, 0, 0, 0, 1, 1, 1, 1])]
        glue += [2*(I[:, start]+I[:, start+j]) for start in (0, 4) for j in range(1, 4)]
        T = hermite_normal_form(sp.Matrix.hstack(4*I, *glue))/4
        signs = [T.inv()*sp.diag(*[-1 if w >> i & 1 else 1 for i in range(8)])*T for w in images]
        assert all(integral(S) for S in signs)
        F = binary_kernel([mask((S-I)[j, :]) for S in signs for j in range(8)], 8)
        assert len(F) == 2
        V = sp.Matrix.hstack(*(bits(v, 8) for v in F))
        allowed = [a for a in product((1, 3, 5, 7), repeat=4) if sum(a) % 8 == 4*coupling]
        assert len(allowed) == 64
        T4 = np.array(4*T).astype(np.int64)
        Vn = np.array(V).astype(np.int64)
        for a, b in product(allowed, repeat=2):
            numerator = T4.T @ np.diag(a+b) @ T4
            assert np.all(numerator % 4 == 0)
            G = numerator//4
            assert np.all(np.diag(G) % 2 == 0)
            assert len(binary_basis(sum((int(G[i, j]) % 2) << j for j in range(8)) for i in range(8))) == 8
            assert np.all((Vn.T @ G @ Vn) % 2 == 0)
        records.append({"coupling": coupling, "carrier_basis": matrix_json(T),
                        "glue_generators_times_four": [list(map(int, v)) for v in glue],
                        "sign_words": images, "image_generators": [matrix_json(S) for S in signs],
                        "fixed_residue_basis": F, "fixed_dimension": 2,
                        "fixed_polar_rank": 0, "allowed_unit_tetrads": allowed,
                        "quadratic_unit_forms_checked": len(allowed)**2,
                        "unrestricted_positive_rank_toral_bound": "k<=c/2-2",
                        "rank32_bound": 20})
    write("two_tetrad_carriers.json", {"scope": "every realization of the surviving eight-cyclic-four, b=6 shape",
          "local_ring": "integers localized at 2", "models": records,
          "forms_checked": 8192, "all_phases_excluded_at_rank21": True, "KILL": False})
    print(json.dumps({"two_tetrad_carriers": 2, "unit_forms_checked": 8192, "rank_bound": 20}), flush=True)


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    two_tetrads()
    signed_reduction()


if __name__ == "__main__":
    main()
