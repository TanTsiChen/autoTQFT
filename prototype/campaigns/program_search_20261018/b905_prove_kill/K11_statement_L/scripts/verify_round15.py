"""Independent finite-certificate verification; no producer/helper imports."""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import hashlib
import json
import sys

import numpy as np
import sympy as sp
from sympy.matrices.normalforms import smith_normal_form

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round15"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(name):
    return json.loads((OUT / name).read_text())


def span(rows):
    S = {0}
    for x in rows:
        S |= {v ^ x for v in S}
    return S


def rank(rows):
    P = {}
    for x in rows:
        while x:
            p = x & -x
            if p not in P:
                P[p] = x
                break
            x ^= P[p]
    return len(P)


def mat(rows):
    return sp.Matrix([[sp.Rational(x) for x in row] for row in rows])


def mask(v):
    return sum((int(x) % 2) << i for i, x in enumerate(v))


def vec(v, n):
    return sp.Matrix([(v >> i) & 1 for i in range(n)])


def elementary():
    data = read("elementary_d6_nonalternating.json")
    checked = 0
    for model in data["models"]:
        H = span(model["glue_basis"])
        assert len(H) == 64 and all(not (v & w).bit_count() % 2 for v in H for w in H)
        expected = {frozenset((0, w)) for w in H if w}
        expected |= {frozenset((0, v, w, v ^ w)) for v, w in combinations(H-{0}, 2)}
        seen = set()
        for rec in model["records"]:
            Y = span(rec["fixed_glue_subspace"])
            assert frozenset(Y) in expected and frozenset(Y) not in seen
            seen.add(frozenset(Y))
            B = rec["maximal_sign_basis"]
            checks = [v & w for v in Y for w in H]
            assert rank(B) == len(B) == 12-rank(checks)
            assert all(not (b & c).bit_count() % 2 for b in B for c in checks)
            assert span(rec["maximal_sign_checks"]) == span(checks)
            assert len(B) == rec["maximal_image_dimension"]
            labels = [sum(((b >> i) & 1) << j for j, b in enumerate(B)) for i in range(12)]
            status = rec["status"]
            if status == "SINGLE_CHARACTER_GLUE":
                w = rec["supported_glue_word"]
                assert w in H-{0} and len({labels[i] for i in range(12) if w >> i & 1}) == 1
            elif len(Y) == 4:
                assert status == "IMAGE_TOO_SMALL" and len(B) <= 5
            elif len(B) >= 8:
                assert status == "FORBIDDEN_DETERMINANT_TWO_PAIR_AT_B8" and len(B) == 8
                assert len(set(labels)) == 12 and rec["pair"] in H and rec["pair"].bit_count() == 2
            else:
                assert status == "FIXED_GLUE_LINE_ONLY_AT_B_LE_7" and len(B) <= 7
            checked += 1
        assert seen == expected and len(seen) == 714
    assert checked == data["subspaces_checked"] == 2142
    assert data["fixed_glue_dimension_bounds"] == {"b6": 1, "b7": 1, "b8": 0}
    assert data["all_nonalternating_elementary_d6_excluded"]
    for rec in data["rank32_bounds"]:
        assert 16+rec["b"]//2+rec["tau_bound"] == rec["r_bound"] == 20
    return checked


def local_grams(T, units, kind):
    n = T.rows
    T4 = np.array(4*T).astype(np.int64)
    matrices = []
    for unit in units:
        a = unit["a"]
        if kind == "four_four":
            M = np.diag([4*x for x in a]+[2*x for x in unit["b"]])
        else:
            M = np.zeros((n, n), dtype=np.int64)
            for i, x in enumerate(a):
                M[i, i] = 4*x
            M[6:, 6:] = 2*np.array(unit["residual_form"], dtype=np.int64)
        N = T4.T @ M @ T4
        assert np.all(N % 16 == 0)
        G = N//16
        assert np.all(np.diag(G) % 2 == 0)
        assert rank([sum((int(G[i, j]) % 2) << j for j in range(n)) for i in range(n)]) == n
        matrices.append(G)
    return np.array(matrices, dtype=np.int64)


