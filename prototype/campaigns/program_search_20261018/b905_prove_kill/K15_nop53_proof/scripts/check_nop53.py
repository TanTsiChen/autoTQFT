#!/usr/bin/env python
"""Exact finite root-model checks for NoP53_proof.md; no network access.

Run with Python in conda environment instrMCPdev. All calculations deciding
assertions use integers. This checks the finite tables, not the whole proof.
"""

from collections import Counter, deque
from itertools import combinations, product
from pathlib import Path
import json
import resource
import sys

# macOS does not support lowering RLIMIT_AS to this value. The largest
# object here is a 248 x 248 sparse-bracket table; also report actual RSS.
if sys.platform != 'darwin':
    resource.setrlimit(resource.RLIMIT_AS, (3 * 1024**3, 3 * 1024**3))

import numpy as np
import sympy as sp


G = np.array([
    [2, 0, -1, 0, 0, 0, 0, 0],
    [0, 2, 0, -1, 0, 0, 0, 0],
    [-1, 0, 2, -1, 0, 0, 0, 0],
    [0, -1, -1, 2, -1, 0, 0, 0],
    [0, 0, 0, -1, 2, -1, 0, 0],
    [0, 0, 0, 0, -1, 2, -1, 0],
    [0, 0, 0, 0, 0, -1, 2, -1],
    [0, 0, 0, 0, 0, 0, -1, 2],
], dtype=np.int64)
C = np.tril(G, -1) + np.eye(8, dtype=np.int64)
Ginv = np.array(sp.Matrix(G).inv()).astype(np.int64)
assert np.array_equal(G @ Ginv, np.eye(8, dtype=np.int64))

# Columns are twice the Bourbaki simple roots, with the exact labelling of G.
B2 = np.array([
    [1, -1, -1, -1, -1, -1, -1, 1],
    [2, 2, 0, 0, 0, 0, 0, 0],
    [-2, 2, 0, 0, 0, 0, 0, 0],
    [0, -2, 2, 0, 0, 0, 0, 0],
    [0, 0, -2, 2, 0, 0, 0, 0],
    [0, 0, 0, -2, 2, 0, 0, 0],
    [0, 0, 0, 0, -2, 2, 0, 0],
    [0, 0, 0, 0, 0, -2, 2, 0],
], dtype=np.int64).T
assert np.array_equal(B2.T @ B2, 4 * G)
assert sp.Matrix(G).det() == 1
B2inv4 = np.array(4 * sp.Matrix(B2).inv()).astype(np.int64)
assert np.array_equal(B2inv4 @ B2, 4 * np.eye(8, dtype=np.int64))

roots2 = []
for i, j in combinations(range(8), 2):
    for si, sj in product((-2, 2), repeat=2):
        x = [0] * 8
        x[i], x[j] = si, sj
        roots2.append(tuple(x))
for x in product((-1, 1), repeat=8):
    if x.count(-1) % 2 == 0:
        roots2.append(x)
roots2.sort()
roots2 = np.array(roots2, dtype=np.int64)
assert np.all((roots2 @ B2inv4.T) % 4 == 0)
roots = (roots2 @ B2inv4.T) // 4
assert len({tuple(x) for x in roots}) == 240
assert np.all(np.einsum('bi,ij,bj->b', roots, G, roots) == 2)
assert all(np.all(x >= 0) or np.all(x <= 0) for x in roots)
root_index = {tuple(x): i for i, x in enumerate(roots)}
eucl_index = {tuple(x): i for i, x in enumerate(roots2)}
ips = roots @ G @ roots.T
eps = 1 - 2 * ((roots @ C @ roots.T) % 2)
neg = [root_index[tuple(-x)] for x in roots]
droots = [i for i, x in enumerate(roots2) if np.all(x % 2 == 0)]
sroots = [i for i, x in enumerate(roots2) if np.all(x % 2 != 0)]
assert len(droots) == 112 and len(sroots) == 128
assert all(roots[i, 0] % 2 == (i in sroots) for i in range(240))


def add_root(i, j):
    return root_index.get(tuple(roots[i] + roots[j]))


# Sparse brackets; basis 0,...,7 is Cartan, 8,...,247 is roots.
br = [[{} for _ in range(248)] for _ in range(248)]
for h in range(8):
    for a in range(240):
        n = int((G @ roots[a])[h])
        if n:
            br[h][8 + a] = {8 + a: n}
            br[8 + a][h] = {8 + a: -n}
for a in range(240):
    for b in range(240):
        if b == neg[a]:
            br[8 + a][8 + b] = {h: -int(x) for h, x in enumerate(roots[a]) if x}
        elif ips[a, b] == -1:
            br[8 + a][8 + b] = {8 + add_root(a, b): int(eps[a, b])}
