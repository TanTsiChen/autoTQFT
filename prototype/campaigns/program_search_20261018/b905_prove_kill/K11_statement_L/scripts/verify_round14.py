"""Independent round-14 verification; no producer or lattice-helper imports."""
from collections import Counter, deque
from itertools import combinations, permutations, product
from math import comb, prod
from pathlib import Path
import hashlib
import json
import sys

import numpy as np
from numba import njit
import sympy as sp
from sympy.matrices.normalforms import smith_normal_form

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round14"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(name):
    return json.loads((OUT / name).read_text())


def span(rows):
    values = {0}
    for row in rows:
        values |= {v ^ row for v in values}
    return values


def rank(rows):
    pivots = {}
    for v in rows:
        while v:
            low = v & -v
            if low not in pivots:
                pivots[low] = v
                break
            v ^= pivots[low]
    return len(pivots)


def mat(rows):
    return sp.Matrix([[sp.Rational(v) for v in row] for row in rows])


def vector(v, n):
    return sp.Matrix([(v >> j) & 1 for j in range(n)])


def mask(v):
    return sum((int(x) % 2) << j for j, x in enumerate(v))


def primitive(U):
    if U.cols:
        D = smith_normal_form(U.applyfunc(int), domain=sp.ZZ)
        assert all(abs(D[j, j]) == 1 for j in range(U.cols))


def phase_check(B, tests, masks, parity, dependency):
    """Rebuild each selected equation by variable indices; XOR must be 1."""
    width = 12
    negative = [sum(masks[i] for i in range(len(masks)) if b >> i & 1) for b in B]
    dep = int(dependency, 16)
    index = 0
    result = 0
    for j, m in enumerate(negative):
        for v in tests:
            if dep >> index & 1:
                coefficient = sum(1 << (width*j+i) for i in range(width) if v >> i & 1 and not m >> i & 1)
                rhs = sum(1 for i in range(width) if v >> i & 1 and m >> i & 1 and parity >> i & 1) % 2
                result ^= 2*coefficient+rhs
            index += 1
    for j, m in enumerate(negative):
        for k in range(j):
            for v in tests:
                if dep >> index & 1:
                    coefficient = sum(1 << (width*j+i) for i in range(width) if v >> i & 1 and negative[k] >> i & 1)
                    coefficient ^= sum(1 << (width*k+i) for i in range(width) if v >> i & 1 and m >> i & 1)
                    result ^= 2*coefficient
                index += 1
    assert dep.bit_length() <= index and result == 1


@njit
def verify_color_orbits(reps, sizes, transforms, choose):
    covered = np.zeros(choose[41, 6], dtype=np.uint8)
    for i in range(len(reps)):
        ranks = np.empty(len(transforms), dtype=np.int64)
        for j in range(len(transforms)):
            moved = np.sort(transforms[j, reps[i]])
            value = 0
            for k in range(6):
                value += choose[moved[k]+k, k+1]
            ranks[j] = value
        ranks.sort()
        last, size = -1, 0
        for value in ranks:
            if value != last:
                assert covered[value] == 0
                covered[value] = 1
                size += 1
            last = value
        assert size == sizes[i]
    assert np.all(covered == 1)
    return len(covered)


@njit
def verify_check_orbits(checks, sizes, maps):
    covered = np.zeros(1 << 22, dtype=np.uint8)
    total = 0
    for i in range(len(checks)):
        keys = np.empty(len(maps), dtype=np.int64)
        for j in range(len(maps)):
            a, b = maps[j, checks[i, 0]], maps[j, checks[i, 1]]
            values = np.sort(np.array([a, b, a ^ b]))
            keys[j] = (values[0] << 11) | values[1]
        keys.sort()
        last, size = -1, 0
        for key in keys:
            if key != last:
                assert not covered[key]
                covered[key] = 1
                size += 1
            last = key
        assert size == sizes[i]
        total += size
    return total


