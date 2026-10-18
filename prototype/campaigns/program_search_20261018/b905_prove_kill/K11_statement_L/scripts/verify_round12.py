"""Independent round-12 verifier; imports no producers or lattice helpers.

Local contradictions are integer sums, valid for arbitrary phases. The
rank-32 realization is checked again using the original fixed-character
formula on zero, single and paired toral coordinates in every image fiber.
"""
from itertools import product, combinations
from pathlib import Path
from math import lcm
import hashlib
import json
import sys

import sympy as sp
from sympy.matrices.normalforms import smith_normal_form

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round12"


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


def non_elementary():
    data = read("non_elementary_d5.json")
    T, I = mat(data["carrier_basis"]), sp.eye(8)
    J = T.inv()
    assert all(v.q == 1 for v in J) and abs(J.det()) == 64
    D = smith_normal_form(J.applyfunc(int), domain=sp.ZZ)
    assert sorted(abs(int(D[i, i])) for i in range(8)) == [1]*3+[2]*4+[4]
    expected_forms = {(a, (b0, b0, b1, b1)) for a in product((1, 3, 5, 7), repeat=4)
                      for b0, b1 in product((1, 3), repeat=2) if (sum(a)+2*(b0+b1)) % 8 == 0}
    assert len(expected_forms) == 256
    images_seen, systems, relation_terms = set(), 0, 0
    for image in data["images"]:
        s, t = image["outside_relation_support"], image["inside_relation_support"]
        images_seen.add((s, t))
        checks = [15, (2**t-1)+16*(2**s-1)]
        B = span(image["image_basis"])
        assert len(B) == 64
        assert B == {w for w in range(256) if all((w & h).bit_count() % 2 == 0 for h in checks)}
        signs = [mat(x) for x in image["image_generators"]]
        assert signs == [J*sp.diag(*[(-1)**(w >> i & 1) for i in range(8)])*T for w in image["image_basis"]]
        rows = []
        for j, S in enumerate(signs):
            for col in range(8):
                row = [0]*48
                for i in range(8): row[8*j+i] = int(S[i, col]+I[i, col])
                rows.append(row)
            for k in range(j):
                for col in range(8):
                    row = [0]*48
                    for i in range(8):
                        row[8*j+i] = int(signs[k][i, col]-I[i, col])
                        row[8*k+i] = int(I[i, col]-S[i, col])
                    rows.append(row)
        assert rows == image["equation_matrix"]
        A = sp.Matrix(rows)
        assert A.rank() == image["coefficient_rank"] == 40
        for relation in image["integer_left_kernel_relations"]:
            assert len({j for j, x in relation}) == len(relation)
            assert all(sum(x*rows[j][i] for j, x in relation) == 0 for i in range(48))
        seen = set()
        for record in image["forms"]:
            a, b = tuple(record["cyclic_four_units"]), tuple(record["cyclic_two_units"])
            assert (a, b) in expected_forms and (a, b) not in seen
            seen.add((a, b))
            G = T.T*sp.diag(*[4*x for x in a], *[2*x for x in b])*T
            assert all(v.q == 1 for v in G) and all(G[i, i] % 2 == 0 for i in range(8))
            assert all(S.T*G*S == G and S*S == I for S in signs)
            C = cocycle(G)
            fs = [f_function(C, S) for S in signs]
            rhs = []
            for j, S in enumerate(signs):
                rhs.extend(fs[j](S[:, col]) for col in range(8))
                for k in range(j):
                    rhs.extend((fs[k](S[:, col])-fs[j](signs[k][:, col])) % 2 for col in range(8))
            assert rhs == record["rhs_bits"]
            relation = image["integer_left_kernel_relations"][record["relation"]]
            total = sum(x*rhs[j] for j, x in relation)
            assert total == record["rhs_integer_sum"] and total % 2 == 1
            assert record["section_status"] == "INFEASIBLE"
            systems += 1
            relation_terms += len(relation)
        assert seen == expected_forms
        # Unit changes add 2vv^t, with an invariant symmetric cocycle vv^t.
        # The remaining symmetric zero-diagonal difference is a coboundary.
        for i in range(8):
            v = (4 if i < 4 else 2)*T[i, :]
            assert all(x.q == 1 for x in v)
            assert all(v*S in (v, -v) for S in signs)
            change = 2*v.T*v
            diff = cocycle(change)-v.T*v
            assert all(diff[j, j] % 2 == 0 for j in range(8))
            assert all((diff[j, k]-diff[k, j]) % 2 == 0 for j in range(8) for k in range(8))
    assert images_seen == set(product((3, 4), range(3)))
    assert systems == data["inconsistent_full_phase_systems"] == 1536
    return {"universal_non_elementary_d5_systems": systems, "integer_relation_terms": relation_terms,
            "non_elementary_d5_excluded": True}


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
    sizes = [4]*4+[8]*2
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
                  1 if i < 4 or (h >> (2*i) & 3) == 3 else 2 for i in range(6)) for h in H]
    assert sorted(minima) == sorted(data["glue_coset_minimum_norms"])
    assert min(v for v in minima if v) == 4
    assert sum(2*n*(n-1) for n in sizes) == data["root_count"] == 320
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
            expected = (word & 15).bit_count() % 2
            for j in selected:
                if j < 8 and not word >> quotient_blocks[j] & 1: expected ^= 1
            if len(selected) == 2:
                j, k = selected
                if j < 20 and k == (j ^ 1) and not word >> quotient_blocks[j] & 1: expected ^= 1
            assert numerator % (8*den) == 4*den*expected
            if not selected: assert numerator == den*rec["type_numerator"]
            evaluations += 1
        assert rec["toral_linear"] == [int(j < 8 and not word >> quotient_blocks[j] & 1) if j < 20 else 0 for j in range(26)]
        assert rec["toral_polar"] == [1 << (j ^ 1) if j < 20 and not word >> quotient_blocks[j] & 1 else 0 for j in range(26)]
    assert seen == set(range(64)) and evaluations == 22528
    # Four independent H8 code models including their four zero radical bits.
    for e, x, y, z in product(range(2), repeat=4):
        codeword = (15 if e else 0) ^ (51 if x else 0) ^ (85 if y else 0) ^ (255 if z else 0)
        assert codeword.bit_count() % 4 == 0
        assert (codeword.bit_count()//4) % 2 == (e+(1+e)*(x+y+x*y)) % 2
    assert len(span([15, 51, 85, 255])) == 16
    assert 2+6+2+(5*32)//16 == data["rank_bound"] == 20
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
        assert data["rows"][-1] == [-30, -30, 32, 0, 1] and data["rhs"][-1] == 16+2*d
        for h in range(33):
            for b in range(h+1):
                for delta in range(17):
                    if h > 2*d or (h == b and delta < max(0, 2*h-2*d)): continue
                    assert 32*b-30*h+16-delta <= 16+2*d
    return {"exact_LP_ILP_pairs": 11, "uniform_independent_sign_cut_verified": True}


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    result = {"status": "passed", "python": sys.executable}
    result.update(non_elementary())
    print(json.dumps({"local_phase_checks": "passed", **result}), flush=True)
    result.update(elementary())
    result.update(counts())
    manifest = read("manifest.json")
    for key in ("certificate_sha256", "producer_sha256", "input_sha256"):
        for path, digest in manifest[key].items(): assert sha(ROOT / path) == digest, path
        result[key] = manifest[key]
    assert manifest["elementary_remaining_d"] == list(range(6, 17))
    assert manifest["non_elementary_remaining_d"] == list(range(6, 32))
    result.update(elementary_remaining_d=list(range(6, 17)), non_elementary_remaining_d=list(range(6, 32)),
        rank32_settled=False, KILL=False,
        proof_scope="finite certificates independently verified; the universal local reduction and absorption are proved in the report with stated dependencies",
        verifier_sha256=sha(Path(__file__)))
    manifest["status"] = "independently verified by scripts/verify_round12.py"
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    result["certificate_sha256"] = dict(result["certificate_sha256"])
    result["certificate_sha256"]["results/round12/manifest.json"] = sha(OUT / "manifest.json")
    (OUT / "verification.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({k: v for k, v in result.items() if not k.endswith("sha256")}, indent=2), flush=True)


if __name__ == "__main__":
    main()
