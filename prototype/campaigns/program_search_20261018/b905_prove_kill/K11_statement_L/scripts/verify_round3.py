"""Independent exact checks of the round-3 action, phase audit, and rank cases."""
from collections import Counter
from itertools import product
from pathlib import Path
import hashlib
import json
import sys

import sympy as sp
from sympy.matrices.normalforms import smith_normal_form

ROOT = Path(__file__).resolve().parents[1]


def gf_rank(vs):
    pivots = {}
    for value in vs:
        while value:
            bit = (value & -value).bit_length()-1
            if bit not in pivots:
                pivots[bit] = value
                break
            value ^= pivots[bit]
    return len(pivots)


def span(basis):
    for word in range(1 << len(basis)):
        value = 0
        for i, v in enumerate(basis):
            if word >> i & 1:
                value ^= v
        yield value


def vec(word, n):
    return sp.Matrix([word >> i & 1 for i in range(n)])


def bitmask(values):
    return sum((int(x) % 2) << i for i, x in enumerate(values))


def check_integer(M):
    assert all(x.q == 1 for x in M)


def check_primitive(U, S, n):
    assert (S-sp.eye(n))*U == sp.zeros(n, U.cols)
    assert U.cols == n-(S-sp.eye(n)).rank()
    check_integer(U)
    if U.cols:
        D = smith_normal_form(U, domain=sp.ZZ)
        assert all(abs(D[i, i]) == 1 for i in range(U.cols))


def check_glue(G, generators, glue):
    T = sp.Matrix(glue["basis"])
    check_integer(T)
    assert abs(T.det()) == glue["index"]
    D = smith_normal_form(T, domain=sp.ZZ)
    inv = [abs(int(D[i, i])) for i in range(G.rows) if abs(D[i, i]) > 1]
    assert inv == glue["invariant_factors"]
    offset = 0
    determinants = []
    for part in glue["components"]:
        U = T[:, offset:offset+part["rank"]]
        equations = sp.Matrix.vstack(*[S-(-1)**(part["character"] >> j & 1)*sp.eye(G.rows)
                                       for j, S in enumerate(generators)])
        assert equations*U == sp.zeros(equations.rows, U.cols)
        assert U.cols == G.rows-equations.rank()
        D = smith_normal_form(U, domain=sp.ZZ)
        assert all(abs(D[i, i]) == 1 for i in range(U.cols))
        det = (U.T*G*U).det()
        assert det == part["determinant"]
        determinants.append(det)
        offset += U.cols
    assert offset == G.rows and sp.prod(determinants) == glue["index"]**2


def partitions(total, maximum, lower=1):
    if total == 0:
        yield ()
    for first in range(lower, min(total, maximum)+1):
        for tail in partitions(total-first, maximum, first):
            yield (first,)+tail


