"""Exact code data for A2^n inversion orbifolds, n=16,20.

The graph has two signed vertices per coordinate, pair-marker vertices,
and one vertex per minimum-weight codeword. If minimum words span the
code, its colored graph automorphism group is exactly the monomial code
automorphism group. Every returned generator is checked against the code.
"""

from collections import Counter
import json
from pathlib import Path
import re
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "vendor"))
import numpy as np
import pynauty


def rank3(matrix):
    a = np.array(matrix, dtype=np.int16, copy=True) % 3
    r = 0
    for j in range(a.shape[1]):
        ix = next((i for i in range(r, len(a)) if a[i, j]), None)
        if ix is None:
            continue
        a[[r, ix]] = a[[ix, r]]
        a[r] = (a[r] * int(a[r, j])) % 3
        for i in range(r + 1, len(a)):
            if a[i, j]:
                a[i] = (a[i] - a[i, j] * a[r]) % 3
        r += 1
        if r == len(a):
            break
    return r


records = []
gap_records = []
for n in (16, 20, 24):
    if n < 24:
        text = (ROOT / "results" / "sources" / f"ternary{n}.magma").read_text()
    else:
        with tarfile.open(ROOT / "results" / "sources" / "ternary24_d6.tar.gz") as archive:
            members = sorted((m for m in archive.getmembers() if m.isfile()), key=lambda m: m.name)
            text = "\n".join(archive.extractfile(m).read().decode() for m in members)
        text += (ROOT / "results" / "sources" / "ternary24e.magma").read_text()
    blocks = re.findall(r"LinearCode<GF\(3\),\s*\d+\s*\|(.*?)>", text, re.S)
    if n < 24:
        assert len(blocks) == {16: 7, 20: 24}[n]
    for index, block in enumerate(blocks, 1):
        g = np.array([[int(x) for x in row.split(",")] for row in
                      re.findall(r"\[\s*GF\(3\)\s*\|([0-9,\s]+)\]", block)], dtype=np.int16)
        assert g.shape == (n // 2, n)
        assert rank3(g) == n // 2 and np.all(g @ g.T % 3 == 0)
        words = np.zeros((1, n), dtype=np.int16)
        for row in g:
            words = np.concatenate([words, (words + row) % 3, (words + 2*row) % 3])
        weights = np.count_nonzero(words, axis=1)
        hist = Counter(map(int, weights))
        minimum = min(w for w in hist if w)
        record = dict(n=n, database_index=index, generator=g.tolist(), minimum=minimum,
                      weight_enumerator=dict(sorted(hist.items())))
        if minimum < 6:
            record["status"] = "weight-three glue enlarges the A2 root system"
            records.append(record)
            continue
        cutoff = minimum
        selected = words[weights == minimum]
        minimum_words_span = rank3(selected) == n // 2
        while rank3(selected) < n // 2:
            cutoff = min(w for w in hist if w > cutoff)
            selected = words[(weights > 0) & (weights <= cutoff)]
        size = 3*n + len(selected)
        adj = {i: [] for i in range(size)}

        def edge(i, j):
            adj[i].append(j)
            adj[j].append(i)

        for i in range(n):
            edge(2*i, 2*n+i)
            edge(2*i+1, 2*n+i)
        for j, word in enumerate(selected):
            for i, value in enumerate(word):
                if value:
                    edge(3*n+j, 2*i+int(value)-1)
        selected_weights = np.count_nonzero(selected, axis=1)
        colors = [set(range(2*n)), set(range(2*n, 3*n))]
        colors += [{3*n+j for j, w in enumerate(selected_weights) if w == target}
                   for target in sorted(set(selected_weights))]
        graph = pynauty.Graph(size, adjacency_dict=adj, vertex_coloring=colors)
        auts, order_mantissa, order_exp, _, _ = pynauty.autgrp(graph)
        gens = []
        for perm in auts:
            signed = perm[:2*n]
            assert all(signed[2*i]//2 == signed[2*i+1]//2 for i in range(n))
            transformed = np.zeros_like(g)
            for i in range(n):
                j = signed[2*i] // 2
                sign = 1 if signed[2*i] % 2 == 0 else 2
                transformed[:, j] = sign * g[:, i] % 3
            assert rank3(np.concatenate([g, transformed])) == n // 2
            gens.append([x+1 for x in signed])
        record.update(status="full A2 root system; actual non-lattice inversion orbifold",
                      monomial_order=int(round(order_mantissa * 10**order_exp)),
                      signed_generators=gens, graph_vertices=size,
                      minimum_words_span=minimum_words_span, spanning_cutoff=cutoff)
        gap_records.append("rec(n:=%d,index:=%d,order:=%d,gens:=%s)" %
                           (n, index, record["monomial_order"], repr(gens)))
        records.append(record)
        print(n, index, minimum, record["monomial_order"], flush=True)
        (ROOT / "results" / "ternary_codes.json").write_text(json.dumps(records, indent=2)+"\n")
        (ROOT / "results" / "ternary_groups.g").write_text("codeGroups := [\n" +
                                        ",\n".join(gap_records) + "\n];\n")

(ROOT / "results" / "ternary_codes.json").write_text(json.dumps(records, indent=2)+"\n")
(ROOT / "results" / "ternary_groups.g").write_text("codeGroups := [\n" +
                                    ",\n".join(gap_records) + "\n];\n")
print("Complete:", len(records), "database codes,", len(gap_records), "with minimum >= 6")
