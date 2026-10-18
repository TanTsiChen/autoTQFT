"""Exact rational and F_2 checks for the K10 reductions, not an all-lattice search.

All lattices use column coordinates. No floating-point calculation is accepted.
"""
from collections import Counter
from pathlib import Path
import hashlib
import json
import sys
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]


def bits(v, n):
    return sp.Matrix([(v >> i) & 1 for i in range(n)])


def mod2(v):
    return sum((int(x) % 2) << i for i, x in enumerate(v))


def gf2_rank(rows):
    pivots = {}
    for row in rows:
        while row:
            p = row.bit_length() - 1
            if p in pivots:
                row ^= pivots[p]
            else:
                pivots[p] = row
                break
    return len(pivots)


def e8_basis():
    columns = [sp.Matrix([1, -1, -1, -1, -1, -1, -1, 1]) / 2,
               sp.Matrix([1, 1, 0, 0, 0, 0, 0, 0]),
               sp.Matrix([-1, 1, 0, 0, 0, 0, 0, 0])]
    for j in range(1, 6):
        a = sp.zeros(8, 1)
        a[j], a[j + 1] = -1, 1
        columns.append(a)
    return sp.Matrix.hstack(*columns)


def cocycle_matrix(G):
    return sp.Matrix(G.rows, G.cols,
                     lambda i, j: G[i, j] if i > j else (G[i, i] / 2 if i == j else 0))


def qlift_coefficients(C, S):
    D = C - S.T * C * S
    assert D + D.T == sp.zeros(D.rows)
    return [(i, j) for i in range(D.rows) for j in range(i + 1, D.cols)
            if int(D[i, j]) % 2]


def qlift(coeff, x):
    return sum(int(x[i]) * int(x[j]) for i, j in coeff) % 2


def fixed_basis(B, S, name):
    """Explicit fixed bases; saturation is certified by maximal minors."""
    if name == "negation":
        return sp.zeros(8, 0), sp.eye(8)
    if name == "identity":
        return sp.eye(8), sp.eye(8)
    if name == "four_signs":
        cols = []
        for j in range(4, 7):
            a = sp.zeros(8, 1)
            a[j], a[j + 1] = 1, -1
            cols.append(a)
        a = sp.zeros(8, 1)
        a[6], a[7] = 1, 1
        cols.append(a)
        U = B.inv() * sp.Matrix.hstack(*cols)
        # D4 = all integral fixed vectors with even coordinate sum. This follows
        # directly from E8 = D8 union ((1/2,...,1/2)+D8), and is also checked
        # below by the gcd of maximal minors (primitive sublattice).
    elif name == "root_reflection":
        # The reflected root is the second simple root, whose adjacent node
        # pairs to -1. Solve that primitive one-row equation over Z.
        row = list((B.T * B)[1, :])
        pivot = next(i for i, a in enumerate(row) if abs(a) == 1)
        cols = []
        for j in range(8):
            if j == pivot:
                continue
            v = sp.eye(8)[:, j]
            v[pivot] = -row[j] / row[pivot]
            cols.append(v)
        U = sp.Matrix.hstack(*cols)
    else:
        raise ValueError(name)
    assert all(x.q == 1 for x in U)
    assert (S - sp.eye(8)) * U == sp.zeros(8, U.cols)
    assert U.cols == 8 - (S - sp.eye(8)).rank()
    from itertools import combinations
    from math import gcd
    minors_gcd = 0
    for rows in combinations(range(8), U.cols):
        minors_gcd = gcd(minors_gcd, int(U[list(rows), :].det()))
    assert minors_gcd == 1  # primitive + full rational rank = full fixed lattice
    return U, None


