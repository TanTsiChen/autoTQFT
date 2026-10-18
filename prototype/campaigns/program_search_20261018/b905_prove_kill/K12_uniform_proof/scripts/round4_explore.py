#!/usr/bin/env python
"""Exact exploratory gluing and phase equations for round four."""
import itertools
import json
import os
import random
from pathlib import Path

import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form

ROOT = Path(__file__).resolve().parents[1]


def span(rows):
    out = [0]
    for r in rows:
        out += [x ^ r for x in out]
    return sorted(set(out))


def rank(rows):
    piv = {}
    for x in rows:
        while x:
            i = x.bit_length() - 1
            if i in piv:
                x ^= piv[i]
            else:
                piv[i] = x
                break
    return len(piv)


def pairing(x, y):
    r = (x & y & 63).bit_count()
    for a in (6, 8, 10):
        r += ((x >> a) & 1) * ((y >> (a + 1)) & 1)
        r += ((y >> a) & 1) * ((x >> (a + 1)) & 1)
    return r % 2


def q4(x):
    ans = (x & 31).bit_count() + 7 * ((x >> 5) & 1)
    for a in (6, 8, 10):
        ans += 2 * bool((x >> a) & 3)
    return ans % 4


MASKS = [1 << i for i in range(6)] + [3 << i for i in (6, 8, 10)]
LABELS = [1 << i for i in range(8)] + [255]


def good_glue(words):
    if any(x and any(x & m == x for m in MASKS) for x in words):
        return False
    return not any((1 << i) | (1 << j) in words for i in range(6) for j in range(i))


def find_glue():
    rng = random.Random(905004)
    singular = [x for x in range(1, 4096) if q4(x) == 0]
    for attempt in range(1000):
        basis = [63]
        while len(basis) < 6:
            words = span(basis)
            choices = [x for x in singular if x not in words
                       and all(pairing(x, h) == 0 for h in basis)
                       and good_glue(set(words) | {x ^ y for y in words})]
            if not choices:
                break
            basis.append(rng.choice(choices))
        if len(basis) == 6:
            return basis
    raise AssertionError("glue not found")


def linear_solve(equations, n):
    """A particular solution, kernel basis, or XOR inconsistency witness."""
    piv = {}
    for index, (a, b) in enumerate(equations):
        witness = 1 << index
        while a:
            p = a.bit_length() - 1
            if p not in piv:
                piv[p] = a, b, witness
                break
            ar, br, wr = piv[p]
            a, b, witness = a ^ ar, b ^ br, witness ^ wr
        else:
            if b:
                return None, [], witness
    def backsolve(free, homogeneous=False):
        x = free
        for p in sorted(piv):
            a, b, _ = piv[p]
            value = ((a & x).bit_count() & 1) ^ (0 if homogeneous else b)
            x ^= value << p
        return x
    particular = backsolve(0)
    kernel = [backsolve(1 << j, True) for j in range(n) if j not in piv]
    assert all(((a & particular).bit_count() & 1) == b for a, b in equations)
    return particular, kernel, None


def radical_equations(glue):
    # Phases are ordinary dual-coordinate bits: t[g,coordinate].
    eq = []
    block_labels = [l for l, m in zip(LABELS, MASKS) for _ in range(m.bit_count())]
    for g in range(8):
        x = sum(m for l, m in zip(LABELS, MASKS) if l >> g & 1)
        for h in glue:
            eq.append(((h & (4095 ^ x)) << (12 * g), (h & x & 63).bit_count() % 2))
    for g, j in itertools.combinations(range(8), 2):
        xg = sum(1 << c for c, l in enumerate(block_labels) if l >> g & 1)
        xj = sum(1 << c for c, l in enumerate(block_labels) if l >> j & 1)
        for h in glue:
            eq.append((((h & xg) << (12 * j)) ^ ((h & xj) << (12 * g)), 0))
    return eq


