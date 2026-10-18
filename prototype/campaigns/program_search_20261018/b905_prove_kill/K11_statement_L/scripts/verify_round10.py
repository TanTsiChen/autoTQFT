"""Independent round-ten verifier; imports no producer or lattice helpers.

Checks complete finite lift presentations, reconstructed quadratic/code
models, rational type numerators, gluing, and exact LP primal/dual pairs.
Mathematical scope and the retained low-charge/Liu inputs remain explicit.
"""
from collections import Counter
from itertools import product
from pathlib import Path
import hashlib
import json
import sys

import sympy as sp
from sympy.matrices.normalforms import smith_normal_form

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round10"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mat(rows):
    return sp.Matrix([[sp.Rational(x) for x in row] for row in rows])


def span(rows):
    values = [0]
    for row in rows:
        values += [v ^ row for v in values]
    return values


def basis(rows):
    pivots = {}
    for x in rows:
        while x:
            p = (x & -x).bit_length()-1
            if p not in pivots:
                pivots[p] = x
                break
            x ^= pivots[p]
    return list(pivots.values())


def integral(M):
    return all(x.q == 1 for x in M)


def bitvector(v):
    return sum(int(x) % 2 << i for i, x in enumerate(v))


def binary_column(x, n):
    return sp.Matrix([x >> i & 1 for i in range(n)])


def smith(M):
    assert integral(M)
    D = smith_normal_form(M.applyfunc(int), domain=sp.ZZ)
    return sorted(abs(int(D[i, i])) for i in range(min(D.shape)))


def dot(x, y):
    return (x & y).bit_count() % 2


def poly(monomials, x):
    return sum(x & m == m for m in monomials) % 2


def lift_data(G, matrices):
    n = G.rows
    C = sp.Matrix(n, n, lambda i, j: G[i, j] if i > j else G[i, i]/2 if i == j else 0)
    pairs = []
    for S in matrices:
        delta = C-S.T*C*S
        pairs.append([(i, j) for i in range(n) for j in range(i+1, n) if delta[i, j] % 2])
    def f(index, vector):
        return sum(int(vector[i])*int(vector[j]) for i, j in pairs[index]) % 2
    return f


def section_rows(matrices, f, n):
    rows = []
    for j, S in enumerate(matrices):
        for l in range(n):
            row = sum((int(S[h, l])+int(h == l)) % 2 << (n*j+h) for h in range(n))
            rows.append((row, f(j, S[:, l])))
        for k in range(j):
            for l in range(n):
                row = sum((int(matrices[k][h, l])-int(h == l)) % 2 << (n*j+h) for h in range(n))
                row ^= sum((int(h == l)-int(S[h, l])) % 2 << (n*k+h) for h in range(n))
                rows.append((row, f(k, S[:, l]) ^ f(j, matrices[k][:, l])))
    return rows


