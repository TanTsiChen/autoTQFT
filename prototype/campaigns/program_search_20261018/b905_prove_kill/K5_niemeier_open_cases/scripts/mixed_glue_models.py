"""Uniform discriminant-glue and component data for the eight other open types.

This constructs even unimodular root extensions without extra roots and
exhausts diagram/permutation stabilizers. These finite necessary bounds
do not claim to classify projective inner embeddings.
"""
import sys
sys.dont_write_bytecode = True
from collections import Counter
from fractions import Fraction
from itertools import permutations, product
from math import isqrt, lcm
import json
import os
from pathlib import Path
import numpy as np
from binary import basis, fixed_space, quadratic_profile, span
from a1_outer_bound import elementary_subgroups, orbit_masks

ROOT = Path(__file__).resolve().parents[1]
CASES = {
    "A5^4D4": [("A", 5)]*4+[("D", 4)],
    "A7^2D5^2": [("A", 7)]*2+[("D", 5)]*2,
    "A9^2D6": [("A", 9)]*2+[("D", 6)],
    "A11D7E6": [("A", 11), ("D", 7), ("E", 6)],
    "A15D9": [("A", 15), ("D", 9)],
    "A17E7": [("A", 17), ("E", 7)],
    "D8^3": [("D", 8)]*3,
    "D10E7^2": [("D", 10), ("E", 7), ("E", 7)],
}
EXPECTED_OUTER = dict(zip(CASES, (48, 8, 4, 2, 2, 2, 6, 2)))


def factor(kind, n):
    if kind == "A":
        size = n+1
        norms = [Fraction(k*(n+1-k), n+1) for k in range(size)]
        diagram = [tuple(range(size)), tuple((-k) % size for k in range(size))]
        rank = 4 if n == 3 else 2 if n == 1 else n
    elif kind == "D":
        size = 4
        norms = [Fraction(0), Fraction(1), Fraction(n, 4), Fraction(n, 4)] if n % 2 == 0 else [Fraction(0), Fraction(n, 4), Fraction(1), Fraction(n, 4)]
        diagram = [(0,)+p for p in permutations((1, 2, 3))] if n == 4 else ([(0, 1, 2, 3), (0, 1, 3, 2)] if n % 2 == 0 else [(0, 1, 2, 3), (0, 3, 2, 1)])
        rank = 2*n-2
    else:
        size = 3 if n == 6 else 2
        norms = [Fraction(0), Fraction(4, 3), Fraction(4, 3)] if n == 6 else [Fraction(0), Fraction(3, 2)]
        diagram = [(0, 1, 2), (0, 2, 1)] if n == 6 else [(0, 1)]
        rank = 6 if n == 6 else 8
    return {"kind": kind, "rank": n, "size": size, "norms": norms,
            "diagrams": diagram, "adjoint_2_rank": rank,
            "xor_addition": kind == "D" and n % 2 == 0}