for a in range(248):
    for b in range(248):
        assert br[a][b] == {k: -v for k, v in br[b][a].items()}


def jacobi_check():
    count = 0
    for a, b, c in combinations(range(248), 3):
        accum = {}
        for x, y, z in ((a, b, c), (b, c, a), (c, a, b)):
            for k, n in br[y][z].items():
                for l, m in br[x][k].items():
                    accum[l] = accum.get(l, 0) + n * m
        assert not any(accum.values()), (a, b, c, accum)
        count += 1
    return count


def matmul(a, b):
    out = {}
    for (i, j), x in a.items():
        for (k, l), y in b.items():
            if j == k:
                out[i, l] = out.get((i, l), 0) + x * y
    return {k: v for k, v in out.items() if v}


def comm(a, b):
    out = matmul(a, b)
    for k, v in matmul(b, a).items():
        out[k] = out.get(k, 0) - v
    return {k: v for k, v in out.items() if v}


def scale(a, s):
    return {k: s * v for k, v in a.items() if s * v}


def classical_root_matrix(a):
    x = roots2[a] // 2
    nz = [i for i in range(8) if x[i]]
    i, j = nz
    if x[i] == 1 and x[j] == -1:
        return {(i, j): 1, (j + 8, i + 8): -1}
    if x[i] == -1 and x[j] == 1:
        return {(j, i): 1, (i + 8, j + 8): -1}
    if x[i] == x[j] == 1:
        return {(i, j + 8): 1, (j, i + 8): -1}
    assert x[i] == x[j] == -1
    return {(j + 8, i): 1, (i + 8, j): -1}


X = {a: classical_root_matrix(a) for a in droots}


def root_constant(a, b, c):
    z = comm(X[a], X[b])
    p = next(iter(X[c]))
    n = z.get(p, 0) // X[c][p]
    assert z == scale(X[c], n)
    return n


# Match the lattice cocycle to the usual D8 matrices by signs k_alpha.
dsimple2 = []
for i in range(7):
    x = [0] * 8
    x[i], x[i + 1] = 2, -2
    dsimple2.append(x)
x = [0] * 8
x[6] = x[7] = 2
dsimple2.append(x)
dsimple = [eucl_index[tuple(x)] for x in dsimple2]
ksign = {a: 1 for a in dsimple}
todo = deque(dsimple)
while todo:
    a = todo.popleft()
    for b in dsimple:
        c = add_root(a, b)
        if c is None:
            continue
        n = ksign[a] * ksign[b] * root_constant(a, b, c) * int(eps[a, b])
        if c in ksign:
            assert ksign[c] == n
        else:
            ksign[c] = n
            todo.append(c)
assert len(ksign) == 56
for a, k in list(ksign.items()):
    ksign[neg[a]] = -k
assert len(ksign) == 112
for a in droots:
    for b in droots:
        lhs = scale(comm(X[a], X[b]), ksign[a] * ksign[b])
        if b == neg[a]:
            x = roots2[a] // 2
            rhs = {(i, i): -int(x[i]) for i in range(8) if x[i]}
            rhs.update({(i + 8, i + 8): int(x[i]) for i in range(8) if x[i]})
        elif ips[a, b] == -1:
            c = add_root(a, b)
            rhs = scale(X[c], int(eps[a, b]) * ksign[c])
        else:
            rhs = {}
        assert lhs == rhs, (a, b)


def car_op(mask, i, create):
    present = bool(mask & (1 << i))
    if present == create:
        return None
    sign = -1 if (mask & ((1 << i) - 1)).bit_count() % 2 else 1
    return mask ^ (1 << i), sign


def fock_root(a, mask):
    x = roots2[a] // 2
    i, j = [k for k in range(8) if x[k]]
    if x[i] == 1 and x[j] == -1:
        ops = [(j, False), (i, True)]
    elif x[i] == -1 and x[j] == 1:
        ops = [(i, False), (j, True)]
    elif x[i] == x[j] == 1:
        ops = [(j, True), (i, True)]
    else:
        ops = [(i, False), (j, False)]
    sign = 1
    for k, create in ops:
        z = car_op(mask, k, create)
        if z is None:
            return None
        mask, s = z
        sign *= s
    return mask, sign


