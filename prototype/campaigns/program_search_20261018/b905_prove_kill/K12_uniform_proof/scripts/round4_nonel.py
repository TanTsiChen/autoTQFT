#!/usr/bin/env python
"""Local polar screen for the residual alternating non-elementary-six branch."""
import itertools
import json
import os
from pathlib import Path
import sympy as sp
import numpy as np
from sympy.matrices.normalforms import hermite_normal_form
from round4_explore import rank, span

ROOT = Path(__file__).resolve().parents[1]


def beta(x, y):
    return ((x & y & 15).bit_count() + ((x >> 4) & 1) * ((y >> 5) & 1)
            + ((x >> 5) & 1) * ((y >> 4) & 1)) % 2


def lagrangians():
    spaces = {}
    for a in range(1, 64):
        for b in range(a + 1, 64):
            basis = [15, a, b]
            if rank(basis) != 3 or any(beta(x, y) for x in basis for y in basis):
                continue
            words = tuple(span(basis))
            spaces.setdefault(words, basis)
    return sorted(spaces.items())


def annihilator_basis(checks, n):
    basis = []
    for x in range(1, 1 << n):
        if all((x & c).bit_count() % 2 == 0 for c in checks) and rank(basis + [x]) > len(basis):
            basis.append(x)
    return basis


def carrier(P, c):
    h = sp.Matrix([1] * 4 + [2 * ((c >> j) & 1) for j in range(6)])
    I = sp.eye(10)
    gen = [4 * I, h]
    gen += [2 * (I[:, 0] + I[:, j]) for j in range(1, 4)]
    for w in P:
        gen.append(2 * sp.Matrix([beta(c, w), 0, 0, 0] + [(w >> j) & 1 for j in range(6)]))
    return hermite_normal_form(sp.Matrix.hstack(*gen)) / 4


def scalar(A, x, y):
    return sum(int(A[i, j]) for i in range(6) for j in range(6) if (x >> i & 1) and (y >> j & 1))


def forms(P, c):
    for units in itertools.product((1, 3), repeat=4):
        for aa, bb, odd in itertools.product((0, 2), (0, 2), (1, 3)):
            A = np.zeros((6, 6), dtype=np.int64)
            for j, a in enumerate(units):
                A[j, j] = a
            A[4, 4], A[5, 5], A[4, 5], A[5, 4] = aa, bb, odd, odd
            def norm(w):
                return (sum(units[j] for j in range(4) if w >> j & 1)
                        + aa * (w >> 4 & 1) + bb * (w >> 5 & 1)
                        + 2 * odd * (w >> 4 & 1) * (w >> 5 & 1))
            if any(norm(w) % 4 != 2 * beta(c, w) for w in P):
                continue
            for active in itertools.product((1, 3, 5, 7), repeat=4):
                if (sum(active) + 2 * norm(c)) % 8 == 0:
                    G0 = np.zeros((10, 10), dtype=np.int64)
                    for j, a in enumerate(active):
                        G0[j, j] = 4 * a
                    G0[4:, 4:] = 2 * A
                    yield active, units, aa, bb, odd, G0


def matrix_rows_mod2(M):
    return [sum((int(M[i, j]) % 2) << j for j in range(M.cols)) for i in range(M.rows)]


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    profiles = []
    # Coordinates 0..3 cyclic four; 4..7 cyclic two; 8,9 one alternating block.
    for singles in (7, 15):
        for inner in (0, 1, 3):
            for alt in (0, 1):
                extra = inner | (singles << 4) | (alt << 8)
                B = annihilator_basis([15, 3 << 8, extra], 10)
                assert len(B) == 7
                profiles.append((singles, inner, alt, B))
    results = []
    total_forms = 0
    for pindex, (words, P) in enumerate(lagrangians()):
        cs = []
        for c in range(64):
            if c == min(c ^ w for w in words):
                cs.append(c)
        for c in cs:
            # A pure alternating-plane word in H gives forbidden single-character glue.
            single = next((w for w in words if w and w & 15 == 0 and beta(c, w) == 0), None)
            if single is not None:
                results.append({"P": P, "c": c, "single_character_glue": single})
                continue
            T = carrier(P, c)
            Ti = T.inv()
            T4 = np.array((4 * T).tolist(), dtype=np.int64)
            U_models = []
            for singles, inner, alt, B in profiles:
                S = [Ti * sp.diag(*[-1 if x >> i & 1 else 1 for i in range(10)]) * T for x in B]
                assert all(v.q == 1 for s in S for v in s)
                us = []
                for s in S:
                    for j in range(10):
                        x = sum((int(s[i, j] - int(i == j)) % 2) << i for i in range(10))
                        if rank(us + [x]) > len(us):
                            us.append(x)
                U_models.append((singles, inner, alt, us))
            # Enumerate residues exactly, retaining one representative of each Gram parity.
            unique = {}
            count = 0
            for active, units, aa, bb, odd, G0 in forms(P, c):
                G16 = T4.T @ G0 @ T4
                assert np.all(G16 % 16 == 0) and np.all(np.diag(G16) % 32 == 0)
                G = G16 // 16
                key = tuple(sum((int(G[i, j]) % 2) << j for j in range(10)) for i in range(10))
                unique.setdefault(key, [list(active), list(units), aa, bb, odd])
                count += 1
            total_forms += count
            tests = []
            for grow, form in unique.items():
                for singles, inner, alt, U in U_models:
                    restricted = []
                    for x in U:
                        gx = 0
                        for i in range(10):
                            if x >> i & 1:
                                gx ^= grow[i]
                        restricted.append(sum(((gx & y).bit_count() % 2) << j for j, y in enumerate(U)))
                    nu = rank(restricted) // 2
                    tests.append({"singles": singles, "inner": inner, "alternating_bit": alt,
                                  "nu": nu, "det2_cost": 4 - singles.bit_count(), "form": form,
                                  "gram_mod2": grow, "U_basis": U})
            results.append({"P": P, "c": c, "forms": count, "gram_parities": len(unique), "tests": tests})
        print(json.dumps({"P_index": pindex, "forms_so_far": total_forms}), flush=True)
    out = ROOT / "results/round4/non_elementary_screen.json"
    out.write_text(json.dumps({"profiles": profiles, "P_count": len(lagrangians()),
                               "total_forms": total_forms, "carriers": results}, indent=2) + "\n")
    from collections import Counter
    print(Counter(t["nu"] for r in results for t in r.get("tests", [])), flush=True)


if __name__ == "__main__":
    main()
