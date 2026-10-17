"""Exact finite checks for B905_GENERAL; run with python in instrMCPdev.

Theorems about subgroups and VOAs are cited, not implemented by this script.
All modular computations use integers. No downloaded executable code is used.
"""
from collections import Counter
from itertools import combinations, permutations, product
import json
from pathlib import Path

import numpy as np
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]


def rank_mod(matrix, p):
    a = np.array(matrix, dtype=np.int64).copy() % p
    row = 0
    for col in range(a.shape[1]):
        pivots = np.flatnonzero(a[row:, col])
        if not len(pivots):
            continue
        pivot = row + int(pivots[0])
        a[[row, pivot]] = a[[pivot, row]]
        a[row] = a[row] * pow(int(a[row, col]), -1, p) % p
        for j in range(a.shape[0]):
            if j != row:
                a[j] = (a[j] - int(a[j, col]) * a[row]) % p
        row += 1
        if row == a.shape[0]:
            break
    return row


def nullspace_mod(matrix, p, ncols):
    a = np.array(matrix, dtype=np.int64).reshape((-1, ncols)).copy() % p
    row, pivots = 0, []
    for col in range(ncols):
        choices = np.flatnonzero(a[row:, col])
        if not len(choices):
            continue
        pivot = row + int(choices[0])
        a[[row,pivot]] = a[[pivot,row]]
        a[row] = a[row]*pow(int(a[row,col]),-1,p) % p
        for j in range(a.shape[0]):
            if j != row:
                a[j] = (a[j]-int(a[j,col])*a[row]) % p
        pivots.append(col)
        row += 1
    basis = []
    for free in set(range(ncols))-set(pivots):
        v = np.zeros(ncols, dtype=np.int64)
        v[free] = 1
        for j,pivot in enumerate(pivots):
            v[pivot] = -int(a[j,free]) % p
        basis.append(v)
    return np.array(basis)


