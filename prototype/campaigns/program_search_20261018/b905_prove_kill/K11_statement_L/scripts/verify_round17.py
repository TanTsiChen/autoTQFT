"""Independent round-17 verifier; imports no producers or lattice helpers.

Local contradictions are integer sums, valid for arbitrary phases. The
rank-32 realization is checked again using the original fixed-character
formula on zero, single and paired toral coordinates in every image fiber.
"""
from itertools import product, combinations
from pathlib import Path
from math import lcm
from collections import Counter
from collections import deque
import hashlib
import json
import sys

import sympy as sp
import numpy as np
from sympy.matrices.normalforms import smith_normal_form

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round17"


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


def elementary():
    data = read("elementary_d6_two_block_realization.json")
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
    assert min(v for v in minima if v) == 2
    root_count = sum(2*n*(n-1) for n in sizes)
    for h in H:
        minimum = sum(0 if not (h >> (2*i) & 3) else 1 if i < 5 or (h >> (2*i) & 3) == 3 else 3 for i in range(6))
        if h and minimum == 2:
            root_count += __import__("math").prod(1 if not (h >> (2*i) & 3) else 8 if i < 5 else 24 for i in range(6))
    assert root_count == data["root_count"] == 1024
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
    assert rank(row for row, rhs in eq) == data["section_equation_rank"] <= 30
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
    # For the zero-Z branch, normalize the section on J; its affine
    # kernel consists precisely of the five independent radical translations.
    normalized = eq + [(bitmask(J[:, col]) << (32*j), fs[j](J[:, col])) for j in range(5) for col in range(32)]
    assert rank(row for row, rhs in normalized) == 130
    assert all((row & assignment).bit_count() % 2 == rhs for row, rhs in normalized)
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
    assert data["zero_Z_maximal_elementary_groups"] == 1 and data["all_phases_on_this_image_excluded"]
    return {"new_elementary_d6_two_block_images": 1, "image_fibers_verified": 64,
            "exact_original_type_evaluations": evaluations, "all_phase_rank_bound": 20}


def phase_gap():
    data = read("elementary_d6_alternating_phase_gap.json")
    masks = [3 << (2*i) for i in range(6)]
    expected = {w for w in range(1, 4096) if sum(bool(w & m) for m in masks) >= 2}
    assert {r["candidate_phase_line"] for r in data["records"]} == expected
    assert len(data["records"]) == 4077
    own = [1 << (12*i+2*i+j) for i in range(6) for j in range(2)]
    assert own == data["own_block_kernel_basis"]
    for rec in data["records"]:
        w = rec["candidate_phase_line"]
        pivot = (w & -w).bit_length()-1
        dual = [(1 << j) ^ ((1 << pivot) if w >> j & 1 else 0) for j in range(12) if j != pivot]
        rows = [(v & ~masks[i]) << (12*i) for i in range(6) for v in dual]
        rows += [((v & masks[j]) << (12*i)) ^ ((v & masks[i]) << (12*j))
                 for i in range(6) for j in range(i) for v in dual]
        assert rank(rows) == rec["coefficient_rank"] == 60
        assert all(not (row & x).bit_count() % 2 for row in rows for x in own)
    assert data["elementary_d6_entirely_alternating_excluded"] and not data["all_elementary_d6_excluded"]
    return {"phase_line_systems_verified": 4077, "entirely_alternating_elementary_d6_excluded": True}


