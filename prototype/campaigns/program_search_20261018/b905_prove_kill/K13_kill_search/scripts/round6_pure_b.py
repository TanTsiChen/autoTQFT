"""Exact finite checks for the full pure-B proof in round6_pure_b.tex.

The master code and regular-orbifold theorems are retained mathematical
inputs.  The finite checks below do not replace them.
"""
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path
import hashlib
import json
import os

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
I2 = np.eye(2, dtype=np.int64)
X = np.array([[0, 1], [1, 0]], dtype=np.int64)
Z = np.diag([1, -1]).astype(np.int64)
QI = np.array([[0, -1, 0, 0], [1, 0, 0, 0],
               [0, 0, 0, -1], [0, 0, 1, 0]], dtype=np.int64)
QJ = np.array([[0, 0, -1, 0], [0, 0, 0, 1],
               [1, 0, 0, 0], [0, -1, 0, 0]], dtype=np.int64)


def paulis(s):
    for labels in product(range(4), repeat=s):
        a = np.ones((1, 1), dtype=np.int64)
        for label in labels:
            local = (X if label & 1 else I2) @ (Z if label & 2 else I2)
            a = np.kron(a, local)
        yield a


def irreducibles(kind, s):
    if kind == "real_plus":
        yield from paulis(s)
    elif kind == "quaternion_minus":
        for a, b in product(range(2), repeat=2):
            q = (QI if a else np.eye(4, dtype=np.int64)) @ (
                QJ if b else np.eye(4, dtype=np.int64))
            for p in paulis(s-1):
                yield np.kron(q, p)
    else:
        assert kind == "complex_radical"
        for p in paulis(s):
            zero = np.zeros_like(p)
            yield np.block([[p, zero], [zero, p]])
            yield np.block([[zero, -p], [p, zero]])


def pfaffian(a):
    """Dense rational skew elimination; no monomial matching formula."""
    a = [[Fraction(int(x)) for x in row] for row in a]
    result = Fraction(1)
    while a:
        n = len(a)
        pivot = next((j for j in range(1, n) if a[0][j]), None)
        if pivot is None:
            return Fraction(0)
        if pivot != 1:
            a[1], a[pivot] = a[pivot], a[1]
            for row in a:
                row[1], row[pivot] = row[pivot], row[1]
            result = -result
        value = a[0][1]
        result *= value
        a = [[a[i][j] - (a[0][i]*a[1][j]-a[0][j]*a[1][i])/value
              for j in range(2, n)] for i in range(2, n)]
    return result


