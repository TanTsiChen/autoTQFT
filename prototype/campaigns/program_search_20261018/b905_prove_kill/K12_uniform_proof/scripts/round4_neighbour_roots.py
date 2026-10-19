#!/usr/bin/env python
"""Exact coordinate enumeration of norm-two vectors in retained D32+ neighbours."""
import itertools
import json
import os
from pathlib import Path

import numpy as np
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]


def roots(E, P):
    N = E.T * P
    inverse = N.inv()
    denominator = sp.ilcm(*[x.q for x in inverse])
    inv = np.array((denominator * inverse).tolist(), dtype=np.int64)
    modulus = int(4 * denominator)
    column = next(j for j in range(32) if any(x.q != 1 for x in P[:, j]))
    shift = N[:, column]
    found = set()
    counts = []
    for shifted, half in itertools.product((False, True), (0, 1)):
        offsets = [int(4 * (shift[j] if shifted else 0)) + 2 * half for j in range(32)]
        options = [[x for x in range(-5, 6) if (x - c) % 4 == 0] for c in offsets]
        lower = [0] * 33
        for j in range(31, -1, -1):
            lower[j] = lower[j + 1] + min(x * x for x in options[j])
        before = len(found)
        def visit(j, norm, parity, values):
            if norm + lower[j] > 32:
                return
            if j == 32:
                if norm == 32 and parity % 2 == 0:
                    v = np.array(values, dtype=np.int64)
                    if np.all((inv @ v) % modulus == 0):
                        found.add(tuple(values))
                return
            for x in options[j]:
                if norm + x * x + lower[j + 1] <= 32:
                    visit(j + 1, norm + x * x, parity + (x - offsets[j]) // 4, values + [x])
        visit(0, 0, 0, [])
        counts.append({"shifted": shifted, "half_integer": half, "new_roots": len(found) - before})
    return sorted(found), counts


def components(R):
    M = np.array(R, dtype=np.int64)
    remaining = set(range(len(R)))
    result = []
    while remaining:
        component = {min(remaining)}
        pending = list(component)
        remaining -= component
        while pending:
            a = pending.pop()
            adjacent = set(np.nonzero(M @ M[a])[0].tolist()) & remaining
            component |= adjacent
            remaining -= adjacent
            pending.extend(adjacent)
        indices = sorted(component)
        dimension = int(sp.Matrix([R[j] for j in indices]).rank())
        nr = len(indices)
        possible = []
        if nr == dimension * (dimension + 1):
            possible.append(f"A{dimension}")
        if dimension >= 4 and nr == 2 * dimension * (dimension - 1):
            possible.append(f"D{dimension}")
        if (dimension, nr) in ((6, 72), (7, 126), (8, 240)):
            possible.append(f"E{dimension}")
        result.append({"rank": dimension, "root_count": nr, "types": possible, "root_indices": indices})
    return result


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    source = json.loads((ROOT / "results/round4/weighted_search.json").read_text())
    records = []
    for seed in source["seeds"]:
        if seed["seed"] != "D32+":
            continue
        E = sp.Matrix(seed["euclidean_basis"])
        for trial in seed["trials"]:
            for n in trial["neighbours"]:
                if n["toral_screen"]["rank21_excluded"]:
                    continue
                R, sectors = roots(E, sp.Matrix(n["basis"]))
                cs = components(R)
                rec = {"b": trial["b"], "singular_residue": n["singular_residue"],
                       "roots_scaled_by_four": R, "coordinate_sectors": sectors, "components": cs}
                records.append(rec)
                print(json.dumps({"b": trial["b"], "residue": n["singular_residue"], "roots": len(R),
                                  "components": [{k: v for k, v in c.items() if k != "root_indices"} for c in cs]}), flush=True)
    (ROOT / "results/round4/neighbour_roots.json").write_text(json.dumps({"models": records}, indent=2) + "\n")


if __name__ == "__main__":
    main()
