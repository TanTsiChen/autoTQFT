"""Exact degree-two linear-span diagnostic in the paired algebraic presentation.

A lifted moment solution is NOT a tensor solution. The result distinguishes
an exact degree-two unit certificate from an exact witness that no CONSTANT
linear combination of the supplied quadratic polynomials can be 1.
"""
from dataclasses import replace
from itertools import product
import json
from pathlib import Path
import time

from associator_linear import ExactLinear
from izumi_experiment import trivial_branch
from target_survey import from_blocks


def add(poly, monomial, value):
    poly[monomial] = poly.get(monomial, 0)+value
    if poly[monomial] == 0:
        del poly[monomial]


def multiply_add(poly, a, b, factor=1):
    for i, x in a.items():
        for j, y in b.items():
            add(poly, tuple(sorted(i+j)), factor*x*y)


def affine_data(engine, br):
    result = engine.run(br, keep=True)
    assert result["status"] == "survives_linear"
    lookup, particular, U, phases = engine.last_model
    n, k = br.n, br.k
    assert U.ncols() == result["affine_dimension"]
    if n == 6:
        t = -2+br.dimension_sign*engine.p(5)/6*engine.sqrt6
    elif (n, k) == (3, 2):
        q = engine.z**6+engine.z**-6
        t = -1+br.dimension_sign*engine.p(2)/3*q
    else:
        raise ValueError("Dimension is not yet encoded in the coefficient field")
    assert n*t*t+n*k*t-1 == 0
    b, reverse = {}, {}
    for node, (offset, vals) in lookup.items():
        coeff = {(): t*sum((v*particular[offset+j] for j, v in enumerate(vals)), engine.p(0))}
        for z in range(U.ncols()):
            coeff[z,] = sum((v*U[offset+j, z] for j,v in enumerate(vals)), engine.p(0))
        b[node] = {m: v for m,v in coeff.items() if v != 0}
    a, chi, c = phases
    for g, r, s, t0, u in product(range(n), *[range(k)]*4):
        node = (g, r, s, t0, u)
        P = ((-g) % n, t0, br.pairing[s], r, br.pairing[u])
        phase = engine.zpow[(engine.sign(br.signs[s]*br.signs[u])+a[g]+chi[g][u]) % 72]
        reverse[node] = {m: phase*v for m,v in b.get(P, {}).items()}
    return b, reverse, t, U.ncols()


def quadratic_polynomials(engine, br):
    b, reverse, t, p = affine_data(engine, br)
    n, k = br.n, br.k
    polys, names = [], []
    for kind in (4, 5):
        for g, i, j, ip, jp in product(range(n), *[range(k)]*4):
            poly = {}
            for x, y in product(range(k), repeat=2):
                if kind == 4:
                    B, C = b.get((g,x,i,y,j), {}), reverse.get((g,x,ip,y,jp), {})
                else:
                    B, C = b.get((g,i,x,j,y), {}), reverse.get((g,ip,x,jp,y), {})
                multiply_add(poly, B, C)
            add(poly, (), -engine.p(int(i == ip and j == jp))/n
                +int(g == 0 and i == j and ip == jp)*t)
            if poly:
                polys.append(poly)
                names.append([kind, g, i, j, ip, jp])
    return polys, names, p, (b, reverse, t)


def row_reduce(polys, with_combinations=False):
    """Sparse exact Gaussian elimination, putting constant monomial last."""
    pivots = {}
    combos = {}
    for i, poly in enumerate(polys):
        row = poly.copy()
        combination = {i: 1} if with_combinations else None
        while row:
            lead = max(row, key=lambda m: (len(m), m))
            factor = row[lead]
            if lead not in pivots:
                row = {m: v/factor for m,v in row.items()}
                pivots[lead] = row
                if with_combinations:
                    combos[lead] = {j: v/factor for j,v in combination.items()}
                break
            for m, v in pivots[lead].items():
                add(row, m, -factor*v)
            if with_combinations:
                for j, v in combos[lead].items():
                    add(combination, j, -factor*v)
    return pivots, combos


def diagnostic(engine, br):
    start = time.monotonic()
    polys, names, p, _ = quadratic_polynomials(engine, br)
    pivots, _ = row_reduce(polys)
    if () in pivots:
        pivots, combos = row_reduce(polys, with_combinations=True)
        check = {}
        for i, v in combos[()].items():
            for m, a in polys[i].items():
                add(check, m, v*a)
        assert check == {(): 1}
        data = {"status": "exact_quadratic_unit_certificate",
                "certificate": [[names[i], str(v.lift())] for i,v in combos[()].items()]}
    else:
        moments = {(): engine.p(1)}
        for lead in sorted(pivots, key=lambda m: (len(m), m)):
            row = pivots[lead]
            value = -sum((v*moments.get(m, 0) for m,v in row.items() if m != lead), engine.p(0))
            if value != 0:
                moments[lead] = value
        assert all(sum((a*moments.get(m, 0) for m,a in poly.items()), engine.p(0)) == 0
                   for poly in polys)
        data = {"status": "quadratic_linear_span_consistent",
                "scope": "Exact lifted moments only; quadratic feasibility and cubic pentagons remain open.",
                "moments": [[list(m), str(v.lift())] for m,v in moments.items()]}
    data.update(id=br.label(), affine_variables=p, polynomial_count=len(polys), rank=len(pivots),
                seconds=time.monotonic()-start, field="Q(zeta_72)",
                dimension_root=br.dimension_sign)
    return data


def main():
    engine = ExactLinear()
    out = Path("results/associator_6_4/quadratic_exact.jsonl")
    cases = [trivial_branch(3, 2)]
    cases += [replace(from_blocks(6,[(0,0,1),(q,0,2),(3,0,1)]), dimension_sign=sign)
              for q in (1,2) for sign in (1,-1)]
    with out.open("w") as f:
        for br in cases:
            r = diagnostic(engine, br)
            f.write(json.dumps(r)+"\n")
            f.flush()
            print(json.dumps({k:v for k,v in r.items() if k not in ("moments", "certificate")}), flush=True)


if __name__ == "__main__":
    main()
