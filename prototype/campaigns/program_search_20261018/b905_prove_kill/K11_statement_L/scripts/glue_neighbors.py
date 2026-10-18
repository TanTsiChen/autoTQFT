"""Exact character glue and toral 2-neighbours; no unproved transport step.

All matrices use columns. A neighbour basis is rational in the original
Euclidean space, and its Gram matrix is checked even unimodular.
"""
from collections import Counter
from pathlib import Path
import json
import sys
import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form, smith_normal_form
from lattice_exact import (assert_even_unimodular, binary_basis, binary_kernel,
    binary_span, bits, integral, integer_kernel, mask, matrix_json,
    preimage_basis)

ROOT = Path(__file__).resolve().parents[1]


def invariants(T):
    assert integral(T) and T.rows == T.cols and T.det() != 0
    D = smith_normal_form(T, domain=sp.ZZ)
    values = [abs(int(D[i, i])) for i in range(T.rows) if abs(D[i, i]) != 1]
    assert all(x > 1 and x & (x - 1) == 0 for x in values)
    return values


def character_glue(G, generators):
    """Saturated simultaneous eigensublattices, with exact index identity."""
    n = G.rows
    parts = [(0, sp.eye(n))]
    for j, S in enumerate(generators):
        assert integral(S) and S.T * G * S == G and S * S == sp.eye(n)
        assert all(S * T == T * S for T in generators[:j])
        new = []
        for chi, U in parts:
            for bit in [0, 1]:
                V = U * integer_kernel((S - (-1)**bit * sp.eye(n)) * U)
                if V.cols:
                    new.append((chi | (bit << j), V))
        parts = new
    T = sp.Matrix.hstack(*(U for _, U in parts))
    ds = [int((U.T * G * U).det()) for _, U in parts]
    index = abs(int(T.det()))
    assert sp.prod(ds) == G.det() * index**2
    for j, (_, U) in enumerate(parts):
        for _, V in parts[:j]:
            assert U.T * G * V == sp.zeros(U.cols, V.cols)
    return {"basis": matrix_json(T), "index": index,
            "invariant_factors": invariants(T),
            "components": [{"character": chi, "rank": U.cols,
                            "determinant": d} for (chi, U), d in zip(parts, ds)]}


def two_neighbor(G, v):
    """Unique other even unimodular overlattice of ker((v,-) mod 2).

    Input v is a nonzero singular residue in L/2L. Its lift is adjusted
    by 2e_j when necessary to make its norm divisible by eight.
    """
    n = G.rows
    v = sp.Matrix(v)
    assert mask(v) and (v.T * G * v)[0] % 4 == 0
    row = mask(G * v)
    assert row
    D = preimage_basis(binary_kernel([row], n), n)
    assert abs(D.det()) == 2
    if (v.T * G * v)[0] % 8:
        j = next(j for j in range(n) if (row >> j) & 1)
        v += 2 * sp.eye(n)[:, j]
    assert (v.T * G * v)[0] % 8 == 0
    T = hermite_normal_form(sp.Matrix.hstack(2 * D, v)) / 2
    H = T.T * G * T
    assert abs(T.det()) == 1 and not integral(T)
    assert_even_unimodular(H)
    assert integral(T.inv() * D) and abs((T.inv() * D).det()) == 2
    return T, H, D, v


