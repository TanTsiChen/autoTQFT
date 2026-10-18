"""Independent round-18 verification; imports no certificate producers.

Only elementary arithmetic utilities from the preceding independent verifier
are reused. All new equations, form families, and lattice actions are rebuilt.
"""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import hashlib
import json
import sys

import numpy as np
import sympy as sp
from sympy.matrices.normalforms import smith_normal_form
from verify_round17 import (rank, span, canonical, mat, bitmask, bitvector,
                            primitive, cocycle, f_function)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round18"


def read(name):
    return json.loads((OUT/name).read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def annihilator(Z, n):
    # Enumerate only the pivot bits, solving dot products directly. This is
    # independent of the producer's binary Gaussian-elimination kernel.
    pivots = [v.bit_length()-1 for v in Z]
    assert len(set(pivots)) == len(Z) == rank(Z)
    pivot_words = span([1 << p for p in pivots])
    result = []
    for j in range(n):
        if j in pivots:
            continue
        choices = [(1 << j) | w for w in pivot_words
                   if all(not (((1 << j) | w) & v).bit_count() % 2 for v in Z)]
        assert len(choices) == 1
        result.append(choices[0])
    return result


def phase_rows(B, Z, masks, p, normalize):
    dual = annihilator(Z, 12)
    negative = [sum(m for j, m in enumerate(masks) if v >> j & 1) for v in B]
    rows = []
    for j, m in enumerate(negative):
        rows += [((v & (4095 ^ m)) << (12*j), (v & m & p).bit_count() % 2) for v in dual]
    for j, m in enumerate(negative):
        for k in range(j):
            rows += [(((v & negative[k]) << (12*j)) | ((v & m) << (12*k)), 0) for v in dual]
    if normalize:
        rows += [(sum(1 << (12*j+l) for j in range(len(B))), 0) for l in range(12)]
    return rows


def check_equations(rec, rows):
    if rec["status"] == "INCONSISTENT":
        dep = int(rec["xor_contradiction"], 16)
        assert dep.bit_length() <= len(rows)
        lhs = rhs = 0
        for i, (a, v) in enumerate(rows):
            if dep >> i & 1:
                lhs ^= a; rhs ^= v
        assert lhs == 0 and rhs == 1
        return 1
    x = int(rec["solution"], 16)
    assert all((a & x).bit_count() % 2 == v for a, v in rows)
    assert rank(a for a, v in rows) == rec["coefficient_rank"]
    return 0


def elementary():
    data = read("elementary_d6_independent.json")
    contradictions = 0
    assert len(data["b6_normal_forms"]) == 10
    for rec in data["b6_normal_forms"]:
        lengths, nonalt = rec["lengths"], rec["nonalternating_blocks"]
        starts = [sum(lengths[:j]) for j in range(6)]
        masks = [((1 << n)-1) << s for n, s in zip(lengths, starts)]
        p = sum(masks[i] for i in nonalt)
        assert masks == rec["masks"] and p == rec["parity"]
        rows = phase_rows([1 << j for j in range(6)], [p], masks, p, True)
        contradictions += check_equations(rec, rows)
        if rec["status"] != "INCONSISTENT":
            assert nonalt == [0, 1]
            assert int(rec["solution"], 16) == p | (p << 12)
            assert rec["coefficient_rank"] == 72
            assert rec["saturation_toral_bound"]+6 == rec["rank_bound"] == 20
    spaces = 0
    for model in data["b7_phase_spaces"]:
        masks, p = model["masks"], model["parity"]
        assert model["lengths"] == [1, 1]+[2]*5
        assert p == sum(masks[i] for i in model["nonalternating_blocks"])
        def dual(v):
            return (v & p) | sum(((v >> j & 1) << (j+1)) | ((v >> (j+1) & 1) << j)
                                 for i in range(7) if i not in model["nonalternating_blocks"]
                                 for j in range(sum(model["lengths"][:i]), sum(model["lengths"][:i+1]), 2))
        expected = {frozenset((0, p))} | {frozenset((0, p, v, p ^ v)) for v in range(1, 4096) if v != p}
        assert {frozenset(span(r["phase_space"])) for r in model["records"]} == expected
        assert len(model["records"]) == len(expected) == 2048
        counts = Counter()
        for rec in model["records"]:
            Z, status = rec["phase_space"], rec["status"]
            counts[status] += 1
            words = span(Z)
            if status == "NONISOTROPIC":
                assert any((dual(v) & w).bit_count() % 2 for v in Z for w in Z)
            elif status == "SINGLE_CHARACTER_GLUE":
                assert any(w and sum(bool(dual(w) & m) for m in masks) == 1 for w in words)
            elif status == "FORBIDDEN_DETERMINANT_TWO_PAIR":
                assert 3 in words
            else:
                rows = phase_rows([1 << j for j in range(7)], Z, masks, p, True)
                contradictions += check_equations(rec, rows)
                if status == "SATURATED_TORAL_EXCLUSION":
                    assert model["nonalternating_blocks"] == [0, 1, 2]
                    assert words in ({0, 5, 10, 15}, {0, 6, 9, 15})
                    assert int(rec["solution"], 16) >> 36 == 0
                    assert rec["saturation_toral_bound"]+7 == rec["rank_bound"] == 20
            spaces += 1
        assert dict(counts) == model["counts"]
    assert data["all_independent_elementary_d6_excluded"]
    mixed = read("elementary_d6_b7_four_alternating.json")
    masks, p = mixed["masks"], mixed["parity"]
    expected_checks = {((1 << s)-1) | (((1 << t)-1) << 4) for s in range(5) for t in range(5) if s+t not in (0, 2)}
    assert {c["check"] for c in mixed["cases"]} == expected_checks
    assert len(mixed["cases"]) == len(expected_checks) == 21
    mixed_contradictions = mixed_spaces = 0
    for case in mixed["cases"]:
        B, check = case["image_basis"], case["check"]
        assert rank(B) == 7 and all(not (w & check).bit_count() % 2 for w in B)
        s = (check & 15).bit_count()
        if s <= 1:
            assert case["status"] == "DETERMINANT_TWO_COST"
            assert case["independent_length_one_signs"] == 4-s
            assert case["rank_bound"] == 16+7-(4-s) <= 20
            continue
        expected = {frozenset((0, p))} | {frozenset((0, p, v, p ^ v)) for v in range(1, 4096) if v != p}
        assert {frozenset(span(r["phase_space"])) for r in case["records"]} == expected
        counts = Counter()
        for rec in case["records"]:
            Z, status = rec["phase_space"], rec["status"]
            counts[status] += 1
            def dual(v):
                return (v & 15) | sum(((v >> j & 1) << (j+1)) | ((v >> (j+1) & 1) << j) for j in range(4, 12, 2))
            if status == "NONISOTROPIC":
                assert any((dual(v) & w).bit_count() % 2 for v in Z for w in Z)
            elif status == "SINGLE_CHARACTER_GLUE":
                assert any(w and sum(bool(dual(w) & m) for m in masks) == 1 for w in span(Z))
            elif status == "FORBIDDEN_DETERMINANT_TWO_PAIR":
                assert any(w < 16 and w.bit_count() == 2 for w in span(Z))
            else:
                assert status == "INCONSISTENT"
                mixed_contradictions += check_equations(rec, phase_rows(B, Z, masks, p, False))
            mixed_spaces += 1
        assert dict(counts) == case["counts"]
    assert mixed["all_applicable_cases_excluded"] and mixed["feasible_radical_systems"] == 0
    second = read("elementary_d6_b7_five_nonalternating.json")
    p = 63
    assert second["parity"] == p and second["masks"] == masks
    expected_checks = {((1 << s)-1) | (g << 4) | (((1 << t)-1) << 5)
                       for s in range(5) for g in range(2) for t in range(4) if s+g+t not in (0, 2)}
    assert len(second["cases"]) == len(expected_checks) == 34
    assert {c["check"] for c in second["cases"]} == expected_checks
    for case in second["cases"]:
        B, check = case["image_basis"], case["check"]
        assert rank(B) == 7 and all(not (w & check).bit_count() % 2 for w in B)
        s = (check & 15).bit_count()
        if s <= 1:
            assert case["status"] == "DETERMINANT_TWO_COST" and case["rank_bound"] == 16+7-(4-s) <= 20
            continue
        expected = {frozenset((0, p))} | {frozenset((0, p, v, p ^ v)) for v in range(1, 4096) if v != p}
        assert {frozenset(span(r["phase_space"])) for r in case["records"]} == expected
        counts = Counter()
        for rec in case["records"]:
            Z, status = rec["phase_space"], rec["status"]
            counts[status] += 1
            def dual(v):
                return (v & p) | sum(((v >> j & 1) << (j+1)) | ((v >> (j+1) & 1) << j) for j in range(6, 12, 2))
            if status == "NONISOTROPIC":
                assert any((dual(v) & w).bit_count() % 2 for v in Z for w in Z)
            elif status == "SINGLE_CHARACTER_GLUE":
                assert any(w and sum(bool(dual(w) & m) for m in masks) == 1 for w in span(Z))
            elif status == "FORBIDDEN_DETERMINANT_TWO_PAIR":
                assert any(w < 16 and w.bit_count() == 2 for w in span(Z))
            else:
                assert status == "INCONSISTENT"
                mixed_contradictions += check_equations(rec, phase_rows(B, Z, masks, p, False))
            mixed_spaces += 1
        assert dict(counts) == case["counts"]
    assert second["all_applicable_cases_excluded"] and second["feasible_radical_systems"] == 0
    multi = read("phase_function_multiplicity.json")
    functions = {}
    for x, ell in product(range(8), repeat=2):
        table = tuple(int(bool((x & b).bit_count() % 2 or (ell & b).bit_count() % 2)) for b in range(8))
        functions.setdefault(sum(v << i for i, v in enumerate(table)), set()).add(x)
    assert {r["truth_table"]: set(r["possible_character_masks"]) for r in multi["three_variable_function_table"]} == functions
    assert max(map(len, functions.values())) == 3
    expected = {frozenset((0, p))} | {frozenset((0, p, v, p ^ v)) for v in range(1, 4096) if v != p}
    assert {frozenset(span(r["phase_space"])) for r in multi["six_length_one_blocks_phase_spaces"]} == expected
    for rec in multi["six_length_one_blocks_phase_spaces"]:
        Z = rec["phase_space"]
        v = next((w for w in Z if w != p), 0)
        n = (v & p).bit_count()
        assert rec["nonalternating_partition"] == [n, 6-n]
        if rec["status"] == "NONISOTROPIC": assert n % 2
        else: assert n % 2 == 0 and max(n, 6-n) >= 4
    return {"independent_phase_spaces": spaces, "independent_phase_contradictions": contradictions,
            "dependent_mixed_phase_spaces": mixed_spaces, "dependent_mixed_phase_contradictions": mixed_contradictions,
            "six_length_one_multiplicity_spaces": 2048,
            "all_independent_elementary_d6_excluded": True}


def uncoupled(b):
    data = read(f"non_elementary_d6_b{b}_uncoupled.json")
    old = json.loads((ROOT/data["source"]).read_text())
    source = {}
    for r in old["records"]:
        labels = [sum((w >> i & 1) << j for j, w in enumerate(r["image_basis"])) for i in range(10)]
        if len(set(labels[:4])) == 4:
            source[canonical(r["parity_checks"])] = r
    assert {(canonical(r["parity_checks"]), r["coupling_mask"]) for r in data["records"]} == {(key, t) for key in source for t in range(7)}
    assert len(data["records"]) == 7*len(source)
    models = {}
    for model in data["models"]:
        t = model["coupling_mask"]
        T = mat(model["carrier_basis"]); Ti = T.inv()
        assert abs(T.det()) == sp.Rational(1, 128) and all(x.q == 1 for x in Ti)
        E = sp.Matrix.hstack(Ti, *(Ti*sp.Matrix(v)/4 for v in model["glue_generators_times_four"]))
        assert all(x.q == 1 for x in E)
        D = smith_normal_form(E.applyfunc(int), domain=sp.ZZ)
        assert all(abs(D[i, i]) == 1 for i in range(10))
        flags = [t >> j & 1 for j in range(3)]
        expected = {(a, tuple(v for j, x in enumerate(u) for v in (x, x if flags[j] else 4-x)))
                    for a in product((1, 3, 5, 7), repeat=4) for u in product((1, 3), repeat=3)
                    if (sum(a)+2*sum(v*x for v, x in zip(flags, u))) % 8 == 0}
        assert {(tuple(u["a"]), tuple(u["b"])) for u in model["forms"]} == expected
        assert len(model["forms"]) == len(expected) == 512
        T4, TI = np.array(4*T).astype(np.int64), np.array(Ti).astype(np.int64)
        grams = []
        for form in model["forms"]:
            num = T4.T @ np.diag([4*x for x in form["a"]]+[2*x for x in form["b"]]) @ T4
            assert np.all(num % 16 == 0)
            G = num//16
            assert np.all(np.diag(G) % 2 == 0) and rank(bitmask(row) for row in G) == 10
            grams.append(G)
        grams = np.array(grams)
        changes = np.array([T4.T @ np.diag([32 if i == j < 4 else 8 if i == j else 0 for j in range(10)]) @ T4 // 16 for i in range(10)])
        assert np.all(changes % 2 == 0)
        all_grams = np.concatenate([grams, changes])
        C = np.tril(all_grams, -1)
        for i in range(10): C[:, i, i] = all_grams[:, i, i]//2
        models[t] = T4, TI, grams, changes, C
    assert set(models) == set(range(7))
    counts = Counter(); contradictions = odd_checks = polar_checks = 0
    for rec in data["records"]:
        B, t, status = rec["image_basis"], rec["coupling_mask"], rec["status"]
        original = source[canonical(rec["parity_checks"])]
        assert span(B) == span(original["image_basis"]) and rec["source_orbit_size"] == original["orbit_size"]
        counts[status] += 1
        labels = [sum((w >> i & 1) << j for j, w in enumerate(B)) for i in range(10)]
        if status in ("SINGLE_CHARACTER_GLUE", "FORBIDDEN_DETERMINANT_TWO_PAIR"):
            j = rec["pair_index"]
            assert not t >> j & 1
            if status == "SINGLE_CHARACTER_GLUE": assert labels[4+2*j] == labels[5+2*j]
            else: assert labels.count(labels[4+2*j]) == labels.count(labels[5+2*j]) == 1
            continue
        T4, TI, G, changes, C = models[t]
        signs = []
        for w in B:
            num = TI @ np.diag([-1 if w >> i & 1 else 1 for i in range(10)]) @ T4
            assert np.all(num % 4 == 0)
            signs.append(num//4)
        I = np.eye(10, dtype=np.int64)
        rows = [bitmask(row) for S in signs for row in S-I]
        F = rec["fixed_residue_basis"]
        assert len(F) == rank(F) == 10-rank(rows)
        assert all(not (v & row).bit_count() % 2 for v in F for row in rows)
        V = np.array([[v >> i & 1 for v in F] for i in range(10)], dtype=np.int64)
        for P in np.unique((V.T @ G @ V % 2), axis=0):
            pr = rank(bitmask(row) for row in P)
            assert pr == rec["fixed_polar_rank"] and 5-len(F)+pr//2 == rec["nu"]
        polar_checks += 512
        indices = [i for i in range(4, 10) if 1 << i in span(B)]
        rho = [bitmask(TI[:, i]) for i in indices]
        assert indices == rec["independent_determinant_two_coordinates"] and rho == rec["determinant_two_residues"]
        assert rec["additive_rank_bound"] == 16+b-rec["nu"]-rank(rho)
        if status == "ADDITIVE_TORAL_EXCLUSION":
            assert rec["additive_rank_bound"] <= 20
            continue
        if status == "QUADRATIC_RADICAL_EXCLUSION":
            w = rec["odd_coordinate_mask"]
            v = TI @ np.array([0]*4+[w >> i & 1 for i in range(6)], dtype=np.int64)
            assert w.bit_count() % 2 and bitmask(v) in span(F)
            assert np.all(v @ G @ V % 2 == 0) and np.all((v @ G @ v)//2 % 2 == 1)
            assert np.all((v @ changes @ v)//2 % 2 == 0)
            assert 16+b-rec["nu"]-1 == rec["quadratic_radical_rank_bound"] <= 20
            odd_checks += 512
            continue
        assert status == "FULL_PHASE_EXCLUSION" and not rec["unexcluded_form_indices"]
        A, labels_rhs = [], []
        for j, S in enumerate(signs):
            for l in range(10):
                row = np.zeros(10*b, dtype=np.int64); row[10*j:10*j+10] = (I+S)[:, l]
                A.append(row); labels_rhs.append((j, -1, l))
            for k in range(j):
                for l in range(10):
                    row = np.zeros(10*b, dtype=np.int64)
                    row[10*j:10*j+10] = (signs[k]-I)[:, l]; row[10*k:10*k+10] = (I-S)[:, l]
                    A.append(row); labels_rhs.append((j, k, l))
        A = np.array(A); differences = [C-S.T @ C @ S for S in signs]
        cache = {}
        def f(j, v):
            key = (j, bitmask(v))
            if key not in cache:
                val = np.zeros(522, dtype=np.int64)
                for i, l in combinations(range(10), 2):
                    if key[1] >> i & 1 and key[1] >> l & 1: val += differences[j][:, i, l]
                cache[key] = val % 2
            return cache[key]
        sums = []
        for relation in rec["integer_relations"]:
            coefficients = np.zeros(10*b, dtype=np.int64); value = np.zeros(522, dtype=np.int64)
            for index, scale in relation:
                coefficients += scale*A[index]
                j, k, l = labels_rhs[index]
                value += scale*(f(j, signs[j][:, l]) if k < 0 else f(k, signs[j][:, l]) ^ f(j, signs[k][:, l]))
            assert np.all(coefficients == 0) and np.all(value[512:] % 2 == 0)
            sums.append(value)
        assert len(rec["form_certificates"]) == 512
        for i, cert in enumerate(rec["form_certificates"]):
            value = int(sums[cert["relation"]][i])
            assert value == cert["rhs_integer_sum"] and value % 2
            contradictions += 1
    assert dict(counts) == data["counts"] and data["all_nonalternating_residual_cases_excluded"]
    return {"b": b, "joint_representatives": len(data["records"]), "counts": dict(counts),
            "full_phase_contradictions": contradictions, "quadratic_radical_forms": odd_checks,
            "local_form_polar_checks": polar_checks}


def realization():
    data = read("elementary_d6_dependent_realization.json")
    local = [mat(q) for q in data["local_grams"]]
    ranks = data["character_ranks"]; starts = [sum(ranks[:i]) for i in range(7)]
    assert ranks == [1, 1, 6, 4, 4, 4, 12]
    Q = sp.diag(*local); T = mat(data["basis_in_character_coordinates"])
    G, J = mat(data["gram"]), mat(data["character_sum_basis"])
    assert G == T.T*Q*T and J == T.inv()
    assert G.det() == 1 and all(v.q == 1 for v in G) and all(G[i, i] % 2 == 0 for i in range(32))
    for q in local:
        for j in range(1, q.rows+1): assert q[:j, :j].det() > 0
    assert abs(J.det()) == 64 and all(v.q == 1 for v in J)
    D = smith_normal_form(J.applyfunc(int), domain=sp.ZZ)
    assert sorted(abs(int(D[i, i])) for i in range(32)) == data["smith_invariants"] == [1]*26+[2]*6
    for i, n in enumerate(ranks): primitive(J[:, starts[i]:starts[i]+n])
    H, masks = span(data["glue_basis"]), data["block_masks"]
    assert len(H) == 64 and all(sum(bool(h & m) for m in masks) != 1 for h in H if h)
    disc = [sp.Matrix([sp.Rational(x) for x in v]) for v in data["discriminant_vectors_in_character_coordinates"]]
    for v in disc: assert all(x.q == 1 for x in 2*v)
    for h in H:
        v = sum((disc[i] for i in range(12) if h >> i & 1), sp.zeros(32, 1))
        assert (v.T*Q*v)[0] % 2 == 0 and all(x.q == 1 for x in T.inv()*v)
    B = data["image_basis"]
    assert rank(B) == 6 and all(not (w & 7).bit_count() % 2 for w in B) and 127 not in span(B)
    assert [h for h in H if all((h & sum(masks[i] for i in range(7) if w >> i & 1)) in H for w in B)] == [0]
    phasesR = data["radical_phase_assignment"]
    assignmentR = sum(t << (12*j) for j, t in enumerate(phasesR))
    assert all((a & assignmentR).bit_count() % 2 == v for a, v in phase_rows(B, [15], masks, 15, False))
    I, C = sp.eye(32), cocycle(G)
    signs = [mat(S) for S in data["image_generators"]]
    M = data["phase_denominator"]; assert M == 4
    phases = [sp.Matrix(v) for v in data["generator_phase_numerators"]]
    for j, (S, w) in enumerate(zip(signs, B)):
        coord = [-1 if w >> i & 1 else 1 for i, n in enumerate(ranks) for _ in range(n)]
        assert S == T.inv()*sp.diag(*coord)*T and S.T*G*S == G
        assert all(v.q == 1 for v in S)
        f = f_function(C, S)
        for i, v in enumerate(disc):
            x = 2*T.inv()*v
            value = int((phases[j].T*x)[0]+2*f(x)) % 4
            assert value == 2*(phasesR[j] >> i & 1)
    def multiply(g, h):
        S, t = g; U, u = h
        f = f_function(C, S)
        return S*U, (u+U.T*t+2*sp.Matrix([f(U[:, j]) for j in range(32)])).applyfunc(lambda v: int(v) % 4)
    identity = I, sp.zeros(32, 1)
    generators = list(zip(signs, phases))
    for j, g in enumerate(generators):
        assert multiply(g, g) == identity
        assert all(multiply(g, h) == multiply(h, g) for h in generators[:j])
    elements = [identity]
    for g in generators: elements += [multiply(h, g) for h in list(elements)]
    assert len(data["image_records"]) == 64
    evaluations = 0; histogram = Counter()
    for rec in data["image_records"]:
        S, t = elements[rec["image_word"]]
        assert list(t) == rec["phase_numerators"]
        U = mat(rec["fixed_basis"]); n = U.cols
        primitive(U)
        assert S*U == U and n == 32-(S-I).rank() and all(v.q == 1 for v in U)
        f = f_function(C, S)
        values = [int((t.T*U[:, j])[0]+2*f(U[:, j])) % 4 for j in range(n)]
        assert all(v in (0, 2) for v in values)
        char = sp.Matrix([v//2 for v in values]); assert list(char) == rec["fixed_character"]
        value = 32-n+2*(char.T*(U.T*G*U).inv()*char)[0]
        assert value == rec["type_numerator"] and value.q == 1 and value % 4 == 0
        histogram[int(value/4) % 2] += 1; evaluations += 1
    F, R = data["fixed_residue_basis"], data["radical_basis"]
    rows = [bitmask((S-I)[i, :]) for S in signs for i in range(32)]
    assert rank(rows) == 6 and rank(F) == len(F) == 26
    assert all(not (row & v).bit_count() % 2 for row in rows for v in F)
    assert rank(R) == len(R) == 6 and rank([*F, *R]) == 26
    V = sp.Matrix.hstack(*(bitvector(v, 32) for v in F))
    for v in R: assert all(x % 2 == 0 for x in bitvector(v, 32).T*G*V)
    norm_count = 0
    for item in data["alternating_gauss_checks"]:
        i = item["character_block"]; q = local[i]; n = q.rows
        arr = np.array(q).astype(np.int64)
        vectors = np.array([[w >> j & 1 for j in range(n)] for w in range(1 << n)], dtype=np.int64)
        norms = np.sum((vectors @ arr)*vectors, axis=1)//2 % 2
        gs = int(np.sum(1-2*norms))//4
        assert gs == item["quadratic_gauss_sum"] == -2**((n-2)//2)
        norm_count += 1 << n
    assert data["all_phase_rank_bound"] == 20 and data["all_phases_on_this_image_excluded"]
    return {"new_lattice_image_fibers": evaluations, "section_phase_denominator": M,
            "section_type_histogram": dict(histogram), "alternating_norm_evaluations": norm_count,
            "new_realization_all_phase_rank_bound": 20}


def counts():
    for d in range(6, 17):
        rec = read(f"d{d:02}.json")
        A, rhs, x, y, c = [sp.Matrix(rec[k]) for k in ("rows", "rhs", "integer_primal", "rational_dual", "objective")]
        assert all(v >= 0 and v.q == 1 for v in x)
        assert all(v >= 0 for v in rhs-A*x) and all(v >= 0 for v in y)
        assert A.T*y == c and (x.T*c)[0] == (y.T*rhs)[0] == 15+d
    assert read("d06.json")["integer_primal"] == [6, 3, 8, 3, 13]
    ledger = read("non_elementary_rank_ledger.json")
    assert [r["d"] for r in ledger["ranks"]] == list(range(5, 32))
    assert [r["status"] for r in ledger["ranks"]] == ["CLOSED"]+["OPEN"]*26
    return {"exact_count_pairs": 11, "non_elementary_rank_statuses": 27}


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    result = {"status": "passed", "python": sys.executable}
    for check in (elementary, realization, counts):
        data = check(); result.update(data); print(json.dumps(data), flush=True)
    result["non_elementary_uncoupled"] = []
    for b in (7, 6):
        data = uncoupled(b); result["non_elementary_uncoupled"].append(data); print(json.dumps(data), flush=True)
    manifest = read("manifest.json")
    for key in ("certificate_sha256", "producer_sha256", "input_sha256"):
        for path, digest in manifest[key].items(): assert sha(ROOT/path) == digest, path
        result[key] = manifest[key]
    result["certificate_sha256"]["results/round18/manifest.json"] = sha(OUT/"manifest.json")
    result.update(verifier_sha256=sha(Path(__file__)), elementary_remaining_d=list(range(6, 17)),
                  non_elementary_remaining_d=list(range(6, 32)), rank32_settled=False, KILL=False,
                  scope="independent finite arithmetic; coverage and the toral saturation lemma are proved in K11_REPORT.tex")
    (OUT/"verification.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"status": "passed", "rank32_settled": False, "KILL": False}), flush=True)


if __name__ == "__main__":
    main()