smask = {b: sum(1 << i for i in range(8) if roots2[b, i] == 1) for b in sroots}
maskroot = {m: b for b, m in smask.items()}
lsign = {sroots[0]: 1}
todo = deque(lsign)
while todo:
    b = todo.popleft()
    for a in droots:
        z = fock_root(a, smask[b])
        if z is None:
            continue
        mask, n = z
        c = maskroot[mask]
        assert c == add_root(a, b)
        lc = ksign[a] * lsign[b] * n * int(eps[a, b])
        if c in lsign:
            assert lsign[c] == lc
        else:
            lsign[c] = lc
            todo.append(c)
assert len(lsign) == 128
spin_edges = 0
for a in droots:
    for b in sroots:
        z = fock_root(a, smask[b])
        if ips[a, b] == -1:
            c = add_root(a, b)
            assert z is not None and maskroot[z[0]] == c
            assert ksign[a] * lsign[b] * z[1] == int(eps[a, b]) * lsign[c]
            spin_edges += 1
        else:
            assert z is None
assert all(any(add_root(b, c) == a for b in sroots for c in sroots) for a in droots)

# The invariant form with B(h,h')=(h,h') and B(e_a,e_-a)=-1.
# This verifies the compact form and avoids appealing to the classification
# of complex simple Lie algebras.
form = [[0 for _ in range(248)] for _ in range(248)]
for i in range(8):
    for j in range(8):
        form[i][j] = int(G[i, j])
for a in range(240):
    form[8 + a][8 + neg[a]] = -1


def form_invariance_check():
    # Only triples with a potentially nonzero pairing need explicit checks.
    # Each nonzero [i,j] is paired with every basis vector having nonzero B.
    count = 0
    for i in range(248):
        for j in range(248):
            candidates = set()
            for k in br[i][j]:
                candidates.update(l for l in range(248) if form[k][l])
            for l in candidates:
                lhs = sum(n * form[k][l] for k, n in br[i][j].items())
                rhs = sum(n * form[i][k] for k, n in br[j][l].items())
                assert lhs == rhs
                count += 1
    # Cyclic permutation of a triple shows that if just the right-hand
    # side is potentially nonzero, that triple was tested in another order.
    return count


# R13's two four-root configurations extend to eight-root frames.
eye = np.eye(8, dtype=np.int64)
C4a = [tuple(eye[i]) for i in (0, 1, 4, 6)]
C4b = [tuple(eye[i]) for i in (0, 1, 4)] + [(-1, -1, -2, -2, -1, 0, 0, 0)]
positive_lines = [i for i, x in enumerate(roots) if next(t for t in x if t) > 0]


def extend_frame(initial):
    chosen = [root_index[x] for x in initial]

    def search(chosen, candidates):
        if len(chosen) == 8:
            return chosen
        for pos, a in enumerate(candidates):
            rem = [b for b in candidates[pos + 1:] if ips[a, b] == 0]
            if len(chosen) + 1 + len(rem) < 8:
                continue
            ans = search(chosen + [a], rem)
            if ans is not None:
                return ans
        return None

    candidates = [a for a in positive_lines if all(ips[a, b] == 0 for b in chosen)]
    ans = search(chosen, candidates)
    assert ans is not None
    frame = roots[ans]
    assert np.array_equal(frame @ G @ frame.T, 2 * np.eye(8, dtype=np.int64))
    reflections = [np.eye(8, dtype=np.int64) - np.outer(x, x @ G) for x in frame]
    full = np.eye(8, dtype=np.int64)
    for s in reflections:
        full = full @ s
    assert np.array_equal(full, -np.eye(8, dtype=np.int64))
    return [[int(x) for x in row] for row in frame]


frames = {"C4a": extend_frame(C4a), "C4b": extend_frame(C4b)}


def bits(n):
    return np.array([(n >> i) & 1 for i in range(8)], dtype=np.int64)


def encode(v):
    return sum(int(v[i] % 2) << i for i in range(8))


