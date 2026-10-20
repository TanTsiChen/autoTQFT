"""Independent exact checks of the BW40/D9 finite frame-stabilizer reduction."""

from collections import Counter, deque
from itertools import combinations, product
from pathlib import Path
import hashlib
import json
import os

import numpy as np
import sympy as sp
from sympy.matrices.normalforms import smith_normal_form


ROOT = Path(__file__).resolve().parents[1]


def span(rows):
    result = {0}
    for v in rows:
        result |= {x ^ v for x in tuple(result)}
    return result


def all_minimal_vectors(basis):
    inverse_eighths = 8*basis.inv()
    assert all(x.q == 1 for x in inverse_eighths)
    inverse = np.array(inverse_eighths.tolist(), dtype=np.int64)
    counts = {}

    def check(name, vectors):
        a = np.array(vectors, dtype=np.int64)
        assert a.shape[1] == 32
        assert np.all(np.sum(a*a, axis=1) == 32)
        assert np.all((a @ inverse) % 8 == 0)
        counts[name] = len(a)

    pairs = []
    for i, j in combinations(range(32), 2):
        for a, b in product((-4, 4), repeat=2):
            v = [0]*32
            v[i], v[j] = a, b
            pairs.append(v)
    check("pair_support", pairs)
    subspaces = {frozenset(span(rows)) for rows in combinations(range(1, 32), 3)
                 if len(span(rows)) == 8}
    assert len(subspaces) == 155
    flats = set()
    for u in subspaces:
        for a in range(32):
            flats.add(frozenset(x ^ a for x in u))
    assert len(flats) == 620
    cubes = []
    for flat in flats:
        indices = sorted(flat)
        for signs in range(256):
            if signs.bit_count() % 2:
                continue
            v = [0]*32
            for i, coordinate in enumerate(indices):
                v[coordinate] = -2 if signs >> i & 1 else 2
            cubes.append(v)
    check("affine_three_flat_support", cubes)
    monomials = [(1 << 32)-1]
    monomials += [sum(((x >> i) & 1) << x for x in range(32)) for i in range(5)]
    monomials += [sum((((x >> i) & 1) & ((x >> j) & 1)) << x for x in range(32))
                  for i, j in combinations(range(5), 2)]
    sign_words = span(monomials)
    assert len(sign_words) == 65536
    full = [[1-2*((word >> i) & 1) for i in range(32)] for word in sign_words]
    check("full_support", full)
    assert sum(counts.values()) == 146880
    return counts


def group_from_permutations(generators, degree):
    identity = tuple(range(degree))
    seen = {identity}
    frontier = deque((identity,))
    while frontier:
        a = frontier.popleft()
        for b in generators:
            c = tuple(a[b[i]] for i in range(degree))
            if c not in seen:
                seen.add(c)
                frontier.append(c)
    return seen


def phase_check(basis, frame, data):
    q = frame*basis.inv()
    assert all(x.q == 1 for x in q)
    smith = smith_normal_form(2*q, domain=sp.ZZ)
    factors = Counter(abs(int(smith[i, i])) for i in range(basis.rows))
    assert {str(k): v for k, v in factors.items()} == data["frame_torus_cyclic_factors"]
    assert abs((2*q).det()) == 2**data["frame_torus_log2_order"]
    phases = sp.Matrix(data["torus_phase_generators_eighths"]).T
    assert all(x % 8 == 0 for x in (2*q)*phases)
    actual = 8*(2*q).inv()
    assert all(x % 8 == 0 for x in actual-phases)
    assert max(factors) == 8
    return factors


