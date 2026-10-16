"""Standalone integer-only proof certificate; reads no search/result files.

S6 centralizers are cyclic products, C2 x S4, C3 x S3, D8 x C2,
C2 wr S3 = C2 x S4, and C3 wr S2. Their absolute character envelopes
are elementary. Symmetric-group characters are computed independently
by Murnaghan--Nakayama. The resulting bound proves M(D(S6))=13.
An independent permutation count gives a wall coefficient 40 with L=2.
"""
from __future__ import annotations

import itertools
import json
from functools import lru_cache
from pathlib import Path


@lru_cache(None)
def partitions(n, cap=6):
    if n == 0:
        return ((),)
    return tuple((i,) + t for i in range(min(n, cap), 0, -1)
                 for t in partitions(n - i, i))


def cells(shape):
    return {(i, j) for i, length in enumerate(shape) for j in range(length)}


@lru_cache(None)
def character(shape, cycle_lengths):
    if not cycle_lengths:
        return int(not shape)
    size = cycle_lengths[0]
    big = cells(shape)
    total = 0
    for small in partitions(sum(shape) - size):
        sc = cells(small)
        if not sc <= big:
            continue
        strip = big - sc
        if any({(i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)} <= strip for i, j in strip):
            continue
        reached = {next(iter(strip))}
        while True:
            grown = reached | {(i + di, j + dj) for i, j in reached
                               for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1))
                               if (i + di, j + dj) in strip}
            if grown == reached:
                break
            reached = grown
        if reached == strip:
            height = len({i for i, j in strip}) - 1
            total += (-1) ** height * character(small, cycle_lengths[1:])
    return total


def cycles(p, domain=None):
    domain = set(range(len(p))) if domain is None else set(domain)
    result = []
    while domain:
        x = min(domain)
        orbit = []
        while x in domain:
            domain.remove(x)
            orbit.append(x)
            x = p[x]
        result.append(tuple(orbit))
    return result


def ctype(p, domain=None):
    return tuple(sorted((len(x) for x in cycles(p, domain)), reverse=True))


@lru_cache(None)
def symmetric_envelope(typ):
    return max(abs(character(shape, typ)) for shape in partitions(sum(typ)))


def compose(a, b):
    return tuple(a[b[i]] for i in range(len(a)))


def centralizer_envelope(g, t):
    typ = ctype(g)
    fixed = [i for i in range(6) if g[i] == i]
    if typ == (1,) * 6:
        return symmetric_envelope(ctype(t))
    if typ in ((2, 1, 1, 1, 1), (3, 1, 1, 1)):
        return symmetric_envelope(ctype(t, fixed))
    if typ == (2, 2, 1, 1):
        moved = [i for i in range(6) if g[i] != i]
        return 2 if (all(t[i] == i for i in moved) or all(t[i] == g[i] for i in moved)) else 1
    if typ == (2, 2, 2):
        pairs = cycles(g)
        # Four antipodal pairs of vertices of the cube; this realizes
        # (C2 wr S3)/<global sign> as S4.
        lines = [(0,) + v for v in itertools.product((0, 1), repeat=2)]
        image = []
        for v in lines:
            chosen = {t[pairs[i][v[i]]] for i in range(3)}
            w = tuple(int(pair[1] in chosen) for pair in pairs)
            w = w if w[0] == 0 else tuple(1 - x for x in w)
            image.append(lines.index(w))
        return symmetric_envelope(ctype(image))
    if typ == (3, 3):
        # In C3 wr S2 the three 2-dimensional characters have modulus 2
        # precisely on the diagonal C3, and modulus <=1 elsewhere.
        return 2 if t in (tuple(range(6)), g, compose(g, g)) else 1
    assert typ in ((4, 1, 1), (3, 2, 1), (5, 1), (4, 2), (6,))
    return 1  # Abelian centralizer.


def main():
    elements = list(itertools.permutations(range(6)))
    pos = {p: i for i, p in enumerate(elements)}
    mul = [[pos[compose(a, b)] for b in elements] for a in elements]
    inv = [pos[tuple(p.index(i) for i in range(6))] for p in elements]
    types = [ctype(p) for p in elements]
    representatives = {}
    for i, typ in enumerate(types):
        representatives.setdefault(typ, i)
    type_list = list(representatives)
    type_index = [type_list.index(t) for t in types]
    env = [{t: centralizer_envelope(g, h) for t, h in enumerate(elements) if mul[x][t] == mul[t][x]}
           for x, g in enumerate(elements)]
    upper = []
    for typ, z in representatives.items():
        totals = [[0] * 11 for _ in range(11)]
        for t, ez in env[z].items():
            for x in range(720):
                if t in env[x]:
                    y = mul[inv[x]][z]
                    totals[type_index[x]][type_index[y]] += env[x][t] * env[y][t] * ez
        bounds = [[v // len(env[z]) for v in row] for row in totals]
        upper.append({"cycle_type": typ, "centralizer_order": len(env[z]),
                      "upper_bound": max(map(max, bounds)), "bounds_by_input_types": bounds})
    assert max(row["upper_bound"] for row in upper) == 13
    z = pos[(1, 2, 3, 4, 0, 5)]
    fixed_counts = [sum(mul[x][t] == mul[t][x] and types[mul[inv[x]][z]] == (5, 1)
                        for x in range(720) if types[x] == (5, 1)) for t in env[z]]
    assert sorted(fixed_counts) == [3, 3, 3, 3, 53]
    bulk_value = sum(fixed_counts) // len(env[z])
    wall_value = sum(types[mul[inv[x]][z]] == (6,) for x in range(720) if types[x] == (6,))
    h = [i for i, p in enumerate(elements) if p[0] == 0]
    assert sum(t in env[z] for t in h) == 1
    assert bulk_value == 13 and wall_value == 40 and wall_value > 2 * bulk_value
    result = {"method": "standalone integer envelopes from explicit S6 centralizers and Murnaghan-Nakayama",
              "reads_search_files": False, "M_bulk": 13, "wall_coefficient": 40,
              "algebra_length": 2, "strict_violation": True,
              "cycle_type_order": type_list, "bulk_upper_bounds": upper,
              "bulk_attainment_fixed_counts": fixed_counts,
              "S6_character_envelope": [symmetric_envelope(t) for t in type_list]}
    path = Path(__file__).resolve().parents[1] / "results" / "S6_integer_kill.json"
    path.write_text(json.dumps(result, indent=2) + "\n")
    print("STANDALONE INTEGER KILL: M(D(S6))=13, wall coefficient=40, L=2; 40>26.")


if __name__ == "__main__":
    main()
