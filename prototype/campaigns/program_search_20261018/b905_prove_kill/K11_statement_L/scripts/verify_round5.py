"""Independent round-five finite audit, including all 831,982 larger images.

The search's enumerator, row reducer and bound routine are not imported.
This verifier enumerates orthogonal complements of spaces of dimension <=3,
and uses least-pivot elimination. Lattice arithmetic remains exact.
"""
from collections import Counter
from functools import lru_cache
from itertools import combinations, combinations_with_replacement
from math import prod
from pathlib import Path
import hashlib
import json
import sys
import time

import sympy as sp
from lattice_exact import (all_subspaces, binary_span, bits, bw32_basis,
    e8_basis, integral, assert_even_unimodular)

ROOT = Path(__file__).resolve().parents[1]


def reduced(vectors):
    piv = {}
    for value in vectors:
        x = int(value)
        while x:
            bit = x & -x
            if bit in piv:
                x ^= piv[bit]
            else:
                piv[bit] = x
                break
    for bit in sorted(piv, reverse=True):
        for earlier in sorted(piv):
            if earlier < bit and piv[earlier] & bit:
                piv[earlier] ^= piv[bit]
    return tuple(piv[bit] for bit in sorted(piv))


def kernel(rows, n):
    rows = reduced(rows)
    pivots = {row & -row for row in rows}
    answer = []
    for j in range(n):
        if 1 << j in pivots:
            continue
        v = 1 << j
        for row in rows:
            if row >> j & 1:
                v |= row & -row
        answer.append(v)
    assert all((v & row).bit_count() % 2 == 0 for v in answer for row in rows)
    return tuple(answer)


def small_spaces(n, d):
    # Least pivots, free entries to the right: independent of the producer.
    for ps in combinations(range(n), d):
        free = [(i, j) for i, p in enumerate(ps) for j in range(p+1, n) if j not in ps]
        rows = [1 << p for p in ps]
        old_gray = 0
        yield tuple(rows)
        for t in range(1, 1 << len(free)):
            gray = t ^ (t >> 1)
            changed = gray ^ old_gray
            i, j = free[changed.bit_length()-1]
            rows[i] ^= 1 << j
            yield tuple(rows)
            old_gray = gray


def choose_q(n, k):
    return prod(2**(n-i)-1 for i in range(k)) // prod(2**(k-i)-1 for i in range(k))


