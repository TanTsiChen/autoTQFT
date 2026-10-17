"""Explore and certify triality square forms in maximal matrix covers of PSO(8).

These local covers support the connected-group exclusion in K5_REPORT.tex.
The full D4^6 case, including nontrivial component images, remains open.
"""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
import json
import numpy as np
from binary import quadratic_profile

ROOT = Path(__file__).resolve().parents[1]


def pfaffian(A):
    if len(A) == 0:
        return 1
    total = 0
    for j in range(1, len(A)):
        if A[0, j]:
            indices = [i for i in range(len(A)) if i not in (0, j)]
            total += (-1) ** (j + 1) * int(A[0, j]) * pfaffian(A[np.ix_(indices, indices)])
    return total


def kron(factors):
    result = np.array([[1]], dtype=np.int64)
    for A in factors:
        result = np.kron(result, A)
    return result


def main():
    I2 = np.eye(2, dtype=np.int64)
    X = np.array([[0, 1], [1, 0]], dtype=np.int64)
    Z = np.diag([1, -1]).astype(np.int64)
    J = np.array([[0, -1], [1, 0]], dtype=np.int64)
    qi = np.array([[0, -1, 0, 0], [1, 0, 0, 0], [0, 0, 0, -1], [0, 0, 1, 0]], dtype=np.int64)
    qj = np.array([[0, 0, -1, 0], [0, 0, 0, 1], [1, 0, 0, 0], [0, -1, 0, 0]], dtype=np.int64)
    records = []
    for kind, s in [("plus", s) for s in range(4)] + [("minus", s) for s in (1, 2)] + [("complex", s) for s in range(3)]:
        d = 2 ** (s + (kind != "plus"))
        m = 8 // d
        base = []
        if kind == "minus":
            base += [kron([Q] + [I2] * (s - 1)) for Q in (qi, qj)]
            for i in range(s - 1):
                base += [kron([np.eye(4, dtype=np.int64)] + [A if j == i else I2 for j in range(s - 1)]) for A in (X, Z)]
        else:
            for i in range(s):
                base += [kron([A if j == i else I2 for j in range(s)] + ([I2] if kind == "complex" else [])) for A in (X, Z)]
            if kind == "complex":
                base += [kron([I2] * s + [J])]
        generators = [np.kron(np.eye(m, dtype=np.int64), A) for A in base]
        if kind == "plus" and s == 0:
            for i in range(6):
                generators.append(np.diag([-1 if j in (i, 7) else 1 for j in range(8)]).astype(np.int64))
        else:
            for i in range(m - 1):
                generators.append(np.diag([-1 if j // d == i else 1 for j in range(8)]).astype(np.int64))
        for A in generators:
            assert all(np.count_nonzero(A[i]) == 1 for i in range(8))
            permutation = [int(np.flatnonzero(A[i])[0]) for i in range(8)]
            assert len(set(permutation)) == 8
            inversions = sum(permutation[i] > permutation[j] for i in range(8) for j in range(i + 1, 8))
            determinant = (-1) ** inversions
            for i, j in enumerate(permutation):
                determinant *= int(A[i, j])
            assert determinant == 1
        elements = [np.eye(8, dtype=np.int64)]
        for A in generators:
            elements += [M @ A for M in elements]
        canonical = lambda A: min(A.tobytes(), (-A).tobytes())
        assert len(set(map(canonical, elements))) == len(elements)
        qv, qs = [], []
        for A in elements:
            square = A @ A
            if np.array_equal(square, np.eye(8, dtype=np.int64)):
                negative_dimension = (8 - int(np.trace(A))) // 2
                assert negative_dimension % 2 == 0
                qv.append(0)
                qs.append((negative_dimension // 2) % 2)
            else:
                assert np.array_equal(square, -np.eye(8, dtype=np.int64)) and np.array_equal(A.T, -A)
                pf = pfaffian(A)
                assert pf in (1, -1)
                qv.append(1)
                qs.append(int(pf == -1))
        qc = [a ^ b for a, b in zip(qv, qs)]
        forms = [qv, qs, qc]
        rank = len(generators)
        for f in forms:
            for a in range(1 << rank):
                for b in range(1 << rank):
                    for c in (1 << i for i in range(rank)):
                        assert f[a ^ b ^ c] ^ f[a ^ b] ^ f[a ^ c] ^ f[b ^ c] ^ f[a] ^ f[b] ^ f[c] == 0
        profiles = [quadratic_profile([1 << i for i in range(rank)], lambda x, f=f: f[x]) for f in forms]
        chosen = min(range(3), key=lambda i: rank - profiles[i]["witt_index"])
        factors = next((a, b) for a in range(1 << rank) for b in range(1 << rank)
                       if all((((a & x).bit_count() % 2) * ((b & x).bit_count() % 2)) == forms[chosen][x]
                              for x in range(1 << rank)))
        records.append({"kind": kind, "half_polar_rank": s, "projective_rank": rank,
                        "matrix_generators": [A.tolist() for A in generators],
                        "square_forms_vector_spinor_cospinor": forms,
                        "quadratic_profiles": profiles,
                        "chosen_character": chosen, "linear_factors_of_chosen_square_form": factors,
                        "minimum_singular_codimension_over_triality": min(rank - p["witt_index"] for p in profiles)})
    assert all(r["minimum_singular_codimension_over_triality"] <= 1 for r in records)
    rm = [65535] + [sum(((j >> i) & 1) << j for j in range(16)) for i in range(4)]
    generators = [w << (16 * block) for block in range(3) for w in rm]
    from binary import basis, span
    words = span(generators)
    assert len(basis(generators)) == 15 and len(set(words)) == 32768
    assert all(w.bit_count() % 8 == 0 for w in words)
    assert all(((w >> (8 * i)) & 255).bit_count() % 4 == 0 for w in words for i in range(6))
    assert all((255 << (8 * i)) in words for i in range(6))
    out = {"scope": "All elementary PSO(8) groups extend, up to orthogonal conjugacy, into one of these nine classical matrix covers. The triality checks and the central-adjoining argument in the report prove the connected D4^6 bound; nontrivial component images remain open.",
           "connected_D4_6_exact_anomaly_free_rank": 15, "full_D4_6_verdict": "OPEN",
           "rank15_code_words_checked": len(words), "rank15_code_generators": generators,
           "models": records}
    (ROOT / "results/d4_triality.json").write_text(json.dumps(out, indent=2) + "\n")
    for r in records:
        print(r["kind"], r["half_polar_rank"], r["projective_rank"],
              [(p["polar_rank"], p["defective"], p["witt_index"]) for p in r["quadratic_profiles"]],
              "min codim", r["minimum_singular_codimension_over_triality"])


if __name__ == "__main__":
    main()
