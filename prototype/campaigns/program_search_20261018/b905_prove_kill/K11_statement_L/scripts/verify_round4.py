"""Independent round-4 lattice audit and exact transported phase construction.

Enumerate the finite quadratic spaces by reduced echelon subspaces, independently
of the growing-subspace producer. Check every supplied Smith form and the common
D and N. For t <= 2, construct the complete transported actions by restricting
the tensor seed to D, extending its phases, and checking the raw L congruences.
"""
from collections import Counter, deque
from itertools import combinations
from pathlib import Path
import hashlib
import json
import math
import sys

import sympy as sp
from sympy.matrices.normalforms import smith_normal_form

from lattice_exact import (all_subspaces, binary_kernel, integral, integer_kernel,
                           matrix_json, preimage_basis, solve_binary)
from verify_round3 import bitmask, gf_rank, span, vec

ROOT = Path(__file__).resolve().parents[1]


def q(word, t):
    return sum((word >> (2*j) & 1)*(word >> (2*j+1) & 1) for j in range(t)) % 2


def intmat(A):
    assert integral(A)
    return sp.Matrix(A.rows, A.cols, [int(x) for x in A])


def same_lattice(A, B):
    R = A.inv()*B
    assert integral(R) and abs(R.det()) == 1


def lower_half_gram(G):
    return sp.Matrix(G.rows, G.cols,
        lambda i, j: G[i, j] if i > j else G[i, i]/2 if i == j else 0)


def upper_quadratic(D, x):
    return sum(int(D[i, j])*int(x[i])*int(x[j])
               for i in range(D.rows) for j in range(i+1, D.cols)) % 2


def raw_product(C, left, right):
    S, p = left
    T, z = right
    correction = C-S.T*C*S
    phase = sum((((z >> j & 1) + sum((p >> i & 1)*int(T[i, j]) for i in range(T.rows))
                  + upper_quadratic(correction, T[:, j])) % 2) << j for j in range(T.cols))
    return S*T, phase