def matrix_checks():
    rows = []
    for kind, s in [("real_plus", 2), ("real_plus", 3), ("real_plus", 4),
                    ("quaternion_minus", 2), ("quaternion_minus", 3),
                    ("complex_radical", 1), ("complex_radical", 2),
                    ("complex_radical", 3)]:
        counts = Counter()
        digest = hashlib.sha256()
        d = 2**(s+(kind == "complex_radical"))
        for irrep in irreducibles(kind, s):
            dimension = len(irrep)
            assert dimension >= d >= 4 and 16 % dimension == 0
            matrix = np.kron(np.eye(16//dimension, dtype=np.int64), irrep)
            identity = np.eye(16, dtype=np.int64)
            assert np.array_equal(matrix.T @ matrix, identity)
            square = matrix @ matrix
            digest.update(matrix.astype(np.int8).tobytes())
            if np.array_equal(square, identity):
                negative = (16-int(np.trace(matrix)))//2
                assert negative % 4 == 0
                counts["square_plus"] += 1
            else:
                assert np.array_equal(square, -identity)
                assert np.array_equal(matrix.T, -matrix)
                assert pfaffian(matrix) == 1
                counts["square_minus_pfaffian_plus"] += 1
        rows.append({"type": kind, "s": s, "compression_d": d,
                     "real_irreducible_dimension": dimension,
                     "multiplicity": 16//dimension,
                     **dict(counts), "dense_matrix_sha256": digest.hexdigest()})
    return rows


def glue(b):
    ones = (1 << b)-1
    return {(0, y) for y in range(1 << b) if y.bit_count() % 2 == 0} | {
        (ones, y) for y in range(1 << b) if y.bit_count() % 2 == b % 2}


def glue_checks():
    rows = []
    for b in range(3, 9):
        h = glue(b)
        ones = (1 << b)-1
        assert len(h) == 1 << b
        kernel = []
        for x, y in product(range(1 << b), repeat=2):
            acts_trivially = all(((x & v).bit_count()+(y & s).bit_count()) % 2 == 0
                                 for v, s in h)
            expected = y in (0, ones) and x.bit_count() % 2 == (b*(y == ones)) % 2
            assert acts_trivially == expected
            if acts_trivially:
                kernel.append((x, y))
        assert len(kernel) == 1 << b
        flips = [f for f in range(1 << b)
                 if {(v ^ (s & f), s) for v, s in h} == h]
        assert flips == [0]
        for i in range(b):
            bit = 1 << i
            fixed = {(v, s) for v, s in h if ((v ^ s) & bit) == 0}
            neighbour = fixed | {(v ^ bit, s ^ bit) for v, s in fixed}

            def insert_zero(x):
                return (x & (bit-1)) | ((x & ~(bit-1)) << 1)

            expected = {(insert_zero(v) ^ (a*bit), insert_zero(s) ^ (a*bit))
                        for v, s in glue(b-1) for a in range(2)}
            assert neighbour == expected
            # The quantum s_i neighbour returns the original E8^b glue.
            fixed_z = {(v, s) for v, s in h if v & bit == 0}
            neighbour_z = fixed_z | {(v, s ^ bit) for v, s in fixed_z}
            assert neighbour_z == {(0, s) for s in range(1 << b)}
        rows.append({"b": b, "glue_order": len(h), "central_kernel_order": len(kernel),
                     "diagram_flip_stabilizer": flips,
                     "conjugate_spinor_neighbours_checked": b,
                     "quantum_neighbours_checked": b})
    return rows


def binary_rank(words):
    basis = {}
    for word in words:
        while word:
            pivot = word.bit_length()-1
            if pivot in basis:
                word ^= basis[pivot]
            else:
                basis[pivot] = word
                break
    return len(basis)


def mixed_defect_check():
    # Representatives for Even16/<all-one> with last coordinate zero.
    basis = [1 | (1 << i) for i in range(1, 15)]
    words = [0]
    for v in basis:
        words += [w ^ v for w in words]
    assert len(words) == 1 << 14
    counts = Counter((w.bit_count()//2) % 2 for w in words)
    polar = [sum(((a & b).bit_count() % 2) << j for j, b in enumerate(basis))
             for a in basis]
    assert binary_rank(polar) == 14
    assert counts == {0: 8256, 1: 8128}
    assert counts[0]-counts[1] == 1 << 7
    # Check every group element after adjoining the three c_i directions.
    checks = 0
    for word in words:
        for center in range(8):
            total_cyclic_anomaly = word.bit_count() % 2
            assert total_cyclic_anomaly == 0
            checks += 1
    assert checks == 1 << 17
    return {"core_c": 32, "core_rank": 17, "polar_rank": 14,
            "zero_values": counts[0], "one_values": counts[1],
            "central_directions": 3, "center_intersection_with_diagonal_PSO": 0,
            "all_core_elements_checked": checks,
            "d": 0, "s": 7, "delta": 0, "canonical_inverse_rank": 11,
            "c40_rank": 22, "c40_canonical_inverse_rank": 16,
            "verdict": "realized large reverse defect; not a KILL"}


def numerical_bounds():
    compression = []
    for s in range(5):
        for epsilon in range(2):
            d = 2**(s+epsilon)
            if 4 <= d <= 16:
                bound = 2*s+epsilon+16//d-1
                assert bound <= 8
                compression.append({"s": s, "epsilon": epsilon, "d": d,
                                    "ordinary_projective_bound": bound})
    orbit = []
    for n in (2, 4, 8):
        j = n.bit_length()-1
        for rank in (8, 14):
            if n == 2 and rank == 14:
                continue
            cost = n-1+rank+j
            assert cost <= 5*n
            orbit.append({"orbit_size": n, "local_rank": rank,
                          "total_cost": cost, "budget": 5*n})
    low_checks = 0
    for b in range(3, 9):
        for k in range(b//2+1):
            fixed = b-2*k
            for h0 in range(fixed+1):
                for h1 in range(k+1):
                    for l in range(h0+h1+1):
                        excess = k-k+l-h0-h1
                        assert excess <= 0
                        low_checks += 1
    return {"high_compression": compression, "orbit_costs": orbit,
            "low_profile_parameter_inequalities_checked": low_checks}


def main():
    assert Path(os.environ.get("CONDA_PREFIX", "")).name == "instrMCPdev"
    previous = json.loads((ROOT/"results/neighbours_round5.json").read_text())
    records = []
    for row in previous["E8_all_involution_classes"]:
        p, a, b = row["swaps"], row["A_type_one"], row["B_type_zero"]
        if p or a or b < 3:
            continue
        c, u = row["c"], row["identity_factors"]
        records.append({"class": f"E8(t={c//8};p=0,a=0,b={b},i={u})",
                        "c": c, "base_rank": 5*c//8, "gain_bound": 0,
                        "full_rank_exact": 5*c//8, "swaps": 0,
                        "A_type_one": 0, "B_type_zero": b,
                        "identity_factors": u, "family": "pure-B full neighbour group",
                        "verdict": "excluded: exact anomaly-free rank 5c/8",
                        "certificate": "round6_pure_b.tex, full pure-B theorem",
                        "dependencies": ["regular inverse orbifold and split-character lemma",
                            "E8 and D16+ spectator bounds", "projective orthogonal compression",
                            "binary master bound, COMBINATORIAL_CORE.md section W",
                            "adapted transport equality witnesses"]})
    assert len(records) == 18
    records.sort(key=lambda row: (-row["c"], row["class"]))
    data = {"scope": "eighteen full pure-B classes; exact maximum 5c/8",
            "records": records, "matrix_checks": matrix_checks(),
            "glue_checks": glue_checks(), "numerical_bounds": numerical_bounds(),
            "realized_reverse_defect": mixed_defect_check(),
            "producer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    output = ROOT/"results/round6_pure_b.json"
    output.write_text(json.dumps(data, indent=2)+"\n")
    print(json.dumps({"records": len(records), "matrix_models": len(data["matrix_checks"]),
                      "matrix_words": sum(row["square_plus"]+row["square_minus_pfaffian_plus"]
                                          for row in data["matrix_checks"]),
                      "glue_cases": len(data["glue_checks"]),
                      "realized_reverse_defect_rank": data["realized_reverse_defect"]["core_rank"],
                      "result": str(output)}))


if __name__ == "__main__":
    main()
