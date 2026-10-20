#!/usr/bin/env python
"""Exhaust the odd-degree graphs on eight labelled vertices.

The 21 edges on vertices 0,...,6 determine the seven edges to vertex 7.
Local complementation and adjacent vertex transpositions preserve this set.
This is a classification of D4^8 glue diagrams, not of all rank-32 lattices.
"""
import hashlib
import json
import os
from pathlib import Path

import numpy as np
from numba import njit

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round5"


@njit
def edge_table():
    tab = np.zeros((8, 8), dtype=np.int64)
    p = 0
    for i in range(7):
        for j in range(i + 1, 7):
            tab[i, j] = tab[j, i] = 1 << p
            p += 1
    return tab


@njit
def adjacency(x, tab):
    a = np.zeros((8, 8), dtype=np.int64)
    for i in range(7):
        parity = 1
        for j in range(7):
            a[i, j] = int((x & tab[i, j]) != 0)
            parity ^= a[i, j]
        a[i, 7] = a[7, i] = parity
    return a


@njit
def classify():
    count = 1 << 21
    labels = np.zeros(count, dtype=np.uint16)
    queue = np.zeros(count, dtype=np.int32)
    tab = edge_table()
    representatives, sizes = [], []
    label = 0
    for x0 in range(count):
        if labels[x0]:
            continue
        label += 1
        representatives.append(x0)
        labels[x0] = label
        head, tail = 0, 1
        queue[0] = x0
        while head < tail:
            x = queue[head]
            head += 1
            a = adjacency(x, tab)
            for v in range(8):
                y = x
                for i in range(7):
                    if a[v, i]:
                        for j in range(i + 1, 7):
                            if a[v, j]:
                                y ^= tab[i, j]
                if not labels[y]:
                    labels[y] = label
                    queue[tail] = y
                    tail += 1
            for v in range(7):
                w = v + 1
                y = x
                for i in range(7):
                    if i != v and i != w and a[v, i] != a[w, i]:
                        y ^= tab[v, i] ^ tab[w, i]
                if not labels[y]:
                    labels[y] = label
                    queue[tail] = y
                    tail += 1
        sizes.append(tail)
    return labels, representatives, sizes


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    OUT.mkdir(parents=True, exist_ok=True)
    labels, reps, sizes = classify()
    assert sum(sizes) == 1 << 21
    np.save(OUT / "graph_orbits.npy", labels)
    data = {
        "scope": "all odd-degree labelled graphs on 8 vertices, modulo LC and permutations",
        "graph_count": 1 << 21,
        "orbits": [{"representative": int(x), "size": int(n),
                    "adjacency": adjacency(x, edge_table()).tolist()}
                   for x, n in zip(reps, sizes)],
        "labels_sha256": hashlib.sha256((OUT / "graph_orbits.npy").read_bytes()).hexdigest(),
        "all_rank32_lattices_classified": False,
    }
    (OUT / "graph_classification.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps({"graphs": data["graph_count"], "orbits": len(reps), "sizes": sizes}))


if __name__ == "__main__":
    main()
