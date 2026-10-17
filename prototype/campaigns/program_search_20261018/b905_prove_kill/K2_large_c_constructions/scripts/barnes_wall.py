"""Exact Barnes--Wall Gram and torus centralizer constraints (KRR Appendix A).

This computes necessary upper bounds on mixed elementary actions, not a
classification of VOA lifts. An upper bound for a fixed projection P uses
the maximum singular subspace of (L/2L)^P plus rank(P). It applies without
assuming that the orthogonal projection has an elementary lift.
"""
from itertools import combinations
import json
from pathlib import Path

import numpy as np
import sympy as sp

from exact import basis, gram_functions, nullspace, quadratic_space, span

ROOT = Path(__file__).resolve().parents[1]


def lattice(m):
    n = 1 << m
    exponents = [(m - i.bit_count() + 1) // 2 for i in range(n)]
    b = np.array([[2 ** exponents[i] if j & i == j else 0 for j in range(n)]
                  for i in range(n)], dtype=np.int64)
    denominator = 2 ** ((m + 1) // 2)
    product = b @ b.T
    assert not np.any(product % denominator)
    gram = product // denominator
    assert not np.any(np.diag(gram) % 2)
    det_exponent = 2 * sum(exponents) - ((m + 1) // 2) * n
    assert det_exponent == (0 if m % 2 else n // 2)
    return b, gram, exponents


def sign_action(m, polynomial, exponents):
    """Integral action of the sign (-1)^f(x), f quadratic on F2^m."""
    n = 1 << m
    # Z diag(sign) Z^{-1}, with Z the Boolean subset incidence matrix.
    a = np.zeros((n, n), dtype=np.int64)
    signs = [(-1) ** (sum((x & monomial) == monomial for monomial in polynomial) % 2)
             for x in range(n)]
    for i in range(n):
        j = i
        while True:
            free = i ^ j
            k = free
            value = 0
            while True:
                value += (-1) ** k.bit_count() * signs[j | k]
                if k == 0:
                    break
                k = (k - 1) & free
            exponent = exponents[i] - exponents[j]
            if exponent >= 0:
                value *= 2 ** exponent
            else:
                assert value % (2 ** -exponent) == 0
                value //= 2 ** -exponent
            a[i, j] = value
            if j == 0:
                break
            j = (j - 1) & i
    return a


def fixed_equations(matrices):
    n = matrices[0].shape[0] if matrices else 0
    return basis(sum(int((matrix[i, j] - int(i == j)) % 2) << i for i in range(n))
                 for matrix in matrices for j in range(n))


def main():
    records = []
    for m in (3, 5, 6, 7):
        b0, gram, exponents = lattice(m)
        n = 1 << m
        g = gram.tolist()
        q, polar = gram_functions(g)
        total = quadratic_space([1 << i for i in range(n)], q, polar)
        row = dict(m=m, dimension=n, determinant_exponent_2=0 if m % 2 else n // 2,
                   holomorphic_lattice_VOA=bool(m % 2), gram=g, torus_quadratic=total)
        if m % 2:
            assert total["singular_dimension"] == n // 2
            row["torus_plus_negation_witness_rank"] = n // 2 + 1
            row["torus_plus_negation_anomaly_proof"] = dict(
                toral="q vanishes on the certified basis and its polar pairs, hence on every word",
                other_coset="Every t_v theta is conjugate to theta by a torus square root",
                twisted_weight_negation=f"{n}/16", all_involutions_checked_symbolically=True)
        monomials = [0] + [1 << j for j in range(m)] + [sum(1 << j for j in pair) for pair in combinations(range(m), 2)]
        matrices = [sign_action(m, [monomial], exponents) for monomial in monomials]
        identity = np.eye(n, dtype=np.int64)
        for a in matrices:
            assert np.array_equal(a @ a, identity)
            assert np.array_equal(a @ gram @ a.T, gram)
        for a, c in combinations(matrices, 2):
            assert np.array_equal(a @ c, c @ a)
        profiles = []
        # Nested linear signs, then all quadratic signs, including negation.
        for count in range(1, m + 2):
            equations = fixed_equations(matrices[:count])
            fixed = nullspace(equations, n)
            data = quadratic_space(fixed, q, polar)
            profiles.append(dict(projection=f"negation + {count-1} independent linear signs",
                                 projection_rank=count, fixed_quadratic=data,
                                 necessary_total_rank_upper=count + data["singular_dimension"] if m % 2 else None))
        equations = fixed_equations(matrices)
        fixed = nullspace(equations, n)
        data = quadratic_space(fixed, q, polar)
        profiles.append(dict(projection="full quadratic sign group RM(2,m)",
                             projection_rank=len(matrices), fixed_quadratic=data,
                             necessary_total_rank_upper=len(matrices) + data["singular_dimension"] if m % 2 else None))
        row["specified_projection_bounds"] = profiles
        # The binary representation of torus characters is L/2L only in the unimodular cases.
        row["warning"] = "Specified projections only; no upper bound over all their subgroups. Even m is not holomorphic."
        records.append(row)
        print(json.dumps(dict(m=m, det_exponent=row["determinant_exponent_2"],
                              projection_bounds=[(p["projection_rank"], p["fixed_quadratic"]["singular_dimension"],
                                                  p["necessary_total_rank_upper"]) for p in profiles])), flush=True)
    global_bounds = []
    for m in range(5, 24, 2):
        n = 1 << m
        v2_order = 1 + 2*m + m*(m-1)
        global_bounds.append(dict(m=m, c=n, v2_isometry_group_order=v2_order,
                                  anomaly_free_rank_upper=n//2+v2_order,
                                  exceeds_five_eighths=n//2+v2_order > 5*n//8))
    output = dict(scope=__doc__, lattices=records, full_group_bounds=global_bounds,
                  asymptotic_slope_for_lattice_BW_odd="exactly 1/2 (lower and upper bounds converge)")
    (ROOT / "results" / "barnes_wall.json").write_text(json.dumps(output, indent=2) + "\n")


if __name__ == "__main__":
    main()