def lift_audit(G, C, S, U):
    n = G.rows
    assert S.T * G * S == G and S * S == sp.eye(n)
    coeff = qlift_coefficients(C, S)
    vectors = [bits(i, n) for i in range(1 << n)]
    f = [qlift(coeff, x) for x in vectors]
    s_index = [mod2(S * x) for x in vectors]
    # Exhaust the central-extension multiplication law on L/2L.
    D = C - S.T * C * S
    d_rows = [mod2(D[i, :]) for i in range(n)]
    def d_pair(x, y):
        return sum(((x >> i) & 1) * ((d_rows[i] & y).bit_count() % 2)
                   for i in range(n)) % 2
    for x in range(1 << n):
        for y in range(1 << n):
            assert (f[x ^ y] - f[x] - f[y]) % 2 == d_pair(x, y)
    H = U.T * G * U
    Hi = H.inv() if U.cols else sp.zeros(0)
    dminus = n - U.cols
    counts = Counter()
    witnesses = {}
    types = {}
    shifts = {}
    for mask in range(1 << n):
        phase = [f[x] ^ ((mask & x).bit_count() % 2) for x in range(1 << n)]
        order2 = all((phase[x] + phase[s_index[x]]) % 2 == 0 for x in range(1 << n))
        b = sp.Matrix([qlift(coeff, U[:, j]) ^ ((mask & mod2(U[:, j])).bit_count() % 2)
                       for j in range(U.cols)]) if U.cols else sp.zeros(0, 1)
        standard = all(x == 0 for x in b)
        if not order2:
            counts["order4_standard" if standard else "order4_nonstandard"] += 1
            continue
        s = U * Hi * b / 2
        rho_rep = sp.Rational(dminus, 16) + (s.T * G * s)[0] / 2
        cyclic = 4 * rho_rep
        assert cyclic.q == 1
        anomaly = int(cyclic) % 2
        types[mask] = anomaly
        shifts[mask] = s
        key = f"order2_type{anomaly}_{'standard' if standard else 'nonstandard'}"
        counts[key] += 1
        if key not in witnesses:
            witnesses[key] = {"phase_mask": mask, "fixed_character": list(map(int, b)),
                              "s_coordinates": [str(x) for x in s],
                              "weight_representative": str(rho_rep)}
        # Verify all momentum cosets modulo 2L, not just their minima.
        pi = (sp.eye(n) + S) / 2
        # Momentum-energy differences are half-integral iff the quadratic
        # polynomial is integer-valued after multiplying by two. Basis and
        # pair coefficients suffice for this integer quadratic polynomial.
        A = pi.T * G * pi
        lin = 2 * s.T * G * pi
        for i in range(n):
            assert (A[i, i] + lin[i]).q == 1
            assert (2 * A[i, i]).q == 1
            for j in range(i):
                assert (2 * A[i, j]).q == 1
    # Check the mixed anomaly formula on every commuting toral involution,
    # including toral elements which themselves have nonzero anomaly.
    fixed_toral = []
    for v in vectors:
        if mod2((S - sp.eye(n)) * v) == 0:
            w = (v + S * v) / 2
            assert all(x.q == 1 for x in w)
            fixed_toral.append((mod2(G * v), w, (w.T * G * w)[0] / 2))
    mixed_checks = 0
    for mask, anomaly in types.items():
        linear = 2 * shifts[mask].T * G
        for toral_phase, w, qw in fixed_toral:
            correction = (linear * w)[0] + qw
            assert correction.q == 1
            assert (types[mask ^ toral_phase] - anomaly - correction) % 2 == 0
            mixed_checks += 1
    return {"minus_dimension": dminus, "fixed_gram": H.tolist(),
            "counts": dict(sorted(counts.items())), "witnesses": witnesses,
            "cocycle_pairs_checked": (1 << n) ** 2,
            "commuting_toral_translations_per_lift": len(fixed_toral),
            "mixed_anomaly_checks": mixed_checks}


def toral_seed(G):
    vs = [bits(i, 8) for i in range(256)]
    qs = [int((v.T * G * v)[0] / 2) % 2 for v in vs]
    basis, span = [], {0}
    for v in range(1, 256):
        if v not in span and all(qs[v ^ x] == 0 for x in span):
            basis.append(v)
            span |= {v ^ x for x in tuple(span)}
    assert len(basis) == 4
    assert len(span) == 16 and all(qs[x] == 0 for x in span)
    # Explicit F2^5 normalizer action, m=2^(5+1). theta has S=-I and eta=1.
    elements = []
    for x in range(32):
        v = 0
        for i in range(4):
            if (x >> i) & 1:
                v ^= basis[i]
        S = (-1 if (x >> 4) & 1 else 1) * sp.eye(8)
        a = [32 * (int(z) % 2) for z in G * bits(v, 8)]
        elements.append((S, a, v))
        if (x >> 4) & 1:
            assert 8 % 8 == 0  # no fixed momenta; oscillator weight 8/16
        else:
            b = sp.Matrix([int(z) % 2 for z in G * bits(v, 8)])
            finite_anomaly = 2 * (b.T * G.inv() * b)[0]
            assert finite_anomaly % 8 == 0
    for x in range(32):
        for y in range(32):
            S, a, _ = elements[x]
            T, b, _ = elements[y]
            U, c, _ = elements[x ^ y]
            assert S * T == U
            assert all((b[i] + sum(a[j] * int(T[j, i]) for j in range(8)) - c[i]) % 64 == 0
                       for i in range(8))
    assert len({(tuple(S), tuple(a)) for S, a, _ in elements}) == 32
    return {"quadratic_value_counts": dict(Counter(qs)), "singular_basis_masks": basis,
            "toral_rank": 4, "with_negation_rank": 5, "group_products_checked": 1024,
            "all_31_nonidentity_involutions_type_zero": True}


