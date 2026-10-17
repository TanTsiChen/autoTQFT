"""Exact Gram matrices and cocycle lifts for the five Niemeier models.

Coordinates are rows in the simple-root basis.  Diagram lifts on the
lattice group algebra use the standard bimultiplicative sign cocycle;
the saved quadratic corrections define actual lifts, without assuming
that the component extension splits.
"""
import sys
sys.dont_write_bytecode = True
import json
import os
from pathlib import Path
from math import lcm
from sympy import Matrix, eye, zeros, diag
from sympy.matrices.normalforms import hermite_normal_form
from binary import quadratic_profile

ROOT = Path(__file__).resolve().parents[1]


def cartan(kind, n):
    g = 2 * eye(n)
    if kind == "A":
        edges = [(i, i+1) for i in range(n-1)]
    elif kind == "D":
        edges = [(i, i+1) for i in range(n-3)] + [(n-3, n-2), (n-3, n-1)]
    else:
        edges = [(0, 2), (2, 3), (1, 3)] + [(i, i+1) for i in range(3, n-1)]
    for i, j in edges:
        g[i, j] = g[j, i] = -1
    return g


def weight(kind, n, label):
    if not label:
        return zeros(1, n)
    if kind == "A":
        index = label-1
    elif kind == "D":
        index = ({1: 0, 2: n-2, 3: n-1} if n % 2 == 0 else
                 {1: n-1, 2: 0, 3: n-2})[label]
    else:
        index = ({1: 0, 2: 5}[label] if n == 6 else 6)
    return cartan(kind, n).inv().row(index)


def integral_list(m):
    assert all(x.q == 1 for x in m)
    return [list(map(int, m.row(i))) for i in range(m.rows)]


def overlattice(types, generators):
    g = diag(*(cartan(k, n) for k, n in types))
    rows = eye(g.rows)
    for labels in generators:
        rows = rows.col_join(Matrix.hstack(*(weight(k, n, a) for (k, n), a in zip(types, labels))))
    den = lcm(*(int(x.q) for x in rows))
    scaled = Matrix(integral_list(rows*den))
    b = hermite_normal_form(scaled.T).T / den
    return b, b*g*b.T


def form_profile(g):
    n = g.rows
    def q(v):
        bits = [i for i in range(n) if v >> i & 1]
        return int(sum(g[i, i]/2 for i in bits) +
                   sum(g[i, j] for i in bits for j in bits if i < j)) % 2
    assert all(x.q == 1 for x in g) and all(g[i, i] % 2 == 0 for i in range(n))
    return quadratic_profile([1 << i for i in range(n)], q)


def root_permutation(kind, n, diagram):
    p = list(range(n))
    if kind == "A" and diagram[1] != 1:
        p.reverse()
    elif kind == "D" and n == 4:
        labels = {1: 0, 2: 2, 3: 3}
        for a, i in labels.items():
            p[i] = labels[diagram[a]]
    elif kind == "D" and diagram != list(range(4)):
        p[-1], p[-2] = p[-2], p[-1]
    elif kind == "E" and n == 6 and diagram[1] != 1:
        p[0], p[5] = p[5], p[0]
        p[2], p[4] = p[4], p[2]
    return p


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    data = json.loads((ROOT / "results/mixed_glue_models.json").read_text())
    results = []
    for case in data["cases"]:
        types = case["root_factors"]
        b, g = overlattice(types, case["glue_generators"])
        assert g.det() == 1
        profile = form_profile(g)
        assert profile["witt_index"] == 12 and profile["polar_rank"] == 24
        offsets = [sum(n for k, n in types[:i]) for i in range(len(types))]
        rootg = diag(*(cartan(k, n) for k, n in types))
        # epsilon(x,y)=(-1)^(x M y^t), with M+M^t=G (mod 2).
        m = Matrix(24, 24, lambda i, j: int(g[i, j]) % 2 if i > j else
                   int(g[i, i]/2) % 2 if i == j else 0)
        actions = []
        for automorphism in case["component_automorphisms"]:
            p = zeros(24)
            for i, ((kind, n), diagram) in enumerate(zip(types, automorphism["diagrams"])):
                dest = automorphism["permutation"][i]
                for j, target in enumerate(root_permutation(kind, n, diagram)):
                    p[offsets[i]+j, offsets[dest]+target] = 1
            assert p*rootg*p.T == rootg
            a = b*p*b.inv()
            ai = integral_list(a)
            assert a*g*a.T == g
            d = (a*m*a.T-m).applyfunc(lambda x: int(x) % 2)
            assert d == d.T and all(d[i, i] == 0 for i in range(24))
            terms = [[i, j] for i in range(24) for j in range(i+1, 24) if d[i, j]]
            actions.append({"lattice_matrix_rows": ai, "lift_sign_quadratic_terms": terms})
        results.append({"lattice": case["lattice"], "gram": integral_list(g),
                        "basis_in_root_coordinates": [[str(x) for x in b.row(i)] for i in range(24)],
                        "toral_anomaly_profile": profile,
                        "component_lifts": actions,
                        "lift_convention": "s_A(e^x)=(-1)^eta_A(x) e^(x A); eta_A=sum x_i x_j over saved pairs"})
        print(case["lattice"], "even unimodular;", len(actions), "exact component lifts", flush=True)
    (ROOT / "results/lattice_models.json").write_text(json.dumps({"cases": results}, indent=2)+"\n")


if __name__ == "__main__":
    main()
