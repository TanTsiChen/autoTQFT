"""Exact component-image bounds for A3^8, D4^6, and D6^4.

Construct glue codes, a subgroup containing a full Sylow 2-subgroup of the
glue automorphism group, and all its elementary abelian subgroups. A bound
above 15 is explicitly unresolved. No lifting or inner-group completeness
claim is inferred from this finite component-image enumeration.
"""
import sys
sys.dont_write_bytecode = True
from collections import Counter
from itertools import permutations, product
import json
from pathlib import Path
import numpy as np
from binary import basis, span
from a1_outer_bound import elementary_subgroups, orbit_masks

ROOT = Path(__file__).resolve().parents[1]
FM = [[0, 0, 0, 0], [0, 1, 2, 3], [0, 2, 3, 1], [0, 3, 1, 2]]


def encode(word):
    return sum(x << (2 * i) for i, x in enumerate(word))


def decode(word, n):
    return tuple((word >> (2 * i)) & 3 for i in range(n))


def compose(p, q):
    return tuple(q[x] for x in p)


def permutation_group(generators):
    identity = tuple(range(len(generators[0])))
    elements = [identity]
    known = {identity}
    for p in elements:
        for g in generators:
            q = compose(p, g)
            if q not in known:
                known.add(q)
                elements.append(q)
    index = {p: i for i, p in enumerate(elements)}
    table = np.array([[index[compose(p, q)] for q in elements] for p in elements], dtype=np.uint16)
    orders = []
    for i in range(len(elements)):
        v, order = i, 1
        while v:
            v = int(table[v, i])
            order += 1
        orders.append(order)
    return elements, table, orders


def action_permutation(code, transform, component_permutation):
    index = {c: i for i, c in enumerate(code)}
    return tuple(index[transform(c)] for c in code) + tuple(len(code) + j for j in component_permutation)


def octacode():
    G = [[1, 0, 0, 0, 2, 1, 1, 1], [0, 1, 0, 0, 3, 2, 1, 3],
         [0, 0, 1, 0, 3, 3, 2, 1], [0, 0, 0, 1, 3, 1, 3, 2]]
    mapping = {encode([sum(a[i] * G[i][j] for i in range(4)) % 4 for j in range(8)]): a
               for a in product(range(4), repeat=4)}
    code = sorted(mapping)
    code_set = set(code)
    assert len(code) == 256
    norms = Counter(sum((0, 3, 4, 3)[x] for x in decode(c, 8)) for c in code)
    assert norms == {0: 1, 16: 126, 24: 128, 32: 1}
    # These labels identify the residual Hamming code with affine 3-space.
    labels = [sum((G[i][j] % 2) << i for i in range(3)) for j in range(8)]
    assert len(set(labels)) == 8
    inv = {v: i for i, v in enumerate(labels)}
    component_gens = [tuple(inv[v ^ (1 << i)] for v in labels) for i in range(3)]
    component_gens += [tuple(inv[v ^ (((v >> (i + 1)) & 1) << i)] for v in labels) for i in range(2)]
    code_gens = [encode(g) for g in G]
    generator_perms = []
    for perm in component_gens + [tuple(range(8))]:
        lifts = []
        for signs in range(256):
            def transform(word, perm=perm, signs=signs):
                old = decode(word, 8)
                new = [0] * 8
                for i in range(8):
                    new[perm[i]] = ((-1 if (signs >> i) & 1 else 1) * old[i]) % 4
                return encode(new)
            if all(transform(g) in code_set for g in code_gens):
                lifts.append(action_permutation(code, transform, perm))
        assert len(lifts) == 2
        generator_perms += lifts
    coefficients_mod2 = {c: sum((a[i] % 2) << i for i in range(4)) for c, a in mapping.items()}
    return {"name": "A3^8", "code": code, "code_basis": code_gens,
            "center_dual_coordinates": coefficients_mod2, "center_dimension": 4,
            "components": 8, "adjoint_rank": 4, "generators": generator_perms,
            "expected_group_order": 128, "full_outer_order": 2688,
            "norm_denominator": 4, "glue_minimum_norm_numerator": 16,
            "description": "Octacode over Z/4; inverse image of an affine Sylow has order 128 in 2.AGL3(2)."}


def hexacode():
    G = [[1, 0, 0, 1, 1, 1], [0, 1, 0, 1, 2, 3], [0, 0, 1, 1, 3, 2]]
    code = sorted({encode([FM[a][G[0][j]] ^ FM[b][G[1][j]] ^ FM[c][G[2][j]] for j in range(6)])
                   for a, b, c in product(range(4), repeat=3)})
    code_set = set(code)
    cb = [encode([FM[a][x] for x in g]) for g in G for a in (1, 2)]
    assert len(code) == 64 and Counter(sum(bool(x) for x in decode(c, 6)) for c in code) == {0: 1, 4: 45, 6: 18}
    maps = {word: i for i, word in enumerate(span(cb))}
    perms = []
    for a, b in ((0, 1), (2, 3), (4, 5)):
        p = list(range(6)); p[a], p[b] = p[b], p[a]
        perms.append(tuple(p))
    perms += [(2, 3, 0, 1, 4, 5), tuple(range(6))]
    generators = []
    for perm in perms:
        lifts = []
        for frobenius in (False, True):
            for scales in product((1, 2, 3), repeat=6):
                def transform(word, perm=perm, scales=scales, frobenius=frobenius):
                    old = decode(word, 6)
                    new = [0] * 6
                    for i in range(6):
                        x = FM[old[i]][old[i]] if frobenius else old[i]
                        new[perm[i]] = FM[scales[i]][x]
                    return encode(new)
                if all(transform(g) in code_set for g in cb):
                    lifts.append(action_permutation(code, transform, perm))
        assert len(lifts) == 3
        generators += lifts
    return {"name": "D4^6", "code": code, "code_basis": cb,
            "center_dual_coordinates": maps, "center_dimension": 6,
            "components": 6, "adjoint_rank": 6, "generators": generators,
            "expected_group_order": 48, "full_outer_order": 2160,
            "norm_denominator": 1, "glue_minimum_norm_numerator": 4,
            "description": "Hexacode; inverse image of a Sylow of S6 has odd index 45 in 3.S6."}


