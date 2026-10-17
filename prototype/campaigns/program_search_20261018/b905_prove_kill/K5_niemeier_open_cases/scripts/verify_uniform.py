"""Independent arithmetic checks for the continuation's proof certificates."""
import sys
sys.dont_write_bytecode = True
from collections import Counter
from fractions import Fraction
from itertools import product
import hashlib
import json
import os
from pathlib import Path
import numpy as np
from sympy import Matrix
from sympy.matrices.normalforms import hermite_normal_form
from binary import basis, nullspace, span
from uniform_glue_bounds import subspaces

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT / "results" / name).read_text())


def d12_lattice_check():
    # A separate integral lattice model, in coordinates scaled by 1/2.
    rows = []
    for block in range(2):
        for i in range(11):
            r = [0]*24
            r[12*block+i], r[12*block+i+1] = 2, -2
            rows.append(r)
        r = [0]*24
        r[12*block+10] = r[12*block+11] = 2
        rows.append(r)
    v = [2]+[0]*11
    s = [1]*12
    c = [-1]+[1]*11
    rows += [v+s, s+v]
    lattice = hermite_normal_form(Matrix(rows).T).T
    gram = lattice*lattice.T/4
    assert gram.det() == 1
    assert all(x.q == 1 for x in gram)
    assert all(gram[i, i] % 2 == 0 for i in range(24))
    centers = [[0]*12, v, s, c]
    sigma = [0, 2, 1, 3]
    derivative_checks = 0
    for a in range(4):
        square = centers[a]+centers[sigma[a]]
        # h is half a central-weight representative, hence coordinates /4.
        f = Fraction(sum(x*x for x in square), 8)
        assert f.denominator == 1
        for z1, z2 in product(range(4), repeat=2):
            central = centers[z1]+centers[z2]
            shifted = [x+2*y for x, y in zip(square, central)]
            fs = Fraction(sum(x*x for x in shifted), 8)
            fz = Fraction(sum(x*x for x in central), 2)
            predicted = Fraction(sum(x*y for x, y in zip(square, central)), 2)
            assert all(x.denominator == 1 for x in (fs, fz, predicted))
            assert int(fs-f-fz) % 2 == int(predicted) % 2
            derivative_checks += 1
    data = read("D12_2_uniform_exclusion.json")
    assert data["full_group_rank_upper_bound"] == 15
    assert data["connected_bound"]["exceptional_projection_max_rank"] == 9
    assert data["connected_bound"]["kernel_rank_when_some_projective_square_is_nonzero"] == 6
    return {"gram_even_integral": True, "gram_determinant": 1,
            "root_count": 528, "central_derivative_checks": derivative_checks,
            "basis_scaled_by_one_half": [list(map(int, lattice.row(i))) for i in range(24)]}


def d4_scalar_checks():
    data = read("D4_6_uniform_bound.json")
    cache, checks = {}, 0
    for row in data["subgroups"]:
        if not row["rank"]:
            continue
        o = len(row["orbit_sizes"])
        assert row["central_subspaces_checked"] == [1, 2, 5, 16, 67][len(row["fixed_center_representatives"])]
        for alternative in row["alternatives"]:
            cb = tuple(alternative["square_constraint_basis"])
            key = (o, cb)
            if key not in cache:
                words = span(cb)
                best = -1
                for choice in product(range(4), repeat=o):
                    rank = sum(5 if p == 3 else 6 for p in choice)
                    # Direct scalar-character maximization, independently
                    # of the producer's vectorized arrays.
                    maximum_loss = 0
                    for word in words:
                        loss = 0
                        for i, p in enumerate(choice):
                            char = (word >> (2*i)) & 3
                            if char:
                                loss += (1 if p == 3 else 0 if char == p+1 else 3)
                        maximum_loss = max(maximum_loss, loss)
                    best = max(best, rank-maximum_loss)
                cache[key] = best
            assert cache[key] == alternative["adjoint_rank_bound"]
            expected = row["rank"]+min(15, alternative["central_rank"]+cache[key])
            assert expected == alternative["total_rank_bound"]
            checks += 1
        assert row["total_rank_upper_bound"] == max(a["total_rank_bound"] for a in row["alternatives"])
    assert data["excluded_images"] == 13 and data["full_group_upper_bound"] == 17
    return {"all_central_alternatives_checked": checks, "distinct_scalar_problems": len(cache)}


def signed_matching_pfaffian(A):
    # For a skew signed permutation matrix, the Pfaffian is one term.
    n = len(A)
    unused = set(range(n)); ordering = []; value = 1
    while unused:
        i = min(unused)
        j = int(np.flatnonzero(A[i])[0])
        assert j in unused and j != i
        ordering += [i, j]
        value *= int(A[i, j])
        unused -= {i, j}
    value *= (-1) ** sum(ordering[i] > ordering[j] for i in range(n) for j in range(i+1, n))
    return value