def mixed_realization():
    data = read("elementary_d6_mixed_realization.json")
    assert data["status"] == "REALIZED_ALL_PHASES_HAVE_RANK_AT_MOST_20"
    G, T, J = [mat(data[k]) for k in ("gram", "basis_in_euclidean_coordinates", "character_sum_basis")]
    assert T.det() != 0 and G == T.T*T and G.det() == 1
    assert all(v.q == 1 for v in G) and all(G[i, i] % 2 == 0 for i in range(32))
    assert abs(J.det()) == 64 and all(v.q == 1 for v in J)
    D = smith_normal_form(J.applyfunc(int), domain=sp.ZZ)
    assert sorted(abs(int(D[i, i])) for i in range(32)) == [1]*26+[2]*6
    sizes = [6, 10, 4, 4, 4, 4]
    assert sizes == data["character_ranks"] and data["count_point"] == [2, 4, 6, 1, 15]
    starts = [sum(sizes[:i]) for i in range(6)]
    H = span(data["glue_basis"])
    assert len(H) == 64 and 15 in H
    assert all(sum(bool(h >> (2*i) & 3) for i in range(6)) != 1 for h in H)
    def spinor(word):
        values = []
        for i, n in enumerate(sizes):
            a, b = (word >> (2*i)) & 1, (word >> (2*i+1)) & 1
            values += [sp.Rational(a-b, 2)]+[sp.Rational(a+b, 2)]*(n-1)
        return sp.Matrix(values)
    Ti, I = T.inv(), sp.eye(32)
    assert all((spinor(h).T*spinor(h))[0] % 2 == 0 for h in H)
    assert all(v.q == 1 for h in data["glue_basis"] for v in Ti*spinor(h))
    signs = [mat(S) for S in data["image_generators"]]
    for i, S in enumerate(signs):
        assert S == Ti*sp.diag(*[-1 if starts[i] <= j < starts[i]+sizes[i] else 1 for j in range(32)])*T
        assert all(v.q == 1 for v in S) and S.T*G*S == G
        primitive(J[:, starts[i]:starts[i]+sizes[i]])
    C = cocycle(G)
    fs = [f_function(C, S) for S in signs]
    def multiply(S, p, U, q):
        ff = f_function(C, S)
        ph = sum((((p & bitmask(U[:, j])).bit_count()+((q >> j) & 1)+ff(U[:, j])) % 2) << j for j in range(32))
        return S*U, ph
    eq = []
    for j in range(5):
        for col in range(32):
            eq.append((bitmask((I+signs[j])[:, col]) << (32*j), fs[j](signs[j][:, col])))
        for k in range(j):
            for col in range(32):
                row = (bitmask((signs[k]-I)[:, col]) << (32*j)) ^ (bitmask((I-signs[j])[:, col]) << (32*k))
                eq.append((row, fs[k](signs[j][:, col]) ^ fs[j](signs[k][:, col])))
    assert len(eq) == data["original_equation_count"] == 480
    assert rank(row for row, rhs in eq) == data["original_equation_rank"]
    t = [15, 15, 0, 0, 0, 0]
    assert t == data["radical_phase_assignment"]
    # Independently reconstruct the necessary radical equations on Z=<p>.
    pivot, p, masks = 0, 15, [3 << (2*i) for i in range(6)]
    dual = [(1 << j) ^ (1 if p >> j & 1 else 0) for j in range(1, 12)]
    req = [((v & ~masks[i]) << (12*i), (v & masks[i] & p).bit_count() % 2) for i in range(6) for v in dual]
    req += [(((v & masks[j]) << (12*i)) ^ ((v & masks[i]) << (12*j)), 0)
            for i in range(6) for j in range(i) for v in dual]
    req += [(sum(1 << (12*i+j) for i in range(6)), 0) for j in range(12)]
    assign = sum(w << (12*i) for i, w in enumerate(t))
    assert rank(row for row, rhs in req) == 72
    assert all((row & assign).bit_count() % 2 == rhs for row, rhs in req)
    for j in range(5):
        for i in range(6):
            for bit in range(2):
                v = 2*Ti*spinor(1 << (2*i+bit))
                assert all(x.q == 1 for x in v)
                eq.append((bitmask(v) << (32*j), ((t[j] >> (2*i+bit)) & 1) ^ fs[j](v)))
    assert eq == [(int(row, 16), rhs) for row, rhs in data["equations"]]
    solution = int(data["full_section_assignment"], 16)
    assert all((row & solution).bit_count() % 2 == rhs for row, rhs in eq)
    assert 160-rank(row for row, rhs in eq) == data["full_section_kernel_dimension"] == 130
    F = data["fixed_residue_basis"]
    fixed = [bitmask((S-I)[j, :]) for S in signs for j in range(32)]
    assert rank(F) == len(F) == 26 and rank(fixed) == 6
    assert all(not (v & row).bit_count() % 2 for v in F for row in fixed)
    translations = [bitmask(G*bitvector(v, 32)) for v in F]
    kernel = [ph << (32*j) for j in range(5) for ph in translations]
    assert rank(kernel) == 130
    assert all(not (row & v).bit_count() % 2 for row, rhs in eq for v in kernel)
    initial = [(signs[j], (solution >> (32*j)) & ((1 << 32)-1)) for j in range(5)]
    S, ph = -I, 0
    for U, q in initial:
        S, ph = multiply(S, ph, U, q)
    assert S == signs[5]
    initial.append((S, ph))
    phases = data["generator_phases"]
    for j in range(6):
        assert rank([*translations, phases[j] ^ initial[j][1]]) == 26
        assert multiply(signs[j], phases[j], signs[j], phases[j]) == (I, 0)
        assert all(multiply(signs[j], phases[j], signs[k], phases[k]) == multiply(signs[k], phases[k], signs[j], phases[j]) for k in range(j))
        if j >= 2:
            assert all((fs[j](J[:, col])+(phases[j] & bitmask(J[:, col])).bit_count()) % 2 == 0 for col in range(32))
    toral = data["toral_basis"]
    assert len(toral) == rank(toral) == 26
    assert all(not (v & row).bit_count() % 2 for v in toral for row in fixed)
    V = sp.Matrix.hstack(*(bitvector(v, 32) for v in toral))
    evaluations, seen = 0, set()
    for rec in data["restricted_image_records"]:
        word = rec["image_word"]
        assert word not in seen
        seen.add(word)
        S, phase = I, 0
        for j in range(4):
            if word >> j & 1:
                S, phase = multiply(S, phase, signs[j+2], phases[j+2])
        assert phase == rec["phase_mask"]
        U = mat(rec["fixed_basis"])
        n = 32-4*word.bit_count()
        assert U.shape == (32, n) and S*U == U and all(v.q == 1 for v in U)
        primitive(U)
        f = f_function(C, S)
        char = [f(U[:, j]) ^ ((phase & bitmask(U[:, j])).bit_count() % 2) for j in range(n)]
        assert char == rec["fixed_character"]
        changes = [bitmask((V[:, j].T*G*U)) for j in range(26)]
        inv = (U.T*G*U).inv()
        den = lcm(*(int(v.q) for v in inv))
        scaled = [[int(den*inv[i, j]) for j in range(n)] for i in range(n)]
        linear = [0]*12+[int(not word >> (j//2) & 1) for j in range(8)]+[1]+[0]*5
        polar = [1 << (j ^ 1) if j < 12 or j < 20 and not word >> ((j-12)//2) & 1 else 0 for j in range(26)]
        assert linear == rec["toral_linear"] and polar == rec["toral_polar"]
        for chosen in [()] + [(j,) for j in range(26)] + list(combinations(range(26), 2)):
            v = bitmask(char)
            for j in chosen:
                v ^= changes[j]
            indices = [j for j in range(n) if v >> j & 1]
            value = (32-n)*den+2*sum(scaled[i][j] for i in indices for j in indices)
            expected = (word.bit_count()+sum(linear[j] for j in chosen)) % 2
            if len(chosen) == 2:
                expected ^= (polar[chosen[0]] >> chosen[1]) & 1
            assert value % (8*den) == expected*4*den
            if not chosen:
                assert value == den*rec["type_numerator"]
            evaluations += 1
    assert seen == set(range(16)) and evaluations == 5632
    assert 2+1+1+6+5*32//16 == data["rank_bound"] == 20
    assert data["all_phases_on_this_image_excluded"] and not data["KILL"]
    return {"mixed_elementary_d6_realization_verified": True, "mixed_restricted_image_fibers": 16,
            "mixed_original_type_evaluations": evaluations, "mixed_all_phase_rank_bound": 20}


def canonical(rows):
    """Least-pivot canonical form, independent of the producer's basis code."""
    pivots = {}
    for x in rows:
        for p in sorted(pivots):
            if x & (1 << p):
                x ^= pivots[p]
        if not x:
            continue
        p = (x & -x).bit_length()-1
        for q in list(pivots):
            if pivots[q] & (1 << p):
                pivots[q] ^= x
        pivots[p] = x
    return tuple(pivots[p] for p in sorted(pivots))


def signed_carrier(b):
    data = read(f"non_elementary_d6_b{b}_repeated.json")
    inherited = json.loads((ROOT/f"results/round16/non_elementary_d6_b{b}_ten_blocks.json").read_text())
    expected_records = {canonical(r["parity_checks"]): r for r in inherited["records"] if r["status"] == "NOT_TEN_DISTINCT_CHARACTER_BLOCKS"}
    assert {canonical(r["parity_checks"]) for r in data["records"]} == set(expected_records)
    assert len(data["records"]) == len(expected_records)
    for r in data["records"]:
        old = expected_records[canonical(r["parity_checks"])]
        assert r["orbit_size"] == old["orbit_size"] and span(r["image_basis"]) == span(old["image_basis"])
    total = sum(r["orbit_size"] for r in data["records"])
    assert total == data["total_images"]
    T = mat(data["carrier_basis"])
    Ti = T.inv()
    assert abs(T.det()) == sp.Rational(1, 128) and all(x.q == 1 for x in Ti)
    E = sp.Matrix.hstack(Ti, *(Ti*sp.Matrix(v)/4 for v in data["glue_generators_times_four"]))
    assert all(x.q == 1 for x in E)
    D = smith_normal_form(E.applyfunc(int), domain=sp.ZZ)
    assert all(abs(D[i, i]) == 1 for i in range(10))
    expected = {(a, tuple(x for v in p for x in (v, v))) for a in product((1, 3, 5, 7), repeat=4)
                for p in product((1, 3), repeat=3) if (sum(a)+2*sum(p)) % 8 == 0}
    assert len(data["forms"]) == len(expected) == 512
    assert {(tuple(u["a"]), tuple(u["b"])) for u in data["forms"]} == expected
    T4 = np.array(4*T).astype(np.int64)
    TI = np.array(Ti).astype(np.int64)
    forms = []
    for unit in data["forms"]:
        diagonal = [4*x for x in unit["a"]]+[2*x for x in unit["b"]]
        numerator = T4.T @ np.diag(diagonal) @ T4
        assert np.all(numerator % 16 == 0)
        G = numerator//16
        assert np.all(np.diag(G) % 2 == 0)
        assert rank(bitmask(row) for row in G) == 10
        forms.append(G)
    forms = np.array(forms, dtype=np.int64)
    changes = []
    for i in range(10):
        diagonal = np.zeros((10, 10), dtype=np.int64)
        diagonal[i, i] = 32 if i < 4 else 8
        numerator = T4.T @ diagonal @ T4
        assert np.all(numerator % 16 == 0)
        changes.append(numerator//16)
    changes = np.array(changes)
    all_forms = np.concatenate([forms, changes])
    C = np.tril(all_forms, -1)
    for i in range(10):
        C[:, i, i] = all_forms[:, i, i]//2
    counts = Counter()
    contradictions = terms = form_polar_checks = quadratic_checks = 0
    for rec in data["records"]:
        B = rec["image_basis"]
        assert rank(B) == len(B) == b
        assert all(not (w & c).bit_count() % 2 for w in B for c in rec["parity_checks"])
        labels = [sum(((v >> i) & 1) << j for j, v in enumerate(B)) for i in range(10)]
        assert len(set(labels)) < 10 and labels == rec["coordinate_character_labels"]
        assert len(set(labels)) == rec["character_blocks"]
        distinct = len(set(labels[:4])) == 4
        status = rec["status"]
        counts[status] += rec["orbit_size"]
        if not distinct:
            assert status == "NOT_FOUR_DISTINCT_ACTIVE_CHARACTERS"
            continue
        signs = []
        for word in B:
            numerator = TI @ np.diag([-1 if word >> i & 1 else 1 for i in range(10)]) @ T4
            assert np.all(numerator % 4 == 0)
            signs.append(numerator//4)
        equations = [bitmask(row) for S in signs for row in S-np.eye(10, dtype=np.int64)]
        F = rec["fixed_residue_basis"]
        assert rank(F) == len(F) == 10-rank(equations)
        assert all(not (v & row).bit_count() % 2 for v in F for row in equations)
        V = np.array([[v >> i & 1 for v in F] for i in range(10)], dtype=np.int64)
        assert np.all((V.T @ changes @ V) % 2 == 0)
        for P in (V.T @ forms @ V) % 2:
            pr = rank(bitmask(row) for row in P)
            assert pr == rec["fixed_polar_rank"]
            assert 5-len(F)+pr//2 == rec["nu"]
            form_polar_checks += 1
        indices = [i for i in range(4, 10) if 1 << i in span(B)]
        rho = [bitmask(TI[:, i]) for i in indices]
        assert indices == rec["independent_determinant_two_coordinates"] and rho == rec["determinant_two_residues"]
        t = rank(rho)
        assert 16+b-rec["nu"]-t == rec["additive_rank_bound"]
        if status == "ADDITIVE_TORAL_EXCLUSION":
            assert rec["additive_rank_bound"] <= 20
            continue
        if status == "QUADRATIC_RADICAL_EXCLUSION":
            word = rec["odd_determinant_two_coordinate_mask"]
            assert 0 < word < 64 and word.bit_count() % 2
            v = TI @ np.array([0]*4+[word >> i & 1 for i in range(6)], dtype=np.int64)
            rho = bitmask(v)
            assert rho == rec["odd_root_residue"] and rho in span(F)
            assert np.all((v @ forms @ V) % 2 == 0)
            assert np.all(((v @ forms @ v)//2) % 2 == 1)
            assert np.all(((v @ changes @ v)//2) % 2 == 0)
            assert np.all((v @ changes @ V) % 2 == 0)
            assert 16+b-rec["nu"]-1 == rec["quadratic_radical_rank_bound"] <= 20
            quadratic_checks += 512
            continue
        assert status == "FULL_PHASE_EXCLUSION" and rec["unexcluded_form_indices"] == []
        A, rhs_labels = [], []
        I = np.eye(10, dtype=np.int64)
        for j, S in enumerate(signs):
            for l in range(10):
                row = np.zeros(10*b, dtype=np.int64)
                row[10*j:10*j+10] = (I+S)[:, l]
                A.append(row); rhs_labels.append((j, -1, l))
            for k in range(j):
                for l in range(10):
                    row = np.zeros(10*b, dtype=np.int64)
                    row[10*j:10*j+10] = (signs[k]-I)[:, l]
                    row[10*k:10*k+10] = (I-S)[:, l]
                    A.append(row); rhs_labels.append((j, k, l))
        A = np.array(A, dtype=np.int64)
        differences = [C-S.T @ C @ S for S in signs]
        cache = {}
        def Fvalue(j, v):
            key = j, bitmask(v)
            if key not in cache:
                answer = np.zeros(522, dtype=np.int64)
                for u in range(10):
                    for v1 in range(u+1, 10):
                        if (key[1] >> u & 1) and (key[1] >> v1 & 1):
                            answer += differences[j][:, u, v1]
                cache[key] = answer % 2
            return cache[key]
        sums = []
        for relation in rec["integer_relations"]:
            coefficient = np.zeros(10*b, dtype=np.int64)
            value = np.zeros(522, dtype=np.int64)
            assert sum(abs(scale) for _, scale in relation)*int(np.max(np.abs(A))) < 2**62
            for index, scale in relation:
                coefficient += scale*A[index]
                j, k, l = rhs_labels[index]
                f = Fvalue(j, signs[j][:, l]) if k < 0 else Fvalue(k, signs[j][:, l]) ^ Fvalue(j, signs[k][:, l])
                value += scale*f
            assert np.all(coefficient == 0)
            assert np.all(value[512:] % 2 == 0)
            sums.append(value)
        assert len(rec["form_certificates"]) == 512
        for i, cert in enumerate(rec["form_certificates"]):
            value = int(sums[cert["relation"]][i])
            assert value == cert["rhs_integer_sum"] and value % 2 == 1
            contradictions += 1
            terms += len(rec["integer_relations"][cert["relation"]])
    assert dict(counts) == data["counts"] and data["all_applicable_repeated_label_cases_excluded"]
    return {"b": b, "images_covered": total, "image_orbits": len(data["records"]), "counts": dict(counts),
            "full_phase_contradictions": contradictions, "integer_relation_terms": terms,
            "local_form_polar_checks": form_polar_checks, "quadratic_radical_form_checks": quadratic_checks}


def counts():
    for d in range(6, 17):
        data = read(f"d{d:02}.json")
        A, rhs, x, y, objective = [sp.Matrix(data[k]) for k in ("rows", "rhs", "integer_primal", "rational_dual", "objective")]
        assert all(v >= 0 and v.q == 1 for v in x)
        assert all(v >= 0 for v in rhs-A*x) and all(v >= 0 for v in y)
        assert A.T*y == objective and (rhs.T*y)[0] == (objective.T*x)[0] == 15+d
        assert not data["primal_is_full_lattice_phase_data"] and not data["all_lattices_at_this_d_excluded"]
    ledger = read("non_elementary_rank_ledger.json")
    assert [r["d"] for r in ledger["ranks"]] == list(range(5, 32))
    assert [r["status"] for r in ledger["ranks"]] == ["CLOSED"]+["OPEN"]*26
    return {"exact_LP_ILP_pairs": 11, "non_elementary_rank_statuses": 27}


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    result = {"status": "passed", "python": sys.executable}
    for check in (phase_gap, elementary, mixed_realization, counts):
        findings = check()
        result.update(findings)
        print(json.dumps(findings), flush=True)
    result["non_elementary_repeated_labels"] = []
    for b in (7, 6):
        findings = signed_carrier(b)
        result["non_elementary_repeated_labels"].append(findings)
        print(json.dumps(findings), flush=True)
    manifest = read("manifest.json")
    for key in ("certificate_sha256", "producer_sha256", "input_sha256"):
        for path, digest in manifest[key].items():
            assert sha(ROOT/path) == digest, path
        result[key] = manifest[key]
    result["certificate_sha256"]["results/round17/manifest.json"] = sha(OUT/"manifest.json")
    result["verifier_sha256"] = sha(Path(__file__))
    result.update(elementary_remaining_d=list(range(6, 17)), non_elementary_remaining_d=list(range(6, 32)),
                  rank32_settled=False, KILL=False,
                  scope="independent finite arithmetic verification; universal coverage arguments are proved in the report")
    (OUT/"verification.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"status": "passed", "rank32_settled": False, "KILL": False}), flush=True)


if __name__ == "__main__":
    main()