def d6_glue():
    norm = lambda w: sum((0, 2, 3, 3)[x] for x in decode(w, 4))
    valid = {w for w in range(256) if norm(w) % 4 == 0 and (w == 0 or norm(w) >= 8)}
    def search(gens, elements):
        if len(gens) == 4:
            return gens, elements
        for w in sorted(valid - elements):
            if gens and w <= gens[-1]:
                continue
            coset = {w ^ x for x in elements}
            if min(coset) != w or not coset <= valid:
                continue
            answer = search(gens + [w], elements | coset)
            if answer is not None:
                return answer
        return None
    cb, cs = search([], {0})
    code = sorted(cs)
    assert len(code) == 16
    maps = {word: i for i, word in enumerate(span(cb))}
    generators = []
    for perm in permutations(range(4)):
        for signs in range(16):
            def transform(word, perm=perm, signs=signs):
                old = decode(word, 4)
                new = [0] * 4
                for i in range(4):
                    x = old[i]
                    if (signs >> i) & 1 and x >= 2:
                        x ^= 1  # diagram involution exchanges the two spinor classes
                    new[perm[i]] = x
                return encode(new)
            if all(transform(g) in cs for g in cb):
                generators.append(action_permutation(code, transform, perm))
    assert len(generators) == 24
    return {"name": "D6^4", "code": code, "code_basis": cb,
            "center_dual_coordinates": maps, "center_dimension": 4,
            "components": 4, "adjoint_rank": 10, "generators": generators,
            "expected_group_order": 24, "full_outer_order": 24,
            "norm_denominator": 2, "glue_minimum_norm_numerator": min(norm(w) for w in cs if w),
            "description": "An even self-dual glue code with minimum glue norm 4; its full diagram/permutation stabilizer is S4."}


def analyze(model):
    elements, table, orders = permutation_group(model["generators"])
    assert len(elements) == model["expected_group_order"]
    assert model["full_outer_order"] // len(elements) % 2 == 1
    code = model["code"]
    n = len(code)
    indices = {c: i for i, c in enumerate(code)}
    d = model["center_dimension"]
    coordinate_map = model["center_dual_coordinates"]
    matrices = [[coordinate_map[code[p[indices[g]]]] for g in model["code_basis"]] for p in elements]
    assert matrices[0] == [1 << i for i in range(d)]
    component_perms = [tuple(p[n + i] - n for i in range(model["components"])) for p in elements]
    rows = []
    counts = Counter()
    for gens, subgroup in elementary_subgroups(table, orders):
        rank = len(gens)
        assert len(subgroup) == 2 ** rank
        # Center[2] is dual to C/2C. Fixed dual dimension is the dimension
        # of coinvariants, not automatically the primal fixed dimension.
        center_fixed = d - len(basis([matrices[g][i] ^ (1 << i) for g in gens for i in range(d)]))
        masks = orbit_masks(gens, component_perms, model["components"])
        upper = rank + center_fixed + model["adjoint_rank"] * len(masks)
        row = {"rank": rank, "generator_indices": gens, "orbit_sizes": sorted(m.bit_count() for m in masks),
               "center_fixed_dimension": center_fixed, "total_rank_upper_bound": upper,
               "rank16_excluded_for_this_image": upper <= 15}
        rows.append(row)
        counts[rank] += 1
    out = {"lattice": model["name"], "global_verdict": "OPEN", "description": model["description"],
           "cover_group_order": len(elements), "full_outer_order": model["full_outer_order"],
           "cover_group_odd_index": model["full_outer_order"] // len(elements),
           "center_2_rank": d, "local_adjoint_2_rank": model["adjoint_rank"],
           "glue_code": code, "glue_basis": model["code_basis"],
           "minimum_glue_norm": model["glue_minimum_norm_numerator"] / model["norm_denominator"],
           "generator_permutations": model["generators"], "group_elements": elements,
           "center_dual_matrices": matrices, "counts_by_rank": dict(sorted(counts.items())),
           "elementary_images": len(rows), "excluded_images": sum(r["rank16_excluded_for_this_image"] for r in rows),
           "unresolved_images": sum(not r["rank16_excluded_for_this_image"] for r in rows),
           "subgroups": rows,
           "scope": "All elementary images in an odd-index subgroup of the full component group. Each upper bound applies to every lift. Remaining bounds do not exclude rank 16."}
    path = ROOT / "results" / (model["name"].replace("^", "_") + "_outer_bound.json")
    path.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k in ("lattice", "global_verdict", "cover_group_order", "counts_by_rank", "elementary_images", "excluded_images", "unresolved_images")}, indent=2))


if __name__ == "__main__":
    for constructor in (hexacode, octacode, d6_glue):
        analyze(constructor())