def carrier_basis(T, glue, index):
    n = T.rows
    assert abs(T.det()) == sp.Rational(1, index)
    Ti = T.inv()
    assert all(x.q == 1 for x in Ti)
    E = sp.Matrix.hstack(Ti, *(Ti*sp.Matrix(v)/4 for v in glue))
    assert all(x.q == 1 for x in E)
    D = smith_normal_form(E.applyfunc(int), domain=sp.ZZ)
    assert all(abs(D[j, j]) == 1 for j in range(n))


def six_four():
    data = read("non_elementary_d6_W1.json")
    total_forms = total_images = total_checks = 0
    for model in data["models"]:
        kind = model["kind"]
        coupled = kind != "uncoupled_I2"
        T = mat(model["carrier_basis"])
        carrier_basis(T, model["glue_generators_times_four"], 128)
        expected = set()
        for a in product((1, 3, 5, 7), repeat=6):
            if kind.endswith("I2"):
                for u in (1, 3):
                    v = u if coupled else 4-u
                    if (sum(a)+2*int(coupled)*u) % 8 == 0:
                        expected.add((a, (u, 0, 0, v)))
            else:
                for diag, off in product((0, 2), (1, 3)):
                    if (sum(a)+2*diag) % 8 == 0:
                        expected.add((a, (diag, off, off, diag)))
        units = model["unit_forms"]
        actual = [(tuple(u["a"]), tuple(x for row in u["residual_form"] for x in row)) for u in units]
        assert len(actual) == len(set(actual)) and set(actual) == expected
        G = local_grams(T, units, kind)
        assert hashlib.sha256((G % 4).astype(np.uint8).tobytes()).hexdigest() == model["gram_mod_four_sha256"]
        expected_images = set()
        if kind.endswith("U2"):
            expected_images.add(frozenset((0, 63, 192, 255)))
        else:
            for v in range(1, 256):
                checks = span([63, v])
                if len(checks) != 4:
                    continue
                if any((1 << i) | (1 << j) in checks for i, j in combinations(range(6), 2)):
                    continue
                expected_images.add(frozenset(checks))
            if coupled:
                expected_images.add(frozenset((0, 63)))
        seen = set()
        for rec in model["images"]:
            checkspace = frozenset(span(rec["parity_checks"]))
            assert checkspace in expected_images and checkspace not in seen
            seen.add(checkspace)
            B = rec["image_basis"]
            assert rank(B) == len(B) == 8-rank(rec["parity_checks"])
            assert all(not (b & c).bit_count() % 2 for b in B for c in checkspace)
            signs = [mat(S) for S in rec["image_generators"]]
            for w, S in zip(B, signs):
                assert T*S == sp.diag(*[-1 if w >> i & 1 else 1 for i in range(8)])*T
                assert all(x.q == 1 for x in S)
            equations = [mask((S-sp.eye(8))[i, :]) for S in signs for i in range(8)]
            F = rec["fixed_residue_basis"]
            assert rank(F) == len(F) == 8-rank(equations)
            assert all(not (v & row).bit_count() % 2 for v in F for row in equations)
            V = np.array([[v >> i & 1 for v in F] for i in range(8)], dtype=np.int64)
            P = (V.T @ G @ V) % 2
            for polar in P:
                pr = rank([sum(int(polar[i, j]) << j for j in range(len(F))) for i in range(len(F))])
                assert pr == rec["fixed_polar_rank"]
                assert 4-len(F)+pr//2 == rec["nu"] == 2
            t = rec["additional_independent_determinant_two_signs"]
            if len(B) == 7:
                assert kind == "coupled_I2" and t == 2 and {64, 128} <= span(B)
                assert rank([mask(T.inv()[:, i]) for i in (6, 7)]) == 2
            else:
                assert len(B) == 6 and t == 0
            assert 16+len(B)-2-t == rec["all_phase_rank_bound_at_c32"] <= 20
            total_checks += len(units)
        assert seen == expected_images
        total_forms += len(units)
        total_images += len(seen)
    assert data["all_W1_cases_excluded"] and data["remaining_common_head_dimensions"] == [3]
    return total_forms, total_images, total_checks


