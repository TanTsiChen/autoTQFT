"""Independent checks of the closing A7 orbifold argument.

Uses original lattice coordinates for the index-two neighbor, explicit
Euclidean roots, direct theta coefficients, and 32x32 Clifford matrices.
Does not import the producer's glue/norm/Clifford/linear-algebra routines.
"""
import sys
sys.dont_write_bytecode = True
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import json
import os
import numpy as np
from sympy import Matrix, Rational, eye, zeros
from sympy.matrices.normalforms import hermite_normal_form

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT/"results"/name).read_text())


def coordinate_neighbor(cert):
    old = next(c for c in read("lattice_models.json")["cases"] if c["lattice"] == "A7^2D5^2")
    b = Matrix([[Rational(v) for v in row] for row in old["basis_in_root_coordinates"]])
    q = Matrix(old["gram"])
    # An explicit simple-root embedding in R^8 + R^8 + R^5 + R^5.
    root = zeros(24, 26)
    row = 0
    for offset, kind, n in ((0, "A", 7), (8, "A", 7), (16, "D", 5), (21, "D", 5)):
        for j in range(n):
            if kind == "D" and j == n-1:
                root[row, offset+n-2] = root[row, offset+n-1] = 1
            else:
                root[row, offset+j], root[row, offset+j+1] = 1, -1
            row += 1
    rootg = root*root.T
    assert b*rootg*b.T == q
    h = zeros(1, 26)
    h[0, 16] = h[0, 21] = 1
    h_root = h*root.T*rootg.inv()
    h_n = h_root*b.inv()
    assert h_n*q*h_n.T == Matrix([[2]])
    parity = [int(x) % 2 for x in 2*b*root*h.T]
    pivot = parity.index(1)
    m = eye(24)
    m[pivot, pivot] = 2
    for i in range(24):
        if i != pivot and parity[i]:
            m[i, pivot] = 1
    assert abs(m.det()) == 2
    assert all(x.q == 1 for x in m*q*h_n.T)
    rows = m.col_join(h_n)
    assert all((2*x).q == 1 for x in rows)
    scaled = Matrix([[int(2*v) for v in rows.row(i)] for i in range(rows.rows)])
    nb_n = hermite_normal_form(scaled.T).T/2
    nb_root = nb_n*b
    gram = nb_n*q*nb_n.T
    assert gram.det() == 1 and all(x.q == 1 for x in gram)
    assert all(gram[i, i] % 2 == 0 for i in range(24))
    produced = Matrix([[Rational(v) for v in row] for row in cert["neighbor_basis_in_root_coordinates"]])
    change = nb_root*produced.inv()
    assert abs(change.det()) == 1 and all(x.q == 1 for x in change)
    # Enumerate roots using doubled Euclidean coordinates, without the
    # producer's coset minimum-norm formula.
    roots = []
    for offset in (0, 8):
        for i in range(8):
            for j in range(8):
                if i != j:
                    v = [0]*26; v[offset+i] = 2; v[offset+j] = -2; roots.append(v)
        for positive in combinations(range(8), 4):
            v = [0]*26
            for i in range(8):
                v[offset+i] = 1 if i in positive else -1
            roots.append(v)
    for i, j in combinations(range(16, 26), 2):
        for a, c in product((-2, 2), repeat=2):
            v = [0]*26; v[i], v[j] = a, c; roots.append(v)
    assert len(roots) == 432 and len({tuple(r) for r in roots}) == 432
    coords = Matrix(roots)/2*root.T*rootg.inv()*nb_root.inv()
    assert all(x.q == 1 for x in coords), "A claimed root is outside the neighbor lattice."
    r = np.array(roots, dtype=np.int64)
    dots = r @ r.T
    assert np.all(np.diag(dots) == 8)
    unseen = set(range(432))
    components = []
    while unseen:
        group = {min(unseen)}
        frontier = list(group)
        while frontier:
            i = frontier.pop()
            for j in np.flatnonzero(dots[i]):
                j = int(j)
                if j not in group:
                    group.add(j); frontier.append(j)
        unseen -= group
        components.append(dict(roots=len(group), rank=Matrix(r[sorted(group)].tolist()).rank()))
    assert sorted((x["rank"], x["roots"]) for x in components) == [(7, 126), (7, 126), (10, 180)]
    return dict(index_of_fixed_lattice=2, neighbor_determinant=int(gram.det()),
                change_of_neighbor_basis_determinant=int(change.det()),
                coordinate_roots_checked=len(roots), root_components=components)