def elementary():
    D = read("elementary_d6_d12_b9.json")
    pair_types = [(a, b) for a in range(8) for b in range(a, 8)]
    lookup = {p: i for i, p in enumerate(pair_types)}
    maps = []
    for columns in permutations(range(1, 8), 3):
        if rank(columns) != 3:
            continue
        p = [0]*8
        for word in range(8):
            for j in range(3):
                if word >> j & 1:
                    p[word] ^= columns[j]
        maps.append([lookup[tuple(sorted((p[a], p[b])))] for a, b in pair_types])
    assert maps == D["GL3_color_maps"] and len(maps) == 168
    H = span(D["glue_basis"])
    assert len(H) == 64 and all(not (a & b).bit_count() % 2 for a in H for b in H)
    assert span(D["equation_test_vectors"]) == H
    reps, sizes, contradictions = [], [], 0
    for record in D["records"]:
        ps = record["pairs"]
        reps.append([lookup[tuple(p)] for p in ps])
        sizes.append(record["color_orbit_size"])
        assert len(record["models"]) == (1 if any(a == b for a, b in ps) else 2)
        for orientation, model in enumerate(record["models"]):
            oriented = [list(p) for p in ps]
            if orientation:
                oriented[0].reverse()
            checks = [sum(((a >> bit) & 1) << i | ((b >> bit) & 1) << (6+i)
                          for i, (a, b) in enumerate(oriented)) for bit in range(3)]
            if rank(checks) < 3:
                assert model["check_rank"] == rank(checks)
                continue
            assert model["checks"] == checks
            B = model["image_basis"]
            assert rank(B) == 9 and all(not (b & c).bit_count() % 2 for b in B for c in checks)
            phase_check(B, D["equation_test_vectors"], [1 << j for j in range(12)], 4095, model["xor_contradiction"])
            contradictions += 1
    choose = np.array([[comb(n, k) if k <= n else 0 for k in range(7)] for n in range(42)], dtype=np.int64)
    total = verify_color_orbits(np.array(reps), np.array(sizes), np.array(maps), choose)
    assert total == D["multisets_covered"] == comb(41, 6) and len(reps) == 31340
    assert contradictions == 37813 and D["feasible_models"] == 0
    print(json.dumps({"D12_phase_contradictions": contradictions, "color_multisets": total}), flush=True)

    M = read("elementary_d6_mixed_b9.json")
    C = span(M["shortened_basis"])
    assert len(C) == 16 and 1023 in C and all(v.bit_count() != 2 for v in C)
    generators = [tuple(p) for p in M["coordinate_permutation_generators"]]
    group, todo = {tuple(range(11))}, deque([tuple(range(11))])
    while todo:
        p = todo.popleft()
        for g in generators:
            q = tuple(g[p[i]] for i in range(11))
            if q not in group:
                group.add(q); todo.append(q)
    assert len(group) == 1008
    maps = np.array([[sum(((v >> i) & 1) << p[i] for i in range(11)) for v in range(2048)] for p in sorted(group)])
    assert all(p[10] == 10 for p in group)
    assert all({int(row[v]) for v in C} == C for row in maps)
    assert span(M["equation_test_vectors"]) == span(M["glue_basis"])
    for record in M["records"]:
        checks, B = record["checks"], record["image_basis"]
        assert rank(checks) == 2 and rank(B) == 9
        assert all(not (v & c).bit_count() % 2 for v in B for c in checks)
        assert record["status"] == "INCONSISTENT"
        phase_check(B, M["equation_test_vectors"], [1 << i for i in range(10)]+[3072], 1023, record["xor_contradiction"])
    mixed_total = verify_check_orbits(np.array([r["checks"] for r in M["records"]]),
                                     np.array([r["orbit_size"] for r in M["records"]]), maps)
    assert mixed_total == 698027 and len(M["records"]) == 3612 and M["counts"]["feasible"] == 0
    print(json.dumps({"mixed_images_covered": mixed_total, "mixed_phase_contradictions": 3612}), flush=True)

    T = read("elementary_d6_ten_blocks.json")
    assert len(T["models"]) == 28 and T["phase_systems"] == 28644
    cases = Counter()
    planes = set()
    glued_spaces = set()
    for model in T["models"]:
        C, H = span(model["shortened_basis"]), span(model["glue_basis"])
        assert len(H) == 64 and span(model["equation_test_vectors"]) == H
        two_alt = model["shape"] == "I1^8 U2^2"
        single_width = 8 if two_alt else 10
        def pairing(a, b):
            value = (a & b & ((1 << single_width)-1)).bit_count()
            for j in range(single_width, 12, 2):
                value += (a >> j & 1)*(b >> (j+1) & 1)+(b >> j & 1)*(a >> (j+1) & 1)
            return value % 2
        assert all(not pairing(a, b) for a in H for b in H)
        assert {v for v in H if v < 1 << single_width} == C
        for block in model["masks"]:
            assert not any(v and v & ~block == 0 for v in H)
        if two_alt:
            s = model["alternating_supported_dimension"]
            assert len({v for v in H if not v & 255}) == 1 << s
            assert len(C) == 1 << (2+s)
            cases[s] += 1
            if s == 0:
                assert C == span([255, 15])
                canonical = lambda word: min(word ^ c for c in C)
                plane = frozenset(canonical(h & 255) for h in H if not h >> 10)
                assert plane not in planes and len(plane) == 4
                nonzero = sorted(plane-{0})
                assert (nonzero[0] & nonzero[1]).bit_count() % 2
                planes.add(plane)
            elif s == 1:
                assert {v for v in H if not v & 255} == {0, 1280}
                assert frozenset(H) not in glued_spaces
                glued_spaces.add(frozenset(H))
        else:
            assert {v for v in C if v.bit_count() == 2} == {3}
            assert model["merged_coordinates"] == [0, 2]
        assert {r["check"] for r in model["phase_models"]} == set(range(1, 1024))
        for record in model["phase_models"]:
            B = record["image_basis"]
            assert rank(B) == 9 and all(not (v & record["check"]).bit_count() % 2 for v in B)
            phase_check(B, model["equation_test_vectors"], model["masks"], model["parity"], record["xor_contradiction"])
    assert cases == {0: 20, 1: 6, 2: 1} and len(planes) == 20
    base = span([255, 15])
    cosets = {min(v ^ c for c in base) for v in range(256)
              if all(not (v & c).bit_count() % 2 for c in base)}
    expected_planes = {frozenset([0, a, b, min(a ^ b ^ c for c in base)])
                       for a, b in combinations(cosets-{0}, 2) if (a & b).bit_count() % 2}
    assert planes == expected_planes and len(expected_planes) == 20
    # Independent affine-column classification for the residual length-eight
    # shortening: the only unpaired dimension-three code has two of each column.
    multiplicities = []
    for a in range(9):
        for b in range(9-a):
            for c in range(9-a-b):
                counts = (a, b, c, 8-a-b-c)
                cols = [1+2*j for j, n in enumerate(counts) if n]
                if rank(cols) != 3:
                    continue
                if any(sum(counts[x]*((1+2*x >> i) & 1)*((1+2*x >> j) & 1) for x in range(4)) % 2
                       for i in range(3) for j in range(i, 3)):
                    continue
                if any(sum(counts[x]*((v & (1+2*x)).bit_count() % 2) for x in range(4)) == 2 for v in range(1, 8)):
                    continue
                multiplicities.append(counts)
    assert multiplicities == [(2, 2, 2, 2)]
    assert T["feasible_models"] == 0
    return {"D12_phase_contradictions": contradictions, "D12_color_multisets_covered": total,
            "mixed_images_covered": mixed_total, "mixed_phase_contradictions": 3612,
            "ten_block_phase_contradictions": 28644, "elementary_d6_image_rank_upper_bound": 8}


