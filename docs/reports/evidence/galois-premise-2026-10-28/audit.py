"""Exact SU(3) modular-data control, not category construction or BG proof.

Recompute Galois permutations from fundamental characters, independently of
the contributed program's fusion tensor and balancing-derived S matrix.
The raw-twist identity is Dong--Lin--Ng, arXiv:1201.6644, Proposition 4.7.
No research transcript, category database or native backend is required.
"""

import json
from fractions import Fraction
from math import gcd

import sympy as sp


def audit_level(level):
    height = level + 3
    order = 3 * height
    x = sp.Symbol("x")
    field = sp.QQ.alg_field_from_poly(sp.Poly(sp.cyclotomic_poly(order, x), x))
    z = field([1, 0])
    powers = [z**j for j in range(order)]
    labels = [(a, b) for a in range(level + 1) for b in range(level + 1 - a)]

    def torus(label):
        # Shifted highest weight in traceless SU(3) coordinates, times three.
        a, b = label
        return (2*a + b + 3, -a + b, -a - 2*b - 3)

    def fundamental_characters(exponents):
        return (sum((powers[t % order] for t in exponents), field.zero),
                sum((powers[-t % order] for t in exponents), field.zero))

    def twist_phase(label):
        a, b = label
        return Fraction(a*a + b*b + a*b + 3*a + 3*b, order) % 1

    columns = [fundamental_characters(torus(label)) for label in labels]
    assert len(set(columns)) == len(labels)
    lookup = dict(zip(columns, labels))
    checks = raw_failures = 0
    examples = []
    # The original control used Q(zeta_(6*(level+3))), also containing half
    # twists. Restrict its automorphisms to our smaller character/twist field.
    for ell in range(6 * height):
        if gcd(ell, 6 * height) != 1:
            continue
        permutation = {
            label: lookup[fundamental_characters(tuple(ell*t for t in torus(label)))]
            for label in labels
        }
        assert set(permutation.values()) == set(labels)
        vacuum_phase = twist_phase(permutation[0, 0])
        for label in labels:
            # The same unordered eigenvalues imply equality of every SU(3)
            # character, not just agreement of the two lookup coordinates.
            assert sorted(ell*t % order for t in torus(label)) == sorted(
                t % order for t in torus(permutation[label]))
            lhs = ell*ell*twist_phase(label) % 1
            rhs = twist_phase(permutation[label])
            assert lhs == (rhs - vacuum_phase) % 1
            checks += 1
            if lhs != rhs:
                raw_failures += 1
                if len(examples) < 4:
                    examples.append({
                        "l": ell, "i": list(label),
                        "image_i": list(permutation[label]),
                        "image_unit": list(permutation[0, 0]),
                        "lhs_phase": str(lhs), "raw_rhs_phase": str(rhs),
                        "unit_phase": str(vacuum_phase),
                    })
        if level == 4 and ell == 5:
            assert permutation[0, 0] == (1, 1)
            assert vacuum_phase == Fraction(3, 7)
            # Wrong denominator sign and one Galois action instead of two
            # are also rejected, independently of dropping the factor.
            assert (twist_phase(permutation[0, 0]) + vacuum_phase) % 1 != 0
            assert ell*twist_phase((0, 1)) % 1 != (
                twist_phase(permutation[0, 1]) - vacuum_phase) % 1
    return {"level": level, "rank": len(labels), "corrected_checks": checks,
            "raw_failures": raw_failures, "failure_examples": examples}


def audit():
    rows = [audit_level(level) for level in (3, 4, 5)]
    assert [r["corrected_checks"] for r in rows] == [120, 180, 336]
    assert [r["raw_failures"] for r in rows] == [0, 120, 0]
    return {"scope": "Known modular-data normalization, not complete NF/R or BG proof",
            "levels": rows, "adverse_variants": ["omitted_factor", "factor_sign", "single_action"]}


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True))
