"""Independent round-13 verifier; imports no producers or lattice helpers.

Local contradictions are integer sums, valid for arbitrary phases. The
rank-32 realization is checked again using the original fixed-character
formula on zero, single and paired toral coordinates in every image fiber.
"""
from itertools import product, combinations
from pathlib import Path
from math import lcm
from math import factorial
from collections import Counter
import hashlib
import json
import sys

import sympy as sp
import numpy as np
from numba import njit
from sympy.matrices.normalforms import smith_normal_form

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round13"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(name):
    return json.loads((OUT / name).read_text())


def mat(rows):
    return sp.Matrix([[sp.Rational(v) for v in row] for row in rows])


def span(rows):
    values = {0}
    for row in rows:
        values |= {v ^ row for v in values}
    return values


def rank(rows):
    pivots = {}
    for v in rows:
        while v:
            p = (v & -v).bit_length()-1
            if p not in pivots:
                pivots[p] = v
                break
            v ^= pivots[p]
    return len(pivots)


def bitvector(v, n):
    return sp.Matrix([(v >> i) & 1 for i in range(n)])


def bitmask(v):
    return sum((int(x) % 2) << i for i, x in enumerate(v))


def primitive(U):
    if U.cols:
        D = smith_normal_form(U.applyfunc(int), domain=sp.ZZ)
        assert all(abs(D[j, j]) == 1 for j in range(U.cols))


def cocycle(G):
    return sp.Matrix(G.rows, G.cols, lambda i, j: G[i, j] if i > j else G[i, i]/2 if i == j else 0)


def f_function(C, S):
    A = C-S.T*C*S
    pairs = [(i, j) for i in range(S.rows) for j in range(i+1, S.rows) if int(A[i, j]) % 2]
    return lambda v: sum(int(v[i])*int(v[j]) for i, j in pairs) % 2


def compositions(total, length):
    if length == 1:
        yield (total,)
    else:
        for first in range(total+1):
            for tail in compositions(total-first, length-1):
                yield (first,)+tail