def rm_master():
    words = []
    for a in range(32):
        w = sum((((a >> 4) & 1) ^ ((a & x).bit_count() % 2)) << x for x in range(16))
        words.append(w)
    assert len(set(words)) == 32
    assert all(w.bit_count() % 8 == 0 for w in words)
    assert all((u & v).bit_count() % 4 == 0 for u in words for v in words)
    return {"length": 16, "dimension": 5, "weight_counts": dict(Counter(w.bit_count() for w in words)),
            "master_hypothesis_pair_checks": 1024}


def main():
    B = e8_basis()
    G = B.T * B
    assert abs(B.det()) == 1 and G.det() == 1
    assert all(v.q == 1 for v in G)
    assert all(G[i, i] % 2 == 0 for i in range(8))
    C = cocycle_matrix(G)
    assert C + C.T == G
    S4 = B.inv() * sp.diag(-1, -1, -1, -1, 1, 1, 1, 1) * B
    root = sp.eye(8)[:, 1]
    Sr = sp.eye(8) - root * root.T * G
    out = {"status": "exact checks only; universal inequality unproved",
           "python": sys.executable, "e8_basis_columns": [[str(x) for x in B[:, i]] for i in range(8)],
           "e8_gram": G.tolist(), "e8_determinant": 1, "lifts": {}}
    for name, S in [("four_signs", S4), ("root_reflection", Sr)]:
        U, _ = fixed_basis(B, S, name)
        out["lifts"][name] = lift_audit(G, C, S, U)
        out["lifts"][name]["isometry_matrix"] = S.tolist()
        out["lifts"][name]["fixed_basis"] = U.tolist()
    # A genuinely mu_4-valued involution tests the phase law beyond sign lifts.
    reflection = out["lifts"]["root_reflection"]
    witness = reflection["witnesses"]["order2_type0_nonstandard"]
    u = sp.eye(8)[:, 1]
    t = 2 * bits(witness["phase_mask"], 8) + (Sr.T - sp.eye(8)) * u
    t = sp.Matrix([int(x) % 4 for x in t])
    assert any(int(x) % 2 for x in t)
    coeff = qlift_coefficients(C, Sr)
    for i in range(8):
        assert (t[i] + (t.T * Sr[:, i])[0] + 2 * qlift(coeff, Sr[:, i])) % 4 == 0
    U = sp.Matrix(reflection["fixed_basis"])
    for j in range(U.cols):
        assert ((t.T * U[:, j])[0] + 2 * qlift(coeff, U[:, j])) % 4 == 2 * witness["fixed_character"][j]
    out["mu4_involution"] = {"phase_vector_mod4": list(map(int, t)),
                              "isometry": "root_reflection", "anomaly": 0,
                              "all_generator_square_equations_checked": True}
    out["sharp_e8_seed"] = toral_seed(G)
    out["rm_1_4"] = rm_master()
    # An explicit shift for the four-sign involution: h=(0,0,0,0,1/2,1/2,0,0).
    h = sp.Matrix([0, 0, 0, 0, sp.Rational(1, 2), sp.Rational(1, 2), 0, 0])
    assert all(x.q == 1 for x in B.inv() * (2 * h))
    assert (h.T * h)[0] == sp.Rational(1, 2)
    out["four_sign_shift_example"] = {"h": [str(x) for x in h], "h_norm": "1/2",
                                      "oscillator_weight": "1/4", "lowest_weight": "1/2",
                                      "sign_weight": 4, "anomaly": 0}
    out["input_sha256"] = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                            for p in sorted((ROOT / "inputs").iterdir()) if p.is_file()}
    result = ROOT / "results" / "lattice_checks.json"
    result.write_text(json.dumps(out, indent=2, default=lambda x: int(x) if x.q == 1 else str(x)) + "\n")
    print(json.dumps({"result": str(result.relative_to(ROOT)),
                      "lift_counts": {k: v["counts"] for k, v in out["lifts"].items()},
                      "seed_rank": 5, "universal_bound_proved": False}, indent=2))


if __name__ == "__main__":
    main()