def construct_and_check_action(t, T, D, K, seed):
    """Actual phase extensions; no polar-only surrogate is used."""
    n, b, k = 8*t, 4*t, t
    E0 = sp.diag(*([sp.Matrix(seed["euclidean_basis"])]*t))
    G0, G = E0.T*E0, T.T*T
    C0, C, CD = map(lower_half_gram, [G0, G, D.T*D])
    Q0, Q = E0.inv()*D, T.inv()*D
    assert integral(Q0) and integral(Q)
    gauge0, gauge = CD-Q0.T*C0*Q0, CD-Q.T*C*Q
    generators = []
    for block in range(t):
        for j, seed_index in enumerate([1, 2, 4, 8]):
            word = seed["sign_generators"][j]
            S_euclidean = sp.diag(*[(-1)**(word >> (i-8*block) & 1)
                                    if 8*block <= i < 8*(block+1) else 1 for i in range(n)])
            S0, S, SD = E0.inv()*S_euclidean*E0, T.inv()*S_euclidean*T, D.inv()*S_euclidean*D
            assert integral(S) and integral(SD)
            p0 = seed["images"][seed_index]["phase_mask"] << (8*block)
            F0, F = C0-S0.T*C0*S0, C-S.T*C*S
            equations = []
            for i in range(n):
                pD = ((p0 & bitmask(Q0[:, i])).bit_count()
                       + upper_quadratic(F0, Q0[:, i])
                       + upper_quadratic(gauge0, SD[:, i])) % 2
                rhs = (pD + upper_quadratic(F, Q[:, i])
                       + upper_quadratic(gauge, SD[:, i])) % 2
                equations.append((bitmask(Q[:, i]), rhs))
            p = solve_binary(equations, n)
            generators.append((S, p))
    identity = (sp.eye(n), 0)
    toral = [(sp.eye(n), bitmask(G*vec(v, n))) for v in K]
    all_generators = generators+toral
    for i, x in enumerate(all_generators):
        assert x[0].T*G*x[0] == G
        assert raw_product(C, x, x) == identity
        for y in all_generators[:i]:
            assert raw_product(C, x, y) == raw_product(C, y, x)
    images = [identity]
    for generator in generators:
        images += [raw_product(C, x, generator) for x in list(images)]
    assert len({tuple(S) for S, _ in images}) == 2**b
    toral_phases = list(span([p for _, p in toral]))
    assert len(set(toral_phases)) == 2**k
    congruences = 0
    primitive_fixed_bases = 0
    for S, p in images:
        U = integer_kernel(S-sp.eye(n))
        assert (S-sp.eye(n))*U == sp.zeros(n, U.cols)
        assert U.cols == n-(S-sp.eye(n)).rank()
        if U.cols:
            snf = smith_normal_form(intmat(U), domain=sp.ZZ)
            assert all(abs(snf[i, i]) == 1 for i in range(U.cols))
        primitive_fixed_bases += 1
        inverse = (U.T*G*U).inv() if U.cols else sp.zeros(0)
        correction = C-S.T*C*S
        fixed_correction = [upper_quadratic(correction, U[:, j]) for j in range(U.cols)]
        fixed_masks = [bitmask(U[:, j]) for j in range(U.cols)]
        for z in toral_phases:
            fixed_bits = sp.Matrix([(((p ^ z) & w).bit_count()+f) % 2
                                    for w, f in zip(fixed_masks, fixed_correction)])
            anomaly = n-U.cols+2*(fixed_bits.T*inverse*fixed_bits)[0] if U.cols else sp.Integer(n)
            assert anomaly % 8 == 0
            congruences += 1
    assert congruences == 2**(5*t)
    return {"t": t, "basis": matrix_json(T), "toral_basis_masks": K,
        "generators": [{"matrix": matrix_json(S), "phase_mask": p} for S, p in generators],
        "m": 2**(5*t+1), "faithful_rank": 5*t,
        "generator_square_checks": len(all_generators),
        "generator_commutator_checks": math.comb(len(all_generators), 2),
        "saturated_fixed_bases_verified": primitive_fixed_bases,
        "exact_type_congruences_verified": congruences,
        "full_group_law_certificate": "commuting involutive lifts on generators; distinct image and kernel"}


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    source = ROOT / "results/round4_toral_orbit.json"
    data = json.loads(source.read_text())
    seed_path = ROOT / "results/round3_glue.json"
    seed = json.loads(seed_path.read_text())
    previous = json.loads((ROOT / "results/round3_verification.json").read_text())
    assert previous["status"] == "passed"
    assert hashlib.sha256(seed_path.read_bytes()).hexdigest() == previous["result_sha256"][seed_path.name]
    audits, actions = [], []
    for family in data["families"]:
        t, n = family["t"], 8*family["t"]
        D, M, lifts = [sp.Matrix(family[key]) for key in
                       ["D_basis", "M_invariant_basis", "discriminant_lifts"]]
        assert integral(D) and abs(D.det()) == 2**t
        assert integral(M) and abs(M.det()) == 2**(7*t)
        same_lattice(M, 2*D.inv().T)
        NG = M.T*M/2
        assert NG == sp.Matrix(family["N_invariant_gram"]) and NG.det() == 2**(6*t)
        assert integral(NG) and all(NG[i, i] % 2 == 0 for i in range(n))
        Dinv = D.inv()
        for block in range(t):
            for word in seed["sign_generators"]:
                S = sp.diag(*[(-1)**(word >> (i-8*block) & 1)
                               if 8*block <= i < 8*(block+1) else 1 for i in range(n)])
                assert integral(Dinv*S*D)
                assert integral(Dinv*(S-sp.eye(n))*lifts)
                assert integral(Dinv*(sp.eye(n)+S)*M/2)
        # Exhaust every binary subspace of the relevant dimension by RREF.
        expected = set()
        for U in all_subspaces(2*t):
            if len(U) == t and all(q(u, t) == 0 for u in U) and all(q(u ^ v, t) == 0 for u, v in combinations(U, 2)):
                expected.add(frozenset(span(U)))
        listed = [frozenset(span(row["U_basis"])) for row in family["vertices"]]
        assert len(listed) == len(set(listed)) and set(listed) == expected
        # The graph is exactly codimension-one intersection, degree 2^k-1.
        edges = [(i, j) for i in range(len(listed)) for j in range(i)
                 if len(listed[i] & listed[j]) == 2**(t-1)]
        adjacency = [set() for _ in listed]
        for i, j in edges:
            adjacency[i].add(j)
            adjacency[j].add(i)
        assert all(len(row) == 2**t-1 for row in adjacency)
        reached, queue = {0}, deque([0])
        while queue:
            for j in adjacency[queue.popleft()]-reached:
                reached.add(j)
                queue.append(j)
        assert len(reached) == len(listed)
        histogram = Counter()
        for row, words in zip(family["vertices"], listed):
            T = sp.Matrix(row["basis"])
            G = T.T*T
            assert abs(T.det()) == 1 and integral(G)
            assert all(G[i, i] % 2 == 0 for i in range(n))
            assert integral(T.inv()*D) and abs((T.inv()*D).det()) == 2**t
            for u in row["U_basis"]:
                assert integral(T.inv()*lifts*vec(u, 2*t))
            # Inclusion and equal index certify the exact chosen overlattice.
            J = intmat(2*T.inv())
            snf = smith_normal_form(J, domain=sp.ZZ)
            factors = [abs(int(snf[i, i])) for i in range(n) if abs(snf[i, i]) > 1]
            assert factors == row["glue_invariant_factors"]
            assert math.prod(factors) == 2**(8*t)
            assert all(math.gcd(*[int(x) for x in J[:, i]]) == 1 for i in range(n))
            # Each column is primitive, so all character lines are exactly 2 Z e_i.
            w = sum(1 for u in words if all((u >> (2*j) & 1) == (u >> (2*j+1) & 1) for j in range(t)))
            dimW = w.bit_length()-1
            assert w == 2**dimW and dimW == row["intersection_with_anisotropic_span_dimension"]
            assert len(factors) == 7*t+dimW and dimW < t
            histogram[len(factors)] += 1
            K = []
            toral_columns = T.inv()*M
            assert integral(toral_columns)
            for col in toral_columns.columnspace():
                mask = bitmask(col)
                if gf_rank(K+[mask]) > len(K):
                    K.append(mask)
            assert len(K) == t
            same_lattice(T*preimage_basis(K, n), M)
            pairings = [bitmask(G*vec(v, n)) for v in K]
            same_lattice(T*preimage_basis(binary_kernel(pairings, n), n), D)
            if t <= 2:
                action = construct_and_check_action(t, T, D, K, seed)
                action["U_basis"] = row["U_basis"]
                actions.append(action)
        assert dict(histogram) == {int(k): v for k, v in family["d_histogram"].items()}
        # Count W independently in the (t-1)-dimensional singular hyperplane.
        W_counts = Counter(len(W) for W in all_subspaces(t-1))
        count_formula = {7*t+w: count*2**(1+math.comb(t-w, 2))
                         for w, count in W_counts.items()}
        assert dict(histogram) == count_formula
        audits.append({"t": t, "lattices_verified": len(listed), "edges_verified": len(edges),
                       "d_histogram": dict(histogram), "minimum_d": min(histogram),
                       "D_and_N_unchanged": True, "graph_connected": True})
        print(json.dumps(audits[-1]), flush=True)
    action_path = ROOT / "results/round4_actions.json"
    action_path.write_text(json.dumps({"status": "passed; complete equality actions",
        "scope": "all toral-orbit lattices for t=1,2", "actions": actions}, indent=2)+"\n")
    result = {"status": "passed", "python": sys.executable, "families": audits,
        "lattices_verified": sum(x["lattices_verified"] for x in audits),
        "complete_transported_actions_verified": len(actions),
        "exact_type_congruences_verified": sum(x["exact_type_congruences_verified"] for x in actions),
        "generator_square_checks": sum(x["generator_square_checks"] for x in actions),
        "generator_commutator_checks": sum(x["generator_commutator_checks"] for x in actions),
        "universal_Statement_L": "open; no KILL",
        "result_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in [source, seed_path, action_path]}}
    (ROOT / "results/round4_verification.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({k: v for k, v in result.items() if k not in ["families", "result_sha256"]}, indent=2))


if __name__ == "__main__":
    main()