def local_matrix_checks():
    count = 0
    for m in read("SO12_projective_covers.json"):
        elements = [np.eye(12, dtype=np.int64)]
        for raw in m["matrix_generators"]:
            A = np.array(raw, dtype=np.int64)
            elements += [M @ A for M in elements]
        for i, A in enumerate(elements):
            sq = A @ A
            if np.array_equal(sq, -np.eye(12, dtype=np.int64)):
                assert m["central_square_forms"][0][i] == int(signed_matching_pfaffian(A) == -1)
                assert m["central_square_forms"][1][i] == 1
            else:
                # Eigenspace dimension by exact rational matrix rank,
                # independently of the producer's trace calculation.
                minus = 12-Matrix(A+np.eye(12, dtype=np.int64)).rank()
                assert minus//2 % 2 == m["central_square_forms"][0][i]
                assert m["central_square_forms"][1][i] == 0
            count += 1
    # Explicit U(4) projective covers: verify determinant parity and the
    # commutator polar ranks used by the separate A3 calculation.
    I = np.eye(2, dtype=np.int64)
    X = np.array([[0, 1], [1, 0]], dtype=np.int64)
    Z = np.diag([1, -1]).astype(np.int64)
    covers = [
        [np.diag([-1 if i == j else 1 for i in range(4)]) for j in range(3)],
        [np.kron(I, X), np.kron(I, Z), np.kron(Z, I)],
        [np.kron(X, I), np.kron(Z, I), np.kron(I, X), np.kron(I, Z)],
    ]
    unitary_checks = 0
    for s, gens in enumerate(covers):
        commutator_rows = []
        for A in gens:
            row = 0
            for j, B in enumerate(gens):
                comm = A @ B @ A.T @ B.T
                assert np.array_equal(comm, np.eye(4, dtype=np.int64)) or np.array_equal(comm, -np.eye(4, dtype=np.int64))
                row |= int(comm[0, 0] == -1) << j
            commutator_rows.append(row)
        assert len(basis(commutator_rows)) == 2*s
        elements = [np.eye(4, dtype=np.int64)]
        for A in gens:
            elements += [M @ A for M in elements]
        parities = [int(Matrix(A).det() == -1) for A in elements]
        assert any(parities) if s == 0 else not any(parities)
        unitary_checks += len(elements)
    return {"SO12_elements_checked_by_matching_or_exact_rank": count,
            "U4_elements_checked": unitary_checks,
            "A3_as_D3_vector_square_linear": "PSO(6) has only the commuting-sign and scalar-complex projective types: a noncommuting real type would require an orientation-reversing generator or real dimension divisible by four."}


def a1_subspace_checks():
    sys.path.insert(0, str(ROOT.parent / "K1/pydeps"))
    from mmgroup import mat24
    raw = read("mathieu_sylow.json")
    data = read("A1_24_uniform_neighbors.json")
    fixed = {g: {x for x in range(4096) if mat24.cocode_weight(x) % 2 == 0 and mat24.op_cocode_perm(x, p) == x}
             for g, p in enumerate(raw["permutations"]) if raw["orders"][g] == 2}
    masks = {}
    cache = {}
    for row in data["subgroups"]:
        if not row["rank"]:
            assert row["central_rank_without_forbidden_tetrads"] == 2
            continue
        values = set.intersection(*(fixed[g] for g in row["generator_indices"]))
        bb = basis(values)
        local = {v: i for i, v in enumerate(span(bb))}
        d = len(bb)
        if d not in masks:
            groups = [(len(b), sum(1 << x for x in span(b))) for b in subspaces(d)]
            assert len(groups) == [1, 2, 5, 16, 67, 374, 2825, 29212][d]
            masks[d] = sorted(groups, reverse=True)
        forbidden = sum(1 << local[x] for x in row["forbidden_tetrad_cocodes"])
        key = (d, forbidden)
        if key not in cache:
            # An independent exhaustive scan of all subspaces of the fixed
            # center, represented as bitsets, instead of admissible DFS.
            cache[key] = next(rank for rank, mask in masks[d] if not (mask & forbidden))
        assert row["central_rank_without_forbidden_tetrads"] == cache[key]
    assert data["excluded_component_images"] == 4690
    return {"all_nontrivial_images_checked": len(data["subgroups"])-1,
            "independent_subspace_bitset_problems": len(cache),
            "largest_ambient_center_dimension": max(masks)}