def pairing_witness(heads, R, W, witness):
    a, b = witness
    assert all(not (a & v).bit_count() % 2 for v in R)
    assert all(not (b & v).bit_count() % 2 for v in W)
    assert sum(((a & v).bit_count() % 2)*((b & v).bit_count() % 2) for v in heads) % 2 == 1


def signed():
    old = json.loads((ROOT / "results/round13/non_elementary_d6_heads.json").read_text())
    data = read("non_elementary_d6_reduction.json")
    seen, tally = set(), Counter()
    head_models, two_tetrads = 0, 0
    for rec in data["records"]:
        index = rec["input_survivor"]
        assert index not in seen
        seen.add(index)
        source = old["survivors"][index]
        R = old["double_relations"][source["relations"]]
        W = source["common_order_two_head_basis"]
        active = source["active_characters"]
        e = source["double_rank"]
        assert rec["double_rank"] == e and rec["common_head_dimension"] == len(W)
        tally[e, len(W), rec["status"]] += 1
        if e == 1:
            assert len(active) == 1 << (5-len(W))
            heads = []
            for c in active:
                U = span(source["heads"][str(c)])
                outside = U-span(R)
                assert len(outside) == 1 << len(W)
                heads.append(min(outside))
            assert rank([*W, *heads]) == 6
            if len(W) in (0, 2):
                Q = rec["quotient_heads"]
                assert len(set(Q)) == len(active) and rank(Q) == 6-len(W)
                assert all(heads[j] ^ Q[j] in span(W) for j in range(len(Q)))
                a = rec["generic_parity"]
                assert all(not (a & v).bit_count() % 2 for v in R)
                assert all((a & v).bit_count() % 2 for v in Q)
                if len(W) == 2:
                    total = 0
                    for v in Q: total ^= v
                    assert total == 0 and all(Q[i] ^ Q[j] for i in range(8) for j in range(i))
                # At most seven active blocks, necessarily an even number.
                # W=0: at most six vectors with a relation cannot span six.
                # W=2: <=4 cannot span four; six have nonzero complementary sum.
                assert rec["status"] == "EXCLUDED_BY_PAIRING_AND_ORDER"
            else:
                affine_rank = rank(c ^ active[0] for c in active)
                assert affine_rank == (4 if len(W) == 1 else 2)
                assert rec["necessary_active_blocks"] == (6 if len(W) == 1 else 4)
                assert rec["image_rank_bound"] == (7 if len(W) == 1 else 8)
                assert rec["status"] == "OPEN"
        elif W:
            assert e == 2 and len(W) == 1 and len(active) == 6
            heads = rec["heads"]
            assert all(heads[j] in span(source["heads"][str(c)])-span(R) for j, c in enumerate(active))
            assert all(rank([*W, *[v for j, v in enumerate(heads) if j not in omitted]]) < 6
                       for omitted in combinations(range(6), 2))
            pairing_witness(heads, R, W, rec["pairing_witness"])
        else:
            assert e == 2
            options = []
            for c in active:
                H = span(source["heads"][str(c)])
                opts = [frozenset([0])]+[frozenset([0, v]) for v in sorted(H-{0})]
                if len(H) == 4:
                    opts.append(frozenset(H))
                options.append(opts)
            expected = set()
            for spaces in product(*options):
                dimensions = [len(U).bit_length()-1 for U in spaces]
                if sum(dimensions) > 8 or not any(dimensions):
                    continue
                if any(rank(v for k, U in enumerate(spaces) if k != j for v in U) < 6
                       for j, d in enumerate(dimensions) if d):
                    continue
                expected.add(spaces)
            actual = set()
            for model in rec["admitted_head_models"]:
                spaces = tuple(frozenset(span(U)) for U in model["head_subspaces"])
                assert spaces not in actual
                actual.add(spaces)
                cost = sum(len(U).bit_length()-1 for U in spaces)
                selected = [j for j, U in enumerate(spaces) if len(U) > 1]
                ar = rank(active[j] ^ active[selected[0]] for j in selected)
                bound = ar+1+16-2*cost
                assert cost == model["cyclic_four_rank_sum"] and bound == model["image_rank_bound"]
                if bound <= 5:
                    assert model["status"] == "SMALL_IMAGE"
                else:
                    assert all(len(spaces[j]) == 2 for j in selected)
                    heads = [next(iter(spaces[j]-{0})) for j in selected]
                    if model["status"] == "PAIRING_CONTRADICTION":
                        pairing_witness(heads, R, [], model["pairing_witness"])
                    else:
                        assert model["status"] == "TWO_TETRADS_TORAL_BOUND" and cost == 8 and bound == 6
                        C = span(model["residue_code"])
                        assert len(C) == 4 and sorted(v.bit_count() for v in C) == [0, 4, 4, 8]
                        for word in C:
                            value = 0
                            for j, v in enumerate(heads):
                                if word >> j & 1: value ^= v
                            assert value == 0
                        assert model["toral_defect_at_least"] == 2
                        two_tetrads += 1
                head_models += 1
            assert actual == expected
    assert seen == {j for j, row in enumerate(old["survivors"]) if row["double_rank"] != 3}
    assert len(seen) == 19549 and [[*key, n] for key, n in sorted(tally.items())] == data["tally"]
    assert data["remaining_group_at_c32"] == [4, 2, 2, 2, 2, 2]
    return {"signed_head_records_rechecked": len(seen), "head_subspace_models": head_models,
            "two_tetrad_head_models": two_tetrads, "non_elementary_d6_remaining_group_types": 1,
            "non_elementary_d6_image_rank_upper_bound": 8}


