"""Universal local exclusions in the two residual non-elementary-six branches."""
from itertools import product
from pathlib import Path
import hashlib
import json
import sys

import numpy as np
import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_decomp

from lattice_exact import binary_basis, binary_kernel, bits, mask, matrix_json
from round15_local import carrier, system

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round15"


def grams(T, forms):
    T4 = np.array(4*T).astype(np.int64)
    numerator = T4.T @ np.array(forms, dtype=np.int64) @ T4
    assert np.all(numerator % 16 == 0)
    G = numerator//16
    assert np.all(np.diagonal(G, axis1=1, axis2=2) % 2 == 0)
    assert all(len(binary_basis(sum((int(Gi[i, j]) % 2) << j for j in range(len(Gi)))
                               for i in range(len(Gi)))) == len(Gi) for Gi in G)
    return G


def six_four():
    I = sp.eye(8)
    models = []
    for kind in ("uncoupled_I2", "coupled_I2", "coupled_U2"):
        coupled = kind != "uncoupled_I2"
        glue = [sp.Matrix([1]*6+[2*int(coupled), 0])]
        glue += [2*(I[:, 0]+I[:, j]) for j in range(1, 6)]
        glue += [2*(int(coupled)*I[:, 0]+I[:, 6]+I[:, 7])]
        T = hermite_normal_form(sp.Matrix.hstack(4*I, *glue))/4
        forms, units = [], []
        for a in product((1, 3, 5, 7), repeat=6):
            if kind.endswith("I2"):
                for u in (1, 3):
                    v = u if coupled else 4-u
                    if (sum(a)+2*int(coupled)*u) % 8:
                        continue
                    forms.append(np.diag([4*x for x in a]+[2*u, 2*v]))
                    units.append({"a": a, "residual_form": [[u, 0], [0, v]]})
            else:
                for diagonal, off in product((0, 2), (1, 3)):
                    if (sum(a)+2*diagonal) % 8:
                        continue
                    G0 = np.diag([4*x for x in a]+[2*diagonal]*2)
                    G0[6, 7] = G0[7, 6] = 2*off
                    forms.append(G0)
                    units.append({"a": a, "residual_form": [[diagonal, off], [off, diagonal]]})
        G = grams(T, forms)
        images = []
        checks = [192] if kind.endswith("U2") else [v for v in range(1, 256) if v < (v ^ 63)]
        if kind == "coupled_I2":
            checks = [0]+checks
        for check in checks:
            relations = [63]+([check] if check else [])
            B = binary_kernel(relations, 8)
            labels = [sum(((v >> i) & 1) << j for j, v in enumerate(B)) for i in range(8)]
            if len(set(labels[:6])) < 6:
                continue
            signs = [T.inv()*sp.diag(*[-1 if w >> i & 1 else 1 for i in range(8)])*T for w in B]
            F = binary_kernel([mask((S-I)[i, :]) for S in signs for i in range(8)], 8)
            V = np.array(sp.Matrix.hstack(*(bits(v, 8) for v in F))).astype(np.int64)
            polars = (V.T @ G @ V) % 2
            ranks = sorted({len(binary_basis(sum(int(P[i, j]) << j for j in range(len(F)))
                                           for i in range(len(F)))) for P in polars})
            assert len(ranks) == 1
            nu = 4-len(F)+ranks[0]//2
            assert nu == 2
            t = 2 if len(B) == 7 else 0
            assert len(B) == 6 or kind == "coupled_I2"
            images.append({"parity_checks": relations, "image_basis": B,
                           "image_generators": [matrix_json(S) for S in signs],
                           "fixed_residue_basis": F, "fixed_polar_rank": ranks[0], "nu": nu,
                           "additional_independent_determinant_two_signs": t,
                           "all_phase_rank_bound_at_c32": 16+len(B)-nu-t})
        models.append({"kind": kind, "carrier_basis": matrix_json(T),
                       "glue_generators_times_four": [list(map(int, g)) for g in glue],
                       "unit_forms": units, "images": images,
                       "gram_mod_four_sha256": hashlib.sha256((G % 4).astype(np.uint8).tobytes()).hexdigest()})
        print(json.dumps({"six_four_carrier": kind, "forms": len(forms), "images": len(images)}), flush=True)
    result = {"scope": "all residual common-head-dimension-one non-elementary d=6 counterexamples",
              "models": models, "local_ring": "Z localized at 2",
              "all_W1_cases_excluded": True, "carrier_toral_defect": 2,
              "remaining_common_head_dimensions": [3], "KILL": False,
              "coverage_notes": ["six distinct cyclic-four characters consume twelve of fourteen discriminant bits",
                  "the remaining two bits are split cyclic-two factors or one alternating plane; Jordan splitting is invariant under each character sign",
                  "all rank-six subimages of the even six-sign group plus two signs are included, even when residual factors share a character",
                  "uncoupled rank-seven images have a forbidden determinant-two pair; coupled rank-seven images pay two additional toral costs"]}
    (OUT / "non_elementary_d6_W1.json").write_text(json.dumps(result, indent=2)+"\n")


