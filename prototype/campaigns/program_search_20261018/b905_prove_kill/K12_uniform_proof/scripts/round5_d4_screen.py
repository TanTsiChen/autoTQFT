#!/usr/bin/env python
"""All 21 D4^8 glue diagrams and every weighted sign image of rank >=6.

The character coordinates have weight four, so the image is even and has
rank at most seven.  Distinct labels exclude weight-two words in its dual.
No lift or KILL is inferred from a surviving toral screen.
"""
import json
import os
from collections import Counter
from pathlib import Path

import numpy as np
import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form

from round4_explore import linear_solve
from round4_weighted_search import bound, d_basis, np_integer

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round5"


def image_profiles():
    yield 7, [255]
    # The second check is identified with its complement.
    for s in range(1, 128):
        if s.bit_count() in (2, 6):
            continue
        yield 6, [255, s]


def glue_lattice(graph):
    D4 = d_basis(4)
    J = sp.diag(*[D4] * 8)
    dual = (D4 * D4.T).inv() * D4
    glue = sp.zeros(8, 32)
    for i in range(8):
        for j in range(8):
            glue[i, 4*j:4*j+4] = graph[i][j] * dual[0, :] + int(i == j) * dual[3, :]
    generators = sp.Matrix.vstack(2*J, 2*glue)
    assert all(x.q == 1 for x in generators)
    generators = generators.applyfunc(int)
    E = hermite_normal_form(generators.T).T / 2
    return E


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    graphs = json.loads((OUT / "graph_classification.json").read_text())
    models = []
    for number, graph in enumerate(graphs["orbits"]):
        E = glue_lattice(graph["adjacency"])
        G, Ei = E * E.T, E.inv()
        assert G.det() == 1 and all(G[i, i] % 2 == 0 for i in range(32))
        Gn = np_integer(G)
        single = [np_integer((E * sp.diag(*[-1 if j // 4 == i else 1 for j in range(32)]) * Ei).T)
                  for i in range(8)]
        trials = []
        for b, checks in image_profiles():
            rows = linear_solve([(s, 0) for s in checks], 8)[1]
            assert len(rows) == b
            signs = []
            for row in rows:
                S = np.eye(32, dtype=np.int64)
                for i in range(8):
                    if row >> i & 1:
                        S = S @ single[i]
                signs.append(S)
            result = bound(Gn, signs, b)
            trials.append({"b": b, "checks": checks, "image_basis": rows,
                           "toral_screen": result})
        models.append({"graph_representative": graph["representative"],
                       "euclidean_basis": [[str(x) for x in row] for row in E.tolist()],
                       "single_block_signs": [S.tolist() for S in single], "trials": trials})
        print(json.dumps({"orbit": number, "representative": graph["representative"],
                          "trials": len(trials),
                          "remaining": dict(Counter(t["b"] for t in trials if not t["toral_screen"]["rank21_excluded"]))}), flush=True)
        (OUT / "d4_screen.json").write_text(json.dumps({"complete": False, "models": models}) + "\n")
    data = {"complete": True, "scope": "D4^8 character sum, triply-even sign image, b>=6",
            "models": models, "all_rank32_lattices_classified": False, "KILL": False}
    (OUT / "d4_screen.json").write_text(json.dumps(data) + "\n")


if __name__ == "__main__":
    main()