def section_equations(G, generators):
    """All square/commutator equations for sign lifts, as binary rows."""
    from lattice_exact import cocycle, f_coeff, f_eval
    n = G.rows
    C = cocycle(G)
    eqs = []
    for i, S in enumerate(generators):
        fc = f_coeff(C, S)
        for j in range(n):
            eqs.append((mask((sp.eye(n) + S)[:, j]) << (i*n),
                        f_eval(fc, S[:, j])))
        for h, T in enumerate(generators[:i]):
            ft = f_coeff(C, T)
            for j in range(n):
                row = ((mask((T-sp.eye(n))[:, j]) << (i*n)) ^
                       (mask((S-sp.eye(n))[:, j]) << (h*n)))
                eqs.append((row, f_eval(fc, T[:, j]) ^ f_eval(ft, S[:, j])))
    return eqs


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    records = []
    for name in ["E8_1", "E8_2", "E8_3", "D16plus", "D24plus", "BW32"]:
        d = json.loads((ROOT / f"results/{name}.json").read_text())
        G = sp.Matrix(d["gram"])
        gens = [sp.Matrix(S) for S in d["lattice_image_generators"]]
        M = sp.Matrix(d["bridge"]["M_basis"])
        records.append({"name": name, "c": G.rows, "k": d["k"], "b": d["b"],
                        "L_glue": character_glue(G, gens),
                        "N_glue": character_glue(M.T*G*M/2,
                                                [M.inv()*S*M for S in gens])})
        print("glue", name, records[-1]["L_glue"]["invariant_factors"], flush=True)
    e8 = json.loads((ROOT / "results/e8_exhaustive.json").read_text())
    w = e8["reflection"]["sharp_nonmaximal_toral_witness"]
    G, M = sp.Matrix(w["gram"]), sp.Matrix(w["M_basis"])
    gens = [sp.Matrix(w["images"][i]["matrix"]) for i in [1, 2]]
    Lg = character_glue(G, gens)
    Ng = character_glue(M.T*G*M/2, [M.inv()*S*M for S in gens])
    assert Lg["invariant_factors"] == Ng["invariant_factors"] == [2]
    assert sorted(x["rank"] for x in Lg["components"]) == [1, 7]
    assert sorted(x["determinant"] for x in Ng["components"]) == [4, 4]
    neighbours = []
    for v in binary_span(w["toral_basis_masks"])[1:]:
        T, H, D, lift = two_neighbor(G, bits(v, 8))
        trans = [T.inv()*S*T for S in gens]
        assert all(integral(S) for S in trans)
        g = character_glue(H, trans)
        assert g["index"] > 1
        neighbours.append({"toral_mask": v, "basis": matrix_json(T),
                           "gram": matrix_json(H), "adjusted_lift": matrix_json(lift),
                           "glue": g})
    # A concrete false relaxation: all root signs, K=0, no phase laws.
    rootgens = [sp.Matrix(S) for S in e8["sign_image"]["generators"]]
    equations = section_equations(G, rootgens)
    rank = len(binary_basis(row for row, _ in equations))
    aug = len(binary_basis(row | (rhs << 64) for row, rhs in equations))
    assert (rank, aug) == (32, 33)
    false_relaxation = {"c": 8, "b": 8, "k": 0, "delta": 4,
        "necessary_toral_and_polar_conditions": True,
        "satisfies_Statement_L": False,
        "reason": "no elementary lift section: inconsistent squares/commutators",
        "L_glue": character_glue(G, rootgens),
        "N_glue": character_glue(2*G, rootgens),
        "phase_variables": 64, "phase_equations": len(equations),
        "phase_coefficient_rank": rank, "phase_augmented_rank": aug,
        "equations": [[row, rhs] for row, rhs in equations]}
    # A Klein permutation action demonstrates exponent-four character glue.
    from lattice_exact import dplus_basis
    B = dplus_basis(8)
    perms = []
    for xor in [1, 2]:
        P = sp.zeros(8)
        for j in range(8):
            P[(j ^ xor) if j < 4 else j, j] = 1
        perms.append(B.inv()*P*B)
    higher = character_glue(B.T*B, perms)
    print("Klein glue", higher["invariant_factors"], flush=True)
    result = {"python": sys.executable, "status": "exact glue identities verified",
        "sharp_actions": records,
        "sharp_defect_one": {"L_glue": Lg, "N_glue": Ng,
            "all_nonzero_toral_neighbours": neighbours,
            "neighbour_count": len(neighbours)},
        "relaxed_conditions_countermodel": false_relaxation,
        "klein_permutation_example": {"gram": matrix_json(B.T*B),
            "generators": [matrix_json(S) for S in perms], "glue": higher},
        "universal_L": "open; no counterexample"}
    (ROOT / "results/glue_neighbors.json").write_text(json.dumps(result, indent=2)+"\n")
    print("all seven sharp E8 toral neighbours:",
          dict(Counter(x["glue"]["index"] for x in neighbours)), flush=True)


if __name__ == "__main__":
    main()
