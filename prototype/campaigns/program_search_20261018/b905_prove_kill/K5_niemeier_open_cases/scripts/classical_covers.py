"""Exact small real projective covers and their Spin central square forms."""
import sys
sys.dont_write_bytecode = True
import numpy as np
from binary import quadratic_profile
from d4_triality import kron, pfaffian


def orthogonal_covers(dimension):
    I2 = np.eye(2, dtype=np.int64)
    X = np.array([[0, 1], [1, 0]], dtype=np.int64)
    Z = np.diag([1, -1]).astype(np.int64)
    J = np.array([[0, -1], [1, 0]], dtype=np.int64)
    qi = np.array([[0, -1, 0, 0], [1, 0, 0, 0], [0, 0, 0, -1], [0, 0, 1, 0]], dtype=np.int64)
    qj = np.array([[0, 0, -1, 0], [0, 0, 0, 1], [1, 0, 0, 0], [0, -1, 0, 0]], dtype=np.int64)
    identity = np.eye(dimension, dtype=np.int64)
    records = []
    for kind in ("plus", "minus", "complex"):
        for s in range(5):
            if kind == "minus" and s == 0:
                continue
            d = 2 ** (s + (kind != "plus"))
            if dimension % d:
                continue
            m = dimension // d
            base = []
            if kind == "minus":
                base += [kron([Q] + [I2]*(s-1)) for Q in (qi, qj)]
                for i in range(s-1):
                    base += [kron([np.eye(4, dtype=np.int64)] + [A if j == i else I2 for j in range(s-1)]) for A in (X, Z)]
            else:
                for i in range(s):
                    base += [kron([A if j == i else I2 for j in range(s)] + ([I2] if kind == "complex" else [])) for A in (X, Z)]
                if kind == "complex":
                    base += [kron([I2]*s + [J])]
            generators = [np.kron(np.eye(m, dtype=np.int64), A) for A in base]
            if kind == "plus" and s == 0:
                for i in range(dimension-2):
                    generators.append(np.diag([-1 if j in (i, dimension-1) else 1 for j in range(dimension)]))
            else:
                for i in range(m-1):
                    generators.append(np.diag([-1 if j//d == i else 1 for j in range(dimension)]))
            for A in generators:
                assert np.array_equal(A @ A.T, identity)
                # Signed permutation determinant, exactly.
                p = [int(np.flatnonzero(A[i])[0]) for i in range(dimension)]
                det = (-1) ** sum(p[i] > p[j] for i in range(dimension) for j in range(i+1, dimension))
                for i, j in enumerate(p):
                    det *= int(A[i, j])
                assert det == 1
            elements = [identity]
            for A in generators:
                elements += [M @ A for M in elements]
            assert len({min(A.tobytes(), (-A).tobytes()) for A in elements}) == len(elements)
            qv, qs = [], []
            for A in elements:
                square = A @ A
                if np.array_equal(square, identity):
                    negative = (dimension-int(np.trace(A)))//2
                    assert negative % 2 == 0
                    qv.append(0)
                    qs.append((negative//2) % 2)
                else:
                    assert np.array_equal(square, -identity) and np.array_equal(A.T, -A)
                    pf = pfaffian(A)
                    assert pf in (-1, 1)
                    qv.append(1)
                    qs.append(int(pf == -1))
            forms = [qs, qv, [a ^ b for a, b in zip(qs, qv)]]
            rank = len(generators)
            # Reconstruct each quadratic function from its basis/pair values.
            for f in forms:
                for x, value in enumerate(f):
                    bits = [i for i in range(rank) if (x >> i) & 1]
                    calc = sum(f[1 << i] for i in bits)
                    calc += sum(f[(1 << i) | (1 << j)] ^ f[1 << i] ^ f[1 << j]
                                for i in bits for j in bits if i < j)
                    assert calc % 2 == value
            profiles = [quadratic_profile([1 << i for i in range(rank)], lambda x, f=f: f[x]) for f in forms]
            records.append({"kind": kind, "half_polar_rank": s, "projective_rank": rank,
                            "matrix_generators": [A.tolist() for A in generators],
                            "central_square_forms": forms, "quadratic_profiles": profiles,
                            "vector_square_has_singular_hyperplane": rank-profiles[1]["witt_index"] <= 1})
    return records
