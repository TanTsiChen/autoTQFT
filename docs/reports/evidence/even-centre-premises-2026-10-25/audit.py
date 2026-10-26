"""Exact algebra supporting the written five-case categorical-premise review.

This is not a categorical supplier, finite-certificate replay or pruning tool.
Optionally compare the parameter table with the original Lean-exported cases.
No input, original proof or category record is modified.
"""

import argparse
import json
from math import isqrt
from pathlib import Path

import sympy as sp


# N, kappa, c, s, G, r, K from the five EvenCertN... cases.
CASES = (
    (4, 12, 4, 10, 40, 10, 800),
    (4, 16, 4, 17, 17, 34, 1156),
    (5, 20, 2, 105, 105, 210, 44100),
    (6, 18, 2, 87, 348, 174, 121104),
    (7, 28, 2, 203, 812, 406, 659344),
)
KEYS = ("N", "kappa", "c", "s", "G", "r", "K")


def audit():
    n, k, d = sp.symbols("n k d")
    kappa = n * k
    q = d**2 - kappa * d - n
    other = kappa - d
    total = n + d**2
    conjugate_total = n + other**2
    delta = kappa**2 + 4 * n
    mass = 2 * n + (n**2 - 1) * k**2 / 2

    def reduced(expression):
        return sp.rem(expression, q, d, domain=sp.QQ.frac_field(n, k))

    identities = {
        "conjugate_root": other**2 - kappa * other - n,
        "dimension_norm": total * conjugate_total - n * delta,
        "induced_summand": total - (1 + k * d) * conjugate_total,
        "discriminant": (2 * d - kappa)**2 - delta,
        "remaining_mass": (2 * d - kappa) * (d - k * n / 2) - k**2 / 2 - mass,
    }
    for name, expression in identities.items():
        assert reduced(expression) == 0, name

    # These altered identities must not acquire a proof by the same reduction.
    assert reduced(total * conjugate_total + n * delta) != 0
    assert reduced(total - (1 - k * d) * conjugate_total) != 0
    assert reduced((2 * d - kappa) * (d - k * n / 2) - k**2 / 4 - mass) != 0
    # Irrational simple dimension alone does not imply irrational global dimension.
    assert sp.rem(n + d**2, d**2 - n, d) == 2 * n

    rows = []
    for N, kap, c, s, G, r, K in CASES:
        discriminant = kap**2 + 4 * N
        assert N > 0 and kap > 0 and kap % N == 0
        assert isqrt(discriminant)**2 != discriminant
        assert discriminant == c**2 * s and s > 1
        assert all(exponent == 1 for exponent in sp.factorint(s).values())
        assert r**8 % (N * discriminant) == 0 and r**8 % G == 0
        assert K == 2 * G * r
        t_values = [1] if N % 2 else list(range(-N, N + 1, 2))
        rows.append({
            "N": N, "kappa": kap, "k": kap // N,
            "discriminant": discriminant, "squarefree_part": s,
            "norm_prime_support": sorted(map(int, sp.factorint(N * discriminant))),
            "t2_values": t_values, "branches": 4 * len(t_values),
            "mass": str(mass.subs({n: N, k: kap // N})),
        })
    assert sum(row["branches"] for row in rows) == 76
    return {"polynomial_identities": list(identities), "adverse_identity_controls": 3,
            "zero_kappa_boundary_control": True, "cases": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original-cases", type=Path)
    args = parser.parse_args()
    result = audit()
    if args.original_cases is not None:
        original = [json.loads(line) for line in args.original_cases.read_text().splitlines()
                    if line.strip()]
        assert tuple(tuple(row[key] for key in KEYS) for row in original) == CASES
        result["original_parameter_table_matches"] = True
    print(json.dumps(result, sort_keys=True))