def root_D(n):
    b = sp.zeros(n)
    for i in range(n - 1):
        b[i, i], b[i, i + 1] = 1, -1
    b[n - 1, n - 2] = b[n - 1, n - 1] = 1
    return b * b.T


def root_E7():
    # E7 Dynkin tree: arms of lengths 1, 2, 3 at vertex 0.
    g = 2 * sp.eye(7)
    for i, j in [(0, 1), (0, 2), (2, 3), (0, 4), (4, 5), (5, 6)]:
        g[i, j] = g[j, i] = -1
    assert g.det() == 2
    return g


def construct(glue):
    blocks = [sp.Matrix([[2]]) for _ in range(5)] + [root_E7(), root_D(4), root_D(4), root_D(12)]
    GJ = sp.diag(*blocks)
    lifts = []
    offset = 0
    for index, g in enumerate(blocks):
        gi = g.inv()
        if index < 6:
            row = next(gi[j, :] for j in range(g.rows) if gi[j, j] % 1 == sp.Rational(1, 2))
            vectors = [row]
        else:
            vectors = [gi[0, :], gi[g.rows - 1, :]]
        for row in vectors:
            lifts.append(sp.zeros(1, offset).row_join(row).row_join(sp.zeros(1, 32 - offset - g.rows)))
        offset += g.rows
    R = sp.Matrix.vstack(*lifts)
    assert all((2 * R)[i, j].q == 1 for i in range(12) for j in range(32))
    DR = R * GJ * R.T
    for i in range(12):
        assert int(2 * DR[i, i]) % 4 == q4(1 << i)
        for j in range(12):
            assert int(2 * DR[i, j]) % 2 == pairing(1 << i, 1 << j)
    generators = [2 * sp.eye(32)]
    for h in glue:
        v = sp.zeros(1, 32)
        for i in range(12):
            if h >> i & 1:
                v += 2 * R[i, :]
        generators.append(v)
    integer_generators = sp.Matrix.vstack(*generators).applyfunc(int)
    B = hermite_normal_form(integer_generators.T).T / 2
    G = B * GJ * B.T
    assert G.det() == 1 and all(x.q == 1 for x in G)
    assert all(G[i, i] % 2 == 0 for i in range(32))
    Binv = B.inv()
    signs = []
    for j in range(8):
        diag = [(-1 if lab >> j & 1 else 1) for lab, block in zip(LABELS, blocks) for _ in range(block.rows)]
        S = (B * sp.diag(*diag) * Binv).T
        assert all(x.q == 1 for x in S) and S.T * G * S == G
        signs.append(S)
    return B, G, GJ, R, signs


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    glue = find_glue()
    eq = radical_equations(glue)
    particular, kernel, witness = linear_solve(eq, 96)
    print(json.dumps({"glue": glue, "radical_phase_solvable": particular is not None,
                      "kernel_dim": len(kernel), "xor_witness": witness}), flush=True)
    B, G, GJ, R, signs = construct(glue)
    out = ROOT / "results/round4"
    out.mkdir(exist_ok=True)
    data = {"glue_basis_masks": glue, "glue_words": span(glue),
            "character_labels": LABELS, "character_ranks": [1, 1, 1, 1, 1, 7, 4, 4, 12],
            "character_gram": [[int(x) for x in row] for row in GJ.tolist()],
            "glue_generator_rows": [[str(x) for x in row] for row in R.tolist()],
            "overlattice_basis_in_character_basis": [[str(x) for x in row] for row in B.tolist()],
            "gram": [[int(x) for x in row] for row in G.tolist()],
            "isometries": [[[int(x) for x in row] for row in S.tolist()] for S in signs],
            "radical_phase_equations": eq, "radical_phase_particular": particular,
            "radical_phase_kernel": kernel, "radical_phase_xor_witness": witness,
            "full_action_realized": False, "KILL": False}
    (out / "lattice_attempt.json").write_text(json.dumps(data, indent=2) + "\n")
    print("Lattice and isometry data written", flush=True)


if __name__ == "__main__":
    main()