def carriers():
    data = read("two_tetrad_carriers.json")
    forms = 0
    for model in data["models"]:
        t = model["coupling"]
        T = mat(model["carrier_basis"])
        assert abs(T.det()) == sp.Rational(1, 256)
        glue = sp.Matrix.hstack(*(sp.Matrix(v)/4 for v in model["glue_generators_times_four"]))
        assert all(v.q == 1 for v in T.inv()*sp.Matrix.hstack(sp.eye(8), glue))
        signs = [mat(S) for S in model["image_generators"]]
        for S, word in zip(signs, model["sign_words"]):
            assert S == T.inv()*sp.diag(*[-1 if word >> j & 1 else 1 for j in range(8)])*T
            assert all(v.q == 1 for v in S)
        F = span(model["fixed_residue_basis"])
        fixed = {v for v in range(256) if all(not any(int(x) % 2 for x in (S-sp.eye(8))*vector(v, 8)) for S in signs)}
        assert F == fixed and len(F) == 4
        allowed = {a for a in product((1, 3, 5, 7), repeat=4) if sum(a) % 8 == 4*t}
        assert allowed == {tuple(a) for a in model["allowed_unit_tetrads"]} and len(allowed) == 64
        T4 = np.array(4*T).astype(np.int64)
        V = np.array(sp.Matrix.hstack(*(vector(v, 8) for v in model["fixed_residue_basis"]))).astype(np.int64)
        outer = [np.outer(row, row) for row in T4]
        for a, b in product(sorted(allowed), repeat=2):
            numerator = sum(u*M for u, M in zip(a+b, outer))
            assert np.all(numerator % 4 == 0)
            G = numerator//4
            assert np.all(np.diag(G) % 2 == 0)
            assert rank(sum((int(G[i, j]) % 2) << j for j in range(8)) for i in range(8)) == 8
            assert np.all((V.T@G@V) % 2 == 0)
            forms += 1
    assert forms == data["forms_checked"] == 8192
    return {"universal_local_carriers": 2, "quadratic_unit_forms_verified": forms, "universal_two_tetrad_toral_bound": 14}


