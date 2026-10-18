"""Universal local obstruction for the residual non-elementary d=5 shape.

The report proves reduction to six sign images and 256 local forms.
Each saved integer row relation annihilates the full phase coefficient
matrix exactly and evaluates to an odd half on its right side. Thus the
obstruction permits arbitrary phases, not only sign phases.
"""
from itertools import product
from pathlib import Path
import hashlib
import json
import sys

import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_decomp

from lattice_exact import binary_kernel, cocycle, f_coeff, f_eval, integral, matrix_json

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round12"


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    I = sp.eye(8)
    glue = [sp.Matrix([1, 1, 1, 1, 2, 0, 2, 0])]
    glue += [2*(I[:, 0]+I[:, j]) for j in range(1, 4)]
    glue += [2*(I[:, 0]+I[:, 4]+I[:, 5]), 2*(I[:, 0]+I[:, 6]+I[:, 7])]
    T = hermite_normal_form(sp.Matrix.hstack(4*I, *glue))/4
    assert abs(T.det()) == sp.Rational(1, 64)
    forms = []
    for a in product((1, 3, 5, 7), repeat=4):
        for pair_units in product((1, 3), repeat=2):
            b = [pair_units[0]]*2+[pair_units[1]]*2
            if (sum(a)+2*sum(pair_units)) % 8:
                continue
            G = T.T*sp.diag(*[4*x for x in a], *[2*x for x in b])*T
            assert integral(G) and all(G[j, j] % 2 == 0 for j in range(8))
            assert G.det() % 2 == 1
            forms.append((a, b, G))
    assert len(forms) == 256
    images = []
    for support in (3, 4):
        for t in range(3):
            checks = [15, ((1 << t)-1) | (((1 << support)-1) << 4)]
            B = binary_kernel(checks, 8)
            signs = [T.inv()*sp.diag(*[-1 if w >> i & 1 else 1 for i in range(8)])*T for w in B]
            assert len(signs) == 6 and all(integral(S) for S in signs)
            rows = []
            for j, S in enumerate(signs):
                for l in range(8):
                    row = [0]*48
                    row[8*j:8*(j+1)] = list((I+S)[:, l])
                    rows.append(row)
                for k in range(j):
                    for l in range(8):
                        row = [0]*48
                        row[8*j:8*(j+1)] = list((signs[k]-I)[:, l])
                        row[8*k:8*(k+1)] = list((I-S)[:, l])
                        rows.append(row)
            A = sp.Matrix(rows)
            D, P, Q = smith_normal_decomp(A, domain=sp.ZZ)
            assert D == P*A*Q
            rank = sum(D[i, i] != 0 for i in range(48))
            assert rank == 40
            relations, relation_index, records = [], {}, []
            for a, b, G in forms:
                C = cocycle(G)
                fs = [f_coeff(C, S) for S in signs]
                rhs = []
                for j, S in enumerate(signs):
                    rhs += [f_eval(fs[j], S[:, l]) for l in range(8)]
                    for k in range(j):
                        rhs += [f_eval(fs[k], S[:, l]) ^ f_eval(fs[j], signs[k][:, l]) for l in range(8)]
                transformed = P*sp.Matrix(rhs)
                index = next(i for i in range(rank, len(rhs)) if transformed[i] % 2)
                relation = tuple(map(int, P.row(index)))
                assert sp.Matrix([relation])*A == sp.zeros(1, 48)
                if relation not in relation_index:
                    relation_index[relation] = len(relations)
                    relations.append([[i, x] for i, x in enumerate(relation) if x])
                records.append({"cyclic_four_units": a, "cyclic_two_units": b,
                    "relation": relation_index[relation], "rhs_bits": rhs,
                    "rhs_integer_sum": int(transformed[index]), "section_status": "INFEASIBLE"})
            images.append({"outside_relation_support": support, "inside_relation_support": t,
                "parity_checks": checks, "image_basis": B,
                "image_generators": [matrix_json(S) for S in signs],
                "equation_matrix": matrix_json(A), "coefficient_rank": rank,
                "integer_left_kernel_relations": relations, "forms": records})
            print(json.dumps({"support": support, "inside": t, "forms_excluded": len(records),
                              "integer_relations": len(relations)}), flush=True)
    certificate = {"scope": "all residual non-elementary d=5 rank-32 boundary shapes from round 11",
        "local_ring": "integers localized at 2; odd denominators are units",
        "carrier_basis": matrix_json(T), "glue_generators_times_four": [list(map(int, v)) for v in glue],
        "carrier_character_orders": [4]*4+[2]*4,
        "forms_per_image": 256, "image_models": 6, "inconsistent_full_phase_systems": 1536,
        "variables_per_system": 48, "equations_per_system": 168,
        "phase_domain": "arbitrary R/Z phases; exact integer relation gives 0=1/2 mod Z",
        "images": images, "all_non_elementary_d5_excluded_at_c32": True,
        "mathematical_dependencies": ["round-11 signed-module boundary classification",
            "exclusion of determinant-two unimodular pairs by strict peeling or P1 absorption",
            "even Jordan splitting over the localization at 2; proved in the report"],
        "rank32_settled": False, "KILL": False}
    (OUT / "non_elementary_d5.json").write_text(json.dumps(certificate, indent=2)+"\n")


if __name__ == "__main__":
    main()
