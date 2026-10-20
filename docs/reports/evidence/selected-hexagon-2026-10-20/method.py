"""Experimental selected-linear R completion; not a maintained generic solver.

Only the supplied partial data and listed missing keys are available. Nonlinear
forward equations are deferred during linear elimination, then both complete
hexagon orientations are substituted if a unique solution is obtained.
Ordinary independent complete-category verification remains necessary.
"""
from functools import cache
from itertools import product
import json

from sympy.polys.matrices import DomainMatrix as DM


def solve(spec, missing, *, tools, algebra, inputs=None):
    labels, unit = spec["labels"], spec["unit"]
    n = {tuple(row[:3]):row[3] for row in spec["N"]}
    unknowns = [tuple(k.split("|")[:3])+tuple(map(int,k.split("|")[3:])) for k in missing]
    if len(set(unknowns)) != len(unknowns) or not unknowns:
        raise ValueError("need distinct missing R coordinates")
    if any(k in spec["R"] for k in missing):
        raise ValueError("withheld values are present")
    for a,b,c,i,j in unknowns:
        if (unit in (a,b) or not 1 <= i <= n.get((a,b,c),0)
                or not 1 <= j <= n.get((b,a,c),0)):
            raise ValueError("missing R coordinate outside nonunit domain")
    decoder = algebra.LiteralDecoder(spec.get("coefficient_field"))

    @cache
    def decode(text):
        return decoder(json.loads(text))

    expressions = {table:{tuple(p[:arity])+tuple(map(int,p[arity:])):decode(json.dumps(v,sort_keys=True))
                   for key,v in spec[table].items() for p in [key.split("|")]}
                   for table,arity in (("F",6),("R",3))}
    field = algebra.Field(v for table in expressions.values() for v in table.values())
    K = field.K
    values = {table:{k:field(v) for k,v in data.items()} for table,data in expressions.items()}
    index = {key:i for i,key in enumerate(unknowns)}

    def value(table,key):
        if table == "F":
            a,b,c,d,e,f,al,be,ga,de = key
            if a == unit:
                return K.convert(int(e == b and f == d and be == ga))
            if b == unit:
                return K.convert(int(e == a and f == c and be == de))
            if c == unit:
                return K.convert(int(e == d and f == b and al == de))
        elif unit in key[:2]:
            return K.convert(int(key[3] == key[4]))
        return values[table][key]  # Other missing entries are errors, not zero.

    equations, linear = [], []
    for coord in tools.hexagon_coordinates(labels,n,inputs=inputs):
        polynomial = {}
        for sign,terms in tools.hexagon_terms(labels,n,coord):
            coefficient, monomial = K.convert(sign), []
            for table,key in terms:
                if table == "R" and key in index:
                    monomial.append(index[key])
                else:
                    coefficient *= value(table,key)
            monomial = tuple(sorted(monomial))
            polynomial[monomial] = polynomial.get(monomial,K.zero)+coefficient
        polynomial = {m:c for m,c in polynomial.items() if c}
        equations.append(polynomial)
        if all(len(m) <= 1 for m in polynomial):
            linear.append(polynomial)
    width = len(unknowns)
    matrix = DM.from_dok({(i,m[0] if m else width):c
        for i,row in enumerate(linear) for m,c in row.items()},(len(linear),width+1),K)
    reduced,pivots = matrix.rref()
    report = {"unknowns":width, "forward_equations":len(equations),
              "linear_equations":len(linear), "augmented_rank":len(pivots)}
    if width in pivots:
        return dict(report,status="inconsistent_selected_equations")
    if len(pivots) < width:
        return dict(report,status="underdetermined")
    entries = reduced.to_dok()
    solution = [-entries.get((i,width),K.zero) for i in range(width)]
    values["R"].update(zip(unknowns,solution))
    # Invert each entire R block, not each entry. This also refuses singular
    # linear solutions before reporting any compatible braiding.
    inverse = values["R_inverse"] = {}
    for (a,b,c),size in n.items():
        if not size or unit in (a,b):
            continue
        block = DM.from_list([[value("R",(a,b,c,i,j)) for j in range(1,size+1)]
                             for i in range(1,size+1)],K)
        for (i,j),v in block.inv().to_dok().items():
            inverse[a,b,c,i+1,j+1] = v
        for i,j in product(range(1,size+1),repeat=2):
            inverse.setdefault((a,b,c,i,j),K.zero)
    counts = []
    for orientation in (False,True):
        count = 0
        for coord in tools.hexagon_coordinates(labels,n):
            residual = K.zero
            for sign,terms in tools.hexagon_terms(labels,n,coord,inverse=orientation):
                term = K.convert(sign)
                for table,key in terms:
                    term *= value(table,key)
                residual += term
            if residual:
                return dict(report,status="rejected_after_substitution",
                            inverse=orientation, coordinate=list(coord))
            count += 1
        counts.append(count)
    return dict(report,status="unique_linear_solution", checked_orientations=counts,
                recovered={key:algebra.serialize(v,field=K) for key,v in zip(missing,solution)})


def construct(parameters):
    from autotqft_method_kit import hexagon, exact_algebraic
    with open("partial.json",encoding="utf-8") as stream:
        data = json.load(stream)
    result = solve(data["spec"],data["missing"],tools=hexagon(),algebra=exact_algebraic())
    if result["status"] != "unique_linear_solution":
        raise ValueError(result["status"])
    data["spec"]["R"].update(result["recovered"])
    return data["spec"]