def realization():
    data = read("non_elementary_d6_realization.json")
    G, T, J = [mat(data[key]) for key in ("gram", "basis_in_euclidean_coordinates", "character_sum_basis")]
    assert G == T.T*T and T.det() != 0 and G.det() == 1
    assert all(x.q == 1 for x in G) and all(G[i, i] % 2 == 0 for i in range(32))
    D = smith_normal_form(J.applyfunc(int), domain=sp.ZZ)
    assert sorted(abs(int(D[i, i])) for i in range(32)) == data["smith_invariants"] == [1]*26+[2]*4+[4]*2
    ranks = data["character_ranks"]
    signs = [mat(S) for S in data["image_generators"]]
    phases = data["generator_phases"]
    assert ranks == [3]*7+[11]
    labels = data["character_labels"]
    assert len(set(labels)) == 8 and rank(labels) == 6
    for word, S in zip(data["image_sign_words"], signs):
        expected = sp.diag(*[-1 if word >> j & 1 else 1 for j, n in enumerate(ranks) for _ in range(n)])
        assert S == T.inv()*expected*T and S.T*G*S == G and all(x.q == 1 for x in S)
    start = 0
    for j, n in enumerate(ranks):
        block = J[:, start:start+n]
        primitive(block)
        assert (block.T*G*block).det() == 4
        assert all(S*block == (-1 if labels[j] >> k & 1 else 1)*block for k, S in enumerate(signs))
        start += n
    C = sp.Matrix(32, 32, lambda i, j: G[i, j] if i > j else G[i, i]/2 if i == j else 0)
    def f(S, v):
        A = C-S.T*C*S
        return sum(int(A[i, j])*int(v[i])*int(v[j]) for i in range(32) for j in range(i+1, 32)) % 2
    def composition(S, p, U, q):
        A = C-S.T*C*S
        pairs = [(i, j) for i in range(32) for j in range(i+1, 32) if int(A[i, j]) % 2]
        out = 0
        for col in range(32):
            value = (p & mask(U[:, col])).bit_count()+((q >> col) & 1)
            value += sum(int(U[i, col])*int(U[j, col]) for i, j in pairs)
            out |= (value % 2) << col
        return S*U, out
    I = sp.eye(32)
    for j, (S, p) in enumerate(zip(signs, phases)):
        assert composition(S, p, S, p) == (I, 0)
        assert all(composition(S, p, signs[k], phases[k]) == composition(signs[k], phases[k], S, p) for k in range(j))
    F = data["fixed_residue_basis"]
    fixed_rows = [mask((S-I)[j, :]) for S in signs for j in range(32)]
    assert rank(fixed_rows) == 6 and rank(F) == 26
    assert all(not (v & row).bit_count() % 2 for v in F for row in fixed_rows)
    V = sp.Matrix.hstack(*(vector(v, 32) for v in F))
    polar = [mask((V.T*G*V)[j, :]) for j in range(26)]
    assert polar == data["fixed_polar_rows"] and rank(polar) == 24
    U = data["commutator_residue_basis"]
    assert rank(U) == 6 and span(U) == span(mask((S-I)[:, j]) for S in signs for j in range(32))
    UV = sp.Matrix.hstack(*(vector(v, 32) for v in U))
    upolar = [mask((UV.T*G*UV)[j, :]) for j in range(6)]
    assert upolar == data["commutator_polar_rows"] and rank(upolar) == 4
    assert np.all(np.array(V.T*G*UV).astype(np.int64) % 2 == 0)
    seen = set()
    for record in data["image_records"]:
        word = record["image_word"]
        assert word not in seen
        seen.add(word)
        S, p = I, 0
        for j in range(6):
            if word >> j & 1:
                S, p = composition(S, p, signs[j], phases[j])
        assert p == record["phase_mask"]
        basis = mat(record["fixed_basis"]) if any(record["fixed_basis"]) else sp.zeros(32, 0)
        assert S*basis == basis and basis.cols == 32-(S-I).rank()
        primitive(basis)
        correction = C-S.T*C*S
        pairs = [(i, j) for i in range(32) for j in range(i+1, 32) if int(correction[i, j]) % 2]
        char = sp.Matrix([(sum(int(basis[i, col])*int(basis[j, col]) for i, j in pairs)
                          +(p & mask(basis[:, col])).bit_count()) % 2 for col in range(basis.cols)])
        assert list(char) == record["fixed_character"]
        value = sp.Integer(32-basis.cols)
        if basis.cols:
            value += 2*(char.T*(basis.T*G*basis).inv()*char)[0]
        assert value == record["type_numerator"] and value % 4 == 0
    assert seen == set(range(64))
    words = {(0,)*8}
    for generator in data["glue_generators"]:
        words = {tuple((v[j]+k*generator[j]) % 4 for j in range(8)) for v in words for k in range(4)}
    assert words == {tuple(v) for v in data["glue_words"]} and len(words) == 256
    new_roots = 0
    for word, saved in zip(sorted(words), data["glue_coset_minimum_norms"]):
        norm = sum(sp.Rational(n, 4) if a % 2 else int(bool(a)) for a, n in zip(word, ranks))
        assert norm == sp.Rational(saved) and norm % 2 == 0
        if norm == 2:
            assert all(a % 2 == 0 for a in word)
            new_roots += prod(2*n for a, n in zip(word, ranks) if a)
    assert new_roots+sum(2*n*(n-1) for n in ranks) == data["root_count"] == 1024
    assert data["toral_dimension_bound"] == 26-24//2 == 14 and data["all_phase_rank_bound"] == 20
    return {"positive_even_unimodular_realizations": 1, "original_type_evaluations": 64,
            "realized_fixed_dimension": 26, "realized_fixed_polar_rank": 24, "all_phase_rank_bound": 20}


