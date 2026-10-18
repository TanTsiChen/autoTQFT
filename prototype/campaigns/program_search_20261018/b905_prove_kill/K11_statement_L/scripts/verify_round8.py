"""Independent set/RREF and XOR verification of the round-eight theorem.

Does not import the producer or its elimination/enumeration routines. It
exhausts the finite orbit coverage and checks explicit linear contradictions,
not a second assertion that a solver found no solution.
"""
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]


def words(rows):
    values = {0}
    for row in rows:
        values |= {v ^ row for v in values}
    return frozenset(values)


def dot(x, y):
    return (x & y).bit_count() % 2


def rref_spaces(n, dimension):
    # Least-column pivots, unlike the producer's highest-pivot growth.
    for pivots in combinations(range(n), dimension):
        free = [(i, j) for i, p in enumerate(pivots) for j in range(p+1, n) if j not in pivots]
        for code in range(1 << len(free)):
            rows = [1 << p for p in pivots]
            for bit, (i, j) in enumerate(free):
                if code >> bit & 1:
                    rows[i] |= 1 << j
            yield rows


def annihilator(space, dimension):
    return frozenset(v for v in range(1 << dimension) if all(dot(v, x) == 0 for x in space))


def apply(word, permutation):
    result = 0
    for source, target in enumerate(permutation):
        if word & (1 << source):
            result |= 1 << target
    return result


def transformed(space, permutation):
    return frozenset(apply(v, permutation) for v in space)


def subspaces_inside(space, dimension):
    level = {frozenset([0])}
    for _ in range(dimension):
        following = set()
        for old in level:
            for v in space - old:
                following.add(frozenset(old | {x ^ v for x in old}))
        level = following
    return level


def equation_rows(B, Z_rows, masks, parity):
    # Reconstruct the producer's free-coordinate order by exhaustive dual
    # membership; no row reduction or solver is used for the certificate.
    Z = words(Z_rows)
    dual = annihilator(Z, 8)
    pivots = {row.bit_length()-1 for row in Z_rows}
    free_mask = sum(1 << j for j in range(8) if j not in pivots)
    dual_rows = []
    for j in range(8):
        if j not in pivots:
            choices = [v for v in dual if v & free_mask == 1 << j]
            assert len(choices) == 1
            dual_rows.append(choices[0])
    negative = [sum(mask for i, mask in enumerate(masks) if (b >> i) % 2) for b in B]
    rows = []
    for j, sign in enumerate(negative):
        for v in dual_rows:
            equation = dot(v & sign, parity)
            for coordinate in range(8):
                if v >> coordinate & 1 and not sign >> coordinate & 1:
                    equation ^= 1 << (1+8*j+coordinate)
            rows.append(equation)
    for j, sign in enumerate(negative):
        for k in range(j):
            for v in dual_rows:
                equation = 0
                for coordinate in range(8):
                    if v >> coordinate & 1:
                        if negative[k] >> coordinate & 1:
                            equation ^= 1 << (1+8*j+coordinate)
                        if sign >> coordinate & 1:
                            equation ^= 1 << (1+8*k+coordinate)
                rows.append(equation)
    return rows


def orbit_obstruction():
    source = json.loads((ROOT / "results/round4_toral_orbit.json").read_text())
    family = next(f for f in source["families"] if f["t"] == 4)
    histogram = Counter()
    assert (family["c"], family["r"], family["b"], family["k"]) == (32, 20, 16, 4)
    for record in family["vertices"]:
        U = words(record["U_basis"])
        assert len(U) == 16
        assert all(sum(((v >> (2*j)) & 1)*((v >> (2*j+1)) & 1) for j in range(4)) % 2 == 0 for v in U)
        half = {sum((((v >> (2*j)) ^ (v >> (2*j+1))) & 1) << j for j in range(4)) for v in U}
        s = len(half).bit_length()-1
        assert 1 <= s <= 4
        factors = [2]*(32-2*s)+[4]*s
        assert record["glue_invariant_factors"] == factors
        histogram[s] += 1
    assert len(family["vertices"]) == 270
    assert dict(histogram) == {4: 128, 3: 112, 2: 28, 1: 2}
    return dict(sorted(histogram.items()))