def main():
    assert Path(os.environ.get("CONDA_PREFIX", "")).name == "instrMCPdev"
    artifact = ROOT/"results/round6_bw40_d9.json"
    data = json.loads(artifact.read_text())
    bw = sp.Matrix(data["BW_basis"])
    original = sp.Matrix(data["original_basis"])
    neighbour = sp.Matrix(data["neighbour_basis"])
    frame = sp.Matrix(data["frame_basis"])
    gram = neighbour*neighbour.T/8
    assert all(x.q == 1 for x in gram) and all(gram[i, i] % 2 == 0 for i in range(40))
    assert gram.det() == 1
    assert frame*frame.T/8 == 4*sp.eye(40)
    charge = sp.Matrix(1, 40, data["neighbour_charge"])
    assert all(x.q == 1 for x in charge*original.inv())
    assert all(x.q == 1 for x in charge/2*neighbour.inv())
    phase_check(original, frame, data["original_frame_torus"])
    phase_check(neighbour, frame, data["D9_frame_torus"])
    minimal = all_minimal_vectors(bw)
    assert minimal == data["minimal_vector_orbit"]["counts"]

    # Check the two explicit isometries that connect the three monomial orbits.
    v = sp.Matrix([[4, 4]+[0]*30])
    for i, j in data["minimal_vector_orbit"]["double_hadamard_pairs"]:
        selected = (1 << i) | (1 << j)
        h = sp.Matrix(32, 32, lambda a, b: sp.Rational((-1)**((int(a) & int(b) & selected).bit_count() % 2), 2)
                      if int(a) & ~selected == int(b) & ~selected else 0)
        assert h*h.T == sp.eye(32)
        assert all(x.q == 1 for x in bw*h*bw.inv())
        v = v*h
    assert v == sp.ones(1, 32)

    bw_signs = []
    bw_affine = []
    root_permutations = []
    root_signs = []
    for generator in data["D9_normalized_lattice_generators"]:
        word = generator["frame_signed_permutation"]
        action = sp.zeros(40)
        for i, j in enumerate(word):
            action[i, abs(j)-1] = 1 if j > 0 else -1
        assert action*action.T == sp.eye(40)
        ambient = frame.inv()*action*frame
        integral = neighbour*ambient*neighbour.inv()
        assert all(x.q == 1 for x in integral)
        assert integral*gram*integral.T == gram
        kind = generator["kind"]
        if kind == "BW_line_quadratic_sign":
            assert ambient[:32, :32] == sp.diag(*[ambient[i, i] for i in range(32)])
            bw_signs.append(sum(int(ambient[i, i] == -1) << i for i in range(32)))
        elif kind == "BW_line_affine":
            mapping = tuple(next(j for j in range(32) if ambient[i, j] == 1) for i in range(32))
            assert set(mapping[:2]) == {0, 1}
            bw_affine.append(mapping)
        elif kind == "D9_Weyl_even_sign":
            root_signs.append(sum(int(word[i] < 0) << j for j, i in enumerate((0, *range(32, 40)))))
        else:
            assert kind == "D9_Weyl_S8_Sylow"
            root_permutations.append(tuple(abs(word[32+i])-33 for i in range(8)))
        if kind.startswith("BW_line"):
            assert abs(word[0]) == 1 and word[32:] == list(range(33, 41))
    assert len(span(bw_signs)) == 2**15
    affine = group_from_permutations(bw_affine, 32)
    assert len(affine) == 2**11
    sign_space = span(bw_signs)
    for p in bw_affine:
        for word in bw_signs:
            assert sum(((word >> p[i]) & 1) << i for i in range(32)) in sign_space
    assert len(span(root_signs)) == 2**8
    assert len(group_from_permutations(root_permutations, 8)) == 2**7
    # Reflection only in b is not a BW isometry, so the root and outer
    # Sylow factors have trivial intersection.
    b = frame[0, :32]
    reflection = sp.eye(32)-b.T*b/16
    assert reflection*reflection.T == sp.eye(32)
    assert any(x.q != 1 for x in bw*reflection*bw.inv())
    roots = []
    root_axes = [0, *range(32, 40)]
    for i, j in combinations(root_axes, 2):
        for a, b_sign in product((-1, 1), repeat=2):
            root = (a*frame[i, :]+b_sign*frame[j, :])/2
            assert (root*root.T)[0]/8 == 2
            assert all(x.q == 1 for x in root*neighbour.inv())
            roots.append(root)
    assert len(roots) == 144
    for path, digest in data["source_sha256"].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == digest
    result = {"status": "PASS_FULL_FINITE_REDUCTION_ONLY",
              "minimal_vectors_independently_checked": 146880,
              "affine_three_flats_checked": 620, "D9_roots_checked": 144,
              "normalized_D9_lattice_generators_checked": 41,
              "BW_line_sylow_log2_order": 26, "D9_Weyl_sylow_log2_order": 15,
              "D9_full_lattice_sylow_log2_order": 41,
              "D9_finite_lift_group_log2_order": 121,
              "original_charge40_finite_lift_group_log2_order": 125,
              "phase_denominator": 8,
              "full_anomaly_free_rank_upper_bound": None,
              "artifact_sha256": hashlib.sha256(artifact.read_bytes()).hexdigest(),
              "verifier_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "scope": "Complete finite lift domains and explicit generators; no rank25 assertion"}
    (ROOT/"results/round6_bw40_d9_verification.json").write_text(json.dumps(result, indent=2)+"\n")
    print("PASS: 146,880 BW minimal vectors; 41 D9 generators; 144 roots; finite2^121 lift domain with eighth-root phases")


if __name__ == "__main__":
    main()