def local_theta():
    """Return theta polynomials through norm 4; exponent is eight times norm."""
    aa = []
    for label in range(8):
        states = {(0, 0): 1}
        for _ in range(8):
            nxt = Counter()
            for (total, square), count in states.items():
                for x in range(-2, 4):
                    s = square+(8*x-label)**2
                    if s <= 256:
                        nxt[total+x, s] += count
            states = nxt
        poly = Counter()
        for (total, square), count in states.items():
            if total == label:
                assert square % 8 == 0
                poly[square//8] += count
        aa.append(poly)
    dd = [Counter() for _ in range(4)]
    for v in product(range(-2, 3), repeat=5):
        n = sum(x*x for x in v)
        if n <= 4:
            dd[2*(sum(v) % 2)][8*n] += 1
    for v in product(range(-2, 2), repeat=5):
        n4 = sum((2*x+1)**2 for x in v)
        if n4 <= 16:
            dd[1+2*(sum(v) % 2)][2*n4] += 1
    return aa, dd


def convolve(a, b):
    out = Counter()
    for x, n in a.items():
        for y, m in b.items():
            if x+y <= 32:
                out[x+y] += n*m
    return out


def theta_check(cert):
    aa, dd = local_theta()
    def series(code):
        out = Counter()
        for a, b, c, d in code:
            out.update(convolve(convolve(aa[a], aa[b]), convolve(dd[c], dd[d])))
        return out
    # Reconstruct the code from its two generators rather than trusting
    # the neighbor list in the producer.
    code = {tuple((u*x+v*y) % n for x, y, n in zip((1, 1, 1, 2), (1, 3, 0, 1), (8, 8, 4, 4)))
            for u in range(8) for v in range(8)}
    assert len(code) == 32
    fixed = {w for w in code if (w[2]+w[3]) % 2 == 0}
    twisted = {w[:2]+((w[2]+2) % 4, (w[3]+2) % 4) for w in code}
    neighbor = fixed | {w[:2]+((w[2]+2) % 4, (w[3]+2) % 4) for w in fixed}
    assert neighbor == {tuple(w) for w in cert["neighbor_glue"]}
    original_theta, fixed_theta, twist_theta, neighbor_theta = map(series, (code, fixed, twisted, neighbor))
    assert original_theta == {0: 1, 16: 192, 32: 191952}
    assert neighbor_theta == {0: 1, 16: 432, 32: 186192}
    assert min(twist_theta) == 16 and twist_theta[16] == 240
    assert all(e % 8 == 0 for e in twist_theta)
    integer_twist = Counter({e: n for e, n in twist_theta.items() if e % 16 == 0})
    assert fixed_theta+integer_twist == neighbor_theta
    assert neighbor_theta[16]+24 == 456
    assert neighbor_theta[32]+24*neighbor_theta[16]+324 == 196884
    return dict(exponent_convention="eight times norm; character exponent = exponent/16 - 1",
                original_theta=dict(sorted(original_theta.items())),
                fixed_theta=dict(sorted(fixed_theta.items())),
                twisted_theta=dict(sorted(twist_theta.items())),
                neighbor_theta=dict(sorted(neighbor_theta.items())),
                neighbor_character_through_q="q^(-1) + 456 + 196884 q + O(q^2)",
                twisted_lowest_weight="1", orbifold_character_identity_verified=True)


def clifford_matrix_check():
    i2 = np.eye(2, dtype=np.complex128)
    x = np.array([[0, 1], [1, 0]], dtype=np.complex128)
    y = np.array([[0, -1j], [1j, 0]], dtype=np.complex128)
    z = np.diag([1., -1.]).astype(np.complex128)
    gamma = []
    for k in range(5):
        for pauli in (x, y):
            m = np.array([[1]], dtype=np.complex128)
            for j in range(5):
                m = np.kron(m, z if j < k else pauli if j == k else i2)
            gamma.append(m)
    identity = np.eye(32, dtype=np.complex128)
    assert all(np.array_equal(g@g, identity) for g in gamma)
    assert all(np.array_equal(gamma[i]@gamma[j], -gamma[j]@gamma[i])
               for i in range(10) for j in range(i))
    products = [identity]
    for g in gamma:
        products += [p@g for p in products]
    checked = 0
    for word in range(1024):
        if word.bit_count() % 2 == 0:
            continue
        a = next(i for i in range(10) if word >> i & 1)
        b = next(i for i in range(10) if not (word >> i & 1))
        rot = gamma[a]@gamma[b]
        assert np.array_equal(rot@products[word]@(-rot), -products[word])
        checked += 1
    # Entries are monomial 0, +/-1, +/-i. All arithmetic above is exact
    # in binary floating point; there is no tolerance or eigensolver.
    assert checked == 512
    return dict(dimension=32, exact_odd_Pin_conjugations=checked,
                arithmetic="monomial matrices with entries 0, +/-1, +/-i; exact comparisons")


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    result = read("A7_2D5_2_exclusion.json")
    assert result["verdict"] == "EXCLUDED" and result["full_rank_bound"] == 15
    neighbor = result["glue_and_neighbor"]
    out = dict(all_checks_passed=True, environment=os.environ["CONDA_DEFAULT_ENV"],
               independent_coordinate_neighbor=coordinate_neighbor(neighbor),
               independent_theta_orbifold=theta_check(neighbor),
               independent_Clifford_matrices=clifford_matrix_check(),
               proof_scope="Finite ingredients independently verified; the universal anomaly and transport proof is in K7_REPORT.tex.")
    (ROOT/"results/A7_orbifold_independent.json").write_text(json.dumps(out, indent=2)+"\n")
    print("A7 independent checks passed: neighbor lattice, 432 roots, theta orbifold, 512 Pin conjugacies")


if __name__ == "__main__":
    main()