def verify_shifts(records):
    import sympy as sp
    counts = 0
    for record in records:
        G = sp.Matrix(record["gram"])
        n, a = record["rank"], record["a"]
        assert G.rows == G.cols == n and G == G.T
        assert all(G[:j, :j].det() > 0 for j in range(1, n+1))
        assert all(G[i, i] % 2 == 0 for i in range(n))
        assert G.det() == 2**a
        twice_inverse = 2*G.inv()
        assert all(x.q == 1 for x in twice_inverse)
        P = [[int(twice_inverse[i, j]) for j in range(n)] for i in range(n)]
        assert record["epsilon"] == int(any(P[i][i] % 2 for i in range(n)))
        histogram = Counter()
        for b in product([0, 1], repeat=n):
            if any((sum(P[i][j]*b[j] for j in range(n))+P[i][i]) % 2 for i in range(n)):
                continue
            numerator = sum(b[i]*P[i][j]*b[j] for i in range(n) for j in range(n))-n
            assert numerator % 4 == 0
            histogram[(numerator // 4) % 2] += 1
        assert histogram[0] == record["type_zero_fixed_characters"]
        assert histogram[1] == record["type_one_fixed_characters"]
        assert sum(histogram.values()) == record["square_compatible_fixed_characters"] == 2**(n-a)
        assert histogram[0]-histogram[1] == 2**((n-a)//2)
        counts += sum(histogram.values())
    return counts


def verify_higher_boundary(record):
    triples = [[1, 1, 1], [7, 1, 1], [4, 2, 0], [4, 2, 0], [8, 2, 0], [8, 2, 0]]
    assert record["triples"] == triples and sum(t[0] for t in triples) == 32
    assert all(a <= min(n, 32-n, 5) and (n-a) % 2 == 0 for n, a, e in triples)
    H = words(record["H_basis"])
    assert H == words([3, 20, 40, 320, 640]) and len(H) == 32
    tables = record["discriminant_q_numerators_mod4"]
    masks, offset = [], 0
    for _, a, _ in triples:
        masks.append(((1 << a)-1) << offset)
        offset += a
    def quadratic(v):
        offset = value = 0
        for (_, a, _), table in zip(triples, tables):
            value += table[(v >> offset) % (1 << a)]
            offset += a
        return value % 4
    assert all(quadratic(v) == 0 for v in H)
    for i, table in enumerate(tables):
        gauss = (table.count(0)-table.count(2), table.count(1)-table.count(3))
        assert gauss == [(1, 1), (1, -1), (-2, 0), (-2, 0), (2, 0), (2, 0)][i]
    assert all(not any(v and v & mask == v for v in H) for mask in masks)
    fixed = {v for v in H if all(v & mask in H for mask in masks)}
    assert fixed == {0}
    ts = record["radical_phase_functionals_on_image_generators"]
    parity = record["parity_functional"]
    assert parity == 3 and ts == [2, 1, 0, 0, 0, 0]
    generated = [parity]
    for b in range(64):
        t = sign = 0
        for j in range(6):
            if b >> j & 1:
                t ^= ts[j]
                sign ^= masks[j]
        q = (t & (1023 ^ sign)) ^ (parity & sign)
        assert all(dot(q, x) == 0 for x in H)
        generated.append(q)
    assert words(generated) == words(record["Z_basis"]) == frozenset([0, 3])
    assert record["radical_bound_on_r"] == 6+16-1 == 21
    assert record["full_action_or_KILL"] is False


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    data = json.loads((ROOT / "results/round8_elementary.json").read_text())
    expected_types = [([1]*8, []), ([2]+[1]*6, []), ([2]+[1]*6, [0]),
                      ([3]+[1]*5, []), ([2, 2]+[1]*4, []),
                      ([2, 2]+[1]*4, [0]), ([2, 2]+[1]*4, [0, 1])]
    assert [(x["lengths"], x["alternating_blocks"]) for x in data["configurations"]] == expected_types
    all_four_spaces = list(rref_spaces(8, 4))
    assert len(all_four_spaces) == 200787
    total_cases = total_labelled = total_xors = 0
    audit = []
    for configuration in data["configurations"]:
        lengths = configuration["lengths"]
        alternating = set(configuration["alternating_blocks"])
        h = len(lengths)
        starts, total = [], 0
        for n in lengths:
            starts.append(total)
            total += n
        assert total == 8
        pairing = list(range(8))
        for i in alternating:
            p = starts[i]
            pairing[p:p+2] = [p+1, p]
        parity = sum(1 << i for i in range(8) if pairing[i] == i)
        assert parity == configuration["parity_functional"]
        assert pairing == configuration["bilinear_pairing_permutation"]
        masks = [((1 << n)-1) << p for n, p in zip(lengths, starts)]
        glues = set()
        before = 0
        for rows in all_four_spaces:
            if any(dot(apply(v, pairing), w) for v in rows for w in rows):
                continue
            before += 1
            H = words(rows)
            if any(any(v and v & mask == v for v in H) for mask in masks):
                continue
            glues.add(H)
        assert before == 135 and len(glues) == configuration["saturated_glues"]
        permutations_ = []
        for block in permutations(range(h)):
            if any((lengths[i], i in alternating) != (lengths[j], j in alternating) for i, j in enumerate(block)):
                continue
            coordinates = [0]*8
            for i, j in enumerate(block):
                for k in range(lengths[i]):
                    coordinates[starts[i]+k] = starts[j]+k
            permutations_.append((block, coordinates))
        relations = {d: {words(rows) for rows in rref_spaces(h, d)
                         if not any(v.bit_count() == 2 for v in words(rows))} for d in range(h-5)}
        assert {str(h-d): len(v) for d, v in relations.items()} == configuration["image_counts_by_rank"]
        by_H = defaultdict(list)
        for record in configuration["records"]:
            by_H[words(record["H_basis"])].append(record)
        assert len(by_H) == configuration["glue_orbits"]
        covered_glues = set()
        counts = Counter()
        for H, records in by_H.items():
            orbit = {transformed(H, coordinates) for _, coordinates in permutations_}
            assert H in glues and orbit <= glues and covered_glues.isdisjoint(orbit)
            covered_glues |= orbit
            automorphisms = [block for block, coordinates in permutations_ if transformed(H, coordinates) == H]
            covered_relations = {d: set() for d in relations}
            H_ann = annihilator(H, 8)
            assert parity in H_ann
            Z_spaces = {z: {Z for Z in subspaces_inside(H_ann, z) if parity in Z} for z in (1, 2, 3)}
            for record in records:
                C = words(record["image_relation_basis"])
                d = len(record["image_relation_basis"])
                image_orbit = {transformed(C, block) for block in automorphisms}
                assert image_orbit <= relations[d] and covered_relations[d].isdisjoint(image_orbit)
                covered_relations[d] |= image_orbit
                B = words(record["B_basis"])
                assert B == annihilator(C, h)
                b = len(record["B_basis"])
                assert b == h-d and 6 <= b <= 8
                assert record["glue_orbit_size"] == len(orbit)
                assert record["image_orbit_size"] == len(image_orbit)
                fixed = set(H)
                for v in B:
                    sign = sum(mask for i, mask in enumerate(masks) if v >> i & 1)
                    fixed &= {x for x in H if x & sign in H}
                assert fixed == {0} and record["fixed_glue_basis"] == []
                max_z = record["maximum_Z_dimension_for_a_violation"]
                assert max_z == b-5
                excluded = record["excluded_Z_spaces"]
                assert {words(x["Z_basis"]) for x in excluded} == Z_spaces[max_z]
                assert len(excluded) == len(Z_spaces[max_z])
                for certificate in excluded:
                    rows = equation_rows(record["B_basis"], certificate["Z_basis"], masks, parity)
                    assert len(rows) == certificate["equations"]
                    dependency = int(certificate["xor_contradiction"], 16)
                    assert 0 < dependency < 1 << len(rows)
                    value = 0
                    for i, row in enumerate(rows):
                        if dependency >> i & 1:
                            value ^= row
                    assert value == 1  # exactly 0=1, without solving the system
                    total_xors += 1
                counts[b] += len(orbit)*len(image_orbit)
                total_cases += 1
            assert covered_relations == relations
        assert covered_glues == glues
        assert {str(k): v for k, v in counts.items()} == configuration["labelled_counts_by_image_rank"]
        total_labelled += sum(counts.values())
        audit.append({"lengths": lengths, "alternating_blocks": sorted(alternating),
                      "glues": len(glues), "orbit_representatives": len(configuration["records"]),
                      "labelled_cases": sum(counts.values())})
        print(json.dumps(audit[-1]), flush=True)
    assert (total_cases, total_labelled, total_xors) == (266, 1074339, 416)
    assert data["representative_cases"] == total_cases
    assert data["labelled_cases"] == total_labelled
    assert data["inconsistent_linear_systems"] == total_xors
    histogram = orbit_obstruction()
    shift_characters = verify_shifts(data["shift_space_examples"])
    verify_higher_boundary(data["higher_glue_boundary_example"])
    result = {"status": "passed", "python": sys.executable,
        "method": "independent least-pivot RREF, explicit subspace sets, orbit partitions, and XOR certificates; no producer import",
        "rref_four_spaces_checked_per_bilinear_type": len(all_four_spaces),
        "bilinear_types": len(audit), "representative_cases": total_cases,
        "labelled_cases_covered": total_labelled, "linear_contradictions_checked": total_xors,
        "nonzero_fixed_glue_survivors": 0, "elementary_d4_excluded_at_c32": True,
        "proved_glue_range_with_inherited_low_charge_inputs": "d <= 4",
        "toral_orbit_vertices_without_elementary_glue": 270,
        "rank32_order_four_factor_histogram": histogram,
        "shift_space_models": len(data["shift_space_examples"]),
        "square_compatible_fixed_characters_checked": shift_characters,
        "d5_triple_and_radical_assignment_checked": True,
        "d5_boundary_example_is_a_KILL": False,
        "rank32_settled": False, "rank32_remaining_glue": "d >= 5", "KILL": False,
        "configurations": audit,
        "result_sha256": {name: hashlib.sha256((ROOT / "results" / name).read_bytes()).hexdigest()
                          for name in ["round8_elementary.json", "round4_toral_orbit.json"]}}
    (ROOT / "results/round8_verification.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({k: v for k, v in result.items() if k not in ["configurations", "result_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
