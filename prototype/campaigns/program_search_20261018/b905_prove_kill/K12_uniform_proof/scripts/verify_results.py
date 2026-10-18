#!/usr/bin/env python
"""Independent verifier for the saved finite certificates (no producer imports)."""
import hashlib
import itertools
import json
import os
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"


def read(name):
    return json.loads((OUT / name).read_text())


def check():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    lattice = read("bw128_lattice.json")
    B, G = sp.Matrix(lattice["integer_row_basis"]), sp.Matrix(lattice["gram"])
    assert B.rows == G.rows == 128
    assert B * B.T == 16 * G
    assert all(B[i, j] == 0 for i in range(128) for j in range(i + 1, 128))
    assert sp.prod(B[i, i] for i in range(128)) ** 2 == 16 ** 128
    assert G.det(method="domain-ge") == 1
    assert min(G[i, i] for i in range(128)) == 8
    # The integer zeta basis has the displayed integral Möbius inverse.
    Z = sp.Matrix([[int(j & ~i == 0) for j in range(128)] for i in range(128)])
    Zi = sp.Matrix([[(-1) ** (i.bit_count() - j.bit_count()) if j & ~i == 0 else 0
                     for j in range(128)] for i in range(128)])
    assert Z * Zi == sp.eye(128)
    for v in range(8):
        active = [i for i in range(128) if lattice["basis_2adic_exponents"][i] <= v]
        assert all(7 - i.bit_count() <= 2 * v for i in active)
        assert F(2 ** (2 * v) * 2 ** max(7 - 2 * v, 0), 16) >= 8

    swap = read("swap_obstruction.json")
    assert swap["character_glue_invariant_factors"] == [2] * 128
    assert swap["swap_twisted_rho_permutation"] == swap["swap_twisted_rho_modular"] == "8"
    assert swap["dual_twisted_rho_module_decomposition"] == swap["dual_twisted_rho_modular"] == "1"
    assert swap["orbifold_weight_one_dimension"] == 128 < 256
    assert not swap["is_B905_counterexample"]

    double = read("e8_diagonal_double.json")
    e8 = sp.Matrix([[sp.Rational(x) for x in row] for row in double["basis"]])
    inverse = e8.inv()
    def mask_of(v):
        coords = sp.Matrix([v]) * inverse
        assert all(x.q == 1 for x in coords)
        return sum((int(x) % 2) << i for i, x in enumerate(coords))
    # Enumerate the complete norm-two and norm-four shells directly in D8+.
    shells = {2: [], 4: []}
    for size in (2, 4):
        for support in itertools.combinations(range(8), size):
            for signs in itertools.product((-1, 1), repeat=size):
                v = [0] * 8
                for i, sign in zip(support, signs):
                    v[i] = sign
                shells[size].append(v)
    for i in range(8):
        for sign in (-1, 1):
            v = [0] * 8
            v[i] = 2 * sign
            shells[4].append(v)
    for large in (None, *range(8)):
        for signs in itertools.product((-1, 1), repeat=8):
            v = [F(sign * (3 if i == large else 1), 2) for i, sign in enumerate(signs)]
            if sum(x - F(1, 2) for x in v) % 2 == 0:
                shells[2 if large is None else 4].append(v)
    assert {q: len(vs) for q, vs in shells.items()} == {2: 240, 4: 2160}
    cosets = {q: Counter(mask_of(v) for v in vs) for q, vs in shells.items()}
    assert set(cosets[2]).isdisjoint(cosets[4])
    assert len(cosets[2]) == 120 and set(cosets[2].values()) == {2}
    assert len(cosets[4]) == 135 and set(cosets[4].values()) == {16}
    assert set(cosets[2]) | set(cosets[4]) | {0} == set(range(256))
    seen = set()
    for row in double["elements"]:
        v, t, p = row["toral_mask"], row["theta"], row["swap"]
        seen.add((v, t, p))
        rho = F(1, 2) if p else F(1) if t else F(0) if v == 0 else F(1, 2) if v in cosets[2] else F(1)
        assert rho == F(row["permutation_method_rho"]) == F(row["fixed_lattice_method_rho"])
    assert len(seen) == 1024
    assert double["twisted_minimum_histogram_including_identity"] == {"0": 1, "1/2": 632, "1": 391}

    x, y = sp.symbols("x y")
    for k in range(1, 9):
        p = x * (x + 2 * y) / 32 * (x ** 2 / 256) ** (k - 1)
        assert sp.expand(p.subs({x: -x, y: x + y}, simultaneous=True) + p) == 0
        cusp = p.subs({x: 1, y: 0})
        assert cusp == sp.Rational(1, 2 ** (8 * k - 3))
    for row in read("regular_permutation_family.json"):
        assert 8 * row["r"] <= 5 * row["c"]
        assert (2 * F(row["permuting_twist_minimum"])).denominator == 1
    metadata = read("run_metadata.json")
    for name, expected in metadata["input_sha256"].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected
    final = (ROOT / "final_message.md").read_text()
    assert len(final) < 2500 and final.splitlines()[0].startswith("STATUS: OPEN ")
    result = {"status": "PASS", "independent_BW128_gram_determinant": 1,
              "E8_shell_counts": {q: len(vs) for q, vs in shells.items()},
              "E8_double_all_elements_checked": len(seen), "modular_polynomial_cases": 8,
              "inputs_unchanged": True, "full_B905_proved": False,
              "scope": "finite certificate verification; not machine verification of the VOA or modular-form proofs"}
    (OUT / "verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    check()