def exact_quadratic_audit():
    count = 0
    for n in range(4):
        oldspaces = [(len(U), binary_span(U)) for U in all_subspaces(n)]
        newspaces = [(len(U), binary_span(U)) for U in all_subspaces(n+2)]
        pairs = list(combinations(range(n), 2))
        for coeff in range(1 << (n+len(pairs))):
            def q(x):
                result = (coeff & ((1 << n)-1) & x).bit_count() % 2
                for h, (i, j) in enumerate(pairs):
                    result ^= ((coeff >> (n+h)) & (x >> i) & (x >> j) & 1)
                return result
            vals = [q(x) for x in range(1 << n)]
            augmented = [vals[x & ((1 << n)-1)] ^ ((x >> n) & (x >> (n+1)) & 1)
                         for x in range(1 << (n+2))]
            w = max(d for d, words in oldspaces if all(vals[x] == 0 for x in words))
            neww = max(d for d, words in newspaces if all(augmented[x] == 0 for x in words))
            assert neww == w+1
            count += 1
    assert count == 75
    return count


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    started = time.monotonic()
    data = json.loads((ROOT/"results/round5_minimal_search.json").read_text())
    B = bw32_basis()
    G = B.T*B/8
    assert B == sp.Matrix(data["basis"]) and G == sp.Matrix(data["gram"])
    assert_even_unimodular(G)
    Bi = B.inv()
    mons = [()] + [(i,) for i in range(5)] + list(combinations(range(3), 2))
    assert [list(m) for m in mons] == data["monomials"]
    sign_generators = [sum(int(all(x >> j & 1 for j in m)) << x for x in range(32)) for m in mons]
    group_rows = []
    linear_matrix = None
    for word in range(512):
        sign = 0
        for i, gen in enumerate(sign_generators):
            if word >> i & 1:
                sign ^= gen
        # Rational matrix multiplication, rather than producer's scaled int64.
        S = Bi * sp.Matrix(32, 32, lambda i, j: (-1 if sign >> i & 1 else 1)*B[i, j])
        assert integral(S)
        rows = [sum((int(S[i, j]) % 2 ^ int(i == j)) << j for j in range(32)) for i in range(32)]
        group_rows.append(reduced(rows))
        if word == 2:
            linear_matrix = S
    # The coordinate substitutions generate GL(5,2), preserving the full lattice.
    gl_generators = []
    for j in range(4):
        gl_generators.append([x ^ ((((x >> j) ^ (x >> (j+1))) & 1) << j)
                             ^ ((((x >> j) ^ (x >> (j+1))) & 1) << (j+1)) for x in range(32)])
    gl_generators.append([x ^ ((x >> 1 & 1) << 0) for x in range(32)])
    for perm in gl_generators:
        P = sp.zeros(32)
        for i, j in enumerate(perm):
            P[j, i] = 1
        S = Bi*P*B
        assert integral(S) and S.T*G*S == G

    @lru_cache(maxsize=200000)
    def append(current, word):
        return reduced((*current, *group_rows[word]))

    counts, upper_counts, reasons = Counter(), Counter(), Counter()
    exceptions = []
    for b in range(6):
        counts[b] = choose_q(9, b)
        upper_counts[16+b if b < 5 else 20] += counts[b]
        reasons["uniform toral bound" if b < 5 else "maximal-toral theorem"] += counts[b]
    enumerated = 0
    for codim in range(4):
        b = 9-codim
        for orthogonal in small_spaces(9, codim):
            image_basis = kernel(orthogonal, 9)
            assert len(image_basis) == b
            rows = ()
            for word in image_basis:
                rows = append(rows, word)
            dim_f = 32-len(rows)
            upper = b+min(15, dim_f)
            reason = "fixed dimension"
            if upper > 20:
                assert b == 6 and set(binary_span(image_basis)) == set(range(64))
                F = kernel(rows, 32)
                V = sp.Matrix.hstack(*(bits(x, 32) for x in F))
                Q = V.T*G*V
                assert all(Q[i, i] % 4 == 0 for i in range(16))
                assert all(x % 2 == 0 for x in Q)
                W = (sp.eye(32)+linear_matrix)*V/2
                assert integral(W)
                polar = W.T*G*W
                prows = [sum((int(polar[i, j]) % 2) << j for j in range(16)) for i in range(16)]
                prank = len(reduced(prows))
                assert prank == 8
                upper = b+len(F)-prank//2
                assert upper == 18
                exceptions.append({"image_basis": list(image_basis), "fixed_dimension": len(F),
                    "polar_rank": prank, "upper_rank": upper})
                reason = "mixed polar forms"
            assert upper <= 20
            upper_counts[upper] += 1
            counts[b] += 1
            reasons[reason] += 1
            enumerated += 1
            if enumerated % 200000 == 0:
                print("Independently verified", enumerated, "images", flush=True)
        assert counts[b] == choose_q(9, b)
    assert len(exceptions) == 1 and enumerated == data["subspaces_enumerated"] == 831982
    assert sum(counts.values()) == data["subspaces_covered"] == 8283458
    assert dict(counts) == {int(k): v for k, v in data["image_rank_counts"].items()}
    assert dict(upper_counts) == {int(k): v for k, v in data["upper_rank_counts"].items()}
    assert dict(reasons) == data["exclusion_reasons"] and data["not_excluded"] == 0

    qchecks = exact_quadratic_audit()
    ranks = [n for n in range(1, 33) if n % 8 in (1, 7)]
    patterns = [list(p) for p in combinations_with_replacement(ranks, 6) if sum(p) == 32]
    assert patterns == [[1, 1, 1, 7, 7, 15], [1, 1, 7, 7, 7, 9]]
    assert all(p.count(1) >= 2 for p in patterns)
    E = e8_basis()
    J = E.T*E
    alpha = sp.eye(8)[:, 1]
    phase = sp.Matrix([int(x) % 2 for x in J*alpha])
    one = 2*(phase.T*J.inv()*phase)[0]
    assert one % 8 == 4 and (2*one) % 8 == 0
    assert (alpha.T*J*alpha)[0] == 2
    manifest = json.loads((ROOT/"results/round5_inputs.json").read_text())
    for record in manifest["records"]:
        assert hashlib.sha256((ROOT/record["archive"]).read_bytes()).hexdigest() == record["sha256"]
    names = ["round5_minimal_search.json", "round5_inputs.json"]
    result = {"status": "passed", "python": sys.executable,
        "subspaces_covered": 8283458, "subspaces_independently_enumerated": enumerated,
        "enumeration_method": "orthogonal complements; least-pivot Gray-code RREF",
        "upper_rank_counts": dict(sorted(upper_counts.items())),
        "mixed_polar_exceptions": exceptions, "not_excluded": 0,
        "exact_rational_image_matrices_checked": 512,
        "GL5_generators_checked": 5, "conjugate_ambient_spaces": choose_q(5, 3),
        "hyperbolic_absorption_small_form_checks": qchecks,
        "rank32_determinant_two_patterns": patterns,
        "factor_anomaly_cancellation_checked": True,
        "inherited_low_charge_reports_hashed": len(manifest["records"]),
        "proved_range": "d<=3, retaining the inherited charge-at-most-24 lattice theorems",
        "universal_Statement_L": "OPEN; no KILL; no unrestricted rank-32 exhaustion",
        "elapsed_seconds": round(time.monotonic()-started, 3),
        "result_sha256": {name: hashlib.sha256((ROOT/"results"/name).read_bytes()).hexdigest() for name in names}}
    (ROOT/"results/round5_verification.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({k: v for k, v in result.items() if k != "result_sha256"}, indent=2), flush=True)


if __name__ == "__main__":
    main()
