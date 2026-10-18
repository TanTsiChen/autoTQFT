"""Independent round-16 verifier; imports no producers or lattice helpers.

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
OUT = ROOT / "results/round16"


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
    data = read("elementary_d7_realization.json")
    G, T, J = mat(data["gram"]), mat(data["basis_in_euclidean_coordinates"]), mat(data["character_sum_basis"])
    I = sp.eye(32)
    assert G == T.T*T and G == G.T and G.det() == 1
    assert all(v.q == 1 for v in G) and all(G[i, i] % 2 == 0 for i in range(32))
    # T is invertible, so its Euclidean Gram matrix is positive definite.
    assert T.det() != 0 and abs(J.det()) == 128
    smith = smith_normal_form(J.applyfunc(int), domain=sp.ZZ)
    assert sorted(abs(int(smith[i, i])) for i in range(32)) == [1]*25+[2]*7
    sizes = [4]*6+[8]
    starts = [sum(sizes[:i]) for i in range(7)]
    signs = [mat(S) for S in data["image_generators"]]
    phases = data["generator_phases"]
    for i, S in enumerate(signs):
        assert S == T.inv()*sp.diag(*[-1 if starts[i] <= j < starts[i]+sizes[i] else 1 for j in range(32)])*T
        assert all(v.q == 1 for v in S) and S.T*G*S == G
        primitive(J[:, starts[i]:starts[i]+sizes[i]])
    H = span(data["glue_basis"])
    assert len(H) == 128
    minima = [sum(0 if not (h >> (2*i) & 3) else
                  1 if i < 6 or (h >> (2*i) & 3) == 3 else 2 for i in range(7)) for h in H]
    assert sorted(minima) == sorted(data["glue_coset_minimum_norms"])
    assert min(v for v in minima if v) == 4
    assert sum(2*n*(n-1) for n in sizes) == data["root_count"] == 256
    assert all(sum(bool(h >> (2*i) & 3) for i in range(7)) != 1 for h in H)
    assert [h for h in H if all((h & (3 << (2*i))) in H for i in range(7))] == [0]
    C = cocycle(G)
    fs = [f_function(C, S) for S in signs]
    eq = []
    for j in range(6):
        for col in range(32):
            eq.append((bitmask((I+signs[j])[:, col]) << (32*j), fs[j](signs[j][:, col])))
        for k in range(j):
            for col in range(32):
                row = (bitmask((signs[k]-I)[:, col]) << (32*j)) ^ (bitmask((I-signs[j])[:, col]) << (32*k))
                eq.append((row, (fs[k](signs[j][:, col])+fs[j](signs[k][:, col])) % 2))
    assert len(eq) == data["section_equation_count"] == 672
    assert rank(row for row, rhs in eq) == data["section_equation_rank"] == 42
    assignment = sum(phases[j] << (32*j) for j in range(6))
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
    assert rank(fixed_rows) == 7 and rank(F) == 25
    assert all((r & v).bit_count() % 2 == 0 for r in fixed_rows for v in F)
    toral_phases = [bitmask(G*bitvector(v, 32)) for v in F]
    translations = [p << (32*j) for j in range(6) for p in toral_phases]
    assert rank(translations) == 150
    assert all((row & p).bit_count() % 2 == 0 for row, rhs in eq for p in translations)
    # Thus every solution gives the same maximal group after toral translation.
    W, R = data["quotient_toral_basis"], data["radical_toral_basis"]
    assert len(W) == 18 and len(R) == 7 and rank([*W, *R]) == 25
    V = sp.Matrix.hstack(*(bitvector(v, 32) for v in [*W, *R]))
    assert all((r & v).bit_count() % 2 == 0 for r in fixed_rows for v in [*W, *R])
    quotient_blocks = [i for i, n in enumerate(sizes) for _ in range(n-2)]
    norms = [1]*12+[0]*6
    assert norms == data["quotient_norms"]
    evaluations, seen = 0, set()
    for rec in data["image_records"]:
        word = rec["image_word"]
        assert word not in seen
        seen.add(word)
        S, phase = I, 0
        for i in range(7):
            if word >> i & 1:
                S, phase = compose(S, phase, signs[i], phases[i])
        assert phase == rec["phase_mask"]
        n = sum(sizes[i] for i in range(7) if not word >> i & 1)
        U = mat(rec["fixed_basis"]) if n else sp.zeros(32, 0)
        assert U.shape == (32, n) and S*U == U
        assert all(v.q == 1 for v in U)
        primitive(U)
        fs_image = f_function(C, S)
        char = [fs_image(U[:, j]) ^ ((phase & bitmask(U[:, j])).bit_count() % 2) for j in range(n)]
        assert char == rec["fixed_character"]
        change = (V.T*G*U).applyfunc(lambda v: int(v) % 2)
        changes = [bitmask(change[j, :]) for j in range(25)]
        char_mask = bitmask(char)
        if n:
            inv = (U.T*G*U).inv()
            den = lcm(*(int(v.q) for v in inv))
            scaled = [[int(den*inv[i, j]) for j in range(n)] for i in range(n)]
        else:
            den, scaled = 1, []
        tests = [()] + [(i,) for i in range(25)] + list(combinations(range(25), 2))
        for selected in tests:
            fixed_char = char_mask
            for j in selected: fixed_char ^= changes[j]
            indices = [j for j in range(n) if fixed_char >> j & 1]
            numerator = (32-n)*den+2*sum(scaled[i][j] for i in indices for j in indices)
            assert numerator % (4*den) == 0
            expected = (word & 63).bit_count() % 2
            for j in selected:
                if j < 18 and norms[j] and not word >> quotient_blocks[j] & 1: expected ^= 1
            if len(selected) == 2:
                j, k = selected
                if j < 18 and k == (j ^ 1) and not word >> quotient_blocks[j] & 1: expected ^= 1
            assert numerator % (8*den) == 4*den*expected
            if not selected: assert numerator == den*rec["type_numerator"]
            evaluations += 1
        assert rec["toral_linear"] == [int(j < 18 and norms[j] and not word >> quotient_blocks[j] & 1) if j < 18 else 0 for j in range(25)]
        assert rec["toral_polar"] == [1 << (j ^ 1) if j < 18 and not word >> quotient_blocks[j] & 1 else 0 for j in range(25)]
    assert seen == set(range(128)) and evaluations == 41728
    # Six independent H8 code models including their six zero radical bits.
    for e, x, y, z in product(range(2), repeat=4):
        codeword = (15 if e else 0) ^ (51 if x else 0) ^ (85 if y else 0) ^ (255 if z else 0)
        assert codeword.bit_count() % 4 == 0
        assert (codeword.bit_count()//4) % 2 == (e+(1+e)*(x+y+x*y)) % 2
    assert len(span([15, 51, 85, 255])) == 16
    assert 1+1+3+(5*48)//16 == data["rank_bound"] == 20
    assert data["maximal_elementary_groups"] == 1 and data["all_phases_on_this_image_excluded"]
    return {"new_elementary_d7_images": 1, "image_fibers_verified": 128,
            "exact_original_type_evaluations": evaluations, "all_phase_rank_bound": 20}


def uniform():
    data = read("uniform_alternating_branch.json")
    assert len(data["H8_anomaly_embedding"]) == 16
    seen = set()
    for row in data["H8_anomaly_embedding"]:
        e, x, y, z = row["coordinates"]
        w = (15*e) ^ (51*x) ^ (85*y) ^ (255*z)
        assert w == row["codeword"] and w not in seen
        seen.add(w)
        assert w.bit_count() % 4 == 0
        assert row["anomaly"] == w.bit_count()//4 % 2 == (e+(1+e)*(x+y+x*y)) % 2
    expected = set()
    # All cuts of eight consecutive unit positions enumerate the compositions.
    for cuts in range(128):
        parts, start = [], 0
        for end in range(1, 9):
            if end == 8 or cuts >> (end-1) & 1:
                parts.append(end-start)
                start = end
        expected.add(tuple(sorted(parts)))
    cases = data["rank32_partitions"]
    assert {tuple(n//4 for n in r["character_ranks"]) for r in cases} == expected and len(cases) == 22
    for rec in cases:
        m = [n//4 for n in rec["character_ranks"]]
        j, a, e = sum(x % 2 for x in m), sum(x > 1 for x in m), sum(x % 2 == 0 for x in m)
        assert (j, a, e) == (rec["odd_quarters"], rec["heavy_sign_hyperplanes"], rec["unused_radical_cost"])
        hp = sum(2*x-2 if x % 2 else 2*x-1 for x in m)
        assert hp == rec["hyperbolic_absorption_cost"] == 16-2*j-e
        assert rec["triply_even_code_length"] == 8*j and rec["Liu_rank_bound"] == 5*j//2
        assert a+e+hp+5*j//2 == rec["total_rank_bound"] <= 20
        assert all(2*int(x > 1)+x % 2 <= x for x in m)
    for model in data["phase_models"]:
        h = model["d"]
        H = span(model["glue_basis"])
        assert len(H) == 2**h
        assert min(sum(bool(w >> (2*i) & 3) for i in range(h)) for w in H if w) == model["minimum_glue_block_support"] >= 3
        rows = []
        for i in range(h):
            rows += [(w & ~(3 << (2*i))) << (2*h*i) for w in model["glue_basis"]]
        for i in range(h):
            for j in range(i):
                rows += [((w & (3 << (2*j))) << (2*h*i)) ^ ((w & (3 << (2*i))) << (2*h*j)) for w in model["glue_basis"]]
        assert len(rows) == model["equations"]
        K = model["phase_kernel_basis"]
        assert rank(K) == len(K) == 2*h and rank(rows) == model["coefficient_rank"] == 2*h*h-len(K)
        for v in K:
            assert all((v & row).bit_count() % 2 == 0 for row in rows)
            phases = [v >> (2*h*i) & ((1 << (2*h))-1) for i in range(h)]
            assert all(t & ~(3 << (2*i)) == 0 for i, t in enumerate(phases))
    assert data["universal_bound"] == "r <= 5c/8" and not data["unrestricted_uniform_bound_proved"]
    return {"uniform_rank32_partitions": 22, "uniform_phase_models": 3, "uniform_alternating_branch_verified": True}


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


def independent_orbit_cover(data):
    maps = []
    for p in data["permutation_generators"]:
        assert sorted(p) == list(range(10)) and sorted(p[:4]) == list(range(4))
        assert {frozenset(p[4+2*j:6+2*j]) for j in range(3)} == {frozenset((4+2*j, 5+2*j)) for j in range(3)}
        maps.append([sum(((w >> i) & 1) << p[i] for i in range(10)) for w in range(1024)])
    def key(rows):
        return sum(w << (10*j) for j, w in enumerate(rows))
    seen = set()
    for rec in data["records"]:
        checks = canonical(rec["parity_checks"])
        assert len(checks) == 10-data["b"] and 15 in span(checks)
        assert key(checks) not in seen
        seen.add(key(checks))
        todo = deque([checks])
        total = 0
        while todo:
            rows = todo.popleft()
            total += 1
            for move in maps:
                nxt = canonical(move[w] for w in rows)
                k = key(nxt)
                if k not in seen:
                    seen.add(k)
                    todo.append(nxt)
        assert total == rec["orbit_size"]
    k = 9-data["b"]
    expected = int(sp.prod(2**(9-i)-1 for i in range(k))/sp.prod(2**(k-i)-1 for i in range(k)))
    assert len(seen) == data["total_images"] == expected
    return len(seen)


def signed_carrier(b):
    data = read(f"non_elementary_d6_b{b}_ten_blocks.json")
    total = independent_orbit_cover(data)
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
    C = np.tril(forms, -1)
    for i in range(10):
        C[:, i, i] = forms[:, i, i]//2
    counts = Counter()
    contradictions = terms = form_polar_checks = quadratic_checks = 0
    for rec in data["records"]:
        B = rec["image_basis"]
        assert rank(B) == len(B) == b
        assert all(not (w & c).bit_count() % 2 for w in B for c in rec["parity_checks"])
        labels = [sum(((v >> i) & 1) << j for j, v in enumerate(B)) for i in range(10)]
        distinct = len(set(labels)) == 10
        assert distinct == rec["distinct_character_labels"]
        status = rec["status"]
        counts[status] += rec["orbit_size"]
        if not distinct:
            assert status == "NOT_TEN_DISTINCT_CHARACTER_BLOCKS"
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
                answer = np.zeros(512, dtype=np.int64)
                for u in range(10):
                    for v1 in range(u+1, 10):
                        if (key[1] >> u & 1) and (key[1] >> v1 & 1):
                            answer += differences[j][:, u, v1]
                cache[key] = answer % 2
            return cache[key]
        sums = []
        for relation in rec["integer_relations"]:
            coefficient = np.zeros(10*b, dtype=np.int64)
            value = np.zeros(512, dtype=np.int64)
            assert sum(abs(scale) for _, scale in relation)*int(np.max(np.abs(A))) < 2**62
            for index, scale in relation:
                coefficient += scale*A[index]
                j, k, l = rhs_labels[index]
                f = Fvalue(j, signs[j][:, l]) if k < 0 else Fvalue(k, signs[j][:, l]) ^ Fvalue(j, signs[k][:, l])
                value += scale*f
            assert np.all(coefficient == 0)
            sums.append(value)
        assert len(rec["form_certificates"]) == 512
        for i, cert in enumerate(rec["form_certificates"]):
            value = int(sums[cert["relation"]][i])
            assert value == cert["rhs_integer_sum"] and value % 2 == 1
            contradictions += 1
            terms += len(rec["integer_relations"][cert["relation"]])
    assert dict(counts) == data["counts"] and data["all_ten_block_cases_excluded"]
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
    for check in (uniform, elementary, counts):
        findings = check()
        result.update(findings)
        print(json.dumps(findings), flush=True)
    result["non_elementary_ten_blocks"] = []
    for b in (7, 6):
        findings = signed_carrier(b)
        result["non_elementary_ten_blocks"].append(findings)
        print(json.dumps(findings), flush=True)
    manifest = read("manifest.json")
    for key in ("certificate_sha256", "producer_sha256", "input_sha256"):
        for path, digest in manifest[key].items():
            assert sha(ROOT/path) == digest, path
        result[key] = manifest[key]
    result["certificate_sha256"]["results/round16/manifest.json"] = sha(OUT/"manifest.json")
    result["verifier_sha256"] = sha(Path(__file__))
    result.update(elementary_remaining_d=list(range(6, 17)), non_elementary_remaining_d=list(range(6, 32)),
                  rank32_settled=False, KILL=False,
                  scope="independent finite arithmetic verification; universal coverage arguments are proved in the report")
    (OUT/"verification.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"status": "passed", "rank32_settled": False, "KILL": False}), flush=True)


if __name__ == "__main__":
    main()