def right_sides(G, signs):
    """Batch the original triangular-cocycle formula with bounded integers."""
    n, b = G.shape[1], len(signs)
    C = np.tril(G, -1).copy()
    for i in range(n):
        C[:, i, i] = G[:, i, i]//2
    S = [np.array(s).astype(np.int64) for s in signs]
    upper = list(__import__("itertools").combinations(range(n), 2))
    vectors = np.concatenate(S, axis=1).T % 2
    features = np.array([[v[i]*v[j] for i, j in upper] for v in vectors], dtype=np.int64)
    evaluations = []
    for Sj in S:
        difference = C-Sj.T @ C @ Sj
        coefficients = np.array([difference[:, i, j] % 2 for i, j in upper]).T
        evaluations.append((coefficients @ features.T) % 2)
    rows = []
    for j in range(b):
        rows += [evaluations[j][:, n*j+l] for l in range(n)]
        for k in range(j):
            rows += [evaluations[k][:, n*j+l] ^ evaluations[j][:, n*k+l] for l in range(n)]
    return np.array(rows, dtype=np.int64).T


def four_four_b8():
    T, glue = carrier(4, 3)
    forms, units = [], []
    for a in product((1, 3, 5, 7), repeat=4):
        for pairs in product((1, 3), repeat=3):
            if (sum(a)+2*sum(pairs)) % 8:
                continue
            b = [v for u in pairs for v in (u, u)]
            forms.append(np.diag([4*x for x in a]+[2*x for x in b]))
            units.append({"a": a, "b": b})
    assert len(forms) == 512
    G = grams(T, forms)
    records = []
    for outer in (7, 21, 15, 23, 31, 63):
        for inner in range(3):
            checks = [15, ((1 << inner)-1) | (outer << 4)]
            B = binary_kernel(checks, 10)
            signs, A = system(T, B)
            D, P, Q = smith_normal_decomp(A, domain=sp.ZZ)
            assert D == P*A*Q
            rank = sum(D[i, i] != 0 for i in range(A.cols))
            assert rank == 70
            rhs = right_sides(G, signs)
            R = np.array(P[rank:, :]).astype(np.int64)
            transformed = (rhs @ R.T) % 2
            assert np.all(np.any(transformed, axis=1))
            relations, rel_lookup, certificates = [], {}, []
            for i, unit in enumerate(units):
                chosen = int(np.flatnonzero(transformed[i])[0])
                if chosen not in rel_lookup:
                    rel_lookup[chosen] = len(relations)
                    rel = [int(v) for v in R[chosen]]
                    assert sp.Matrix([rel])*A == sp.zeros(1, A.cols)
                    relations.append([[j, v] for j, v in enumerate(rel) if v])
                certificates.append({**unit, "relation": rel_lookup[chosen],
                                     "rhs_integer_sum": int(rhs[i] @ R[chosen])})
            records.append({"outer_check": outer, "inner_check_weight": inner,
                            "parity_checks": checks, "image_basis": B,
                            "image_generators": [matrix_json(S) for S in signs],
                            "coefficient_rank": rank, "equation_matrix": matrix_json(A),
                            "integer_left_kernel_relations": relations, "forms": certificates})
            print(json.dumps({"four_four_b8_outer": outer, "inner": inner,
                              "inconsistent_forms": len(certificates), "relations": len(relations)}), flush=True)
    result = {"scope": "all rank-eight images in the remaining common-head-dimension-three non-elementary-six branch, after the independent determinant-two cut",
              "carrier_basis": matrix_json(T), "glue_generators_times_four": [list(map(int, g)) for g in glue],
              "carrier_character_orders": [4]*4+[2]*6,
              "outside_support_pair_profiles": [[2, 1, 0], [1, 1, 1], [2, 2, 0], [2, 1, 1], [2, 2, 1], [2, 2, 2]],
              "images": records, "systems_excluded": 18*512,
              "phase_domain": "arbitrary R/Z phases; integer left-kernel relation contradicts squares and commutators",
              "non_elementary_d6_remaining_b": [6, 7], "non_elementary_d6_remaining_W": [3],
              "all_non_elementary_d6_excluded": False, "KILL": False}
    (OUT / "non_elementary_d6_b8.json").write_text(json.dumps(result, indent=2)+"\n")


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    if len(sys.argv) == 1 or "w1" in sys.argv:
        six_four()
    if len(sys.argv) == 1 or "b8" in sys.argv:
        four_four_b8()


if __name__ == "__main__":
    main()