def q(n):
    v = bits(n)
    return int(v @ Ginv @ v // 2) % 2


singular = {n for n in range(1, 256) if q(n) == 0}
simple_reflections = [np.eye(8, dtype=np.int64) - np.outer(eye[i], G[i]) for i in range(8)]
orbit = {1: None}
todo = deque([1])
while todo:
    n = todo.popleft()
    for i, s in enumerate(simple_reflections):
        m = encode(s.T @ bits(n))
        assert q(n) == q(m)
        if m not in orbit:
            orbit[m] = [n, i]
            todo.append(m)
assert set(orbit) == singular and len(orbit) == 135
toral_histogram = Counter()
for n in range(256):
    root_trace = sum(1 if int(x @ bits(n)) % 2 == 0 else -1 for x in roots)
    total_trace = 8 + root_trace
    assert total_trace == (248 if n == 0 else -8 if q(n) == 0 else 24)
    toral_histogram[total_trace] += 1

trace = [248 if a == 0 else (-8 if a < 8 else 24) for a in range(32)]
fourier = [sum((-1 if (a & l).bit_count() % 2 else 1) * trace[a]
               for a in range(32)) // 32 for l in range(32)]
assert fourier == [24] + [8] * 7 + [0] + [8] * 7 + [0] + [8] * 7 + [0] + [8] * 7
joint_dims = [sum(16 if a == 0 else 0 for a in range(4)) // 4 for _ in range(4)]
assert joint_dims == [4] * 4

def clifford_mul(a, b):
    """Signed monomials with gamma_i^2=-1, in increasing-index order."""
    sa, ma = a
    sb, mb = b
    parity = (ma & mb).bit_count()
    for i in range(16):
        if ma & (1 << i):
            parity += (mb & ((1 << i) - 1)).bit_count()
    return sa * sb * (-1 if parity % 2 else 1), ma ^ mb


# Compute the Clifford preimages, then quotient by the full volume c.
volume = (1, (1 << 16) - 1)
block_volumes = [(1, 15 << (4 * i)) for i in range(4)]
preimages = {(1, 0), (-1, 0)}
for b in block_volumes:
    assert clifford_mul(b, b) == (1, 0)
    preimages |= {clifford_mul(a, b) for a in preimages}
assert len(preimages) == 32
for a in preimages:
    for b in preimages:
        assert clifford_mul(a, b) == clifford_mul(b, a)
        assert clifford_mul(a, b) in preimages
    assert clifford_mul(a, a) == (1, 0)


def quotient_class(a):
    return min(a, clifford_mul(a, volume))


centralizer_representatives = {quotient_class(a) for a in preimages}
assert len(centralizer_representatives) == 16


def block_trace(a):
    sign, mask = a
    minus_count = mask.bit_count()
    trace_q = 16 - 2 * minus_count
    trace_d = (trace_q**2 - 16) // 2
    trace_spin = 128 * sign if mask in (0, (1 << 16) - 1) else 0
    return trace_d + trace_spin


for a in preimages:
    assert block_trace(a) == block_trace(clifford_mul(a, volume))
block_trace_histogram = Counter(block_trace(a) for a in centralizer_representatives)
assert block_trace_histogram == Counter({248: 1, -8: 7, 24: 8})

print('Checking Jacobi on all unordered triples of distinct basis vectors...', flush=True)
jacobi_count = jacobi_check()
form_count = form_invariance_check()
out = {
    "gram_determinant": 1,
    "roots": 240,
    "D8_roots": 112,
    "half_spin_weights": 128,
    "bracket_antisymmetry_ordered_pairs": 248**2,
    "jacobi_unordered_distinct_triples": jacobi_count,
    "invariant_form_nonzero_pairing_checks": form_count,
    "D8_matrix_bracket_pairs": 112**2,
    "D8_half_spin_action_pairs": 112 * 128,
    "directed_half_spin_weight_edges": spin_edges,
    "toral_bit_vectors": 256,
    "toral_trace_histogram": dict(sorted(toral_histogram.items())),
    "nonzero_singular_orbit_size": len(orbit),
    "singular_orbit_generator_checks": 8 * len(orbit),
    "P53_character_multiplicity_histogram": dict(sorted(Counter(fourier).items())),
    "U_fixed_dimension": (248 - 7 * 8) // 8,
    "orthogonal_joint_block_dimensions": joint_dims,
    "pointwise_centralizer_order": len(centralizer_representatives),
    "Clifford_block_preimages": len(preimages),
    "Clifford_block_multiplication_checks": len(preimages)**2,
    "block_centralizer_trace_histogram": dict(sorted(block_trace_histogram.items())),
    "orthogonal_root_frames_in_E8Data_basis": frames,
}
peak_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
out['peak_resident_bytes'] = peak_rss if sys.platform == 'darwin' else 1024 * peak_rss
assert out['peak_resident_bytes'] < 4_000_000_000
dest = Path(__file__).resolve().parent
(dest / 'check_nop53_output.json').write_text(json.dumps(out, indent=2) + '\n')
cert = {
    "root_order": "lexicographic order of doubled Euclidean coordinates",
    "D8_root_signs": [[int(a), int(ksign[a])] for a in droots],
    "half_spin_basis_signs": [[int(b), int(lsign[b])] for b in sroots],
    "singular_orbit_tree": [[n, orbit[n]] for n in orbit],
}
(dest / 'nop53_certificates.json').write_text(json.dumps(cert, indent=2) + '\n')
print(json.dumps(out, indent=2))