def phase_matrix(signs):
    n, b = signs[0].rows, len(signs)
    rows, labels = [], []
    I = sp.eye(n)
    for j in range(b):
        for l in range(n):
            row = [0]*(n*b)
            for i in range(n):
                row[n*j+i] = int((I+signs[j])[i, l])
            rows.append(row); labels.append((j, -1, l))
        for k in range(j):
            for l in range(n):
                row = [0]*(n*b)
                for i in range(n):
                    row[n*j+i] = int((signs[k]-I)[i, l])
                    row[n*k+i] = int((I-signs[j])[i, l])
                rows.append(row); labels.append((j, k, l))
    return np.array(rows, dtype=np.int64), labels


def four_four():
    data = read("non_elementary_d6_b8.json")
    T = mat(data["carrier_basis"])
    carrier_basis(T, data["glue_generators_times_four"], 128)
    expected_units = {(a, tuple(v for u in pair for v in (u, u)))
                      for a in product((1, 3, 5, 7), repeat=4)
                      for pair in product((1, 3), repeat=3) if (sum(a)+2*sum(pair)) % 8 == 0}
    assert len(expected_units) == 512
    profiles = {tuple(sorted(((v >> (2*j)) & 3).bit_count() for j in range(3)))
                for v in range(64) if v.bit_count() >= 3}
    seen = set()
    systems = terms = 0
    for rec in data["images"]:
        profile = tuple(sorted(((rec["outer_check"] >> (2*j)) & 3).bit_count() for j in range(3)))
        key = profile, rec["inner_check_weight"]
        assert key not in seen and profile in profiles and key[1] in (0, 1, 2)
        seen.add(key)
        units = rec["forms"]
        assert len(units) == 512 and {(tuple(u["a"]), tuple(u["b"])) for u in units} == expected_units
        G = local_grams(T, units, "four_four")
        B = rec["image_basis"]
        assert rank(B) == len(B) == 8 and rank(rec["parity_checks"]) == 2
        assert all(not (b & c).bit_count() % 2 for b in B for c in rec["parity_checks"])
        signs = [mat(S) for S in rec["image_generators"]]
        for w, S in zip(B, signs):
            assert T*S == sp.diag(*[-1 if w >> i & 1 else 1 for i in range(10)])*T
            assert all(x.q == 1 for x in S)
        A, labels = phase_matrix(signs)
        assert A.shape == (360, 80) and np.array_equal(A, np.array(rec["equation_matrix"]).astype(np.int64))
        C = np.tril(G, -1)
        for i in range(10):
            C[:, i, i] = G[:, i, i]//2
        arrays = [np.array(S).astype(np.int64) for S in signs]
        differences = [C-S.T @ C @ S for S in arrays]
        def F(j, v):
            result = np.zeros(512, dtype=np.int64)
            for p in range(10):
                for q in range(p+1, 10):
                    if int(v[p]) % 2 and int(v[q]) % 2:
                        result += differences[j][:, p, q]
            return result % 2
        sums = []
        for relation in rec["integer_left_kernel_relations"]:
            total = np.zeros(512, dtype=np.int64)
            coefficient = np.zeros(80, dtype=np.int64)
            for index, scale in relation:
                coefficient += scale*A[index]
                j, k, l = labels[index]
                rhs = F(j, arrays[j][:, l]) if k < 0 else (F(k, arrays[j][:, l]) ^ F(j, arrays[k][:, l]))
                total += scale*rhs
            assert np.all(coefficient == 0)
            sums.append(total)
        for i, u in enumerate(units):
            value = int(sums[u["relation"]][i])
            assert value == u["rhs_integer_sum"] and value % 2 == 1
            terms += len(rec["integer_left_kernel_relations"][u["relation"]])
        systems += len(units)
    assert seen == {(p, t) for p in profiles for t in (0, 1, 2)}
    assert systems == data["systems_excluded"] == 9216
    assert data["non_elementary_d6_remaining_b"] == [6, 7]
    return systems, terms