def construct(name, types):
    factors = [factor(*t) for t in types]
    words = list(product(*(range(f["size"]) for f in factors)))
    index = {w: i for i, w in enumerate(words)}
    zero = index[tuple(0 for _ in factors)]
    assert zero == 0
    add_word = lambda a, b: tuple((x ^ y) if f["xor_addition"] else (x+y) % f["size"] for x, y, f in zip(a, b, factors))
    add = lambda a, b: index[add_word(words[a], words[b])]
    norm = [sum(f["norms"][x] for f, x in zip(factors, w)) for w in words]
    valid = {i for i, q in enumerate(norm) if q.denominator == 1 and q.numerator % 2 == 0 and (i == 0 or q >= 4)}
    target = isqrt(len(words))
    assert target*target == len(words)
    cycles = {}
    for v in sorted(valid-{0}):
        cycle, x = [0], v
        while x:
            cycle.append(x)
            x = add(x, v)
        if set(cycle) <= valid:
            cycles[v] = cycle
    candidates = sorted(cycles, key=lambda v: (-len(cycles[v]), v))
    nodes = 0
    def search(elements, gens):
        nonlocal nodes
        nodes += 1
        if len(elements) == target:
            return sorted(elements), gens
        for v in candidates:
            if v in elements:
                continue
            enlarged = {add(a, b) for a in elements for b in cycles[v]}
            if len(enlarged) > target or target % len(enlarged) or not enlarged <= valid:
                continue
            answer = search(enlarged, gens+[v])
            if answer is not None:
                return answer
        return None
    answer = search({0}, [])
    assert answer is not None, name
    code, generators = answer
    cs = set(code)
    ci = {c: i for i, c in enumerate(code)}
    assert all(add(a, b) in cs for a in code for b in code)
    # The evenness test plus closure also certifies isotropy by polarization.
    assert all((norm[add(a, b)]-norm[a]-norm[b]).denominator == 1 for a in code for b in code)
    quotient = {}
    for a in range(len(words)):
        if a not in quotient:
            coset = {add(a, c) for c in code}
            representative = min(coset)
            quotient.update({x: representative for x in coset})
    center2 = sorted({quotient[a] for a in range(len(words)) if add(a, a) in cs})
    basis_center, coordinate = [], {0: 0}
    for a in center2:
        if a in coordinate:
            continue
        bit = 1 << len(basis_center)
        coordinate.update({quotient[add(x, a)]: k ^ bit for x, k in list(coordinate.items())})
        basis_center.append(a)
    assert set(coordinate) == set(center2)
    anom = {coordinate[a]: int(2*norm[a]) % 2 for a in center2}
    assert all((2*norm[a]).denominator == 1 for a in center2)
    # Check independence of the representative for every central coset.
    for a in center2:
        assert all((2*norm[add(a, c)]).denominator == 1 and int(2*norm[add(a, c)]) % 2 == anom[coordinate[a]] for c in code)
    automorphisms = []
    for perm in permutations(range(len(types))):
        if any(types[i] != types[perm[i]] for i in range(len(types))):
            continue
        for diagrams in product(*(f["diagrams"] for f in factors)):
            def action(a):
                new = [0]*len(types)
                for i, x in enumerate(words[a]):
                    new[perm[i]] = diagrams[i][x]
                return index[tuple(new)]
            if all(action(g) in cs for g in generators):
                ap = tuple(ci[action(c)] for c in code)+tuple(len(code)+j for j in perm)
                matrix = [coordinate[quotient[action(a)]] for a in basis_center]
                automorphisms.append({"permutation": perm, "diagrams": diagrams,
                                      "code_action": ap, "center2_matrix": matrix})
    assert len(automorphisms) == EXPECTED_OUTER[name], (name, len(automorphisms))
    identity = tuple(range(len(code)+len(types)))
    automorphisms.sort(key=lambda a: (a["code_action"] != identity, a["code_action"]))
    aps = [a["code_action"] for a in automorphisms]
    assert len(set(aps)) == len(aps) and aps[0] == identity
    lookup = {a: i for i, a in enumerate(aps)}
    table = np.array([[lookup[tuple(b[x] for x in a)] for b in aps] for a in aps], dtype=np.uint16)
    orders = []
    for i in range(len(aps)):
        x, order = i, 1
        while x:
            x = int(table[x, i]); order += 1
        orders.append(order)
    records = []
    for gens, group in elementary_subgroups(table, orders):
        fixed = fixed_space([automorphisms[g]["center2_matrix"] for g in gens], len(basis_center))
        cp = quadratic_profile(fixed, lambda x: anom[x])
        orbits = orbit_masks(gens, [a["permutation"] for a in automorphisms], len(types))
        adj = sum(factors[(m & -m).bit_length()-1]["adjoint_2_rank"] for m in orbits)
        bound = len(gens)+cp["witt_index"]+adj
        records.append({"rank": len(gens), "generator_indices": gens,
                        "orbit_masks": orbits, "fixed_center_quadratic_profile": cp,
                        "adjoint_orbit_rank_bound": adj, "total_rank_upper_bound": bound,
                        "rank16_excluded_for_this_image": bound <= 15})
    return {"lattice": name, "finite_module_bound": "INSUFFICIENT", "root_factors": types,
            "discriminant_order": len(words), "glue_order": len(code),
            "glue_generators": [words[g] for g in generators], "glue_code": [words[c] for c in code],
            "minimum_nonzero_glue_norm": str(min(norm[c] for c in code if c)),
            "search_nodes": nodes, "center2_basis_representatives": [words[a] for a in basis_center],
            "center2_anomaly_values": [anom[i] for i in range(len(center2))],
            "full_component_group_order": len(automorphisms), "component_automorphisms": automorphisms,
            "component_images": len(records), "excluded_component_images": sum(r["rank16_excluded_for_this_image"] for r in records),
            "subgroups": records,
            "scope": "Exact glue, central anomaly and complete component enumeration. Ordinary local adjoint ranks only; projective anomaly-free inner rank is still unresolved."}


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    results = []
    for name, types in CASES.items():
        result = construct(name, types)
        results.append(result)
        print(json.dumps({k: result[k] for k in ("lattice", "glue_order", "search_nodes", "full_component_group_order", "component_images", "excluded_component_images")}), flush=True)
    (ROOT / "results/mixed_glue_models.json").write_text(json.dumps({
        "scope": "Finite module bounds alone are insufficient; current global verdicts are in verdicts.json.",
        "cases": results}, indent=2)+"\n")


if __name__ == "__main__":
    main()
