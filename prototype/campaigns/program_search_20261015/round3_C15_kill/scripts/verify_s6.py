"""Independent characteristic-zero certificate for the S6 counterexample.

No imports from the search scripts. Permutations, class-algebra checks, and
fusion upper bounds are independently implemented. Search character rows
are untrusted proposals: lift them to Z[zeta_60], then verify all central
class-algebra homomorphism and orthonormality equations exactly.

Finally an absolute-character envelope bounds EVERY fusion coefficient,
without evaluating the search's modular fusion formula. Integer Burnside
and permutation counts independently attain the bulk and wall bounds.
"""
from __future__ import annotations

import itertools
import json
from collections import Counter
from functools import lru_cache
from math import isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
DEG = 16
# Phi_60(x) = x^16 + x^14 - x^10 - x^8 - x^6 + x^2 + 1.
PHI = [1, 0, 1, 0, 0, 0, -1, 0, -1, 0, -1, 0, 0, 0, 1, 0, 1]
ZERO = (0,) * DEG
ONE = (1,) + (0,) * (DEG - 1)


def reduce_poly(v):
    v = list(v) + [0] * max(0, DEG - len(v))
    for i in range(len(v) - 1, DEG - 1, -1):
        c = v[i]
        if c:
            for j in range(DEG):
                v[i - DEG + j] -= c * PHI[j]
    return tuple(v[:DEG])


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def scale(a, c):
    return tuple(c * x for x in a)


