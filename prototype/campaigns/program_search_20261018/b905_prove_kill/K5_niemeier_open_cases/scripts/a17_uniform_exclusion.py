"""Uniform central-extension/kernel exclusion of A17 E7."""
import sys
sys.dont_write_bytecode = True
import json
import os
from pathlib import Path
from sympy import Matrix, eye, ones, Rational
from sympy.matrices.normalforms import hermite_normal_form
from binary import quadratic_profile
from d16e8_bound import rank_six_functions

ROOT = Path(__file__).resolve().parents[1]


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    model = next(c for c in json.loads((ROOT / "results/mixed_glue_models.json").read_text())["cases"] if c["lattice"] == "A17E7")
    assert model["glue_generators"] == [[3, 1]] and model["glue_order"] == 6
    assert model["full_component_group_order"] == 2
    assert model["center2_anomaly_values"] == [0, 1]
    # E7 is the primitive E8 sublattice orthogonal to e7+e8.
    roots = []
    for i in range(5):
        row = [0]*8; row[i], row[i+1] = 1, -1; roots.append(row)
    roots.append([0, 0, 0, 0, 1, 1, 0, 0])
    roots.append([Rational(-1, 2)]+[Rational(1, 2)]*6+[Rational(-1, 2)])
    R = Matrix(roots)
    assert (R*R.T).det() == 2
    z = Matrix([[1, 0, 0, 0, 0, 0, Rational(1, 2), Rational(-1, 2)]])
    assert (z*z.T)[0] == Rational(3, 2)
    assert all(v.q == 1 for v in R*z.T)
    assert all(v % 2 == 0 for v in 2*R*z.T)
    # The E7 central involution has anomaly one, and has constant anomaly
    # derivative on every simply connected elementary E7 subgroup.
    functions = rank_six_functions()
    linear_checks = 0
    for values in functions.values():
        for linear in range(1, 64):
            assert values != [(linear & x).bit_count() % 2 for x in range(64)]
            linear_checks += 1
    # Cocharacters of SU(18)/mu_3: A17 + Z omega_6.
    # Project onto the first 17 coordinates of the sum-zero hyperplane.
    rows = []
    for i in range(17):
        row = [0]*18; row[i], row[i+1] = 3, -3
        rows.append(row[:17])
    rows.append(([2]*6+[-1]*12)[:17])
    L = hermite_normal_form(Matrix(rows).T).T
    gram = L*(eye(17)+ones(17))*L.T/9
    assert gram.det() == 2 and all(x.q == 1 for x in gram)
    assert all(gram[i, i] % 2 == 0 for i in range(17))
    def q(x):
        bits = [i for i in range(17) if (x >> i) & 1]
        return int(sum(gram[i, i]/2 for i in bits)+sum(gram[i, j] for i in bits for j in bits if i < j)) % 2
    profile = quadratic_profile([1 << i for i in range(17)], q)
    assert profile["polar_rank"] == 16 and profile["radical_dimension"] == 1
    assert profile["defective"] and profile["witt_index"] == 8
    # For every possible quadratic anomaly profile of an elementary
    # E7 subgroup (ordinary rank <= 7) with singular index <= 4,
    # q_T plus that profile has singular index at most 13.
    quadratic_cases = []
    for dimension in range(8):
        for half_rank in range(dimension//2+1):
            radical = dimension-2*half_rank
            for defective in (False, True):
                if defective and not radical:
                    continue
                for arf in ((0, 1) if half_rank else (0,)):
                    witt = dimension-half_rank-(1 if defective else arf)
                    if witt <= 4:
                        total = 8+dimension-half_rank
                        assert total <= 13
                        quadratic_cases.append({"dimension": dimension, "polar_rank": 2*half_rank,
                                                "defective": defective, "arf": arf,
                                                "singular_index": witt, "sum_singular_index": total})
    projective = [{"half_commutator_rank": s, "multiplicity": 18//(2**s),
                   "projective_rank_bound": 2*s+18//(2**s)-1} for s in (0, 1)]
    assert projective[1]["projective_rank_bound"] == 10
    out = {"lattice": "A17E7", "verdict": "EXCLUDED", "rank16_excluded": True,
           "method": "central-glue projective pairing; affine-coset kernel obstruction; toral quadratic fixed data",
           "E7_sc_anomaly_free_rank_upper_bound": 4,
           "E7_center_anomaly": 1, "E7_center_derivative_on_involutions": 1,
           "E8_rank6_nonzero_linear_functions_excluded": linear_checks,
           "A17_odd_glue_torus_gram": [list(map(int, gram.row(i))) for i in range(17)],
           "A17_odd_glue_torus_quadratic_profile": profile,
           "SU18_projective_cases": projective,
           "quadratic_kernel_sum_profiles": quadratic_cases,
           "connected_rank_bounds": {"nonzero_unitary_commutator": 10+4,
                                     "zero_unitary_commutator": 13-1+1},
           "component_rank_upper_bound": 1, "full_group_rank_upper_bound": 15,
           "dependencies": ["K5 Lemma on affine E8 cosets, already verified on all twelve rank-six families",
                            "Yu's projective unitary classification and ordinary rank 7 for simply connected E7"],
           "scope": "All inner projective pairings and the full diagram component; no claim of an attained maximum."}
    (ROOT / "results/A17E7_uniform_exclusion.json").write_text(json.dumps(out, indent=2)+"\n")
    print(json.dumps({k: v for k, v in out.items() if k not in ("quadratic_kernel_sum_profiles", "A17_odd_glue_torus_gram")}, indent=2))


if __name__ == "__main__":
    main()
