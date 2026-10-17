"""Certify the Leech torus/component reduction against the supplied audit.

This is NOT another complete Conway subgroup enumeration. The complete bound
is the theorem in inputs/K4_AUDIT.tex, independently supported by the supplied
K1 certificates. Here the lattice/dual-module identification is checked exactly.
"""
import sys
sys.dont_write_bytecode = True
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form
from binary import basis, combine, fixed_space, quadratic_profile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "K1/pydeps"))
from mmgroup import mat24


def main():
    outdir = ROOT / "results"
    outdir.mkdir(exist_ok=True)
    code = [int(mat24.gcode_to_vect(i)) for i in range(4096)]
    assert Counter(x.bit_count() for x in code) == {0: 1, 8: 759, 12: 2576, 16: 759, 24: 1}
    cb = [int(mat24.gcode_to_vect(1 << i)) for i in range(12)]
    assert len(basis(cb)) == 12
    assert all((x & y).bit_count() % 2 == 0 for x in cb for y in cb)
    rows = [[4 * (int(j == i) - int(j == 23)) for j in range(24)] for i in range(23)]
    rows += [[8 * int(j == 23) for j in range(24)]]
    rows += [[2 * ((c >> j) & 1) for j in range(24)] for c in cb]
    rows += [[-3] + [1] * 23]
    L = hermite_normal_form(sp.Matrix(rows).T).T
    J = L * L.T / 8
    assert abs(L.det()) == 2 ** 36
    assert all(x.q == 1 for x in J)
    assert all(int(J[i, i]) % 2 == 0 for i in range(24)) and J.det() == 1
    gram = [[int(x) for x in J.row(i)] for i in range(24)]
    polar_rows = [sum((x & 1) << j for j, x in enumerate(row)) for row in gram]
    assert len(basis(polar_rows)) == 24
    def q(v):
        inds = [i for i in range(24) if (v >> i) & 1]
        return (sum(gram[i][i] // 2 for i in inds) +
                sum(gram[i][j] for i in inds for j in inds if i < j)) % 2
    ambient = quadratic_profile([1 << i for i in range(24)], q)
    assert ambient["witt_index"] == 12 and ambient["arf"] == 0
    inv = L.inv()
    generators = []
    transforms = []
    for i, c in enumerate(cb):
        transforms.append((f"golay_sign_{i}", L * sp.diag(*[(-1 if (c >> j) & 1 else 1) for j in range(24)])))
    perms = json.loads((ROOT / "inputs/K1_results/mathieu_generators.json").read_text())["permutations_zero_based"]
    for k, perm in enumerate(perms):
        permuted = sp.zeros(24)
        for i in range(24):
            for j in range(24):
                permuted[i, perm[j]] = L[i, j]
        transforms.append((f"mathieu_{k}", permuted))
    transforms.append(("minus_identity", -L))
    for name, transformed in transforms:
        M = transformed * inv
        assert all(x.q == 1 for x in M)
        assert M * J * M.T == J
        # The torus character label beta*J transforms contragrediently.
        assert M * J == J * M.inv().T
        binary = [sum((int(M[i, j]) & 1) << j for j in range(24)) for i in range(24)]
        assert all(q(combine(v, binary)) == q(v)
                   for v in [1 << i for i in range(24)] +
                   [(1 << i) ^ (1 << j) for i in range(24) for j in range(i)])
        if name == "minus_identity":
            assert binary == [1 << i for i in range(24)]
        generators.append({"name": name, "integer_matrix": [[int(x) for x in M.row(i)] for i in range(24)],
                           "binary_rows": binary})
    # Direct rational inner-twist calculation agrees with q. These are a
    # coefficient check, not a claim to enumerate every lattice coset.
    coefficient_vectors = [1 << i for i in range(24)] + [(1 << i) ^ (1 << j) for i in range(24) for j in range(i)]
    for v in coefficient_vectors:
        norm = sum(gram[i][j] for i in range(24) for j in range(24)
                   if ((v >> i) & 1) and ((v >> j) & 1))
        rho = Fraction(norm, 8)  # h=beta/2, rho=||h||^2/2 modulo 1/2.
        assert int(4 * rho) % 2 == q(v)
    mixed = json.loads((ROOT / "inputs/K1_results/conway_sylow_scan.json").read_text())
    signs = json.loads((ROOT / "inputs/K1_results/monster_sign_bound.json").read_text())
    assert mixed["maximum_bound"] == signs["maximum_rank"] == 15
    assert mixed["graphs_checked"] == 2040404 and mixed["candidate_parameters"] == 0
    assert sum(mixed["bound_histogram"].values()) == mixed["graphs_checked"]
    k4 = (ROOT / "inputs/K4_AUDIT.tex").read_text()
    assert "499\\,961" in k4 and "2\\,040\\,404" in k4
    inputs = ["inputs/K4_AUDIT.tex", "inputs/K1_REPORT.tex", "inputs/B905_VALIDITY.tex",
              "inputs/K1_results/conway_sylow_scan.json", "inputs/K1_results/monster_sign_bound.json"]
    model = {"scale": "rows of L / sqrt(8)", "lattice_basis": [[int(x) for x in L.row(i)] for i in range(24)],
             "gram_matrix": gram, "golay_basis": cb, "generators": generators}
    (outdir / "leech_model.json").write_text(json.dumps(model, indent=2) + "\n")
    result = {"verdict": "EXCLUDED at rank 16", "exact_anomaly_free_rank": 15,
              "upper_bound_omitting_minus_one": 14, "upper_bound_containing_minus_one": 15,
              "ambient_quadratic_profile": ambient, "exact_isometries_checked": len(generators),
              "twist_quadratic_coefficients_checked": len(coefficient_vectors),
              "audited_conway_maximum_1_plus_rank_plus_witt": 15,
              "reduction": "K=E intersect T is singular in V^A; rank(E)<=w(V^A)+rank(A)+epsilon, epsilon<=1",
              "lower_bound_dependency": "K1 Monster rank-15 witness and the supplied rank-preserving 2B partial-orbifold lemma",
              "enumeration_scope": "The complete Conway enumeration is an input theorem, not rerun by this script.",
              "input_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in inputs}}
    (outdir / "leech_bound.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