def mixed_glue():
    data = read("elementary_d6_mixed.json")
    # A basis beginning with the all-one word identifies the columns with
    # affine F2^3. Enumerate multiplicities instead of the producer's codes.
    unpaired = []
    for counts in compositions(10, 8):
        cols = [1+2*i for i, n in enumerate(counts) if n]
        if rank(cols) != 4:
            continue
        if any(sum(counts[x]*(((1+2*x) >> i) & 1)*(((1+2*x) >> j) & 1)
                   for x in range(8)) % 2 for i in range(4) for j in range(i, 4)):
            continue
        weights = [sum(counts[x]*((w & (1+2*x)).bit_count() % 2) for x in range(8)) for w in range(1, 16)]
        if 2 not in weights:
            unpaired.append(counts)
    assert len(unpaired) == 8
    assert all(sorted(c) == [1]*7+[3] for c in unpaired)
    labelled = sum(factorial(10)//np.prod([factorial(x) for x in c]) for c in unpaired)//1344
    total = (255*126*60)//(7*6*4)
    assert total == data["shortened_codes"] == 11475
    assert labelled == 3600 and total-labelled == data["with_forbidden_pair"] == 7875
    assert len(data["unpaired_classes"]) == 1
    records = data["unpaired_classes"][0]
    C = span(records["shortened_basis"])
    H = span(records["glue_basis"])
    assert len(C) == 16 and 1023 in C and all(v.bit_count() != 2 for v in C)
    assert len(H) == 64 and {v for v in H if not v >> 10} == C
    assert all(((x & y & 1023).bit_count()+((x >> 10 & 1)*(y >> 11 & 1))+
                ((x >> 11 & 1)*(y >> 10 & 1))) % 2 == 0 for x in H for y in H)
    assert {h >> 10 for h in H} == {0, 1, 2, 3}
    assert H & {1024, 2048, 3072} == set()
    tests = records["equation_test_vectors"]
    assert rank(tests) == 6 and span(tests) == H
    seen = set()
    for rec in records["models"]:
        check, B = rec["check"], rec["image_basis"]
        assert check not in seen and check and check.bit_count() != 2
        seen.add(check)
        assert rank(B) == 10 and all(not (v & check).bit_count() % 2 for v in B)
        masks = [sum((1 << i) for i in range(10) if v >> i & 1) + (3072 if v >> 10 & 1 else 0) for v in B]
        equations = []
        for j, mask in enumerate(masks):
            for v in tests:
                coef = sum(1 << (12*j+i) for i in range(12) if v >> i & 1 and not mask >> i & 1)
                rhs = sum(1 for i in range(10) if v >> i & 1 and mask >> i & 1) % 2
                equations.append(2*coef+rhs)
        for j, mask in enumerate(masks):
            for k in range(j):
                for v in tests:
                    coef = sum(1 << (12*j+i) for i in range(12) if v >> i & 1 and masks[k] >> i & 1)
                    coef ^= sum(1 << (12*k+i) for i in range(12) if v >> i & 1 and mask >> i & 1)
                    equations.append(2*coef)
        dependency = int(rec["xor_contradiction"], 16)
        assert dependency.bit_length() <= len(equations)
        value = 0
        for j, row in enumerate(equations):
            if dependency >> j & 1:
                value ^= row
        assert value == 1
    assert seen == {v for v in range(1, 2048) if v.bit_count() != 2}
    # Every discriminant partition at h>=10 is covered by the length-12
    # audit, the new mixed audit, or the independent-sign partner bound.
    shape_count = 0
    def partitions(n, minimum=1):
        if not n:
            yield ()
        for a in range(minimum, n+1):
            for tail in partitions(n-a, a):
                yield (a,)+tail
    for lengths in partitions(12):
        if len(lengths) < 10:
            continue
        even_positions = [j for j, a in enumerate(lengths) if not a % 2]
        for signs in range(1 << len(even_positions)):
            alternating = {even_positions[j] for j in range(len(even_positions)) if signs >> j & 1}
            if not alternating:
                assert sum(a == 1 for a in lengths) > sum(a for a in lengths if a > 1)
            elif len(lengths) == 11:
                assert lengths == (1,)*10+(2,) and len(alternating) == 1
            else:
                assert len(lengths) == 10 and sum(a == 1 for a in lengths) >= 8 > 6
            shape_count += 1
    return {"mixed_shortened_codes_covered": total, "mixed_unpaired_labelled_codes": int(labelled),
            "mixed_phase_contradictions": len(seen), "high_image_discriminant_shapes": shape_count,
            "elementary_d6_image_rank_upper_bound_at_violation": 9}


def all_subspace_sets(n):
    levels = [{frozenset([0])}]
    for dimension in range(n):
        following = set()
        for U in levels[-1]:
            for v in range(1, 1 << n):
                if v not in U:
                    following.add(U | frozenset(x ^ v for x in U))
        levels.append(following)
    return set().union(*levels)


@njit
def signed_dual_check(labels, relation_words, failure_codes, parities):
    # Direct eigen tests, without the producer's precomputed mask bitsets.
    cases = 0
    surviving = 0
    for p in range(len(labels)):
        character_set = np.zeros(64, dtype=np.uint8)
        character_set[0] = 1
        for j in range(6):
            old = character_set.copy()
            for c in range(32):
                if old[c]:
                    character_set[c ^ labels[p, j]] = 1
        character_set[32] = 1
        for r in range(len(relation_words)):
            failure = failure_codes[p, r]
            if failure:
                target = labels[p, failure//64]
                functional = failure % 64
                assert functional != 0
                for c in range(33):
                    if not character_set[c] or c == target:
                        continue
                    for v in range(1, 64):
                        if not parities[v & functional]:
                            continue
                        eligible = True
                        for bit in range(6):
                            restricted = 0
                            for j in range(6):
                                if (v >> j) & 1 and ((labels[p, j] ^ c) >> bit) & 1:
                                    restricted |= 1 << j
                            if not relation_words[r, restricted]:
                                eligible = False
                                break
                        assert not eligible
            else:
                for target_index in range(6):
                    basis = np.zeros(6, dtype=np.int64)
                    dim = 0
                    for c in range(33):
                        if not character_set[c] or c == labels[p, target_index]:
                            continue
                        for v in range(1, 64):
                            eligible = True
                            for bit in range(6):
                                restricted = 0
                                for j in range(6):
                                    if (v >> j) & 1 and ((labels[p, j] ^ c) >> bit) & 1:
                                        restricted |= 1 << j
                                if not relation_words[r, restricted]:
                                    eligible = False
                                    break
                            if eligible:
                                x = v
                                for j in range(6):
                                    if (x >> j) & 1:
                                        if basis[j]:
                                            x ^= basis[j]
                                        else:
                                            basis[j] = x
                                            dim += 1
                                            break
                    assert dim == 6
                surviving += 1
            cases += 1
    return cases, surviving


@njit
def direct_heads(labels, relation, chars):
    result = np.zeros(len(chars), dtype=np.uint64)
    for cindex in range(len(chars)):
        c = chars[cindex]
        for v in range(64):
            eligible = True
            for bit in range(6):
                restricted = 0
                for j in range(6):
                    if (v >> j) & 1 and ((labels[j] ^ c) >> bit) & 1:
                        restricted |= 1 << j
                if not relation[restricted]:
                    eligible = False
                    break
            if eligible:
                result[cindex] |= np.uint64(1) << np.uint64(v)
    return result


def signed_glue():
    data = read("non_elementary_d6_heads.json")
    patterns = {frozenset(span(p)) for p in data["patterns"]}
    relations = {frozenset(span(r)) for r in data["double_relations"]}
    assert patterns == all_subspace_sets(5) and len(patterns) == 374
    assert relations == {r for r in all_subspace_sets(6) if len(r) < 64} and len(relations) == 2824
    for rel, labels in zip(data["patterns"], data["labels"]):
        assert labels[0] == 0
        assert all((1 << j) ^ labels[j+1] in span(rel) for j in range(5))
        assert rank(labels) == 5-len(rel)
    R = np.array([[int(v in span(r)) for v in range(64)] for r in data["double_relations"]], dtype=np.uint8)
    codes = np.array(data["failure_codes"], dtype=np.int64)
    cases, survivors = signed_dual_check(np.array(data["labels"]), R, codes,
        np.array([v.bit_count() % 2 for v in range(64)], dtype=np.uint8))
    assert cases == data["cases"] == 1056176 and survivors == data["survivor_count"] == 19579
    expected = {(p, r) for p in range(374) for r in range(2824) if not codes[p, r]}
    seen = set()
    for rec in data["survivors"]:
        p, r = rec["pattern"], rec["relations"]
        assert (p, r) not in seen
        seen.add((p, r))
        labels = data["labels"][p]
        chars = sorted(span(labels) | {32})
        bits = direct_heads(np.array(labels), R[r], np.array(chars))
        heads = {}
        for j, c in enumerate(chars):
            heads[c] = {v for v in range(64) if int(bits[j]) >> v & 1}
            assert heads[c] == span(rec["heads"][str(c)])
        assert heads[32] == span(rec["common_order_two_head_basis"])
        assert rec["double_rank"] == 6-rank(data["double_relations"][r]) <= 3
        assert set(rec["active_characters"]) == {c for c in chars if any(not R[r, v] for v in heads[c])}
    assert seen == expected
    bounds = read("non_elementary_d6_bounds.json")
    obstructions = bounds["double_rank_three_gluing_obstructions"]
    assert {x["survivor"] for x in obstructions} == {i for i, r in enumerate(data["survivors"]) if r["double_rank"] == 3}
    for obs in obstructions:
        rec = data["survivors"][obs["survivor"]]
        heads = obs["head_vectors"]
        assert heads == [rec["heads"][str(c)][0] for c in rec["active_characters"]]
        assert len(heads) == 7 and all(len(rec["heads"][str(c)]) == 1 for c in rec["active_characters"])
        assert rank(heads) == 6 and all(rank(heads[:i]+heads[i+1:]) == 6 for i in range(7))
        a, b = obs["generic_character_parity"], obs["even_character_functional"]
        assert all(not (a & v).bit_count() % 2 for v in data["double_relations"][rec["relations"]])
        assert all(not R[rec["relations"], v] for v in heads)
        assert sum(((v & a).bit_count() % 2)*((v & b).bit_count() % 2) for v in heads) % 2 == 1
    assert bounds["possible_non_elementary_invariant_factors"] == [[4]+[2]*5, [4, 4]+[2]*4]
    return {"signed_module_cases": cases, "signed_module_survivors": survivors,
            "non_elementary_d6_discriminant_contradictions": len(obstructions),
            "non_elementary_d6_remaining_group_types": 2}


def elementary():
    data = read("elementary_d6_realization.json")
    G, T, J = mat(data["gram"]), mat(data["basis_in_euclidean_coordinates"]), mat(data["character_sum_basis"])
    I = sp.eye(32)
    assert G == T.T*T and G == G.T and G.det() == 1
    assert all(v.q == 1 for v in G) and all(G[i, i] % 2 == 0 for i in range(32))
    # T is invertible, so its Euclidean Gram matrix is positive definite.
    assert T.det() != 0 and abs(J.det()) == 64
    smith = smith_normal_form(J.applyfunc(int), domain=sp.ZZ)
    assert sorted(abs(int(smith[i, i])) for i in range(32)) == [1]*26+[2]*6
    sizes = [4]*5+[12]
    starts = [sum(sizes[:i]) for i in range(6)]
    signs = [mat(S) for S in data["image_generators"]]
    phases = data["generator_phases"]
    for i, S in enumerate(signs):
        assert S == T.inv()*sp.diag(*[-1 if starts[i] <= j < starts[i]+sizes[i] else 1 for j in range(32)])*T
        assert all(v.q == 1 for v in S) and S.T*G*S == G
        primitive(J[:, starts[i]:starts[i]+sizes[i]])
    H = span(data["glue_basis"])
    assert len(H) == 64
    minima = [sum(0 if not (h >> (2*i) & 3) else
                  1 if i < 5 or (h >> (2*i) & 3) == 3 else 3 for i in range(6)) for h in H]
    assert sorted(minima) == sorted(data["glue_coset_minimum_norms"])
    assert min(v for v in minima if v) == 4
    assert sum(2*n*(n-1) for n in sizes) == data["root_count"] == 384
    assert all(sum(bool(h >> (2*i) & 3) for i in range(6)) != 1 for h in H)
    assert [h for h in H if all((h & (3 << (2*i))) in H for i in range(6))] == [0]
    C = cocycle(G)
    fs = [f_function(C, S) for S in signs]
    eq = []
    for j in range(5):
        for col in range(32):
            eq.append((bitmask((I+signs[j])[:, col]) << (32*j), fs[j](signs[j][:, col])))
        for k in range(j):
            for col in range(32):
                row = (bitmask((signs[k]-I)[:, col]) << (32*j)) ^ (bitmask((I-signs[j])[:, col]) << (32*k))
                eq.append((row, (fs[k](signs[j][:, col])+fs[j](signs[k][:, col])) % 2))
    assert len(eq) == data["section_equation_count"] == 480
    assert rank(row for row, rhs in eq) == data["section_equation_rank"] == 30
    assignment = sum(phases[j] << (32*j) for j in range(5))
    assert all((row & assignment).bit_count() % 2 == rhs for row, rhs in eq)
    def compose(S, p, U, q):
        F = f_function(C, S)
        phase = sum((((p & bitmask(U[:, i])).bit_count()+((q >> i) & 1)+F(U[:, i])) % 2) << i for i in range(32))
        return S*U, phase
    for j, (S, p) in enumerate(zip(signs, phases)):
        assert compose(S, p, S, p) == (I, 0)
        assert all(compose(S, p, signs[k], phases[k]) == compose(signs[k], phases[k], S, p) for k in range(j))
        assert all((fs[j](J[:, col])+(p & bitmask(J[:, col])).bit_count()) % 2 == 0 for col in range(32))
    fixed_rows = [bitmask((S-I)[i, :]) for S in signs for i in range(32)]
    F = data["fixed_residue_basis"]
    assert rank(fixed_rows) == 6 and rank(F) == 26
    assert all((r & v).bit_count() % 2 == 0 for r in fixed_rows for v in F)
    toral_phases = [bitmask(G*bitvector(v, 32)) for v in F]
    translations = [p << (32*j) for j in range(5) for p in toral_phases]
    assert rank(translations) == 130
    assert all((row & p).bit_count() % 2 == 0 for row, rhs in eq for p in translations)
    # Thus every solution gives the same maximal group after toral translation.
    W, R = data["quotient_toral_basis"], data["radical_toral_basis"]
    assert len(W) == 20 and len(R) == 6 and rank([*W, *R]) == 26
    V = sp.Matrix.hstack(*(bitvector(v, 32) for v in [*W, *R]))
    assert all((r & v).bit_count() % 2 == 0 for r in fixed_rows for v in [*W, *R])
    quotient_blocks = [i for i, n in enumerate(sizes) for _ in range(n-2)]
    norms = [1]*12+[0]*8
    assert norms == data["quotient_norms"]
    evaluations, seen = 0, set()
    for rec in data["image_records"]:
        word = rec["image_word"]
        assert word not in seen
        seen.add(word)
        S, phase = I, 0
        for i in range(6):
            if word >> i & 1:
                S, phase = compose(S, phase, signs[i], phases[i])
        assert phase == rec["phase_mask"]
        n = sum(sizes[i] for i in range(6) if not word >> i & 1)
        U = mat(rec["fixed_basis"]) if n else sp.zeros(32, 0)
        assert U.shape == (32, n) and S*U == U
        assert all(v.q == 1 for v in U)
        primitive(U)
        fs_image = f_function(C, S)
        char = [fs_image(U[:, j]) ^ ((phase & bitmask(U[:, j])).bit_count() % 2) for j in range(n)]
        assert char == rec["fixed_character"]
        change = (V.T*G*U).applyfunc(lambda v: int(v) % 2)
        changes = [bitmask(change[j, :]) for j in range(26)]
        char_mask = bitmask(char)
        if n:
            inv = (U.T*G*U).inv()
            den = lcm(*(int(v.q) for v in inv))
            scaled = [[int(den*inv[i, j]) for j in range(n)] for i in range(n)]
        else:
            den, scaled = 1, []
        tests = [()] + [(i,) for i in range(26)] + list(combinations(range(26), 2))
        for selected in tests:
            fixed_char = char_mask
            for j in selected: fixed_char ^= changes[j]
            indices = [j for j in range(n) if fixed_char >> j & 1]
            numerator = (32-n)*den+2*sum(scaled[i][j] for i in indices for j in indices)
            assert numerator % (4*den) == 0
            expected = word.bit_count() % 2
            for j in selected:
                if j < 20 and norms[j] and not word >> quotient_blocks[j] & 1: expected ^= 1
            if len(selected) == 2:
                j, k = selected
                if j < 20 and k == (j ^ 1) and not word >> quotient_blocks[j] & 1: expected ^= 1
            assert numerator % (8*den) == 4*den*expected
            if not selected: assert numerator == den*rec["type_numerator"]
            evaluations += 1
        assert rec["toral_linear"] == [int(j < 20 and norms[j] and not word >> quotient_blocks[j] & 1) if j < 20 else 0 for j in range(26)]
        assert rec["toral_polar"] == [1 << (j ^ 1) if j < 20 and not word >> quotient_blocks[j] & 1 else 0 for j in range(26)]
    assert seen == set(range(64)) and evaluations == 22528
    # Six independent H8 code models including their six zero radical bits.
    for e, x, y, z in product(range(2), repeat=4):
        codeword = (15 if e else 0) ^ (51 if x else 0) ^ (85 if y else 0) ^ (255 if z else 0)
        assert codeword.bit_count() % 4 == 0
        assert (codeword.bit_count()//4) % 2 == (e+(1+e)*(x+y+x*y)) % 2
    assert len(span([15, 51, 85, 255])) == 16
    assert 1+4+(5*48)//16 == data["rank_bound"] == 20
    assert data["maximal_elementary_groups"] == 1 and data["all_phases_on_this_image_excluded"]
    return {"new_elementary_d6_images": 1, "image_fibers_verified": 64,
            "exact_original_type_evaluations": evaluations, "all_phase_rank_bound": 20}


def counts():
    for d in range(6, 17):
        data = read(f"d{d:02}.json")
        A, rhs, x, y, obj = [sp.Matrix(data[k]) for k in ("rows", "rhs", "integer_primal", "rational_dual", "objective")]
        assert all(v >= 0 and v.q == 1 for v in x)
        assert all(v >= 0 for v in rhs-A*x) and all(v >= 0 for v in y)
        assert A.T*y == obj and (rhs.T*y)[0] == (obj.T*x)[0] == 15+d
        for h in range(2*d+1):
            for b in range(h+1):
                if h == b and 2*b > 3*d:
                    continue
                assert 34*b-32*h <= 3*d
    return {"exact_LP_ILP_pairs": 11, "uniform_partner_capacity_cut_verified": True}


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    result = {"status": "passed", "python": sys.executable}
    for check in (mixed_glue, signed_glue, elementary, counts):
        findings = check()
        result.update(findings)
        print(json.dumps(findings), flush=True)
    manifest = read("manifest.json")
    for key in ("certificate_sha256", "producer_sha256", "input_sha256"):
        for path, digest in manifest[key].items():
            assert sha(ROOT / path) == digest, path
        result[key] = manifest[key]
    result.update(elementary_remaining_d=list(range(6, 17)), non_elementary_remaining_d=list(range(6, 32)),
        rank32_settled=False, KILL=False,
        proof_scope="finite certificates independently verified; universal reductions and rank bounds proved in the report with stated dependencies",
        verifier_sha256=sha(Path(__file__)))
    manifest["status"] = "independently verified by scripts/verify_round13.py"
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    result["certificate_sha256"] = dict(result["certificate_sha256"])
    result["certificate_sha256"]["results/round13/manifest.json"] = sha(OUT / "manifest.json")
    (OUT / "verification.json").write_text(json.dumps(result, indent=2)+"\n")


if __name__ == "__main__":
    main()