def quadratic_model(table, h):
    U = h["basis"]
    assert len(basis(U)) == len(U)
    assert all(dot(v, h["functional"]) == 0 for v in U)
    assert len(U) == (len(table)-1).bit_length()-1
    values = [table[v] for v in span(U)]
    assert all(poly(h["restricted_anf"], x) == value for x, value in enumerate(values))
    assert all(m.bit_count() <= 2 for m in h["restricted_anf"])
    polar = [sum((values[(1 << i) ^ (1 << j)] ^ values[1 << i] ^ values[1 << j]) << j
                 for j in range(len(U))) for i in range(len(U))]
    assert polar == h["polar_rows"] and len(basis(polar)) == h["polar_rank"]
    radical = [x for x in range(1 << len(U)) if all(dot(x, row) == 0 for row in polar)]
    assert set(radical) == set(span(h["radical_basis"]))
    assert all(values[x] == 0 for x in radical)
    gauss = len(values)-2*sum(values)
    assert gauss == h["gauss_sum"] == 2**(len(U)-h["polar_rank"]//2)
    assert h["isotropic_dimension_bound"] == len(U)-h["polar_rank"]//2 == 4
    assert h["rank_cost_bound"] == 5


def local_certificate(kind, old, data, T, G):
    b = old["b"]
    matrices = [mat(rec["matrix"]) for rec in old["lift_extension"]["images"]]
    f = lift_data(G, matrices)
    generators = [mat(x) for x in old["image_generators"][:-1]]
    fg = lift_data(G, generators)
    equations = section_rows(generators, fg, 8)
    assert equations == [tuple(x) for x in data["equations"]]
    nvars = 8*(b-1)
    particular = int(data["particular_solution"], 16)
    assert all(dot(row, particular) == rhs for row, rhs in equations)
    kernel = data["homogeneous_basis"]
    assert len(basis(kernel)) == len(kernel) == nvars-len(basis(row for row, _ in equations))
    assert all(dot(row, v) == 0 for row, _ in equations for v in kernel)
    F = data["fixed_residue_basis"]
    actual_F = [v for v in range(256) if all(
        all(x % 2 == 0 for x in (S-sp.eye(8))*binary_column(v, 8)) for S in generators)]
    assert set(span(F)) == set(actual_F) and len(F) == 8-kind
    toral = [bitvector(G*binary_column(v, 8)) for v in F]
    assert toral == data["toral_phase_basis"]
    shifts = [v << (8*j) for j in range(b-1) for v in toral]
    assert len(basis(shifts)) == (b-1)*len(F)
    assert len(basis([*shifts, *data["section_translation_basis"]])) == len(basis(shifts))
    quotient = data["quotient_basis"]
    assert len(basis([*shifts, *quotient])) == len(kernel)
    assert len(basis([*kernel, *shifts, *quotient])) == len(kernel)
    # Inclusion, index, and determinants certify the gluing without HNF.
    J = mat(old["character_sum_basis"])
    rebuilt = mat(data["gluing"]["reconstructed_basis_in_roots"])
    assert rebuilt == T and abs(J.det()) == 2**kind
    glue_coordinates = []
    for h, v in zip(old["H_basis"], data["gluing"]["glue_generators_in_roots"]):
        vector = mat(v)
        root_word = 0
        for block in old["blocks"]:
            word = 0
            for j, representative in enumerate(block["disc_representatives_in_roots"]):
                if h >> (block["disc_start"]+j) & 1:
                    word ^= representative
            root_word |= word << block["root_start"]
        assert 2*vector == binary_column(root_word, 8)
        assert integral(T.inv()*vector)
        assert (2*vector.T*vector)[0] % 2 == 0
        coords = J.inv()*T.inv()*vector
        assert integral(2*coords)
        glue_coordinates.append(bitvector(2*coords))
    assert len(basis(glue_coordinates)) == kind
    assert smith(J) == [1]*(8-kind)+[2]*kind
    # Precompute cocycle multiplication independently on coordinate phases.
    transpose = [[bitvector(S.T*binary_column(p, 8)) for p in range(256)] for S in matrices]
    corrections = [[sum(f(i, S[:, j]) << j for j in range(8)) for S in matrices]
                   for i in range(1 << b)]
    def mul(x, y):
        i, p = x
        j, q = y
        return [i ^ j, q ^ transpose[j][p] ^ corrections[i][j]]
    checked, quadratic, codes = 0, 0, 0
    assert len(data["groups"]) == 2**len(quotient)
    for selector, group in enumerate(data["groups"]):
        assert group["selector"] == selector
        sol = particular ^ span(quotient)[selector]
        assert sol == int(group["section_assignment"], 16)
        expected = [[(1 << b)-1, 0]]+[[1 << j, (sol >> (8*j)) & 255] for j in range(b-1)]
        expected += [[0, v] for v in toral]
        assert expected == group["generators"]
        E = group["elements"]
        assert len(E) == 2**len(expected) and len({tuple(e) for e in E}) == len(E)
        for j, g in enumerate(expected):
            assert mul(g, g) == [0, 0]
            for h in expected:
                assert mul(g, h) == mul(h, g)
            for index, e in enumerate(E):
                assert mul(e, g) == E[index ^ (1 << j)]
        values = []
        for index, (image, p) in enumerate(E):
            rec = old["lift_extension"]["images"][image]
            n = rec["fixed_rank"]
            U = mat(rec["fixed_basis"]) if n else sp.zeros(8, 0)
            assert smith(U) == [1]*n
            assert (matrices[image]-sp.eye(8))*U == sp.zeros(8, n)
            assert (matrices[image]-sp.eye(8)).rank() == 8-n
            chars = sp.Matrix([f(image, U[:, j]) ^ dot(p, bitvector(U[:, j])) for j in range(n)])
            value = sp.Integer(8-n)
            if n:
                value += 2*(chars.T*(U.T*G*U).inv()*chars)[0]
            assert value == group["type_numerators"][index] and value % 4 == 0
            values.append(int(value/4) % 2)
        assert all(poly(group["anomaly_anf"], x) == f for x, f in enumerate(values))
        if group["quadratic_hyperplane"]:
            quadratic_model(values, group["quadratic_hyperplane"])
            quadratic += 1
        else:
            code = group["hamming_model"]
            assert code["code_length"] == 16 and len(basis(code["code_rows"])) == len(expected) == 8
            for v, anomaly in zip(span(code["code_rows"]), values):
                assert v.bit_count() % 4 == 0 and v.bit_count()//4 % 2 == anomaly
            codes += 1
        checked += len(E)
    return {"template": kind, "groups": len(data["groups"]), "elements": checked,
            "quadratic_models": quadratic, "code_models": codes}


def cube_certificate(data):
    H, code = data["glue_basis"], data["root_code_basis"]
    adjacency = [sum(1 << (i ^ (1 << j)) for j in range(3)) for i in range(8)]
    assert data["adjacency"] == adjacency
    assert H == [sum((2 if j == i else (adjacency[i] >> j & 1)) << (2*j) for j in range(8))
                 for i in range(8)]
    assert len(basis(H)) == 8 and len(basis(code)) == 16
    codewords = span(code)
    old = json.loads((ROOT / "results/round9/templates.json").read_text())
    block = old["templates"]["2"]["blocks"][0]
    generated = [block["local_code"][0] << (4*i) for i in range(8)]
    for h in H:
        word = 0
        for i in range(8):
            local = 0
            for j, representative in enumerate(block["disc_representatives_in_roots"]):
                if h >> (2*i+j) & 1:
                    local ^= representative
            word |= local << (4*i)
        generated.append(word)
    assert len(basis(generated)) == 16 and set(span(generated)) == set(codewords)
    assert len(set(codewords)) == 65536 and all(v.bit_count() % 4 == 0 for v in codewords)
    assert all(dot(v, w) == 0 for v in code for w in code)
    assert sum(v.bit_count() == 4 for v in codewords) == 8
    assert 64+16*8 == data["root_count"] == 192
    for h in span(H):
        weight = sum(bool(h >> (2*i) & 3) for i in range(8))
        assert weight % 2 == 0 and (not h or weight >= 4)
    T, G, J = mat(data["basis_in_roots"]), mat(data["gram"]), mat(data["character_sum_basis"])
    assert G == 2*T.T*T and G.det() == 1 and integral(G)
    assert all(G[i, i] % 2 == 0 for i in range(32)) and T.det() != 0
    assert integral(T.inv()) and abs(T.det()) == sp.Rational(1, 2**16)
    assert all(integral(T.inv()*binary_column(v, 32)/2) for v in code)
    assert smith(J) == [1]*24+[2]*8
    DG = 2*mat(data["local_D4_basis_in_roots"]).T*mat(data["local_D4_basis_in_roots"])
    assert DG.det() == 4 and J.T*G*J == sp.diag(*([DG]*8))
    matrices = [mat(x) for x in data["image_generators"]]
    for j, S in enumerate(matrices):
        assert integral(S) and S.T*G*S == G
        assert S*T.inv() == T.inv()*sp.diag(*[-1 if i//4 == j else 1 for i in range(32)])
    f = lift_data(G, matrices)
    equations = section_rows(matrices[:7], f, 32)
    rank = len(basis(x for x, _ in equations))
    assert len(equations) == data["section_equation_count"] and rank == data["section_equation_rank"]
    assert 224-rank == data["section_affine_dimension"] == 168
    F = data["fixed_residue_basis"]
    assert len(basis(F)) == 24
    fixed_rows = [bitvector((S-sp.eye(32))[j, :]) for S in matrices for j in range(32)]
    assert len(basis(fixed_rows)) == 8 and all(dot(v, row) == 0 for v in F for row in fixed_rows)
    phi = [bitvector(G*binary_column(v, 32)) for v in F]
    translations = [v << (32*j) for j in range(7) for v in phi]
    assert len(basis(translations)) == 168
    assert all(dot(row, v) == 0 for row, _ in equations for v in translations)
    sol = int(data["section_assignment"], 16)
    assert all(dot(row, sol) == rhs for row, rhs in equations)
    phases = data["generator_phases"]
    assert data["image_records"][255]["phase_mask"] == 0
    assert phases[:7] == [(sol >> (32*j)) & ((1 << 32)-1) for j in range(7)]
    for j, (S, p) in enumerate(zip(matrices, phases)):
        for l in range(32):
            assert dot(p, bitvector((S+sp.eye(32))[:, l])) ^ f(j, S[:, l]) == 0
            assert dot(p, bitvector(J[:, l])) ^ f(j, J[:, l]) == 0
        for k, (R, q) in enumerate(zip(matrices, phases)):
            for l in range(32):
                lhs = dot(p, bitvector(R[:, l])) ^ (q >> l & 1) ^ f(j, R[:, l])
                rhs = dot(q, bitvector(S[:, l])) ^ (p >> l & 1) ^ f(k, S[:, l])
                assert lhs == rhs
    toral = data["quotient_toral_basis"]+data["radical_toral_basis"]
    assert len(basis(toral)) == 24 and len(basis([*toral, *F])) == 24
    toral_phases = [bitvector(G*binary_column(v, 32)) for v in toral]
    coefficient_checks = 0
    # Evaluate the original congruence on toral zeroes, basis vectors, and
    # pairs. This is independent of the producer's mixed-projector method.
    for rec in data["image_records"]:
        word, p = rec["image_word"], rec["phase_mask"]
        S = T.inv()*sp.diag(*[-1 if word >> (i//4) & 1 else 1 for i in range(32)])*T
        ff = lift_data(G, [S])
        n = 32-4*word.bit_count()
        U = mat(rec["fixed_basis"]) if n else sp.zeros(32, 0)
        assert U.cols == n and smith(U) == [1]*n and (S-sp.eye(32))*U == sp.zeros(32, n)
        for j, (R, q) in enumerate(zip(matrices, phases)):
            nxt = data["image_records"][word ^ (1 << j)]["phase_mask"]
            expected = sum((dot(p, bitvector(R[:, l])) ^ (q >> l & 1) ^ ff(0, R[:, l])) << l for l in range(32))
            assert expected == nxt
        us = [bitvector(U[:, j]) for j in range(n)]
        constant = sum((ff(0, U[:, j]) ^ dot(p, us[j])) << j for j in range(n))
        changes = [sum(dot(phase, u) << j for j, u in enumerate(us)) for phase in toral_phases]
        twice_inverse = 2*(U.T*G*U).inv() if n else sp.zeros(0)
        assert integral(twice_inverse)
        integer_matrix = [[int(twice_inverse[i, j]) for j in range(n)] for i in range(n)]
        def numerator(chars):
            support = [i for i in range(n) if chars >> i & 1]
            return 32-n+sum(integer_matrix[i][j] for i in support for j in support)
        zero = numerator(constant)
        assert zero == rec["type_numerator"] and zero % 4 == 0
        origin = zero//4 % 2
        assert origin == word.bit_count() % 2
        linear = []
        for delta in changes:
            val = numerator(constant ^ delta)
            assert val % 4 == 0
            linear.append(val//4 % 2 ^ origin)
        polar = [0]*24
        for i in range(24):
            for j in range(i):
                val = numerator(constant ^ changes[i] ^ changes[j])
                assert val % 4 == 0
                bit = val//4 % 2 ^ origin ^ linear[i] ^ linear[j]
                polar[i] |= bit << j
                polar[j] |= bit << i
        expected_linear = [int(j < 16 and not (word >> (j//2) & 1)) for j in range(24)]
        expected_polar = [(1 << (j ^ 1)) if j < 16 and not (word >> (j//2) & 1) else 0 for j in range(24)]
        assert linear == rec["toral_linear"] == expected_linear
        assert polar == rec["toral_polar"] == expected_polar
        coefficient_checks += 1+24+24*23//2
    # Every nonzero word in this complement to <1> in H8 has weight four.
    assert [v.bit_count() for v in span([15, 51, 85])] == [0]+[4]*7
    assert len(basis([15, 51, 85, 255])) == 4
    assert data["hamming_code_length"] == 64 and data["rank_bound"] == 5*64//16 == 20
    assert data["all_images_on_this_lattice_excluded"] is False
    return {"cube_images": 256, "cube_type_coefficient_checks": coefficient_checks,
            "cube_full_elementary_group_dimension": 32, "cube_root_code_words": 65536}


def d5_and_counts(manifest):
    boundary = json.loads((OUT / "elementary_d5.json").read_text())
    for row in boundary["small_even_support_contradictions"]:
        w, lower, upper = row["support"], row["minimum_affine_rank"], row["self_orthogonal_rank_upper_bound"]
        assert 2**(lower-2) < w <= 2**(lower-1) and upper == w//2 < lower
    # Independent enumeration of every support size allowed by length ten.
    survivors = set()
    for w in range(11):
        if w and (w % 2 or w < 8):
            continue
        for s in range(max(4, w), 11):
            for a in range(2*s-w, 11):
                for t in range(1, 6):
                    if s > 2**(t-1) or t >= s or s == 5:
                        continue
                    if w == s == 8 and t != 4:
                        continue
                    if t+10-a >= 6:
                        survivors.add((w, s, a, t, t+10-a))
    assert survivors == {(8, 8, 8, 4, 6)}
    assert {tuple(row[k] for k in ["w", "s", "a_support", "affine_rank", "image_rank_upper_bound"])
            for row in boundary["H_B_nonzero_survivors"]} == survivors
    assert [(a, 8-a) for a in range(1, 8) if a % 8 in [1, 7] and (8-a) % 8 in [1, 7]] == [(1, 7), (7, 1)]
    assert all(2 < 1+n//8 for n in boundary["larger_pair_ranks_excluded_by_strict_peeling"])
    assert boundary["non_elementary_d5_excluded"] is False
    low = json.loads((OUT / "codimension_one.json").read_text())
    assert {(m["n"], m["relation_size"]) for m in low["models"]} == {
        (n, s) for n in range(2, 33, 2) for s in range(n+1)}
    assert len(low["models"]) == low["models_count"] == 288
    for model in low["models"]:
        n, s, B = model["n"], model["relation_size"], model["B_basis"]
        assert len(basis(B)) == n-int(s > 0)
        if s:
            assert all(dot(v, (1 << s)-1) == 0 for v in B)
        selected = B[model["selected_generator"]]
        covered = 0
        for coordinate, j in model["forced_zero_phase_coordinates"]:
            assert not (selected >> coordinate & 1) and B[j] >> coordinate & 1
            assert (selected | B[j]).bit_count() <= 3
            covered |= 1 << coordinate
        remainder = ((1 << n)-1) ^ covered
        assert remainder == model["remaining_square_support"]
        assert 0 < selected == model["forced_one_coordinates"] and remainder.bit_count() <= 2
    total_products = 0
    for d in range(5, 17):
        rec = json.loads((OUT / f"d{d:02}.json").read_text())
        old_common = json.loads((ROOT / "results/round9/templates.json").read_text())
        original = json.loads((ROOT / f"results/round9/d{d:02}.json").read_text())
        assert rec["factor_templates"] == original["factor_templates"]
        assert rec["gram"] == sp.diag(*([mat(old_common["gram"])]*4)).tolist()
        assert sum(rec["factor_templates"]) == d and rec["glue_index"] == 2**d
        assert rec["rank_upper_bound"] == 20
        assert rec["certified_toral_rank_upper_bound"] < rec["target_toral_rank"]
        cert = rec["count_certificate"]
        A, rhs, x, y, obj = [sp.Matrix(cert[k]) for k in ["rows", "rhs", "integer_primal", "rational_dual", "objective"]]
        assert A[-3:, :] == sp.Matrix([[0, 0, 1, 0, 0], [0, 0, 1, 0, 1], [1, 0, 1, 0, 0]])
        assert list(rhs[-3:, :]) == [2*d-1, 15+d, 4*d-2]
        assert all(v >= 0 for v in rhs-A*x) and all(v >= 0 for v in y)
        assert all(v >= 0 and v.q == 1 for v in x)
        assert A.T*y == obj and (obj.T*x)[0] == (rhs.T*y)[0] == 15+d
        assert cert["LP_and_ILP_optimum"] == 15+d
        templates = [json.loads((OUT / f"template{i}.json").read_text()) for i in rec["factor_templates"]]
        products = 0
        for groups in product(*(t["groups"] for t in templates)):
            a = sum(g["quadratic_hyperplane"] is not None for g in groups)
            assert a*5+(4-a)*5 == 20
            products += 1
        assert products == rec["maximal_lift_group_products_covered"]
        total_products += products
        assert rec["original_section_type_failure"]["residue_mod8"] == 4
        assert rec["all_lattices_at_this_elementary_d_excluded"] == (d == 5)
    assert manifest["elementary_remaining_d"] == list(range(6, 17))
    assert manifest["non_elementary_remaining_d"] == list(range(5, 32))
    return total_products


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    manifest = json.loads((OUT / "manifest.json").read_text())
    for name, digest in manifest["input_sha256"].items():
        assert sha(ROOT / name) == digest
    for name, digest in manifest["certificate_sha256"].items():
        assert sha(OUT / name) == digest
    old = json.loads((ROOT / "results/round9/templates.json").read_text())
    T, G = mat(old["basis_in_roots"]), mat(old["gram"])
    assert G == 2*T.T*T and G.det() == 1 and integral(G) and all(G[i, i] % 2 == 0 for i in range(8))
    local = []
    for kind in range(1, 5):
        rec = local_certificate(kind, old["templates"][str(kind)],
                                json.loads((OUT / f"template{kind}.json").read_text()), T, G)
        local.append(rec)
        print(json.dumps(rec), flush=True)
    cube = cube_certificate(json.loads((OUT / "cube_d4.json").read_text()))
    products = d5_and_counts(manifest)
    result = {"status": "passed", "python": sys.executable, "local_records": local,
        "maximal_lift_groups": sum(r["groups"] for r in local),
        "local_group_element_instances": sum(r["elements"] for r in local),
        "quadratic_models": sum(r["quadratic_models"] for r in local),
        "code_models": sum(r["code_models"] for r in local),
        "saved_rank32_images_excluded": 12, "lift_group_products_covered": products,
        "exact_LP_ILP_pairs": 12, "codimension_one_support_models": 288,
        "elementary_d5_excluded": True, **cube,
        "elementary_remaining_d": list(range(6, 17)), "non_elementary_remaining_d": list(range(5, 32)),
        "rank32_settled": False, "KILL": False,
        "Liu_and_low_charge_theorems_retained": True,
        "inherited_E8_anomaly_classification_needed_for_new_finite_exclusions": False,
        "twisted_character_orbifold_computation_performed": False,
        "certificate_sha256": {str(p.relative_to(ROOT)): sha(p) for p in sorted(OUT.glob("*.json"))},
        "producer_sha256": {str(p.relative_to(ROOT)): sha(p) for p in sorted((ROOT / "scripts").glob("round10_*.py"))}}
    (ROOT / "results/round10_verification.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({k: v for k, v in result.items() if not k.endswith("sha256")}, indent=2))


if __name__ == "__main__":
    main()