def primitive(U):
    assert all(x.q == 1 for x in U)
    if U.cols:
        D = smith_normal_form(U.applyfunc(int), domain=sp.ZZ)
        assert all(abs(D[i, i]) == 1 for i in range(U.cols))


def realization():
    data = read("non_elementary_d6_realization.json")
    G, T, J = (mat(data[k]) for k in ("gram", "basis_in_character_coordinates", "character_sum_basis"))
    local = [mat(M) for M in data["local_grams"]]
    Q = sp.diag(*local)
    assert T*J == sp.eye(32) and T.T*Q*T == G and G.det() == 1
    assert all(x.q == 1 for x in G) and all(G[i, i] % 2 == 0 for i in range(32))
    assert all(M[:i, :i].det() > 0 for M in local for i in range(1, M.rows+1))
    D = smith_normal_form(J.applyfunc(int), domain=sp.ZZ)
    assert sorted(abs(int(D[i, i])) for i in range(32)) == data["smith_invariants"] == [1]*26+[2]*5+[4]
    ranks = data["character_ranks"]
    starts = [sum(ranks[:i]) for i in range(8)]
    for i, n in enumerate(ranks):
        primitive(J[:, starts[i]:starts[i]+n])
    B = data["image_basis"]
    assert rank(B) == 6 and all(not (b & c).bit_count() % 2 for b in B for c in data["image_checks"])
    assert 255 not in span(B) and data["no_scalar_negation_in_image"]
    signs = [mat(M) for M in data["image_generators"]]
    M = data["phase_denominator"]
    phases = [sp.Matrix(v) for v in data["generator_phase_numerators"]]
    assert M > 0 and M & (M-1) == 0
    C = sp.zeros(32)
    for i in range(32):
        C[i, i] = G[i, i]/2
        for j in range(i):
            C[i, j] = G[i, j]
    f_cache = {}
    def f(S, x):
        key = tuple(S)
        if key not in f_cache:
            A = C-S.T*C*S
            f_cache[key] = [(i, j) for i in range(32) for j in range(i+1, 32) if int(A[i, j]) % 2]
        return sum(int(x[i])*int(x[j]) for i, j in f_cache[key]) % 2
    def compose(g, h):
        S, t = g; R, u = h
        return S*R, (u+R.T*t+sp.Matrix([(M//2)*f(S, R[:, j]) for j in range(32)])).applyfunc(lambda v: int(v) % M)
    I, zero = sp.eye(32), sp.zeros(32, 1)
    gens = list(zip(signs, phases))
    for j, (w, g) in enumerate(zip(B, gens)):
        S, _ = g
        diagonal = [-1 if w >> i & 1 else 1 for i, n in enumerate(ranks) for _ in range(n)]
        assert T*S == sp.diag(*diagonal)*T and S.T*G*S == G and all(x.q == 1 for x in S)
        assert compose(g, g) == (I, zero)
        assert all(compose(g, h) == compose(h, g) for h in gens[:j])
    elements = [(I, zero)]
    for g in gens:
        elements += [compose(h, g) for h in list(elements)]
    assert len(elements) == len(data["image_records"]) == 64
    histogram = Counter()
    for word, ((S, t), rec) in enumerate(zip(elements, data["image_records"])):
        assert word == rec["image_word"] and list(map(int, t)) == rec["phase_numerators"]
        U = mat(rec["fixed_basis"])
        primitive(U)
        assert (S-I)*U == sp.zeros(32, U.cols) and U.cols == 32-(S-I).rank()
        chars = []
        for j in range(U.cols):
            value = (int((t.T*U[:, j])[0])+(M//2)*f(S, U[:, j])) % M
            assert value in (0, M//2)
            chars.append(value//(M//2))
        assert chars == rec["fixed_character"]
        value = sp.Integer(32-U.cols)
        if U.cols:
            y = sp.Matrix(chars)
            value += 2*(y.T*(U.T*G*U).inv()*y)[0]
        assert value == rec["type_numerator"] and value.q == 1 and value % 4 == 0
        histogram[int(value) % 8] += 1
    F = data["fixed_residue_basis"]
    equations = [mask((S-I)[i, :]) for S in signs for i in range(32)]
    assert rank(F) == len(F) == 32-rank(equations)
    assert all(not (v & e).bit_count() % 2 for v in F for e in equations)
    V = sp.Matrix.hstack(*(vec(v, 32) for v in F))
    polar = [mask(row) for row in (V.T*G*V).tolist()]
    assert polar == data["fixed_polar_rows"] and rank(polar) == data["fixed_polar_rank"]
    assert len(F)-rank(polar)//2 == data["toral_dimension_bound"] == 14
    assert data["all_phase_rank_bound"] == 20 and not data["KILL"]
    words = {(0,)*8}
    for row in data["glue_generators"]:
        words = {tuple((x+k*y) % order for x, y, order in zip(w, row, [4]*6+[2]*2)) for w in words for k in range(4)}
    assert len(words) == 128 and sorted(words) == [tuple(w) for w in data["glue_words"]]
    roots = 324
    for word, saved in zip(sorted(words), data["glue_coset_minimum_norms"]):
        norm = sum(sp.Rational(3, 4) if x % 2 else int(bool(x)) for x in word[:6])+sp.Rational(3, 2)*sum(word[6:])
        assert norm == sp.Rational(saved)
        if norm == 2:
            assert not any(word[6:]) and all(x in (0, 2) for x in word[:6])
            roots += 6**sum(bool(x) for x in word[:6])
    assert roots == data["root_count"] == 864
    return {"image_fibers": 64, "type_residue_histogram": dict(histogram), "fixed_dimension": len(F),
            "fixed_polar_rank": rank(polar), "all_phase_rank_bound": 20}


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    fixed = elementary()
    print(json.dumps({"elementary_fixed_glue_subspaces_verified": fixed}), flush=True)
    forms, images, checks = six_four()
    print(json.dumps({"W1_forms": forms, "W1_images": images, "W1_form_image_checks": checks}), flush=True)
    systems, terms = four_four()
    print(json.dumps({"b8_phase_contradictions": systems, "relation_terms": terms}), flush=True)
    realized = realization()
    count = 0
    for d in range(6, 17):
        data = read(f"d{d:02}.json")
        A, rhs, x, y, objective = [sp.Matrix(data[k]) for k in ("rows", "rhs", "integer_primal", "rational_dual", "objective")]
        assert all(v >= 0 for v in rhs-A*x) and all(v >= 0 for v in x) and all(v >= 0 for v in y)
        assert A.T*y == objective and (x.T*objective)[0] == (y.T*rhs)[0] == 15+d
        if d == 6:
            assert data["rows"][-1] == [0, -1, 0, 0, 0] and data["rhs"][-1] == -1
        count += 1
    manifest = read("manifest.json")
    for key in ("certificate_sha256", "producer_sha256", "input_sha256"):
        for name, digest in manifest[key].items():
            assert sha(ROOT/name) == digest, name
    result = {"status": "passed", "python": sys.executable,
              "elementary_fixed_glue_subspaces_verified": fixed,
              "all_nonalternating_elementary_d6_excluded": True,
              "W1_unit_forms": forms, "W1_images": images, "W1_form_image_checks": checks,
              "non_elementary_d6_W1_excluded": True, "b8_full_phase_contradictions": systems,
              "b8_integer_relation_terms": terms, "non_elementary_d6_remaining_W": [3],
              "non_elementary_d6_remaining_b": [6, 7], "realization": realized, "exact_LP_ILP_pairs": count,
              "elementary_remaining_d": list(range(6, 17)), "non_elementary_remaining_d": list(range(6, 32)),
              "rank32_settled": False, "KILL": False,
              "certificate_sha256": {**manifest["certificate_sha256"], "results/round15/manifest.json": sha(OUT/"manifest.json")},
              "producer_sha256": manifest["producer_sha256"], "input_sha256": manifest["input_sha256"],
              "verifier_sha256": sha(Path(__file__)),
              "scope": "independent arithmetic checks; universal coverage reductions are proved in the report"}
    (OUT/"verification.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({k: v for k, v in result.items() if not k.endswith("sha256")}), flush=True)


if __name__ == "__main__":
    main()
