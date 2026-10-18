"""Independent checks of the rank-32 tensor, neighbour and sample certificates."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import sys

import numpy as np
import sympy as sp
from sympy.matrices.normalforms import smith_normal_form
from lattice_exact import (assert_even_unimodular, bits, cocycle, compose,
                           f_coeff, f_eval, integral, mask)
from verify_round6_bw import reduce_rows, nullspace, matrix_rows, all_words
from verify_results import action

ROOT = Path(__file__).resolve().parents[1]


def elementary(G, matrices):
    """Exact generator relations plus independent mod-three faithfulness."""
    n = G.rows
    I = np.eye(n, dtype=np.int64)
    values = []
    group = [I.astype(np.uint8)]
    for S in matrices:
        assert integral(S) and S.T*G*S == G
        a = np.array(S.tolist(), dtype=np.int64)
        assert n*int(np.max(np.abs(a)))**2 < 2**62
        assert np.array_equal(a @ a, I)
        for b in values:
            assert n*int(np.max(np.abs(a)))*int(np.max(np.abs(b))) < 2**62
            assert np.array_equal(a @ b, b @ a)
        values.append(a)
        # Entries are reduced to 0,1,2; the product bound is 4n<=128.
        reduced = (a % 3).astype(np.uint8)
        group += [(reduced @ t) % 3 for t in group]
    assert len({t.tobytes() for t in group}) == 1 << len(matrices)


def singular_index(G):
    n = G.rows
    rows = matrix_rows(G)
    def q(v):
        return (sum((int(G[i, i])//2) for i in range(n) if v >> i & 1)
                + sum(int(G[i, j]) for i in range(n) for j in range(i)
                      if v >> i & 1 and v >> j & 1)) % 2
    def pair(v, w):
        return sum((rows[i] & w).bit_count() for i in range(n) if v >> i & 1) % 2
    rank = len(reduce_rows(rows))
    assert rank % 2 == 0
    if any(q(v) for v in nullspace(rows, n)):
        return n-rank//2-1
    vectors = [1 << i for i in range(n)]
    arf = 0
    while True:
        hit = next(((x, y) for x in vectors for y in vectors if pair(x, y)), None)
        if hit is None:
            break
        x, y = hit
        arf ^= q(x) & q(y)
        vectors = [z ^ (x if pair(z, y) else 0) ^ (y if pair(z, x) else 0)
                   for z in vectors if z not in (x, y)]
        vectors = list(reduce_rows(vectors))
    return n-rank//2-arf


def check_screen(G, generators, record):
    F = nullspace([r for S in generators for r in matrix_rows(S-sp.eye(32))], 32)
    assert reduce_rows(F) == reduce_rows(record["fixed_basis"])
    assert len(F) == record["fixed_dimension"]
    V = sp.Matrix(32, len(F), lambda i, j: F[j] >> i & 1)
    w = singular_index(V.T*G*V)
    assert w == record["singular_index"]
    b = len(generators)
    upper = min(16-int(b>4), w)
    tests = generators + [generators[i]*generators[j] for i in range(b) for j in range(i)]
    for S, claimed in zip(tests, record["polar_ranks"]):
        W = (V+S*V)/2
        assert integral(W)
        P = W.T*G*W
        assert all(P[j, j] % 2 == 0 for j in range(P.rows))
        rank = len(reduce_rows(matrix_rows(P)))
        assert rank == claimed and rank % 2 == 0
        upper = min(upper, len(F)-rank//2)
    assert record["upper_rank"] == b+upper <= 20


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    path = ROOT/"results/round6_lattices.json"
    data = json.loads(path.read_text())
    tensor = data["nontriply_even_equality_action"]
    G = sp.Matrix(tensor["gram"])
    assert_even_unimodular(G)
    generators = [sp.Matrix(S) for S in tensor["image_generators"]]
    elementary(G, generators)
    lifted = [(sp.Matrix(r["matrix"]), r["phase_mask"]) for r in tensor["lift_generators"]]
    C = cocycle(G)
    assert len(lifted) == 20
    for i, g in enumerate(lifted):
        assert compose(C, g, g) == (sp.eye(32), 0)
        for h in lifted[:i]:
            assert compose(C, g, h) == compose(C, h, g)
    toral = tensor["toral_basis_masks"]
    assert len(reduce_rows(toral)) == 12
    source_path = ROOT/"results/e8_exhaustive.json"
    local = json.loads(source_path.read_text())["reflection"]["sharp_nonmaximal_toral_witness"]
    J = sp.Matrix(local["gram"])
    K = sp.Matrix.hstack(*(bits(v, 8) for v in local["toral_basis_masks"]))
    assert action(J, K, local["images"], 5) == 32
    local_gens = [(sp.Matrix(local["images"][i]["matrix"]), local["images"][i]["phase_mask"]) for i in [1, 2]]
    local_gens += [(sp.eye(8), mask(J*bits(v, 8))) for v in local["toral_basis_masks"]]
    assert G == sp.diag(J, J, J, J)
    for i, (S, p) in enumerate(lifted):
        block, j = divmod(i, 5)
        expected = sp.eye(32)
        expected[8*block:8*block+8, 8*block:8*block+8] = local_gens[j][0]
        assert S == expected and p == local_gens[j][1] << (8*block)
    glue = tensor["character_glue"]
    T = sp.Matrix(glue["basis"])
    smith = smith_normal_form(T, domain=sp.ZZ)
    assert [abs(int(smith[i, i])) for i in range(32) if abs(smith[i, i]) > 1] == [2]*4
    offset = 0
    for comp in glue["components"]:
        U = T[:, offset:offset+comp["rank"]]
        offset += comp["rank"]
        smith_u = smith_normal_form(U, domain=sp.ZZ)
        assert all(abs(smith_u[i, i]) == 1 for i in range(U.cols))
        for j, S in enumerate(generators):
            assert S*U == (-1)**(comp["character"] >> j & 1)*U
        assert (U.T*G*U).det() == comp["determinant"] == 2
    assert offset == 32 and sorted(c["rank"] for c in glue["components"]) == [1]*4+[7]*4
    shift = tensor["weight_one_shift"]
    U = sp.Matrix(shift["fixed_basis"])
    S, p = lifted[0]
    assert (S-sp.eye(32))*U == sp.zeros(32, 31) and U.cols == 31
    smith_u = smith_normal_form(U, domain=sp.ZZ)
    assert all(abs(smith_u[i, i]) == 1 for i in range(31))
    fc = f_coeff(C, S)
    v = sp.Matrix([f_eval(fc, U[:, j]) ^ ((p & mask(U[:, j])).bit_count() % 2) for j in range(31)])
    assert list(v) == shift["shift_bits"]
    term = 2*(v.T*(U.T*G*U).inv()*v)[0]
    assert term == sp.Rational(shift["shift_term"]) and (1+term) % 8 == 0
    assert tensor["tensor_elements_certified_by_factorization"] == 2**20
    assert tensor["r"] == 20 and not tensor["is_KILL"]

    neighbour_bounds = Counter()
    for record in data["neighbour_records"]:
        G = sp.Matrix(record["seed_gram"])
        T = sp.Matrix(record["neighbour_basis"])
        D = sp.Matrix(record["common_index_two_basis"])
        H = sp.Matrix(record["gram"])
        lift = sp.Matrix(record["adjusted_lift"])
        assert H == T.T*G*T
        assert_even_unimodular(G)
        assert_even_unimodular(H)
        assert abs(T.det()) == 1 and not integral(T)
        assert abs(D.det()) == 2 and integral(T.inv()*D)
        assert abs((T.inv()*D).det()) == 2
        assert mask(lift) == record["toral_mask"] and (lift.T*G*lift)[0] % 8 == 0
        assert integral(T.inv()*lift/2)
        gens = [sp.Matrix(S) for S in record["image_generators"]]
        elementary(H, gens)
        assert all(integral(T*S*T.inv()) for S in gens) and -sp.eye(32) in gens
        roots = [sp.Matrix(U) for U in record["root_columns"]]
        for i, root in enumerate(roots):
            assert (root.T*H*root)[0] == 2 and sp.eye(32)-root*root.T*H in gens
            assert all((root.T*H*other)[0] == 0 for other in roots[:i])
        assert len(reduce_rows(mask(U) for U in roots)) == len(roots) == record["root_residue_rank"]
        assert record["upper_rank"] == len(gens)+16-len(roots) <= 20
        neighbour_bounds[record["upper_rank"]] += 1

    counts = Counter()
    source_hashes = {}
    images = 0
    for record in data["catalogue_records"]:
        source = ROOT/"sources/rank32"/(record["name"]+".html")
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        assert digest == record["source_sha256"]
        source_hashes[str(source.relative_to(ROOT))] = digest
        G = sp.Matrix(record["gram"])
        assert_even_unimodular(G)
        for trial in record["sampled_images"]:
            gens = [sp.Matrix(S) for S in trial["image_generators"]]
            elementary(G, gens)
            check_screen(G, gens, trial)
            counts[trial["upper_rank"]] += 1
            images += 1
    assert images == data["catalogue_sampled_images"] == 125
    assert len(data["neighbour_records"]) == data["neighbour_trials"] == 16
    assert len(data["catalogue_records"]) == 15 and data["catalogue_samples_not_excluded"] == []
    result = {"status": "passed", "python": sys.executable,
        "scope": "specified tensor witness, 16 neighbours and 125 sampled images on 15 catalogue lattices",
        "tensor_rank": 20, "tensor_group_elements_certified_by_factorization": 2**20,
        "weight_one_shift_term": str(term), "tensor_glue_invariants": [2, 2, 2, 2],
        "neighbour_trials": 16, "neighbour_upper_rank_counts": dict(sorted(neighbour_bounds.items())),
        "catalogue_lattices": 15, "catalogue_images_verified": images,
        "catalogue_upper_rank_counts": dict(sorted(counts.items())),
        "catalogue_minima_independently_enumerated": False,
        "all_rank32_lattices_exhausted": False, "universal_L": "OPEN; no KILL",
        "source_sha256": source_hashes,
        "result_sha256": {path.name: hashlib.sha256(path.read_bytes()).hexdigest(),
                          source_path.name: hashlib.sha256(source_path.read_bytes()).hexdigest()}}
    (ROOT/"results/round6_lattice_verification.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({k: v for k, v in result.items() if not k.endswith("sha256")}, indent=2))


if __name__ == "__main__":
    main()