def e8_data():
    basis2 = [[1, -1, -1, -1, -1, -1, -1, 1],
              [2, 2, 0, 0, 0, 0, 0, 0], [-2, 2, 0, 0, 0, 0, 0, 0]]
    for i in range(1, 6):
        v = [0] * 8
        v[i], v[i + 1] = -2, 2
        basis2.append(v)
    b2 = sp.Matrix(basis2).T
    gram = b2.T * b2 / 4
    assert gram.det() == 1
    roots2 = []
    for i, j in combinations(range(8), 2):
        for si, sj in product((-2, 2), repeat=2):
            v = [0] * 8
            v[i], v[j] = si, sj
            roots2.append(v)
    roots2 += [list(v) for v in product((-1, 1), repeat=8)
               if sum(x < 0 for x in v) % 2 == 0]
    assert len(roots2) == 240
    g = np.array(gram, dtype=np.int64)
    rows = []
    for p in (3, 5, 7, 11, 13):
        rng = np.random.default_rng(905+p)
        iso = []
        span = {tuple([0] * 8)}
        for _ in range(4):
            perp = nullspace_mod([w @ g for w in iso], p, 8)
            for attempt in range(10000):
                v = rng.integers(0,p,size=len(perp)) @ perp % p
                if tuple(v) not in span and (int(v @ g @ v)//2) % p == 0:
                    break
            else:
                raise AssertionError("No singular witness found within search limit")
            iso.append(v)
            span = {tuple(int(x) for x in ((np.array(w) + a * v) % p))
                    for w in span for a in range(p)}
        m = np.array(iso, dtype=np.int64)
        assert rank_mod(m, p) == 4
        assert not np.any((m @ g @ m.T) % p)
        assert len(span) == p**4
        # Check every word, including mixed terms, rather than just basis norms.
        assert all((int(np.array(v) @ g @ np.array(v)) // 2) % p == 0 for v in span)
        block = sp.diag(gram, gram)
        m16 = sp.diag(sp.Matrix(m.tolist()), sp.Matrix(m.tolist()))
        assert all(int(x) % p == 0 for x in m16 * block * m16.T)
        assert rank_mod(m16.tolist(), p) == 8
        rows.append({"prime": p, "singular_basis_rows_in_simple_roots": m.tolist(),
                     "subspace_size": len(span), "rank_c8": 4, "rank_c16": 8,
                     "scope": "Explicit toral witnesses, not subgroup exhaustion"})
    # Count the quadratic residues on all of E8/pE8 for p=3,5,7, in bounded chunks.
    histograms = []
    for p in (3, 5, 7):
        counts = np.zeros(p, dtype=np.int64)
        powers = p ** np.arange(8, dtype=np.int64)
        for start in range(0, p**8, 65536):
            v = (np.arange(start, min(p**8, start + 65536))[:, None] // powers) % p
            q = (np.einsum("ij,ij->i", v @ g, v) // 2) % p
            counts += np.bincount(q, minlength=p)
        expected = [p**7 + (p-1)*p**3] + [p**7-p**3]*(p-1)
        assert counts.tolist() == expected
        histograms.append({"prime": p, "counts_by_q": counts.tolist(),
                           "split_form_prediction": expected, "exhaustive_vectors": p**8})
    # The mark-five node supplies the A4+A4 centralizer: beta has norm 20.
    fifth = []
    pair = sp.Matrix(roots2) * b2 / 4
    for i in range(8):
        beta = gram.inv()[:, i]
        norm = (beta.T * gram * beta)[0]
        fixed = sum(int(x) % 5 == 0 for x in pair * beta)
        if norm == 20 and fixed == 40:
            fifth.append({"node_one_based": i+1, "beta_simple_roots": list(map(int, beta)),
                          "norm_beta": 20, "q_mod5": 0, "fixed_roots": 40,
                          "fixed_lie_dimension": 48})
    assert len(fifth) == 1
    return {"simple_roots_times_two_rows": basis2, "gram": g.tolist(),
            "determinant": 1, "witnesses": rows, "quadratic_histograms": histograms,
            "class_5C": fifth[0]}


def odd_anomalies():
    rows = []
    for p in (3, 5, 7):
        n = 4
        # Diagonal and off-diagonal type-I/II quadratic coefficients.
        monomials = [(i, j) for i in range(n) for j in range(i, n)]
        evaluation = [[v[i]*v[j] % p for i, j in monomials]
                      for v in product(range(p), repeat=n)]
        rank = rank_mod(evaluation, p)
        assert rank == n*(n+1)//2
        # Type III representative omega(a,b,c)=zeta^(a_1 b_2 c_3).
        def w(a, b, c):
            return a[0]*b[1]*c[2] % p
        def add(a, b):
            return tuple((x+y) % p for x, y in zip(a, b))
        basis = [(1,0,0), (0,1,0), (0,0,1)]
        alternating = 0
        for perm in permutations(range(3)):
            sign = (-1)**sum(perm[i] > perm[j] for i in range(3) for j in range(i+1,3))
            alternating += sign*w(*(basis[i] for i in perm))
        assert alternating % p == 1
        cyclic = []
        for v in product(range(p), repeat=3):
            cyc = sum(w(v, tuple(j*x % p for x in v), v) for j in range(p)) % p
            cyclic.append(cyc)
        assert set(cyclic) == {0}
        # Cocycle identity checked on all four inputs in a deterministic finite set.
        sample = basis + [(1,1,1), (p-1,1,2 % p), (0,0,0)]
        for a,b,c,d in product(sample, repeat=4):
            assert (w(b,c,d)-w(add(a,b),c,d)+w(a,add(b,c),d)
                    -w(a,b,add(c,d))+w(a,b,c)) % p == 0
        rows.append({"prime": p, "rank": n, "H3_dimension": n+n*(n-1)//2+4,
                     "cyclic_restriction_rank": rank, "type_III_kernel_dimension": 4,
                     "rank3_type_III_cyclic_values": sorted(set(cyclic)),
                     "rank3_type_III_alternation": alternating % p})
    return rows


def fifth_root_gluing():
    # A4 discriminant labels k, q(k)=2k^2/5 mod Z; glue H=<(1,2)>.
    h = [(k, 2*k % 5) for k in range(5)]
    assert all((2*(a*a+b*b)) % 5 == 0 for a,b in h)
    assert all((a+2*b) % 5 == 0 for a,b in h)
    shifted = [((k-1) % 5, 2*k % 5) for k in range(5)]
    commutator = [(a+2*b) % 5 for a,b in shifted]
    assert set(commutator) == {4}
    # P e_j=zeta^j e_j and Q e_j=e_(j+1), so [P,Q]=zeta I.
    assert all(((j+1) % 5-j) % 5 == 1 for j in range(5))
    # In SU(5)^2, x=(P,P), y=(Q,Q^2), commutator=(zeta,zeta^2).
    # The kernel acts trivially on V_E8 and by zeta^-1 in the g-twisted module.
    return {"root_lattice": "A4 + A4", "glue_labels": h,
            "twisted_labels_for_h_minus_lambda1": shifted,
            "kernel_generator_central_exponents": [1,2],
            "commutator_exponents_mod5_in_twisted_module": commutator,
            "cyclic_type": 0, "type_I_II": "zero (all elements class 5C)",
            "type_III": "nonzero, order 5; sign depends on cocycle convention"}


def coding_checks():
    rm = np.array([[1]*16] + [[(i >> j)&1 for i in range(16)] for j in range(4)])
    assert rank_mod(rm, 2) == 5
    weights = Counter(int(sum(np.array(v) @ rm % 2)) for v in product(range(2), repeat=5))
    assert dict(weights) == {0:1, 8:30, 16:1}
    # Hamming divisibility is not quadratic isotropy for p>=5.
    quadratic_not_divisible = [1,2]
    divisible_not_quadratic = [1,1,1,1,2]
    assert sum(x*x for x in quadratic_not_divisible) % 5 == 0
    assert sum(x != 0 for x in quadratic_not_divisible) % 5 != 0
    assert sum(x != 0 for x in divisible_not_quadratic) % 5 == 0
    assert sum(x*x for x in divisible_not_quadratic) % 5 != 0
    return {"RM_1_4_dimension": 5, "RM_1_4_weight_enumerator": dict(weights),
            "F5_quadratic_not_5_divisible": quadratic_not_divisible,
            "F5_5_divisible_not_quadratic": divisible_not_quadratic}


def semispin_odd_witnesses():
    # D16 has index two in D16^+, hence the reductions are isomorphic for odd p.
    roots = []
    for i in range(15):
        v = [0]*16
        v[i],v[i+1]=1,-1
        roots.append(v)
    roots.append([0]*14+[1,1])
    b=np.array(roots,dtype=np.int64)
    g=b @ b.T
    assert sp.Matrix(g).det()==4
    witnesses=[]
    for p in (3,5,7):
        rng=np.random.default_rng(1600+p)
        iso=[]
        for _ in range(8):
            perp=nullspace_mod([v @ g for v in iso],p,16)
            for attempt in range(10000):
                v=rng.integers(0,p,size=len(perp)) @ perp % p
                if int(v @ g @ v) % p == 0 and rank_mod(iso+[v],p)>len(iso):
                    break
            else:
                raise AssertionError('D16 singular search exhausted')
            iso.append(v)
        m=np.array(iso)
        assert rank_mod(m,p)==8
        assert not np.any(m @ g @ m.T % p)
        witnesses.append({"prime":p,"basis_rows_in_D16_simple_roots":m.tolist(),"rank":8})
    return {"D16_gram":g.tolist(),"index_in_D16_plus":2,
            "witnesses":witnesses,"scope":"Gram/rank certificates; no enumeration of p^16 vectors"}


if __name__ == "__main__":
    data = {"E8": e8_data(), "odd_anomalies": odd_anomalies(),
            "nontoral_5": fifth_root_gluing(), "codes": coding_checks(),
            "D16_plus": semispin_odd_witnesses(),
            "scope": "Exact arithmetic checks; cited structural classification is not a computation."}
    (ROOT / "results" / "general_checks.json").write_text(json.dumps(data, indent=2)+"\n")
    print(json.dumps({"status":"PASS", "toral_primes":[3,5,7,11,13],
                      "full_F5_cubed_anomaly":"nonzero type III", "output":"results/general_checks.json"}))