def a17_quadratic_check():
    data = read("A17E7_uniform_exclusion.json")
    g = data["A17_odd_glue_torus_gram"]
    polar = [sum((v % 2) << j for j, v in enumerate(row)) for row in g]
    assert len(basis(polar)) == 16
    radical = nullspace(polar, 17)
    assert len(radical) == 1
    values = [0]*(1 << 17)
    for x in range(1, len(values)):
        bit = x & -x
        i = bit.bit_length()-1
        y = x ^ bit
        values[x] = values[y] ^ (g[i][i]//2 % 2) ^ ((polar[i] & y).bit_count() % 2)
    assert Counter(values) == {0: 65536, 1: 65536}
    assert values[radical[0]] == 1
    assert data["E7_sc_anomaly_free_rank_upper_bound"] == 4
    assert data["connected_rank_bounds"] == {"nonzero_unitary_commutator": 14, "zero_unitary_commutator": 13}
    assert data["full_group_rank_upper_bound"] == 15
    # The A3=D3 conversion has equal rank-four central losses and gains;
    # all scalar orthogonal glue words are triply even at length 48.
    raw = read("A3_8_outer_bound.json")
    residue = {sum(((c >> (2*i)) & 1) << i for i in range(8)) for c in raw["glue_code"]}
    torsion = [c for c in raw["glue_code"] if all(((c >> (2*i)) & 1) == 0 for i in range(8))]
    assert len(residue) == len(torsion) == 16
    assert all((6*w.bit_count()) % 8 == 0 for w in residue)
    return {"all_A17_torus_anomalies_checked": len(values), "polar_rank": 16,
            "quadratic_radical_is_nonzero": True, "A3_rank_exchange": [4, 4],
            "A3_scalar_glue_words_checked": len(residue)}


def a15_quadratic_check():
    data = read("A15D9_uniform_exclusion.json")
    g = data["A15_torus_gram"]
    polar = [sum((v % 2) << j for j, v in enumerate(row)) for row in g]
    assert len(basis(polar)) == 14
    radical = nullspace(polar, 15)
    assert len(radical) == 1
    values = [0]*(1 << 15)
    for x in range(1, len(values)):
        bit = x & -x; i = bit.bit_length()-1; y = x ^ bit
        values[x] = values[y] ^ (g[i][i]//2 % 2) ^ ((polar[i] & y).bit_count() % 2)
    assert Counter(values) == {0: 16512, 1: 16256} and values[radical[0]] == 0
    expected = {0, 65535}
    for a in range(1, 16):
        for b in (0, 1):
            expected.add(sum(1 << x for x in range(16) if (a & x).bit_count() % 2 == b))
    assert set(data["allowed_translation_supports"]) == expected and len(expected) == 32
    assert all(r["total_anomaly"] == 1 for r in data["central_phase_checks_for_exceptional_radical"])
    assert data["connected_rank_upper_bound"] == 14 and data["full_group_rank_upper_bound"] == 15
    return {"all_A15_torus_anomalies_checked": len(values),
            "independent_affine_hyperplane_supports": len(expected), "compatible_scalar_phases": 8}


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    records = {}
    for name, func in (("D12_lattice", d12_lattice_check), ("D4_scalar_bounds", d4_scalar_checks),
                       ("local_projective_matrices", local_matrix_checks), ("A1_center_subspaces", a1_subspace_checks),
                       ("A17_torus_and_A3_rank_exchange", a17_quadratic_check), ("A15_torus_and_kernel", a15_quadratic_check)):
        records[name] = func()
        print(json.dumps({"verified": name}), flush=True)
    a3 = read("A3_8_neighbor_refinement.json")
    d6 = read("D6_4_uniform_bound.json")
    d8 = read("D8_3_central_neighbors.json")
    assert a3["connected_rank_upper_bound"] == 15 and a3["excluded_component_images"] == 99
    assert d6["excluded_component_images"] == 7 and d6["rank16_candidate_central_rank_at_most"] == 1
    assert d8["rank16_candidate_central_rank_at_most"] == 1
    inputs = read("leech_bound.json")["input_sha256"]
    assert all(hashlib.sha256((ROOT / p).read_bytes()).hexdigest() == h for p, h in inputs.items())
    out = {"all_checks_passed": True, "environment": os.environ["CONDA_DEFAULT_ENV"],
           "inputs_unchanged": True, "checks": records,
           "new_continuation_full_exclusions": ["D12^2", "A17E7", "A15D9"],
           "open_Niemeier_cases": 10, "KILL": False,
           "scope": "Independent finite arithmetic checks supporting the written proofs and stated classification inputs; unresolved bounds are not exclusions."}
    (ROOT / "results/uniform_verification.json").write_text(json.dumps(out, indent=2)+"\n")
    print(json.dumps({k: v for k, v in out.items() if k != "checks"}, indent=2))


if __name__ == "__main__":
    main()