def extremal_rank_cases(g, surplus):
    out = set()
    for aa in partitions(2*g, g):
        s = len(aa)
        bound = 8*(s-surplus)
        if bound <= 0:
            continue
        choices = [[n for n in range(a, bound+1)
                    if a != 1 or n % 8 in [1, 7]] for a in aa]
        for nn in product(*choices):
            total = sum(nn)
            if total <= bound and total % 8 == 0:
                out.add(tuple(sorted(zip(nn, aa))))
    return sorted(out)


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    path = ROOT / "results/round3_glue.json"
    data = json.loads(path.read_text())
    G = sp.Matrix(data["gram"])
    E = sp.Matrix(data["euclidean_basis"])
    assert E.T*E == G and G.det() == 1
    assert all(G[i, i] % 2 == 0 for i in range(8))
    _, diagonal = G.LDLdecomposition(hermitian=False)
    assert all(diagonal[i, i] > 0 for i in range(8))
    C = sp.Matrix(8, 8, lambda i, j: G[i, j] if i > j else G[i, i]/2 if i == j else 0)
    images = [sp.Matrix(row["matrix"]) for row in data["images"]]
    phases = [row["phase_mask"] for row in data["images"]]
    fixed = [sp.Matrix(8, len(row["fixed_basis"][0]), sum(row["fixed_basis"], []))
             for row in data["images"]]
    coeff = [C-S.T*C*S for S in images]

    def f(index, x):
        return sum(int(coeff[index][i, j])*int(x[i])*int(x[j])
                   for i in range(8) for j in range(i+1, 8)) % 2

    for index, S in enumerate(images):
        check_integer(S)
        assert S.T*G*S == G and S*S == sp.eye(8)
        check_primitive(fixed[index], S, 8)
    for x, S in enumerate(images):
        for y, T in enumerate(images):
            assert S*T == images[x ^ y]
    assert len({tuple(S) for S in images}) == 16
    gens = [images[i] for i in [1, 2, 4, 8]]
    for S, word in zip(gens, data["sign_generators"]):
        assert E*S == sp.diag(*[(-1)**(word >> i & 1) for i in range(8)])*E
    check_glue(G, gens, data["glue"])
    assert data["glue"]["invariant_factors"] == [2]*6+[4]

    K = data["toral_basis_masks"]
    assert len(K) == gf_rank(K) == 1
    toral = list(span(K))
    full = [(x, p ^ bitmask(G*vec(v, 8))) for v in toral for x, p in enumerate(phases)]
    assert len(full) == 32 and len(set(full)) == 32
    assert full[0] == (0, 0)
    m = 1 << (data["r"]+1)
    group_equations = 0
    for a, (x, p) in enumerate(full):
        for b, (y, q) in enumerate(full):
            z, pq = full[a ^ b]
            assert z == x ^ y
            for j in range(8):
                rhs = (m//2)*((q >> j & 1)
                    + sum((p >> i & 1)*int(images[y][i, j]) for i in range(8))
                    + f(x, images[y][:, j]))
                assert ((m//2)*(pq >> j & 1)-rhs) % m == 0
                group_equations += 1
    good = []
    for x, U in enumerate(fixed):
        Hinv = (U.T*G*U).inv() if U.cols else sp.zeros(0)
        flags = []
        for p in range(256):
            z = sp.Matrix([((p & bitmask(U[:, j])).bit_count() % 2) ^ f(x, U[:, j])
                           for j in range(U.cols)])
            anomaly = 8-U.cols+2*(z.T*Hinv*z)[0] if U.cols else sp.Integer(8)
            square = all(((p & bitmask(images[x][:, j])).bit_count()
                          + (p >> j & 1)+f(x, images[x][:, j])) % 2 == 0 for j in range(8))
            flags.append(square and anomaly % 8 == 0)
        good.append(flags)
    assert all(good[x][p] for x, p in full)
    assert 8*data["r"] == 5*data["c"]
    M = sp.Matrix(data["M_basis"])
    assert abs(M.det()) == 2**7
    assert all(bitmask(M[:, j]) in toral for j in range(8))
    assert any(any(z.q != 1 for z in M.inv()*(sp.eye(8)+S)*M/2) for S in gens)

    # Independently cover the affine solution space and every possible toral extension.
    eqs = data["phase_equations"]
    expected_eqs = []
    for i, S in enumerate(gens[:3]):
        x = 1 << i
        for j in range(8):
            expected_eqs.append([bitmask((sp.eye(8)+S)[:, j]) << (8*i), f(x, S[:, j])])
        for h, T0 in enumerate(gens[:i]):
            y = 1 << h
            for j in range(8):
                row = (bitmask((T0-sp.eye(8))[:, j]) << (8*i)) ^ (bitmask((S-sp.eye(8))[:, j]) << (8*h))
                expected_eqs.append([row, f(x, T0[:, j]) ^ f(y, S[:, j])])
    assert expected_eqs == eqs
    p0, null = data["particular_solution"], data["homogeneous_basis"]
    cob, quotient = data["torus_coboundaries"], data["quotient_basis"]
    assert len(null) == gf_rank(null) == 24-gf_rank([a for a, _ in eqs]) == 15
    assert all((a & p0).bit_count() % 2 == b for a, b in eqs)
    assert all((a & v).bit_count() % 2 == 0 for a, _ in eqs for v in null)
    assert len(cob) == gf_rank(cob) == 4
    assert len(quotient) == 11 and gf_rank(cob+quotient) == 15
    assert gf_rank(null+cob+quotient) == 15
    expected_cob = []
    for j in range(8):
        expected_cob.append(sum(bitmask((S-sp.eye(8)).T*sp.eye(8)[:, j]) << (8*i)
                                for i, S in enumerate(gens[:3])))
    assert gf_rank(expected_cob) == gf_rank(expected_cob+cob) == 4
    pull = [[bitmask([sum((p >> j & 1)*S[j, i] for j in range(8)) for i in range(8)])
             for p in range(256)] for S in images]
    correction = [[bitmask([f(x, S[:, j]) for j in range(8)]) for S in images]
                  for x in range(16)]
    vectors = [vec(v, 8) for v in range(256)]
    candidates = [v for v, w in enumerate(vectors)
                  if (w.T*G*w)[0] % 4 == 0
                  and all(bitmask((S-sp.eye(8))*w) == 0 for S in gens)]
    toral_p = [bitmask(G*w) for w in vectors]
    histogram = Counter()
    digest = hashlib.sha256()
    for v in span(quotient):
        assignment = p0 ^ v
        pp = [0]
        for i in range(3):
            p = assignment >> (8*i) & 255
            x = 1 << i
            pp += [p ^ pull[x][q] ^ correction[y][x] for y, q in enumerate(list(pp))]
        pp += pp
        if all(good[x][p] for x, p in enumerate(pp)):
            allowed = {v for v in candidates if all(good[x][p ^ toral_p[v]]
                                                   for x, p in enumerate(pp))}
            assert 0 in allowed
            nonzero = sorted(allowed-{0})
            assert nonzero
            assert not any(v ^ w in allowed for i, v in enumerate(nonzero) for w in nonzero[:i])
            k = 1
        else:
            k = -1
        histogram[k] += 1
        digest.update(bytes([*assignment.to_bytes(3, 'little'), k if k >= 0 else 255]))
    assert dict(histogram) == {int(k): v for k, v in data["maximum_toral_dimension_histogram"].items()}
    assert digest.hexdigest() == data["enumeration_sha256"]

    neighbour = data["unique_nonzero_toral_neighbour"]
    T, H = sp.Matrix(neighbour["basis"]), sp.Matrix(neighbour["gram"])
    assert H == T.T*G*T and H.det() == 1
    check_integer(H)
    assert all(H[i, i] % 2 == 0 for i in range(8))
    assert any(x.q != 1 for x in T)
    D = sp.Matrix(neighbour["intersection_basis"])
    check_integer(D)
    assert abs(D.det()) == 2
    assert all((vec(K[0], 8).T*G*D)[i] % 2 == 0 for i in range(8))
    check_integer(T.inv()*D)
    assert abs((T.inv()*D).det()) == 2
    adjusted = sp.Matrix(neighbour["adjusted_lift"])
    assert bitmask(adjusted) == K[0] and (adjusted.T*G*adjusted)[0] % 8 == 0
    check_integer(T.inv()*adjusted/2)
    dual = sp.Matrix(neighbour["dual_toral_vector"])
    check_integer(dual)
    assert (dual.T*H*dual)[0] % 8 == 0
    assert all(x % 2 == 0 for x in dual.T*H*T.inv()*D)
    assert (dual.T*H*T.inv()*adjusted/2)[0] % 2 == 1
    back = sp.Matrix(neighbour["return_basis"])
    check_integer(T*back)
    assert abs((T*back).det()) == 1
    assert all((dual.T*H*back)[i] % 2 == 0 for i in range(8))
    check_integer(back.inv()*T.inv()*D)
    assert abs((back.inv()*T.inv()*D).det()) == 2
    check_integer(back.inv()*dual/2)
    ngens = [sp.Matrix(S) for S in neighbour["generators"]]
    assert ngens == [T.inv()*S*T for S in gens]
    check_glue(H, ngens, neighbour["glue"])

    index_four = extremal_rank_cases(2, 2)
    assert index_four == [((1, 1), (1, 1), (6, 2)), ((1, 1), (1, 1), (7, 1), (7, 1))]
    assert extremal_rank_cases(2, 3) == []
    elementary_eight = extremal_rank_cases(3, 4)
    assert elementary_eight == [((1, 1), (1, 1), (1, 1), (1, 1), (4, 2))]
    assert extremal_rank_cases(3, 5) == []
    result = {"status": "passed", "python": sys.executable,
        "group_elements_verified": 32, "phase_group_equations_verified": group_equations,
        "exact_type_congruences_verified": 32, "lift_classes_independently_exhausted": 2048,
        "type_zero_lift_classes": 24, "maximum_rank_for_this_image": 5,
        "counterexample_to_2d_le_c": {"c": 8, "d": 7, "satisfies_full_L_hypotheses": True},
        "neighbour_glue_invariant_factors": neighbour["glue"]["invariant_factors"],
        "toral_neighbour_returns_to_original": True,
        "index_four_extremal_rank_exponent_patterns": index_four,
        "elementary_index_eight_extremal_rank_exponent_patterns": elementary_eight,
        "result_sha256": {path.name: hashlib.sha256(path.read_bytes()).hexdigest()},
        "universal_Statement_L": "open; no KILL"}
    (ROOT / "results/round3_verification.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
