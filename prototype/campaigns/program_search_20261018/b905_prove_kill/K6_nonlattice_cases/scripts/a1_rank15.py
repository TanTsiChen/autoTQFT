"""A verified rank-15 inner action for BLS No. 5, not a rank-16 KILL.

Inn(V) = SU(2)^16 / RM(2,4), where central signs are binary words.
The construction is explicit in Q8^16 / RM(2,4). All 32768 elements
are checked. BLS Table 5's uniqueness identifies the orbit lattice.
"""
from collections import Counter
import json
from pathlib import Path
from sympy import Matrix
from sympy.matrices.normalforms import hermite_normal_form
from check_bounds import quadratic_witt, rank, span

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
N = 16
FULL = (1 << N) - 1
RM1 = [FULL] + [sum(((x >> i) & 1) << x for x in range(N)) for i in range(4)]
RM2 = RM1 + [RM1[i + 1] & RM1[j + 1] for i in range(4) for j in range(i)]


def echelon(vectors):
    rows = {}
    for x in vectors:
        while x:
            p = x.bit_length() - 1
            if p in rows:
                x ^= rows[p]
            else:
                rows[p] = x
                break
    return sorted(rows.items(), reverse=True)


C = echelon(RM2)


def reduce_center(x):
    for p, row in C:
        if (x >> p) & 1:
            x ^= row
    return x


def mul(x, y):
    a, b, c = x
    d, e, f = y
    return (a ^ d, b ^ e,
            reduce_center(c ^ f ^ (a & d) ^ (b & e) ^ (b & d)))


def main():
    assert rank(RM1) == 5 and rank(RM2) == 11
    assert all((a & b).bit_count() % 2 == 0 for a in RM1 for b in RM2)
    assert Counter(x.bit_count() for x in span(RM1)) == {0: 1, 8: 30, 16: 1}
    center_positions = [0, 1, 2, 4, 8]
    generators = [(a, 0, 0) for a in RM1] + [(0, a, 0) for a in RM1]
    generators += [(0, 0, reduce_center(1 << i)) for i in center_positions]
    assert rank([g[2] for g in generators[-5:]]) == 5
    identity = (0, 0, 0)
    for a in generators:
        assert mul(a, a) == identity
        for b in generators:
            assert mul(a, b) == mul(b, a)
    elements = [identity]
    for g in generators:
        elements += [mul(x, g) for x in elements]
    assert len(set(elements)) == len(elements) == 2 ** 15
    support_weights = Counter()
    for x in elements:
        assert mul(x, x) == identity
        w = (x[0] | x[1]).bit_count()
        assert w % 4 == 0
        support_weights[w] += 1
    # L = {x in Z^16 : x mod 2 lies in RM(2,4)} is the cocharacter lattice.
    cols = [[2 * (i == j) for i in range(N)] for j in range(N)]
    cols += [[(x >> i) & 1 for i in range(N)] for x in RM2]
    basis = hermite_normal_form(Matrix(cols).T)
    gram = basis.T * basis
    assert int(gram.det()) == 2 ** 10
    torus = quadratic_witt([[int(x) for x in row] for row in gram.tolist()])
    assert torus["witt_index"] == 13
    result = dict(status="VERIFIED RANK 15 WITNESS; full upper bound is in continuation_bounds.json", number=5,
                  group="Q8^16 / RM(2,4)", rm1_basis=RM1, central_kernel_basis=RM2,
                  central_quotient_positions=center_positions, generators=generators,
                  checked_elements=len(elements), faithful_rank=15,
                  support_weight_histogram=dict(sorted(support_weights.items())),
                  anomaly_formula="support_weight / 2 mod 2; central signs do not change it",
                  torus_gram=gram.tolist(), toral_anomaly_free_rank=torus,
                  source="BLS Proposition 3.12; Section 5.1; Tables 5 and 6, No. 5")
    # Convert SymPy integers before JSON serialization.
    result["torus_gram"] = [[int(x) for x in row] for row in gram.tolist()]
    (OUT / "a1_rank15.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in
                      ("status", "checked_elements", "faithful_rank", "support_weight_histogram",
                       "toral_anomaly_free_rank")}, indent=2))


if __name__ == "__main__":
    main()