def counts():
    for d in range(6, 17):
        record = read(f"d{d:02}.json")
        A, rhs, x, y, obj = [sp.Matrix(record[key]) for key in ("rows", "rhs", "integer_primal", "rational_dual", "objective")]
        assert all(v >= 0 and v.q == 1 for v in x)
        assert all(v >= 0 for v in rhs-A*x) and all(v >= 0 for v in y)
        assert A.T*y == obj and (rhs.T*y)[0] == (obj.T*x)[0] == 15+d
        if d == 6:
            assert record["rhs"][-1] == 8 and record["rows"][-1] == [0, 0, 1, 0, 0]
    return {"exact_LP_ILP_pairs": 11}


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    result = {"status": "passed", "python": sys.executable}
    for check in (elementary, signed, carriers, realization, counts):
        findings = check()
        result.update(findings)
        print(json.dumps(findings), flush=True)
    manifest = read("manifest.json")
    for key in ("certificate_sha256", "producer_sha256", "input_sha256"):
        for path, digest in manifest[key].items():
            assert sha(ROOT / path) == digest, path
        result[key] = manifest[key]
    result.update(elementary_remaining_d=list(range(6, 17)), non_elementary_remaining_d=list(range(6, 32)),
                  rank32_settled=False, KILL=False, verifier_sha256=sha(Path(__file__)),
                  proof_scope="independent finite certificate checks; coverage reductions and the uniform toral lemma are proved in the report")
    manifest["status"] = "independently verified by scripts/verify_round14.py"
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    result["certificate_sha256"] = dict(result["certificate_sha256"])
    result["certificate_sha256"]["results/round14/manifest.json"] = sha(OUT / "manifest.json")
    (OUT / "verification.json").write_text(json.dumps(result, indent=2)+"\n")


if __name__ == "__main__":
    main()
