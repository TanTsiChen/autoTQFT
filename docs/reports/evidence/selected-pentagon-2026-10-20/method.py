"""Bounded untrusted whole-block completion control, not a generic solver.

Known Rep(H27), rank eleven, multiplicity three. Only the masked input is
available to construct(). Exact linear elimination is SymPy's responsibility;
all selected equations are substituted again, then ordinary full verification
is required outside this method. No group action, constructor or held-out
coordinate is available here.
"""
from functools import cache
import json
import time

from sympy.polys.matrices import DomainMatrix as DM


def solve(spec, block, inputs, output, *, tools, algebra):
    started = time.monotonic()
    labels, unit = spec["labels"], spec["unit"]
    N = {tuple(row[:3]): row[3] for row in spec["N"]}
    a,b,c,d = block
    unknowns = [(a,b,c,d,e,f,al,be,ga,de) for e in labels for f in labels
                for al in range(1,N.get((a,b,e),0)+1)
                for be in range(1,N.get((e,c,d),0)+1)
                for ga in range(1,N.get((b,c,f),0)+1)
                for de in range(1,N.get((a,f,d),0)+1)]
    if unit in block[:3] or not unknowns:
        raise ValueError("control needs a nonempty nonunit block")
    unknown_index = {key:i for i,key in enumerate(unknowns)}
    raw = {tuple(p[:6])+tuple(map(int,p[6:])):value
           for key,value in spec["F"].items() for p in [key.split("|")]}
    if any(key in raw for key in unknowns):
        raise ValueError("withheld values must not be present")

    @cache
    def decoded(text):
        return algebra.decode(json.loads(text))

    expressions = {key:decoded(json.dumps(value, sort_keys=True)) for key,value in raw.items()}
    field = algebra.Field(expressions.values())
    K = field.K
    values = {key:field(value) for key,value in expressions.items()}

    def value(key):
        a,b,c,d,e,f,al,be,ga,de = key
        if a == unit:
            return K.convert(int(e == b and f == d and be == ga))
        if b == unit:
            return K.convert(int(e == a and f == c and be == de))
        if c == unit:
            return K.convert(int(e == d and f == b and al == de))
        return values[key]  # Other omitted data are not zeros or hidden unknowns.

    rows = []
    for coordinate in tools.pentagon_coordinates(labels, N, inputs=inputs, outputs=(output,)):
        polynomial = {}
        for sign, keys in tools.pentagon_terms(labels, N, coordinate):
            coefficient, monomial = K.convert(sign), []
            for key in keys:
                if key in unknown_index:
                    monomial.append(unknown_index[key])
                else:
                    coefficient *= value(key)
            monomial = tuple(sorted(monomial))
            polynomial[monomial] = polynomial.get(monomial, K.zero) + coefficient
        rows.append({m:c for m,c in polynomial.items() if c})
    report = {"unknowns":len(unknowns), "equations":len(rows),
              "field_degree":field.degree}
    if any(len(m)>1 for row in rows for m in row):
        return dict(report, status="nonlinear_not_solved")
    n = len(unknowns)
    matrix = DM.from_dok({(i,m[0] if m else n):c
                         for i,row in enumerate(rows) for m,c in row.items()},
                        (len(rows),n+1), K)
    reduced, pivots = matrix.rref()
    report.update(rank=len(pivots), seconds=time.monotonic()-started)
    if n in pivots:
        return dict(report, status="inconsistent_selected_equations")
    if len(pivots) < n:
        return dict(report, status="underdetermined")
    entries = reduced.to_dok()
    solution = [-entries.get((i,n),K.zero) for i in range(n)]
    assert all(sum((c*(solution[m[0]] if m else K.one) for m,c in row.items()),
                   K.zero) == K.zero for row in rows)
    encoded = {key:algebra.serialize(solution[i],field=K)
               for i,key in enumerate(unknowns)}
    return dict(report, status="unique_selected_solution",
                substituted_equations=len(rows),
                recovered={"|".join(map(str,key)):v for key,v in encoded.items()})


def construct(parameters):
    from autotqft_method_kit import pentagon, exact_algebraic
    with open("partial.json", encoding="utf-8") as stream:
        spec = json.load(stream)
    report = solve(spec, ("X1","X1","X2","X1"), ("X1","X1","X2","X1"), "X2",
                   tools=pentagon(), algebra=exact_algebraic())
    print(json.dumps({k:v for k,v in report.items() if k!="recovered"}), flush=True)
    if report["status"] != "unique_selected_solution":
        raise ValueError(report["status"])  # Never return a partial or arbitrary category.
    spec["F"].update(report["recovered"])
    return spec