@lru_cache(None)
def times(a, b):
    v = [0] * (2 * DEG - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                v[i + j] += x * y
    return reduce_poly(v)


ROOTS = tuple(reduce_poly([0] * i + [1]) for i in range(60))
assert times(ROOTS[59], ROOTS[1]) == ONE


@lru_cache(None)
def conjugate(a):
    v = ZERO
    for j, c in enumerate(a):
        v = add(v, scale(ROOTS[-j % 60], c))
    return v


def compose(a, b):
    return tuple(a[b[i]] for i in range(6))


def inverse(a):
    return tuple(a.index(i) for i in range(6))


def cycle_type(a):
    seen, lengths = set(), []
    for i in range(6):
        if i in seen:
            continue
        n, j = 0, i
        while j not in seen:
            seen.add(j)
            n += 1
            j = a[j]
        lengths.append(n)
    return tuple(sorted(lengths, reverse=True))


def main():
    source = json.loads((OUT / "S6_bulk.json").read_text())
    wall_source = json.loads((OUT / "S6_point_stabilizer.json").read_text())
    elements = list(itertools.permutations(range(6)))
    assert elements == [tuple(x) for x in source["elements"]]
    pos = {x: i for i, x in enumerate(elements)}
    mul = [[pos[compose(a, b)] for b in elements] for a in elements]
    inv = [pos[inverse(a)] for a in elements]
    conj = [[mul[mul[a][b]][inv[a]] for b in range(720)] for a in range(720)]
    assert mul == source["multiplication"]
    unit = pos[tuple(range(6))]
    whole = frozenset(range(720))
    h = frozenset(i for i, x in enumerate(elements) if x[0] == 0)
    assert h == frozenset(wall_source["H"])
    tables = {frozenset(x["subgroup"]): x for x in source["character_tables"]}
    p = source["splitting_prime"]
    # Only proposes an embedding for lifting; every proposed complex row is
    # certified below without appealing to modular-character correctness.
    primitive60 = next(x for x in range(2, p) if pow(x, 60, p) == 1 and
                       all(pow(x, 60 // q, p) != 1 for q in (2, 3, 5)))

    def orbits(acting, domain):
        left, result = set(domain), []
        while left:
            z = unit if unit in left else min(left)
            trans = {}
            for t in sorted(acting):
                trans.setdefault(conj[t][z], t)
            result.append((z, trans))
            left.difference_update(trans)
        return result

    verified, certificates = {}, []

    def verify_characters(k):
        k = frozenset(k)
        if k in verified:
            return verified[k]
        proposed = tables[k]
        cl = orbits(k, k)
        reps = [r for r, tr in cl]
        sizes = [len(tr) for r, tr in cl]
        assert proposed["classes"] == [sorted(tr) for r, tr in cl]
        assert proposed["representatives"] == reps
        ci = {x: i for i, (r, tr) in enumerate(cl) for x in tr}
        rows = []
        for d, residues in zip(proposed["dimensions"], proposed["values"]):
            row = []
            for t in reps:
                powers, x = [], unit
                while not powers or x != unit:
                    powers.append(x)
                    x = mul[x][t]
                order = len(powers)
                assert 60 % order == 0
                eigen_mult = [sum(residues[ci[x]] * pow(primitive60, (-j * n * (60 // order)) % 60, p)
                                  for n, x in enumerate(powers)) * pow(order, -1, p) % p
                              for j in range(order)]
                assert sum(eigen_mult) == d
                char = ZERO
                for j, m in enumerate(eigen_mult):
                    char = add(char, scale(ROOTS[j * (60 // order)], m))
                row.append(char)
            assert row[0] == scale(ONE, d)
            rows.append(row)
        rank = len(reps)
        assert len(rows) == rank
        assert sum(d * d for d in proposed["dimensions"]) == len(k)
        # Independently enumerate central class-sum multiplication.
        structure = []
        for i, (_, ca) in enumerate(cl):
            layer = []
            for j, (_, cb) in enumerate(cl):
                counts = [0] * rank
                for a in ca:
                    for b in cb:
                        counts[ci[mul[a][b]]] += 1
                assert all(counts[l] % sizes[l] == 0 for l in range(rank))
                layer.append([counts[l] // sizes[l] for l in range(rank)])
            structure.append(layer)
        for d, row in zip(proposed["dimensions"], rows):
            for i, j in itertools.product(range(rank), repeat=2):
                rhs = ZERO
                for l in range(rank):
                    rhs = add(rhs, scale(row[l], structure[i][j][l] * sizes[l] * d))
                assert scale(times(row[i], row[j]), sizes[i] * sizes[j]) == rhs
            assert all(row[ci[inv[t]]] == conjugate(row[ci[t]]) for t in k)
        for i, j in itertools.product(range(rank), repeat=2):
            inner = ZERO
            for l in range(rank):
                inner = add(inner, scale(times(rows[i][l], conjugate(rows[j][l])), sizes[l]))
            assert inner == (scale(ONE, len(k)) if i == j else ZERO)
        # These equations certify the complete ordinary irreducible table:
        # its normalized rows give all distinct central algebra characters,
        # and positive degree and norm one determine the irreducible scale.
        absolute = []
        for row in rows:
            values = []
            for v in row:
                sq = times(v, conjugate(v))
                assert not any(sq[1:]) and sq[0] >= 0
                a = isqrt(sq[0])
                assert a * a == sq[0]
                values.append(a)
            absolute.append(values)
        env = {t: max(row[ci[t]] for row in absolute) for t in k}
        verified[k] = env
        certificates.append({"subgroup": sorted(k), "class_representatives": reps,
            "class_sizes": sizes, "dimensions": proposed["dimensions"],
            "characters_in_Z_zeta60": rows,
            "absolute_character_envelope": [env[t] for t in reps],
            "class_algebra_and_orthonormality_verified": True})
        return env

    def envelope_bound(acting):
        orb = orbits(acting, whole)
        orbit_of = {x: i for i, (_, tr) in enumerate(orb) for x in tr}
        envelopes = [{} for _ in range(720)]
        rank = 0
        for rep, trans in orb:
            centralizer = frozenset(t for t in acting if conj[t][rep] == rep)
            envelope = verify_characters(centralizer)
            rank += len(tables[centralizer]["dimensions"])
            for x, s in trans.items():
                envelopes[x] = {conj[s][t]: v for t, v in envelope.items()}
        r = len(orb)
        bounds, by_output = [], []
        for k, (z, tr) in enumerate(orb):
            total = [[0] * r for _ in range(r)]
            for t, ez in envelopes[z].items():
                for x in whole:
                    if t in envelopes[x]:
                        y = mul[inv[x]][z]
                        total[orbit_of[x]][orbit_of[y]] += envelopes[x][t] * envelopes[y][t] * ez
            den = len(envelopes[z])
            bound = [[v // den for v in row] for row in total]
            maximum = max(max(row) for row in bound)
            bounds.append(bound)
            by_output.append({"representative": z, "cycle_type": cycle_type(elements[z]),
                "orbit_size": len(tr), "stabilizer_order": den, "upper_bound": maximum})
        return {"rank": rank, "max_upper_bound": max(x["upper_bound"] for x in by_output),
                "by_output_orbit": by_output, "upper_bounds_output_first": bounds}

    bulk = envelope_bound(whole)
    wall = envelope_bound(h)
    assert bulk["rank"] == 92 and bulk["max_upper_bound"] == 13
    assert wall["rank"] == 74 and wall["max_upper_bound"] == 40

    types = [cycle_type(x) for x in elements]
    five = [i for i, t in enumerate(types) if t == (5, 1)]
    six = [i for i, t in enumerate(types) if t == (6,)]
    z = pos[(1, 2, 3, 4, 0, 5)]  # (1 2 3 4 5), fixes 6.
    assert all(conj[t][z] != z for t in h if t != unit)
    pairs = [(x, mul[inv[x]][z]) for x in six if types[mul[inv[x]][z]] == (6,)]
    assert len(pairs) == 40
    centralizer = [t for t in whole if conj[t][z] == z]
    fixed_counts = [sum(conj[t][x] == x and types[mul[inv[x]][z]] == (5, 1) for x in five)
                    for t in centralizer]
    assert sorted(fixed_counts) == [3, 3, 3, 3, 53]
    assert sum(fixed_counts) // len(centralizer) == 13
    result = {"verdict": "C15 is false for an actual connected etale algebra",
        "algebra": {"group": "S6", "subgroup": "point stabilizer S5", "length": 2, "dimension": 6},
        "bulk": bulk, "wall": wall, "wall_coefficient": {"output_permutation_zero_based": elements[z],
        "input_fluxes": ["6-cycle", "6-cycle"], "output_flux": "5-cycle containing point 1",
        "pairs_zero_based": [[elements[a], elements[b]] for a, b in pairs], "value": 40},
        "bulk_attainment": {"fluxes": ["5-cycle"] * 3, "all_charges": "trivial",
                             "fixed_counts": fixed_counts, "value": 13},
        "cyclotomic_order": 60, "cyclotomic_polynomial_ascending": PHI,
        "character_certificates": certificates,
        "checks": {"independent_permutations": True, "characteristic_zero_characters": True,
                   "all_character_tables_certified": True, "all_fusion_coefficients_bounded": True,
                   "bulk_bound_attained": True, "wall_bound_attained": True,
                   "strict_violation": 40 > 2 * 13}}
    (OUT / "S6_independent_certificate.json").write_text(json.dumps(result, indent=2) + "\n")
    print("INDEPENDENT CERTIFICATE: M(bulk)=13, M(wall)=40, L=2; 40 > 26.")
    print("Certified", len(certificates), "character tables over Q(zeta_60).")
    print("Bulk per-flux upper bounds:", [(x["cycle_type"], x["upper_bound"]) for x in bulk["by_output_orbit"]])


if __name__ == "__main__":
    main()
